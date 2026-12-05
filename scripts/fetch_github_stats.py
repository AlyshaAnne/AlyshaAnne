"""
Fetch public GitHub statistics for The Living Valley -> data/github-stats.json

Two data sources, same output format:

  * GraphQL (used by GitHub Actions): set GITHUB_TOKEN to the workflow's
    built-in token. Reads only what the public profile exposes.
  * public-preview (local, no token): public REST endpoints + the public
    contributions page. Real data, but marked as a preview source because
    it cannot separate anonymised private contributions.

Conventions (documented in PLANNING.local.md and the README text version):
  * Dates are GitHub contribution-calendar dates, which GitHub assigns in UTC.
  * All-time = from the account's join date to today (UTC).
  * Zero contributions are valid data. Only transport errors, API errors or
    structurally missing fields count as failures.
  * On failure nothing is written (exit code 1), so the last good file stays.
  * If nothing but the timestamp would change, the file is left untouched.

Run:  python scripts/fetch_github_stats.py            (auto: GraphQL if GITHUB_TOKEN set)
      python scripts/fetch_github_stats.py --public   (force the no-token preview source)
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
import tomllib
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "github-stats.json")
CONFIG = os.path.join(ROOT, "content", "valley.toml")
UA = "living-valley-profile-builder"


class FetchError(RuntimeError):
    pass


# --------------------------------------------------------------------------
# HTTP
# --------------------------------------------------------------------------
def http(url: str, token: str | None = None, data: bytes | None = None, accept="application/vnd.github+json"):
    headers = {"User-Agent": UA, "Accept": accept}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        raise FetchError(f"HTTP {e.code} for {url.split('?')[0]}") from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise FetchError(f"network error for {url.split('?')[0]}: {e}") from None


def rest(path: str, token: str | None = None):
    return json.loads(http("https://api.github.com" + path, token))


def graphql(query: str, variables: dict, token: str):
    body = json.dumps({"query": query, "variables": variables}).encode()
    res = json.loads(http("https://api.github.com/graphql", token, body))
    if res.get("errors"):
        raise FetchError("GraphQL errors: " + "; ".join(e.get("message", "?") for e in res["errors"]))
    if not res.get("data") or not res["data"].get("user"):
        raise FetchError("GraphQL response missing data.user")
    return res["data"]["user"]


# --------------------------------------------------------------------------
# Source 1: GraphQL (GitHub Actions, built-in GITHUB_TOKEN)
# --------------------------------------------------------------------------
Q_PROFILE = """
query($login: String!) {
  user(login: $login) {
    createdAt
    pullRequests { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes {
        nameWithOwner stargazerCount
        defaultBranchRef { name }
        languages(first: 30) { edges { size node { name } } }
      }
    }
  }
}"""

Q_YEAR = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      restrictedContributionsCount
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""


def year_windows(joined: dt.date, today: dt.date):
    """contributionsCollection spans at most one year: query per calendar year."""
    y = joined.year
    while y <= today.year:
        start = max(joined, dt.date(y, 1, 1))
        end = min(today, dt.date(y, 12, 31))
        yield start, end
        y += 1


def from_graphql(login: str, token: str, today: dt.date) -> dict:
    prof = graphql(Q_PROFILE, {"login": login}, token)
    joined = dt.date.fromisoformat(prof["createdAt"][:10])
    days, private = {}, 0
    for start, end in year_windows(joined, today):
        u = graphql(Q_YEAR, {"login": login, "from": f"{start}T00:00:00Z", "to": f"{end}T23:59:59Z"}, token)
        cc = u["contributionsCollection"]
        private += int(cc["restrictedContributionsCount"])
        for w in cc["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = int(d["contributionCount"])
    repos = [{
        "name": n["nameWithOwner"],
        "stars": int(n["stargazerCount"]),
        "branch": (n.get("defaultBranchRef") or {}).get("name"),
        "languages": {e["node"]["name"]: int(e["size"]) for e in n["languages"]["edges"]},
    } for n in prof["repositories"]["nodes"]]
    return {
        "source": "graphql",
        "joined": str(joined),
        "days": days,
        "private_anonymised": private,
        "pull_requests": int(prof["pullRequests"]["totalCount"]),
        "public_repos": int(prof["repositories"]["totalCount"]),
        "repos": repos,
    }


# --------------------------------------------------------------------------
# Source 2: public, no token (local preview)
# --------------------------------------------------------------------------
_TD = re.compile(r'<td[^>]*data-date="(\d{4}-\d\d-\d\d)"[^>]*id="([^"]+)"')
_TIP = re.compile(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]*)</tool-tip>')


def from_public(login: str, today: dt.date) -> dict:
    user = rest(f"/users/{login}")
    joined = dt.date.fromisoformat(user["created_at"][:10])
    days = {}
    for start, end in year_windows(joined, today):
        page = http(f"https://github.com/users/{login}/contributions?from={start}&to={end}", accept="text/html")
        ids = {i: d for d, i in _TD.findall(page)}
        if not ids:
            raise FetchError(f"contributions page for {start.year} had no calendar cells")
        for i, d in ids.items():
            days[d] = 0
        for i, text in _TIP.findall(page):
            m = re.match(r"\s*(\d+) contributions? on", text)
            if i in ids and m:
                days[ids[i]] = int(m.group(1))
    raw = rest(f"/users/{login}/repos?per_page=100&type=owner")
    repos = []
    for r in raw:
        if r.get("fork") or r.get("private"):
            continue
        repos.append({
            "name": r["full_name"],
            "stars": int(r["stargazers_count"]),
            "branch": r.get("default_branch"),
            "languages": rest(f"/repos/{r['full_name']}/languages"),
        })
    prs = rest(f"/search/issues?q=author:{login}+type:pr+is:public&per_page=1")["total_count"]
    return {
        "source": "public-preview",
        "joined": str(joined),
        "days": {d: c for d, c in days.items() if joined <= dt.date.fromisoformat(d) <= today},
        "private_anonymised": None,          # not separable without GraphQL
        "pull_requests": int(prs),
        "public_repos": len(repos),
        "repos": repos,
    }


# --------------------------------------------------------------------------
# Path-aware language filtering (Flutter platform scaffolding)
# --------------------------------------------------------------------------
EXT_LANG = {
    ".kt": "Kotlin", ".kts": "Kotlin", ".java": "Java", ".swift": "Swift",
    ".m": "Objective-C", ".mm": "Objective-C++", ".cc": "C++", ".cpp": "C++",
    ".c": "C", ".cmake": "CMake", ".html": "HTML", ".js": "JavaScript",
    ".css": "CSS", ".gradle": "Groovy", ".rc": "C++",
}


HEADER = "<header>"


def scaffold_language(path: str) -> str | None:
    name = path.rsplit("/", 1)[-1]
    if name == "CMakeLists.txt":
        return "CMake"
    ext = "." + name.rsplit(".", 1)[-1] if "." in name else ""
    if ext == ".h":     # linguist may call a header C, C++ or Objective-C: pooled, see below
        return HEADER
    return EXT_LANG.get(ext)


def scaffold_bytes(repo: dict, token: str | None, cfg: dict) -> dict[str, int]:
    """Bytes per language inside Flutter platform folders (next to a pubspec.yaml)."""
    if not repo.get("branch"):
        return {}
    tree = rest(f"/repos/{repo['name']}/git/trees/{repo['branch']}?recursive=1", token)
    paths = {t["path"]: t.get("size", 0) for t in tree.get("tree", []) if t.get("type") == "blob"}
    roots = [p[: -len("pubspec.yaml")] for p in paths if p == "pubspec.yaml" or p.endswith("/pubspec.yaml")]
    if not roots:
        return {}
    dirs = tuple(f"{r}{d}/" for r in roots for d in cfg["flutter_scaffold_dirs"])
    files = tuple(f"{r}{f}" for r in roots for f in cfg.get("flutter_generated_files", []))
    out: dict[str, int] = {}
    for p, size in paths.items():
        if p.startswith(dirs) or p in files:
            lang = scaffold_language(p)
            if lang:
                out[lang] = out.get(lang, 0) + size
    return out


def filter_languages(repos, token, cfg):
    totals, removed, excluded = {}, {}, []
    for r in repos:
        if r["name"].lower() in {x.lower() for x in cfg["exclude_repos"]}:
            excluded.append(r["name"])
            continue
        langs = dict(r["languages"])
        if "Dart" in langs:                         # only Flutter-capable repos need a tree walk
            scaffold = scaffold_bytes(r, token, cfg)
            headers = scaffold.pop(HEADER, 0)
            # headers go last: whichever header language linguist reported takes them
            order = list(scaffold.items()) + [(h, None) for h in ("C", "Objective-C", "C++")]
            for lang, b in order:
                if lang not in langs:
                    continue
                if b is None:
                    b, headers = headers, max(0, headers - langs[lang])
                cut = min(b, langs[lang])
                langs[lang] -= cut
                removed[lang] = removed.get(lang, 0) + cut
        for lang, b in langs.items():
            if b > 0:
                totals[lang] = totals.get(lang, 0) + b
    ordered = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))
    return ordered, dict(sorted(removed.items())), excluded


# --------------------------------------------------------------------------
# Streaks (UTC calendar dates)
# --------------------------------------------------------------------------
def streaks(days: dict[str, int], today: dt.date) -> dict:
    active = {dt.date.fromisoformat(d) for d, c in days.items() if c > 0}
    longest, run, end, best_end = 0, 0, None, None
    d = min((dt.date.fromisoformat(x) for x in days), default=today)
    while d <= today:
        run = run + 1 if d in active else 0
        if run > longest:
            longest, best_end = run, d
        d += dt.timedelta(days=1)
    # current: today counts if active; an empty "today" does not break the streak yet
    cur, d = 0, today if today in active else today - dt.timedelta(days=1)
    while d in active:
        cur += 1
        d -= dt.timedelta(days=1)
    return {"current": cur, "longest": longest, "longest_end": str(best_end) if best_end else None}


# --------------------------------------------------------------------------
def main():
    with open(CONFIG, "rb") as f:
        cfg = tomllib.load(f)["data"]
    login = cfg["login"]
    token = os.environ.get("GITHUB_TOKEN") if "--public" not in sys.argv else None
    today = dt.datetime.now(dt.timezone.utc).date()
    try:
        raw = from_graphql(login, token, today) if token else from_public(login, today)
        languages, removed, excluded = filter_languages(raw["repos"], token, cfg)
    except FetchError as e:
        print(f"fetch failed, keeping existing data: {e}", file=sys.stderr)
        sys.exit(1)
    if not raw["days"]:
        print("fetch failed: calendar returned no days at all (structural problem)", file=sys.stderr)
        sys.exit(1)

    joined = dt.date.fromisoformat(raw["joined"])
    days = {d: c for d, c in raw["days"].items() if joined <= dt.date.fromisoformat(d) <= today}
    payload = {
        "schema": 1,
        "login": login,
        "source": raw["source"],
        "joined": raw["joined"],
        "contributions_total": sum(days.values()),
        "private_anonymised": raw["private_anonymised"],
        "public_repos": raw["public_repos"],
        "stars": sum(r["stars"] for r in raw["repos"]),
        "pull_requests": raw["pull_requests"],
        "streak": streaks(days, today),
        "active_days": {d: c for d, c in sorted(days.items()) if c > 0},
        "languages": languages,
        "language_filter": {"removed_scaffold_bytes": removed, "excluded_repos": excluded},
    }

    payload = json.loads(json.dumps(payload))      # normalise tuples -> lists for comparison
    old = None
    if os.path.exists(OUT):
        with open(OUT, encoding="utf-8") as f:
            old = json.load(f)
    if old and {k: v for k, v in old.items() if k != "as_of"} == payload:
        print("no change in statistics; data file left untouched")
        return
    payload["as_of"] = str(today)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, OUT)
    print(f"wrote data/github-stats.json ({raw['source']})")


if __name__ == "__main__":
    main()

"""
Build The Living Valley (Phase 6) from data/github-stats.json:

    assets/valley/grimoire.svg            The Adventurer's Grimoire
    assets/valley/forest.svg              The Skill Forest
    assets/valley/pond.svg                Big Bald's Enchanted Pond
    assets/valley/achievements/<id>.svg   Hall of Achievements
    README.md                             <!-- BEGIN/END GENERATED: valley -->

Deterministic: the same data file (and the same week) gives byte-identical
output, so the daily workflow only commits when something really changed.

Run:  python scripts/fetch_github_stats.py   (refresh data)
      python scripts/build_valley.py
"""

from __future__ import annotations

import datetime as dt
import os

import valley_forest
import valley_grimoire
import valley_hall
import valley_pond
from build_cards import esc, replace_block, write
from valley_common import (
    MONTHS, ROOT, forest_languages, is_preview, joined_label, load_stats, load_toml, plural, pond_window,
)

OUT = os.path.join(ROOT, "assets", "valley")
README = os.path.join(ROOT, "README.md")


def md(stats, cfg, infos, today) -> str:
    st = stats["streak"]
    langs = forest_languages(stats, cfg["forest"])
    weeks, end = pond_window(stats, today)
    start = weeks[0][0][0]
    last52 = sum(n for col in weeks for _, n in col)
    joined = joined_label(stats)
    priv = stats.get("private_anonymised")
    priv_txt = (f"{priv} of these are private contributions GitHub shows anonymously" if priv
                else "no anonymised private contributions are included" if priv == 0
                else "the preview source cannot separate anonymised private contributions")
    removed = stats["language_filter"]["removed_scaffold_bytes"]
    removed_txt = ", ".join(f"{k} {v / 1024:.1f} KB" for k, v in removed.items()) or "none"
    as_of = stats.get("as_of", "unknown")

    alt_g = (f"The Adventurer's Grimoire: {plural(stats['contributions_total'], 'contribution')} since {joined}, "
             f"{plural(stats['public_repos'], 'public repository', 'public repositories')}, {plural(stats['pull_requests'], 'pull request')}, "
             f"{plural(stats['stars'], 'star')}, current streak {plural(st['current'], 'day')}, longest streak {plural(st['longest'], 'day')}.")
    alt_f = "The Skill Forest, language share of public repository code: " + ", ".join(
        f"{n} {p:.1f}%" for n, p in langs) + ". Not a measure of proficiency."
    alt_p = (f"Big Bald's Enchanted Pond: contribution calendar as lily pads, {plural(last52, 'contribution')} in the last "
             f"52 complete weeks. Big Bald hops to the busiest days and catches insects. Every commit feeds the beast.")

    lines = [
        "## 🌙 The Living Valley",
        "",
        "<sub>Grown from my public GitHub data and refreshed daily by GitHub Actions.</sub>",
    ]
    if is_preview(stats):
        lines += ["<br><sub>⚠️ <b>Preview build:</b> these numbers were read from the public profile page; "
                  "the daily workflow will replace them with GraphQL data.</sub>"]
    lines += [
        "",
        f'<p align="center"><img src="./assets/valley/grimoire.svg" width="100%" alt="{esc(alt_g)}" /></p>',
        f'<p align="center"><img src="./assets/valley/forest.svg" width="100%" alt="{esc(alt_f)}" /></p>',
        f'<p align="center"><img src="./assets/valley/pond.svg" width="100%" alt="{esc(alt_p)}" /></p>',
        "",
        "### 🏆 Hall of Achievements",
        "",
    ]
    imgs = [f'<img src="./assets/valley/achievements/{a_id}.svg" width="190" alt="{esc(i["name"] + ": " + i["rule"] + ". " + i["status"])}" />'
            for a_id, i in infos]
    for row in (imgs[:4], imgs[4:]):
        if row:
            lines += ['<p align="center">', "&nbsp;\n".join(row), "</p>"]
    lines += [
        "",
        "<details>",
        "<summary><b>📜 Valley statistics as text</b></summary>",
        "",
        "<br>",
        "",
        "| Statistic | Value | Period / definition |",
        "|---|---:|---|",
        f"| Contributions | {stats['contributions_total']:,} | All-time since joining ({joined}); {priv_txt} |",
        f"| Contributions, last 52 weeks | {last52:,} | {start} – {end} (complete weeks) |",
        f"| Public repositories | {stats['public_repos']} | Owned, public, not forks |",
        f"| Pull requests | {stats['pull_requests']} | Public, all-time |",
        f"| Stars earned | {stats['stars']} | Across public repositories |",
        f"| Current streak | {plural(st['current'], 'day')} | Consecutive days with ≥1 contribution; today counts once it has one |",
        f"| Longest streak | {plural(st['longest'], 'day')} | Since joining |",
        "",
        "**Skill Forest** — share of code in public repositories: "
        + " · ".join(f"{n} {p:.1f}%" for n, p in langs) + ".",
        f"Generated Flutter platform files are excluded per file path ({removed_txt}); this profile repository is excluded. "
        "Language share is not a measure of proficiency.",
        "",
        "**Achievements**",
        "",
        *[f"- {'✅' if i['unlocked'] else '🔒'} **{i['name']}** — {i['rule']}: {i['status']}" for _, i in infos],
        "",
        "<sub>Dates are GitHub contribution-calendar dates (UTC). "
        f"Statistics last changed: {as_of}. Source: {'GitHub GraphQL API' if not is_preview(stats) else 'public profile page (preview)'}.</sub>",
        "",
        "</details>",
    ]
    return "\n".join(lines)


def main():
    stats = load_stats()
    cfg = load_toml("valley.toml")
    ach = load_toml("achievements.toml")["achievement"]
    today = dt.datetime.now(dt.timezone.utc).date()

    write(os.path.join(OUT, "grimoire.svg"), valley_grimoire.build(stats))
    write(os.path.join(OUT, "forest.svg"), valley_forest.build(stats, cfg))
    write(os.path.join(OUT, "pond.svg"), valley_pond.build(stats, today))
    infos, keep = [], set()
    adir = os.path.join(OUT, "achievements")
    for a in ach:
        svg, info = valley_hall.artefact(a, stats)
        write(os.path.join(adir, f"{a['id']}.svg"), svg)
        infos.append((a["id"], info))
        keep.add(f"{a['id']}.svg")
    for f in os.listdir(adir):
        if f.endswith(".svg") and f not in keep:
            os.remove(os.path.join(adir, f))
    print("wrote assets/valley/ (grimoire, forest, pond, %d achievements)" % len(infos))

    with open(README, encoding="utf-8") as f:
        readme = f.read()
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(replace_block(readme, "valley", md(stats, cfg, infos, today)))
    print("updated README.md (valley section only)")


if __name__ == "__main__":
    main()

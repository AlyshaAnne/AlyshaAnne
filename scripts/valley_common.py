"""
Shared data helpers and scenery for The Living Valley (Phase 6).

Everything here is derived from data/github-stats.json (written by
fetch_github_stats.py) and content/*.toml. Nothing is invented: when a value
is not available it is reported as unavailable, never guessed.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import random
import tomllib

from build_cards import firefly
from pixelkit import CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, fmt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "github-stats.json")
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


# --------------------------------------------------------------------------
# Data
# --------------------------------------------------------------------------
def load_stats() -> dict:
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def load_toml(name: str) -> dict:
    with open(os.path.join(ROOT, "content", name), "rb") as f:
        return tomllib.load(f)


def plural(n: int, word: str, many: str | None = None) -> str:
    """'1 day', '3 days', '1,204 contributions'."""
    return f"{n:,} {word if n == 1 else (many or word + 's')}"


def joined_label(stats) -> str:
    d = dt.date.fromisoformat(stats["joined"])
    return f"{MONTHS[d.month - 1].title()} {d.year}"


def is_preview(stats) -> bool:
    return stats.get("source") != "graphql"


def metrics(stats) -> dict:
    return {
        "contributions": stats["contributions_total"],
        "languages": len(stats["languages"]),
        "public_repos": stats["public_repos"],
        "longest_streak": stats["streak"]["longest"],
    }


def unlock_date(stats, metric, threshold) -> str | None:
    """Date a contribution/streak achievement was first reached, from the daily series."""
    days = sorted(stats["active_days"].items())
    if metric == "contributions":
        total = 0
        for d, c in days:
            total += c
            if total >= threshold:
                return d
    if metric == "longest_streak":
        run, prev = 0, None
        for d, _ in days:
            cur = dt.date.fromisoformat(d)
            run = run + 1 if prev and (cur - prev).days == 1 else 1
            prev = cur
            if run >= threshold:
                return d
    return None


def forest_languages(stats, cfg) -> list[tuple[str, float]]:
    """[(language, percent)] — largest first, small ones folded into Other."""
    langs = stats["languages"]
    total = sum(b for _, b in langs) or 1
    keep, other = [], 0.0
    for name, b in langs:
        pct = 100 * b / total
        if len(keep) < cfg["max_trees"] and pct >= cfg["min_share"]:
            keep.append((name, pct))
        else:
            other += pct
    if other > 0:
        keep.append(("Other", other))
    return keep


def pond_window(stats, today: dt.date | None = None):
    """
    52 complete Sunday–Saturday weeks ending on the last Saturday before today
    (UTC). Returns (weeks, end_date) where weeks[c][r] = (date, count).
    Using complete weeks means the picture only shifts once a week when idle.
    """
    today = today or dt.datetime.now(dt.timezone.utc).date()
    end = today - dt.timedelta(days=(today.weekday() - 5) % 7 or 7)   # last Saturday < today
    start = end - dt.timedelta(days=52 * 7 - 1)
    active = stats["active_days"]
    weeks = []
    for c in range(52):
        col = []
        for r in range(7):
            d = start + dt.timedelta(days=c * 7 + r)
            col.append((d, int(active.get(str(d), 0))))
        weeks.append(col)
    return weeks, end


def levels(weeks) -> dict[dt.date, int]:
    """GitHub-style 0–4 levels: quartiles of the non-zero days in the window."""
    counts = sorted(c for col in weeks for _, c in col if c > 0)
    out = {}
    if not counts:
        return {d: 0 for col in weeks for d, _ in col}

    def q(p):
        return counts[min(len(counts) - 1, int(p * (len(counts) - 1) + 0.5))]

    q1, q2, q3 = q(0.25), q(0.5), q(0.75)
    for col in weeks:
        for d, c in col:
            out[d] = 0 if c == 0 else 1 if c <= q1 else 2 if c <= q2 else 3 if c <= q3 else 4
    return out


# --------------------------------------------------------------------------
# Scenery helpers (pure SVG strings)
# --------------------------------------------------------------------------
VALLEY_CSS = """
.ff{animation:ff 4s ease-in-out infinite}
@keyframes ff{0%,100%{opacity:.25}50%{opacity:1}}
.glow{animation:glow 3.2s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.5}50%{opacity:1}}
.tw{animation:tw 5s steps(2) infinite}
@keyframes tw{0%,100%{opacity:1}50%{opacity:.3}}
.drift{animation:drift 9s ease-in-out infinite alternate}
@keyframes drift{from{transform:translate(0,0)}to{transform:translate(18px,-14px)}}
.par1{animation:par 26s ease-in-out infinite alternate}
.par2{animation:par 18s ease-in-out infinite alternate-reverse}
@keyframes par{from{transform:translateX(-6px)}to{transform:translateX(6px)}}
.sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 5s ease-in-out infinite alternate}
@keyframes sway{from{transform:skewX(-2deg)}to{transform:skewX(2deg)}}
.rise{animation:rise 6s linear infinite}
@keyframes rise{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-70px);opacity:0}}
.fall{animation:fall 9s linear infinite}
@keyframes fall{0%{transform:translate(0,0) rotate(0);opacity:0}10%{opacity:1}
 50%{transform:translate(14px,60px) rotate(90deg)}90%{opacity:1}100%{transform:translate(-6px,120px) rotate(180deg);opacity:0}}
.spark{animation:spark 4.5s ease-in-out infinite}
@keyframes spark{0%,70%,100%{opacity:0;transform:scale(.4)}80%{opacity:1;transform:scale(1)}}
.spark{transform-box:fill-box;transform-origin:50% 50%}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

GLOW_DEFS = (
    f'<radialGradient id="glow"><stop offset="0" stop-color="{VERDIGRIS}" stop-opacity=".55"/>'
    f'<stop offset="1" stop-color="{VERDIGRIS}" stop-opacity="0"/></radialGradient>'
    f'<radialGradient id="warm"><stop offset="0" stop-color="{CREAM}" stop-opacity=".45"/>'
    f'<stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></radialGradient>'
)


def starfield(w, h, n, seed, y_max=None) -> str:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rng.randrange(8, w - 8), rng.randrange(8, y_max or h - 8)
        c = rng.choice([DEEP, DEEP, VERDIGRIS, MINT])
        cls = ' class="tw" style="animation-delay:-%.1fs"' % (rng.random() * 5) if i % 3 == 0 else ""
        out.append(f'<rect{cls} x="{x}" y="{y}" width="2" height="2" fill="{c}"/>')
    return "".join(out)


def fireflies(w, h, n, seed, y_min=20) -> str:
    rng = random.Random(seed)
    out = []
    for i in range(n):
        x, y = rng.randrange(30, w - 40), rng.randrange(y_min, h - 30)
        out.append(f'<g class="drift" style="animation-delay:-{rng.random() * 9:.1f}s;'
                   f'animation-duration:{7 + rng.random() * 6:.1f}s">{firefly(x, y, rng.random() * 4)}</g>')
    return "".join(out)


def sparkle(x, y, delay, c=MINT, s=2) -> str:
    """4-point pixel sparkle that pops now and then."""
    return (f'<g class="spark" style="animation-delay:-{delay:.1f}s">'
            f'<rect x="{fmt(x - s / 2)}" y="{fmt(y - 2.5 * s)}" width="{s}" height="{5 * s}" fill="{c}"/>'
            f'<rect x="{fmt(x - 2.5 * s)}" y="{fmt(y - s / 2)}" width="{5 * s}" height="{s}" fill="{c}"/></g>')


def silhouette_ridge(w, base, amp, seed, colour, step=4) -> str:
    """Pixel pine tree-line: overlapping stepped triangles over a low hedge, bottom at `base`."""
    rng = random.Random(seed)
    d = [f"M0 {base}V{base - int(amp * 0.25)}H{w}V{base}Z"]
    x = -10
    while x < w + 10:
        h = int(amp * (0.45 + 0.6 * rng.random()) / step) * step
        half = max(step * 2, int(h * 0.32 / step) * step)
        for k in range(0, h, step):                      # stepped triangle, one row per `step`
            hw = max(step // 2, int(half * (1 - k / h) / (step / 2)) * (step // 2))
            d.append(f"M{x - hw} {base - k - step}h{2 * hw}v{step}h{-2 * hw}z")
        d.append(f"M{x - 1} {base - h - step}h2v{step}h-2z")
        x += rng.randrange(14, 30)
    return f'<path d="{"".join(d)}" fill="{colour}"/>'


def preview_badge(stats, x, y) -> str:
    if not is_preview(stats):
        return ""
    return (f'<text x="{fmt(x)}" y="{fmt(y)}" font-family="\'Segoe UI\', Arial, sans-serif" font-size="10.5" '
            f'font-weight="700" letter-spacing="1" fill="{MINT}" opacity=".75" text-anchor="end">'
            f'PREVIEW DATA · PUBLIC PROFILE PAGE</text>')

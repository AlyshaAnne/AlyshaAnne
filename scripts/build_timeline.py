"""
Build "The Journey So Far" timeline from content/experience.toml:

    content/experience.toml -> assets/timeline/journey.svg
                            -> README.md between <!-- BEGIN/END GENERATED: timeline -->

One continuous SVG: a winding woodland trail runs down the middle, each chapter
has a marker stone on the trail, a pixel illustration on one side and its text
on the other (sides alternate). A tiny Snufkin-inspired wanderer walks the
trail from the first chapter up to today. The README also gets a selectable
text version of every chapter.

Run:  python scripts/build_timeline.py
"""

from __future__ import annotations

import math
import os
import tomllib

from build_badges import inline_skill_badge, skill_badge_size
from build_cards import (
    BASE_CSS, GLOW_DEF, SANS, esc, firefly, leaf_sprig, pixel_text, replace_block,
    svg_open, wrap_pixel, wrap_sans, write,
)
from build_header import SNUFKIN, SNUFKIN_LEGEND
from illustrations import CELL as ILL_CELL, GH as ILL_GH, GW as ILL_GW, render as render_scene
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, font_defs, fmt, sprite_paths, text_width,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
README = os.path.join(ROOT, "README.md")

W = 880
MID = W / 2
TEXT_W = 360
ILL_W, ILL_H = ILL_GW * ILL_CELL, ILL_GH * ILL_CELL     # 376 x 160
TOP_PAD, BOTTOM_PAD, GAP = 70, 110, 64
NODE_DY = 26                                            # marker stone below block top


def trail_x(y: float) -> float:
    """Gentle S-curve of the trail around the centre line."""
    return MID + 22 * math.sin(y / 85)


# --------------------------------------------------------------------------
def text_block(m: dict, number: int, x: float, y: float) -> tuple[list[str], float, str]:
    """Return (svg parts, height, pixel-font chars used)."""
    out, y0 = [], y
    chap = f"CHAPTER {number:02d}"
    out.append(pixel_text(chap, x, y, 2, VERDIGRIS))
    chars = chap
    if m.get("current"):
        nx = x + text_width(chap, 2) + 12
        out.append(f'<rect class="glow" x="{fmt(nx)}" y="{fmt(y - 5)}" width="{fmt(text_width("NOW", 2) + 14)}" '
                   f'height="24" rx="5" fill="{DEEP}" shape-rendering="auto"/>')
        out.append(pixel_text("NOW", nx + 7, y, 2, CREAM))
        chars += "NOW"
    y += 28
    for line in wrap_pixel(m["heading"].upper(), 2.5, TEXT_W):
        out.append(pixel_text(line, x, y, 2.5, CREAM))
        chars += line
        y += 26
    y += 6
    for line in wrap_sans(m["role"], 16, TEXT_W):
        out.append(f'<text x="{fmt(x)}" y="{fmt(y + 13)}" font-family="{SANS}" font-size="16" '
                   f'font-weight="700" fill="{CREAM}">{esc(line)}</text>')
        y += 22
    out.append(f'<text x="{fmt(x)}" y="{fmt(y + 12)}" font-family="{SANS}" font-size="14.5" '
               f'fill="{MINT}">{esc(m["org"])}</text>')
    y += 22
    out.append(f'<text x="{fmt(x)}" y="{fmt(y + 11)}" font-family="{SANS}" font-size="11.5" font-weight="700" '
               f'letter-spacing="1.2" fill="{VERDIGRIS}">{esc(m["period"].upper())}</text>')
    y += 28
    if m.get("description"):
        for line in wrap_sans(m["description"], 14, TEXT_W):
            out.append(f'<text x="{fmt(x)}" y="{fmt(y + 11)}" font-family="{SANS}" font-size="14" '
                       f'fill="{MINT}">{esc(line)}</text>')
            y += 20
        y += 4
    for pt in m.get("points", []):
        out.append(f'<rect x="{fmt(x)}" y="{fmt(y + 5)}" width="6" height="6" fill="{FOREST}"/>'
                   f'<rect x="{fmt(x + 2)}" y="{fmt(y + 3)}" width="2" height="2" fill="{DEEP}"/>')
        for line in wrap_sans(pt, 14, TEXT_W - 16):
            out.append(f'<text x="{fmt(x + 16)}" y="{fmt(y + 11)}" font-family="{SANS}" font-size="14" '
                       f'fill="{MINT}">{esc(line)}</text>')
            y += 20
        y += 4
    y += 8
    bx, by = x, y
    for tag in m.get("tags", []):
        w, h = skill_badge_size(tag, 2)
        if bx > x and bx + w > x + TEXT_W:
            bx, by = x, by + h + 8
        out.append(inline_skill_badge(tag, bx, by, 2))
        bx += w + 8
        chars += tag
    if m.get("tags"):
        y = by + skill_badge_size("X", 2)[1]
    return out, y - y0, chars


def marker(x: float, y: float, number: int, current: bool) -> str:
    label = f"{number:02d}"
    parts = []
    if current:
        parts.append(f'<circle class="glow" cx="{fmt(x)}" cy="{fmt(y)}" r="34" fill="url(#glow)" shape-rendering="auto"/>')
    parts.append(f'<rect x="{fmt(x - 18)}" y="{fmt(y - 18)}" width="36" height="36" rx="8" fill="{DARK}" '
                 f'stroke="{VERDIGRIS if current else FOREST}" stroke-width="3" shape-rendering="auto"/>')
    parts.append(pixel_text(label, x - text_width(label, 2) / 2, y - 7, 2, CREAM))
    return "".join(parts)


def snufkin(scale: float) -> str:
    return sprite_paths(SNUFKIN, SNUFKIN_LEGEND, scale, -len(SNUFKIN[0]) * scale / 2, -len(SNUFKIN) * scale)


# --------------------------------------------------------------------------
def build_svg(milestones: list[dict]) -> str:
    n = len(milestones)
    blocks, chars, y = [], "0123456789", float(TOP_PAD)
    for i, m in enumerate(milestones):
        number = n - i
        text_left = i % 2 == 0
        tx = 24 if text_left else W - 24 - TEXT_W
        parts, th, used = text_block(m, number, tx, y)
        chars += used
        bh = max(th, ILL_H + 20)
        blocks.append((m, number, y, bh, text_left, parts))
        y += bh + GAP
    H = y - GAP + BOTTOM_PAD

    out = [f'<rect width="{W}" height="{fmt(H)}" rx="16" fill="{DARK}"/>']
    # faint stars
    for k in range(40):
        sx, sy = (k * 197) % (W - 40) + 20, (k * 331) % int(H - 40) + 20
        out.append(f'<rect x="{sx}" y="{sy}" width="2" height="2" fill="{DEEP if k % 3 else MEDIUM}"/>')

    # ---- the trail: wide earth path + dashed footprints, fading out at the top (the future)
    pts = [(trail_x(t), t) for t in range(0, int(H - 50), 6)]
    poly = " ".join(f"{fmt(px)},{fmt(py)}" for px, py in pts)
    out.append(f'<polyline points="{poly}" fill="none" stroke="url(#trailfade)" stroke-width="18" '
               f'stroke-linejoin="round" stroke-linecap="round" shape-rendering="auto"/>')
    out.append(f'<polyline points="{poly}" fill="none" stroke="{DEEP}" stroke-width="4" stroke-dasharray="4 10" '
               f'stroke-opacity=".9"/>')
    # grass tufts along the trail edge
    for t in range(60, int(H - 60), 46):
        gx = trail_x(t) + (14 if (t // 46) % 2 else -18)
        out.append(f'<rect x="{fmt(gx)}" y="{t}" width="3" height="5" fill="{FOREST}"/>'
                   f'<rect x="{fmt(gx + 4)}" y="{t + 2}" width="3" height="3" fill="{DEEP}"/>')
    # trailhead at the bottom: a little signpost
    sy = H - 50
    sx = trail_x(sy)
    out.append(f'<rect x="{fmt(sx - 2)}" y="{fmt(sy - 28)}" width="4" height="30" fill="{MEDIUM}"/>'
               f'<rect x="{fmt(sx - 26)}" y="{fmt(sy - 30)}" width="52" height="14" rx="2" fill="{DEEP}"/>'
               + pixel_text("START", sx - text_width("START", 1.4) / 2, sy - 27, 1.4, CREAM))
    chars += "START"

    # ---- chapters
    node_pts = []
    for m, number, by, bh, text_left, parts in blocks:
        ny = by + NODE_DY
        nx = trail_x(ny)
        node_pts.append((nx, ny))
        out += parts
        ix = W - 24 - ILL_W if text_left else 24
        iy = by + max(0, (min(bh, 300) - ILL_H) / 2)
        pc, lights = render_scene(m["illustration"], seed=number * 13 + 5)
        cid = f"ill{number}"
        out.append(f'<clipPath id="{cid}"><rect x="{fmt(ix)}" y="{fmt(iy)}" width="{ILL_W}" height="{ILL_H}" rx="9"/></clipPath>')
        out.append(f'<g clip-path="url(#{cid})">{pc.to_paths(ix, iy)}')
        for k, (gx, gy) in enumerate(lights):
            out.append(f'<circle class="glow" style="animation-delay:-{k * 0.7:.1f}s" cx="{fmt(ix + gx * ILL_CELL + 2)}" '
                       f'cy="{fmt(iy + gy * ILL_CELL + 2)}" r="14" fill="url(#glow)" shape-rendering="auto"/>')
        out.append("</g>")
        out.append(f'<rect x="{fmt(ix)}" y="{fmt(iy)}" width="{ILL_W}" height="{ILL_H}" rx="9" fill="none" '
                   f'stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>')
        out.append(marker(nx, ny, number, bool(m.get("current"))))

    # ---- fireflies in the margins
    for k in range(9):
        fx = 30 + (k * 263) % (W - 60)
        fy = 40 + (k * 389) % int(H - 80)
        out.append(firefly(fx, fy, (k * 0.9) % 4))
    out.append(leaf_sprig(W - 44, 14))
    out.append(leaf_sprig(16, H - 34, flip=True))

    # ---- the wanderer: walks from the trailhead up to the current chapter
    cur = next((i for i, (m, *_r) in enumerate(blocks) if m.get("current")), 0)
    goal_y = node_pts[cur][1] + 64          # feet just below the marker stone
    walk = [(trail_x(t), t) for t in range(int(H - 56), int(goal_y), -6)]
    motion = "M" + " L".join(f"{fmt(px)},{fmt(py)}" for px, py in walk)
    sprite = snufkin(1.6)
    out.append(f'<g class="walker"><g>{sprite}</g>'
               f'<animateMotion dur="26s" repeatCount="indefinite" calcMode="linear" '
               f'keyPoints="0;1;1" keyTimes="0;0.78;1" path="{motion}"/></g>')
    gx, gy = walk[-1]
    out.append(f'<g class="rest" transform="translate({fmt(gx)} {fmt(gy)})">{sprite}</g>')

    css = BASE_CSS + (".rest{display:none}"
                      "@media (prefers-reduced-motion:reduce){.walker{display:none}.rest{display:inline}}")
    defs = (GLOW_DEF
            + f'<linearGradient id="trailfade" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{TOP_PAD + 40}">'
              f'<stop offset="0" stop-color="{MEDIUM}" stop-opacity="0"/>'
              f'<stop offset="1" stop-color="{MEDIUM}"/></linearGradient>'
            + font_defs("".join(sorted(set(chars)))))
    summary = "; ".join(f"Chapter {n - i:02d}, {m['heading']}: {m['role']}, {m['org']}, {m['period']}"
                        for i, m in enumerate(milestones))
    title = "The Journey So Far — woodland adventure timeline"
    desc = (f"A winding pixel-art forest trail with a marker for each chapter, newest first. {summary}. "
            "A small wanderer walks the trail up to the current chapter.")
    return svg_open(W, H, title, desc, css, defs) + "".join(out) + "</svg>\n"


# --------------------------------------------------------------------------
def md_timeline(milestones: list[dict]) -> str:
    n = len(milestones)
    alt = "Woodland adventure timeline, newest first. " + " ".join(
        f"Chapter {n - i:02d} — {m['heading']}: {m['role']}, {m['org']} ({m['period']})."
        for i, m in enumerate(milestones)) + " Full text below."
    lines = [
        "## 🧭 The Journey So Far",
        "",
        "*Every adventure begins somewhere.*",
        "",
        '<p align="center">',
        f'  <img src="./assets/timeline/journey.svg" width="100%" alt="{esc(alt)}" />',
        "</p>",
        "",
        "<details>",
        "<summary><b>📖 Read the journey as text</b> <sub>(easier on small screens)</sub></summary>",
        "",
        "<br>",
        "",
    ]
    for i, m in enumerate(milestones):
        now = " · *current chapter*" if m.get("current") else ""
        lines += [
            f"**Chapter {n - i:02d} — {m['heading']}**{now}",
            f"<br>**{m.get('label', 'Role')}:** {m['role']} · **{'Institution' if m.get('label') == 'Qualification' else 'Company'}:** "
            f"{m['org']} · {m['period']}",
            "",
        ]
        if m.get("description"):
            lines += [m["description"], ""]
        lines += [f"- {p}" for p in m.get("points", [])]
        if m.get("points"):
            lines.append("")
        if m.get("tags"):
            lines += [" · ".join(f"`{t}`" for t in m["tags"]), ""]
    lines += ["</details>", "", '<p align="center"><i>Many more adventures await...</i></p>']
    return "\n".join(lines)


def main():
    with open(os.path.join(ROOT, "content", "experience.toml"), "rb") as f:
        milestones = tomllib.load(f)["milestone"]
    if sum(bool(m.get("current")) for m in milestones) > 1:
        raise SystemExit("only one milestone may have current = true")
    write(os.path.join(ROOT, "assets", "timeline", "journey.svg"), build_svg(milestones))
    print("wrote assets/timeline/journey.svg")
    with open(README, encoding="utf-8") as f:
        readme = f.read()
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(replace_block(readme, "timeline", md_timeline(milestones)))
    print("updated README.md (timeline section only)")


if __name__ == "__main__":
    main()

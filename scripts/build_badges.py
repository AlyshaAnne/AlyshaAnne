"""
Build small pixel-style badges into assets/badges/.

Two visual states, used consistently across the profile:
  * learning  — dashed turquoise border + a little sprout icon
  * skill     — solid forest-green border (used by the Phase 4 skill cards)

Badges are standalone SVGs so they render identically on GitHub's light and
dark themes and keep the README text itself selectable.

Run:  python scripts/build_badges.py
"""

from __future__ import annotations

import os
import re

from pixelkit import (
    CREAM, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, GLYPH_ADV,
    font_defs, fmt, glyph_id, text_width,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "badges")

SCALE = 2          # pixel-font scale -> 14px tall capitals at 1x
H = 30
PAD_L, PAD_R = 30, 12

# A 5x6 sprout drawn in 2px pixels (the "still growing" marker)
SPROUT = [
    "##.##",
    "#####",
    ".###.",
    "..#..",
    "..#..",
    "..#..",
]

LEARNING = ["LLM Applications", "RAG", "LangChain", "LangGraph", "PydanticAI"]


def slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def sprout(x: float, y: float) -> str:
    out = []
    for j, row in enumerate(SPROUT):
        for i, ch in enumerate(row):
            if ch == "#":
                c = FOREST if j < 2 else (VERDIGRIS if j == 2 else DEEP)
                out.append(f'<rect x="{fmt(x + i * 2)}" y="{fmt(y + j * 2)}" width="2" height="2" fill="{c}"/>')
    return "".join(out)


def badge(label: str, kind: str = "learning") -> str:
    tw = text_width(label, SCALE)
    w = PAD_L + tw + PAD_R if kind == "learning" else 12 + tw + 12
    border = (f'stroke="{VERDIGRIS}" stroke-dasharray="4 3"' if kind == "learning"
              else f'stroke="{FOREST}"')
    tx = PAD_L if kind == "learning" else 12
    glyphs = "".join(
        f'<use xlink:href="#{glyph_id(ch)}" transform="translate({fmt(tx + i * GLYPH_ADV * SCALE)} 8) scale({SCALE})"/>'
        for i, ch in enumerate(label) if ch != " "
    )
    title = f"{label} — currently learning" if kind == "learning" else label
    icon = sprout(11, 9) if kind == "learning" else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {fmt(w)} {H}" width="{fmt(w)}" height="{H}" role="img" aria-label="{title}" '
        f'shape-rendering="crispEdges">'
        f'<title>{title}</title>'
        f'<defs>{font_defs(label)}</defs>'
        f'<rect x="1" y="1" width="{fmt(w - 2)}" height="{H - 2}" rx="6" fill="{MEDIUM}" '
        f'{border} stroke-width="2" shape-rendering="auto"/>'
        f'{icon}<g fill="{MINT if kind == "learning" else CREAM}">{glyphs}</g>'
        f'</svg>\n'
    )


SKILL_PAD = 10


def skill_badge_size(label: str, scale: float = SCALE) -> tuple[float, float]:
    """(width, height) of an inline solid skill badge."""
    return SKILL_PAD + text_width(label, scale) + SKILL_PAD, 7 * scale + 14


def inline_skill_badge(label: str, x: float, y: float, scale: float = SCALE) -> str:
    """
    Solid-border "practical experience" badge as an SVG fragment, for embedding
    inside a larger card. The host SVG must include font_defs() for `label`.
    Same visual language as the standalone learning badges, but solid
    forest-green border and cream text (no sprout).
    """
    w, h = skill_badge_size(label, scale)
    glyphs = "".join(
        f'<use xlink:href="#{glyph_id(ch)}" transform="translate('
        f'{fmt(x + SKILL_PAD + i * GLYPH_ADV * scale)} {fmt(y + 7)}) scale({fmt(scale)})"/>'
        for i, ch in enumerate(label) if ch != " "
    )
    return (
        f'<rect x="{fmt(x + 1)}" y="{fmt(y + 1)}" width="{fmt(w - 2)}" height="{fmt(h - 2)}" rx="6" '
        f'fill="{MEDIUM}" stroke="{FOREST}" stroke-width="2" shape-rendering="auto"/>'
        f'<g fill="{CREAM}">{glyphs}</g>'
    )


def main() -> None:
    d = os.path.join(OUT_DIR, "learning")
    os.makedirs(d, exist_ok=True)
    for label in LEARNING:
        p = os.path.join(d, f"{slug(label)}.svg")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(badge(label, "learning"))
        print("wrote", os.path.relpath(p, ROOT))


if __name__ == "__main__":
    main()

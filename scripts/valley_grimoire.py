"""The Adventurer's Grimoire — an ancient open spellbook showing real statistics."""

from __future__ import annotations

import math
import random

from build_cards import SANS, esc, pixel_text, svg_open, wrap_sans
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, PixelCanvas, bayer, font_defs, fmt,
    sprite_paths, text_width,
)
from valley_common import (
    GLOW_DEFS, VALLEY_CSS, fireflies, is_preview, joined_label, plural, preview_badge, silhouette_ridge,
    sparkle, starfield,
)

W, H = 880, 470
PARCH = CREAM        # aged page tone (cream, slightly darker for "ancient")
PARCH_SH = MINT

# 9x9 rune icons, one per statistic
RUNES = {
    "leaf": ["....vv...", "...vvvv..", "..vvwvvv.", ".vvvwvvv.", ".vvwvvvv.", "..vwvvv..", "..wvvv...",
             ".w.......", "w........"],
    "house": ["....d....", "...ddd...", "..ddddd..", ".ddddddd.", "..vvvvv..", "..vwvdv..", "..vvvdv..",
              "..vvvdv..", "........."],
    "merge": [".v.....v.", "vwv...vwv", ".v.....v.", ".v....v..", ".v...v...", ".v..v....", ".vvv.....",
              "vwv......", ".v......."],
    "star": ["....v....", "....v....", "...vwv...", "vvvwwwvvv", ".vvwwwvv.", "..vwwwv..", "..vv.vv..",
             ".vv...vv.", "........."],
    "flame": ["....v....", "...vv....", "...vwv...", "..vwwv.v.", "..vwcwvv.", ".vwccwwv.", ".vwccwv..",
              "..vwwv...", "...dd...."],
    "peak": ["....v....", "...vwv...", "...vwv...", "..vwwwv..", "..vvwvv..", ".vvwwwvv.", ".vwwwwwv.",
             "vvvvvvvvv", "........."],
}
RUNE_LEGEND = {"v": DEEP, "w": VERDIGRIS, "d": MEDIUM, "c": CREAM}

# floating rune glyphs (5x5) drifting around the book
FLOATERS = [
    ["..v..", ".v.v.", "v...v", ".v.v.", "..v.."],
    ["vvvvv", "..v..", "..v..", "..v..", "vvvvv"],
    ["v...v", ".v.v.", "..v..", ".v.v.", "v...v"],
    ["vvv..", "v..v.", "vvv..", "v..v.", "vvv.."],
    ["..v..", "..v..", "vvvvv", "..v..", "..v.."],
]

DIGIT_SCALE = 5
STEP = 8 * DIGIT_SCALE          # glyph height incl. descender row


def roll_number(n: int, x: float, y: float, delay: float, uid: str) -> tuple[str, str]:
    """A number whose digits roll from 0 to their final value. Static state = final value."""
    s = str(n)
    parts, clips = [], []
    for i, ch in enumerate(s):
        d = int(ch)
        dx = x + i * 6 * DIGIT_SCALE
        cid = f"{uid}d{i}"
        clips.append(f'<clipPath id="{cid}"><rect x="{fmt(dx - 1)}" y="{fmt(y - 2)}" width="{6 * DIGIT_SCALE}" '
                     f'height="{7 * DIGIT_SCALE + 3}"/></clipPath>')
        col = "".join(pixel_text(str(k), dx, y + k * STEP, DIGIT_SCALE, DARK) for k in range(10))
        style = f"animation:r{d} {1.2 + 0.25 * i:.2f}s cubic-bezier(.2,.8,.25,1) {delay + 0.1 * i:.2f}s both"
        parts.append(f'<g clip-path="url(#{cid})"><g style="{style}" transform="translate(0 {-d * STEP})">{col}</g></g>')
    return "".join(parts), "".join(clips)


def roll_css() -> str:
    return "".join(f"@keyframes r{d}{{from{{transform:translateY(0)}}to{{transform:translateY({-d * STEP}px)}}}}"
                   for d in range(10))


# --------------------------------------------------------------------------
def book_canvas() -> PixelCanvas:
    """The open book, drawn on a 4px grid: leather cover, parchment pages, spine."""
    pc = PixelCanvas(176, 76, 5)                  # 880 x 380 at 5px cells
    cx = 88
    for x in range(10, 166):
        t = abs(x + 0.5 - cx) / 78                # 0 at spine, 1 at outer edge
        lift = int(4 * math.sin(min(t, 1) * math.pi * 0.9))   # pages curve up from the spine
        top, bottom = 8 - lift + (2 if t < 0.04 else 0), 66 - lift // 2
        # cover (leather) peeking around the pages
        pc.rect(x, top - 2, x + 1, bottom + 4, DEEP if (x // 3) % 2 else MEDIUM)
        for y in range(top, bottom):
            shade = PARCH
            if t < 0.10 and bayer(x, y) < (0.10 - t) * 8:
                shade = PARCH_SH                     # gutter shadow
            if (y - top) < 2 and bayer(x, y) < 0.3:
                shade = PARCH_SH
            pc.px(x, y, shade)
        # page-edge lines at the bottom (stacked pages)
        for k in range(3):
            pc.px(x, bottom + k, PARCH_SH if k % 2 == 0 else PARCH)
    # spine and clasps
    pc.rect(cx - 1, 4, cx + 1, 70, MEDIUM)
    for (x0, y0) in [(8, 4), (8, 64), (162, 4), (162, 64)]:       # metal corner pieces
        pc.rect(x0, y0, x0 + 6, y0 + 6, VERDIGRIS)
        pc.rect(x0 + 1, y0 + 1, x0 + 5, y0 + 5, MINT)
        pc.px(x0 + 3, y0 + 3, VERDIGRIS)
    # faint ornamental border on each page
    for x in list(range(16, 82, 2)) + list(range(96, 160, 2)):
        for y in (12, 62):
            if pc.get(x, y) == PARCH:
                pc.px(x, y, PARCH_SH)
    return pc


def lectern_and_garden(rng) -> str:
    """Carved lectern wrapped in vines, moss, mushrooms and hanging lanterns."""
    pc = PixelCanvas(220, 30, 4)                  # bottom strip, y 350..470
    # lectern column + base
    pc.rect(98, 0, 122, 26, MEDIUM)
    pc.rect(100, 0, 103, 26, DEEP)
    pc.rect(88, 24, 132, 30, MEDIUM)
    pc.rect(88, 24, 132, 25, DEEP)
    # vines spiralling up the column
    for y in range(0, 26):
        x = 98 + int(11 + 11 * math.sin(y / 3.2))
        pc.px(x, y, FOREST)
        if y % 4 == 0:
            pc.px(x + 1, y, VERDIGRIS)
            pc.px(x - 1, y - 1, FOREST)
    # mossy ground
    for x in range(220):
        h = 3 + int(2 * math.sin(x / 9)) + (1 if bayer(x, 0) < 0.4 else 0)
        for y in range(30 - h, 30):
            pc.px(x, y, DEEP if y > 30 - h else FOREST)
    # mushrooms
    for (mx, my, big) in [(30, 24, 1), (36, 26, 0), (178, 25, 1), (186, 27, 0), (78, 26, 0), (140, 26, 0)]:
        w = 6 if big else 4
        pc.rect(mx + w // 2 - 1, my, mx + w // 2 + 1, my + 4, CREAM)
        pc.rect(mx, my - 2, mx + w, my, VERDIGRIS)
        pc.rect(mx + 1, my - 3, mx + w - 1, my - 2, VERDIGRIS)
        pc.px(mx + 1, my - 2, MINT)
    return pc.to_paths(0, 350)


def build(stats: dict) -> str:
    rng = random.Random(11)
    chars = set("0123456789")
    out = [f'<rect width="{W}" height="{H}" rx="16" fill="{DARK}"/>', starfield(W, H, 46, 3, y_max=160)]
    # layered woodland behind the book (parallax)
    out.append(f'<g class="par1">{silhouette_ridge(W + 20, 300, 70, 2, MEDIUM)}</g>')
    out.append(f'<g class="par2" opacity=".6">{silhouette_ridge(W + 20, 360, 50, 5, MEDIUM)}</g>')
    # title ribbon
    title = "THE ADVENTURER'S GRIMOIRE"
    chars |= set(title)
    tw = text_width(title, 2.5)
    out.append(f'<rect x="{fmt((W - tw) / 2 - 18)}" y="16" width="{fmt(tw + 36)}" height="34" rx="6" fill="{MEDIUM}" '
               f'stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>')
    out.append(pixel_text(title, (W - tw) / 2, 24, 2.5, CREAM))

    # book
    out.append(f'<circle class="glow" cx="{W / 2}" cy="230" r="330" fill="url(#glow)" opacity=".5" shape-rendering="auto"/>')
    out.append(lectern_and_garden(rng))
    out.append(f'<g transform="translate(0 0)">{book_canvas().to_paths(0, 46)}</g>')
    # page illumination (slow breathing light on the parchment)
    out.append(f'<ellipse class="glow" style="animation-duration:6s" cx="{W / 2}" cy="210" rx="300" ry="120" '
               f'fill="url(#warm)" opacity=".5" shape-rendering="auto"/>')
    # bookmarks hanging below the book
    for i, (bx, c) in enumerate([(300, VERDIGRIS), (318, FOREST), (566, MINT)]):
        out.append(f'<g class="sway" style="animation-duration:{3.5 + i * 0.7:.1f}s;transform-origin:50% 0%">'
                   f'<rect x="{bx}" y="372" width="10" height="{46 + i * 8}" fill="{c}"/>'
                   f'<path d="M{bx} {418 + i * 8}h10v8l-5-5l-5 5z" fill="{c}"/></g>')

    # hanging branches with lanterns at both sides
    for lx, flip in [(26, False), (W - 26, True)]:
        bx = 0 if not flip else W - 120
        out.append(f'<rect x="{bx}" y="54" width="120" height="6" fill="{MEDIUM}"/>'
                   f'<rect x="{bx}" y="52" width="120" height="2" fill="{DEEP}"/>')
        for k in range(6):
            out.append(f'<rect x="{bx + 8 + k * 19}" y="{60 + (k % 2) * 3}" width="4" height="{8 + (k % 3) * 5}" fill="{FOREST}"/>')
        out.append(f'<rect x="{lx - 1}" y="60" width="2" height="26" fill="{DEEP}"/>')
        out.append(f'<circle class="glow" cx="{lx}" cy="98" r="40" fill="url(#warm)" shape-rendering="auto"/>')
        out.append(sprite_paths(["..kk..", ".kddk.", "kdccdk", "kdcwdk", "kdccdk", ".kddk.", "..kk.."],
                                {"k": DARK, "d": DEEP, "c": CREAM, "w": MINT}, 4, lx - 12, 84))
    # floating runes + rising sparks
    for i in range(9):
        fx = rng.choice([rng.randrange(6, 40), rng.randrange(836, 868)])
        fy = rng.randrange(150, 330)
        rows = FLOATERS[i % len(FLOATERS)]
        out.append(f'<g class="rise" style="animation-delay:-{i * 0.7:.1f}s;animation-duration:{6 + i % 3}s">'
                   f'{sprite_paths(rows, {"v": VERDIGRIS}, 2, fx, fy)}</g>')
    # statistics: three per page
    contrib = stats["contributions_total"]
    priv = stats.get("private_anonymised")
    if priv:
        contrib_note = f"all-time since {joined_label(stats)} · incl. {priv} private (anonymised)"
    elif priv == 0:
        contrib_note = f"all-time since {joined_label(stats)} · public"
    else:
        contrib_note = f"all-time since {joined_label(stats)}"
    st = stats["streak"]
    items = [
        ("leaf", "CONTRIBUTIONS", contrib, contrib_note),
        ("house", "PUBLIC REPOS", stats["public_repos"], "owned, non-fork"),
        ("merge", "PULL REQUESTS", stats["pull_requests"], "public, all-time"),
        ("star", "STARS EARNED", stats["stars"], "across public repositories"),
        ("flame", "CURRENT STREAK", st["current"], f"{'day' if st['current'] == 1 else 'days'} in a row (UTC)"),
        ("peak", "LONGEST STREAK", st["longest"], f"{'day' if st['longest'] == 1 else 'days'}, since {joined_label(stats)}"),
    ]
    clips = []
    for i, (rune, label, value, note) in enumerate(items):
        page, row = divmod(i, 3)
        px = 108 + page * 384
        py = 104 + row * 84
        chars |= set(label)
        # rune medallion
        out.append(f'<circle cx="{px + 18}" cy="{py + 22}" r="21" fill="{PARCH_SH}" shape-rendering="auto"/>')
        out.append(f'<circle class="glow" style="animation-delay:-{i * 0.6:.1f}s" cx="{px + 18}" cy="{py + 22}" r="21" '
                   f'fill="none" stroke="{VERDIGRIS}" stroke-width="2" shape-rendering="auto"/>')
        out.append(sprite_paths(RUNES[rune], RUNE_LEGEND, 3, px + 5, py + 9))
        out.append(pixel_text(label, px + 52, py, 2, DEEP))
        num, clip = roll_number(int(value), px + 52, py + 22, 0.3 + i * 0.25, f"n{i}")
        out.append(num)
        clips.append(clip)
        nx = px + 52 + len(str(value)) * 6 * DIGIT_SCALE + 10
        for k, line in enumerate(wrap_sans(note, 12.5, px + 336 - nx)[:3]):
            out.append(f'<text x="{nx}" y="{py + 36 + k * 15}" font-family="{SANS}" font-size="12.5" '
                       f'font-style="italic" fill="{MEDIUM}">{esc(line)}</text>')

    for i in range(12):
        sx, sy = rng.randrange(150, 730), rng.randrange(120, 330)
        out.append(sparkle(sx, sy, i * 0.4, MINT if i % 2 else CREAM, 1.5))
    out.append(fireflies(W, H, 7, 21, y_min=60))
    out.append(preview_badge(stats, W - 20, 12))

    title_txt = "The Adventurer's Grimoire — GitHub statistics"
    desc = (f"An ancient open spellbook on a vine-wrapped lectern. Contributions: {contrib} ({contrib_note}). "
            f"Public repositories: {stats['public_repos']}. Pull requests: {stats['pull_requests']}. "
            f"Stars earned: {stats['stars']}. Current streak: {plural(st['current'], 'day')}. Longest streak: {plural(st['longest'], 'day')}."
            + (" Preview data from the public profile page." if is_preview(stats) else ""))
    css = VALLEY_CSS + roll_css()
    defs = GLOW_DEFS + "".join(clips) + font_defs("".join(sorted(chars)))
    return svg_open(W, H, title_txt, desc, css, defs) + "".join(out) + "</svg>\n"

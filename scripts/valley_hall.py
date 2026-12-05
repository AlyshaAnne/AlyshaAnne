"""The Hall of Achievements — collectible enchanted artefacts on mossy pedestals."""

from __future__ import annotations

import datetime as dt

from build_cards import SANS, esc, pixel_text, svg_open, wrap_pixel, wrap_sans
from pixelkit import CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, font_defs, fmt, sprite_paths, text_width
from valley_common import GLOW_DEFS, MONTHS, VALLEY_CSS, metrics, sparkle, unlock_date

W, H = 200, 272

# 16x16 artefacts. k outline · m medium · d deep · f forest · v verdigris · w mint · c cream
ICONS = {
    "footprints": [
        "................", ".........c.c.c..", "................", "..........ccc...",
        ".........cwwwc..", ".........cwwwc..", "..c.c.c...cwc...", "...........c....",
        "...ccc..........", "..cwwwc.........", "..cwwwc.........", "...cwc..........",
        "....c...........", ".mmmmmmmmmmmmmm.", "mfdffdfffdffdffm", ".mmmmmmmmmmmmmm."],
    "books": [
        "......wvw.......", ".......w........", "..kkkkkkkkkkkk..", "..kvvvvvvvvvck..",
        ".kkkkkkkkkkkkk..", ".kffffffffffck..", "..kkkkkkkkkkkkk.", "..kccccccccccwk.",
        ".kkkkkkkkkkkkk..", ".kddddddddddwk..", "..kkkkkkkkkkkkk.", "..kwwwwwwwwwwck.",
        ".kkkkkkkkkkkkkk.", "................", "................", "................"],
    "treehouse": [
        "......ffff......", "....ffvvffff....", "...ffvffffffv...", "..fffkkkkkfffv..",
        "..ffkmmmmkffff..", "...fkmwcmkfff...", "....kmccmk......", "....kmmmmk......",
        "....kkkkkk......", "......dd........", "......dd..d.....", "......dddd......",
        "......dd........", ".....dddd.......", "..ffddddddff....", ".ffffffffffffff."],
    "lantern": [
        "......kkkk......", ".....k....k.....", ".....k....k.....", "....kkkkkkkk....",
        "....kddddddk....", "....kdwccwdk....", "....kwccccwk....", "....kwcvvcwk....",
        "....kwcvvcwk....", "....kdwccwdk....", "....kddddddk....", "....kkkkkkkk....",
        ".....kkkkkk.....", "................", "..f.f.....f.f...", ".ffffffffffffff."],
    "flame": [
        ".......v........", "......vv....v...", "......vwv..vv...", ".....vwwv.vwv...",
        "....vvwcwvvwv...", "...vwwccwwwwv...", "...vwcccccwwv...", "....vwcccwwv....",
        "..kkkkkkkkkkkk..", "..kddddddddddk..", "...kddwddwddk...", "....kddddddk....",
        ".....kkkkkk.....", "......kddk......", ".....kkkkkk.....", "...ffffffffff..."],
    "jar": [
        "....dddddddd....", "....dwwwwwwd....", ".....kkkkkk.....", "....k......k....",
        "...k..c.....k...", "...k.......vk...", "...k..v.....k...", "...k....c...k...",
        "...kw.......k...", "...k...v..c.k...", "...kw.......k...", "...k..c..v..k...",
        "....kkkkkkkk....", "................", "................", "................"],
    "chest": [
        "...c.......c....", "..ccc..c..ccc...", "...c..ccc..c....", ".kkkkkkkkkkkkkk.",
        ".kddddddddddddk.", ".kwvcwvcwvcwvwk.", ".kkkkkkkkkkkkkk.", ".kddddwwwwddddk.",
        ".kddddwkkwddddk.", ".kddddwwwwddddk.", ".kddddddddddddk.", ".kkkkkkkkkkkkkk.",
        "................", "................", "................", "................"],
}
LIT = {"k": DARK, "m": MEDIUM, "d": DEEP, "f": FOREST, "v": VERDIGRIS, "w": MINT, "c": CREAM}
DIM = {"k": DARK, "m": DARK, "d": DARK, "f": DEEP, "v": DEEP, "w": DEEP, "c": DEEP}
LOCK = ["..www..", ".w...w.", ".w...w.", "wwwwwww", "wdddddw", "wddkddw", "wdddddw", "wwwwwww"]
VINE = [(0, 0), (1, 1), (2, 1), (3, 2), (4, 3), (5, 3), (6, 4), (7, 5), (8, 5), (9, 6), (10, 7), (11, 7),
        (12, 8), (13, 9), (14, 9), (15, 10)]


def fmt_date(s: str) -> str:
    d = dt.date.fromisoformat(s)
    return f"{d.day} {MONTHS[d.month - 1].title()} {d.year}"


def artefact(a: dict, stats: dict) -> tuple[str, dict]:
    m = metrics(stats)
    value = m[a["metric"]]
    unlocked = value >= a["threshold"]
    when = unlock_date(stats, a["metric"], a["threshold"]) if unlocked else None
    chars = set()
    out = [f'<rect width="{W}" height="{H}" rx="14" fill="{DARK}"/>']
    # stone alcove with moss along the arch
    out.append(f'<path d="M34 150V76A66 54 0 0 1 166 76V150Z" fill="{MEDIUM}"/>')
    for k, x in enumerate(range(40, 162, 8)):
        y = 76 - int(46 * (1 - ((x - 100) / 66) ** 2) ** 0.5)
        out.append(f'<rect x="{x}" y="{y - 2}" width="6" height="4" fill="{FOREST if k % 2 else DEEP}"/>')
    icon = sprite_paths(ICONS[a["icon"]], LIT if unlocked else DIM, 5, 60, 54)
    if unlocked:
        # layered magical light: wide halo + bright core, then the artefact gently levitating
        out.append(f'<circle class="glow" style="animation-duration:4s" cx="100" cy="94" r="84" fill="url(#glow)" '
                   f'shape-rendering="auto"/>')
        out.append(f'<circle class="glow" style="animation-delay:-1.6s;animation-duration:2.6s" cx="100" cy="94" r="44" '
                   f'fill="url(#warm)" shape-rendering="auto"/>')
        for k, mx in enumerate((70, 96, 118, 134)):          # motes rising from the artefact
            out.append(f'<rect class="rise" style="animation-delay:-{k * 1.4:.1f}s;animation-duration:{5 + k % 2}s" '
                       f'x="{mx}" y="{120 - k * 6}" width="2" height="2" fill="{MINT if k % 2 else CREAM}"/>')
        out.append(f'<g class="float">{icon}</g>')
    else:
        out.append(icon)
    if not unlocked:
        # enchanted vines across the artefact + a padlock
        vine = "".join(f'<rect x="{58 + x * 5.4:.1f}" y="{70 + y * 5}" width="5" height="4" fill="{FOREST}"/>'
                       for x, y in VINE)
        leaves = "".join(f'<rect x="{62 + x * 5.4:.1f}" y="{64 + y * 5}" width="4" height="3" fill="{DEEP}"/>'
                         for x, y in VINE[2::4])
        out.append(f'<g opacity=".85">{vine}{leaves}</g>')
        out.append(sprite_paths(LOCK, {"w": MINT, "d": DEEP, "k": DARK}, 3, 128, 110))
    # pedestal
    out.append(f'<rect x="56" y="134" width="88" height="16" fill="{DEEP}"/>'
               f'<rect x="56" y="134" width="88" height="3" fill="{FOREST}"/>'
               f'<rect x="48" y="148" width="104" height="6" fill="{MEDIUM}"/>')
    # name, rule, status
    y = 166
    for line in wrap_pixel(a["name"].upper(), 1.5, W - 20)[:2]:
        chars |= set(line)
        out.append(pixel_text(line, (W - text_width(line, 1.5)) / 2, y, 1.5, CREAM if unlocked else MINT))
        y += 16
    y += 4
    for line in wrap_sans(a["rule"], 11.5, W - 24)[:2]:
        out.append(f'<text x="{W / 2}" y="{y + 9}" text-anchor="middle" font-family="{SANS}" font-size="11.5" '
                   f'fill="{MINT}" opacity="{1 if unlocked else .75}">{esc(line)}</text>')
        y += 15
    y = max(y + 6, 224)
    if unlocked:
        label = "UNLOCKED"
        chars |= set(label)
        out.append(pixel_text(label, (W - text_width(label, 1.5)) / 2, y, 1.5, VERDIGRIS))
        if when:
            out.append(f'<text x="{W / 2}" y="{y + 30}" text-anchor="middle" font-family="{SANS}" font-size="11" '
                       f'fill="{MINT}">{fmt_date(when)}</text>')
        for i, (sx, sy) in enumerate([(52, 62), (150, 74), (140, 40), (62, 116), (156, 118), (100, 34)]):
            out.append(sparkle(sx, sy, i * 0.75, CREAM if i % 2 else MINT, 2 if i < 3 else 1.5))
        border = VERDIGRIS
        # illuminated frame: pulsing inner light + corner gems
        out.append(f'<rect class="glow" x="4" y="4" width="{W - 8}" height="{H - 8}" rx="11" fill="none" '
                   f'stroke="{VERDIGRIS}" stroke-opacity=".45" stroke-width="3" shape-rendering="auto"/>')
        for gx, gy in [(10, 10), (W - 16, 10), (10, H - 16), (W - 16, H - 16)]:
            out.append(f'<rect x="{gx + 2}" y="{gy}" width="2" height="6" fill="{MINT}"/>'
                       f'<rect x="{gx}" y="{gy + 2}" width="6" height="2" fill="{MINT}"/>')
    else:
        frac = max(0.0, min(1.0, value / a["threshold"]))
        out.append(f'<rect x="30" y="{y}" width="140" height="8" rx="2" fill="{MEDIUM}"/>'
                   f'<rect x="30" y="{y}" width="{fmt(max(2, 140 * frac))}" height="8" rx="2" fill="{FOREST}"/>')
        out.append(f'<text x="{W / 2}" y="{y + 28}" text-anchor="middle" font-family="{SANS}" font-size="12" '
                   f'fill="{MINT}">{value:,} / {a["threshold"]:,}</text>')
        border = DEEP
    out.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13" fill="none" stroke="{border}" '
               f'stroke-width="2" shape-rendering="auto"/>')

    status = (f"Unlocked{' on ' + fmt_date(when) if when else ''}" if unlocked
              else f"Locked — progress {value:,} of {a['threshold']:,}")
    info = {"name": a["name"], "rule": a["rule"], "unlocked": unlocked, "value": value,
            "threshold": a["threshold"], "when": when, "status": status}
    desc = f"Achievement artefact: {a['name']} — {a['rule']}. {status}."
    css = VALLEY_CSS + ".float{animation:float 3.6s ease-in-out infinite alternate}"         "@keyframes float{from{transform:translateY(1.5px)}to{transform:translateY(-3px)}}"
    svg = (svg_open(W, H, f"{a['name']} — {status}", desc, css, GLOW_DEFS + font_defs("".join(sorted(chars))))
           + "".join(out) + "</svg>\n")
    return svg, info

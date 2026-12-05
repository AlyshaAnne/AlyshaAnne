"""
Build assets/header/banner.svg — the illustrated, animated profile header.

Scene: a pixel-storybook valley at night. A lakeside camp with a tent and a
turquoise "spirit" campfire; original fan-art interpretations of Moomin and
Snufkin sitting by the fire; Big Bald on a lily pad; drifting fireflies; a
moon over misty cliffs; and a firefly constellation wired like a small neural
network ("the forest is the network").

All animation is CSS inside the SVG (works when GitHub serves the SVG via
<img>), and everything stops under prefers-reduced-motion. No JS, no external
fonts or images.

Run:  python scripts/build_header.py
"""

from __future__ import annotations

import os
import random

from pixelkit import (
    BB_BLACK, BB_BROWN, BB_CREAM, BB_LIME, CREAM, DARK, DEEP, FOREST, MEDIUM,
    MINT, VERDIGRIS, GLYPH_ADV, PixelCanvas, bayer, font_defs, fmt, glyph_id,
    sprite_paths, text_width,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "header", "banner.svg")

CELL = 4
GW, GH = 300, 135            # grid size in cells
W, H = GW * CELL, GH * CELL  # 1200 x 540 SVG units

rng = random.Random(20261205)


# ==========================================================================
# Sprites
# ==========================================================================
# Moomin-inspired troll, original pixel interpretation, side view facing right.
MOOMIN = [
    ".......kk...kk..........",
    "......kWWk.kWWk.........",
    "......kWWWkWWWk.........",
    ".....kWWWWWWWWWkk.......",
    "....kWWWWWWWWWWWWkkk....",
    "....kWWWWWWWWkkWWWWWkk..",
    "...kWWWWWWWWWkkWWWWWWWk.",
    "...kWWWWWWWWWkkWWWWWWWWk",
    "...kWWWWWWWWWWWWWWWWWWWk",
    "...kmWWWWWWWWWWWWWWWWWWk",
    "...kmWWWWWWWWWWWWWWWWWk.",
    "....kmWWWWWWWWWWWWWWkk..",
    "....kmmWWWWWWWkkkkkk....",
    "...kmmWWWWWWWWWk........",
    "..kmmWWWWWWWWWWWk.......",
    "..kmWWWWWWWWWkWWWk......",
    ".kmmWWWWWWWWkWWWWk......",
    ".kmmWWWWWWWWWkkkk.......",
    "kkmmWWWWWWWWWWWWk.......",
    "kWkmmWWWWWWWWWWWWkk.....",
    ".kkkmmWWWWWWWWWWWWWk....",
    "....kkkkkkkkkkkkkkkk....",
]
MOOMIN_LEGEND = {"k": DARK, "W": CREAM, "m": MINT}

# Snufkin-inspired wanderer, original pixel interpretation, facing left,
# sitting on a log and playing a harmonica.
SNUFKIN = [
    "...........k......",
    "..........kgk.....",
    ".........kggk.....",
    ".........kgggk....",
    "........kggggk....",
    "........kgggggk.f.",
    ".......kggggggkf..",
    ".......kgggggggk..",
    "......kddddddddk..",
    ".kkkkkgggggggggkkk",
    "kgggggggggggggggk.",
    ".kkkkkkWWWWkkkkk..",
    "......kWWWWWk.....",
    "....kWhkWWWWk.....",
    "....kWhWWWWk......",
    ".....kdggggggk....",
    "....kgdgggggggk...",
    "...kgggdggggggk...",
    "...kggdgggggggk...",
    "...kggdggggggggk..",
    "...kgggdgggggggk..",
    "...kkkkkkkkkkkkk..",
    "....kgk...kgk.....",
    "...kkgk..kkgk.....",
    "..kkkk..kkkk......",
]
SNUFKIN_LEGEND = {"k": DARK, "g": FOREST, "d": DEEP, "W": CREAM, "f": MINT, "h": VERDIGRIS}

# Tiny Big Bald cameo (the About Me section gets the full-size mascot).
BIGBALD_MINI = [
    "...l.......l...",
    "..lkkW...Wkkl..",
    ".gWkkgglggkkWg.",
    "gggggggllgggggg",
    "gbbggggllggggbg",
    "ggggbgggggbbggg",
    "bgggggggggggggb",
    "gbbbbbbbbbbbbbg",
    ".ccccccccccccc.",
    "cc.ccccccccc.cc",
]
BIGBALD_MINI_LEGEND = {
    "l": BB_LIME, "W": BB_CREAM, "k": BB_BLACK, "g": VERDIGRIS,
    "b": BB_BROWN, "c": BB_CREAM,
}

FIRE_FRAMES = [
    [
        "....o....",
        "...oo....",
        "...oco...",
        "..occo.o.",
        "..occco..",
        ".occmcoo.",
        ".ocmmmco.",
        ".ocmWmco.",
        "ocmWWWmco",
        ".ocmWmco.",
    ],
    [
        ".....o...",
        "....oo...",
        ".o.oco...",
        "..occo...",
        "..occco..",
        ".oocmcco.",
        ".ocmmmco.",
        ".ocmWmco.",
        "ocmWWWmco",
        ".ocmWmco.",
    ],
    [
        "...o.....",
        "...oo..o.",
        "..ocoo...",
        "..occo...",
        ".occcco..",
        ".ocmmco..",
        ".ocmmmco.",
        ".ocmWmco.",
        "ocmWWWmco",
        ".ocmWmco.",
    ],
]
FIRE_LEGEND = {"o": FOREST, "c": VERDIGRIS, "m": MINT, "W": CREAM}

NOTE = [
    "..##",
    "..#.",
    "..#.",
    "###.",
    "##..",
]


# ==========================================================================
# Static scene
# ==========================================================================
def build_scene() -> PixelCanvas:
    import math
    pc = PixelCanvas(GW, GH, CELL)

    # --- sky: solid night, a narrow dithered glow band at the horizon ---
    pc.rect(0, 0, GW, GH, DARK)
    for y in range(52, 80):
        t = (y - 52) / 28.0 * 0.32
        for x in range(GW):
            if bayer(x, y) < t:
                pc.px(x, y, MEDIUM)

    # --- static stars (kept away from the text block) ---
    for _ in range(60):
        x, y = rng.randrange(GW), rng.randrange(0, 64)
        if x < 185 and y < 74:
            continue
        pc.px(x, y, rng.choice([DEEP, DEEP, DEEP, VERDIGRIS, MINT]))

    # --- moon: halo rings + disc + craters ---
    mx, my = 268, 24
    pc.ring(mx, my, 13, 19, MEDIUM, dither=0.5)
    pc.ring(mx, my, 11, 14, DEEP, dither=0.5)
    pc.ellipse(mx, my, 11, 11, CREAM)
    for y in range(my - 12, my + 13):
        for x in range(mx - 12, mx + 13):
            if pc.get(x, y) == CREAM:
                d = ((x + 0.5 - (mx + 3)) ** 2 + (y + 0.5 - (my - 3)) ** 2) ** 0.5
                if d > 12:
                    pc.px(x, y, MINT)
    for cx, cy, r in [(264, 20, 2.2), (271, 28, 1.6), (261, 29, 1.2), (273, 18, 1.1)]:
        pc.ellipse(cx, cy, r, r, MINT)

    # --- distant mountains, moonlit on their right-facing slopes ---
    tops = []
    pts = [(-4, 84), (14, 76), (30, 82), (48, 75), (66, 81), (84, 77), (104, 83),
           (124, 76), (146, 82), (166, 75), (188, 80), (208, 74), (228, 79),
           (246, 72), (262, 77), (280, 70), (304, 78)]
    for x in range(GW):
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if x1 <= x < x2:
                t = (x - x1) / (x2 - x1)
                t = t * t * (3 - 2 * t)  # smoothstep -> rounded hills
                tops.append(y1 + (y2 - y1) * t)
                break
    for x in range(GW):
        top = int(round(tops[x]))
        pc.rect(x, top, x + 1, 100, MEDIUM)
        lit = x + 1 < GW and tops[x + 1] > tops[x] + 0.05
        if lit:
            for y in range(top, min(100, top + 14)):
                if bayer(x, y) < 1.0 - (y - top) / 14.0:
                    pc.px(x, y, DEEP)
            pc.px(x, top, VERDIGRIS if bayer(x, top) < 0.35 else DEEP)
        else:
            pc.px(x, top, DEEP if bayer(x, top) < 0.5 else MEDIUM)

    # low mist hugging the valley floor
    for y in range(90, 98):
        for x in range(GW):
            if pc.get(x, y) == MEDIUM and bayer(x, y) < (y - 90) / 8 * 0.5:
                pc.px(x, y, DEEP)

    # --- far shore treeline ---
    x = -2
    while x < GW + 4:
        if rng.random() < 0.35:  # little pine
            h = rng.randrange(5, 10)
            for i in range(h):
                half = int((h - i) / 3)
                pc.rect(x - half, 99 - i, x + half + 1, 100 - i, DARK)
            x += rng.uniform(3, 5)
        else:
            r = rng.uniform(2.5, 4.5)
            pc.ellipse(x, 97, r, r * 1.1, DARK)
            x += rng.uniform(3, 5.5)
    pc.rect(0, 97, GW, 101, DARK)

    # --- lake: dark water with clean ripple lines ---
    pc.rect(0, 101, GW, GH, DARK)
    for y in range(103, GH, 2):
        for _ in range(3):
            x = rng.randrange(150, GW - 4)
            ln = rng.randrange(3, 10)
            for i in range(ln):
                pc.px(x + i, y, MEDIUM)
    for _ in range(10):
        x, y = rng.randrange(170, GW - 10), rng.randrange(104, GH)
        for i in range(rng.randrange(2, 5)):
            pc.px(x + i, y, DEEP)

    # --- meadow on the left bank ---
    shore = [(0, 100), (60, 100), (110, 101), (140, 103), (162, 107), (180, 113),
             (192, 120), (198, 128), (200, GH), (0, GH)]
    pc.poly(shore, MEDIUM)
    # shoreline edge (wet bank catching light)
    for y in range(101, GH):
        xs = [x for x in range(0, 205) if pc.get(x, y) == MEDIUM]
        if xs:
            e = max(xs)
            pc.px(e, y, DEEP)
            pc.px(e + 1, y, VERDIGRIS if y % 3 == 0 else DEEP)
    # firelit patch of ground around the campfire
    pc.ellipse(112, 119, 26, 7, DEEP, dither=0.28)
    pc.ellipse(112, 119, 16, 4.5, DEEP, dither=0.55)

    # grass tufts, wildflowers, forked sprouts
    for _ in range(90):
        x, y = rng.randrange(0, 196), rng.randrange(103, 130)
        if pc.get(x, y) not in (MEDIUM, DEEP):
            continue
        pc.px(x, y, DEEP)
        pc.px(x - 1, y - 1, DEEP)
        pc.px(x + 1, y - 1, DEEP)
    for _ in range(24):
        x, y = rng.randrange(2, 192), rng.randrange(105, 129)
        if pc.get(x, y) in (MEDIUM, DEEP):
            pc.px(x, y, CREAM)
            pc.px(x, y + 1, FOREST)
    for _ in range(12):
        x, y = rng.randrange(4, 190), rng.randrange(106, 129)
        if pc.get(x, y) in (MEDIUM, DEEP):
            pc.px(x, y, FOREST)
            pc.px(x, y - 1, FOREST)
            pc.px(x - 1, y - 2, FOREST)
            pc.px(x + 1, y - 2, FOREST)

    # --- storybook round trees: layered blobs, light from the upper right ---
    def round_tree(cx, base, trunk_h, r, light=1):
        pc.rect(cx - 1, base - trunk_h, cx + 2, base, DARK)
        pc.px(cx - 2 * light, base - trunk_h + 3, DARK)
        pc.px(cx - 3 * light, base - trunk_h + 2, DARK)
        pc.px(cx + 2 * light, base - trunk_h + 5, DARK)
        cy = base - trunk_h - r * 0.55
        lobes = [(0, 0, 1.0), (-0.7, 0.3, 0.68), (0.72, 0.25, 0.7),
                 (-0.35, -0.55, 0.62), (0.38, -0.5, 0.6)]
        for bx, by, s in lobes:   # shadow mass
            pc.ellipse(cx + bx * r, cy + by * r, r * s, r * s * 0.92, MEDIUM)
        for bx, by, s in lobes:   # mid tone, offset toward the light
            pc.ellipse(cx + bx * r + light * r * 0.12, cy + by * r - r * 0.12,
                       r * s * 0.82, r * s * 0.75, DEEP)
        for bx, by, s in lobes[2:]:  # highlights
            pc.ellipse(cx + bx * r + light * r * 0.25, cy + by * r - r * 0.25,
                       r * s * 0.42, r * s * 0.34, FOREST)
        for _ in range(int(r * 1.6)):  # leaf dabs
            a = rng.uniform(0, 6.283)
            rr = rng.uniform(0.2, 0.9) * r
            x = int(cx + math.cos(a) * rr)
            y = int(cy + math.sin(a) * rr * 0.85)
            if pc.get(x, y) == DEEP:
                pc.px(x, y, FOREST)
            elif pc.get(x, y) == MEDIUM:
                pc.px(x, y, DARK)

    round_tree(22, 120, 16, 15)
    round_tree(48, 107, 9, 8)
    round_tree(158, 105, 12, 11, light=-1)

    # pines on the far left edge
    def pine(cx, base, h, w):
        for i in range(h):
            y = base - i
            tier = (i % 6) / 6.0
            half = int((w / 2) * (1 - i / h) * (0.7 + 0.3 * (1 - tier)))
            pc.rect(cx - half, y, cx + half + 1, y + 1, DARK)
            if half > 1:
                pc.px(cx + half, y, MEDIUM)
        pc.rect(cx, base, cx + 1, base + 3, DARK)

    pine(4, 126, 44, 14)

    # --- teardrop shrub (lantern fruit glows are animated overlays) ---
    pc.ellipse(34, 120, 6, 7.5, MEDIUM)
    pc.poly([(28.5, 117), (34, 102), (39.5, 117)], MEDIUM)
    pc.ellipse(35.5, 117, 3.5, 6, DEEP)
    pc.poly([(33, 113), (35, 104), (38.5, 115)], DEEP)
    pc.rect(33, 126, 35, 129, DARK)

    # --- tent (A-frame, lit on the fire side) ---
    tx, tb = 66, 114
    pc.poly([(tx - 15, tb), (tx, tb - 21), (tx + 15, tb)], DEEP)
    pc.poly([(tx, tb - 21), (tx + 15, tb), (tx + 1, tb)], FOREST)
    pc.poly([(tx - 5, tb), (tx + 1, tb - 12), (tx + 6, tb)], DARK)
    for i in range(13):
        pc.px(tx + i // 2 + 1, tb - 12 + i, DEEP)  # folded flap edge
    pc.rect(tx, tb - 24, tx + 1, tb - 20, DARK)
    pc.rect(tx + 1, tb - 24, tx + 4, tb - 23, MINT)  # pennant
    pc.px(tx + 1, tb - 23, MINT)
    for i in range(6):
        pc.px(tx - 15 - i, tb - 1 + i // 3, DARK)
        pc.px(tx + 15 + i, tb - 1 + i // 3, DARK)
    pc.sprite(tx + 17, tb - 7, [
        ".kkk.",
        "kdddk",
        "kdmdk",
        "kdddk",
        "kdddk",
        ".kkk.",
    ], {"k": DARK, "d": DEEP, "m": MINT})

    # --- campfire base: stones + crossed logs ---
    fx, fb = 112, 118
    for sx in (-7, -5, -3, 3, 5, 7):
        pc.rect(fx + sx - 1, fb, fx + sx + 1, fb + 2, MEDIUM)
        pc.px(fx + sx - 1, fb, VERDIGRIS if abs(sx) < 5 else DEEP)
    pc.rect(fx - 5, fb - 1, fx + 6, fb + 1, DARK)
    pc.px(fx - 6, fb - 2, DARK)
    pc.px(fx + 6, fb - 2, DARK)

    # --- log seat ---
    pc.rect(122, 117, 141, 120, DARK)
    pc.rect(122, 117, 141, 118, MEDIUM)
    pc.ellipse(141, 118.5, 1.6, 1.6, DEEP)
    pc.px(141, 118, FOREST)

    # --- characters ---
    pc.sprite(83, 99, MOOMIN, MOOMIN_LEGEND)
    pc.sprite(121, 93, SNUFKIN, SNUFKIN_LEGEND)

    # --- lily pads + Big Bald cameo ---
    pc.ellipse(234, 115, 9, 2.6, FOREST)
    pc.ellipse(234, 116, 9, 1.8, DEEP)
    pc.poly([(234, 115), (243, 113), (243, 116)], DARK)
    pc.sprite(228, 106, BIGBALD_MINI, BIGBALD_MINI_LEGEND)
    pc.ellipse(212, 121, 4.5, 1.4, FOREST)
    pc.px(212, 119, CREAM)
    pc.px(212, 118, MINT)
    pc.ellipse(256, 124, 3.5, 1.1, DEEP)

    # --- right foreground bush framing the scene ---
    for bx, by, r in [(294, 124, 14), (281, 131, 8), (300, 108, 9)]:
        pc.ellipse(bx, by, r, r * 1.05, MEDIUM)
    for bx, by, r in [(296, 125, 11), (283, 133, 6), (301, 110, 7)]:
        pc.ellipse(bx - 1, by + 1, r, r, DARK)

    # --- foreground grass silhouettes ---
    for x in range(0, 204):
        h = 2 + (1 if bayer(x, 3) > 0.5 else 0)
        for i in range(h):
            pc.px(x, GH - 1 - i, DARK)
    for x in range(1, 204, 4):
        h = rng.randrange(3, 7)
        lean = rng.choice([-1, 1])
        for i in range(h):
            pc.px(x + lean * (i // 3), GH - 1 - i, DARK)

    return pc


# ==========================================================================
# Animated overlays
# ==========================================================================
def C(x):  # grid -> svg units
    return x * CELL


def fireflies() -> str:
    spots = [
        (72, 86), (98, 90), (140, 84), (150, 100), (178, 92), (190, 106),
        (24, 94), (40, 88), (86, 108), (126, 104), (220, 98), (246, 92),
        (258, 104), (284, 90), (56, 122), (168, 120), (8, 104), (120, 80),
    ]
    out = []
    for i, (x, y) in enumerate(spots):
        dur = 7 + (i * 1.7) % 6
        delay = -(i * 1.3) % dur
        blink = 2.4 + (i * 0.9) % 2.6
        path = i % 4
        out.append(
            f'<g class="ff p{path}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
            f'<g class="fb" style="animation-duration:{blink:.1f}s;animation-delay:{-i * 0.37:.2f}s">'
            f'<circle cx="{C(x) + 2}" cy="{C(y) + 2}" r="11" fill="url(#ffglow)"/>'
            f'<rect x="{C(x)}" y="{C(y)}" width="4" height="4" fill="{MINT}"/>'
            f'</g></g>'
        )
    return "".join(out)


def twinkles() -> str:
    pts = [(196, 10), (214, 46), (232, 8), (288, 52), (246, 58), (300 - 6, 6),
           (226, 30), (190, 60), (283, 38)]
    out = []
    for i, (x, y) in enumerate(pts):
        out.append(
            f'<g class="tw" style="animation-delay:{-i * 0.7:.1f}s;animation-duration:{3 + i % 3}s">'
            f'<rect x="{C(x)}" y="{C(y) - 4}" width="4" height="12" fill="{MINT}" opacity=".55"/>'
            f'<rect x="{C(x) - 4}" y="{C(y)}" width="12" height="4" fill="{MINT}" opacity=".55"/>'
            f'<rect x="{C(x)}" y="{C(y)}" width="4" height="4" fill="{CREAM}"/>'
            f'</g>'
        )
    return "".join(out)


def constellation() -> str:
    """A small neural network drawn as a firefly constellation."""
    layers = [
        [(760, 44), (742, 112), (770, 182)],
        [(846, 26), (864, 88), (838, 146), (860, 206)],
        [(944, 70), (952, 160)],
    ]
    edges = []
    for a, b in zip(layers, layers[1:]):
        for p in a:
            for q in b:
                edges.append((p, q))
    out = ['<g class="net">']
    for (x1, y1), (x2, y2) in edges:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"/>')
    out.append("</g>")
    # signal pulses travelling along a few edges
    pulse_edges = [edges[0], edges[5], edges[9], edges[13], edges[16], edges[18]]
    for i, ((x1, y1), (x2, y2)) in enumerate(pulse_edges):
        out.append(
            f'<g class="pulse" style="--dx:{x2 - x1}px;--dy:{y2 - y1}px;animation-delay:{i * 0.9:.1f}s">'
            f'<rect x="{x1 - 2}" y="{y1 - 2}" width="4" height="4" fill="{VERDIGRIS}"/></g>'
        )
    for li, layer in enumerate(layers):
        for j, (x, y) in enumerate(layer):
            out.append(
                f'<g class="node" style="animation-delay:{-(li * 3 + j) * 0.55:.2f}s">'
                f'<circle cx="{x}" cy="{y}" r="9" fill="url(#ffglow)"/>'
                f'<rect x="{x - 2}" y="{y - 6}" width="4" height="12" fill="{VERDIGRIS}"/>'
                f'<rect x="{x - 6}" y="{y - 2}" width="12" height="4" fill="{VERDIGRIS}"/>'
                f'<rect x="{x - 2}" y="{y - 2}" width="4" height="4" fill="{CREAM}"/>'
                f'</g>'
            )
    return "".join(out)


def lake_shimmer() -> str:
    """Moon reflection streaks; two alternating frames."""
    mx = 268
    frames = []
    for f in range(2):
        pc = PixelCanvas(GW, GH, CELL)
        r2 = random.Random(11 + f)
        for j, y in enumerate(range(103, 134, 3)):
            k = (y - 103) / 31.0
            n = 1 if k < 0.35 else 2
            for _ in range(n):
                ln = r2.randint(3, 5 + int(k * 6))
                off = r2.randint(-3 - int(k * 5), 3 + int(k * 5)) + (1 if (j + f) % 2 else -1)
                col = CREAM if k < 0.2 else (MINT if k < 0.55 else VERDIGRIS)
                for i in range(ln):
                    pc.px(mx + off - ln // 2 + i, y, col)
        frames.append(pc.to_paths())
    return (f'<g class="sh sh0">{frames[0]}</g>'
            f'<g class="sh sh1">{frames[1]}</g>')


def campfire() -> str:
    fx, fb = 112, 118
    out = [f'<circle class="glow" cx="{C(fx) + 2}" cy="{C(fb) - 10}" r="70" fill="url(#fireglow)"/>']
    for i, fr in enumerate(FIRE_FRAMES):
        out.append(f'<g class="fl f{i}">{sprite_paths(fr, FIRE_LEGEND, CELL, C(fx - 4), C(fb - 10))}</g>')
    # sparks drifting up
    for i, (dx, d) in enumerate([(-2, 0), (1, 1.1), (3, 2.3), (-1, 3.0)]):
        out.append(
            f'<rect class="spark" x="{C(fx + dx)}" y="{C(fb - 12)}" width="4" height="4" '
            f'fill="{MINT}" style="animation-delay:{d}s"/>'
        )
    return "".join(out)


def extras() -> str:
    out = []
    # glow inside the tent door
    out.append(f'<circle class="lantern" cx="{C(67) + 2}" cy="{C(110)}" r="18" fill="url(#ffglow)"/>')
    out.append(f'<rect class="lantern" x="{C(66)}" y="{C(110)}" width="4" height="4" fill="{CREAM}"/>')
    # lantern fruit on the teardrop shrub
    for i, (x, y) in enumerate([(32, 107), (36, 112), (31, 116), (37, 119), (34, 122)]):
        out.append(
            f'<g class="fruit" style="animation-delay:{-i * 0.8:.1f}s">'
            f'<circle cx="{C(x) + 2}" cy="{C(y) + 2}" r="7" fill="url(#ffglow)"/>'
            f'<rect x="{C(x)}" y="{C(y)}" width="4" height="8" fill="{VERDIGRIS}"/>'
            f'<rect x="{C(x)}" y="{C(y)}" width="4" height="4" fill="{MINT}"/></g>'
        )
    # harmonica notes drifting up from the wanderer
    for i in range(3):
        out.append(
            f'<g class="note" style="animation-delay:{i * 2.2:.1f}s">'
            f'{sprite_paths(NOTE, {"#": MINT}, CELL, C(121), C(99))}</g>'
        )
    # Big Bald blinks: lids cover the eyes briefly
    lid = f'<rect x="{C(231)}" y="{C(107)}" width="8" height="8" fill="{VERDIGRIS}"/>' \
          f'<rect x="{C(238)}" y="{C(107)}" width="8" height="8" fill="{VERDIGRIS}"/>'
    out.append(f'<g class="blink">{lid}</g>')
    # moon glow
    out.append(f'<circle class="moonglow" cx="{C(268) + 2}" cy="{C(24) + 2}" r="120" fill="url(#moonglow)"/>')
    return "".join(out)


# ==========================================================================
# Text
# ==========================================================================
PROMPT = "> summon --mayhem=moderate"
NAME = "ALYSHA ANNE"
TAG1 = "Building intelligent things,"
TAG2 = "one commit at a time."
CHIPS = ["AI DEVELOPER IN THE MAKING", "SOFTWARE ENGINEER", "CREATIVE TECHNOLOGIST"]

TX = 48  # left margin of the text block

T_PROMPT = 0.5
DT_PROMPT = 0.055
T_NAME = T_PROMPT + len(PROMPT) * DT_PROMPT + 0.35
T_TAG1 = T_NAME + 1.0
DT_TAG = 0.05
T_TAG2 = T_TAG1 + len(TAG1) * DT_TAG + 0.35
T_CHIPS = T_TAG2 + len(TAG2) * DT_TAG + 0.3


def typed(s: str, x: float, y: float, scale: float, t0: float, dt: float, fill: str,
          cls: str = "ty") -> str:
    out = [f'<g fill="{fill}">']
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        gx = x + i * GLYPH_ADV * scale
        out.append(
            f'<use xlink:href="#{glyph_id(ch)}" class="{cls}" '
            f'transform="translate({fmt(gx)} {fmt(y)}) scale({fmt(scale)})" '
            f'style="animation-delay:{t0 + i * dt:.3f}s"/>'
        )
    out.append("</g>")
    return "".join(out)


def static_text(s: str, x: float, y: float, scale: float, fill: str) -> str:
    out = [f'<g fill="{fill}">']
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        gx = x + i * GLYPH_ADV * scale
        out.append(f'<use xlink:href="#{glyph_id(ch)}" transform="translate({fmt(gx)} {fmt(y)}) scale({fmt(scale)})"/>')
    out.append("</g>")
    return "".join(out)


def caret(s: str, x: float, y: float, scale: float, t0: float, dt: float, name: str,
          final: bool) -> tuple[str, str]:
    """A caret that walks along a typed line, one rect per position.

    Opacity-only (no transforms), so it behaves identically everywhere.
    Under reduced motion only the final caret (end of the last line) shows.
    Returns (svg, css).
    """
    n = len(s)
    step = GLYPH_ADV * scale
    out = [f'<g fill="{VERDIGRIS}">']
    for i in range(1, n + 1):
        on = t0 + (i - 1) * dt
        last = i == n
        if last and final:
            anim = f"show .01s linear {on:.3f}s both,blink 1.1s steps(1,end) {on + dt + 0.2:.3f}s infinite"
            cls = "ck cend"
        else:
            off = t0 + i * dt + (0.25 if last else -0.012)
            anim = f"show .01s linear {on:.3f}s both,hide .01s linear {off:.3f}s forwards"
            cls = "ck"
        out.append(
            f'<rect class="{cls}" x="{fmt(x + i * step)}" y="{fmt(y)}" width="{fmt(5 * scale)}" '
            f'height="{fmt(7 * scale)}" style="animation:{anim}"/>'
        )
    out.append("</g>")
    return "".join(out), ""


CHIP_PAD_L = 16   # room for the little forest-green marker
CHIP_PAD_R = 10
CHIP_GAP = 12


def chip_scale(max_scale: float = 3.0) -> float:
    """Largest pixel-font scale (in 0.05 steps) that fits all chips on one row
    between the left and right text margins."""
    avail = W - 2 * TX
    fixed = len(CHIPS) * (CHIP_PAD_L + CHIP_PAD_R) + (len(CHIPS) - 1) * CHIP_GAP
    glyph_cols = sum(len(c) * GLYPH_ADV - 1 for c in CHIPS)
    s = min(max_scale, (avail - fixed) / glyph_cols)
    return int(s / 0.05) * 0.05


def chips(y: float) -> str:
    scale = chip_scale()
    x = TX
    out = []
    h = round(7 * scale + 16)
    for i, label in enumerate(CHIPS):
        w = CHIP_PAD_L + text_width(label, scale) + CHIP_PAD_R
        out.append(
            f'<g class="chip" style="animation-delay:{T_CHIPS + i * 0.25:.2f}s">'
            f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{h}" rx="4" '
            f'fill="{DARK}" fill-opacity=".72" stroke="{DEEP}" stroke-width="2"/>'
            f'<rect x="{fmt(x + 6)}" y="{fmt(y + h / 2 - 2)}" width="4" height="4" fill="{FOREST}"/>'
            + static_text(label, x + CHIP_PAD_L, y + (h - 7 * scale) / 2, scale, MINT)
            + "</g>"
        )
        x += w + CHIP_GAP
    assert x - CHIP_GAP <= W - TX + 0.01, "chips overflow the right margin"
    return "".join(out)


# ==========================================================================
# Assemble
# ==========================================================================
CSS = """
.ty{animation:show .01s linear both}
@keyframes show{from{opacity:0}to{opacity:1}}
@keyframes blink{50%{opacity:0}}
@keyframes hide{from{opacity:1}to{opacity:0}}
.name{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.chip{animation:show .6s ease-out both}
.ff{animation:drift0 9s ease-in-out infinite}
.ff.p1{animation-name:drift1}.ff.p2{animation-name:drift2}.ff.p3{animation-name:drift3}
@keyframes drift0{0%,100%{transform:translate(0,0)}25%{transform:translate(14px,-10px)}50%{transform:translate(4px,-22px)}75%{transform:translate(-10px,-8px)}}
@keyframes drift1{0%,100%{transform:translate(0,0)}25%{transform:translate(-12px,-6px)}50%{transform:translate(-20px,-18px)}75%{transform:translate(-4px,-12px)}}
@keyframes drift2{0%,100%{transform:translate(0,0)}33%{transform:translate(10px,8px)}66%{transform:translate(18px,-8px)}}
@keyframes drift3{0%,100%{transform:translate(0,0)}33%{transform:translate(-8px,-14px)}66%{transform:translate(8px,-20px)}}
.fb{animation:fblink 3s ease-in-out infinite}
@keyframes fblink{0%,100%{opacity:.15}45%,60%{opacity:1}}
.tw{animation:tw 4s ease-in-out infinite}
@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
.net line{stroke:#1D6C61;stroke-width:2;stroke-dasharray:4 6;opacity:.75}
.node{animation:node 4s ease-in-out infinite}
@keyframes node{0%,100%{opacity:.55}50%{opacity:1}}
.pulse{animation:pulse 5.4s linear infinite;opacity:0}
@keyframes pulse{0%{opacity:0;transform:translate(0,0)}5%{opacity:1}30%{opacity:1;transform:translate(var(--dx),var(--dy))}33%,100%{opacity:0;transform:translate(var(--dx),var(--dy))}}
.sh{animation:sh 2.4s steps(1,end) infinite}
.sh1{animation-delay:-1.2s}
@keyframes sh{0%{opacity:1}50%{opacity:0}}
.fl{opacity:0;animation:fl .9s steps(1,end) infinite}
.f1{animation-delay:-.3s}.f2{animation-delay:-.6s}
@keyframes fl{0%{opacity:1}33.33%{opacity:0}}
.f0{opacity:1}
.glow{animation:glow 2.2s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.75}40%{opacity:1}70%{opacity:.6}}
.spark{opacity:0;animation:spark 3.6s ease-out infinite}
@keyframes spark{0%{opacity:0;transform:translate(0,0)}10%{opacity:1}80%{opacity:0;transform:translate(6px,-56px)}100%{opacity:0;transform:translate(6px,-56px)}}
.lantern{animation:node 5s ease-in-out infinite}
.fruit{animation:node 4.5s ease-in-out infinite}
.note{opacity:0;animation:note 6.6s ease-out infinite}
@keyframes note{0%{opacity:0;transform:translate(0,0)}12%{opacity:1}55%{opacity:0;transform:translate(-26px,-60px)}100%{opacity:0;transform:translate(-26px,-60px)}}
.blink{opacity:0;animation:bblink 5.5s steps(1,end) infinite}
@keyframes bblink{0%{opacity:0}92%{opacity:1}95%{opacity:0}97%{opacity:1}99%{opacity:0}}
.moonglow{animation:moon 8s ease-in-out infinite}
@keyframes moon{0%,100%{opacity:.7}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){
  *,*::before,*::after{animation:none!important}
  .fl{opacity:0}.f0{opacity:1}.sh1{opacity:0}
  .pulse,.note,.spark,.blink{opacity:0}

}
"""


def build() -> str:
    scene = build_scene()

    all_text = PROMPT + NAME + TAG1 + TAG2 + "".join(CHIPS)
    defs = (
        f'<clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
        f'<radialGradient id="ffglow"><stop offset="0" stop-color="{VERDIGRIS}" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="{VERDIGRIS}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="fireglow"><stop offset="0" stop-color="{VERDIGRIS}" stop-opacity=".38"/>'
        f'<stop offset=".5" stop-color="{FOREST}" stop-opacity=".12"/>'
        f'<stop offset="1" stop-color="{FOREST}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="moonglow"><stop offset="0" stop-color="{MINT}" stop-opacity=".22"/>'
        f'<stop offset=".45" stop-color="{VERDIGRIS}" stop-opacity=".06"/>'
        f'<stop offset="1" stop-color="{VERDIGRIS}" stop-opacity="0"/></radialGradient>'
        f'<linearGradient id="textshade" x1="0" x2="1"><stop offset="0" stop-color="{DARK}" stop-opacity=".55"/>'
        f'<stop offset=".7" stop-color="{DARK}" stop-opacity=".2"/><stop offset="1" stop-color="{DARK}" stop-opacity="0"/></linearGradient>'
        + font_defs(all_text)
    )

    # text block
    y_prompt, s_prompt = 40, 3
    y_name, s_name = 82, 8
    y_tag1, s_tag = 166, 4
    y_tag2 = y_tag1 + 40
    y_chips = 262

    name_svg = (
        f'<g class="name" style="animation-delay:{T_NAME:.2f}s">'
        + static_text(NAME, TX + 6, y_name + 6, s_name, DARK)
        + static_text(NAME, TX + 3, y_name + 3, s_name, DEEP)
        + static_text(NAME, TX, y_name, s_name, CREAM)
        # pixel highlight row along the top of the letters
        + f'<rect x="{TX}" y="{y_name + 64}" width="{fmt(text_width(NAME, s_name))}" height="4" fill="{VERDIGRIS}"/>'
        + "</g>"
    )
    prompt_svg = (typed(PROMPT[:2], TX, y_prompt, s_prompt, T_PROMPT, DT_PROMPT, FOREST)
                  + typed(" " * 2 + PROMPT[2:], TX, y_prompt, s_prompt, T_PROMPT, DT_PROMPT, VERDIGRIS))
    tag_svg = (typed(TAG1, TX, y_tag1, s_tag, T_TAG1, DT_TAG, CREAM)
               + typed(TAG2, TX, y_tag2, s_tag, T_TAG2, DT_TAG, CREAM))
    c0, c0css = caret(PROMPT, TX, y_prompt, s_prompt, T_PROMPT, DT_PROMPT, "c0", final=False)
    c1, c1css = caret(TAG1, TX, y_tag1, s_tag, T_TAG1, DT_TAG, "c1", final=False)
    c2, c2css = caret(TAG2, TX, y_tag2, s_tag, T_TAG2, DT_TAG, "c2", final=True)

    title = "Alysha Anne — Building intelligent things, one commit at a time."
    desc = ("Pixel-art night scene: a lakeside camp under the moon with a tent and a turquoise campfire, "
            "fan-art of Moomin and Snufkin sitting by the fire, Big Bald the pacman frog on a lily pad, "
            "drifting fireflies, and a firefly constellation shaped like a neural network. "
            "Text: '> summon --mayhem=moderate', 'ALYSHA ANNE', 'Building intelligent things, one commit at a time.', "
            "'AI Developer in the Making', 'Software Engineer', 'Creative Technologist'.")

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d" shape-rendering="crispEdges">
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>{CSS}{c0css}{c1css}{c2css}
@media (prefers-reduced-motion:reduce){{.ck{{display:none}}.ck.cend{{display:inline}}}}</style>
<defs>{defs}</defs>
<g clip-path="url(#frame)">
<g id="scene">{scene.to_paths()}</g>
<g shape-rendering="auto">{extras()}</g>
{twinkles()}
<g shape-rendering="auto">{constellation()}</g>
{lake_shimmer()}
<g>{campfire()}</g>
<g shape-rendering="auto">{fireflies()}</g>
<rect x="0" y="20" width="760" height="300" fill="url(#textshade)" shape-rendering="auto"/>
{prompt_svg}{c0}
{name_svg}
{tag_svg}{c1}{c2}
{chips(y_chips)}
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>
</svg>
"""
    return svg


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data = build()
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({len(data.encode()) / 1024:.1f} KB)")

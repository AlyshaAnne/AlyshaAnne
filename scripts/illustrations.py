"""
Woodland pixel-art scenes for the project quest cards.

Every scene is drawn on a 94 x 40 grid (4px cells -> 376 x 160 SVG units) on
top of a shared night backdrop, so all cards feel like one set.

Add a new scene:
  1. write `def scene_<name>(pc, rng): ...` drawing on the PixelCanvas
  2. register it in SCENES at the bottom
  3. use `illustration = "<name>"` in content/projects.toml
Each scene may also return a list of (x, y) grid points for glowing
"lights" (lanterns, screens, crystals) that get a soft animated glow.
"""

from __future__ import annotations

import math
import random

from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, PixelCanvas, bayer,
)

GW, GH = 94, 40
CELL = 4
GROUND = 31


# ==========================================================================
# Shared pieces
# ==========================================================================
def backdrop(pc: PixelCanvas, rng: random.Random, hills=True, moon=None) -> None:
    pc.rect(0, 0, GW, GH, DARK)
    for y in range(10, 26):                      # horizon glow
        t = (y - 10) / 16 * 0.35
        for x in range(GW):
            if bayer(x, y) < t:
                pc.px(x, y, MEDIUM)
    for _ in range(22):                          # stars
        x, y = rng.randrange(GW), rng.randrange(0, 16)
        pc.px(x, y, rng.choice([DEEP, DEEP, VERDIGRIS, MINT]))
    if moon:
        mx, my = moon
        pc.ring(mx, my, 3.6, 5.5, MEDIUM, dither=0.5)
        pc.ellipse(mx, my, 3.2, 3.2, CREAM)
        pc.px(mx - 1, my, MINT)
        pc.px(mx + 1, my + 1, MINT)
    if hills:
        pts = [(-2, 24), (12, 19), (26, 23), (40, 18), (56, 22), (70, 17), (84, 21), (96, 19), (96, GROUND), (-2, GROUND)]
        pc.poly(pts, MEDIUM)
        for i in range(len(pts) - 3):           # moonlit ridges
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            for x in range(int(x1), int(x2)):
                y = int(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
                pc.px(x, y, DEEP if y2 > y1 else MEDIUM)
    # ground
    pc.rect(0, GROUND, GW, GH, MEDIUM)
    pc.rect(0, GROUND, GW, GROUND + 1, DEEP)
    for _ in range(40):
        x, y = rng.randrange(GW), rng.randrange(GROUND + 1, GH)
        pc.px(x, y, DEEP)
        if rng.random() < 0.4:
            pc.px(x, y - 1, DEEP)
    for _ in range(8):
        x, y = rng.randrange(2, GW - 2), rng.randrange(GROUND + 2, GH - 1)
        pc.px(x, y, CREAM)
        pc.px(x, y + 1, FOREST)


def round_tree(pc, cx, base, r, trunk=6):
    pc.rect(cx - 1, base - trunk, cx + 1, base, DARK)
    cy = base - trunk - r * 0.6
    for bx, by, s in [(0, 0, 1), (-0.6, 0.3, 0.7), (0.6, 0.3, 0.7), (0, -0.5, 0.7)]:
        pc.ellipse(cx + bx * r, cy + by * r, r * s, r * s * 0.9, MEDIUM)
    for bx, by, s in [(0.15, -0.1, 0.8), (0.55, 0.2, 0.5), (0.1, -0.55, 0.55)]:
        pc.ellipse(cx + bx * r, cy + by * r, r * s, r * s * 0.8, DEEP)
    pc.ellipse(cx + 0.3 * r, cy - 0.45 * r, r * 0.35, r * 0.25, FOREST)


def pine(pc, cx, base, h, w):
    for i in range(h):
        half = int((w / 2) * (1 - i / h) * (0.7 + 0.3 * (1 - (i % 4) / 4)))
        pc.rect(cx - half, base - i, cx + half + 1, base - i + 1, DARK)
        if half > 0:
            pc.px(cx + half, base - i, MEDIUM)


def lantern(pc, x, y):
    """3x4 hanging lantern; returns its glow point."""
    pc.px(x + 1, y, DARK)
    pc.rect(x, y + 1, x + 3, y + 4, DEEP)
    pc.px(x + 1, y + 2, CREAM)
    pc.px(x + 1, y + 3, MINT)
    return (x + 1, y + 2)


def book(pc, x, y, w, h, c):
    pc.rect(x, y, x + w, y + h, c)
    pc.rect(x, y, x + w, y + 1, MINT if c != MINT else CREAM)


# ==========================================================================
# Scenes
# ==========================================================================
def scene_lab(pc, rng):
    """Woodland research lab: glowing box-plot chart board, records, instruments."""
    backdrop(pc, rng, moon=(80, 6))
    round_tree(pc, 88, GROUND, 8, trunk=7)
    # easel board with glowing box plots (the analysis actually uses box plots)
    pc.rect(6, 5, 48, 27, DARK)
    pc.rect(7, 6, 47, 26, MEDIUM)
    for x in range(8, 46, 2):
        pc.px(x, 24, DEEP)                       # axis
    for x0, lo, q1, q3, hi, c in [(11, 22, 18, 13, 9, VERDIGRIS), (19, 21, 16, 12, 8, FOREST),
                                  (27, 23, 20, 15, 11, VERDIGRIS), (35, 20, 15, 10, 7, FOREST)]:
        pc.rect(x0 + 2, hi, x0 + 3, lo + 1, MINT)          # whiskers
        pc.rect(x0, q3, x0 + 5, q1 + 1, c)                  # box
        pc.rect(x0, (q1 + q3) // 2, x0 + 5, (q1 + q3) // 2 + 1, CREAM)  # median
        pc.rect(x0 + 1, hi, x0 + 4, hi + 1, MINT)
        pc.rect(x0 + 1, lo, x0 + 4, lo + 1, MINT)
    pc.rect(42, 8, 45, 9, CREAM)                 # legend dots
    pc.rect(42, 10, 45, 11, VERDIGRIS)
    # easel legs
    for i in range(5):
        pc.px(12 - i // 2, 27 + i, DARK)
        pc.px(42 + i // 2, 27 + i, DARK)
    # desk with data records, flask and magnifier
    pc.rect(54, 25, 82, 27, DEEP)
    pc.rect(54, 25, 82, 26, FOREST)
    pc.rect(56, 27, 58, GROUND, DARK)
    pc.rect(78, 27, 80, GROUND, DARK)
    for i, (x, h) in enumerate([(57, 4), (62, 6), (66, 3)]):   # stacked record sheets
        for j in range(h):
            pc.rect(x, 25 - 1 - j, x + 4, 25 - j, CREAM if j % 2 == 0 else MINT)
    # flask
    pc.rect(72, 17, 74, 20, MINT)
    pc.ellipse(73, 22.5, 3.2, 2.6, MINT)
    pc.ellipse(73, 23, 2.4, 1.8, VERDIGRIS)
    pc.px(73, 16, CREAM)
    # magnifier
    pc.ring(78.5, 21.5, 1.4, 2.6, MINT)
    pc.px(80, 24, DARK)
    pc.px(81, 24, DARK)
    # floating data sparkles above the flask
    for x, y in [(70, 13), (75, 11), (72, 9)]:
        pc.px(x, y, VERDIGRIS)
    return [(73, 22), (27, 15)]


def scene_messengers(pc, rng):
    """Messenger network: two signal towers, birds carrying email / SMS / push."""
    backdrop(pc, rng, moon=(47, 5))
    pine(pc, 4, GROUND, 16, 9)
    pine(pc, 90, GROUND, 14, 8)

    def tower(x, top):
        pc.rect(x, top + 6, x + 2, GROUND, DARK)
        pc.rect(x - 1, GROUND - 2, x + 3, GROUND, DARK)
        pc.poly([(x - 4, top + 6), (x + 1, top + 1), (x + 6, top + 6)], FOREST)   # roof
        pc.poly([(x + 1, top + 1), (x + 6, top + 6), (x + 2, top + 6)], DEEP)
        pc.rect(x - 3, top + 6, x + 5, top + 11, DEEP)                           # birdhouse
        pc.ellipse(x + 1, top + 8.5, 1.3, 1.3, DARK)
        pc.rect(x + 1, top - 2, x + 2, top + 1, DARK)                            # antenna
        pc.px(x + 1, top - 3, CREAM)
        return (x + 1, top - 3)

    l1 = tower(14, 8)
    l2 = tower(77, 6)
    # signal arcs
    for (cx, cy) in (l1, l2):
        for r in (3, 5):
            for a in range(-60, 61, 20):
                ang = math.radians(a - 90)
                pc.px(int(cx + r * math.cos(ang) * 1.2), int(cy + r * math.sin(ang)), VERDIGRIS)
    # dotted flight path
    for x in range(20, 76, 3):
        y = int(12 + 7 * math.sin((x - 20) / 56 * math.pi))
        pc.px(x, y + 4, DEEP)

    def bird(x, y, flip=False):
        rows = ["..m....", ".mmm.m.", "mmmmmm.", ".mm....", ]
        pc.sprite(x, y, rows, {"m": MINT}, flip=flip)
        pc.px(x + (1 if flip else 5), y + 1, DARK)   # eye

    # bird 1 with an envelope (email)
    bird(28, 13)
    pc.rect(29, 18, 35, 22, CREAM)
    for i in range(3):
        pc.px(29 + i, 18 + i, DEEP)
        pc.px(34 - i, 18 + i, DEEP)
    # bird 2 with a speech bubble (SMS)
    bird(46, 18, flip=True)
    pc.rect(46, 23, 52, 27, CREAM)
    pc.px(47, 27, CREAM)
    for x in (47, 49, 51):
        pc.px(x, 25, DEEP)
    # bird 3 with a bell (push)
    bird(62, 11)
    pc.ellipse(64.5, 18.5, 2.2, 2.4, VERDIGRIS)
    pc.rect(62, 20, 68, 21, VERDIGRIS)
    pc.px(64, 21, CREAM)
    return [l1, l2, (32, 20), (49, 25), (64, 18)]


def scene_cottages(pc, rng):
    """Distributed system: a server lodge linked to client cottages by glowing lines."""
    backdrop(pc, rng, moon=(86, 5))
    round_tree(pc, 4, GROUND, 6)
    round_tree(pc, 91, GROUND, 6)

    def cottage(x, w, h, roof_c, base):
        pc.rect(x, base - h, x + w, base, DEEP)
        pc.rect(x, base - h, x + 1, base, MEDIUM)
        pc.poly([(x - 2, base - h), (x + w / 2, base - h - w * 0.55), (x + w + 2, base - h)], roof_c)
        pc.poly([(x + w / 2, base - h - w * 0.55), (x + w + 2, base - h), (x + w / 2, base - h)], DEEP if roof_c == FOREST else MEDIUM)
        pc.rect(x + 2, base - h + 2, x + 4, base - h + 4, CREAM)        # lit window
        pc.rect(x + w - 4, base - 4, x + w - 1, base, DARK)              # door
        return (int(x + w / 2), int(base - h - w * 0.55) - 2)

    c1 = cottage(12, 12, 7, FOREST, GROUND)
    srv = cottage(40, 16, 11, FOREST, GROUND)
    c2 = cottage(70, 12, 7, FOREST, GROUND)
    # server lodge gets a rack of glowing windows
    for i in range(3):
        pc.rect(46, GROUND - 9 + i * 2, 51, GROUND - 8 + i * 2, VERDIGRIS if i != 1 else MINT)
    # antennas
    for (x, y) in (c1, srv, c2):
        pc.rect(x, y, x + 1, y + 3, DARK)
        pc.px(x, y - 1, CREAM)
    # turquoise network links (dashed)
    for (a, b) in ((c1, srv), (srv, c2), (c1, c2)):
        (x1, y1), (x2, y2) = a, b
        n = int(max(abs(x2 - x1), abs(y2 - y1)))
        for i in range(0, n, 2):
            t = i / n
            sag = 3 * math.sin(t * math.pi) if (a, b) == (c1, c2) else 0
            pc.px(int(x1 + (x2 - x1) * t), int(y1 - 1 + (y2 - y1) * t - sag), VERDIGRIS)
    return [(c1[0], c1[1] - 1), (srv[0], srv[1] - 1), (c2[0], c2[1] - 1), (48, GROUND - 7)]


def scene_market(pc, rng):
    """Woodland gadget market: striped awning stall with phones, laptop, headphones."""
    backdrop(pc, rng, moon=(10, 5))
    round_tree(pc, 89, GROUND, 7)
    pine(pc, 3, GROUND, 13, 7)
    x0, x1 = 16, 76
    # posts
    pc.rect(x0, 9, x0 + 2, GROUND, DARK)
    pc.rect(x1 - 2, 9, x1, GROUND, DARK)
    # striped awning with scalloped edge
    for x in range(x0 - 3, x1 + 3):
        c = FOREST if ((x - x0) // 5) % 2 == 0 else MINT
        pc.rect(x, 6, x + 1, 11, c)
        if ((x - x0) % 5) in (1, 2, 3):
            pc.px(x, 11, c)
    pc.rect(x0 - 3, 5, x1 + 3, 6, DEEP)
    # counter
    pc.rect(x0, 23, x1, 25, FOREST)
    pc.rect(x0, 25, x1, GROUND, DEEP)
    for x in range(x0 + 3, x1 - 2, 6):
        pc.rect(x, 26, x + 3, 29, MEDIUM)
    # gadgets on the counter
    # phone (new)
    pc.rect(21, 15, 26, 23, DARK)
    pc.rect(22, 16, 25, 21, VERDIGRIS)
    pc.px(23, 22, MINT)
    # laptop
    pc.rect(31, 14, 43, 21, DARK)
    pc.rect(32, 15, 42, 20, MEDIUM)
    for i, w in enumerate([7, 5, 8]):
        pc.rect(33, 16 + i * 1.5, 33 + w, 17 + i * 1.5, VERDIGRIS if i != 1 else MINT)
    pc.rect(29, 21, 45, 23, MINT)
    # headphones
    pc.ring(53, 18, 2.6, 3.8, MINT)
    pc.rect(48, 18, 51, 23, DARK)
    pc.rect(55, 18, 58, 23, DARK)
    pc.rect(49, 19, 50, 22, VERDIGRIS)
    pc.rect(56, 19, 57, 22, VERDIGRIS)
    # second-hand tablet with a leaf tag (sustainability)
    pc.rect(62, 16, 71, 23, DARK)
    pc.rect(63, 17, 70, 22, DEEP)
    pc.rect(64, 18, 69, 19, MINT)
    pc.sprite(68, 12, [".ff", "fff", "ff.", "f.."], {"f": FOREST})
    # price tags hanging from the awning
    for x in (24, 37, 53, 66):
        pc.px(x, 12, DARK)
        pc.rect(x - 1, 13, x + 2, 15, CREAM)
    # little hanging lantern
    lt = lantern(pc, x1 - 7, 11)
    return [(23, 18), (37, 17), lt]


def scene_warehouse(pc, rng):
    """Merchant warehouse: barn with crates, an order ledger and a checklist board."""
    backdrop(pc, rng, moon=(84, 5))
    pine(pc, 90, GROUND, 15, 8)
    # barn
    bx, bw, bh = 8, 34, 15
    pc.rect(bx, GROUND - bh, bx + bw, GROUND, DEEP)
    pc.poly([(bx - 2, GROUND - bh), (bx + bw / 2, GROUND - bh - 9), (bx + bw + 2, GROUND - bh)], FOREST)
    pc.poly([(bx + bw / 2, GROUND - bh - 9), (bx + bw + 2, GROUND - bh), (bx + bw / 2, GROUND - bh)], DEEP)
    for x in range(bx + 2, bx + bw, 4):                 # planks
        pc.rect(x, GROUND - bh + 1, x + 1, GROUND, MEDIUM)
    # open door with warm-ish interior glow and shelves of crates
    pc.rect(bx + 11, GROUND - 11, bx + 23, GROUND, DARK)
    for sy in (GROUND - 9, GROUND - 5):
        pc.rect(bx + 12, sy, bx + 22, sy + 1, DEEP)
        for cx in range(bx + 12, bx + 22, 4):
            pc.rect(cx, sy - 2, cx + 3, sy, VERDIGRIS if cx % 8 else FOREST)
    pc.px(bx + 17, GROUND - bh - 4, CREAM)               # loft window
    pc.px(bx + 16, GROUND - bh - 4, MINT)

    def crate(x, y, s=5):
        pc.rect(x, y, x + s, y + s, FOREST)
        pc.rect(x, y, x + s, y + 1, MINT)
        for i in range(s):
            pc.px(x + i, y + i, DEEP)
        pc.rect(x, y + s - 1, x + s, y + s, DEEP)

    crate(46, GROUND - 5)
    crate(52, GROUND - 5)
    crate(49, GROUND - 10)
    crate(58, GROUND - 4, 4)
    # barrel with an open ledger
    pc.rect(66, GROUND - 7, 74, GROUND, DEEP)
    pc.rect(66, GROUND - 5, 74, GROUND - 4, MEDIUM)
    pc.rect(66, GROUND - 2, 74, GROUND - 1, MEDIUM)
    pc.rect(64, GROUND - 9, 76, GROUND - 7, CREAM)
    pc.rect(70, GROUND - 9, 70 + 1, GROUND - 7, DEEP)
    for x in (65, 67, 72, 74):
        pc.px(x, GROUND - 8, DEEP)
    # checklist board on a post
    pc.rect(80, 14, 82, GROUND, DARK)
    pc.rect(76, 12, 87, 22, MEDIUM)
    pc.rect(77, 13, 86, 21, DARK)
    for i in range(3):
        pc.px(78, 15 + i * 2, VERDIGRIS)
        pc.rect(80, 15 + i * 2, 85 - i, 16 + i * 2, MINT)
    lt = lantern(pc, bx + bw - 3, GROUND - bh + 2)
    return [lt, (bx + 17, GROUND - 7), (70, GROUND - 8)]


def scene_library(pc, rng):
    """Cosy woodland classroom: bookshelf tree, desk with lantern, chalkboard."""
    backdrop(pc, rng, hills=True, moon=(46, 5))
    # big hollow tree with bookshelves carved into the trunk
    tx = 14
    pc.rect(tx - 9, 9, tx + 10, GROUND, DARK)
    pc.rect(tx - 8, 10, tx + 9, GROUND, MEDIUM)
    for x in range(tx - 8, tx + 9, 3):
        pc.px(x, 30, DEEP)
    pc.ellipse(tx, 6, 13, 7, MEDIUM)
    pc.ellipse(tx + 2, 4, 10, 5, DEEP)
    pc.ellipse(tx + 5, 2.5, 5, 2.5, FOREST)
    pc.rect(tx - 6, 12, tx + 7, 29, DARK)                 # hollow
    cols = [FOREST, VERDIGRIS, DEEP, MINT, FOREST, DEEP, VERDIGRIS]
    for sy in (13, 19, 25):
        pc.rect(tx - 6, sy + 4, tx + 7, sy + 5, DEEP)    # shelf
        x = tx - 5
        k = sy
        while x < tx + 6:
            w = 1 + (k % 2)
            h = 3 + (k % 2)
            book(pc, x, sy + 4 - h, w, h, cols[k % len(cols)])
            x += w + (1 if k % 3 == 0 else 0)
            k += 1
    # chalkboard with tiny formulas
    pc.rect(34, 8, 62, 22, DEEP)
    pc.rect(35, 9, 61, 21, MEDIUM)
    for (x, y, w) in [(37, 11, 6), (45, 11, 3), (37, 14, 9), (37, 17, 4), (43, 17, 7), (53, 12, 5)]:
        pc.rect(x, y, x + w, y + 1, MINT)
    pc.ring(56, 17, 1.5, 2.5, CREAM)
    pc.rect(46, 22, 50, 23, DARK)
    # desks
    for dx in (36, 54):
        pc.rect(dx, 26, dx + 12, 28, FOREST)
        pc.rect(dx, 26, dx + 12, 27, MINT)
        pc.rect(dx + 1, 28, dx + 2, GROUND, DARK)
        pc.rect(dx + 10, 28, dx + 11, GROUND, DARK)
    book(pc, 38, 24, 5, 2, CREAM)                           # open book
    pc.px(40, 24, DEEP)
    book(pc, 57, 24, 3, 2, VERDIGRIS)
    book(pc, 57, 22, 3, 2, FOREST)
    lt = lantern(pc, 62, 22)                               # desk lantern
    # stack of books by the tree
    for i, c in enumerate([DEEP, FOREST, VERDIGRIS, MINT]):
        book(pc, 26 + (i % 2), GROUND - 2 - i * 2, 6, 2, c)
    round_tree(pc, 86, GROUND, 8, trunk=6)
    return [lt, (tx, 21)]


# ---------------------------------------------------------------- timeline
def _line(pc, x0, y0, x1, y1, c, step=1):
    n = max(abs(x1 - x0), abs(y1 - y0))
    for i in range(0, int(n) + 1, step):
        t = i / n if n else 0
        pc.px(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)


def scene_station(pc, rng):
    """Woodland research station: cabin, terminal and a glowing neural network."""
    backdrop(pc, rng, moon=(88, 5))
    pine(pc, 4, GROUND, 18, 9)
    # cabin
    pc.poly([(9, 16), (22, 8), (35, 16)], DEEP)
    pc.rect(11, 16, 34, GROUND, MEDIUM)
    pc.rect(11, 16, 34, 17, DARK)
    for y in range(19, GROUND, 3):
        pc.rect(11, y, 34, y + 1, DARK)
    pc.rect(15, 20, 21, 25, DARK)                       # window
    pc.rect(16, 21, 20, 24, VERDIGRIS)
    pc.rect(25, 22, 30, GROUND, DARK)                   # door
    pc.px(29, 26, MINT)
    _line(pc, 30, 9, 30, 4, DARK)                       # antenna
    pc.px(30, 3, VERDIGRIS)
    # terminal on a desk
    pc.rect(39, 26, 60, 28, DEEP)
    pc.rect(40, 28, 41, GROUND, DARK)
    pc.rect(58, 28, 59, GROUND, DARK)
    pc.rect(42, 13, 57, 25, DARK)
    pc.rect(43, 14, 56, 24, MEDIUM)
    for (x, y, w, c) in [(45, 16, 6, VERDIGRIS), (45, 18, 9, MINT), (45, 20, 4, FOREST), (50, 20, 3, MINT)]:
        pc.rect(x, y, x + w, y + 1, c)
    pc.rect(45, 22, 47, 23, CREAM)                      # cursor
    pc.rect(48, 25, 51, 26, DARK)
    # neural network constellation
    layers = [[(66, 8), (66, 15), (66, 22)], [(76, 5), (76, 12), (76, 19), (76, 26)], [(86, 11), (86, 20)]]
    for a, b in zip(layers, layers[1:]):
        for (x0, y0) in a:
            for (x1, y1) in b:
                _line(pc, x0, y0, x1, y1, DEEP, step=2)
    lights = []
    for layer in layers:
        for (x, y) in layer:
            pc.rect(x - 1, y - 1, x + 2, y + 2, VERDIGRIS)
            pc.px(x, y, CREAM)
            lights.append((x, y))
    _line(pc, 57, 16, 65, 15, VERDIGRIS, step=2)       # terminal -> network
    return [(49, 19)] + lights[::2]


def scene_campsite(pc, rng):
    """Explorer's campsite: tent, map board, open notebook and a lantern."""
    backdrop(pc, rng, moon=(14, 6))
    pine(pc, 90, GROUND, 20, 10)
    pine(pc, 82, GROUND, 14, 8)
    # tent
    pc.poly([(26, GROUND), (40, 11), (54, GROUND)], DEEP)
    pc.poly([(36, GROUND), (40, 17), (44, GROUND)], DARK)
    _line(pc, 40, 11, 26, GROUND, FOREST)
    _line(pc, 40, 11, 54, GROUND, MEDIUM)
    pc.px(40, 10, MINT)
    # map pinned to a board on posts
    pc.rect(59, 10, 79, 24, DARK)
    pc.rect(60, 11, 78, 23, CREAM)
    pc.rect(60, 11, 78, 12, MINT)
    for (x, y) in [(62, 21), (64, 19), (66, 19), (68, 17), (70, 16), (72, 14)]:
        pc.px(x, y, DEEP)                                # dotted route
    pc.px(74, 13, VERDIGRIS); pc.px(75, 14, VERDIGRIS); pc.px(75, 12, VERDIGRIS); pc.px(73, 14, VERDIGRIS)
    pc.rect(63, 14, 66, 16, FOREST)                      # forest patch on map
    pc.rect(61, 24, 62, GROUND, DARK)
    pc.rect(76, 24, 77, GROUND, DARK)
    # stump with lantern, open notebook on the ground
    pc.rect(9, 26, 17, GROUND, MEDIUM)
    pc.rect(9, 26, 17, 27, FOREST)
    lt = lantern(pc, 12, 22)
    pc.rect(58, 28, 64, 30, CREAM)
    pc.rect(64, 28, 70, 30, MINT)
    pc.px(64, 28, DEEP)
    for x in (59, 61, 66, 68):
        pc.px(x, 29, DEEP)
    return [lt]


def scene_grad_library(pc, rng):
    """The woodland library, with a graduation cap resting on the book stack."""
    lights = scene_library(pc, rng)
    pc.rect(27, 21, 33, 23, DEEP)                        # cap base
    pc.rect(24, 19, 36, 21, DARK)                        # board
    pc.rect(24, 19, 36, 20, MINT)
    pc.px(30, 19, VERDIGRIS)
    pc.rect(35, 20, 36, 25, FOREST)                      # tassel
    pc.px(35, 25, CREAM)
    return lights


SCENES = {
    "lab": scene_lab,
    "messengers": scene_messengers,
    "cottages": scene_cottages,
    "market": scene_market,
    "warehouse": scene_warehouse,
    "library": scene_library,
    "station": scene_station,
    "campsite": scene_campsite,
    "grad-library": scene_grad_library,
}


def render(name: str, seed: int = 7) -> tuple[PixelCanvas, list]:
    if name not in SCENES:
        raise KeyError(f"unknown illustration '{name}'. Known: {', '.join(SCENES)}")
    pc = PixelCanvas(GW, GH, CELL)
    lights = SCENES[name](pc, random.Random(seed)) or []
    return pc, lights

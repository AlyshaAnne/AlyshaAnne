"""
Build assets/mascot/bigbald.svg — the full-size animated Big Bald mascot card.

Big Bald is a real pacman frog. The sprite is drawn from three reference
photos (front-on, sitting in shallow water, as in reference 3):
  * broad, flat-topped dome that widens to a jaw as wide as his body
  * raised eye bumps on the top corners with small lime "horn" tips
  * big glossy black pupils in cream rings, brown streaks below the eyes
  * brown dash markings along the upper lip, cheek streaks, scattered dots
  * pale lime stripe down the centre of the snout, pale mint speckles
  * cream lip line, cream-lavender throat with a few brown spots
  * short chunky front legs with brown spots and pale splayed toes
  * a deadpan, slightly heavy-lidded, unimpressed expression

Animations (CSS only, all stop under prefers-reduced-motion):
  breathing throat, blinking (single + double), side-eye, and a firefly that
  lands on his head while he looks up at it.

Run:  python scripts/build_bigbald.py
"""

from __future__ import annotations

import math
import os

from pixelkit import (
    BB_BLACK, BB_BROWN, BB_CREAM, BB_LIME, CREAM, DARK, DEEP, FOREST, MEDIUM,
    MINT, VERDIGRIS, GLYPH_ADV, PixelCanvas, bayer, font_defs, fmt, glyph_id,
    text_width,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "mascot", "bigbald.svg")

# ---- canvas -------------------------------------------------------------
W, H = 440, 560
CELL = 6
GW, GH = 64, 53                    # frog grid
OX, OY = (W - GW * CELL) // 2, 112  # frog offset in SVG units

# ---- Big Bald's colours (resemblance first; approved accent set) ---------
HI = "#A6E3C6"       # wet mint highlight
LIGHT = "#7FD4AE"
BASE = "#5DC2A0"     # turquoise-green body
SHADE = "#3E9F86"
SHADE2 = "#2A7766"
OUTLINE = "#12211C"
BROWN = BB_BROWN
BROWN_D = "#2F2519"
LIME = BB_LIME
LIME_HI = "#DCE9A6"
STRIPE = "#A9D98F"   # pale lime-green snout stripe
THROAT = BB_CREAM
THROAT_SH = "#C9CFCB"
RING = "#E4DEC4"     # cream/beige iris ring
RING_SH = "#BFB38E"
PUPIL = BB_BLACK
GLINT = "#FFFFFF"

CX = 32  # centre column

# eye centres (grid)
EYES = [(15, 12), (49, 12)]
EYE_R = 5.2
TOP, JAW, HALF_W = 6, 38, 26.5


# ==========================================================================
# Drawing helpers
# ==========================================================================
def half_width(y):
    """Broad, flat-topped dome that widens all the way down to the jaw."""
    if y < TOP or y > JAW + 3:
        return -1
    t = min(1.0, max(0.0, (JAW + 1 - y) / (JAW + 1 - TOP)))
    return HALF_W * max(0.0, 1 - t ** 2.6) ** 0.5


def in_body(x, y):
    return abs(x + 0.5 - CX) <= half_width(y)


def jaw_y(x):
    """Mouth line: nearly straight, drooping at the corners (deadpan frown)."""
    t = (x + 0.5 - CX) / HALF_W
    return JAW + int(round(2.6 * t * t))


def shade_body(pc, x, y):
    """Light from the upper left; mostly flat bands, dither only at edges."""
    lx = (x + 0.5 - CX) / HALF_W
    ly = (y + 0.5 - 20) / 16.0
    light = 0.5 - 0.38 * lx - 0.5 * ly
    b = bayer(x, y)
    if light > 0.9:
        return LIGHT
    if light > 0.8:
        return LIGHT if b < 0.5 else BASE
    if light > 0.05:
        return BASE
    if light > -0.08:
        return SHADE if b < 0.5 else BASE
    if light > -0.55:
        return SHADE
    return SHADE2 if b < 0.5 else SHADE


def draw_legs(pc):
    for side in (-1, 1):
        # chunky front leg: from under the jaw corner down to the foot
        for y in range(JAW - 1, JAW + 10):
            k = (y - (JAW - 1)) / 10.0
            xc = CX + side * (20.5 + k * 2.2)
            w = 3.2 if y < JAW + 7 else 3.8
            for x in range(int(xc - w), int(xc + w) + 1):
                rel = (x + 0.5 - xc) * side  # + = outer side
                c = BASE if rel < 0.5 else SHADE
                if rel > w - 1.2:
                    c = SHADE2
                pc.px(x, y, c)
        # brown spots on the leg (bold, like the photos)
        for sx, sy in [(-0.5, JAW + 2), (1, JAW + 6)]:
            x = int(CX + side * (21 + sx))
            pc.px(x, sy, BROWN)
            pc.px(x + side, sy, BROWN)
            pc.px(x, sy + 1, BROWN_D)
        # pale splayed toes fanning out
        fx, fy = CX + side * 23, JAW + 10
        for tdx, tdy in [(-4, 1), (-2, 2), (1, 2), (4, 1)]:
            tx = side * tdx
            for i in range(3):
                f = (i + 1) / 3
                pc.px(int(round(fx + tx * f)), int(round(fy + tdy * f)), THROAT if i < 2 else THROAT_SH)
        pc.rect(fx - 2, fy - 1, fx + 3, fy + 1, THROAT)


def draw_throat(pc, puff=0):
    """Cream throat bulging below the jaw. puff = 0, 1, 2 (breathing)."""
    rx, ry = 18.5 + puff * 0.5, 6.8 + puff * 0.8
    cy = JAW + 3.2 + puff * 0.4
    for y in range(JAW, GH):
        for x in range(CX - 22, CX + 23):
            dx = (x + 0.5 - CX) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0 and y > jaw_y(x):
                shade = dy > 0.35 or abs(dx) > 0.82
                pc.px(x, y, THROAT_SH if shade and bayer(x, y) < 0.6 else THROAT)
    for sx, sy in [(-7, 2.5), (5, 3.5), (-1, 6), (10, 2), (-12, 4)]:
        y = int(JAW + sy + puff * 0.4)
        if pc.get(CX + sx, y) in (THROAT, THROAT_SH):
            pc.px(CX + sx, y, BROWN)
            pc.px(CX + sx + 1, y, BROWN)


def draw_eye(pc, ex, ey, dx=0, dy=0, lid=0.0, grumpy_side=1):
    """
    lid: 0 = normal heavy lid (grumpy), 0.5 = half closed, 1 = closed.
    dx, dy: pupil offset for looking around.
    grumpy_side: +1 for the left eye (slants down toward the centre).
    """
    r = EYE_R
    # bump + ring
    for y in range(int(ey - r - 2), int(ey + r + 2)):
        for x in range(int(ex - r - 2), int(ex + r + 2)):
            d = math.hypot(x + 0.5 - ex, y + 0.5 - ey)
            if d <= r + 1.2:
                pc.px(x, y, BASE if y < ey else SHADE)
            if d <= r:
                pc.px(x, y, RING if y < ey + 2 else RING_SH)
    # pupil (big, glossy)
    pr = r - 1.1
    px_, py_ = ex + dx, ey - 0.4 + dy
    for y in range(int(ey - r - 1), int(ey + r + 2)):
        for x in range(int(ex - r - 1), int(ex + r + 2)):
            if math.hypot(x + 0.5 - px_, y + 0.5 - py_) <= pr and \
                    math.hypot(x + 0.5 - ex, y + 0.5 - ey) <= r - 0.3:
                pc.px(x, y, PUPIL)
    # glints
    gx, gy = int(px_ - 1.6), int(py_ - 1.8)
    pc.px(gx, gy, GLINT)
    pc.px(gx + 1, gy, GLINT)
    pc.px(gx, gy + 1, GLINT)
    pc.px(int(px_ + 1.5), int(py_ + 1.2), RING)
    # brown streaks below/outside the eye (from the photos)
    side = -1 if ex < CX else 1
    for i in range(4):
        pc.px(int(ex + side * (2 + i * 0.5)), int(ey + r + i * 0.8), BROWN)
    pc.px(int(ex - side * 3), int(ey + r + 0.5), BROWN)
    pc.px(int(ex - side * 3), int(ey + r + 1.5), BROWN_D)
    # eyelid: heavy and slanted (inner corner lower) for the deadpan look
    base_cover = 0.32
    if lid >= 0:
        cover = base_cover + (1 - base_cover) * lid
    else:  # eyes widened (looking up at something interesting)
        cover = base_cover * (1 + lid)
    lid_slant = max(lid, 0.0)
    top = ey - r - 1
    for x in range(int(ex - r - 1), int(ex + r + 2)):
        inner = (x + 0.5 - ex) * (-side) / r  # +1 toward the centre line
        line_y = top + (2 * r + 1.5) * cover + inner * 1.2 * (1 - lid_slant) * (1 if lid >= 0 else 0.3)
        last = None
        for y in range(int(top), int(ey + r + 2)):
            if y < line_y and math.hypot(x + 0.5 - ex, y + 0.5 - ey) <= r + 1.2:
                pc.px(x, y, LIGHT if y < ey - r + 1 else BASE)
                last = y
        if last is not None and math.hypot(x + 0.5 - ex, last + 0.5 - ey) <= r + 0.2:
            pc.px(x, last, OUTLINE if lid < 1 else SHADE2)
    # lime horn tip on top of the bump, leaning outward
    hx = int(ex + side * 1)
    for i, w in enumerate([1, 2, 3]):
        for k in range(w):
            pc.px(hx + side * (2 - i) + k - (w // 2), int(ey - r - 3 + i), LIME if i else LIME_HI)


def outline(pc, colour=OUTLINE):
    filled = {(x, y) for y in range(pc.h) for x in range(pc.w) if pc.grid[y][x]}
    for (x, y) in list(filled):
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in filled and 0 <= nx < pc.w and 0 <= ny < pc.h:
                pc.grid[ny][nx] = colour


# ==========================================================================
# Base sprite
# ==========================================================================
def build_frog() -> PixelCanvas:
    pc = PixelCanvas(GW, GH, CELL)

    # dome
    for y in range(GH):
        for x in range(GW):
            if in_body(x, y) and y <= jaw_y(x):
                pc.px(x, y, shade_body(pc, x, y))

    # pale lime stripe down the snout (subtle, like the photos)
    for y in range(9, JAW - 3):
        x = CX
        if y < 13 or y > JAW - 7:
            if bayer(x, y) < 0.6:
                pc.px(x, y, STRIPE)
        else:
            pc.px(x, y, STRIPE)
            if 18 <= y <= 28:
                pc.px(x + 1, y, STRIPE if bayer(x + 1, y) < 0.5 else LIGHT)
        if y in (17, 23):
            pc.px(x, y, LIME_HI)

    # pale mint speckles
    for sx, sy in [(-14, 16), (-3, 19), (11, 20), (17, 15),
                   (-19, 23), (7, 27), (-13, 30), (21, 29), (3, 11)]:
        if pc.get(CX + sx, sy) in (BASE, LIGHT, SHADE):
            pc.px(CX + sx, sy, HI)

    # bold brown blotches: (x offset, y, w, h, slant)
    blotches = [
        # lip-line row, the strongest pattern in reference 3
        (-22, 35, 4, 2, 0.4), (-14, 36, 4, 2, 0.2), (-6, 36, 3, 2, 0),
        (6, 36, 3, 2, 0), (12, 35, 6, 2, -0.2), (20, 35, 4, 2, -0.4),
        # cheek streaks running down toward the lip
        (-18, 28, 2, 5, 0.3), (-11, 30, 2, 3, 0.2), (17, 26, 2, 6, -0.4),
        (10, 30, 2, 3, -0.2), (-24, 30, 2, 3, 0.5), (24, 29, 2, 4, -0.5),
        # dots across the head
        (-7, 16, 2, 1, 0), (8, 18, 2, 1, 0), (-12, 21, 2, 2, 0),
        (14, 21, 2, 1, 0), (3, 23, 1, 1, 0), (-3, 12, 2, 1, 0),
    ]
    for bx, by, bw, bh, sl in blotches:
        for j in range(bh):
            for i in range(bw):
                x = int(round(CX + bx + i + sl * j))
                y = by + j
                if pc.get(x, y) and y < jaw_y(x):
                    pc.px(x, y, BROWN_D if (j == bh - 1 and bh > 1) or (i == bw - 1 and bw > 2) else BROWN)

    # mouth line + cream lip
    for x in range(GW):
        jy = jaw_y(x)
        if in_body(x, jy):
            pc.px(x, jy, OUTLINE)
            pc.px(x, jy + 1, THROAT)

    draw_throat(pc, 0)
    draw_legs(pc)
    # redraw lip after throat so it stays crisp
    for x in range(GW):
        jy = jaw_y(x)
        if in_body(x, jy):
            pc.px(x, jy, OUTLINE)

    # eyes (default: looking at you, heavy-lidded)
    for ex, ey in EYES:
        draw_eye(pc, ex, ey)

    # wet glints on top of the head
    for gx, gy in [(-11, 12), (-10, 12), (9, 13)]:
        if pc.get(CX + gx, gy) in (BASE, LIGHT, HI):
            pc.px(CX + gx, gy, "#D8F5E6")

    outline(pc)
    return pc


# ==========================================================================
# Animation frames (each frame redraws only what changes)
# ==========================================================================
def eye_frame(dx=0, dy=0, lid=0.0) -> str:
    pc = PixelCanvas(GW, GH, CELL)
    for ex, ey in EYES:
        draw_eye(pc, ex, ey, dx, dy, lid)
    # restore outline pixels around bumps that the frame may cover
    return pc.to_paths(OX, OY)


def throat_frame(puff) -> str:
    pc = PixelCanvas(GW, GH, CELL)
    draw_throat(pc, puff)
    # outline on the throat's lower edge, then legs on top (as in the base)
    filled = {(x, y) for y in range(GH) for x in range(GW) if pc.grid[y][x]}
    for (x, y) in list(filled):
        if (x, y + 1) not in filled and y + 1 < GH:
            pc.grid[y + 1][x] = OUTLINE
    draw_legs(pc)
    return pc.to_paths(OX, OY)


# 12-second master timeline (percent ranges) shared by eyes and the firefly
LOOP = 12
EYE_STATES = {
    # name: (dx, dy, lid, [(start%, end%), ...])
    "half":   (0, 0, 0.55, [(14.0, 14.6), (15.2, 15.8), (82.0, 82.5), (83.2, 83.6),
                            (84.4, 84.8), (85.4, 85.8)]),
    "closed": (0, 0, 1.0, [(14.6, 15.2), (82.5, 83.2), (84.8, 85.4)]),
    "left":   (-1.9, 0.3, 0.0, [(28.0, 40.0)]),
    "right":  (1.9, 0.3, 0.0, [(90.0, 96.0)]),
    "up":     (0.3, -1.3, -0.65, [(57.0, 74.0)]),
}


def window_keyframes(name, windows):
    """Opacity keyframes: visible only inside the given % windows."""
    stops = ["0%{opacity:0}"]
    for a, b in windows:
        stops.append(f"{a}%{{opacity:1}}")
        stops.append(f"{b}%{{opacity:0}}")
    stops.append("100%{opacity:0}")
    return f"@keyframes {name}{{{''.join(stops)}}}"


# ==========================================================================
# Scene dressing
# ==========================================================================
def pothos_leaf(cx, cy, size, angle, fill, vein):
    """Heart-shaped pothos leaf (Big Bald's tank plant), as a pixel polygon."""
    pc = PixelCanvas(W // 4, H // 4, 4)
    pts = []
    for i in range(48):
        t = i / 48 * 2 * math.pi
        # classic heart curve, tip pointing along +y before rotation
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        x, y = x * size / 16, -y * size / 16
        ca, sa = math.cos(angle), math.sin(angle)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    pc.poly(pts, fill)
    # midrib
    for k in range(int(size * 1.6)):
        t = k / (size * 1.6)
        x, y = 0, -size * 0.6 + t * size * 1.6
        ca, sa = math.cos(angle), math.sin(angle)
        pc.px(int(cx + x * ca - y * sa), int(cy + x * sa + y * ca), vein)
    return pc


def scenery() -> str:
    out = []
    # backdrop: a few dithered layers to suggest a dim terrarium/woodland
    bg = PixelCanvas(W // 4, H // 4, 4)
    for y in range(bg.h):
        t = max(0.0, (y - 60) / 60.0) * 0.5
        for x in range(bg.w):
            if bayer(x, y) < t:
                bg.px(x, y, MEDIUM)
    # mossy ground + shallow water he sits in
    bg.ellipse(55, 106, 50, 9, MEDIUM)
    bg.ellipse(55, 106, 44, 6.5, DEEP, dither=0.45)
    bg.ellipse(55, 106.5, 38, 4.5, DARK)
    for x in range(22, 90, 5):
        bg.px(x, 105 + (x % 3), DEEP)
    out.append(bg.to_paths())

    # pothos leaves drooping in from the top corners
    leaves = [
        (16, 6, 11, 0.5, FOREST, DEEP), (34, -1, 9, -0.25, DEEP, MEDIUM),
        (98, 4, 12, -0.55, FOREST, DEEP), (84, 14, 8, 0.15, DEEP, MEDIUM),
        (6, 26, 7, 1.0, DEEP, MEDIUM),
    ]
    vine = PixelCanvas(W // 4, H // 4, 4)
    for x in range(0, W // 4):
        y = int(4 + 6 * math.sin(x / 9.0) + (x / 30.0) ** 2)
        vine.px(x, y, "#9FB98E" if bayer(x, y) < 0.5 else DEEP)
    out.append(vine.to_paths())
    for lf in leaves:
        out.append(pothos_leaf(*lf).to_paths())
    return "".join(out)


def sparkles() -> str:
    """Floating pixel decorations, echoing the About-Me reference."""
    items = [
        ("plus", 52, 150, VERDIGRIS, 0), ("ring", 392, 176, FOREST, 1.2),
        ("plus", 404, 300, FOREST, 2.0), ("dot", 40, 300, VERDIGRIS, 0.6),
        ("ring", 30, 222, DEEP, 2.6), ("dot", 380, 120, MINT, 1.8),
        ("plus", 360, 360, VERDIGRIS, 3.1), ("dot", 70, 380, FOREST, 0.3),
    ]
    out = []
    for kind, x, y, c, d in items:
        if kind == "plus":
            g = (f'<rect x="{x}" y="{y - 8}" width="4" height="20" fill="{c}"/>'
                 f'<rect x="{x - 8}" y="{y}" width="20" height="4" fill="{c}"/>')
        elif kind == "ring":
            g = (f'<rect x="{x - 4}" y="{y - 8}" width="12" height="4" fill="{c}"/>'
                 f'<rect x="{x - 4}" y="{y + 8}" width="12" height="4" fill="{c}"/>'
                 f'<rect x="{x - 8}" y="{y - 4}" width="4" height="12" fill="{c}"/>'
                 f'<rect x="{x + 8}" y="{y - 4}" width="4" height="12" fill="{c}"/>')
        else:
            g = f'<rect x="{x}" y="{y}" width="8" height="8" fill="{c}"/>'
        out.append(f'<g class="sp" style="animation-delay:-{d}s">{g}</g>')
    return "".join(out)


def ambient_fireflies() -> str:
    spots = [(70, 250, 0), (372, 236, 1.5), (110, 96, 3), (330, 420, 2.2)]
    out = []
    for i, (x, y, d) in enumerate(spots):
        out.append(
            f'<g class="af a{i % 2}" style="animation-delay:-{d}s">'
            f'<circle cx="{x + 2}" cy="{y + 2}" r="12" fill="url(#glow)"/>'
            f'<rect x="{x}" y="{y}" width="4" height="4" fill="{MINT}"/></g>'
        )
    return "".join(out)


def landing_firefly() -> str:
    """Flies in, lands on his head between the eyes, glows, flies off."""
    lx, ly = OX + CX * CELL - 6, OY + 4 * CELL  # landing spot (top of head)
    body = (
        f'<circle cx="{lx + 6}" cy="{ly + 4}" r="40" fill="url(#glow)" class="ffg"/>'
        f'<rect x="{lx - 8}" y="{ly - 8}" width="10" height="6" fill="{MINT}" opacity=".85" class="wing"/>'
        f'<rect x="{lx + 10}" y="{ly - 8}" width="10" height="6" fill="{MINT}" opacity=".85" class="wing"/>'
        f'<rect x="{lx - 2}" y="{ly - 3}" width="16" height="6" fill="{OUTLINE}"/>'
        f'<rect x="{lx}" y="{ly + 3}" width="12" height="9" fill="{VERDIGRIS}"/>'
        f'<rect x="{lx + 3}" y="{ly + 4}" width="6" height="6" fill="{CREAM}"/>'
    )
    return f'<g class="lf">{body}</g>'


# ==========================================================================
# Caption
# ==========================================================================
CAP1A = "Big Bald"
CAP1B = " — Senior Code Reviewer"
CAP2 = "(Has never approved a PR.)"


def text_run(s, x, y, scale, fill):
    out = [f'<g fill="{fill}">']
    for i, ch in enumerate(s):
        if ch == " ":
            continue
        out.append(f'<use xlink:href="#{glyph_id(ch)}" '
                   f'transform="translate({fmt(x + i * GLYPH_ADV * scale)} {fmt(y)}) scale({fmt(scale)})"/>')
    out.append("</g>")
    return "".join(out)


def caption() -> str:
    s1, s2 = 2.2, 2.2
    line1 = CAP1A + CAP1B
    w1 = text_width(line1, s1)
    w2 = text_width(CAP2, s2)
    x1 = (W - w1) / 2
    x2 = (W - w2) / 2
    py = 474
    ph = 72
    out = [
        f'<rect x="14" y="{py}" width="{W - 28}" height="{ph}" rx="8" fill="{MEDIUM}" '
        f'stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>',
        # little pixel "nails" like a woodland signpost
        f'<rect x="24" y="{py + 10}" width="4" height="4" fill="{DEEP}"/>',
        f'<rect x="{W - 28}" y="{py + 10}" width="4" height="4" fill="{DEEP}"/>',
        f'<rect x="24" y="{py + ph - 14}" width="4" height="4" fill="{DEEP}"/>',
        f'<rect x="{W - 28}" y="{py + ph - 14}" width="4" height="4" fill="{DEEP}"/>',
        text_run(CAP1A, x1, py + 15, s1, CREAM),
        text_run(" " * len(CAP1A) + CAP1B, x1, py + 15, s1, MINT),
        text_run(CAP2, x2, py + 43, s2, VERDIGRIS),
    ]
    return "".join(out)


# ==========================================================================
# Assemble
# ==========================================================================
def build() -> str:
    frog = build_frog()

    eye_layers, eye_css = [], []
    for name, (dx, dy, lid, windows) in EYE_STATES.items():
        eye_layers.append(f'<g class="e e-{name}">{eye_frame(dx, dy, lid)}</g>')
        eye_css.append(window_keyframes(f"k-{name}", windows))
        eye_css.append(f".e-{name}{{animation-name:k-{name}}}")

    throat = (f'<g class="br b1">{throat_frame(1)}</g>'
              f'<g class="br b2">{throat_frame(2)}</g>')

    css = f"""
.e,.br{{opacity:0;animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-timing-function:steps(1,end)}}
{''.join(eye_css)}
.br{{animation-duration:3.4s}}
.b1{{animation-name:b1}}.b2{{animation-name:b2}}
@keyframes b1{{0%{{opacity:0}}40%{{opacity:1}}50%{{opacity:0}}72%{{opacity:1}}82%{{opacity:0}}100%{{opacity:0}}}}
@keyframes b2{{0%{{opacity:0}}50%{{opacity:1}}72%{{opacity:0}}100%{{opacity:0}}}}
.lf{{animation:lf {LOOP}s ease-in-out infinite;opacity:0}}
@keyframes lf{{
 0%,48%{{opacity:0;transform:translate(170px,-150px)}}
 50%{{opacity:1;transform:translate(150px,-140px)}}
 53%{{transform:translate(90px,-90px)}}
 56%{{transform:translate(30px,-40px)}}
 59%{{transform:translate(0,0)}}
 71%{{opacity:1;transform:translate(0,0)}}
 75%{{transform:translate(-50px,-60px)}}
 79%{{opacity:1;transform:translate(-140px,-110px)}}
 81%,100%{{opacity:0;transform:translate(-170px,-130px)}}
}}
.ffg{{animation:ffg 1.6s ease-in-out infinite}}
@keyframes ffg{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
.wing{{animation:wing .18s steps(1,end) infinite}}
@keyframes wing{{50%{{opacity:.15}}}}
.sp{{animation:sp 5s ease-in-out infinite}}
@keyframes sp{{0%,100%{{opacity:.45;transform:translateY(0)}}50%{{opacity:1;transform:translateY(-6px)}}}}
.af{{animation:af0 8s ease-in-out infinite}}.af.a1{{animation-name:af1;animation-duration:10s}}
@keyframes af0{{0%,100%{{opacity:.2;transform:translate(0,0)}}50%{{opacity:1;transform:translate(14px,-16px)}}}}
@keyframes af1{{0%,100%{{opacity:.25;transform:translate(0,0)}}50%{{opacity:1;transform:translate(-12px,-10px)}}}}
.rip{{animation:rip 4s ease-out infinite;transform-box:fill-box;transform-origin:center}}
.rip2{{animation-delay:-2s}}
@keyframes rip{{0%{{opacity:.7;transform:scale(.6)}}100%{{opacity:0;transform:scale(1.25)}}}}
@media (prefers-reduced-motion:reduce){{
 *{{animation:none!important}}
 .e,.br,.lf{{opacity:0}}
}}
"""
    # Preview aid: BB_FRAME=closed|half|left|right|up|b1|b2|firefly freezes one pose.
    frame = os.environ.get("BB_FRAME")
    if frame:
        css += "*{animation:none!important}"
        css += ".lf{opacity:1!important}" if frame == "firefly" else f".e-{frame},.{frame}{{opacity:1!important}}"

    title = "Big Bald — Senior Code Reviewer (Has never approved a PR.)"
    desc = ("Pixel-art portrait of Big Bald, Alysha's pacman frog: a chunky turquoise-green dome "
            "with raised eyes, little lime horns, a pale stripe down his snout, brown markings "
            "along his lip and cheeks, a cream throat and tiny pale toes, sitting in shallow water "
            "under pothos leaves with a deadpan, unimpressed expression. He breathes, blinks, "
            "side-eyes, and watches a firefly land on his head.")

    defs = (
        f'<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>'
        f'<radialGradient id="glow"><stop offset="0" stop-color="{VERDIGRIS}" stop-opacity=".6"/>'
        f'<stop offset="1" stop-color="{VERDIGRIS}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="halo"><stop offset="0" stop-color="{DEEP}" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="{DEEP}" stop-opacity="0"/></radialGradient>'
        + font_defs(CAP1A + CAP1B + CAP2)
    )

    pool_cx, pool_cy = OX + CX * CELL, OY + 50 * CELL
    ripples = (f'<ellipse class="rip" cx="{pool_cx}" cy="{pool_cy}" rx="170" ry="22" fill="none" '
               f'stroke="{VERDIGRIS}" stroke-opacity=".5" stroke-width="2"/>'
               f'<ellipse class="rip rip2" cx="{pool_cx}" cy="{pool_cy}" rx="170" ry="22" fill="none" '
               f'stroke="{VERDIGRIS}" stroke-opacity=".5" stroke-width="2"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d" shape-rendering="crispEdges">
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>{css}</style>
<defs>{defs}</defs>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="{DARK}"/>
<circle cx="{W / 2}" cy="{OY + 150}" r="210" fill="url(#halo)" shape-rendering="auto"/>
{scenery()}
<g shape-rendering="auto">{ripples}</g>
{sparkles()}
<g shape-rendering="auto">{ambient_fireflies()}</g>
<g id="bigbald">{frog.to_paths(OX, OY)}{throat}{''.join(eye_layers)}</g>
{landing_firefly()}
{caption()}
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="none" stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>
</svg>
"""


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    data = build()
    if os.environ.get("BB_OUT"):
        OUT = os.environ["BB_OUT"]
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({len(data.encode()) / 1024:.1f} KB)")

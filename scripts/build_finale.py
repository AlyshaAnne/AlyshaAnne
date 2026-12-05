"""
Phase 7 — "Find Me Beyond the Valley" + "Until Our Next Adventure..."

    content/socials.toml -> assets/portals/<id>.svg       (build_portals.py)
    closing scene        -> assets/footer/closing.svg
    README.md            -> <!-- BEGIN/END GENERATED: finale -->

The closing scene is a 36-second seamless loop: Moomin and Snufkin (the
approved header sprites with walking legs added) walk the trail toward the
mountains with stepping feet, fade over the crest and return; Big Bald (the
approved mascot, via valley_pond) rests by the pond, breathes, blinks, catches
a passing firefly, looks satisfied and side-eyes the viewer. Clouds, shooting
stars, fireflies, swaying trees and water shimmer run on their own timings.

Run:  python scripts/build_finale.py
"""

from __future__ import annotations

import math
import os
import random

import build_header as hdr
import valley_pond as vp
from build_cards import esc, pixel_text, replace_block, svg_open, write
from build_portals import build_portal
from illustrations import pine, round_tree
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, BB_CREAM, PixelCanvas, bayer, font_defs, fmt,
    sprite_paths, text_width,
)
from valley_common import GLOW_DEFS, ROOT, VALLEY_CSS, fireflies, load_toml, sparkle

W, H = 1200, 600
C = 4
GW, GH = W // C, H // C            # 300 x 150 cells
LOOP = 36.0
README = os.path.join(ROOT, "README.md")

# ---- walking variants of the approved header sprites (only the legs are new)
MOOMIN_BODY = hdr.MOOMIN[:18] + [
    "kkmmWWWWWWWWWWWk........",
    "kWkmmWWWWWWWWWWk........",
    ".kkkmmWWWWWWWWk.........",
]
MOOMIN_LEGS = (["....kWWk...kWWk.........", "...kWWk.....kWWk........", "..kkkk......kkkk........"],
               [".....kWWk.kWWk..........", ".....kWWk.kWWk..........", ".....kkkk.kkkk.........."])
SNUF_BODY = hdr.SNUFKIN[:22]
SNUF_LEGS = (["...kgk.....kgk....", "..kgk.......kgk...", ".kkk.........kkk.."],
             [".....kgk.kgk......", ".....kgk.kgk......", "....kkk..kkk......"])

# ---- trail centre line (cells), from the foreground up to the mountain pass
TRAIL = [(70, 152), (92, 143), (86, 135), (104, 128), (132, 122), (158, 118), (178, 115), (194, 113), (206, 111)]


def trail_samples(n=240):
    segs = list(zip(TRAIL, TRAIL[1:]))
    lens = [math.dist(a, b) for a, b in segs]
    total = sum(lens)
    out = []
    for i in range(n + 1):
        d = total * i / n
        for (a, b), L in zip(segs, lens):
            if d <= L or (a, b) == segs[-1]:
                t = min(1, d / L)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, i / n))
                break
            d -= L
    return out


# --------------------------------------------------------------------------
# Static landscape
# --------------------------------------------------------------------------
def landscape(rng) -> PixelCanvas:
    pc = PixelCanvas(GW, GH, C)
    pc.rect(0, 0, GW, GH, DARK)
    for y in range(58, 100):                                   # horizon glow
        for x in range(GW):
            if bayer(x, y) < (y - 58) / 42 * 0.33:
                pc.px(x, y, MEDIUM)
    for _ in range(90):                                        # stars, kept off the credits
        x, y = rng.randrange(GW), rng.randrange(0, 70)
        if 40 < x < 260 and y < 40:
            continue
        pc.px(x, y, rng.choice([DEEP, DEEP, VERDIGRIS, MINT]))
    # moon (as in the banner)
    mx, my = 266, 26
    pc.ring(mx, my, 12, 18, MEDIUM, dither=0.5)
    pc.ring(mx, my, 10, 13, DEEP, dither=0.5)
    pc.ellipse(mx, my, 10, 10, CREAM)
    for cx, cy, r in [(262, 22, 2.0), (269, 29, 1.5), (260, 30, 1.1)]:
        pc.ellipse(cx, cy, r, r, MINT)

    # far snow-capped range (sharp peaks, moonlit right-facing slopes)
    peaks = [(-5, 96), (18, 74), (36, 86), (58, 66), (80, 82), (104, 70), (124, 84), (150, 60), (172, 80),
             (194, 68), (214, 82), (236, 70), (258, 86), (282, 72), (305, 90)]
    tops = []
    for x in range(GW):
        for (x1, y1), (x2, y2) in zip(peaks, peaks[1:]):
            if x1 <= x < x2:
                tops.append(y1 + (y2 - y1) * (x - x1) / (x2 - x1))
                break
    for x in range(GW):
        top = int(round(tops[x]))
        pc.rect(x, top, x + 1, 112, MEDIUM)
        lit = x + 1 < GW and tops[x + 1] > tops[x]
        if lit:
            for y in range(top, min(112, top + 16)):
                if bayer(x, y) < 1.0 - (y - top) / 16:
                    pc.px(x, y, DEEP)
        if top < 78:                                           # snow caps on the high peaks
            depth = int((78 - top) * 0.45) + 1
            for y in range(top, top + depth):
                if bayer(x, y) < 1.0 - (y - top) / (depth + 1) * 0.6:
                    pc.px(x, y, CREAM if lit else MINT)
    # mist in the valley
    for y in range(98, 112):
        for x in range(GW):
            if bayer(x, y) < (y - 98) / 14 * 0.45:
                pc.px(x, y, DEEP)
    # forest treeline
    x = -2
    while x < GW + 4:
        h = rng.randrange(6, 14)
        for i in range(h):
            half = int((h - i) / 2.6)
            pc.rect(int(x) - half, 113 - i, int(x) + half + 1, 114 - i, DARK)
        x += rng.uniform(3, 6)
    pc.rect(0, 112, GW, 115, DARK)
    # meadow
    pc.rect(0, 114, GW, GH, MEDIUM)
    for y in range(114, 122):
        for x in range(GW):
            if bayer(x, y) < 0.5 - (y - 114) / 16:
                pc.px(x, y, DEEP)
    # the trail (tapers into the distance)
    for x, y, t in trail_samples(400):
        w = 9 * (1 - t) + 1.2
        for dx in range(int(-w), int(w) + 1):
            px, py = int(x + dx), int(y)
            edge = abs(dx) >= int(w)
            pc.px(px, py, FOREST if edge else DEEP)
            pc.px(px, py + 1, FOREST if edge else DEEP)
            if not edge and bayer(px, py) < 0.06:
                pc.px(px, py, MINT)
    # pond (bottom right)
    pc.ellipse(250, 141, 48, 9.5, DEEP)
    pc.ellipse(250, 141.5, 46.5, 8.5, DARK)
    for y in range(135, 150, 2):
        for _ in range(4):
            x0 = rng.randrange(208, 290)
            if pc.get(x0, y) == DARK:
                for i in range(rng.randrange(2, 7)):
                    if pc.get(x0 + i, y) == DARK:
                        pc.px(x0 + i, y, MEDIUM)
    # grass tufts + wildflowers
    for _ in range(170):
        x, y = rng.randrange(0, GW), rng.randrange(118, GH)
        if pc.get(x, y) != MEDIUM:
            continue
        pc.px(x, y, DEEP)
        pc.px(x - 1, y - 1, DEEP)
        pc.px(x + 1, y - 1, FOREST if rng.random() < 0.3 else DEEP)
    for _ in range(46):
        x, y = rng.randrange(2, GW - 2), rng.randrange(120, GH - 1)
        if pc.get(x, y) == MEDIUM:
            pc.px(x, y, CREAM if rng.random() < 0.6 else MINT)
            pc.px(x, y + 1, FOREST)
    # tree trunks (canopies are separate, swaying layers)
    for tx, base in [(18, 150), (44, 146), (290, 132)]:
        pc.rect(tx - 1, base - 24, tx + 2, base, DARK)
    return pc


def canopy(cx, base, r, kind, seed) -> str:
    pc = PixelCanvas(GW, GH, C)
    if kind == "pine":
        pine(pc, cx, base, int(r * 3.2), int(r * 1.6))
        for y in range(GH):
            for x in range(GW):
                if pc.get(x, y) == DARK:
                    pc.px(x, y, DEEP if bayer(x, y) < 0.2 else MEDIUM)
                elif pc.get(x, y) == MEDIUM:
                    pc.px(x, y, FOREST)
    else:
        round_tree(pc, cx, base, r, trunk=int(r * 0.9))
    return pc.to_paths(0, 0)


# --------------------------------------------------------------------------
def build_closing() -> str:
    rng = random.Random(77)
    chars = set()
    out = [f'<rect width="{W}" height="{H}" fill="{DARK}"/>']
    # drifting clouds (behind everything in the sky; seamless: they leave and re-enter off-screen)
    cloud = ["......mmmm..........", "...mmmmmmmmm..mmm...", ".mmmmmmmmmmmmmmmmmm.",
             "mmmmmmmmmmmmmmmmmmmm", ".mmmmmmmmmmmmmmmmmm.", "...dddddddddddddd..."]
    clouds, cloud_css = [], ""
    for k, (x, y, cell, dur) in enumerate([(140, 168, 5, 95), (560, 210, 4, 120), (900, 236, 6, 80)]):
        # each cloud starts at its resting x (the static frame) and wraps around off-screen
        cw = 20 * cell
        lead = (x + cw) / (W + 2 * cw)
        cloud_css += (f"@keyframes cl{k}{{0%{{transform:translateX(0)}}{100 * (1 - lead):.2f}%{{transform:translateX({W + cw - x}px)}}"
                      f"{100 * (1 - lead) + 0.01:.2f}%{{transform:translateX({-cw - x}px)}}100%{{transform:translateX(0)}}}}")
        clouds.append(f'<g style="animation:cl{k} {dur}s linear infinite" opacity=".7">'
                      + sprite_paths(cloud, {"m": MEDIUM, "d": DEEP}, cell, x, y) + "</g>")
    pc = landscape(rng)
    out.append(pc.to_paths(0, 0))
    out += clouds
    # moon glow + twinkles
    out.append(f'<circle class="glow" style="animation-duration:8s" cx="{266 * C + 2}" cy="{26 * C + 2}" r="120" '
               f'fill="url(#warm)" opacity=".7" shape-rendering="auto"/>')
    for k in range(22):
        x, y = rng.randrange(10, W - 10), rng.randrange(8, 260)
        if 160 < x < 1040 and y < 170:
            continue
        out.append(f'<rect class="tw" style="animation-delay:-{rng.random() * 5:.1f}s;animation-duration:{4 + k % 4}s" '
                   f'x="{x}" y="{y}" width="3" height="3" fill="{MINT if k % 3 else CREAM}"/>')
    # shooting stars (rare, brief)
    for k, (x0, y0, dur, delay) in enumerate([(300, 40, 17, 4), (760, 70, 29, 15), (980, 180, 23, 9)]):
        out.append(f'<g class="shoot" style="animation-duration:{dur}s;animation-delay:-{delay}s">'
                   f'<path d="M{x0} {y0}l-70 -24" stroke="url(#tail)" stroke-width="2.5" stroke-linecap="round" '
                   f'shape-rendering="auto"/><rect x="{x0 - 2}" y="{y0 - 2}" width="4" height="4" fill="{CREAM}"/></g>')

    # credits
    lines = [("STILL EXPLORING. STILL LEARNING. STILL CAUSING A LITTLE MAYHEM.", 2, MINT, 36, 0.4),
             ("UNTIL OUR NEXT ADVENTURE...", 4, CREAM, 70, 1.6),
             ("— FORG", 2.5, VERDIGRIS, 128, 3.0)]
    for text, s, col, y, d in lines:
        chars |= set(text)
        out.append(f'<g class="credit" style="animation-delay:{d}s">'
                   + pixel_text(text, (W - text_width(text, s)) / 2, y, s, col) + "</g>")

    # swaying tree canopies
    for cx, base, r, kind, delay in [(18, 128, 9, "pine", 0.0), (44, 124, 10, "round", 1.2), (290, 110, 9, "round", 2.1)]:
        out.append(f'<g class="sway" style="animation-delay:-{delay}s;animation-duration:{6 + delay:.1f}s">'
                   f'{canopy(cx, base, r, kind, 3)}</g>')

    # signpost: "More adventures ahead..."
    sx, sy = 236, 520
    t1, t2 = "MORE ADVENTURES", "AHEAD..."
    chars |= set(t1 + t2)
    w1 = text_width(t1, 1.5) + 18
    w2 = text_width(t2, 1.5) + 26
    out.append(f'<rect x="{sx - 3}" y="{sy - 56}" width="6" height="62" fill="{DEEP}"/>'
               f'<rect x="{sx - 3}" y="{sy - 56}" width="2" height="62" fill="{FOREST}"/>'
               f'<rect x="{sx - w1 / 2:.1f}" y="{sy - 60}" width="{w1:.1f}" height="20" rx="2" fill="{DEEP}" stroke="{DARK}" stroke-width="2"/>'
               + pixel_text(t1, sx - w1 / 2 + 9, sy - 55, 1.5, CREAM)
               + f'<path d="M{sx - 10} {sy - 34}h{w2 - 4:.1f}l10 10l-10 10h-{w2 - 4:.1f}z" fill="{DEEP}" stroke="{DARK}" stroke-width="2"/>'
               + pixel_text(t2, sx - 2, sy - 28, 1.5, CREAM))

    # ---- walking companions
    samples = trail_samples(240)
    walk = [s for s in samples if 0.24 <= s[2] <= 0.97]
    keys = []
    n = 14
    for i in range(n + 1):
        x, y, t = walk[int(i * (len(walk) - 1) / n)]
        sc = 1.0 - 0.5 * (t - 0.24) / 0.73
        keys.append((6 + 80 * i / n, x * C, y * C + 4, sc))
    x0, y0 = keys[0][1], keys[0][2]
    stops = [f"0%{{transform:translate({fmt(x0)}px,{fmt(y0)}px) scale(1);opacity:0}}"]
    for pct, x, y, sc in keys:
        stops.append(f"{pct:.2f}%{{transform:translate({fmt(x)}px,{fmt(y)}px) scale({sc:.3f});opacity:1}}")
    xe, ye, sce = keys[-1][1:]
    stops.append(f"93%{{transform:translate({fmt(xe + 10)}px,{fmt(ye - 3)}px) scale({sce:.3f});opacity:0}}")
    stops.append(f"100%{{transform:translate({fmt(x0)}px,{fmt(y0)}px) scale(1);opacity:0}}")
    walk_css = "@keyframes walk{" + "".join(stops) + "}"
    cs = 2.4

    def walker(body, legs, legend, flip, ox, phase):
        bw = len(body[0])
        rows = len(body) + 3
        oy = -rows * cs
        b = sprite_paths(body, legend, cs, ox - bw * cs / 2, oy, flip=flip)
        la = sprite_paths(legs[0], legend, cs, ox - bw * cs / 2, oy + len(body) * cs, flip=flip)
        lb = sprite_paths(legs[1], legend, cs, ox - bw * cs / 2, oy + len(body) * cs, flip=flip)
        return (f'<g class="bobw" style="animation-delay:-{phase}s">{b}</g>'
                f'<g class="legA" style="animation-delay:-{phase}s">{la}</g>'
                f'<g class="legB" style="animation-delay:-{phase}s">{lb}</g>')

    pair = (walker(MOOMIN_BODY, MOOMIN_LEGS, hdr.MOOMIN_LEGEND, False, -30, 0.0)
            + walker(SNUF_BODY, SNUF_LEGS, hdr.SNUFKIN_LEGEND, True, 26, 0.3))
    mid = keys[n // 3]
    out.append(f'<g style="animation:walk {LOOP}s linear infinite" '
               f'transform="translate({fmt(mid[1])} {fmt(mid[2])}) scale({mid[3]:.3f})">{pair}</g>')

    # glowing mushrooms + ferns
    mush = [".vvv.", "vwvvv", ".ccc.", "..c..", "..c.."]
    for k, (mx_, my_) in enumerate([(170, 572), (230, 590), (640, 588), (1150, 592), (560, 560)]):
        out.append(f'<circle class="glow" style="animation-delay:-{k * 0.8:.1f}s" cx="{mx_ + 6}" cy="{my_ + 4}" r="22" '
                   f'fill="url(#glow)" shape-rendering="auto"/>'
                   + sprite_paths(mush, {"v": VERDIGRIS, "w": MINT, "c": CREAM}, 3, mx_, my_ - 6))
    fern = ["..f....f..", ".f.f..f.f.", "f..f.ff..f", "...fdf....", "....d....."]
    for k, fx in enumerate([96, 410, 690, 1080]):
        out.append(f'<g class="sway" style="animation-delay:-{k * 0.9:.1f}s">'
                   + sprite_paths(fern, {"f": FOREST, "d": DEEP}, 4, fx, 578) + "</g>")

    # pond: moon reflection, ripples, reeds
    for k, y in enumerate(range(548, 594, 7)):
        w = 46 - k * 5 + (k % 2) * 8
        out.append(f'<rect class="tw" style="animation-delay:-{k * 0.5:.1f}s;animation-duration:{3 + k % 3}s" '
                   f'x="{1064 - w / 2 + (k % 3 - 1) * 5:.1f}" y="{y}" width="{w}" height="3" fill="{CREAM if k < 2 else MINT}" '
                   f'opacity="{0.75 - k * 0.07:.2f}"/>')
    for k, (rx_, ry_) in enumerate([(930, 566), (1010, 586), (1130, 572)]):
        out.append(f'<ellipse class="ring" style="animation-delay:-{k * 2.2:.1f}s" cx="{rx_}" cy="{ry_}" rx="18" ry="4" '
                   f'fill="none" stroke="{DEEP}" stroke-width="1.5" shape-rendering="auto"/>')
    for k, rx_ in enumerate([1168, 1180, 1190, 822, 834]):
        h = 40 + (k * 11) % 26
        out.append(f'<g class="sway" style="animation-delay:-{k * 0.7:.1f}s;animation-duration:{4 + k % 3}s">'
                   f'<rect x="{rx_}" y="{H - h}" width="3" height="{h}" fill="{DEEP}"/>'
                   f'<rect x="{rx_ - 1}" y="{H - h - 10}" width="5" height="12" fill="{FOREST}"/></g>')

    # ---- Big Bald by the pond: breathe, blink, catch a passing firefly, side-eye
    bx, by = 760, 584
    mouth_y = by + vp.MOUTH_DY
    hover = (690, mouth_y - 2)
    frog = (vp.frog_base()
            + f'<g class="br" style="animation:br1 3.2s steps(1) infinite">{vp.throat_frame(1)}</g>'
            + f'<g class="br" style="animation:br2 3.2s steps(1) infinite">{vp.throat_frame(2)}</g>'
            + f'<g class="tr" style="animation:bbclosed {LOOP}s linear infinite">{vp.eye_frame(lid=1.0)}</g>'
            + f'<g class="tr" style="animation:bbhalf {LOOP}s linear infinite">{vp.eye_frame(lid=0.55)}</g>'
            + f'<g class="tr" style="animation:bbside {LOOP}s linear infinite">{vp.eye_frame(-1.9, 0.3, 0.3)}</g>')
    out.append(f'<ellipse cx="{bx}" cy="{by + 2}" rx="56" ry="8" fill="{DEEP}" opacity=".7" shape-rendering="auto"/>')
    out.append(f'<g transform="translate({bx} {by})"><g style="transform-box:fill-box;transform-origin:50% 100%;'
               f'animation:bbsq {LOOP}s linear infinite">{frog}</g></g>')
    # tongue (horizontal, toward the hovering firefly)
    tl = bx - hover[0]
    out.append(f'<g class="tr" style="animation:tgo {LOOP}s linear infinite"><g style="transform-box:fill-box;'
               f'transform-origin:100% 50%;animation:tg {LOOP}s linear infinite">'
               f'<rect x="{hover[0]}" y="{fmt(mouth_y - 1.5)}" width="{tl}" height="3" fill="{BB_CREAM}"/>'
               f'<rect x="{hover[0] - 2}" y="{fmt(mouth_y - 3)}" width="6" height="6" fill="{BB_CREAM}"/></g></g>')
    # the firefly: drifts in, hovers, gets eaten, returns at the end of the loop
    out.append(f'<g style="animation:bug {LOOP}s ease-in-out infinite" transform="translate({hover[0]} {fmt(hover[1])})">'
               f'<circle cx="0" cy="0" r="11" fill="url(#glow)" shape-rendering="auto"/>'
               f'<rect x="-2" y="-2" width="4" height="4" fill="{CREAM}"/>'
               f'<rect class="tw" style="animation-duration:.3s" x="-6" y="-5" width="3" height="2" fill="{MINT}"/>'
               f'<rect class="tw" style="animation-duration:.3s" x="3" y="-5" width="3" height="2" fill="{MINT}"/></g>')
    heart = ["v.v", "vvv", ".v."]
    out.append(f'<g class="tr" style="animation:hto {LOOP}s linear infinite"><g style="animation:ht {LOOP}s ease-out infinite">'
               + sprite_paths(heart, {"v": VERDIGRIS}, 3, bx - 18, by - vp.FH - 8)
               + sprite_paths(heart, {"v": MINT}, 2.5, bx + 8, by - vp.FH - 14) + "</g></g>")

    out.append(fireflies(W, H, 16, 61, y_min=300))
    out.append(sparkle(1030, 470, 1.0, MINT, 2))
    out.append(sparkle(140, 470, 2.5, CREAM, 2))

    def P(t):
        return f"{100 * t / LOOP:.3f}%"
    eat = 12.3
    bug_css = (f"@keyframes bug{{0%{{transform:translate(520px,470px);opacity:0}}3%{{opacity:1}}"
               f"{P(5)}{{transform:translate(600px,500px)}}{P(9)}{{transform:translate({hover[0]}px,{fmt(hover[1])}px)}}"
               f"{P(10.5)}{{transform:translate({hover[0] + 4}px,{fmt(hover[1] - 5)}px)}}"
               f"{P(eat - 0.2)}{{transform:translate({hover[0]}px,{fmt(hover[1])}px);opacity:1}}"
               f"{P(eat)}{{transform:translate({hover[0]}px,{fmt(hover[1])}px);opacity:0}}"
               f"{P(34)}{{transform:translate(520px,470px);opacity:0}}100%{{transform:translate(520px,470px);opacity:0}}}}")

    def pulse(name, windows):
        st = ["0%{opacity:0}"]
        for a, b in windows:
            st += [f"{P(a - 0.01)}{{opacity:0}}", f"{P(a)}{{opacity:1}}", f"{P(b)}{{opacity:1}}", f"{P(b + 0.01)}{{opacity:0}}"]
        return f"@keyframes {name}{{{''.join(st)}100%{{opacity:0}}}}"

    frog_css = (pulse("bbclosed", [(4.0, 4.15), (17.0, 17.15), (27.4, 27.55), (31.0, 31.15)])
                + pulse("bbhalf", [(12.8, 14.4)])
                + pulse("bbside", [(20.0, 22.6)])
                + pulse("tgo", [(eat - 0.25, eat + 0.2)])
                + pulse("hto", [(12.9, 14.0)])
                + f"@keyframes tg{{0%,{P(eat - 0.25)}{{transform:scaleX(0)}}{P(eat - 0.05)}{{transform:scaleX(1)}}"
                  f"{P(eat + 0.2)}{{transform:scaleX(0)}}100%{{transform:scaleX(0)}}}}"
                + f"@keyframes ht{{0%,{P(12.9)}{{transform:translateY(0)}}{P(14.0)}{{transform:translateY(-18px)}}100%{{transform:translateY(-18px)}}}}"
                + f"@keyframes bbsq{{0%,{P(eat + 0.15)}{{transform:scale(1,1)}}{P(eat + 0.35)}{{transform:scale(1.06,.93)}}"
                  f"{P(eat + 0.6)}{{transform:scale(1,1)}}{P(13.2)}{{transform:scale(1.1,1.08)}}{P(14.2)}{{transform:scale(1.1,1.08)}}"
                  f"{P(14.6)}{{transform:scale(1,1)}}100%{{transform:scale(1,1)}}}}")

    css = (VALLEY_CSS
           + ".tr,.br,.shoot{opacity:0}.credit{animation:credit 2.6s ease-out both}"
           "@keyframes credit{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:translateY(0)}}"
           "@keyframes br1{0%{opacity:0}33%{opacity:1}66%{opacity:0}}@keyframes br2{0%,33%{opacity:0}66%{opacity:1}100%{opacity:0}}"
           ".cloud{animation:cloud 90s linear infinite}@keyframes cloud{from{transform:translateX(-160px)}to{transform:translateX(1260px)}}"
           ".shoot{animation:shoot 20s linear infinite}"
           "@keyframes shoot{0%,94%{transform:translate(0,0);opacity:0}95%{opacity:1}98%{transform:translate(170px,58px);opacity:0}100%{opacity:0}}"
           ".ring{transform-box:fill-box;transform-origin:50% 50%;animation:ring 6s ease-out infinite}"
           "@keyframes ring{0%{transform:scale(.3);opacity:0}15%{opacity:.9}100%{transform:scale(1.8);opacity:0}}"
           ".legA{animation:legA .64s steps(1) infinite}.legB{opacity:0;animation:legB .64s steps(1) infinite}"
           "@keyframes legA{0%{opacity:1}50%{opacity:0}}@keyframes legB{0%{opacity:0}50%{opacity:1}}"
           ".bobw{animation:bobw .64s steps(1) infinite}@keyframes bobw{0%{transform:translateY(0)}50%{transform:translateY(-2px)}}"
           + walk_css + bug_css + frog_css + cloud_css)
    defs = (GLOW_DEFS
            + f'<linearGradient id="tail" gradientUnits="objectBoundingBox" x1="0" y1="0" x2="1" y2="1">'
              f'<stop offset="0" stop-color="{CREAM}"/><stop offset="1" stop-color="{CREAM}" stop-opacity="0"/></linearGradient>'
            + font_defs("".join(sorted(chars))))
    desc = ("Closing scene, pixel art at night: Moomin and Snufkin fan-art walk together along a winding woodland "
            "trail toward snow-capped mountains under the moon, past a wooden signpost reading 'More adventures "
            "ahead...'. In the foreground Big Bald the pacman frog rests beside a pond with the moon reflected in it, "
            "breathing, blinking and now and then catching a firefly. Clouds drift, shooting stars cross the sky, "
            "trees sway and mushrooms glow. Credits: Still exploring. Still learning. Still causing a little mayhem. "
            "Until our next adventure... — Forg")
    return svg_open(W, H, "Until our next adventure...", desc, css, defs) + "".join(out) + "</svg>\n"


# --------------------------------------------------------------------------
def md(portals) -> str:
    def card(p):
        alt = f"{p['name']} — {p['tagline']}: {p['alt']}. {p['handle']}"
        return f'<a href="{esc(p["url"])}"><img src="./assets/portals/{p["id"]}.svg" width="250" alt="{esc(alt)}" /></a>'
    rows = [portals[i:i + 3] for i in range(0, len(portals), 3)]
    lines = ["## 🌲 Find Me Beyond the Valley", "", "*Every trail leads somewhere new...*", ""]
    for row in rows:
        lines += ['<p align="center">', "&nbsp;\n".join(card(p) for p in row), "</p>"]
    closing_alt = ("Closing scene: Moomin and Snufkin walk a moonlit woodland trail toward distant mountains, past a "
                   "signpost reading More adventures ahead..., while Big Bald rests by a pond catching fireflies. "
                   "Still exploring. Still learning. Still causing a little mayhem. Until our next adventure... — Forg")
    lines += [
        "",
        "## 🌄 Until Our Next Adventure...",
        "",
        f'<p align="center"><img src="./assets/footer/closing.svg" width="100%" alt="{esc(closing_alt)}" /></p>',
    ]
    return "\n".join(lines)


def main():
    portals = load_toml("socials.toml")["portal"]
    pdir = os.path.join(ROOT, "assets", "portals")
    keep = set()
    for i, p in enumerate(portals):
        write(os.path.join(pdir, f"{p['id']}.svg"), build_portal(p, i))
        keep.add(f"{p['id']}.svg")
    for f in os.listdir(pdir):
        if f.endswith(".svg") and f not in keep:
            os.remove(os.path.join(pdir, f))
    write(os.path.join(ROOT, "assets", "footer", "closing.svg"), build_closing())
    print(f"wrote assets/portals/ ({len(portals)} portals) and assets/footer/closing.svg")
    with open(README, encoding="utf-8") as f:
        readme = f.read()
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(replace_block(readme, "finale", md(portals)))
    print("updated README.md (finale section only)")


if __name__ == "__main__":
    main()

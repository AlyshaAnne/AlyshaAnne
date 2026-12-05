"""
"Find Me Beyond the Valley" portal cards (Phase 7).

Each portal is a 260x330 card: an animated pixel-art location (static scene
on a PixelCanvas + small animated SVG layers), the platform name in the pixel
font, a tagline, the address and a call-to-action. Content comes from
content/socials.toml; build_finale.py calls build_portal() for each entry.
"""

from __future__ import annotations

import random

from build_cards import SANS, esc, pixel_text, svg_open
from illustrations import pine, round_tree
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, BB_LIME, PixelCanvas, bayer, font_defs, fmt,
    sprite_paths, text_width,
)
from valley_common import GLOW_DEFS, VALLEY_CSS, sparkle

W, H = 260, 330
IX, IY, C = 12, 12, 4                 # illustration origin and cell size
GW, GH, GROUND = 59, 38, 30           # 236 x 152 px
IW, IH = GW * C, GH * C


def P(gx, gy):
    """grid -> svg coordinates"""
    return IX + gx * C, IY + gy * C


def night(pc, rng, ground=True, moon=None):
    pc.rect(0, 0, GW, GH, DARK)
    for y in range(12, GROUND):
        for x in range(GW):
            if bayer(x, y) < (y - 12) / 18 * 0.35:
                pc.px(x, y, MEDIUM)
    for _ in range(16):
        pc.px(rng.randrange(GW), rng.randrange(0, 14), rng.choice([DEEP, DEEP, VERDIGRIS, MINT]))
    if moon:
        mx, my = moon
        pc.ring(mx, my, 3.5, 5, MEDIUM, dither=0.5)
        pc.ellipse(mx, my, 3, 3, CREAM)
        pc.px(mx + 1, my - 1, MINT)
    if ground:
        pc.rect(0, GROUND, GW, GH, MEDIUM)
        pc.rect(0, GROUND, GW, GROUND + 1, DEEP)
        for _ in range(26):
            x, y = rng.randrange(GW), rng.randrange(GROUND + 1, GH)
            pc.px(x, y, DEEP)
        for _ in range(5):
            x, y = rng.randrange(2, GW - 2), rng.randrange(GROUND + 2, GH - 1)
            pc.px(x, y, CREAM)
            pc.px(x, y + 1, FOREST)


def glow(gx, gy, r=18, cls="glow", delay=0.0, grad="glow"):
    x, y = P(gx, gy)
    return (f'<circle class="{cls}" style="animation-delay:-{delay:.1f}s" cx="{fmt(x + 2)}" cy="{fmt(y + 2)}" '
            f'r="{r}" fill="url(#{grad})" shape-rendering="auto"/>')


# --------------------------------------------------------------------------
# Scenes: draw the static part on `pc`, return animated SVG layers + extra CSS
# --------------------------------------------------------------------------
def scene_messenger(pc, rng):
    night(pc, rng, moon=(50, 6))
    round_tree(pc, 52, GROUND, 7, trunk=5)
    pine(pc, 3, GROUND, 14, 7)
    # mailbox on a post
    pc.rect(15, 19, 17, GROUND + 1, DEEP)
    pc.rect(8, 12, 24, 19, DEEP)
    pc.rect(9, 11, 23, 12, DEEP)
    pc.rect(9, 12, 23, 13, FOREST)                    # moonlit roof
    pc.rect(22, 13, 24, 19, FOREST)                   # front face
    pc.rect(10, 15, 21, 16, DARK)                     # the letter slot
    pc.rect(24, 9, 25, 16, MINT)                      # flag pole + flag
    pc.rect(25, 9, 29, 11, VERDIGRIS)
    # lantern post
    pc.rect(41, 10, 42, GROUND + 1, DEEP)
    pc.rect(36, 10, 42, 11, DEEP)
    pc.px(36, 11, DARK)
    pc.rect(35, 12, 38, 16, DEEP)
    pc.px(36, 13, CREAM)
    pc.px(36, 14, MINT)
    # a pile of letters by the post
    for i, (x, y) in enumerate([(19, 28), (22, 29), (26, 28), (24, 27)]):
        pc.rect(x, y, x + 5, y + 3, CREAM if i % 2 == 0 else MINT)
        pc.px(x + 2, y + 1, DEEP)
    lx, ly = P(13, 14)
    letter = sprite_paths(["cccccccc", "cmcccmcc", "ccmcmccc", "cccmcccc", "cccccccc"],
                          {"c": CREAM, "m": DEEP}, 3, lx, ly)
    layers = [glow(36, 13, 26, delay=0.3),
              f'<g class="lantern">{sprite_paths(["c", "w"], {"c": CREAM, "w": MINT}, 4, *P(36, 13))}</g>',
              f'<g class="mail">{letter}</g>']
    css = (".mail{animation:mail 5.5s ease-in-out infinite}"
           "@keyframes mail{0%{transform:translate(0,6px);opacity:0}20%{opacity:1}"
           "55%{transform:translate(0,-14px);opacity:1}80%{transform:translate(10px,-30px);opacity:0}100%{transform:translate(10px,-30px);opacity:0}}"
           ".lantern{animation:flick 1.7s steps(3) infinite}@keyframes flick{0%,100%{opacity:1}40%{opacity:.6}70%{opacity:.9}}")
    return layers, css


def scene_lab(pc, rng):
    night(pc, rng, moon=None)
    # wooden wall of a tree-hollow lab
    pc.rect(0, 0, GW, GROUND, MEDIUM)
    for y in range(0, GROUND, 4):
        for x in range(GW):
            if bayer(x, y) < 0.25:
                pc.px(x, y, DARK)
    pc.rect(0, GROUND, GW, GH, DARK)
    pc.rect(0, GROUND, GW, GROUND + 1, DEEP)
    # neural-network board
    pc.rect(31, 3, 57, 19, DEEP)
    pc.rect(32, 4, 56, 18, DARK)
    # shelf with potion bottles
    pc.rect(3, 19, 28, 20, DEEP)
    for i, (bx, liq) in enumerate([(5, VERDIGRIS), (12, FOREST), (19, MINT), (24, VERDIGRIS)]):
        pc.rect(bx + 1, 12, bx + 3, 14, MINT)          # neck
        pc.rect(bx, 14, bx + 4, 19, DEEP)              # glass
        pc.rect(bx, 16, bx + 4, 19, liq)               # liquid
        pc.px(bx, 14, CREAM)
    # work table with crystal cluster
    pc.rect(30, 25, 57, 26, DEEP)
    pc.rect(31, 26, 32, GROUND, DEEP)
    pc.rect(55, 26, 56, GROUND, DEEP)
    for dx, h, c in [(36, 7, VERDIGRIS), (39, 10, MINT), (42, 6, FOREST), (45, 8, VERDIGRIS)]:
        for i in range(h):
            w = 1 if i > h - 3 else 2
            pc.rect(dx - w // 2, 25 - i, dx + w - w // 2 + 0, 26 - i, c)
        pc.px(dx, 25 - h, CREAM)
    pc.rect(48, 22, 53, 25, MEDIUM)                  # little notebook on the table
    pc.rect(48, 22, 53, 23, CREAM)
    # network nodes + pulsing connections (SVG)
    layers = [glow(40, 20, 30, delay=0.5), glow(14, 16, 26, delay=1.4)]
    nodes = [[(35, 7), (35, 11), (35, 15)], [(44, 6), (44, 10.5), (44, 15)], [(53, 8), (53, 13)]]
    lines = []
    for a, b in zip(nodes, nodes[1:]):
        for (x0, y0) in a:
            for (x1, y1) in b:
                (sx, sy), (ex, ey) = P(x0 + .5, y0 + .5), P(x1 + .5, y1 + .5)
                lines.append(f'<line x1="{fmt(sx)}" y1="{fmt(sy)}" x2="{fmt(ex)}" y2="{fmt(ey)}"/>')
    layers.append(f'<g stroke="{DEEP}" stroke-width="1.5" shape-rendering="auto">{"".join(lines)}</g>')
    layers.append(f'<g class="pulse" stroke="{VERDIGRIS}" stroke-width="1.5" stroke-dasharray="3 9" '
                  f'shape-rendering="auto">{"".join(lines)}</g>')
    for k, layer in enumerate(nodes):
        for (x, y) in layer:
            px, py = P(x, y)
            layers.append(f'<rect class="glow" style="animation-delay:-{k * 0.5 + y * 0.05:.2f}s" x="{fmt(px)}" '
                          f'y="{fmt(py)}" width="5" height="5" fill="{VERDIGRIS}"/>'
                          f'<rect x="{fmt(px + 1.5)}" y="{fmt(py + 1.5)}" width="2" height="2" fill="{CREAM}"/>')
    # bubbles rising from the bottles
    for k, bx in enumerate([7, 14, 21, 26, 6, 20]):
        x, y = P(bx, 12)
        layers.append(f'<rect class="bubble" style="animation-delay:-{k * 0.7:.1f}s" x="{fmt(x)}" y="{fmt(y)}" '
                      f'width="3" height="3" fill="{MINT}"/>')
    css = (".pulse{animation:pulse 1.6s linear infinite}@keyframes pulse{to{stroke-dashoffset:-24}}"
           ".bubble{animation:bubble 3.6s ease-in infinite}"
           "@keyframes bubble{0%{transform:translateY(0);opacity:0}15%{opacity:1}100%{transform:translateY(-34px);opacity:0}}")
    return layers, css


def scene_observatory(pc, rng):
    night(pc, rng, moon=(54, 5))
    pine(pc, 57, GROUND, 12, 6)
    # domed observatory
    pc.rect(4, 19, 26, GROUND + 1, DEEP)
    pc.rect(4, 19, 26, 20, FOREST)
    for x in range(5, 26, 3):
        pc.rect(x, 21, x + 1, GROUND, MEDIUM)
    pc.ellipse(15, 19, 11, 8, DEEP)
    pc.ellipse(15, 18.5, 10.5, 7.5, DEEP)
    for y in range(11, 19):                          # moonlit side of the dome
        for x in range(15, 26):
            if pc.get(x, y) == DEEP and bayer(x, y) < 0.45:
                pc.px(x, y, FOREST)
    pc.rect(13, 11, 16, 19, DARK)                    # dome slit
    # telescope tube pointing at the stars
    for i in range(12):
        pc.rect(14 + i, 13 - i, 17 + i, 15 - i, VERDIGRIS if i % 4 else MINT)
    pc.rect(9, 23, 13, 27, DARK)                     # door
    pc.px(12, 25, MINT)
    # chart board on an easel
    pc.rect(33, 9, 55, 24, DEEP)
    pc.rect(34, 10, 54, 23, DARK)
    for i in range(5):
        pc.px(36 + i // 2, 24 + i, DEEP)
        pc.px(52 - i // 2, 24 + i, DEEP)
    pc.rect(35, 22, 54, 23, MEDIUM)                  # chart axis
    # glowing instrument (orb on a stand)
    pc.rect(29, 25, 30, GROUND, DEEP)
    pc.rect(27, 30, 32, 31, DEEP)
    layers = [glow(29, 23, 18, delay=0.2)]
    ox, oy = P(28, 22)
    layers.append(f'<circle class="glow" cx="{fmt(ox + 6)}" cy="{fmt(oy + 4)}" r="6" fill="{VERDIGRIS}" shape-rendering="auto"/>'
                  f'<rect x="{fmt(ox + 3)}" y="{fmt(oy + 1)}" width="2" height="2" fill="{CREAM}"/>')
    # animated bars + a moving indicator line
    for k, (bx, h) in enumerate([(37, 5), (41, 8), (45, 6), (49, 10)]):
        x, y = P(bx, 22)
        layers.append(f'<rect class="bar" style="animation-delay:-{k * 0.8:.1f}s" x="{fmt(x)}" y="{fmt(y - h * C)}" '
                      f'width="10" height="{h * C}" fill="{FOREST if k % 2 else VERDIGRIS}"/>')
    x0, y0 = P(36, 18)
    layers.append(f'<path class="pulse" d="M{fmt(x0)} {fmt(y0)}l16 -8l16 6l16 -14l16 4" fill="none" stroke="{CREAM}" '
                  f'stroke-width="1.5" stroke-dasharray="4 4" shape-rendering="auto"/>')
    # twinkling stars
    for k in range(9):
        x, y = P(rng.randrange(30, 58), rng.randrange(1, 8))
        layers.append(f'<rect class="tw" style="animation-delay:-{k * 0.6:.1f}s" x="{fmt(x)}" y="{fmt(y)}" '
                      f'width="3" height="3" fill="{MINT if k % 2 else CREAM}"/>')
    css = (".bar{transform-box:fill-box;transform-origin:50% 100%;animation:bar 3.2s ease-in-out infinite alternate}"
           "@keyframes bar{from{transform:scaleY(.55)}to{transform:scaleY(1)}}"
           ".pulse{animation:pulse 1.6s linear infinite}@keyframes pulse{to{stroke-dashoffset:-16}}")
    return layers, css


def scene_journal(pc, rng):
    night(pc, rng, ground=False)
    # cosy wall + round window with the moon
    pc.rect(0, 0, GW, GH, MEDIUM)
    for y in range(GH):
        for x in range(GW):
            if bayer(x, y) < 0.18:
                pc.px(x, y, DARK)
    pc.ellipse(46, 9, 8, 7, DEEP)
    pc.ellipse(46, 9, 7, 6, DARK)
    pc.ellipse(48, 7, 2.2, 2.2, CREAM)
    pc.rect(39, 8, 53, 9, DEEP)
    pc.rect(45, 3, 46, 15, DEEP)
    # desk
    pc.rect(0, 26, GW, GH, DEEP)
    pc.rect(0, 26, GW, 27, FOREST)
    # open journal (two pages)
    pc.rect(15, 20, 29, 28, CREAM)
    pc.rect(29, 20, 43, 28, CREAM)
    pc.rect(28, 20, 30, 28, MINT)
    for y in range(22, 27, 2):
        pc.rect(17, y, 27, y + 1, MINT)
        pc.rect(31, y, 41 - (y % 4), y + 1, MINT)
    pc.rect(14, 28, 44, 29, DARK)
    # ink bottle
    pc.rect(47, 22, 53, 27, DARK)
    pc.rect(48, 20, 52, 22, DEEP)
    pc.px(48, 23, VERDIGRIS)
    # candle
    pc.rect(6, 18, 10, 27, CREAM)
    pc.rect(6, 18, 7, 27, MINT)
    pc.rect(4, 26, 12, 27, DEEP)
    layers = [glow(8, 15, 30, delay=0.1, grad="warm"), glow(8, 15, 14)]
    fx, fy = P(7, 14)
    layers.append(f'<g class="flame">{sprite_paths([".c.", "cwc", "cwc", ".v."], {"c": CREAM, "w": MINT, "v": VERDIGRIS}, 3, fx, fy)}</g>')
    # turning page: hinged on the spine
    sx, sy = P(29, 20)
    layers.append(f'<g class="page"><rect x="{fmt(sx)}" y="{fmt(sy)}" width="{14 * C}" height="{8 * C}" fill="{CREAM}"/>'
                  f'<rect x="{fmt(sx + 8)}" y="{fmt(sy + 8)}" width="40" height="3" fill="{MINT}"/>'
                  f'<rect x="{fmt(sx + 8)}" y="{fmt(sy + 16)}" width="32" height="3" fill="{MINT}"/></g>')
    # quill dipping into the ink
    qx, qy = P(50, 9)
    quill = sprite_paths(["....cc", "...cwc", "..cwc.", ".cwc..", "cwc...", "wc....", "d.....", "d....."],
                         {"c": CREAM, "w": MINT, "d": DEEP}, 3, qx - 6, qy)
    layers.append(f'<g class="quill">{quill}</g>')
    css = (".flame{transform-box:fill-box;transform-origin:50% 100%;animation:flame 1.3s ease-in-out infinite alternate}"
           "@keyframes flame{0%{transform:scale(1,1)}50%{transform:scale(.85,1.15)}100%{transform:scale(1.1,.9)}}"
           ".page{transform-box:fill-box;transform-origin:0% 50%;animation:page 7s ease-in-out infinite}"
           "@keyframes page{0%,45%{transform:scaleX(1)}70%,100%{transform:scaleX(-1)}}"
           ".quill{transform-box:fill-box;transform-origin:0% 100%;animation:quill 4s ease-in-out infinite}"
           "@keyframes quill{0%,100%{transform:rotate(0) translateY(0)}30%{transform:rotate(-8deg) translateY(-3px)}"
           "60%{transform:rotate(4deg) translateY(2px)}}")
    return layers, css


def scene_letter(pc, rng):
    night(pc, rng, moon=(8, 6))
    round_tree(pc, 54, GROUND, 6, trunk=4)
    # meadow flowers
    for x in range(2, GW - 2, 4):
        y = GROUND - 1 + (x * 7) % 3
        pc.px(x, y, CREAM if x % 8 else MINT)
        pc.px(x, y + 1, FOREST)
        pc.px(x + 1, y + 1, DEEP)
    for (x, y) in [(10, 27), (46, 28), (20, 29), (38, 27)]:
        pc.rect(x, y, x + 3, y + 2, FOREST)
        pc.px(x + 1, y - 1, CREAM)
    # floating envelope (SVG)
    ex, ey = P(17, 8)
    ew, eh = 25 * C, 16 * C
    env = (f'<rect x="{fmt(ex)}" y="{fmt(ey)}" width="{ew}" height="{eh}" fill="{CREAM}"/>'
           f'<rect x="{fmt(ex)}" y="{fmt(ey + eh - 4)}" width="{ew}" height="4" fill="{MINT}"/>'
           f'<path d="M{fmt(ex)} {fmt(ey)}L{fmt(ex + ew / 2)} {fmt(ey + eh * 0.58)}L{fmt(ex + ew)} {fmt(ey)}" '
           f'fill="none" stroke="{DEEP}" stroke-width="3"/>'
           f'<path d="M{fmt(ex)} {fmt(ey + eh)}L{fmt(ex + ew * 0.38)} {fmt(ey + eh * 0.45)}M{fmt(ex + ew)} {fmt(ey + eh)}'
           f'L{fmt(ex + ew * 0.62)} {fmt(ey + eh * 0.45)}" fill="none" stroke="{MINT}" stroke-width="2"/>')
    # frog-shaped wax seal: a little green dome with two eye bumps
    seal = sprite_paths([".k.....k.", "kwk...kwk", "kvvvvvvvk", "vvvvvvvvv", "vfvvvvvfv", ".vvvvvvv.", "..vvvvv.."],
                        {"k": DARK, "w": CREAM, "v": FOREST, "f": BB_LIME}, 3, ex + ew / 2 - 13.5, ey + eh * 0.5 - 4)
    sp = sparkle(ex + ew / 2 + 14, ey + eh * 0.5 - 4, 0.0, CREAM, 2)
    layers = [glow(29, 16, 46, delay=0.4, grad="warm"),
              f'<g class="float">{env}{seal}{sp}</g>']
    heart = ["v.v", "vvv", ".v."]
    layers.append(f'<g class="heart">{sprite_paths(heart, {"v": VERDIGRIS}, 3, ex + ew - 10, ey - 6)}</g>')
    css = (".float{animation:float 4s ease-in-out infinite alternate}"
           "@keyframes float{from{transform:translateY(2px)}to{transform:translateY(-4px)}}"
           ".heart{opacity:0;animation:heart 9s ease-out infinite}"
           "@keyframes heart{0%,70%{transform:translateY(0);opacity:0}76%{opacity:1}92%{transform:translateY(-22px);opacity:0}100%{opacity:0}}")
    return layers, css


SCENES = {"messenger": scene_messenger, "lab": scene_lab, "observatory": scene_observatory,
          "journal": scene_journal, "letter": scene_letter}


# --------------------------------------------------------------------------
def build_portal(p: dict, index: int) -> str:
    rng = random.Random(100 + index)
    pc = PixelCanvas(GW, GH, C)
    layers, scene_css = SCENES[p["scene"]](pc, rng)
    name = p["name"].upper()
    button = p.get("button", "ENTER PORTAL")
    chars = name + button
    clip = f'<clipPath id="ill"><rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="9"/></clipPath>'
    out = [f'<rect width="{W}" height="{H}" rx="14" fill="{DARK}"/>',
           f'<g clip-path="url(#ill)">{pc.to_paths(IX, IY)}{"".join(layers)}']
    for k in range(3):
        fx, fy = rng.randrange(IX + 20, IX + IW - 20), rng.randrange(IY + 20, IY + IH - 40)
        out.append(f'<g class="drift" style="animation-delay:-{k * 2.3:.1f}s"><g class="ff" style="animation-delay:-{k:.1f}s">'
                   f'<circle cx="{fx + 2}" cy="{fy + 2}" r="8" fill="url(#glow)" shape-rendering="auto"/>'
                   f'<rect x="{fx}" y="{fy}" width="3" height="3" fill="{MINT}"/></g></g>')
    out.append("</g>")
    out.append(f'<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="9" fill="none" stroke="{DEEP}" '
               f'stroke-width="2" shape-rendering="auto"/>')
    # name, tagline, address
    s = min(2.5, (W - 28) / max(1, len(name) * 6 - 1))
    out.append(pixel_text(name, (W - text_width(name, s)) / 2, IY + IH + 18, s, CREAM))
    out.append(f'<text x="{W / 2}" y="{IY + IH + 56}" text-anchor="middle" font-family="{SANS}" font-size="14.5" '
               f'font-style="italic" fill="{VERDIGRIS}">{esc(p["tagline"])}</text>')
    out.append(f'<text x="{W / 2}" y="{IY + IH + 78}" text-anchor="middle" font-family="{SANS}" font-size="12" '
               f'fill="{MINT}">{esc(p["handle"])}</text>')
    # call to action
    bw = text_width(button, 2) + 40
    bx, by = (W - bw) / 2, H - 50
    out.append(f'<rect class="glow" style="animation-duration:2.8s" x="{fmt(bx - 3)}" y="{by - 3}" width="{fmt(bw + 6)}" '
               f'height="38" rx="8" fill="none" stroke="{VERDIGRIS}" stroke-opacity=".5" stroke-width="2" shape-rendering="auto"/>')
    out.append(f'<rect x="{fmt(bx)}" y="{by}" width="{fmt(bw)}" height="32" rx="6" fill="{FOREST}" shape-rendering="auto"/>')
    out.append(pixel_text(button, bx + 12, by + 9, 2, DARK))
    out.append(sprite_paths(["..###", "...##", "..#.#", ".#...", "#...."], {"#": DARK}, 2,
                            bx + 12 + text_width(button, 2) + 8, by + 11))
    # illuminated frame + corner gems
    out.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13" fill="none" stroke="{DEEP}" '
               f'stroke-width="2" shape-rendering="auto"/>')
    out.append(f'<rect class="glow" style="animation-delay:-{index * 0.7:.1f}s;animation-duration:4s" x="4" y="4" '
               f'width="{W - 8}" height="{H - 8}" rx="11" fill="none" stroke="{VERDIGRIS}" stroke-opacity=".4" '
               f'stroke-width="2.5" shape-rendering="auto"/>')
    for gx, gy in [(9, 9), (W - 15, 9), (9, H - 15), (W - 15, H - 15)]:
        out.append(f'<rect x="{gx + 2}" y="{gy}" width="2" height="6" fill="{MINT}"/>'
                   f'<rect x="{gx}" y="{gy + 2}" width="6" height="2" fill="{MINT}"/>')
    out.append(sparkle(W - 16, IY + IH + 62, index * 0.9, MINT, 1.5))
    out.append(sparkle(16, IY + IH + 62, index * 0.9 + 2, CREAM, 1.5))

    title = f"{p['name']} — {p['tagline']}"
    desc = f"Portal card: {p['alt']}. {p['name']}: {p['handle']}."
    return svg_open(W, H, title, desc, VALLEY_CSS + scene_css, GLOW_DEFS + clip + font_defs(chars)) \
        + "".join(out) + "</svg>\n"

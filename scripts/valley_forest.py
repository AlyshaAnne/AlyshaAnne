"""The Skill Forest — one pixel tree species per language, height = share of code."""

from __future__ import annotations

import math
import random

from build_cards import SANS, esc, pixel_text, svg_open, wrap_sans
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, PixelCanvas, bayer, font_defs, fmt, sprite_paths,
    text_width,
)
from valley_common import (
    GLOW_DEFS, VALLEY_CSS, fireflies, forest_languages, is_preview, preview_badge, silhouette_ridge,
    starfield,
)

W, H = 880, 410
CELL = 4
GROUND_Y = 300                 # top of the ground strip
MAX_TREE = 236                 # px height of the largest language's tree
MIN_TREE = 64                  # decorative minimum for small languages (marked on their sign)
BARK = DEEP


# --------------------------------------------------------------------------
# Species: each draws trunk (static) and canopy (swaying) on separate canvases.
# h, w are in cells; canvases share the same size so they line up.
# --------------------------------------------------------------------------
def trunk(pc, cx, base, top, wd=1, colour=BARK):
    pc.rect(cx - wd, top, cx + wd + 1, base, colour)
    pc.rect(cx - wd, top, cx - wd + 1, base, MEDIUM)


def blob(pc, cx, cy, rx, ry, layers):
    for i, (c, k) in enumerate(layers):
        pc.ellipse(cx + i * rx * 0.12, cy - i * ry * 0.15, rx * k, ry * k, c)


def sp_pine(tr, cn, cx, base, h, w):
    trunk(tr, cx, base, base - max(2, h // 6))
    tiers = max(2, h // 9)
    for t in range(tiers):
        tb = base - max(2, h // 6) - t * (h - h // 6) // (tiers + 1)
        th = (h - h // 6) // tiers + 3
        half = w / 2 * (1 - t / (tiers + 0.6))
        for i in range(th):
            hw = int(half * (1 - i / th))
            cn.rect(cx - hw, tb - i, cx + hw + 1, tb - i + 1, DEEP)
            if hw > 0:
                cn.px(cx + hw, tb - i, FOREST)
                cn.px(cx - hw, tb - i, MEDIUM)
    cn.px(cx, base - h, VERDIGRIS)


def sp_oak(tr, cn, cx, base, h, w):
    th = max(3, h // 3)
    trunk(tr, cx, base, base - th, 1)
    tr.px(cx - 2, base - th // 2, BARK)
    tr.px(cx + 2, base - th // 2 - 1, BARK)
    r = min(w / 2, (h - th) / 1.6)
    cy = base - th - r * 0.7
    for bx, by, k, c in [(0, 0, 1, MEDIUM), (-0.6, 0.25, 0.7, MEDIUM), (0.6, 0.25, 0.7, MEDIUM),
                         (0.1, -0.15, 0.82, DEEP), (0.55, 0.15, 0.5, DEEP), (-0.45, 0.1, 0.5, DEEP),
                         (0.25, -0.45, 0.4, FOREST), (-0.25, -0.3, 0.25, FOREST)]:
        cn.ellipse(cx + bx * r, cy + by * r, r * k, r * k * 0.85, c)


def sp_birch(tr, cn, cx, base, h, w):
    trunk(tr, cx, base, base - h + 3, 1, CREAM)
    for y in range(base - h + 4, base, 3):
        tr.px(cx - 1 + (y % 2), y, DARK)
    r = min(w / 2.6, h / 4)
    for k, (dy, dx) in enumerate([(0.15, 0), (0.27, -0.6), (0.33, 0.6), (0.45, -0.1), (0.55, -0.55), (0.62, 0.5), (0.74, 0)]):
        cn.ellipse(cx + dx * r, base - h * (1 - dy) + r * 0.6, r * 0.75, r * 0.6, FOREST if k % 2 else DEEP)
        cn.px(int(cx + dx * r), int(base - h * (1 - dy) + r * 0.3), MINT)


def sp_willow(tr, cn, cx, base, h, w):
    th = max(3, h // 3)
    trunk(tr, cx, base, base - th - 2, 1)
    r = min(w / 2, h / 2.4)
    top = base - h
    cn.ellipse(cx, top + r * 0.8, r, r * 0.75, DEEP)
    cn.ellipse(cx + r * 0.2, top + r * 0.6, r * 0.6, r * 0.4, FOREST)
    for x in range(int(cx - r), int(cx + r) + 1, 2):
        length = int(r * 0.8 + (h - r) * 0.55 * (1 - abs(x - cx) / (r + 1)))
        for y in range(int(top + r), int(top + r) + length):
            cn.px(x, y, VERDIGRIS if (y + x) % 5 == 0 else FOREST)


def sp_mushroom(tr, cn, cx, base, h, w):
    stem_w = max(1, w // 8)
    trunk(tr, cx, base, base - int(h * 0.65), stem_w, CREAM)
    r = min(w / 2, h / 1.7)
    cap_y = base - h + r * 0.5
    for y in range(int(cap_y - r * 0.5), int(cap_y + r * 0.35)):
        hw = int(r * math.sqrt(max(0, 1 - ((y - cap_y) / (r * 0.6)) ** 2)))
        cn.rect(cx - hw, y, cx + hw + 1, y + 1, VERDIGRIS)
    cn.rect(cx - int(r) + 1, int(cap_y + r * 0.35), cx + int(r), int(cap_y + r * 0.35) + 1, DEEP)
    for sx, sy in [(-0.5, -0.1), (0.3, -0.3), (0.55, 0.1), (-0.1, 0.1)]:
        cn.rect(int(cx + sx * r), int(cap_y + sy * r), int(cx + sx * r) + 2, int(cap_y + sy * r) + 2, MINT)


def sp_crystal(tr, cn, cx, base, h, w):
    trunk(tr, cx, base, base - h // 3, 1, DEEP)
    r = min(w / 2, h / 2)
    for k, (dx, hh, c) in enumerate([(0, 1.0, VERDIGRIS), (-0.55, 0.65, DEEP), (0.55, 0.75, FOREST),
                                     (-0.25, 0.5, MINT), (0.3, 0.45, VERDIGRIS)]):
        sh = int((h - h // 3) * hh)
        sx = cx + dx * r
        sw = max(1, int(r * 0.35))
        for i in range(sh):
            hw = int(sw * min(1, (sh - i) / (sw * 1.5 + 1)))
            cn.rect(int(sx - hw), base - h // 3 - i, int(sx + hw) + 1, base - h // 3 - i + 1, c)
        cn.px(int(sx), base - h // 3 - sh + 1, CREAM)


def sp_cypress(tr, cn, cx, base, h, w):
    trunk(tr, cx, base, base - 3, 1)
    rx = min(w / 3.2, h / 5)
    cy = base - 3 - (h - 3) / 2
    for y in range(base - h, base - 2):
        t = (y - cy) / ((h - 3) / 2)
        hw = int(rx * math.sqrt(max(0, 1 - t * t)) * (0.9 if t < 0 else 1))
        cn.rect(cx - hw, y, cx + hw + 1, y + 1, DEEP)
        if hw:
            cn.px(cx + hw, y, FOREST)
            if y % 3 == 0:
                cn.px(cx - hw + 1, y, MEDIUM)


def sp_maple(tr, cn, cx, base, h, w):
    th = max(3, h // 3)
    trunk(tr, cx, base, base - th, 1)
    r = min(w / 2, (h - th) / 1.3)
    cy = base - th - r * 0.55
    for bx, by, k, c in [(0, 0, 1, DEEP), (-0.7, 0.1, 0.55, DEEP), (0.7, 0.1, 0.55, DEEP),
                         (0, -0.55, 0.55, FOREST), (-0.4, -0.2, 0.4, FOREST), (0.45, -0.25, 0.35, VERDIGRIS)]:
        cn.ellipse(cx + bx * r, cy + by * r, r * k, r * k * 0.7, c)


def sp_fir(tr, cn, cx, base, h, w):
    sp_pine(tr, cn, cx, base, h, w)
    for y in range(base - h + 2, base - 2, 4):
        for x in range(cx - w // 2, cx + w // 2 + 1):
            if cn.get(x, y) and not cn.get(x, y - 1):
                cn.px(x, y, MINT)


def sp_shrub(tr, cn, cx, base, h, w):
    r = min(w / 2, h)
    cn.ellipse(cx, base - r * 0.45, r, r * 0.5, DEEP)
    cn.ellipse(cx + r * 0.2, base - r * 0.6, r * 0.55, r * 0.3, FOREST)
    for k in range(4):
        cn.px(int(cx - r * 0.6 + k * r * 0.4), int(base - r * 0.55 - (k % 2)), CREAM)


SPECIES = {"pine": sp_pine, "oak": sp_oak, "birch": sp_birch, "willow": sp_willow,
           "mushroom": sp_mushroom, "crystal": sp_crystal, "cypress": sp_cypress,
           "maple": sp_maple, "fir": sp_fir, "shrub": sp_shrub}


# --------------------------------------------------------------------------
FERN = ["..f....f..", ".f.f..f.f.", "f..f.ff..f", "...fdf....", "....d....."]
MUSH = [".vvv.....", "vwvvv.vv.", ".ccc.vwvv", "..c...cc.", "..c...c.."]
SHRUB_ROWS = ["...mmmm....", ".mmmdmmmm..", "mmdmmmmdmm.", "mmmmmmmmmmm"]


def sign(x, y, name, pct, max_w, sapling=False) -> tuple[str, str]:
    """Wooden language sign on two posts. Returns (svg, chars)."""
    label, value = name.upper(), f"{pct:.1f}%"
    s = min(1.5, (max_w - 16) / max(1, len(label) * 6 - 1))
    w = max(text_width(label, s), text_width(value, s)) + 16
    out = (f'<rect x="{fmt(x - w / 2 + 6)}" y="{y + 18}" width="3" height="16" fill="{MEDIUM}"/>'
           f'<rect x="{fmt(x + w / 2 - 9)}" y="{y + 18}" width="3" height="16" fill="{MEDIUM}"/>'
           f'<rect x="{fmt(x - w / 2)}" y="{y}" width="{fmt(w)}" height="34" rx="3" fill="{MEDIUM}" '
           f'stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>'
           + pixel_text(label, x - text_width(label, s) / 2, y + 5, s, CREAM)
           + pixel_text(value, x - text_width(value, s) / 2, y + 19, s, VERDIGRIS))
    if sapling:                       # ✧ marker: drawn at the decorative minimum height
        out += (f'<rect x="{fmt(x + w / 2 - 3)}" y="{y - 9}" width="2" height="6" fill="{MINT}"/>'
                f'<rect x="{fmt(x + w / 2 - 5)}" y="{y - 7}" width="6" height="2" fill="{MINT}"/>')
    return out, label + value


def build(stats: dict, cfg: dict) -> str:
    fcfg = cfg["forest"]
    langs = forest_languages(stats, fcfg)
    rng = random.Random(5)
    chars = set()
    out = [f'<rect width="{W}" height="{H}" rx="16" fill="{DARK}"/>', starfield(W, H, 40, 9, y_max=150)]
    out.append(f'<circle cx="120" cy="64" r="15" fill="{CREAM}" opacity=".9" shape-rendering="auto"/>'
               f'<circle cx="126" cy="60" r="12" fill="{DARK}" shape-rendering="auto"/>')   # crescent
    # layered scenery (parallax)
    out.append(f'<g class="par1" opacity=".7">{silhouette_ridge(W + 20, GROUND_Y - 10, 110, 7, MEDIUM)}</g>')
    out.append(f'<g class="par2">{silhouette_ridge(W + 20, GROUND_Y + 4, 60, 3, MEDIUM)}</g>')
    title = "THE SKILL FOREST"
    chars |= set(title)
    out.append(pixel_text(title, 28, 24, 2.5, CREAM))

    n = len(langs)
    if n == 0:
        out.append(f'<text x="{W / 2}" y="{H / 2}" text-anchor="middle" font-family="{SANS}" font-size="15" '
                   f'fill="{MINT}">No language data available yet.</text>')
    top = max(p for _, p in langs) if langs else 1
    slot = (W - 60) / max(n, 1)
    species_cfg = fcfg["species"]
    fallback = fcfg["fallback"]["cycle"]
    gw = int(slot // CELL)
    gh = MAX_TREE // CELL + 2
    trees, roots, leaves = [], [], []
    for i, (name, pct) in enumerate(langs):
        cx_px = 30 + slot * (i + 0.5)
        true_h = MAX_TREE * pct / top
        sapling = true_h < MIN_TREE
        h_px = max(MIN_TREE, true_h)
        species = species_cfg.get(name) or fallback[i % len(fallback)]
        tr, cn = PixelCanvas(gw, gh, CELL), PixelCanvas(gw, gh, CELL)
        base = gh - 1
        SPECIES[species](tr, cn, gw // 2, base, int(h_px / CELL), int(min(gw - 2, 10 + h_px / CELL * 0.55)))
        ox = cx_px - gw * CELL / 2
        oy = GROUND_Y + 6 - gh * CELL
        delay = rng.random() * 5
        trees.append(f'<g>{tr.to_paths(ox, oy)}<g class="sway" style="animation-delay:-{delay:.1f}s;'
                     f'animation-duration:{4.5 + rng.random() * 2.5:.1f}s">{cn.to_paths(ox, oy)}</g></g>')
        # glowing roots under each tree
        rw = 14 + h_px * 0.18
        roots.append(f'<g class="glow" style="animation-delay:-{i * 0.5:.1f}s">'
                     f'<rect x="{fmt(cx_px - rw)}" y="{GROUND_Y + 14}" width="{fmt(rw * 2)}" height="2" fill="{VERDIGRIS}" opacity=".6"/>'
                     f'<rect x="{fmt(cx_px - rw * 0.6)}" y="{GROUND_Y + 20}" width="2" height="6" fill="{VERDIGRIS}" opacity=".5"/>'
                     f'<rect x="{fmt(cx_px + rw * 0.5)}" y="{GROUND_Y + 18}" width="2" height="8" fill="{VERDIGRIS}" opacity=".5"/></g>')
        # falling leaves from taller canopies
        for k in range(1 if h_px < 80 else 2):
            lx = cx_px + rng.randrange(-20, 20)
            ly = GROUND_Y - h_px * 0.8
            leaves.append(f'<g class="fall" style="animation-delay:-{rng.random() * 9:.1f}s;'
                          f'animation-duration:{8 + rng.random() * 5:.1f}s">'
                          f'<rect x="{fmt(lx)}" y="{fmt(ly)}" width="4" height="3" fill="{FOREST if k else VERDIGRIS}"/>'
                          f'<rect x="{fmt(lx + 1)}" y="{fmt(ly + 3)}" width="2" height="1" fill="{DEEP}"/></g>')
        sg, used = sign(cx_px, GROUND_Y + 30, name, pct, slot - 6, sapling)
        chars |= set(used)
        trees.append(sg)

    # ground
    gpc = PixelCanvas(W // 4, (H - GROUND_Y) // 4 + 1, 4)
    for x in range(gpc.w):
        for y in range(gpc.h):
            gpc.px(x, y, MEDIUM if y > 1 or bayer(x, y) < 0.6 else DEEP)
        if bayer(x, 3) < 0.35:
            gpc.px(x, 0, FOREST)
    out.append(gpc.to_paths(0, GROUND_Y + 4))
    # decorative undergrowth between the trees: low, dark, clearly not language trees
    deco = []
    for i in range(n + 1):
        gx = 30 + slot * i
        deco.append(sprite_paths(SHRUB_ROWS, {"m": MEDIUM, "d": DEEP}, 3, gx - 16, GROUND_Y - 6))
    out += roots
    out += deco
    out += trees
    # foreground ferns + glowing mushrooms on the ground line, between the trees
    fg = []
    for i in range(n + 1):
        gx = 30 + slot * i
        if i % 2 == 0:
            fg.append(f'<g class="sway" style="animation-delay:-{i * 0.7:.1f}s">'
                      + sprite_paths(FERN, {"f": FOREST, "d": DEEP}, 3, gx - 15, GROUND_Y - 9) + "</g>")
        else:
            fg.append(f'<circle class="glow" style="animation-delay:-{i * 0.6:.1f}s" cx="{fmt(gx)}" cy="{GROUND_Y}" r="13" '
                      f'fill="url(#glow)" shape-rendering="auto"/>'
                      + sprite_paths(MUSH, {"v": VERDIGRIS, "w": MINT, "c": CREAM}, 2.5, gx - 11, GROUND_Y - 8))
    out += fg
    out += leaves
    # wind-blown leaves drifting across the whole forest
    for k in range(5):
        y0 = 90 + k * 38
        out.append(f'<g class="wind" style="animation-delay:-{k * 3.1:.1f}s;animation-duration:{15 + k * 2}s">'
                   f'<rect x="-12" y="{y0}" width="5" height="3" fill="{FOREST if k % 2 else VERDIGRIS}"/>'
                   f'<rect x="-11" y="{y0 + 3}" width="3" height="1" fill="{DEEP}"/></g>')
    out.append(fireflies(W, H, 16, 33, y_min=70))
    cutoff = MIN_TREE / MAX_TREE * top if langs else 0
    note = ("Share of code in my public repositories (generated Flutter platform files and this profile "
            "repository excluded). Not a measure of proficiency.")
    note2 = (f"Heights are proportional; languages under {cutoff:.1f}% use a minimum sapling height "
             "(sparkle above the sign). Signs show exact shares.")
    lines = wrap_sans(note, 11.5, W - 56) + wrap_sans(note2, 11.5, W - 56)
    for k, t in enumerate(lines):
        out.append(f'<text x="28" y="{H - 14 - 15 * (len(lines) - 1 - k)}" font-family="{SANS}" font-size="11.5" '
                   f'fill="{MINT}" opacity=".85">{esc(t)}</text>')
    out.append(preview_badge(stats, W - 20, 30))

    desc = ("A moonlit pixel forest where each programming language is a different tree species; tree height shows "
            "its share of code in public repositories. " +
            "; ".join(f"{n}: {p:.1f}%" for n, p in langs) + ". " + note + " " + note2)
    return svg_open(W, H, "The Skill Forest — language share of public repository code", desc,
                    VALLEY_CSS + ".wind{animation:wind 16s linear infinite}@keyframes wind{0%{transform:translate(0,0)}"
                    "25%{transform:translate(230px,22px)}50%{transform:translate(450px,-6px)}"
                    "75%{transform:translate(680px,26px)}100%{transform:translate(900px,8px)}}",
                    GLOW_DEFS + font_defs("".join(sorted(chars)))) + "".join(out) + "</svg>\n"

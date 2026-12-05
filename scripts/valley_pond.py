"""
Big Bald's Enchanted Pond — the real contribution calendar as a lily-pad pond.

* One pad per day of the last 52 complete weeks; pad size/brightness = the
  GitHub-style level (quartiles of non-zero days in the window).
* Insects hover over the most active days (top 6, real data). Big Bald hops
  along the lily lane above the pond to each of them in date order, catches
  the insect with his tongue, then puffs up, side-eyes the viewer and goes home.
* With no activity he still idles: breathing, blinking, side-eye.
* Big Bald is the approved mascot sprite from build_bigbald.py, drawn smaller.
"""

from __future__ import annotations

import datetime as dt
import random

import build_bigbald as bb
from build_cards import SANS, esc, pixel_text, svg_open
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, BB_CREAM, PixelCanvas, font_defs, fmt,
    sprite_paths, text_width,
)
from valley_common import (
    GLOW_DEFS, MONTHS, VALLEY_CSS, fireflies, is_preview, levels, plural, pond_window, preview_badge,
    silhouette_ridge, sparkle, starfield,
)

W, H = 880, 470
HORIZON = 118
LANE = 196                      # lily-lane surface where Big Bald sits
GX0, GY0, PITCH = 104, 222, 14  # contribution grid origin and cell pitch
REST_X = 50
BBC = 1.5                       # Big Bald cell size (64x53 grid -> 96 x 80 px)
FW, FH = bb.GW * BBC, bb.GH * BBC
MOUTH_DY = -(FH - bb.JAW * BBC)  # mouth height above his feet
WATER = MEDIUM
TARGETS = 6


# --------------------------------------------------------------------------
# Big Bald sprite pieces (origin = bottom centre, i.e. his feet)
# --------------------------------------------------------------------------
def _paths(pc: PixelCanvas) -> str:
    pc.cell = BBC
    return pc.to_paths(-FW / 2, -FH)


def frog_base() -> str:
    return _paths(bb.build_frog())


def eye_frame(dx=0.0, dy=0.0, lid=0.0) -> str:
    pc = PixelCanvas(bb.GW, bb.GH, BBC)
    for ex, ey in bb.EYES:
        bb.draw_eye(pc, ex, ey, dx, dy, lid)
    return _paths(pc)


def throat_frame(puff) -> str:
    pc = PixelCanvas(bb.GW, bb.GH, BBC)
    bb.draw_throat(pc, puff)
    filled = {(x, y) for y in range(bb.GH) for x in range(bb.GW) if pc.grid[y][x]}
    for (x, y) in list(filled):
        if (x, y + 1) not in filled and y + 1 < bb.GH:
            pc.grid[y + 1][x] = bb.OUTLINE
    bb.draw_legs(pc)
    return _paths(pc)


# --------------------------------------------------------------------------
# Timeline -> CSS keyframes
# --------------------------------------------------------------------------
class Timeline:
    def __init__(self):
        self.tracks: dict[str, list[tuple[float, str]]] = {}

    def key(self, track, t, value):
        self.tracks.setdefault(track, []).append((t, value))

    def pulse(self, track, t0, t1, on="1", off="0"):
        e = 0.01
        for t, v in [(t0 - e, off), (t0, on), (t1, on), (t1 + e, off)]:
            self.key(track, max(0.0, t), v)

    def css(self, total, defaults: dict[str, str], prop: dict[str, str]) -> str:
        out = []
        for name, keys in self.tracks.items():
            p = prop[name.split("_")[0]]
            keys = sorted(keys, key=lambda kv: kv[0])
            stops, last = {}, None
            stops[0.0] = defaults[name]
            for t, v in keys:
                pct = round(100 * t / total, 3)
                stops[pct] = v
            stops.setdefault(100.0, defaults[name])
            if 100.0 not in [round(100 * t / total, 3) for t, _ in keys]:
                stops[100.0] = defaults[name]
            body = "".join(f"{pct}%{{{p}:{v}}}" for pct, v in sorted(stops.items()))
            out.append(f"@keyframes {name}{{{body}}}")
        return "".join(out)


def translate(x, y):
    return f"translate({fmt(x)}px,{fmt(y)}px)"


def scale(sx, sy):
    return f"scale({sx},{sy})"


# --------------------------------------------------------------------------
def pick_targets(weeks) -> list[tuple[int, int, dt.date, int]]:
    days = [(c, r, d, n) for c, col in enumerate(weeks) for r, (d, n) in enumerate(col) if n > 0]
    top = sorted(days, key=lambda t: (-t[3], -t[2].toordinal()))[:TARGETS]
    return sorted(top, key=lambda t: t[2])


def cell_centre(c, r):
    return GX0 + c * PITCH + PITCH / 2, GY0 + r * PITCH + PITCH / 2


def build(stats: dict, today: dt.date | None = None) -> str:
    rng = random.Random(17)
    weeks, end = pond_window(stats, today)
    start = weeks[0][0][0]
    lv = levels(weeks)
    total52 = sum(n for col in weeks for _, n in col)
    targets = pick_targets(weeks)
    chars = set()

    out = [f'<rect width="{W}" height="{H}" rx="16" fill="{DARK}"/>', starfield(W, H, 50, 4, y_max=HORIZON - 10)]
    # moon + halo
    out.append(f'<circle class="glow" style="animation-duration:7s" cx="800" cy="56" r="60" fill="url(#warm)" shape-rendering="auto"/>')
    out.append(sprite_paths([
        "...cccc...", ".cccccccc.", ".ccwcccccc", "ccccccwccc", "cccccccccc", "ccwccccccc",
        "cccccccwcc", ".cccccccc.", ".cccccccc.", "...cccc..."], {"c": CREAM, "w": MINT}, 4, 780, 36))
    # tree lines on the far shore (parallax)
    out.append(f'<g class="par1" opacity=".5">{silhouette_ridge(W + 20, HORIZON, 46, 11, MEDIUM)}</g>')
    out.append(f'<g class="par2">{silhouette_ridge(W + 20, HORIZON + 4, 26, 4, MEDIUM)}</g>')
    # water
    out.append(f'<rect x="0" y="{HORIZON + 2}" width="{W}" height="{H - HORIZON - 2}" fill="{WATER}"/>')
    out.append(f'<rect x="0" y="{HORIZON + 2}" width="{W}" height="2" fill="{DEEP}"/>')
    # moon reflection + shimmer
    refl = []
    for k, y in enumerate(range(HORIZON + 8, LANE + 4, 7)):
        w = 30 - k * 2 + (k % 2) * 6
        refl.append(f'<rect class="tw" style="animation-delay:-{k * 0.4:.1f}s" x="{fmt(800 - w / 2 + (k % 3 - 1) * 4)}" '
                    f'y="{y}" width="{fmt(w)}" height="3" fill="{CREAM if k < 3 else MINT}" opacity="{0.7 - k * 0.05:.2f}"/>')
    out.append("".join(refl))
    shimmer = []
    for k in range(46):
        sx, sy = rng.randrange(0, W - 30), rng.choice([rng.randrange(HORIZON + 10, LANE - 6), rng.randrange(350, H - 8)])
        shimmer.append(f'<rect x="{sx}" y="{sy}" width="{rng.choice([8, 12, 16])}" height="2" fill="{DEEP}"/>')
    out.append(f'<g class="par1" style="animation-duration:7s">{"".join(shimmer[:23])}</g>'
               f'<g class="par2" style="animation-duration:9s">{"".join(shimmer[23:])}</g>')

    title = "BIG BALD'S ENCHANTED POND"
    chars |= set(title)
    out.append(pixel_text(title, 28, 22, 2.5, CREAM))

    # ---------------- contribution grid (lily pads)
    pads = PixelCanvas((PITCH * 52) // 2, (PITCH * 7) // 2, 2)
    glows = []
    for c, col in enumerate(weeks):
        for r, (d, n) in enumerate(col):
            gx, gy = c * PITCH // 2 + PITCH // 4, r * PITCH // 2 + PITCH // 4   # cell centre in 2px units
            gx, gy = c * 7 + 3, r * 7 + 3
            L = lv[d]
            if L == 0:
                pads.px(gx, gy, DEEP)
                pads.px(gx + 1, gy, DEEP)
                continue
            rad = {1: 2.0, 2: 2.5, 3: 2.9, 4: 3.3}[L]
            col_ = {1: DEEP, 2: FOREST, 3: FOREST, 4: VERDIGRIS}[L]
            if L == 1:
                pads.ellipse(gx + 0.5, gy + 0.5, rad, rad * 0.85, FOREST)
                col_ = None
            if col_:
                pads.ellipse(gx + 0.5, gy + 0.5, rad, rad * 0.85, col_)
            else:
                pads.ellipse(gx + 0.3, gy + 0.3, rad * 0.6, rad * 0.5, DEEP)
            pads.px(gx + 1, gy, WATER)                     # the lily-pad notch
            pads.px(gx + 2, gy - 1 if L > 1 else gy, WATER)
            if L >= 3:
                pads.px(gx - 1, gy - 1, VERDIGRIS if L == 3 else MINT)
            if L == 4:
                pads.px(gx, gy + 1, CREAM)                 # tiny bloom
                pads.px(gx - 1, gy + 1, MINT)
            if L >= 3:
                cx, cy = cell_centre(c, r)
                glows.append(f'<circle class="glow" style="animation-delay:-{(c * 7 + r) % 30 / 10:.1f}s" '
                             f'cx="{fmt(cx)}" cy="{fmt(cy)}" r="{11 if L == 4 else 8}" fill="url(#glow)" shape-rendering="auto"/>')
    # shallow-water panel behind the calendar so the grid reads clearly
    out.append(f'<rect x="{GX0 - 10}" y="{GY0 - 8}" width="{52 * PITCH + 20}" height="{7 * PITCH + 16}" rx="10" '
               f'fill="{DEEP}" fill-opacity=".22" stroke="{DEEP}" stroke-opacity=".7" stroke-width="1.5" shape-rendering="auto"/>')
    out += glows
    out.append(pads.to_paths(GX0, GY0))

    # weekday + month labels
    for r, lab in [(1, "MON"), (3, "WED"), (5, "FRI")]:
        chars |= set(lab)
        out.append(pixel_text(lab, GX0 - 34, GY0 + r * PITCH + 3, 1.25, MINT))
    last_c = -9
    for c, col in enumerate(weeks):
        d0 = col[0][0]
        if c == 0 or d0.month != weeks[c - 1][0][0].month:
            if c - last_c >= 3 and c <= 49:
                lab = MONTHS[d0.month - 1]
                chars |= set(lab)
                out.append(pixel_text(lab, GX0 + c * PITCH, GY0 + 7 * PITCH + 8, 1.5, MINT))
                last_c = c

    # ---------------- lily lane (Big Bald's stepping pads)
    lane_xs = sorted({cell_centre(c, 0)[0] for c, *_ in targets})
    lane = []
    for x in lane_xs:
        lane.append(f'<ellipse cx="{fmt(x)}" cy="{LANE + 2}" rx="17" ry="5" fill="{FOREST}"/>'
                    f'<ellipse cx="{fmt(x - 3)}" cy="{LANE + 1}" rx="10" ry="2.5" fill="{VERDIGRIS}" opacity=".5"/>'
                    f'<path d="M{fmt(x + 6)} {LANE + 2}l11 -3v6z" fill="{WATER}"/>')
    # home pad with a water lily
    lane.append(f'<ellipse cx="{REST_X}" cy="{LANE + 3}" rx="34" ry="8" fill="{FOREST}"/>'
                f'<ellipse cx="{REST_X - 6}" cy="{LANE + 1}" rx="20" ry="4" fill="{VERDIGRIS}" opacity=".45"/>'
                f'<path d="M{REST_X + 16} {LANE + 3}l18 -4v8z" fill="{WATER}"/>')
    out.append(f'<g shape-rendering="auto">{"".join(lane)}</g>')

    # ---------------- timeline
    tl = Timeline()
    t = 0.0
    x_cur = REST_X

    def hop(x_to, t0, big=False):
        """anticipation crouch, arc flight, landing squash. Returns landing time."""
        nonlocal x_cur
        tl.key("bbsq", t0, scale(1, 1))
        tl.key("bbsq", t0 + 0.3, scale(1.08, 0.86))                 # anticipation
        tl.key("bbsq", t0 + 0.42, scale(0.92, 1.1))                 # stretch on take-off
        fly = 0.9 if big else 0.7
        t1 = t0 + 0.35
        peak = min(90, 42 + abs(x_to - x_cur) * 0.12) + (20 if big else 0)
        for i in range(9):
            s = i / 8
            tl.key("bbmove", t1 + s * fly, translate(x_cur + (x_to - x_cur) * s, LANE - peak * 4 * s * (1 - s)))
        land = t1 + fly
        tl.key("bbsq", land - 0.05, scale(0.95, 1.05))
        tl.key("bbsq", land + 0.08, scale(1.14, 0.82))              # landing squash
        tl.key("bbsq", land + 0.3, scale(1, 1))
        x_cur = x_to
        return land

    tl.key("bbmove", 0, translate(REST_X, LANE))
    tl.pulse("eyeclosed", 0.9, 1.05)
    t = 1.6
    transient = []
    for k, (c, r, d, n) in enumerate(targets):
        tx, ty = cell_centre(c, r)
        tl.key("bbmove", t, translate(x_cur, LANE))
        land = hop(tx, t)
        # ripple + splash
        tl.key(f"rip_{k}", land - 0.01, f"{scale(0.3, 0.3)}")
        tl.key(f"rip_{k}", land + 0.9, f"{scale(1.7, 1.7)}")
        tl.pulse(f"ripo_{k}", land, land + 0.9, on=".9")
        tl.pulse(f"spl_{k}", land, land + 0.45, on="1")
        tl.key(f"splm_{k}", land, translate(0, 0))
        tl.key(f"splm_{k}", land + 0.45, translate(0, -12))
        t = land + 0.5
        tl.key("bbmove", t, translate(tx, LANE))
        # tongue
        tl.key(f"tg_{k}", t, scale(1, 0))
        tl.key(f"tg_{k}", t + 0.16, scale(1, 1))
        tl.key(f"tg_{k}", t + 0.22, scale(1, 1))
        tl.key(f"tg_{k}", t + 0.42, scale(1, 0))
        tl.pulse(f"tgo_{k}", t, t + 0.42)
        tl.pulse(f"bug_{k}", t + 0.2, 28.0 if len(targets) else 0, on="0", off="1")   # eaten until loop end
        # swallow + hearts + satisfied eyes
        tl.key("bbsq", t + 0.45, scale(1, 1))
        tl.key("bbsq", t + 0.6, scale(1.05, 0.94))
        tl.key("bbsq", t + 0.8, scale(1, 1))
        tl.pulse("eyehalf", t + 0.55, t + 1.2)
        tl.pulse(f"hto_{k}", t + 0.6, t + 1.5)
        tl.key(f"ht_{k}", t + 0.6, translate(0, 0))
        tl.key(f"ht_{k}", t + 1.5, translate(0, -18))
        t += 1.5
        tl.key("bbmove", t, translate(tx, LANE))
        transient.append((k, tx, ty, d, n))

    # finale: puff up (satisfied), side-eye, hop home, idle
    if targets:
        tl.key("bbsq", t, scale(1, 1))
        tl.key("bbsq", t + 0.4, scale(1.14, 1.12))
        tl.key("bbsq", t + 1.3, scale(1.14, 1.12))
        tl.key("bbsq", t + 1.6, scale(1, 1))
        tl.pulse("eyehalf", t + 0.2, t + 1.5)
        t += 1.8
    tl.pulse("eyeside", t, t + 2.2)
    tl.pulse("eyeclosed", t + 2.5, t + 2.65)
    t += 3.0
    if targets:
        tl.key("bbmove", t, translate(x_cur, LANE))
        land = hop(REST_X, t, big=True)
        tl.key("rip_home", land - 0.01, scale(0.3, 0.3))
        tl.key("rip_home", land + 1.0, scale(1.7, 1.7))
        tl.pulse("ripo_home", land, land + 1.0, on=".9")
        t = land + 0.6
        tl.key("bbmove", t, translate(REST_X, LANE))
    tl.pulse("eyeclosed", t + 1.4, t + 1.55)
    tl.pulse("eyeside", t + 3.2, t + 4.4)
    total = t + 5.5
    # fix eaten-bug windows now that the loop length is known
    for k, *_ in transient:
        keys = tl.tracks[f"bug_{k}"]
        t_eat = keys[1][0]
        tl.tracks[f"bug_{k}"] = [(t_eat - 0.01, "1"), (t_eat, "0"), (total - 0.6, "0"), (total - 0.3, "1")]

    # ---------------- transient elements (all hidden in the static state)
    for k, tx, ty, d, n in transient:
        mouth_y = LANE + MOUTH_DY
        # insect hovering over the pad
        out.append(f'<g style="animation:bug_{k} {total:.2f}s linear infinite">'
                   f'<circle class="glow" cx="{fmt(tx)}" cy="{fmt(ty - 3)}" r="9" fill="url(#glow)" shape-rendering="auto"/>'
                   f'<rect x="{fmt(tx - 1)}" y="{fmt(ty - 4)}" width="3" height="3" fill="{CREAM}"/>'
                   f'<rect class="tw" style="animation-duration:.3s" x="{fmt(tx - 4)}" y="{fmt(ty - 6)}" width="3" height="2" fill="{MINT}"/>'
                   f'<rect class="tw" style="animation-duration:.3s" x="{fmt(tx + 2)}" y="{fmt(ty - 6)}" width="3" height="2" fill="{MINT}"/></g>')
        # tongue (from mouth down to the insect)
        length = ty - 3 - mouth_y
        out.append(f'<g class="tr" style="animation:tgo_{k} {total:.2f}s linear infinite">'
                   f'<g style="transform-box:fill-box;transform-origin:50% 0;animation:tg_{k} {total:.2f}s linear infinite">'
                   f'<rect x="{fmt(tx - 1.5)}" y="{fmt(mouth_y)}" width="3" height="{fmt(length)}" fill="{BB_CREAM}"/>'
                   f'<rect x="{fmt(tx - 3)}" y="{fmt(mouth_y + length - 4)}" width="6" height="5" fill="{BB_CREAM}"/></g></g>')
        # ripple + splash at the lane pad
        out.append(f'<g class="tr" style="animation:ripo_{k} {total:.2f}s linear infinite">'
                   f'<ellipse style="transform-box:fill-box;transform-origin:50% 50%;animation:rip_{k} {total:.2f}s ease-out infinite" '
                   f'cx="{fmt(tx)}" cy="{LANE + 3}" rx="22" ry="6" fill="none" stroke="{MINT}" stroke-width="1.5" shape-rendering="auto"/></g>')
        drops = "".join(f'<rect x="{fmt(tx + dx)}" y="{LANE - 4 - abs(dx) // 3}" width="2" height="2" fill="{CREAM}"/>'
                        for dx in (-14, -7, 6, 13))
        out.append(f'<g class="tr" style="animation:spl_{k} {total:.2f}s linear infinite">'
                   f'<g style="animation:splm_{k} {total:.2f}s ease-out infinite">{drops}</g></g>')
        # hearts above his head after the catch
        hy = LANE - FH - 6
        heart = ["v.v", "vvv", ".v."]
        out.append(f'<g class="tr" style="animation:hto_{k} {total:.2f}s linear infinite">'
                   f'<g style="animation:ht_{k} {total:.2f}s ease-out infinite">'
                   + sprite_paths(heart, {"v": VERDIGRIS}, 3, tx - 14, hy)
                   + sprite_paths(heart, {"v": MINT}, 2.5, tx + 6, hy - 8)
                   + sparkle(tx + 18, hy + 4, 0, CREAM, 1.5) + "</g></g>")
    if targets:
        out.append(f'<g class="tr" style="animation:ripo_home {total:.2f}s linear infinite">'
                   f'<ellipse style="transform-box:fill-box;transform-origin:50% 50%;animation:rip_home {total:.2f}s ease-out infinite" '
                   f'cx="{REST_X}" cy="{LANE + 4}" rx="30" ry="7" fill="none" stroke="{MINT}" stroke-width="1.5" shape-rendering="auto"/></g>')

    # ---------------- Big Bald himself
    frog = (frog_base()
            + f'<g class="br" style="animation:br1 3.2s steps(1) infinite">{throat_frame(1)}</g>'
            + f'<g class="br" style="animation:br2 3.2s steps(1) infinite">{throat_frame(2)}</g>'
            + f'<g class="tr" style="animation:eyeclosed {total:.2f}s linear infinite">{eye_frame(lid=1.0)}</g>'
            + f'<g class="tr" style="animation:eyehalf {total:.2f}s linear infinite">{eye_frame(lid=0.55)}</g>'
            + f'<g class="tr" style="animation:eyeside {total:.2f}s linear infinite">{eye_frame(-1.9, 0.3, 0.3)}</g>')
    out.append(f'<g style="animation:bbmove {total:.2f}s linear infinite" transform="translate({REST_X} {LANE})">'
               f'<g style="transform-box:fill-box;transform-origin:50% 100%;animation:bbsq {total:.2f}s linear infinite">'
               f'{frog}</g></g>')

    # ---------------- foreground: lilies, reeds, glowing mushrooms, dragonflies
    fg = []
    # gentle ripple rings outside the calendar
    for k, (rx_, ry_) in enumerate([(300, 168), (610, 150), (180, 440), (560, 458), (760, 432), (420, 176)]):
        fg.append(f'<ellipse class="ring" style="animation-delay:-{k * 1.7:.1f}s" cx="{rx_}" cy="{ry_}" rx="16" ry="4" '
                  f'fill="none" stroke="{DEEP}" stroke-width="1.5" shape-rendering="auto"/>')
    # swaying eelgrass along the bottom
    for k, ex in enumerate(range(130, 760, 52)):
        h = 10 + (k * 7) % 12
        fg.append(f'<g class="sway" style="animation-delay:-{k * 0.6:.1f}s;animation-duration:{3.5 + k % 3}s">'
                  f'<rect x="{ex}" y="{H - h}" width="2" height="{h}" fill="{DEEP}"/>'
                  f'<rect x="{ex + 4}" y="{H - h + 4}" width="2" height="{h - 4}" fill="{FOREST}"/></g>')
    for k, (lx, ly) in enumerate([(250, 420), (470, 446), (640, 428), (90, 452), (360, 432), (720, 452), (540, 418)]):
        fg.append(f'<g class="bob" style="animation-delay:-{k * 0.9:.1f}s"><ellipse cx="{lx}" cy="{ly}" rx="22" ry="6" fill="{FOREST}" shape-rendering="auto"/>'
                  f'<path d="M{lx + 8} {ly}l14 -3v6z" fill="{WATER}"/>'
                  + sprite_paths([".c.c.", "cwcwc", ".cvc.", "..d.."], {"c": CREAM, "w": MINT, "v": VERDIGRIS, "d": DEEP},
                                 2.5, lx - 9, ly - 10) + "</g>")
    for i, rx in enumerate([10, 22, 34, W - 40, W - 28, W - 16]):
        h = 44 + (i * 13) % 30
        fg.append(f'<g class="sway" style="animation-delay:-{i * 0.8:.1f}s;animation-duration:{4 + i % 3}s">'
                  f'<rect x="{rx}" y="{H - h}" width="3" height="{h}" fill="{DEEP}"/>'
                  f'<rect x="{rx - 1}" y="{H - h - 10}" width="5" height="12" fill="{FOREST}"/>'
                  f'<rect class="glow" x="{rx}" y="{H - h - 13}" width="3" height="3" fill="{VERDIGRIS}"/></g>')
    out.append("".join(fg))
    # dragonflies
    df = sprite_paths(["ww.ww", ".wvw.", "ww.ww", "..v..", "..v..", "..d.."],
                      {"w": MINT, "v": VERDIGRIS, "d": DEEP}, 2)
    css_extra = ""
    for k, path in enumerate([[(620, 150), (520, 120), (420, 160), (300, 130), (180, 150), (300, 175), (620, 150)],
                              [(160, 430), (330, 418), (520, 446), (700, 424), (520, 414), (300, 444), (160, 430)],
                              [(560, 70), (640, 54), (720, 90), (690, 104), (600, 96), (520, 80), (560, 70)]]):
        dur = 16 + k * 5
        stops = "".join(f"{round(100 * i / (len(path) - 1), 2)}%{{transform:translate({x}px,{y}px)}}"
                        for i, (x, y) in enumerate(path))
        css_extra += f"@keyframes df{k}{{{stops}}}"
        out.append(f'<g style="animation:df{k} {dur}s ease-in-out infinite" transform="translate({path[0][0]} {path[0][1]})">'
                   f'<g class="tw" style="animation-duration:.25s">{df}</g></g>')
    out.append(fireflies(W, 118, 5, 41, y_min=44))       # sky only
    out.append(fireflies(W, H, 4, 43, y_min=416))      # bottom shallows only

    # ---------------- legend, summary, caption
    chars |= set("LESSMORE")
    lx0 = W - 210
    out.append(pixel_text("LESS", lx0, 372, 1.5, MINT))
    for i, (rad, c) in enumerate([(0, MEDIUM), (4, FOREST), (5, FOREST), (5.8, FOREST), (6.6, VERDIGRIS)]):
        x = lx0 + 46 + i * 20
        if rad:
            out.append(f'<circle cx="{x}" cy="377" r="{rad}" fill="{c}" shape-rendering="auto"/>')
        else:
            out.append(f'<rect x="{x - 1}" y="376" width="4" height="2" fill="{DEEP}"/>')
    out.append(pixel_text("MORE", lx0 + 152, 372, 1.5, MINT))
    span = f"{start.day} {MONTHS[start.month - 1].title()} {start.year} – {end.day} {MONTHS[end.month - 1].title()} {end.year}"
    summary = f"{plural(total52, 'contribution')} in the last 52 complete weeks ({span}, UTC)"
    out.append(f'<text x="104" y="378" font-family="{SANS}" font-size="13" fill="{CREAM}">{esc(summary)}</text>')
    out.append(f'<text x="104" y="400" font-family="{SANS}" font-size="14" font-style="italic" fill="{VERDIGRIS}">'
               f'Every commit feeds the beast.</text>')
    out.append(preview_badge(stats, W - 20, 30))

    # ---------------- CSS
    tracks_default = {}
    prop = {"bbmove": "transform", "bbsq": "transform", "eyeclosed": "opacity", "eyehalf": "opacity",
            "eyeside": "opacity", "rip": "transform", "ripo": "opacity", "spl": "opacity", "splm": "transform",
            "tg": "transform", "tgo": "opacity", "bug": "opacity", "hto": "opacity", "ht": "transform"}
    for name in tl.tracks:
        kind = name.split("_")[0]
        tracks_default[name] = {"bbmove": translate(REST_X, LANE), "bbsq": scale(1, 1), "rip": scale(0.3, 0.3),
                                "splm": translate(0, 0), "tg": scale(1, 0), "ht": translate(0, 0),
                                "bug": "1"}.get(kind, "0")
    css = (VALLEY_CSS + ".tr,.br{opacity:0}"
           ".ring{transform-box:fill-box;transform-origin:50% 50%;animation:ring 6s ease-out infinite}"
           "@keyframes ring{0%{transform:scale(.3);opacity:0}15%{opacity:.9}100%{transform:scale(1.8);opacity:0}}"
           ".bob{animation:bob 4s ease-in-out infinite alternate}@keyframes bob{from{transform:translateY(-1.5px)}to{transform:translateY(1.5px)}}"
           "@keyframes br1{0%{opacity:0}33%{opacity:1}66%{opacity:0}}"
           "@keyframes br2{0%,33%{opacity:0}66%{opacity:1}100%{opacity:0}}"
           + tl.css(total, tracks_default, prop) + css_extra)

    hops = ", ".join(f"{d.day} {MONTHS[d.month - 1].title()} {d.year} ({n})" for _, _, d, n in targets) or "none"
    desc = (f"Big Bald's Enchanted Pond: the contribution calendar for {span} drawn as a moonlit pond of lily pads, "
            f"one per day; brighter, larger pads mean more contributions. {summary}. Big Bald, a grumpy turquoise "
            f"pacman frog, hops to the busiest days ({hops}), catches the insect there with his tongue, puffs up "
            f"contentedly, gives the viewer a side-eye and hops home. Caption: Every commit feeds the beast."
            + (" Preview data from the public profile page." if is_preview(stats) else ""))
    return (svg_open(W, H, "Big Bald's Enchanted Pond — contribution calendar", desc, css,
                     GLOW_DEFS + font_defs("".join(sorted(chars)))) + "".join(out) + "</svg>\n")

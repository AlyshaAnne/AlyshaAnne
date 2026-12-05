"""
Build the Skills & Technologies cards, the Featured Project quest cards and
the matching README sections from the content files:

    content/skills.toml    -> assets/skills/<id>.svg
    content/projects.toml  -> assets/projects/<id>.svg  (featured only)
    both                   -> README.md between the GENERATED markers

Only the text between these marker pairs in README.md is rewritten:
    <!-- BEGIN GENERATED: skills -->   ...   <!-- END GENERATED: skills -->
    <!-- BEGIN GENERATED: projects --> ...   <!-- END GENERATED: projects -->
Everything else in the README (header, About Me, …) is left untouched.

Run:  python scripts/build_cards.py

Adding / moving / reordering projects: edit content/projects.toml (see the
instructions at the top of that file) and run this script again.
"""

from __future__ import annotations

import html
import os
import re
import sys
import tomllib

from build_badges import SKILL_PAD, inline_skill_badge, skill_badge_size
from illustrations import CELL as ILL_CELL, GH as ILL_GH, GW as ILL_GW, render as render_scene
from pixelkit import (
    CREAM, DARK, DEEP, FOREST, MEDIUM, MINT, VERDIGRIS, GLYPH_ADV, PixelCanvas,
    font_defs, fmt, glyph_id, sprite_paths, text_width,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, "content")
README = os.path.join(ROOT, "README.md")
GITHUB = "https://github.com/"

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif"
CARD_W = 400          # both card types; shown at width=390 in the README
README_CARD_W = 390


# ==========================================================================
# Small helpers
# ==========================================================================
def esc(s: str) -> str:
    return html.escape(s, quote=True)


def pixel_text(s: str, x: float, y: float, scale: float, fill: str) -> str:
    uses = "".join(
        f'<use xlink:href="#{glyph_id(ch)}" transform="translate('
        f'{fmt(x + i * GLYPH_ADV * scale)} {fmt(y)}) scale({fmt(scale)})"/>'
        for i, ch in enumerate(s) if ch != " "
    )
    return f'<g fill="{fill}">{uses}</g>'


def wrap_pixel(s: str, scale: float, max_w: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        cand = f"{cur} {word}".strip()
        if text_width(cand, scale) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# Approximate advance widths (in em) for common sans-serif UI fonts, used to
# wrap SVG <text> conservatively so it never overflows the card.
_NARROW = set("iljtf.,:;'|!()[] ")
_WIDE = set("mwMW@%")


def sans_width(s: str, size: float) -> float:
    w = 0.0
    for ch in s:
        if ch in _NARROW:
            w += 0.30
        elif ch in _WIDE:
            w += 0.86
        elif ch.isupper() or ch.isdigit():
            w += 0.64
        else:
            w += 0.54
    return w * size


def wrap_sans(s: str, size: float, max_w: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        cand = f"{cur} {word}".strip()
        if sans_width(cand, size) <= max_w:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def svg_open(w: float, h: float, title: str, desc: str, css: str, defs: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {fmt(w)} {fmt(h)}" width="{fmt(w)}" height="{fmt(h)}" role="img" '
        f'aria-labelledby="t d" shape-rendering="crispEdges">'
        f'<title id="t">{esc(title)}</title><desc id="d">{esc(desc)}</desc>'
        f'<style>{css}</style><defs>{defs}</defs>'
    )


BASE_CSS = """
.ff{animation:ff 4s ease-in-out infinite}
@keyframes ff{0%,100%{opacity:.25}50%{opacity:1}}
.glow{animation:glow 3.2s ease-in-out infinite}
@keyframes glow{0%,100%{opacity:.55}50%{opacity:1}}
@media (prefers-reduced-motion:reduce){*{animation:none!important}}
"""

GLOW_DEF = (f'<radialGradient id="glow"><stop offset="0" stop-color="{VERDIGRIS}" stop-opacity=".55"/>'
            f'<stop offset="1" stop-color="{VERDIGRIS}" stop-opacity="0"/></radialGradient>')


def firefly(x, y, delay):
    return (f'<g class="ff" style="animation-delay:-{delay}s" shape-rendering="auto">'
            f'<circle cx="{x + 2}" cy="{y + 2}" r="9" fill="url(#glow)"/>'
            f'<rect x="{x}" y="{y}" width="4" height="4" fill="{MINT}" shape-rendering="crispEdges"/></g>')


def leaf_sprig(x, y, flip=False):
    rows = ["....ff", "..fff.", ".ff.d.", "f..d..", "..d...", ".d...."]
    return sprite_paths(rows, {"f": FOREST, "d": DEEP}, 3, x, y, flip=flip)


# ==========================================================================
# Skill cards
# ==========================================================================
ICONS = {
    "spellbook": ([
        "......v.......",
        ".mmmmm..mmmmm.",
        "mcccccmmcccccm",
        "mcddccmmcdddcm",
        "mcccccmmcccccm",
        "mcdddcmmcddccm",
        "mcccccmmcccccm",
        "mmmmmmddmmmmmm",
        ".dddddddddddd.",
    ], {"m": FOREST, "c": CREAM, "d": DEEP, "v": VERDIGRIS}),
    "hammer": ([
        ".mmmmmmm.....",
        "mcccccccm....",
        "mcccccccm....",
        ".mmmmmmm.....",
        "....dd.......",
        "....dd.ll....",
        "....ddll.....",
        "....dd.......",
        "....ff.......",
    ], {"m": MINT, "c": CREAM, "d": DEEP, "f": FOREST, "l": FOREST}),
    "cloud": ([
        "...cccc......",
        ".cccccccc....",
        "cccccccccc...",
        ".cccccccc....",
        "...v..v......",
        "..mmmmmmm....",
        ".mvvvvvvvm...",
        ".mmmmmmmmm...",
        ".mvvvvvvvm...",
        "..mmmmmmm....",
    ], {"c": MINT, "v": VERDIGRIS, "m": FOREST}),
    "axe": ([
        ".....mmm.....",
        "....mmccm....",
        "...dmmccc....",
        "...dmmccm....",
        "...d.mmm.....",
        "...d.........",
        "...d...l.....",
        "...d..ll.....",
        "...f.........",
    ], {"m": MINT, "c": CREAM, "d": FOREST, "f": DEEP, "l": FOREST}),
    "orb": ([
        "...vvvv....",
        ".vvddddvv..",
        "vdcddddcdv.",
        "vddddcdddv.",
        "vdcddddcdv.",
        ".vvddddvv..",
        "..vvvvvv...",
        ".mmmmmmmm..",
        "mmmmmmmmmm.",
    ], {"v": VERDIGRIS, "d": DEEP, "c": CREAM, "m": FOREST}),
}

SK_SCALE = 2
SK_PAD = 18
SK_GAP = 8
SK_TOP = 74


def layout_badges(items: list[str], max_w: float):
    """Flow badges into rows. Labels too wide for a row become 2-line badges."""
    placed, x, y, row_h = [], 0.0, 0.0, 0.0
    for label in items:
        w, h = skill_badge_size(label, SK_SCALE)
        lines = [label]
        if w > max_w:
            words = label.split()
            best = min(range(1, len(words)),
                       key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
            lines = [" ".join(words[:best]), " ".join(words[best:])]
            w = SKILL_PAD * 2 + max(text_width(l, SK_SCALE) for l in lines)
            h = h + 7 * SK_SCALE + 6
        if x > 0 and x + w > max_w:
            x, y = 0.0, y + row_h + SK_GAP
            row_h = 0.0
        placed.append((lines, x, y, w, h))
        x += w + SK_GAP
        row_h = max(row_h, h)
    return placed, y + row_h


def badge_svg(lines, x, y, w, h):
    if len(lines) == 1:
        return inline_skill_badge(lines[0], x, y, SK_SCALE)
    out = [f'<rect x="{fmt(x + 1)}" y="{fmt(y + 1)}" width="{fmt(w - 2)}" height="{fmt(h - 2)}" rx="6" '
           f'fill="{MEDIUM}" stroke="{FOREST}" stroke-width="2" shape-rendering="auto"/>']
    for i, line in enumerate(lines):
        out.append(pixel_text(line, x + SKILL_PAD, y + 7 + i * (7 * SK_SCALE + 6), SK_SCALE, CREAM))
    return "".join(out)


def skill_card(cat: dict, height: float) -> str:
    W = CARD_W
    placed, _ = layout_badges(cat["items"], W - 2 * SK_PAD)
    rows, legend = ICONS[cat["icon"]]
    icon = sprite_paths(rows, legend, 3, SK_PAD, 18)
    title = cat["title"]
    all_text = title + "".join(cat["items"])
    body = [
        f'<rect width="{W}" height="{fmt(height)}" rx="14" fill="{DARK}"/>',
        f'<rect x="1" y="1" width="{W - 2}" height="{fmt(height - 2)}" rx="13" fill="none" '
        f'stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>',
        icon,
        pixel_text(title.upper(), SK_PAD + 56, 26, SK_SCALE, CREAM),
        # vine divider with leaves
        f'<rect x="{SK_PAD}" y="58" width="{W - 2 * SK_PAD}" height="2" fill="{DEEP}"/>',
    ]
    for lx in range(SK_PAD + 20, W - SK_PAD - 10, 46):
        body.append(f'<rect x="{lx}" y="55" width="4" height="3" fill="{FOREST}"/>'
                    f'<rect x="{lx + 4}" y="60" width="4" height="3" fill="{FOREST}"/>')
    for lines, x, y, w, h in placed:
        body.append(badge_svg(lines, SK_PAD + x, SK_TOP + y, w, h))
    body.append(leaf_sprig(W - 36, height - 30, flip=True))
    body.append(firefly(W - 58, height - 44, 1.3))
    title_attr = f"{title}: {', '.join(cat['items'])}"
    return (svg_open(W, height, title_attr, f"Skills card — {title_attr}. Practical experience.",
                     BASE_CSS, GLOW_DEF + font_defs(all_text.upper() + all_text))
            + "".join(body) + "</svg>\n")


def build_skills(cats: list[dict]) -> list[tuple[dict, str]]:
    heights = []
    for c in cats:
        _, used_h = layout_badges(c["items"], CARD_W - 2 * SK_PAD)
        heights.append(SK_TOP + used_h + 20)
    # equal heights per README row (pairs), so the two-column grid lines up
    out = []
    for i, c in enumerate(cats):
        pair = heights[i - i % 2: i - i % 2 + 2]
        out.append((c, skill_card(c, max(pair))))
    return out


# ==========================================================================
# Project quest cards
# ==========================================================================
PC_H = 512
ILL_X, ILL_Y = 12, 12
ILL_W, ILL_H = ILL_GW * ILL_CELL, ILL_GH * ILL_CELL   # 376 x 160


def classification(p: dict) -> str:
    kind = p.get("kind", "").strip()
    team = p.get("team", "").strip()
    if team == "Group":
        return f"{kind} · Group project" if kind else "Group project"
    if team == "Individual":
        return f"{kind} · Individual project" if kind else "Individual project"
    return kind


def project_card(p: dict, number: int, H: float = PC_H) -> tuple[str, float]:
    W = CARD_W
    pc, lights = render_scene(p["illustration"], seed=number * 11 + 3)
    quest = f"QUEST {number:02d}"
    title_lines = wrap_pixel(p["title"].upper(), 2.5, W - 40)[:2]
    meta = classification(p).upper()
    summary_lines = wrap_sans(p["summary"], 14, W - 40)[:5]
    tech = p.get("tech", [])

    text_for_font = quest + p["title"].upper() + "".join(tech) + "VIEW REPOSITORY"
    defs = (GLOW_DEF
            + f'<clipPath id="ill"><rect x="{ILL_X}" y="{ILL_Y}" width="{ILL_W}" height="{ILL_H}" rx="9"/></clipPath>'
            + font_defs(text_for_font))

    out = [
        f'<rect width="{W}" height="{H}" rx="14" fill="{DARK}"/>',
        # illustration
        f'<g clip-path="url(#ill)">{pc.to_paths(ILL_X, ILL_Y)}',
    ]
    for i, (gx, gy) in enumerate(lights):
        out.append(f'<circle class="glow" style="animation-delay:-{i * 0.8:.1f}s" cx="{ILL_X + gx * ILL_CELL + 2}" '
                   f'cy="{ILL_Y + gy * ILL_CELL + 2}" r="16" fill="url(#glow)" shape-rendering="auto"/>')
    for i, (fx, fy) in enumerate([(70, 24), (292, 40), (180, 18)]):
        out.append(firefly(ILL_X + fx, ILL_Y + fy, i * 1.4))
    out.append("</g>")
    out.append(f'<rect x="{ILL_X}" y="{ILL_Y}" width="{ILL_W}" height="{ILL_H}" rx="9" fill="none" '
               f'stroke="{DEEP}" stroke-width="2" shape-rendering="auto"/>')
    # QUEST plaque
    qw = text_width(quest, 2) + 20
    out.append(f'<rect x="{ILL_X + 8}" y="{ILL_Y + 8}" width="{fmt(qw)}" height="26" rx="5" fill="{DARK}" '
               f'fill-opacity=".85" stroke="{FOREST}" stroke-width="2" shape-rendering="auto"/>')
    out.append(pixel_text(quest, ILL_X + 18, ILL_Y + 14, 2, CREAM))

    y = ILL_Y + ILL_H + 20
    for line in title_lines:
        out.append(pixel_text(line, 20, y, 2.5, CREAM))
        y += 26
    y += 2
    out.append(f'<text x="20" y="{y + 10}" font-family="{SANS}" font-size="11.5" font-weight="700" '
               f'letter-spacing="1.2" fill="{VERDIGRIS}">{esc(meta)}</text>')
    y += 26
    for line in summary_lines:
        out.append(f'<text x="20" y="{y + 11}" font-family="{SANS}" font-size="14" fill="{MINT}">{esc(line)}</text>')
        y += 20
    y += 10
    # tech badges
    bx, by = 20.0, float(y)
    for label in tech:
        w, h = skill_badge_size(label, 2)
        if bx > 20 and bx + w > W - 20:
            bx, by = 20.0, by + h + 8
        out.append(inline_skill_badge(label, bx, by, 2))
        bx += w + 8
    content_bottom = by + skill_badge_size("X", 2)[1]
    # repository button anchored to the bottom
    btn_y = H - 52
    btn_w = text_width("VIEW REPOSITORY", 2) + 46
    out.append(f'<rect x="20" y="{btn_y}" width="{fmt(btn_w)}" height="32" rx="6" fill="{FOREST}" shape-rendering="auto"/>')
    out.append(pixel_text("VIEW REPOSITORY", 32, btn_y + 9, 2, DARK))
    ax = 32 + text_width("VIEW REPOSITORY", 2) + 8
    arrow = ["..###", "...##", "..#.#", ".#...", "#...."]
    out.append(sprite_paths(arrow, {"#": DARK}, 2, ax, btn_y + 11))
    out.append(leaf_sprig(W - 44, H - 50, flip=True))
    out.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="13" fill="none" stroke="{DEEP}" '
               f'stroke-width="2" shape-rendering="auto"/>')

    title_attr = f"{quest} — {p['title']}"
    desc = f"{classification(p)}. {p['summary']} Technologies: {', '.join(tech)}."
    return svg_open(W, H, title_attr, desc, BASE_CSS, defs) + "".join(out) + "</svg>\n", content_bottom


# ==========================================================================
# README sections
# ==========================================================================
def repo_url(p):
    return GITHUB + p["repo"]


def card_rows(imgs: list[str]) -> list[str]:
    """Two cards per centred paragraph: the <p> margins add vertical space between
    rows and the &nbsp; pair adds horizontal space (GitHub strips style/margins)."""
    out = []
    for i in range(0, len(imgs), 2):
        out += ['<p align="center">', "&nbsp;&nbsp;\n".join(imgs[i:i + 2]), "</p>"]
    return out


def md_skills(cats) -> str:
    imgs = []
    for c in cats:
        alt = f"{c['title']}: {', '.join(c['items'])}"
        imgs.append(f'  <img src="./assets/skills/{c["id"]}.svg" width="{README_CARD_W}" alt="{esc(alt)}" />')
    return "\n".join([
        "## 🍃 Skills & Technologies",
        "",
        "<sub>Technologies I have hands-on experience with from coursework, internships and projects. "
        "Those I'm still learning live under <b>Currently exploring</b> above.</sub>",
        "",
        *card_rows(imgs),
    ])


def md_projects(projects) -> str:
    featured = [p for p in projects if p.get("section") == "featured"]
    other = [p for p in projects if p.get("section") == "other"]
    lines = [
        "## 📜 Featured Projects",
        "",
        "*Every quest begins with curiosity and a few questionable lines of code.*",
        "<br><sub>Academic projects from my Software Engineering degree. Group projects are labelled; "
        "personal contributions are noted where the repository documents them.</sub>",
        "",
    ]
    cards = []
    for i, p in enumerate(featured, 1):
        alt = (f"Quest {i:02d}: {p['title']} — {classification(p)}. {p['summary']} "
               f"Technologies: {', '.join(p.get('tech', []))}. Opens the GitHub repository.")
        cards.append(f'  <a href="{repo_url(p)}"><img src="./assets/projects/{p["id"]}.svg" '
                     f'width="{README_CARD_W}" alt="{esc(alt)}" /></a>')
    lines += [*card_rows(cards), ""]

    for i, p in enumerate(featured, 1):
        meta = [f"**Type:** {classification(p)}"]
        if p.get("context"):
            meta.append(f"**Context:** {p['context']}")
        meta.append(f"**Repository:** [{p['repo'].split('/')[1]}]({repo_url(p)})")
        lines += [
            "<details>",
            f"<summary><b>{i:02d} · {esc(p['title'])}</b> — technical highlights</summary>",
            "",
            "<br>",
            "",
            " · ".join(meta),
            "",
            *[f"- {h}" for h in p.get("highlights", [])],
        ]
        if p.get("contribution"):
            lines += ["", f"**My contribution:** {p['contribution']}"]
        lines += ["", "</details>", ""]

    if other:
        lines += [
            "<details>",
            f"<summary><b>🗂️ Other Projects</b> ({len(other)})</summary>",
            "",
            "<br>",
            "",
        ]
        for p in other:
            bits = [f"`{p['language']}`", classification(p)]
            lines.append(f"- **[{p['title']}]({repo_url(p)})** · " + " · ".join(b for b in bits if b))
            text = p["summary"]
            if p.get("contribution"):
                text += f" *My part: {p['contribution']}*"
            if p.get("context"):
                text += f" <sub>({p['context']})</sub>"
            lines.append(f"  <br>{text}")
        lines += ["", "</details>"]
    return "\n".join(lines)


def replace_block(readme: str, name: str, content: str) -> str:
    pat = re.compile(rf"(<!-- BEGIN GENERATED: {name} -->)(.*?)(<!-- END GENERATED: {name} -->)", re.S)
    if not pat.search(readme):
        raise SystemExit(f"README.md is missing the '{name}' GENERATED markers")
    return pat.sub(lambda m: f"{m.group(1)}\n{content}\n{m.group(3)}", readme)


# ==========================================================================
# Main
# ==========================================================================
def load(name):
    with open(os.path.join(CONTENT, name), "rb") as f:
        return tomllib.load(f)


def validate(projects):
    ids = [p["id"] for p in projects]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        raise SystemExit(f"duplicate project ids: {dupes}")
    for p in projects:
        if p.get("section") not in ("featured", "other", "hidden"):
            raise SystemExit(f"{p['id']}: section must be featured, other or hidden")
        if p["section"] == "featured":
            for field in ("illustration", "summary", "tech"):
                if not p.get(field):
                    raise SystemExit(f"{p['id']}: featured projects need '{field}'")
        if p["section"] == "other" and not p.get("summary"):
            raise SystemExit(f"{p['id']}: other projects need a 'summary'")


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(data)


def main():
    skills = load("skills.toml")["category"]
    projects = load("projects.toml")["project"]
    validate(projects)

    for cat, svg in build_skills(skills):
        write(os.path.join(ROOT, "assets", "skills", f"{cat['id']}.svg"), svg)
        print(f"wrote assets/skills/{cat['id']}.svg")

    featured = [p for p in projects if p["section"] == "featured"]
    keep = set()
    # all quest cards share one height: tallest content + button row
    height = max(project_card(p, i)[1] for i, p in enumerate(featured, 1)) + 24 + 52
    for i, p in enumerate(featured, 1):
        write(os.path.join(ROOT, "assets", "projects", f"{p['id']}.svg"), project_card(p, i, height)[0])
        keep.add(f"{p['id']}.svg")
        print(f"wrote assets/projects/{p['id']}.svg")
    # remove cards for projects that are no longer featured
    pdir = os.path.join(ROOT, "assets", "projects")
    for f in os.listdir(pdir):
        if f.endswith(".svg") and f not in keep:
            os.remove(os.path.join(pdir, f))
            print(f"removed stale assets/projects/{f}")

    if "--no-readme" not in sys.argv:
        with open(README, encoding="utf-8") as f:
            readme = f.read()
        readme = replace_block(readme, "skills", md_skills(skills))
        readme = replace_block(readme, "projects", md_projects(projects))
        with open(README, "w", encoding="utf-8", newline="\n") as f:
            f.write(readme)
        print("updated README.md (generated sections only)")


if __name__ == "__main__":
    main()

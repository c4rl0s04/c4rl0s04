#!/usr/bin/env python3
"""Blueprint theme: an engineering drawing that draws itself.

Run: python3 scripts/build_svgs.py  (text lives in scripts/profile_content.py)
"""

from __future__ import annotations

from datetime import date

from profile_content import CITY, MONO, NAME, PROJECTS, ROLE, USER, e, svg, wrap, write_all

PAPER, INK, SOFT = "#0d3b8c", "#dbe8ff", "#9fc0ff"
CONDENSED = "'Avenir Next Condensed', 'Arial Narrow', 'Roboto Condensed', 'Helvetica Neue', sans-serif"
REV = date.today().strftime("%Y.%m")

STYLE = (
    "@keyframes draw{to{stroke-dashoffset:0}}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".dr{stroke-dasharray:900;stroke-dashoffset:900;animation:draw 3s ease-out forwards}"
    ".hand{transform-box:view-box;animation:spin 6s steps(60) infinite}"
)


def grid(uid: str, w: int, h: int) -> str:
    return (f'<pattern id="s{uid}" width="10" height="10" patternUnits="userSpaceOnUse">'
            f'<path d="M10 0H0V10" fill="none" stroke="#fff" stroke-opacity=".06"/></pattern>'
            f'<pattern id="g{uid}" width="50" height="50" patternUnits="userSpaceOnUse"><rect width="50" height="50" fill="url(#s{uid})"/>'
            f'<path d="M50 0H0V50" fill="none" stroke="#fff" stroke-opacity=".14"/></pattern>')


def paper(uid: str, w: int, h: int) -> str:
    return (f'<defs>{grid(uid, w, h)}</defs><rect width="{w}" height="{h}" fill="{PAPER}"/>'
            f'<rect width="{w}" height="{h}" fill="url(#g{uid})"/>'
            f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" fill="none" stroke="{INK}" stroke-width="1.5"/>'
            f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" fill="none" stroke="{INK}" stroke-width=".6" opacity=".6"/>')


def dr(shape: str, delay: float) -> str:
    """Add the self-drawing animation to an SVG shape string."""
    return shape.replace(" ", f' class="dr" style="animation-delay:{delay:.1f}s" ', 1)


def header() -> str:
    W, H = 840, 280
    b = [paper("h", W, H), f'<g fill="none" stroke="{INK}" stroke-width="1.6">']
    shapes = ['<rect x="430" y="60" width="110" height="60"/>', '<rect x="620" y="40" width="120" height="44"/>',
              '<rect x="620" y="110" width="120" height="44"/>', '<rect x="430" y="176" width="110" height="44"/>',
              '<rect x="620" y="180" width="120" height="44"/>',
              '<path d="M540 90h40v-28h40M580 90v42h40M485 120v56M540 198h80"/>']
    b += [dr(s, n * 0.3) for n, s in enumerate(shapes)]
    b.append("</g>")
    labels = [(485, 94, "GATEWAY"), (680, 66, "AUTH / OIDC"), (680, 136, "RATE LIMIT"), (485, 202, "POSTGRES"), (680, 206, "SERVICES")]
    b += [f'<text x="{x}" y="{y}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{INK}">{t}</text>' for x, y, t in labels]
    b.append(f'<g stroke="{INK}" stroke-width=".8" opacity=".85"><path d="M430 48h110M430 44v8M540 44v8M760 40v114M756 40h8M756 154h8"/></g>'
             f'<g font-family="{MONO}" font-size="9" fill="{INK}" opacity=".85"><text x="485" y="42" text-anchor="middle">mTLS</text>'
             f'<text x="768" y="100">OAuth2</text></g>')
    b.append(f'<text x="40" y="70" font-family="{MONO}" font-size="11" letter-spacing="3" fill="{SOFT}">FIG. 01 — DEVELOPER</text>')
    b.append(f'<text x="40" y="112" font-family="{CONDENSED}" font-size="40" font-weight="700" fill="#fff">{e(NAME.upper())}</text>')
    b.append(f'<text x="40" y="138" font-family="{MONO}" font-size="12" fill="{INK}">{e(ROLE.upper())} · {e(CITY.upper())}, ES</text>')
    b.append(title_block(40, 190, [("DRAWN BY", USER), ("SCALE", "1 : 1"), ("REV", REV)], 110))
    return svg(W, H, f"{NAME}, {ROLE} in {CITY}", "".join(b), STYLE, MONO)


def title_block(x: int, y: int, cells: list[tuple[str, str]], cw: int) -> str:
    w = cw * len(cells)
    out = [f'<g font-family="{MONO}" fill="{INK}"><rect x="{x}" y="{y}" width="{w}" height="48" fill="none" stroke="{INK}"/>'
           f'<path d="M{x} {y + 17}h{w}" stroke="{INK}"/>']
    for n, (k, v) in enumerate(cells):
        cx = x + n * cw
        if n:
            out.append(f'<path d="M{cx} {y}v48" stroke="{INK}"/>')
        out.append(f'<text x="{cx + 7}" y="{y + 12}" font-size="8.5">{k}</text><text x="{cx + 7}" y="{y + 37}" font-size="11">{e(v)}</text>')
    return "".join(out) + "</g>"


def sketch(slug: str, x: int, y: int) -> str:
    """A small schematic per project, about 110×100."""
    s = f'<g fill="none" stroke="{INK}" stroke-width="1.4">'
    if slug == "api-gateway":
        parts = [f'<rect x="{x}" y="{y + 36}" width="30" height="26"/>', f'<rect x="{x + 70}" y="{y}" width="34" height="26"/>',
                 f'<rect x="{x + 70}" y="{y + 72}" width="34" height="26"/>', f'<path d="M{x + 30} {y + 49}h20v-36h20M{x + 50} {y + 49}v36h20"/>']
    elif slug == "biwenger":
        parts = [f'<rect x="{x}" y="{y + 10}" width="110" height="74"/>', f'<path d="M{x + 55} {y + 10}v74"/>',
                 f'<circle cx="{x + 55}" cy="{y + 47}" r="13"/>', f'<path d="M{x} {y + 30}h18v34H{x}M{x + 110} {y + 30}h-18v34h18"/>']
    elif slug == "ascii-motion":
        parts = [f'<rect x="{x + 4}" y="{y + 6}" width="100" height="68"/>', f'<path d="M{x + 40} {y + 74}v14h28v-14M{x + 28} {y + 88}h52"/>',
                 f'<path d="M{x + 14} {y + 22}h40M{x + 14} {y + 34}h62M{x + 14} {y + 46}h30M{x + 14} {y + 58}h52"/>']
    else:
        parts = [f'<circle cx="{x + 55}" cy="{y + 50}" r="44"/>', f'<circle cx="{x + 55}" cy="{y + 50}" r="3"/>']
        ticks = "".join(f'<path d="M{x + 55} {y + 9}v7" transform="rotate({a} {x + 55} {y + 50})"/>' for a in range(0, 360, 30))
        parts.append(ticks)
    s += "".join(dr(p, 0.4 + n * 0.3) for n, p in enumerate(parts))
    if slug == "pomodoro":
        s += (f'<path class="hand" style="transform-origin:{x + 55}px {y + 50}px" d="M{x + 55} {y + 50}V{y + 16}" stroke-width="2"/>')
    return s + "</g>"


def card(p: dict, idx: int) -> str:
    W, H = 410, 176
    b = [paper(str(idx), W, H)]
    b.append(f'<text x="28" y="40" font-family="{MONO}" font-size="9.5" letter-spacing="2" fill="{SOFT}">FIG. {idx + 2:02d}</text>')
    size = min(20.0, 236 / (len(p["repo"]) * 0.52))  # keep long names clear of the sketch
    b.append(f'<text x="28" y="64" font-family="{CONDENSED}" font-size="{size:.1f}" font-weight="700" fill="#fff">{e(p["repo"].upper())}</text>')
    for n, line in enumerate(wrap(p["desc"], 36)):
        b.append(f'<text x="28" y="{86 + n * 16}" font-family="{MONO}" font-size="10.5" fill="{INK}">{e(line)}</text>')
    tx = 28
    for tag in p["tags"]:
        w = len(tag) * 6.4 + 12
        b.append(f'<rect x="{tx}" y="{H - 44}" width="{w:.0f}" height="18" fill="none" stroke="{INK}"/>'
                 f'<text x="{tx + 6}" y="{H - 31}" font-family="{MONO}" font-size="10" fill="#fff">{e(tag.upper())}</text>')
        tx += w + 6
    b.append(sketch(p["slug"], 280, 30))
    return svg(W, H, f"{p['repo']}: {p['desc']}", "".join(b), STYLE, MONO)


if __name__ == "__main__":
    write_all("blueprint", header(), {p["slug"]: card(p, i) for i, p in enumerate(PROJECTS)},
              "Drawings", "Activity log")

#!/usr/bin/env python3
"""Generate the cozy pixel-art SVGs used by the profile README.

Edit the CONTENT section and run:

    python3 scripts/build_cozy_svgs.py

Images are written to assets/cozy/. They carry their own night-room
background, so a single version works on both GitHub themes. Animations are
plain CSS/SMIL inside each SVG (GitHub strips scripts) and stop for viewers
who prefer reduced motion.
"""

from __future__ import annotations

import math
import random
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "cozy"

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

GREETING = "hi, i'm"
FIRST_NAME = "Carlos"
LAST_NAME = "Andrés Huete"
ABOUT = [
    "software developer",
    "API platforms · IAM · PAM",
    "cozy terminal tools",
    "from Madrid ☕",
]

PROJECTS = [
    {
        "slug": "api-gateway",
        "name": "api-gateway-platform",
        "desc": "Apigee-style gateway: API keys, OAuth, mTLS, rate "
        "limits and an OIDC-protected control plane.",
        "tags": ["typescript", "next.js", "envoy"],
    },
    {
        "slug": "biwenger",
        "name": "biwenger-euroleague-stats",
        "desc": "Fantasy basketball analytics with live scoring, market "
        "intelligence and squad-management tools.",
        "tags": ["next.js", "postgresql", "drizzle"],
    },
    {
        "slug": "ascii-motion",
        "name": "ascii-motion",
        "desc": "Play any video as real-time ASCII art in your "
        "terminal, with seeking and dithering.",
        "tags": ["python", "opencv", "numpy"],
    },
    {
        "slug": "pomodoro",
        "name": "pomodoro-cli",
        "desc": "Terminal focus timer with a retro 3D clock, work/break "
        "cycles, notifications and session stats.",
        "tags": ["go", "cobra", "viper"],
    },
]

# --------------------------------------------------------------------------
# PALETTE
# --------------------------------------------------------------------------

C = {
    "wall": "#2b2140",
    "wall_dot": "#33284a",
    "floor": "#3a2a3f",
    "floor_line": "#33243a",
    "trim": "#4a3650",
    "wood": "#8a5a3c",
    "wood_dark": "#6b4a3a",
    "sky": "#1b2a4a",
    "sky_low": "#2c4475",
    "city": "#141d33",
    "snow": "#e8eefc",
    "moon": "#f4e7c3",
    "curtain": "#8f4a6b",
    "curtain_fold": "#a85a7e",
    "lamp": "#ffb86b",
    "light": "#ffcf7a",
    "screen": "#16263a",
    "bezel": "#1d1a2b",
    "mint": "#7ee0c3",
    "lilac": "#c99cff",
    "coral": "#e66f6f",
    "blue": "#6fa8dc",
    "leaf": "#6fbf73",
    "pot": "#c06b4a",
    "cat": "#f0a35e",
    "cat_dark": "#c97c3e",
    "cream": "#fff4e0",
    "muted": "#c9b8d8",
}
BULBS = [C["light"], C["coral"], C["mint"], C["lilac"]]

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
P = 4  # size of one "pixel"

BASE_STYLE = (
    "@keyframes blink{50%{opacity:.25}}"
    "@keyframes pulse{50%{opacity:.6}}"
    "@keyframes rise{from{transform:translateY(0);opacity:.9}to{transform:translateY(-24px);opacity:0}}"
    "@keyframes fall{to{transform:translateY(170px)}}"
    "@keyframes wag{50%{transform:rotate(-16deg)}}"
    "@keyframes type{0%{transform:scaleX(0)}12%,85%{transform:scaleX(1)}100%{transform:scaleX(0)}}"
    "@keyframes bounce{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}"
    "@keyframes squash{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.6)}}"
    "@keyframes scroll{to{transform:translateY(-24px)}}"
    "@keyframes drain{from{transform:scaleX(1)}to{transform:scaleX(0)}}"
    ".bulb{animation:blink 2.4s ease-in-out infinite}"
    ".tw{animation:blink 2.2s steps(2) infinite}"
    ".glow{animation:pulse 3.2s ease-in-out infinite}"
    ".steam{animation:rise 2.6s ease-out infinite}"
    ".flake{animation:fall 7s linear infinite}"
    ".tail{transform-box:fill-box;transform-origin:left center;animation:wag 2.2s ease-in-out infinite}"
    ".code{transform-box:fill-box;transform-origin:left;animation:type 9s steps(8) infinite}"
    ".cur{animation:blink 1s steps(1) infinite}"
    ".zz{animation:rise 3.4s ease-out infinite}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


# --------------------------------------------------------------------------
# HELPERS
# --------------------------------------------------------------------------


def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def pixmap(rows: list[str], palette: dict[str, str], x0: int, y0: int, p: int = P) -> str:
    """Draw an ASCII pixel map, merging horizontal runs of one colour."""
    out = []
    for j, row in enumerate(rows):
        i = 0
        while i < len(row):
            ch = row[i]
            k = i
            while k < len(row) and row[k] == ch:
                k += 1
            if ch in palette:
                out.append(rect(x0 + i * p, y0 + j * p, (k - i) * p, p, palette[ch]))
            i = k
    return "".join(out)


def disc(n: int, inside, color_at) -> list[str]:
    """Build an n×n pixel map from a predicate, for round shapes."""
    rows = []
    for j in range(n):
        row = ""
        for i in range(n):
            row += color_at(i, j) if inside(i, j) else "."
        rows.append(row)
    return rows


def svg(width, height, label, body, style=BASE_STYLE):
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}" '
        f'font-family="{MONO}" shape-rendering="crispEdges">'
        f"<title>{escape(label)}</title><style>{style}</style>{body}</svg>\n"
    )


def fairy_lights(width, y, sag, spacing=40, start=20):
    wire = f'<path d="M0 {y}' + "".join(
        f" Q{x + spacing / 2} {y + sag} {x + spacing} {y}" for x in range(0, width, spacing)
    ) + f'" fill="none" stroke="#1a1426" stroke-width="2" shape-rendering="auto"/>'
    bulbs = []
    for n, x in enumerate(range(start, width, spacing)):
        bulbs.append(
            f'<g class="bulb" style="animation-delay:{(n * 0.37) % 2.4:.2f}s">'
            f'{rect(x - 2, y + sag // 2 - 1, 4, 3, "#1a1426")}'
            f'{rect(x - 4, y + sag // 2 + 2, 8, 8, BULBS[n % len(BULBS)])}</g>'
        )
    return wire + "".join(bulbs)


def wallpaper(width, height):
    dots = []
    for y in range(28, height, 24):
        for x in range(12 + (y // 24 % 2) * 12, width, 24):
            dots.append(f"M{x} {y}h4v4h-4z")
    return f'<path d="{"".join(dots)}" fill="{C["wall_dot"]}"/>'


# --------------------------------------------------------------------------
# HEADER
# --------------------------------------------------------------------------


def header() -> str:
    W, H, FLOOR = 840, 300, 240
    rnd = random.Random(7)
    b = [rect(0, 0, W, H, C["wall"]), wallpaper(W, FLOOR)]

    # floor + rug
    b.append(rect(0, FLOOR, W, H - FLOOR, C["floor"]))
    b.append(rect(0, FLOOR, W, 4, C["trim"]))
    for y in (258, 278):
        b.append(rect(0, y, W, 2, C["floor_line"]))
    b.append(rect(300, 262, 260, 22, C["curtain"]))
    b.append(rect(308, 268, 244, 4, C["curtain_fold"]))
    b.append(rect(308, 276, 244, 2, C["curtain_fold"]))

    # window: sky, moon, stars, city, snow
    wx, wy, ww, wh = 48, 48, 176, 144
    b.append(f'<clipPath id="win"><rect x="{wx}" y="{wy}" width="{ww}" height="{wh}"/></clipPath>')
    win = [rect(wx, wy, ww, wh, C["sky"]), rect(wx, wy + 96, ww, 48, C["sky_low"])]
    moon = ["..mmm..", ".mmm...", "mmm....", "mmm....", "mmm....", ".mmm...", "..mmm.."]
    win.append(pixmap(moon, {"m": C["moon"]}, wx + 132, wy + 12))
    for n, (sx, sy) in enumerate([(14, 14), (60, 8), (98, 30), (40, 44), (150, 62), (116, 6)]):
        win.append(
            f'<g class="tw" style="animation-delay:{n * 0.35:.2f}s">{rect(wx + sx, wy + sy, 4, 4, "#ffffff")}</g>'
        )
    # rooftops with lit windows
    roofs = [(0, 104, 36), (36, 116, 28), (64, 96, 40), (104, 112, 32), (136, 100, 40)]
    for rx, ry, rw in roofs:
        win.append(rect(wx + rx, wy + ry, rw, wh - ry, C["city"]))
        win.append(rect(wx + rx, wy + ry - 4, rw, 4, C["snow"]))
        for lx in range(rx + 6, rx + rw - 6, 12):
            if rnd.random() < 0.55:
                win.append(rect(wx + lx, wy + ry + 10 + rnd.choice((0, 12)), 4, 6, C["light"]))
    for _ in range(34):
        fx, fy = wx + rnd.randrange(0, ww, 4), wy - 170 + rnd.randrange(0, 300, 4)
        delay = -rnd.random() * 7
        win.append(
            f'<g class="flake" style="animation-delay:{delay:.2f}s">{rect(fx, fy, 4, 4, C["snow"])}</g>'
        )
    b.append(f'<g clip-path="url(#win)">{"".join(win)}</g>')
    # frame, cross, sill
    f = C["wood_dark"]
    b += [
        rect(wx - 8, wy - 8, ww + 16, 8, f), rect(wx - 8, wy + wh, ww + 16, 8, f),
        rect(wx - 8, wy, 8, wh, f), rect(wx + ww, wy, 8, wh, f),
        rect(wx + ww // 2 - 3, wy, 6, wh, f), rect(wx, wy + 68, ww, 6, f),
        rect(wx - 16, wy + wh + 8, ww + 32, 8, C["wood"]),
        rect(wx - 4, wy + wh + 4, 40, 4, C["snow"]), rect(wx + 120, wy + wh + 4, 28, 4, C["snow"]),
    ]
    # curtains
    for cx in (wx - 32, wx + ww + 12):
        b.append(rect(cx, wy - 16, 20, wh + 36, C["curtain"]))
        b.append(rect(cx + 8, wy - 16, 4, wh + 36, C["curtain_fold"]))
    b.append(rect(wx - 40, wy - 20, ww + 80, 6, C["wood_dark"]))

    # lamp glow (soft, drawn before furniture)
    b.append(
        '<radialGradient id="lg"><stop offset="0" stop-color="#ffcf7a" stop-opacity=".45"/>'
        '<stop offset="1" stop-color="#ffcf7a" stop-opacity="0"/></radialGradient>'
        '<circle class="glow" cx="312" cy="150" r="130" fill="url(#lg)" shape-rendering="auto"/>'
    )

    # shelf with books and a plant
    b.append(rect(392, 80, 168, 8, C["wood"]))
    b.append(rect(400, 88, 6, 10, C["wood_dark"]) + rect(546, 88, 6, 10, C["wood_dark"]))
    bx = 404
    for color, h in [(C["coral"], 32), (C["mint"], 28), (C["lamp"], 36), (C["lilac"], 30), (C["blue"], 26)]:
        b.append(rect(bx, 80 - h, 12, h, color) + rect(bx + 2, 80 - h + 6, 8, 2, "#00000033"))
        bx += 14
    b.append(rect(bx + 2, 52, 12, 28, C["cream"]) + rect(bx + 4, 56, 8, 20, C["blue"]))  # tiny framed photo
    b.append(pixmap(["..g.g..", ".ggggg.", "..ggg..", ".ppppp.", ".ppppp.", "..ppp.."],
                    {"g": C["leaf"], "p": C["pot"]}, 520, 56))

    # desk
    dy = 200
    b += [rect(268, dy, 312, 8, C["wood"]), rect(268, dy + 8, 312, 4, C["wood_dark"]),
          rect(280, dy + 12, 8, FLOOR - dy - 12, C["wood_dark"]), rect(560, dy + 12, 8, FLOOR - dy - 12, C["wood_dark"])]
    # lamp
    b += [rect(288, dy - 8, 32, 8, C["trim"]), rect(300, 140, 8, 52, C["trim"]),
          pixmap(["...ssssss...", "..ssssssss..", ".ssssssssss.", "ssssssssssss"], {"s": C["lamp"]}, 280, 122),
          rect(296, 138, 16, 4, C["light"])]
    # monitor with code being typed
    mx, my = 360, 116
    b += [rect(mx, my, 128, 80, C["bezel"]), rect(mx + 6, my + 6, 116, 64, C["screen"]),
          rect(mx + 56, my + 80, 16, 4, C["bezel"]), rect(mx + 44, my + 84, 40, 4, C["bezel"])]
    lines = [(0, 36, C["mint"]), (8, 60, C["lamp"]), (8, 44, C["lilac"]), (16, 52, C["coral"]), (8, 28, C["mint"]), (0, 20, C["blue"])]
    for n, (ind, w, col) in enumerate(lines):
        b.append(
            f'<rect class="code" style="animation-delay:{n * 0.6:.1f}s" x="{mx + 14 + ind}" '
            f'y="{my + 12 + n * 9}" width="{w}" height="5" fill="{col}"/>'
        )
    b.append(f'<rect class="cur" x="{mx + 100}" y="{my + 57}" width="5" height="7" fill="{C["cream"]}"/>')
    # keyboard
    b.append(rect(380, dy - 6, 88, 6, C["trim"]) + "".join(rect(384 + i * 8, dy - 5, 6, 2, C["muted"]) for i in range(10)))
    # mug + steam
    b.append(pixmap(["mmmmm..", "mmmmmhh", "mmmmm.h", "mmmmmhh", "mmmmm..", ".mmm..."],
                    {"m": C["coral"], "h": C["coral"]}, 504, dy - 24))
    for n, sx in enumerate((508, 516, 512)):
        b.append(f'<g class="steam" style="animation-delay:{n * 0.85:.2f}s">{rect(sx, dy - 34, 4, 8, C["snow"])}</g>')
    # desk plant
    b.append(pixmap([".g...g.", "gg.g.gg", ".ggggg.", "..ggg..", ".ppppp.", ".ppppp.", "..ppp.."],
                    {"g": C["leaf"], "p": C["pot"]}, 540, dy - 28))

    # sleeping cat on the rug
    cat = [
        "..o...o.........",
        "..oo.ooo........",
        ".oooooooooooooo.",
        "oodooodoooooooo.",
        "oooooooooooddooo",
        "oooooooooooooooo",
        ".oooooooooooooo.",
    ]
    cx, cy = 400, 234
    b.append(pixmap(cat, {"o": C["cat"], "d": "#2b2140"}, cx, cy))
    b.append(f'<g class="tail">{rect(cx + 64, cy + 16, 24, 6, C["cat"])}{rect(cx + 80, cy + 10, 6, 8, C["cat"])}</g>')
    for n in range(3):
        b.append(
            f'<text class="zz" style="animation-delay:{n * 1.1:.1f}s" x="{cx + 6 + n * 8}" y="{cy - 4}" '
            f'font-size="{10 + n * 2}" font-weight="700" fill="{C["muted"]}">z</text>'
        )

    # fairy lights along the ceiling
    b.append(fairy_lights(W, 8, 18))

    # text
    tx = 610
    b.append(f'<text x="{tx}" y="96" font-size="14" fill="{C["lamp"]}">{escape(GREETING)}</text>')
    b.append(f'<text x="{tx}" y="132" font-size="34" font-weight="800" fill="{C["cream"]}">{escape(FIRST_NAME)}</text>')
    b.append(f'<text x="{tx}" y="154" font-size="15" font-weight="700" fill="{C["cream"]}">{escape(LAST_NAME)}</text>')
    for n, line in enumerate(ABOUT):
        b.append(f'<text x="{tx}" y="{182 + n * 18}" font-size="12.5" fill="{C["muted"]}">{escape(line)}</text>')

    label = f"Pixel-art cozy room at night: {FIRST_NAME} {LAST_NAME}, " + ", ".join(ABOUT)
    return svg(W, H, label, "".join(b))


# --------------------------------------------------------------------------
# PROJECT CARDS
# --------------------------------------------------------------------------


def icon_api(x, y):
    out = [rect(x + 4, y + 24, 16, 16, C["mint"]), rect(x + 44, y + 4, 16, 16, C["lamp"]),
           rect(x + 44, y + 44, 16, 16, C["lilac"])]
    out.append(f'<path d="M{x + 20} {y + 30}h12v-18h12M{x + 32} {y + 34}v18h12" fill="none" '
               f'stroke="{C["muted"]}" stroke-width="4"/>')
    for n, path in enumerate((f"M{x + 20} {y + 30}h12v-18h12", f"M{x + 20} {y + 34}h12v18h12")):
        out.append(
            f'<rect x="-3" y="-3" width="6" height="6" fill="{C["cream"]}">'
            f'<animateMotion dur="1.8s" begin="{n * 0.9}s" repeatCount="indefinite" path="{path}"/></rect>'
        )
    return "".join(out)


def icon_ball(x, y):
    n, c = 14, 6.5

    def inside(i, j):
        return (i - c) ** 2 + (j - c) ** 2 <= 6.9 ** 2

    def color(i, j):
        dx, dy = i - c, j - c
        seam = abs(dx) < 0.6 or abs(dy) < 0.6 or abs(math.hypot(dx + 7.5, dy) - 5.2) < 0.6 or abs(math.hypot(dx - 7.5, dy) - 5.2) < 0.6
        return "d" if seam else ("h" if dx < -2 and dy < -2 else "o")

    ball = pixmap(disc(n, inside, color), {"o": "#e8843c", "h": "#f4a65e", "d": "#6b3418"}, x + 4, y)
    return (
        f'<g style="transform-box:fill-box;transform-origin:center;animation:squash 1s ease-in-out infinite">'
        f'{rect(x + 12, y + 60, 40, 4, "#00000055")}</g>'
        f'<g style="animation:bounce 1s cubic-bezier(.4,0,.6,1) infinite">{ball}</g>'
    )


def icon_tv(x, y):
    out = [f'<path d="M{x + 20} {y + 2}l10 10M{x + 44} {y + 2}l-10 10" stroke="{C["muted"]}" stroke-width="4"/>',
           rect(x, y + 12, 64, 48, C["wood"]), rect(x + 6, y + 18, 40, 36, C["screen"]),
           rect(x + 52, y + 22, 6, 6, C["lamp"]), rect(x + 52, y + 34, 6, 6, C["mint"]),
           rect(x + 8, y + 60, 8, 4, C["wood_dark"]), rect(x + 48, y + 60, 8, 4, C["wood_dark"])]
    rows = ["@%#*+=-:", "#*+=-:.@", "=-:.@%#*", ":.@%#*+=", "*+=-:.@%", "-:.@%#*+"]
    text = "".join(
        f'<text x="{x + 9}" y="{y + 26 + n * 8}" font-size="7.5" fill="{C["mint"]}">{escape(r)}</text>'
        for n, r in enumerate(rows + rows)
    )
    out.append(f'<clipPath id="scr"><rect x="{x + 6}" y="{y + 18}" width="40" height="36"/></clipPath>'
               f'<g clip-path="url(#scr)"><g style="animation:scroll 1.6s steps(3) infinite">{text}</g></g>')
    return "".join(out)


def icon_tomato(x, y):
    n, c = 14, 6.5

    def inside(i, j):
        return (i - c) ** 2 / 46 + (j - c - 0.8) ** 2 / 36 <= 1

    def color(i, j):
        return "h" if (i in (3, 4) and j in (4, 5, 6)) else "r"

    tomato = pixmap(disc(n, inside, color), {"r": C["coral"], "h": "#f6a0a0"}, x + 4, y + 2)
    leaf = pixmap(["..g.g..", "ggggggg", "..ggg.."], {"g": C["leaf"]}, x + 18, y)
    bar = (rect(x + 4, y + 60, 56, 4, C["trim"]) +
           f'<rect x="{x + 4}" y="{y + 60}" width="56" height="4" fill="{C["mint"]}" '
           f'style="transform-box:fill-box;transform-origin:left;animation:drain 6s linear infinite"/>')
    return tomato + leaf + bar


ICONS = {"api-gateway": icon_api, "biwenger": icon_ball, "ascii-motion": icon_tv, "pomodoro": icon_tomato}
TAG_COLORS = [C["mint"], C["lamp"], C["lilac"]]


def card(p: dict) -> str:
    W, H = 410, 176
    notch = (f"M8 0H{W - 8}V4H{W - 4}V8H{W}V{H - 8}H{W - 4}V{H - 4}H{W - 8}V{H}H8V{H - 4}H4V{H - 8}H0V8H4V4H8Z")
    b = [f'<path d="{notch}" fill="{C["trim"]}"/>',
         f'<path d="{notch}" fill="{C["wall"]}" transform="translate(4 4) scale({(W - 8) / W} {(H - 8) / H})"/>',
         wallpaper(W, H - 4)]
    # icon tile
    b.append(rect(20, 28, 88, 96, C["bezel"]) + rect(24, 32, 80, 88, "#221a33"))
    b.append(ICONS[p["slug"]](32, 44))
    # text
    tx = 128
    b.append(f'<text x="{tx}" y="44" font-size="16" font-weight="800" fill="{C["cream"]}">{escape(p["name"])}</text>')
    for n, line in enumerate(textwrap.wrap(p["desc"], 33)[:3]):
        b.append(f'<text x="{tx}" y="{70 + n * 18}" font-size="12" fill="{C["muted"]}">{escape(line)}</text>')
    x = tx
    for n, tag in enumerate(p["tags"]):
        w = len(tag) * 7 + 14
        b.append(rect(x, 132, w, 20, TAG_COLORS[n % 3]) +
                 f'<text x="{x + 7}" y="146" font-size="11.5" font-weight="700" fill="{C["wall"]}">{escape(tag)}</text>')
        x += w + 8
    b.append(fairy_lights(W, -6, 12, spacing=46, start=24))
    return svg(W, H, f"{p['name']}: {p['desc']}", "".join(b))


def divider() -> str:
    return svg(840, 30, "", fairy_lights(840, 4, 14))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "header.svg").write_text(header(), encoding="utf-8")
    (OUT / "divider.svg").write_text(divider(), encoding="utf-8")
    for p in PROJECTS:
        (OUT / f"{p['slug']}.svg").write_text(card(p), encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()

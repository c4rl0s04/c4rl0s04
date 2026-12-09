#!/usr/bin/env python3
"""Globe theme: a dotted Earth with light arcs leaving Madrid.

Run: python3 scripts/build_svgs.py  (text lives in scripts/profile_content.py)
"""

from __future__ import annotations

import math
import random

from profile_content import CITY, FOCUS, MONO, NAME, PROJECTS, ROLE, TAGLINE, e, svg, wrap, write_all

BG, GLOBE, DOT, ACCENT, PINK, TEXT, MUTED = "#060814", "#0b1026", "#6366f1", "#818cf8", "#f472b6", "#f8fafc", "#94a3b8"

# Land as longitude ranges (degrees) for each 5° latitude band, from 85°N down to 90°S.
LAND = {
    85: [], 80: [(-75, -15)], 75: [(-120, -70), (-75, -20), (15, 25), (55, 105)],
    70: [(-125, -70), (-55, -20), (80, 180)], 65: [(-165, -140), (-140, -60), (-55, -25), (15, 30), (30, 180)],
    60: [(-165, -140), (-140, -95), (-80, -65), (-50, -40), (-22, -14), (5, 30), (30, 175)],
    55: [(-135, -95), (-80, -60), (-6, 0), (10, 30), (30, 160)],
    50: [(-130, -55), (-10, 0), (0, 40), (40, 140), (155, 160)],
    45: [(-125, -65), (-5, 40), (40, 140)],
    40: [(-125, -70), (-10, 3), (10, 18), (20, 30), (27, 50), (50, 130), (140, 145)],
    35: [(-122, -75), (-9, -1), (-5, 10), (27, 45), (45, 120), (126, 129), (133, 141)],
    30: [(-118, -80), (-10, 32), (35, 60), (60, 122), (130, 132)],
    25: [(-115, -98), (-82, -80), (-15, 35), (37, 57), (65, 120)],
    20: [(-106, -97), (-80, -75), (-17, 37), (40, 58), (70, 90), (95, 110)],
    15: [(-100, -88), (-17, 40), (43, 52), (73, 82), (97, 108), (120, 123)],
    10: [(-90, -83), (-17, 42), (43, 51), (76, 80), (98, 108), (120, 125)],
    5: [(-78, -60), (-12, 48), (80, 82), (100, 105), (115, 118), (122, 126)],
    0: [(-78, -50), (8, 42), (95, 105), (110, 118), (120, 124)],
    -5: [(-80, -35), (9, 40), (100, 115), (110, 118), (135, 150)],
    -10: [(-78, -35), (12, 40), (105, 115), (140, 150)],
    -15: [(-76, -38), (13, 40), (48, 50), (130, 142)],
    -20: [(-70, -40), (12, 36), (44, 50), (122, 146)],
    -25: [(-70, -41), (14, 35), (45, 48), (114, 150)],
    -30: [(-70, -48), (15, 32), (114, 153)],
    -35: [(-72, -52), (18, 28), (115, 125), (135, 151)],
    -40: [(-73, -57), (140, 150), (172, 178)],
    -45: [(-74, -63), (145, 148), (167, 175)],
    -50: [(-75, -66), (166, 170)],
    -55: [(-75, -68)], -60: [], -65: [(-70, -55)], -70: [(-180, 180)], -75: [(-180, 180)],
    -80: [(-180, 180)], -85: [(-180, 180)], -90: [(-180, 180)],
}

MADRID = (40.4, -3.7)
DESTINATIONS = [(40.7, -74.0), (-23.5, -46.6), (6.5, 3.4), (55.7, 37.6), (25.2, 55.3), (51.5, -0.1)]

STYLE = (
    "@keyframes arc{to{stroke-dashoffset:-320}}"
    "@keyframes ping{from{transform:scale(.4);opacity:1}to{transform:scale(2.6);opacity:0}}"
    "@keyframes tw{50%{opacity:.15}}"
    "@keyframes sheen{from{transform:translateX(-340px)}to{transform:translateX(340px)}}"
    ".arc{stroke-dasharray:8 312;animation:arc 2.8s linear infinite}"
    ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.2s ease-out infinite}"
    ".tw{animation:tw 3s ease-in-out infinite}"
    ".sheen{animation:sheen 9s ease-in-out infinite}"
)


def is_land(lat: float, lon: float) -> bool:
    band = int(math.floor(lat / 5) * 5)
    band = max(min(band, 85), -90)
    return any(a <= lon <= b for a, b in LAND.get(band, []))


class Ortho:
    def __init__(self, cx, cy, r, lat0, lon0):
        self.cx, self.cy, self.r = cx, cy, r
        self.p0, self.l0 = math.radians(lat0), math.radians(lon0)

    def __call__(self, lat, lon):
        p, l = math.radians(lat), math.radians(lon) - self.l0
        cosc = math.sin(self.p0) * math.sin(p) + math.cos(self.p0) * math.cos(p) * math.cos(l)
        x = self.r * math.cos(p) * math.sin(l)
        y = self.r * (math.cos(self.p0) * math.sin(p) - math.sin(self.p0) * math.cos(p) * math.cos(l))
        return self.cx + x, self.cy - y, cosc


def dotted_globe(proj: Ortho, step: float = 2.5, dot: float = 1.5) -> str:
    out = []
    lat = -88.75
    while lat < 90:
        lon = -180 + step / 2
        while lon < 180:
            if is_land(lat, lon):
                x, y, z = proj(lat, lon)
                if z > 0.02:
                    out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot * (0.55 + 0.45 * z):.2f}" opacity="{0.3 + 0.7 * z:.2f}"/>')
            lon += step
        lat += step
    return f'<g fill="{DOT}">{"".join(out)}</g>'


def arcs(proj: Ortho) -> str:
    sx, sy, _ = proj(*MADRID)
    out = []
    for n, dest in enumerate(DESTINATIONS):
        dx, dy, z = proj(*dest)
        if z <= 0.05:
            continue
        mx, my = (sx + dx) / 2, (sy + dy) / 2
        vx, vy = mx - proj.cx, my - proj.cy
        norm = math.hypot(vx, vy) or 1
        lift = 18 + math.hypot(dx - sx, dy - sy) * 0.55
        qx, qy = mx + vx / norm * lift, my + vy / norm * lift
        d = f"M{sx:.1f} {sy:.1f}Q{qx:.1f} {qy:.1f} {dx:.1f} {dy:.1f}"
        out.append(f'<path d="{d}" fill="none" stroke="{ACCENT}" stroke-opacity=".3" stroke-width="1.5"/>')
        out.append(f'<path class="arc" style="animation-delay:{n * 0.5:.1f}s" d="{d}" fill="none" stroke="{PINK}" stroke-width="2.2" stroke-linecap="round"/>')
        out.append(f'<circle cx="{dx:.1f}" cy="{dy:.1f}" r="3" fill="{ACCENT}"/>')
    out.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="4.5" fill="{PINK}"/>'
               f'<circle class="ping" cx="{sx:.1f}" cy="{sy:.1f}" r="5" fill="none" stroke="{PINK}" stroke-width="1.5"/>')
    return "".join(out)


def stars(w, h, n, seed) -> str:
    rnd = random.Random(seed)
    return "".join(
        f'<circle class="tw" style="animation-delay:{rnd.random() * 3:.2f}s" cx="{rnd.random() * w:.0f}" '
        f'cy="{rnd.random() * h:.0f}" r="{0.4 + rnd.random() * 0.8:.1f}" fill="#fff" opacity="{0.2 + rnd.random() * 0.5:.2f}"/>'
        for _ in range(n)
    )


def globe_defs(cid: str, cx, cy, r) -> str:
    return (
        f'<radialGradient id="atm{cid}"><stop offset=".78" stop-color="{DOT}" stop-opacity="0"/>'
        f'<stop offset=".88" stop-color="{DOT}" stop-opacity=".35"/><stop offset="1" stop-color="{DOT}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="body{cid}" cx=".35" cy=".3"><stop offset="0" stop-color="#151c44"/><stop offset="1" stop-color="{GLOBE}"/></radialGradient>'
        f'<linearGradient id="sh{cid}" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#c7d2fe" stop-opacity=".12"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<clipPath id="clip{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
    )


def header() -> str:
    W, H = 840, 280
    cx, cy, r = 640, 180, 160
    proj = Ortho(cx, cy, r, 30, -15)
    b = [f'<defs>{globe_defs("h", cx, cy, r)}</defs>', f'<rect width="{W}" height="{H}" fill="{BG}"/>', stars(W, H, 70, 6),
         f'<circle cx="{cx}" cy="{cy}" r="{r * 1.22:.0f}" fill="url(#atmh)"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#bodyh)"/>',
         f'<g clip-path="url(#cliph)">{dotted_globe(proj)}<rect class="sheen" x="{cx - 80}" y="{cy - r}" width="160" height="{2 * r}" fill="url(#shh)"/></g>',
         arcs(proj)]
    b.append(f'<text x="40" y="92" font-family="{MONO}" font-size="12" fill="{ACCENT}" letter-spacing="2">40.4168° N · 3.7038° W</text>')
    b.append(f'<text x="40" y="136" font-size="38" font-weight="700" fill="{TEXT}">{e(NAME)}</text>')
    b.append(f'<text x="40" y="166" font-size="15" fill="{MUTED}">{e(ROLE.capitalize())} in {e(CITY)}, shipping APIs to the world.</text>')
    b.append(f'<text x="40" y="214" font-family="{MONO}" font-size="12" fill="#64748b">{e(FOCUS)}</text>')
    return svg(W, H, f"{NAME}, {ROLE} in {CITY}", "".join(b), STYLE)


def card(p: dict, idx: int) -> str:
    W, H = 410, 176
    cx, cy, r = W - 30, 30, 110
    proj = Ortho(cx, cy, r, 20 - idx * 10, -15 + idx * 70)
    b = [f'<defs>{globe_defs(str(idx), cx, cy, r)}'
         f'<linearGradient id="bd{idx}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{DOT}"/>'
         f'<stop offset="1" stop-color="{PINK}" stop-opacity=".6"/></linearGradient>'
         f'<clipPath id="cc{idx}"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12"/></clipPath></defs>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{BG}"/>',
         f'<g clip-path="url(#cc{idx})">{stars(W, H, 18, idx)}'
         f'<circle cx="{cx}" cy="{cy}" r="{r * 1.2:.0f}" fill="url(#atm{idx})"/>'
         f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#body{idx})"/>'
         f'<g clip-path="url(#clip{idx})" opacity=".8">{dotted_globe(proj, 3.5, 1.3)}</g></g>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="none" stroke="url(#bd{idx})" stroke-width="1.5"/>']
    b.append(f'<circle cx="28" cy="36" r="4" fill="{PINK}"/><circle class="ping" cx="28" cy="36" r="5" fill="none" stroke="{PINK}"/>')
    b.append(f'<text x="42" y="41" font-size="17" font-weight="700" fill="{TEXT}">{e(p["repo"])}</text>')
    for n, line in enumerate(wrap(p["desc"], 40)):
        b.append(f'<text x="24" y="{76 + n * 18}" font-size="13" fill="{MUTED}">{e(line)}</text>')
    tx = 24
    for tag in p["tags"]:
        w = len(tag) * 7 + 18
        b.append(f'<rect x="{tx}" y="{H - 40}" width="{w}" height="22" rx="11" fill="{DOT}" fill-opacity=".16" stroke="{DOT}" stroke-opacity=".5"/>'
                 f'<text x="{tx + 9}" y="{H - 25}" font-family="{MONO}" font-size="11" fill="#c7d2fe">{e(tag)}</text>')
        tx += w + 6
    return svg(W, H, f"{p['repo']}: {p['desc']}", "".join(b), STYLE)


if __name__ == "__main__":
    write_all("globe", header(), {p["slug"]: card(p, i) for i, p in enumerate(PROJECTS)},
              "◍ Projects", "◌ Activity")

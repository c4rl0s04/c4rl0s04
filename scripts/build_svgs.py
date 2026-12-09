#!/usr/bin/env python3
"""Live Traffic theme: an API gateway topology with requests in flight.

Run: python3 scripts/build_svgs.py  (text lives in scripts/profile_content.py)
"""

from __future__ import annotations

from profile_content import CITY, FOCUS, MONO, NAME, PROJECTS, ROLE, USER, e, svg, wrap, write_all

BG, DOTS, EDGE, NODE, BORDER = "#070b14", "#1e293b", "#1e3a5f", "#0b1220", "#334155"
BLUE, VIOLET, GREEN, TEXT, MUTED, DIM = "#38bdf8", "#a78bfa", "#4ade80", "#f1f5f9", "#94a3b8", "#64748b"

STYLE = (
    "@keyframes pulse{50%{opacity:.4}}"
    "@keyframes blink{50%{opacity:.2}}"
    ".pulse{animation:pulse 2.2s ease-in-out infinite}"
    ".blink{animation:blink 1.4s steps(1) infinite}"
)

NODES = {
    "client": (430, 70, "client"), "gw": (560, 140, "gateway"), "auth": (705, 58, "oidc"),
    "rl": (735, 140, "rate-limit"), "svc": (705, 222, "services"), "db": (430, 214, "postgres"),
}
EDGES = [("client", "gw"), ("gw", "auth"), ("gw", "rl"), ("gw", "svc"), ("svc", "db"), ("db", "gw")]


def dots_pattern(uid: str) -> str:
    return (f'<pattern id="dt{uid}" width="20" height="20" patternUnits="userSpaceOnUse">'
            f'<circle cx="1" cy="1" r="1" fill="{DOTS}"/></pattern>')


def packet(path: str, color: str, dur: float, begin: float, r: float = 3.5) -> str:
    return (f'<circle r="{r}" fill="{color}"><animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" '
            f'repeatCount="indefinite" path="{path}"/></circle>')


def header() -> str:
    W, H = 840, 280
    b = [f'<defs>{dots_pattern("h")}<radialGradient id="gw"><stop offset="0" stop-color="{BLUE}" stop-opacity=".45"/>'
         f'<stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></radialGradient></defs>',
         f'<rect width="{W}" height="{H}" fill="{BG}"/><rect width="{W}" height="{H}" fill="url(#dth)"/>']
    for n, (a, z) in enumerate(EDGES):
        (x1, y1, _), (x2, y2, _) = NODES[a], NODES[z]
        d = f"M{x1} {y1}L{x2} {y2}"
        b.append(f'<path d="{d}" stroke="{EDGE}" stroke-width="2" fill="none"/>')
        b.append(packet(d, VIOLET if n % 2 else BLUE, 1.4 + n * 0.25, n * 0.3))
    b.append('<circle class="pulse" cx="560" cy="140" r="64" fill="url(#gw)"/>')
    for key, (x, y, label) in NODES.items():
        big = key == "gw"
        w = 92 if big else 76
        b.append(f'<rect x="{x - w / 2}" y="{y - 14}" width="{w}" height="28" rx="6" fill="{NODE}" '
                 f'stroke="{BLUE if big else BORDER}" stroke-width="{2 if big else 1}"/>')
        b.append(f'<text x="{x}" y="{y + 4}" text-anchor="middle" font-family="{MONO}" font-size="11" '
                 f'fill="{"#e0f2fe" if big else MUTED}">{label}</text>')
        b.append(f'<circle class="blink" style="animation-delay:{x % 7 / 5:.1f}s" cx="{x + w / 2 - 8}" cy="{y - 7}" r="2.5" fill="{GREEN}"/>')
    b.append(f'<text x="36" y="58" font-family="{MONO}" font-size="12" fill="{BLUE}" letter-spacing="2">'
             f'<tspan class="blink">●</tspan> LIVE · {USER}/edge</text>')
    b.append(f'<text x="36" y="98" font-size="34" font-weight="700" fill="{TEXT}">{e(NAME)}</text>')
    b.append(f'<text x="36" y="124" font-family="{MONO}" font-size="12.5" fill="{MUTED}">{e(ROLE)} · API platforms · IAM</text>')
    stats = [("region", "mad-1", TEXT), ("protocols", "http/2 · grpc", TEXT), ("auth", "oauth2 · mtls", GREEN)]
    x = 36
    for k, v, col in stats:
        b.append(f'<text x="{x}" y="200" font-family="{MONO}" font-size="11" fill="{DIM}">{k}</text>'
                 f'<text x="{x}" y="222" font-family="{MONO}" font-size="15" fill="{col}">{e(v)}</text>')
        x += len(v) * 9.2 + 30
    return svg(W, H, f"{NAME}, {ROLE} in {CITY}", "".join(b), STYLE)


def card(p: dict, idx: int) -> str:
    W, H = 410, 176
    b = [f'<defs>{dots_pattern(str(idx))}</defs>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="{BG}" stroke="{BORDER}"/>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="url(#dt{idx})"/>',
         f'<path d="M1 34H{W - 1}" stroke="{BORDER}"/>',
         f'<text x="16" y="22" font-family="{MONO}" font-size="11" fill="{DIM}">svc/{e(p["slug"])}</text>',
         f'<text x="{W - 16}" y="22" text-anchor="end" font-family="{MONO}" font-size="11" fill="{GREEN}">'
         f'<tspan class="blink">●</tspan> healthy</text>',
         f'<text x="16" y="62" font-size="17" font-weight="700" fill="{TEXT}">{e(p["repo"])}</text>']
    for n, line in enumerate(wrap(p["desc"], 46)):
        b.append(f'<text x="16" y="{86 + n * 17}" font-size="12.5" fill="{MUTED}">{e(line)}</text>')
    tx = 16
    for tag in p["tags"]:
        w = len(tag) * 7 + 14
        b.append(f'<rect x="{tx}" y="{H - 36}" width="{w}" height="20" rx="4" fill="{NODE}" stroke="{EDGE}"/>'
                 f'<text x="{tx + 7}" y="{H - 22}" font-family="{MONO}" font-size="11" fill="{BLUE}">{e(tag)}</text>')
        tx += w + 6
    # a short link with requests flowing to the right edge
    x1, x2, y = tx + 14, W - 22, H - 26
    if x2 - x1 > 40:
        d = f"M{x1} {y}L{x2} {y}"
        b.append(f'<path d="{d}" stroke="{EDGE}" stroke-width="2"/>'
                 f'<circle cx="{x1}" cy="{y}" r="4" fill="{NODE}" stroke="{BORDER}"/>'
                 f'<circle cx="{x2}" cy="{y}" r="4" fill="{NODE}" stroke="{BLUE}"/>'
                 + packet(d, BLUE, 1.6, idx * 0.3, 2.6) + packet(d, VIOLET, 1.6, idx * 0.3 + 0.8, 2.6))
    return svg(W, H, f"{p['repo']}: {p['desc']}", "".join(b), STYLE)


if __name__ == "__main__":
    write_all("live-traffic", header(), {p["slug"]: card(p, i) for i, p in enumerate(PROJECTS)},
              "⇄ Services", "↗ Traffic")

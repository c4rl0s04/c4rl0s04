#!/usr/bin/env python3
"""Mission Control theme: server racks with blinking LEDs and a telemetry panel.

Run: python3 scripts/build_svgs.py  (text lives in scripts/profile_content.py)
"""

from __future__ import annotations

import random

from profile_content import CITY, FOCUS, MONO, NAME, PROJECTS, ROLE, SANS, STACK, e, svg, wrap, write_all

BG, PANEL, LINE = "#0a0d12", "#0f141b", "#1f2937"
AMBER, GREEN, BLUE, TEXT, MUTED, DIM = "#f59e0b", "#22c55e", "#38bdf8", "#f3f4f6", "#9ca3af", "#6b7280"
LEDS = [GREEN, BLUE, AMBER, GREEN]

STYLE = (
    "@keyframes led{50%{opacity:.15}}"
    "@keyframes bar{from{transform:scaleY(.3)}}"
    "@keyframes scan{from{transform:translateY(0)}to{transform:translateY(200px)}}"
    ".led{animation:led 1s steps(1) infinite}"
    ".bar{transform-box:fill-box;transform-origin:bottom;animation:bar 2.4s ease-in-out infinite alternate}"
)


def rack(x: int, y: int, units: int, rnd: random.Random) -> str:
    out = [f'<rect x="{x}" y="{y}" width="114" height="{units * 19 + 18}" rx="6" fill="#11161e" stroke="{LINE}"/>']
    for u in range(units):
        uy = y + 10 + u * 19
        out.append(f'<rect x="{x + 8}" y="{uy}" width="98" height="14" rx="2" fill="#1a212c"/>')
        for n in range(4):
            out.append(
                f'<circle class="led" cx="{x + 18 + n * 9}" cy="{uy + 7}" r="2.2" fill="{LEDS[(u + n) % 4]}" '
                f'style="animation-delay:{rnd.random() * 2:.2f}s;animation-duration:{0.6 + rnd.random() * 1.6:.2f}s"/>'
            )
        out.append(f'<rect x="{x + 62}" y="{uy + 5}" width="36" height="4" rx="1" fill="#263040"/>')
    return "".join(out)


def header() -> str:
    rnd = random.Random(8)
    W, H = 840, 280
    b = [f'<rect width="{W}" height="{H}" fill="{BG}"/>', rack(28, 28, 11, rnd), rack(158, 28, 11, rnd)]
    b.append(f'<rect x="300" y="28" width="512" height="224" rx="10" fill="{PANEL}" stroke="{LINE}"/>')
    b.append(f'<text x="324" y="60" font-family="{MONO}" font-size="11" fill="{AMBER}" letter-spacing="2">MISSION CONTROL · MAD-01</text>')
    b.append(f'<text x="324" y="100" font-size="32" font-weight="700" fill="{TEXT}">{e(NAME)}</text>')
    b.append(f'<text x="324" y="124" font-family="{MONO}" font-size="12.5" fill="{MUTED}">{e(ROLE)} · {e(FOCUS)}</text>')
    for i in range(22):
        h = 20 + rnd.random() * 60
        b.append(f'<rect class="bar" x="{324 + i * 11}" y="{236 - h:.1f}" width="7" height="{h:.1f}" rx="1" '
                 f'fill="{AMBER if i % 5 == 4 else BLUE}" style="animation-delay:{-rnd.random() * 2.4:.2f}s"/>')
    stats = [("STATUS", "● NOMINAL", GREEN), ("BASE", CITY.upper(), TEXT), ("STACK", "py·ts·go", TEXT), ("FOCUS", "api·iam", TEXT)]
    for n, (k, v, col) in enumerate(stats):
        x, y = 596 + (n % 2) * 116, 170 + (n // 2) * 46
        b.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="10.5" fill="{DIM}">{k}</text>')
        b.append(f'<text x="{x}" y="{y + 20}" font-family="{MONO}" font-size="14" fill="{col}">{e(v)}</text>')
    return svg(W, H, f"{NAME}, {ROLE} in {CITY}", "".join(b), STYLE)


def card(p: dict, idx: int) -> str:
    rnd = random.Random(idx)
    W, H = 410, 176
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>',
         f'<rect x="12" y="12" width="40" height="{H - 24}" rx="4" fill="#11161e" stroke="{LINE}"/>']
    for n in range(8):
        b.append(f'<circle class="led" cx="32" cy="{28 + n * 17}" r="3" fill="{LEDS[(n + idx) % 4]}" '
                 f'style="animation-delay:{rnd.random() * 2:.2f}s;animation-duration:{0.7 + rnd.random() * 1.5:.2f}s"/>')
    x = 68
    b.append(f'<text x="{x}" y="34" font-family="{MONO}" font-size="10" fill="{AMBER}" letter-spacing="2">MODULE {idx + 1:02d}</text>')
    b.append(f'<text x="{W - 16}" y="34" text-anchor="end" font-family="{MONO}" font-size="10" fill="{GREEN}">● ONLINE</text>')
    b.append(f'<text x="{x}" y="60" font-size="17" font-weight="700" fill="{TEXT}">{e(p["repo"])}</text>')
    for n, line in enumerate(wrap(p["desc"], 44)):
        b.append(f'<text x="{x}" y="{84 + n * 17}" font-size="12.5" fill="{MUTED}">{e(line)}</text>')
    tx = x
    for tag in p["tags"]:
        w = len(tag) * 7 + 14
        b.append(f'<rect x="{tx}" y="{H - 38}" width="{w}" height="20" rx="3" fill="none" stroke="{LINE}"/>'
                 f'<text x="{tx + 7}" y="{H - 24}" font-family="{MONO}" font-size="11" fill="{BLUE}">{e(tag)}</text>')
        tx += w + 6
    return svg(W, H, f"{p['repo']}: {p['desc']}", "".join(b), STYLE)


if __name__ == "__main__":
    write_all("mission-control", header(), {p["slug"]: card(p, i) for i, p in enumerate(PROJECTS)},
              "▣ Modules", "▤ Telemetry")

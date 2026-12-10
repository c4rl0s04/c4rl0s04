#!/usr/bin/env python3
"""Mission Control theme: server racks with blinking LEDs and a telemetry panel.

Run: python3 scripts/build_svgs.py  (text lives in scripts/profile_content.py)
"""

from __future__ import annotations

import random

from profile_content import (CERTS, CITY, EXPLORING, FOCUS, MONO, NAME, PROJECTS, ROLE, STACK_GROUPS, USER, e, svg,
                             wrap, write_all)

BG, PANEL, LINE = "#0a0d12", "#0f141b", "#1f2937"
AMBER, GREEN, BLUE, TEXT, MUTED, DIM = "#f59e0b", "#22c55e", "#38bdf8", "#f3f4f6", "#9ca3af", "#6b7280"
LEDS = [GREEN, BLUE, AMBER, GREEN]

STYLE = (
    "@keyframes led{50%{opacity:.15}}"
    "@keyframes bar{from{transform:scaleY(.3)}}"
    "@keyframes sweep{from{transform:translateX(-60px)}to{transform:translateX(160px)}}"
    "@keyframes cur{50%{opacity:0}}"
    ".led{animation:led 1s steps(1) infinite}"
    ".bar{transform-box:fill-box;transform-origin:bottom;animation:bar 2.4s ease-in-out infinite alternate}"
    ".sweep{animation:sweep 2.2s ease-in-out infinite}"
    ".cur{animation:cur 1s steps(1) infinite}"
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
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="{BG}" stroke="{LINE}" stroke-width="2"/>',
         rack(28, 28, 11, rnd), rack(158, 28, 11, rnd)]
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


def panel(W: int, H: int, title: str, right: str = "", right_color: str = GREEN) -> list[str]:
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>',
         f'<path d="M1 40H{W - 1}" stroke="{LINE}"/>',
         f'<text x="24" y="26" font-family="{MONO}" font-size="11" fill="{AMBER}" letter-spacing="2">{e(title)}</text>']
    if right:
        b.append(f'<text x="{W - 24}" y="26" text-anchor="end" font-family="{MONO}" font-size="11" fill="{right_color}">'
                 f'<tspan class="led">●</tspan> {e(right)}</text>')
    return b


def inventory() -> str:
    rnd = random.Random(3)
    W, row_h = 840, 46
    H = 56 + len(STACK_GROUPS) * row_h + 10
    total = sum(len(items) for _, items in STACK_GROUPS)
    b = panel(W, H, f"SYSTEM INVENTORY · {total} COMPONENTS", "ALL SYSTEMS GO")
    for r, (group, items) in enumerate(STACK_GROUPS):
        y = 56 + r * row_h
        b.append(f'<rect x="20" y="{y}" width="150" height="32" rx="4" fill="#11161e" stroke="{LINE}"/>'
                 f'<text x="34" y="{y + 20}" font-family="{MONO}" font-size="11" fill="{MUTED}" letter-spacing="1.5">{e(group)}</text>')
        x = 184
        for n, item in enumerate(items):
            w = len(item) * 7.4 + 32
            b.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="32" rx="4" fill="#1a212c"/>'
                     f'<circle class="led" cx="{x + 13:.1f}" cy="{y + 16}" r="3" fill="{LEDS[(r + n) % 4]}" '
                     f'style="animation-delay:{rnd.random() * 2:.2f}s;animation-duration:{0.8 + rnd.random() * 1.8:.2f}s"/>'
                     f'<text x="{x + 24:.1f}" y="{y + 20}" font-family="{MONO}" font-size="12" fill="{TEXT}">{e(item)}</text>')
            x += w + 8
        if x > W - 16:
            raise ValueError(f"stack row {group!r} is too long; move an item to another row")
    return svg(W, H, "Tech stack: " + "; ".join(f"{g.lower()}: {', '.join(i)}" for g, i in STACK_GROUPS), "".join(b), STYLE)


def mission_log() -> str:
    W, row_h = 840, 36
    H = 56 + len(EXPLORING) * row_h + 40
    colors = {"ACTIVE": GREEN, "NEXT": AMBER, "DONE": BLUE}
    b = panel(W, H, "MISSION LOG · CURRENTLY EXPLORING", "REC", "#ef4444")
    for n, (status, topic, detail) in enumerate(EXPLORING):
        y = 58 + n * row_h
        col = colors.get(status, MUTED)
        b.append(f'<text x="24" y="{y + 16}" font-family="{MONO}" font-size="11" fill="{DIM}">T+{n + 1:02d}</text>'
                 f'<rect x="72" y="{y}" width="70" height="22" rx="3" fill="none" stroke="{col}"/>'
                 f'<text x="107" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="10.5" fill="{col}">{status}</text>'
                 f'<text x="158" y="{y + 16}" font-size="14" font-weight="700" fill="{TEXT}">{e(topic)}</text>'
                 f'<text x="{158 + len(topic) * 8.2 + 12:.0f}" y="{y + 16}" font-family="{MONO}" font-size="12" fill="{MUTED}">— {e(detail)}</text>')
        # progress track on the right: a moving segment while active, dashed when queued
        tx = W - 184
        if 158 + len(topic) * 8.2 + 12 + (len(detail) + 2) * 7.3 > tx - 12:
            raise ValueError(f"mission log entry {topic!r} is too long; shorten its detail")
        b.append(f'<clipPath id="tr{n}"><rect x="{tx}" y="{y + 8}" width="160" height="6" rx="3"/></clipPath>'
                 f'<rect x="{tx}" y="{y + 8}" width="160" height="6" rx="3" fill="#1a212c"/>')
        if status == "ACTIVE":
            b.append(f'<g clip-path="url(#tr{n})"><rect class="sweep" style="animation-delay:{n * 0.4:.1f}s" '
                     f'x="{tx}" y="{y + 8}" width="60" height="6" rx="3" fill="{col}"/></g>')
        elif status == "NEXT":
            b.append(f'<path d="M{tx + 4} {y + 11}h152" stroke="{col}" stroke-width="2" stroke-dasharray="4 6" opacity=".7"/>')
        else:
            b.append(f'<rect x="{tx}" y="{y + 8}" width="160" height="6" rx="3" fill="{col}"/>')
    y = 58 + len(EXPLORING) * row_h + 14
    b.append(f'<text x="24" y="{y}" font-family="{MONO}" font-size="12" fill="{GREEN}">&gt; awaiting next mission'
             f'<tspan class="cur" fill="{TEXT}"> █</tspan></text>')
    return svg(W, H, "Currently exploring: " + "; ".join(f"{t} ({d})" for _, t, d in EXPLORING), "".join(b), STYLE)


def clearance(issuer: str, name: str, idx: int) -> str:
    W, H = 410, 112
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>',
         f'<path d="M40 24l22 8v18c0 16-10 26-22 32-12-6-22-16-22-32V32z" fill="#11161e" stroke="{AMBER}" stroke-width="2"/>',
         f'<path d="M31 54l7 7 13-15" fill="none" stroke="{GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>',
         f'<text x="84" y="30" font-family="{MONO}" font-size="10" fill="{AMBER}" letter-spacing="2">CLEARANCE {idx + 1:02d} · {e(issuer.upper())}</text>']
    for n, line in enumerate(wrap(name, 36, 2)):
        b.append(f'<text x="84" y="{54 + n * 18}" font-size="14" font-weight="700" fill="{TEXT}">{e(line)}</text>')
    b.append(f'<text x="{W - 18}" y="{H - 16}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{GREEN}">'
             f'<tspan class="led">●</tspan> VERIFIED ↗</text>')
    return svg(W, H, f"{issuer} certification: {name}", "".join(b), STYLE)


if __name__ == "__main__":
    certs = {f"cert-{i + 1}": clearance(issuer, name, i) for i, (issuer, name, _) in enumerate(CERTS)}
    cert_links = " ".join(
        f'<a href="{url}"><img src="./assets/mission-control/cert-{i + 1}.svg" width="49%" alt="{e(issuer)}: {e(name)}"></a>'
        for i, (issuer, name, url) in enumerate(CERTS))
    write_all(
        "mission-control", header(), {p["slug"]: card(p, i) for i, p in enumerate(PROJECTS)},
        "▣ Modules", "▤ Telemetry",
        extra={"inventory": inventory(), "mission-log": mission_log(), **certs},
        sections=[("⚙ Inventory", '<img src="./assets/mission-control/inventory.svg" width="100%" alt="Tech stack: ' + e(", ".join(i for _, items in STACK_GROUPS for i in items)) + '">'),
                  ("◎ Mission log", '<img src="./assets/mission-control/mission-log.svg" width="100%" alt="Currently exploring: ' + e("; ".join(f"{t}, {d}" for _, t, d in EXPLORING)) + '">')],
        certs_section=("✦ Clearances", cert_links),
    )

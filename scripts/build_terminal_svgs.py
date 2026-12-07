#!/usr/bin/env python3
"""Generate the terminal-style SVGs used by the profile README.

Edit the CONTENT section below and run:

    python3 scripts/build_terminal_svgs.py

Every image is written twice, as `<name>-dark.svg` and `<name>-light.svg`,
into assets/terminal/. The README picks one with <picture> so the images
follow the viewer's GitHub theme.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(__file__).resolve().parent.parent / "assets" / "terminal"

# --------------------------------------------------------------------------
# CONTENT
# --------------------------------------------------------------------------

NAME = "Carlos Andrés Huete"
ROLE = "CS student · software developer · Madrid"
NOW = [
    "Building API platforms, web apps and tools for the terminal.",
    "Exploring enterprise API management: Apigee, Ping Identity, CyberArk PAM.",
]
STACK = [
    ("languages", ["python", "typescript", "go", "java", "c++", "bash"]),
    ("web & data", ["next.js", "react", "fastapi", "postgresql"]),
    ("infra", ["docker", "linux", "git", "envoy"]),
]

PROJECTS = [
    {
        "slug": "api-gateway",
        "name": "api-gateway-platform",
        "desc": "Apigee-inspired gateway with API key, OAuth, mTLS and "
        "rate-limit policies, plus an OIDC-protected control plane.",
        "tags": ["typescript", "next.js", "postgresql", "envoy"],
    },
    {
        "slug": "biwenger",
        "name": "biwenger-euroleague-stats",
        "desc": "Fantasy basketball analytics with live scoring, market "
        "intelligence and squad-management tools.",
        "tags": ["next.js", "react", "postgresql", "drizzle"],
    },
    {
        "slug": "ascii-motion",
        "name": "ascii-motion",
        "desc": "Real-time video playback as ASCII art in the terminal, with "
        "seeking, dithering and multiple render modes.",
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
# STYLE
# --------------------------------------------------------------------------

THEMES = {
    "dark": {
        "window": "#0d1117",
        "bar": "#161b22",
        "border": "#30363d",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "accent": "#3fb950",
        "tag_bg": "#122d1a",
    },
    "light": {
        "window": "#ffffff",
        "bar": "#f6f8fa",
        "border": "#d0d7de",
        "text": "#1f2328",
        "muted": "#59636e",
        "accent": "#1a7f37",
        "tag_bg": "#dafbe1",
    },
}

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
CHAR_W = 0.61  # approximate advance width of a monospace glyph, in em
DOTS = ("#ff5f57", "#febc2e", "#28c840")


def window(width: int, height: int, title: str, t: dict) -> str:
    """Window frame with a title bar; content is drawn on top of it."""
    dots = "".join(
        f'<circle cx="{20 + i * 18}" cy="17" r="5.5" fill="{c}"/>' for i, c in enumerate(DOTS)
    )
    return (
        f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" '
        f'fill="{t["window"]}" stroke="{t["border"]}"/>'
        f'<path d="M0.5 34V10.5a10 10 0 0 1 10-10h{width - 21}a10 10 0 0 1 10 10V34z" '
        f'fill="{t["bar"]}"/>'
        f'<line x1="0.5" y1="34" x2="{width - 0.5}" y2="34" stroke="{t["border"]}"/>'
        f"{dots}"
        f'<text x="{width / 2}" y="21.5" text-anchor="middle" font-size="12" '
        f'fill="{t["muted"]}">{escape(title)}</text>'
    )


def svg(width: int, height: int, label: str, body: str, style: str = "") -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}" '
        'xml:space="preserve" style="white-space:pre" '
        f'font-family="{MONO}">'
        f"<title>{escape(label)}</title>"
        f"{f'<style>{style}</style>' if style else ''}"
        f"{body}</svg>\n"
    )


def header(t: dict) -> str:
    width, x, size, lh = 840, 26, 15, 25
    lines: list[str] = []  # each entry is one <text> element (or empty for a gap)

    def prompt(cmd: str) -> str:
        return (
            f'<tspan fill="{t["accent"]}">➜</tspan>'
            f'<tspan fill="{t["muted"]}" dx="{size * CHAR_W}">~</tspan>'
            f'<tspan fill="{t["text"]}" dx="{size * CHAR_W}">{escape(cmd)}</tspan>'
        )

    lines.append(prompt("whoami"))
    lines.append(("big", NAME))
    lines.append(f'<tspan fill="{t["muted"]}">{escape(ROLE)}</tspan>')
    lines.append("")
    lines.append(prompt("cat now.txt"))
    lines += [f'<tspan fill="{t["text"]}">{escape(s)}</tspan>' for s in NOW]
    lines.append("")
    lines.append(prompt("ls stack/"))
    label_w = max(len(k) for k, _ in STACK) + 3
    for key, items in STACK:
        # Position every item explicitly: renderers may collapse repeated spaces.
        col, parts = label_w, [f'<tspan fill="{t["muted"]}">{escape(key)}</tspan>']
        for item in items:
            parts.append(
                f'<tspan x="{x + col * size * CHAR_W:.1f}" fill="{t["accent"]}">{escape(item)}</tspan>'
            )
            col += len(item) + 2
        lines.append("".join(parts))
    lines.append("")
    lines.append("cursor")

    out, y, step = [], 34 + 34, 0
    for line in lines:
        if line == "":
            y += lh * 0.55
            continue
        delay = f"animation-delay:{0.15 + step * 0.12:.2f}s"
        step += 1
        if isinstance(line, tuple):
            y += 8
            out.append(
                f'<text class="l" style="{delay}" x="{x}" y="{y:.1f}" font-size="28" '
                f'font-weight="700" fill="{t["text"]}">{escape(line[1])}</text>'
            )
            y += lh + 4
        elif line == "cursor":
            out.append(
                f'<g class="l" style="{delay}"><text x="{x}" y="{y:.1f}" font-size="{size}">'
                f'<tspan fill="{t["accent"]}">➜</tspan>'
                f'<tspan fill="{t["muted"]}" dx="{size * CHAR_W}">~</tspan></text>'
                f'<rect class="cursor" x="{x + 4 * size * CHAR_W:.1f}" y="{y - size + 2:.1f}" '
                f'width="{size * CHAR_W:.1f}" height="{size + 2}" fill="{t["accent"]}"/></g>'
            )
            y += lh
        else:
            out.append(
                f'<text class="l" style="{delay}" x="{x}" y="{y:.1f}" font-size="{size}">{line}</text>'
            )
            y += lh
    height = int(y + 4)
    style = (
        "@keyframes in{from{opacity:0;transform:translateY(4px)}}"
        "@keyframes blink{50%{opacity:0}}"
        ".l{animation:in .35s ease-out both}"
        ".cursor{animation:blink 1.1s step-end infinite}"
        "@media (prefers-reduced-motion:reduce){.l,.cursor{animation:none}}"
    )
    body = window(width, height, "carlos@madrid: ~", t) + "".join(out)
    return svg(width, height, f"{NAME} — {ROLE}", body, style)


def card(p: dict, t: dict) -> str:
    width, height, x = 410, 196, 22
    body = [window(width, height, f"~/{p['name']}", t)]
    y = 34 + 34
    body.append(
        f'<text x="{x}" y="{y}" font-size="17" font-weight="700">'
        f'<tspan fill="{t["accent"]}">❯</tspan>'
        f'<tspan fill="{t["text"]}" dx="{17 * CHAR_W:.1f}">{escape(p["name"])}</tspan></text>'
    )
    y += 30
    size = 13.5
    max_chars = int((width - 2 * x) / (size * CHAR_W))
    for line in textwrap.wrap(p["desc"], max_chars)[:3]:
        body.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{t["muted"]}">{escape(line)}</text>')
        y += 21
    tx, ty = x, height - 22
    for tag in p["tags"]:
        w = len(tag) * 12 * CHAR_W + 16
        body.append(
            f'<rect x="{tx}" y="{ty - 15}" width="{w:.1f}" height="21" rx="4" fill="{t["tag_bg"]}"/>'
            f'<text x="{tx + 8}" y="{ty}" font-size="12" fill="{t["accent"]}">{escape(tag)}</text>'
        )
        tx += w + 8
    return svg(width, height, f"{p['name']}: {p['desc']}", "".join(body))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, t in THEMES.items():
        (OUT / f"header-{theme}.svg").write_text(header(t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"{p['slug']}-{theme}.svg").write_text(card(p, t), encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} files to {OUT}")


if __name__ == "__main__":
    main()

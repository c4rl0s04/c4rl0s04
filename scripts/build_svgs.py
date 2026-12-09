#!/usr/bin/env python3
"""Aurora Grid theme: drifting colour blobs, a fading grid and light beams.

Run: python3 scripts/build_svgs.py  (text lives in scripts/profile_content.py)
"""

from __future__ import annotations

from profile_content import CITY, MONO, NAME, PROJECTS, ROLE, STACK, TAGLINE, e, svg, wrap, write_all

BG, TEXT, MUTED, FAINT = "#08080c", "#fafafa", "#a1a1aa", "#71717a"
VIOLET, SKY, PINK, EMERALD = "#7c3aed", "#0ea5e9", "#db2777", "#10b981"
CARD_COLORS = [(VIOLET, SKY), (SKY, EMERALD), (EMERALD, VIOLET), (PINK, VIOLET)]

STYLE = (
    "@keyframes d1{to{transform:translate(120px,30px)}}"
    "@keyframes d2{to{transform:translate(-140px,-20px)}}"
    "@keyframes bh{from{transform:translateX(-220px)}to{transform:translateX(900px)}}"
    "@keyframes bv{from{transform:translateY(-140px)}to{transform:translateY(320px)}}"
    ".b1{animation:d1 14s ease-in-out infinite alternate}"
    ".b2{animation:d2 18s ease-in-out infinite alternate}"
    ".b3{animation:d1 16s ease-in-out infinite alternate-reverse}"
    ".bh{animation:bh 5s ease-in-out infinite}"
    ".bv{animation:bv 6s 1.5s ease-in-out infinite}"
)


def defs(uid: str, w: int, h: int, blur: int) -> str:
    return (
        f'<filter id="bl{uid}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="{blur}"/></filter>'
        f'<pattern id="gr{uid}" width="32" height="32" patternUnits="userSpaceOnUse">'
        f'<path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity=".07"/></pattern>'
        f'<radialGradient id="fd{uid}" cx=".5" cy=".35" r=".75"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>'
        f'<mask id="mk{uid}"><rect width="{w}" height="{h}" fill="url(#fd{uid})"/></mask>'
        f'<linearGradient id="bm{uid}" x1="0" x2="1"><stop offset="0" stop-color="#c4b5fd" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#ede9fe"/><stop offset="1" stop-color="#c4b5fd" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="bmv{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ede9fe" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#ede9fe" stop-opacity=".8"/><stop offset="1" stop-color="#ede9fe" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="tx{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#a1a1aa"/></linearGradient>'
    )


def header() -> str:
    W, H = 840, 280
    b = [f"<defs>{defs('h', W, H, 42)}</defs>", f'<rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<g filter="url(#blh)" opacity=".75"><circle class="b1" cx="220" cy="60" r="110" fill="{VIOLET}"/>'
         f'<circle class="b2" cx="640" cy="80" r="120" fill="{SKY}"/><circle class="b3" cx="460" cy="270" r="100" fill="{PINK}"/></g>',
         f'<g mask="url(#mkh)"><rect width="{W}" height="{H}" fill="url(#grh)"/>'
         f'<rect class="bh" y="127" width="200" height="2" fill="url(#bmh)"/>'
         f'<rect class="bv" x="543" y="0" width="2" height="130" fill="url(#bmvh)"/></g>']
    badge = f"✦ based in {CITY}"
    bw = len(badge) * 6.6 + 28
    b.append(f'<rect x="{420 - bw / 2:.1f}" y="50" width="{bw:.1f}" height="26" rx="13" fill="#ffffff10" stroke="#ffffff26"/>'
             f'<text x="420" y="67" text-anchor="middle" font-size="12" fill="#d4d4d8">{e(badge)}</text>')
    b.append(f'<text x="420" y="136" text-anchor="middle" font-size="46" font-weight="700" letter-spacing="-1.3" fill="url(#txh)">{e(NAME)}</text>')
    b.append(f'<text x="420" y="170" text-anchor="middle" font-size="16.5" fill="{MUTED}">{e(TAGLINE)}</text>')
    b.append(f'<text x="420" y="218" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{FAINT}">{e(" · ".join(STACK))}</text>')
    return svg(W, H, f"{NAME}, {ROLE} in {CITY}", "".join(b), STYLE)


def card(p: dict, idx: int) -> str:
    W, H = 410, 176
    c1, c2 = CARD_COLORS[idx % len(CARD_COLORS)]
    uid = str(idx)
    b = [f"<defs>{defs(uid, W, H, 34)}"
         f'<linearGradient id="bd{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".28"/>'
         f'<stop offset=".5" stop-color="#ffffff" stop-opacity=".06"/><stop offset="1" stop-color="{c1}" stop-opacity=".5"/></linearGradient>'
         f'<clipPath id="cp{uid}"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath></defs>',
         f'<g clip-path="url(#cp{uid})"><rect width="{W}" height="{H}" fill="#0c0c12"/>'
         f'<g filter="url(#bl{uid})" opacity=".55"><circle class="b1" cx="{W - 60}" cy="10" r="70" fill="{c1}"/>'
         f'<circle class="b2" cx="{W - 10}" cy="{H}" r="50" fill="{c2}"/></g>'
         f'<g mask="url(#mk{uid})"><rect width="{W}" height="{H}" fill="url(#gr{uid})"/>'
         f'<rect class="bh" y="63" width="160" height="1.5" fill="url(#bm{uid})" style="animation-delay:{idx * 1.2:.1f}s"/></g></g>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="url(#bd{uid})" stroke-width="1.2"/>']
    b.append(f'<text x="24" y="44" font-size="17" font-weight="650" letter-spacing="-.2" fill="{TEXT}">{e(p["repo"])}</text>')
    b.append(f'<text x="{W - 24}" y="44" text-anchor="end" font-size="15" fill="{MUTED}">↗</text>')
    for n, line in enumerate(wrap(p["desc"], 44)):
        b.append(f'<text x="24" y="{84 + n * 18}" font-size="13" fill="{MUTED}">{e(line)}</text>')
    b.append(f'<text x="24" y="{H - 22}" font-family="{MONO}" font-size="11.5" fill="{FAINT}">{e(" · ".join(p["tags"]))}</text>')
    return svg(W, H, f"{p['repo']}: {p['desc']}", "".join(b), STYLE)


if __name__ == "__main__":
    write_all("aurora", header(), {p["slug"]: card(p, i) for i, p in enumerate(PROJECTS)}, "Projects", "Activity")

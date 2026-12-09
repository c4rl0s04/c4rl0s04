"""Shared content and helpers for the profile README generators.

Edit the text here; the theme script (scripts/build_svgs.py) draws it.
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
USER = "c4rl0s04"

NAME = "Carlos Andrés Huete"
ROLE = "software developer"
CITY = "Madrid"
FOCUS = "API platforms · IAM · terminal tools"
TAGLINE = "I build API platforms, identity tooling and fast terminal apps."
STACK = ["python", "typescript", "go", "envoy", "postgresql"]

PROJECTS = [
    {
        "slug": "api-gateway",
        "repo": "api-gateway-platform",
        "desc": "Apigee-style gateway: API keys, OAuth, mTLS, rate limits "
        "and an OIDC-protected control plane.",
        "tags": ["typescript", "next.js", "envoy"],
    },
    {
        "slug": "biwenger",
        "repo": "biwenger-euroleague-stats",
        "desc": "Fantasy basketball analytics with live scoring, market "
        "intelligence and squad-management tools.",
        "tags": ["next.js", "postgresql", "drizzle"],
    },
    {
        "slug": "ascii-motion",
        "repo": "ascii-motion",
        "desc": "Play any video as real-time ASCII art in your terminal, "
        "with seeking and dithering.",
        "tags": ["python", "opencv", "numpy"],
    },
    {
        "slug": "pomodoro",
        "repo": "pomodoro-cli",
        "desc": "Terminal focus timer with a retro 3D clock, work/break "
        "cycles, notifications and session stats.",
        "tags": ["go", "cobra", "viper"],
    },
]

STACK_GROUPS = [
    ("LANGUAGES", ["python", "typescript", "go", "java", "c++", "bash", "javascript"]),
    ("WEB & DATA", ["next.js", "react", "fastapi", "postgresql", "drizzle"]),
    ("INFRA & TOOLS", ["docker", "linux", "git", "envoy", "anaconda"]),
]

# (status, topic, detail) — status is ACTIVE, NEXT or DONE
EXPLORING = [
    ("ACTIVE", "Google Apigee", "enterprise API management"),
    ("ACTIVE", "Ping Identity", "IAM, SSO and federation"),
    ("ACTIVE", "CyberArk", "privileged access management (PAM)"),
    ("NEXT", "Gateway migrations", "legacy infra to modern API gateways"),
]

# (issuer, name, url)
CERTS = [
    (
        "Oracle",
        "Oracle Database 23ai SQL Associate",
        "https://catalog-education.oracle.com/pls/certview/sharebadge?id=742BD48671235356175C0E6DBE934D2368D25C0853BED7239CE57B9922B3E39F",
    ),
    (
        "Python Institute",
        "PCEP – Certified Entry-Level Python Programmer",
        "https://www.credly.com/badges/8379acb9-1f63-4041-8d49-7b4e8f3c67fa/public_url",
    ),
]

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
REDUCED_MOTION = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def e(text: str) -> str:
    return escape(text)


def wrap(text: str, chars: int, lines: int = 3) -> list[str]:
    out = textwrap.wrap(text, chars)
    if len(out) > lines:
        raise ValueError(f"'{text[:30]}…' needs {len(out)} lines at {chars} chars; shorten it")
    return out


def svg(width: int, height: int, label: str, body: str, style: str = "", font: str = SANS) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-label="{e(label)}" font-family="{font}">'
        f"<title>{e(label)}</title><style>{style}{REDUCED_MOTION}</style>{body}</svg>\n"
    )


def write_all(assets: str, header: str, cards: dict[str, str], projects_heading: str,
              activity_heading: str, extra: dict[str, str] | None = None,
              sections: list[tuple[str, str]] | None = None, certs_section: tuple[str, str] | None = None) -> None:
    """Write the SVGs to assets/<assets>/ and regenerate README.md.

    `sections` are (heading, markdown) blocks placed between the projects and the
    activity graph. `certs_section` replaces the plain certificate line at the end.
    """
    out = ROOT / "assets" / assets
    out.mkdir(parents=True, exist_ok=True)
    (out / "header.svg").write_text(header, encoding="utf-8")
    for slug, content in {**cards, **(extra or {})}.items():
        (out / f"{slug}.svg").write_text(content, encoding="utf-8")

    def card_link(p: dict) -> str:
        return (f'<a href="https://github.com/{USER}/{p["repo"]}"><img src="./assets/{assets}/{p["slug"]}.svg" '
                f'width="49%" alt="{e(p["repo"])}: {e(p["desc"])}"></a>')

    rows = [" ".join(card_link(p) for p in PROJECTS[i:i + 2]) for i in range(0, len(PROJECTS), 2)]
    certs = " · ".join(f'<a href="{url}">{e(name)}</a>' for _, name, url in CERTS)
    middle = "".join(f"### {h}\n\n{body}\n\n" for h, body in (sections or []))
    ending = (f"### {certs_section[0]}\n\n{certs_section[1]}\n\n" if certs_section
              else f"<sub>Certified · {certs}</sub><br>\n")
    readme = f"""<img src="./assets/{assets}/header.svg" width="100%" alt="{e(NAME)}, {e(ROLE)} in {e(CITY)}: {e(FOCUS)}.">

### {projects_heading}

{chr(10).join(rows)}

{middle}### {activity_heading}

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile-3d-contrib/profile-night-green.svg?v=2">
  <source media="(prefers-color-scheme: light)" srcset="./profile-3d-contrib/profile-green.svg?v=2">
  <img src="./profile-3d-contrib/profile-green.svg?v=2" alt="My GitHub contribution calendar as a green 3D landscape, with language and activity breakdowns" width="100%">
</picture>

{ending}<sub>3D graph regenerated daily with <a href="https://github.com/yoshi389111/github-profile-3d-contrib">github-profile-3d-contrib</a>.</sub>
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print(f"wrote README.md and {1 + len(cards) + len(extra or {})} SVGs to {out}")

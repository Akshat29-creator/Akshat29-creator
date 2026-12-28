"""Generate Real-Time Activity Command Console SVGs (Latest Commits & Recent Repos).

Reads REAL data strictly from data/github_live.json. Escapes all untrusted
commit messages, repo names, and descriptions safely for XML/SVG.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from iso import esc, fmt

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "github_live.json"
ASSETS_DIR = ROOT / "assets"

MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS_FONT = "'Space Grotesk','Inter','Segoe UI',system-ui,-apple-system,sans-serif"


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#040816",
            "bg1": "#081228",
            "card_bg": "#071024",
            "row_bg": "#0b1733",
            "border": "#214275",
            "cyan": "#00e5ff",
            "violet": "#a78bfa",
            "magenta": "#ff2e93",
            "amber": "#fbbf24",
            "green": "#4ade80",
            "text_main": "#f0f7ff",
            "text_sub": "#a8c4e8",
            "text_muted": "#6e8db8",
            "grain_op": "0.022",
        }
    return {
        "mode": "light",
        "bg0": "#f4f7fe",
        "bg1": "#e7eefb",
        "card_bg": "#ffffff",
        "row_bg": "#edf3fc",
        "border": "#9cb5dc",
        "cyan": "#0284c7",
        "violet": "#6d28d9",
        "magenta": "#db2777",
        "amber": "#d97706",
        "green": "#059669",
        "text_main": "#0f172a",
        "text_sub": "#2d3c52",
        "text_muted": "#4b5e78",
        "grain_op": "0.014",
    }


def _trunc(s: str, n: int) -> str:
    s = s.strip()
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def generate_svg(snap: dict[str, Any], mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    commits = snap["latest_commits"][:5]
    repos = snap["recent_repos"][:5]

    if mobile:
        width, height = 600, 524
        hx, hy, header_fs = 22, 32, 18.0
    else:
        width, height = 1200, 294
        hx, hy, header_fs = 28, 28, 15.5

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="actTitle actDesc">',
        f'<title id="actTitle">Real-Time GitHub Activity — {esc(mode.upper())} {"MOBILE" if mobile else "DESKTOP"}</title>',
        f'<desc id="actDesc">Latest public commits and recently updated repositories for {esc(snap["login"])}. Last refreshed {esc(snap["updated_utc"])}.</desc>',
        f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t['bg0']}"/><stop offset="100%" stop-color="{t['bg1']}"/></linearGradient>
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.0" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n" result="g"/><feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer></filter>
</defs>
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .sans {{ font-family: {SANS_FONT}; }}
  .live-dot {{ animation: lDot 2.1s ease-in-out infinite; }}
  @keyframes lDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.30; }} }}
  .border-scan {{ stroke-dasharray: 120 2600; animation: bScan 8.4s linear -2s infinite; }}
  @keyframes bScan {{ from {{ stroke-dashoffset: 2720; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }} }}
]]></style>""",
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["violet"]}" stroke-width="1.5" class="border-scan" opacity="0.78"/>',
        f'<circle cx="{hx + 4}" cy="{hy - 4}" r="3.4" fill="{t["cyan"]}" class="live-dot" filter="url(#glowS)"/>',
        f'<text x="{hx + 16}" y="{hy}" font-size="{fmt(header_fs)}" font-weight="700" letter-spacing="1.4" fill="{t["text_main"]}" class="mono">{"ACTIVITY STREAM" if mobile else "REAL-TIME ACTIVITY"}</text>',
        f'<text x="{width - hx}" y="{hy}" text-anchor="end" font-size="{"10.2" if mobile else "9.4"}" letter-spacing="1.0" fill="{t["text_muted"]}" class="mono">AUTO-SYNC 6H &#183; {esc(snap["updated_ist"])}</text>',
        f'<line x1="{hx}" y1="{hy + 12}" x2="{width - hx}" y2="{hy + 12}" stroke="{t["border"]}" stroke-width="0.8" opacity="0.85"/>',
    ]

    if not mobile:
        pw = 562.0
        # Left panel: Latest Commits
        parts.append(
            f'<rect x="28" y="56" width="{fmt(pw)}" height="214" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="42" y1="56" x2="{fmt(28 + pw - 14)}" y2="56" stroke="{t["cyan"]}" stroke-width="2.0"/>'
            f'<text x="44" y="78" font-size="10.0" font-weight="700" letter-spacing="1.3" fill="{t["cyan"]}" class="mono">LATEST COMMITS</text>'
        )
        for i, c in enumerate(commits):
            ry = 92 + i * 33
            parts.append(
                f'<rect x="42" y="{ry}" width="{fmt(pw - 28)}" height="26" rx="5" fill="{t["row_bg"]}" opacity="0.86"/>'
                f'<circle cx="54" cy="{ry + 13}" r="2.7" fill="{t["green"] if i == 0 else t["cyan"]}"{" class=\"live-dot\"" if i == 0 else ""}/>'
                f'<text x="65" y="{ry + 16.5}" font-size="9.2" fill="{t["violet"]}" class="mono">{esc(_trunc(c["oid"], 7))}</text>'
                f'<text x="122" y="{ry + 16.5}" font-size="9.6" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(_trunc(c["repo"], 18))}</text>'
                f'<text x="248" y="{ry + 16.5}" font-size="9.6" fill="{t["text_sub"]}" class="sans">{esc(_trunc(c["message"], 38))}</text>'
                f'<text x="{fmt(28 + pw - 22)}" y="{ry + 16.5}" text-anchor="end" font-size="8.8" fill="{t["text_muted"]}" class="mono">{esc(c["date"])}</text>'
            )

        # Right panel: Recently Updated Repositories
        rx = 610.0
        parts.append(
            f'<rect x="{fmt(rx)}" y="56" width="{fmt(pw)}" height="214" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="{fmt(rx + 14)}" y1="56" x2="{fmt(rx + pw - 14)}" y2="56" stroke="{t["magenta"]}" stroke-width="2.0"/>'
            f'<text x="{fmt(rx + 16)}" y="78" font-size="10.0" font-weight="700" letter-spacing="1.3" fill="{t["magenta"]}" class="mono">RECENTLY UPDATED REPOS</text>'
        )
        for i, r in enumerate(repos):
            ry = 92 + i * 33
            lcol = r["color"] or t["text_muted"]
            star_txt = f"&#9733; {r['stars']}" if r["stars"] > 0 else ""
            lang_txt = r["language"] or "—"
            parts.append(
                f'<rect x="{fmt(rx + 14)}" y="{ry}" width="{fmt(pw - 28)}" height="26" rx="5" fill="{t["row_bg"]}" opacity="0.86"/>'
                f'<circle cx="{fmt(rx + 28)}" cy="{ry + 13}" r="3.4" fill="{lcol}"/>'
                f'<text x="{fmt(rx + 40)}" y="{ry + 16.5}" font-size="10.0" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(_trunc(r["name"], 24))}</text>'
                f'<text x="{fmt(rx + 250)}" y="{ry + 16.5}" font-size="9.2" fill="{t["text_sub"]}" class="mono">{esc(lang_txt)}</text>'
                f'<text x="{fmt(rx + 365)}" y="{ry + 16.5}" font-size="9.2" fill="{t["amber"]}" class="mono">{star_txt}</text>'
                f'<text x="{fmt(rx + pw - 22)}" y="{ry + 16.5}" text-anchor="end" font-size="8.8" fill="{t["text_muted"]}" class="mono">{esc(r["pushed_at"])}</text>'
            )
    else:
        # Mobile stacked panels — clean 12-13px typography at 375px!
        pw = width - 44
        parts.append(
            f'<rect x="22" y="60" width="{pw}" height="218" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="34" y1="60" x2="{width - 34}" y2="60" stroke="{t["cyan"]}" stroke-width="2.0"/>'
            f'<text x="36" y="84" font-size="12.0" font-weight="700" letter-spacing="1.2" fill="{t["cyan"]}" class="mono">LATEST COMMITS</text>'
        )
        for i, c in enumerate(commits[:4]):
            ry = 96 + i * 42
            parts.append(
                f'<rect x="34" y="{ry}" width="{pw - 24}" height="34" rx="5" fill="{t["row_bg"]}" opacity="0.9"/>'
                f'<text x="44" y="{ry + 15}" font-size="11.2" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(_trunc(c["repo"], 22))}</text>'
                f'<text x="{width - 42}" y="{ry + 15}" text-anchor="end" font-size="10.2" fill="{t["text_muted"]}" class="mono">{esc(c["date"])}</text>'
                f'<text x="44" y="{ry + 28}" font-size="10.8" fill="{t["text_sub"]}" class="sans">{esc(_trunc(c["message"], 48))}</text>'
            )

        parts.append(
            f'<rect x="22" y="292" width="{pw}" height="212" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="34" y1="292" x2="{width - 34}" y2="292" stroke="{t["magenta"]}" stroke-width="2.0"/>'
            f'<text x="36" y="316" font-size="12.0" font-weight="700" letter-spacing="1.2" fill="{t["magenta"]}" class="mono">RECENTLY UPDATED REPOS</text>'
        )
        for i, r in enumerate(repos[:4]):
            ry = 328 + i * 40
            lcol = r["color"] or t["text_muted"]
            parts.append(
                f'<rect x="34" y="{ry}" width="{pw - 24}" height="32" rx="5" fill="{t["row_bg"]}" opacity="0.9"/>'
                f'<circle cx="48" cy="{ry + 16}" r="3.8" fill="{lcol}"/>'
                f'<text x="60" y="{ry + 20}" font-size="12.0" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(_trunc(r["name"], 22))}</text>'
                f'<text x="{width - 132}" y="{ry + 20}" text-anchor="end" font-size="10.8" fill="{t["text_sub"]}" class="mono">{esc(r["language"] or "—")}</text>'
                f'<text x="{width - 42}" y="{ry + 20}" text-anchor="end" font-size="10.2" fill="{t["text_muted"]}" class="mono">{esc(r["pushed_at"][5:])}</text>'
            )

    parts.append(f'<rect width="{width}" height="{height}" rx="12" filter="url(#grain)" pointer-events="none"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    snap = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, mode, mobile in [
        ("activity-dark.svg", "dark", False),
        ("activity-light.svg", "light", False),
        ("activity-mobile-dark.svg", "dark", True),
        ("activity-mobile-light.svg", "light", True),
    ]:
        svg = generate_svg(snap, mode, mobile)
        ET.fromstring(svg)
        out = ASSETS_DIR / filename
        out.write_text(svg, encoding="utf-8")
        kb = out.stat().st_size / 1024.0
        assert kb < 500.0, f"{filename} exceeds 500 KB ({kb:.1f} KB)"
        print(f"Generated {filename:30s}  {kb:5.1f} KB  (valid XML, <500 KB)")


if __name__ == "__main__":
    main()

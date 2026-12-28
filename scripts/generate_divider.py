"""Generate ultra-slim animated neon circuit divider SVGs (dark, light, mobile)."""

from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"


def make_divider(mode: str, mobile: bool) -> str:
    is_dark = mode == "dark"
    width = 600 if mobile else 1200
    height = 18
    mid = width * 0.5
    c = "#00e5ff" if is_dark else "#0284c7"
    v = "#a78bfa" if is_dark else "#6d28d9"
    m = "#ff2e93" if is_dark else "#db2777"
    rail = "#1c335c" if is_dark else "#b9cce8"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="presentation" aria-hidden="true">
<defs>
  <linearGradient id="divG" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{c}" stop-opacity="0"/>
    <stop offset="28%" stop-color="{c}"/>
    <stop offset="50%" stop-color="{v}"/>
    <stop offset="72%" stop-color="{m}"/>
    <stop offset="100%" stop-color="{m}" stop-opacity="0"/>
  </linearGradient>
</defs>
<style><![CDATA[
  .scan {{ stroke-dasharray: 90 460; animation: sc 4.8s linear infinite; }}
  @keyframes sc {{ from {{ stroke-dashoffset: 550; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .scan {{ animation: none; stroke-dasharray: none; opacity: 0.7; }} }}
]]></style>
<line x1="0" y1="9" x2="{width}" y2="9" stroke="{rail}" stroke-width="1"/>
<line x1="0" y1="9" x2="{width}" y2="9" stroke="url(#divG)" stroke-width="1.6" class="scan"/>
<polygon points="{mid:.1f},4 {mid + 6:.1f},9 {mid:.1f},14 {mid - 6:.1f},9" fill="{c}" opacity="0.92"/>
<circle cx="{mid - 28:.1f}" cy="9" r="1.8" fill="{v}" opacity="0.8"/>
<circle cx="{mid + 28:.1f}" cy="9" r="1.8" fill="{m}" opacity="0.8"/>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        for mobile in (False, True):
            name = f"divider-{'mobile-' if mobile else ''}{mode}.svg"
            svg = make_divider(mode, mobile)
            ET.fromstring(svg)
            (ASSETS_DIR / name).write_text(svg, encoding="utf-8")
            print(f"Generated {name:28s}  {(ASSETS_DIR / name).stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()

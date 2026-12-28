"""Generate Section 4: Living-Machine Achievements Vault (12s staggered loop).

Trophies descend inside glowing holographic light beams, land with elastic bounce,
and trigger a 6-particle burst. ALL text stays 100% static at opacity: 1.
Strictly factual from _private/ resumes.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from iso import (
    IsoCamera,
    esc,
    fmt,
    iso_ring_arc,
    mix_color,
    polyline_el,
    render_cylinder,
    render_prism,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS_FONT = "'Space Grotesk','Inter','Segoe UI',system-ui,-apple-system,sans-serif"

AWARDS: list[dict[str, Any]] = [
    {
        "id": "steam",
        "badge": "FIRST PLACE",
        "title": "STEAM Hackathon",
        "year": "2025",
        "sub": "Hackathon · 2025",
        "meta": "AWARD",
        "color_key": "amber",
        "icon": "trophy",
    },
    {
        "id": "regenhack",
        "badge": "MOST INNOVATIVE",
        "title": "ReGenHack'25",
        "year": "2025",
        "sub": "Most Innovative Project",
        "meta": "AWARD",
        "color_key": "cyan",
        "icon": "prism",
    },
    {
        "id": "wosc",
        "badge": "PRESENTED · GOA",
        "title": "WOSC 2026",
        "year": "2026",
        "sub": "Deep-Sea Rescue Sonar AI",
        "meta": "CONFERENCE",
        "color_key": "magenta",
        "icon": "beacon",
    },
]


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#040816",
            "bg1": "#081026",
            "card_bg": "#071024",
            "card_op": "0.86",
            "border": "#214275",
            "ped_top": "#172a54",
            "ped_left": "#101f42",
            "ped_right": "#070e22",
            "ped_edge": "#2d528f",
            "text_main": "#f0f7ff",
            "text_sub": "#a8c4e8",
            "text_muted": "#6e8db8",
            "grain_op": "0.024",
            "colors": {"amber": "#fbbf24", "cyan": "#00e5ff", "magenta": "#ff2e93", "violet": "#a78bfa"},
        }
    return {
        "mode": "light",
        "bg0": "#f4f7fe",
        "bg1": "#e7eefb",
        "card_bg": "#ffffff",
        "card_op": "0.90",
        "border": "#9cb5dc",
        "ped_top": "#eef4fd",
        "ped_left": "#c5d6f0",
        "ped_right": "#99afd4",
        "ped_edge": "#5a74a1",
        "text_main": "#0f172a",
        "text_sub": "#2d3c52",
        "text_muted": "#4b5e78",
        "grain_op": "0.015",
        "colors": {"amber": "#d97706", "cyan": "#0284c7", "magenta": "#db2777", "violet": "#6d28d9"},
    }


def render_pedestal(cx: float, cy: float, scale: float, award: dict[str, Any], accent: str, t: dict[str, Any], delay: float) -> str:
    cam = IsoCamera(origin_x=cx, origin_y=cy, scale=scale)
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=scale)
    is_dark = t["mode"] == "dark"
    p_base = cam.project(0, 0, 0.72)
    rx, ry = cam.ring_radii(1.18)

    out = [
        render_prism(cam, -1.25, 1.25, -1.25, 1.25, -0.1, 0.32, mix_color(t["ped_top"], accent, 0.14), t["ped_left"], t["ped_right"], edge_color=t["ped_edge"], edge_width=0.72, top_rim=accent, top_rim_opacity=0.82),
        render_cylinder(cam, 0, 0, 0.32, 0.72, 0.92, mix_color(t["ped_top"], accent, 0.25), t["ped_left"], t["ped_right"], stroke=accent),
        f'<ellipse cx="{fmt(p_base[0])}" cy="{fmt(p_base[1])}" rx="{fmt(rx * 0.78)}" ry="{fmt(ry * 0.78)}" fill="{accent}" opacity="{"0.28" if is_dark else "0.18"}"/>',
        f'<polygon points="{fmt(p_base[0] - rx * 0.65)},{fmt(p_base[1])} {fmt(p_base[0] + rx * 0.65)},{fmt(p_base[1])} {fmt(p_base[0] + rx * 1.02)},{fmt(p_base[1] - scale * 2.55)} {fmt(p_base[0] - rx * 1.02)},{fmt(p_base[1] - scale * 2.55)}" fill="url(#beam-{award["id"]})" class="beam-pulse" style="--d:{fmt(delay, 2)}s"/>',
        polyline_el(iso_ring_arc(cam, 0, 0, 1.35, 0.86, 135, 315, 22), accent, 1.0, opacity=0.45),
    ]

    # Burst particles erupting around pedestal ring when trophy lands
    bursts = []
    for k in range(6):
        ang = math.radians(k * 60 + 18)
        bx = math.cos(ang) * scale * 1.45
        by = math.sin(ang) * scale * 0.72 - scale * 0.55
        bcol = accent if k % 2 == 0 else "#ffffff"
        bursts.append(f'<circle cx="0" cy="0" r="2.2" fill="{bcol}" class="tr-burst" style="--tx:{fmt(bx)}px;--ty:{fmt(by)}px;--d:{fmt(delay, 2)}s"/>')
    out.append(f'<g transform="translate({fmt(p_base[0])},{fmt(p_base[1])})">{"".join(bursts)}</g>')

    # Landing flash shock ring right on the pedestal surface
    out.append(
        f'<g transform="translate({fmt(p_base[0])},{fmt(p_base[1])})">'
        f'<ellipse cx="0" cy="0" rx="{fmt(rx * 0.75)}" ry="{fmt(ry * 0.75)}" fill="none" stroke="{accent}" stroke-width="1.9" class="tr-ring" style="--d:{fmt(delay, 2)}s"/>'
        f"</g>"
    )

    # Trophy emblem built around local origin (0,0) = bottom-center of hover position
    mid = cam.project(0, 0, 1.95)
    icon = award["icon"]
    if icon == "trophy":
        emblem = (
            f'<polygon points="0,{fmt(-scale * 0.92)} {fmt(scale * 0.56)},{fmt(-scale * 0.16)} 0,{fmt(scale * 0.62)} {fmt(-scale * 0.56)},{fmt(-scale * 0.16)}" fill="{mix_color(accent, "#ffffff", 0.25 if is_dark else 0.55)}" fill-opacity="0.32" stroke="{accent}" stroke-width="1.5"/>'
            f'<line x1="{fmt(-scale * 0.56)}" y1="{fmt(-scale * 0.16)}" x2="{fmt(scale * 0.56)}" y2="{fmt(-scale * 0.16)}" stroke="{accent}" stroke-width="0.7" opacity="0.38"/>'
            f'<circle cx="0" cy="{fmt(-scale * 0.16)}" r="{fmt(scale * 0.30)}" fill="{t["card_bg"]}" fill-opacity="0.88" stroke="{accent}" stroke-width="0.9"/>'
            f'<text x="0" y="{fmt(scale * 0.04)}" text-anchor="middle" font-size="{fmt(scale * 0.54)}" font-weight="800" fill="{accent}" class="mono">1</text>'
        )
    elif icon == "prism":
        emblem = (
            render_prism(local, -0.46, 0.46, -0.46, 0.46, -0.57, 0.33, mix_color("#ffffff", accent, 0.35), mix_color(accent, t["ped_left"], 0.45), mix_color(accent, t["ped_right"], 0.60), edge_color=accent, edge_width=1.0, top_rim="#ffffff", top_rim_opacity=0.85, opacity=0.90)
            + f'<ellipse cx="0" cy="{fmt(scale * 0.05)}" rx="{fmt(scale * 0.88)}" ry="{fmt(scale * 0.30)}" fill="none" stroke="{accent}" stroke-width="1.2" opacity="0.88"/>'
            + f'<circle cx="{fmt(scale * 0.82)}" cy="{fmt(scale * 0.02)}" r="2.8" fill="{accent}" filter="url(#glowS)"/>'
        )
    else:
        r = scale * 0.62
        emblem = (
            f'<circle cx="0" cy="{fmt(-scale * 0.08)}" r="{fmt(r)}" fill="{accent}" fill-opacity="0.22" stroke="{accent}" stroke-width="1.45"/>'
            f'<ellipse cx="0" cy="{fmt(-scale * 0.08)}" rx="{fmt(r)}" ry="{fmt(r * 0.38)}" fill="none" stroke="{t["colors"]["cyan"]}" stroke-width="0.95" opacity="0.85"/>'
            f'<ellipse cx="0" cy="{fmt(-scale * 0.08)}" rx="{fmt(r * 0.44)}" ry="{fmt(r)}" fill="none" stroke="{accent}" stroke-width="0.85" opacity="0.72"/>'
            f'<circle cx="0" cy="{fmt(-scale * 0.08)}" r="3.4" fill="{accent}" filter="url(#glowS)"/>'
        )

    out.append(
        f'<g transform="translate({fmt(mid[0])},{fmt(mid[1])})">'
        f'<g class="tr-drop" style="--d:{fmt(delay, 2)}s">{emblem}</g>'
        f"</g>"
    )
    out.append(polyline_el(iso_ring_arc(cam, 0, 0, 1.35, 0.86, -45, 135, 22), accent, 1.25, opacity=0.88))
    return "".join(out)


def build_defs(t: dict[str, Any]) -> str:
    beams = [
        f'<linearGradient id="beam-{aw["id"]}" x1="0" y1="1" x2="0" y2="0">'
        f'<stop offset="0%" stop-color="{t["colors"][aw["color_key"]]}" stop-opacity="0.52"/>'
        f'<stop offset="65%" stop-color="{t["colors"][aw["color_key"]]}" stop-opacity="0.16"/>'
        f'<stop offset="100%" stop-color="{t["colors"][aw["color_key"]]}" stop-opacity="0"/>'
        f"</linearGradient>"
        for aw in AWARDS
    ]
    return f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t['bg0']}"/><stop offset="100%" stop-color="{t['bg1']}"/></linearGradient>
  {''.join(beams)}
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n" result="g"/><feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer></filter>
</defs>"""


def build_styles() -> str:
    return f"""
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .sans {{ font-family: {SANS_FONT}; }}

  /* Trophy descends inside light beam -> lands with overshoot bounce -> gentle hover (12s staggered!) */
  .tr-drop {{
    animation: trDrop 12s cubic-bezier(.22,.82,.32,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes trDrop {{
    0%, 76% {{ opacity: 1; transform: translateY(0px) scale(1, 1); }}
    30% {{ opacity: 1; transform: translateY(-4px) scale(1, 1); }}
    55% {{ opacity: 1; transform: translateY(1px) scale(1, 1); }}
    82% {{ opacity: 0; transform: translateY(-34px) scale(0.75, 0.75); }}
    85% {{ opacity: 0.9; transform: translateY(-32px) scale(0.85, 1.08); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    91% {{ opacity: 1; transform: translateY(4px) scale(1.14, 0.84); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    95% {{ opacity: 1; transform: translateY(-6px) scale(0.95, 1.06); }}
    98% {{ opacity: 1; transform: translateY(1px) scale(1.02, 0.98); }}
    100% {{ opacity: 1; transform: translateY(0px) scale(1, 1); }}
  }}
  .beam-pulse {{
    animation: bPulse 12s ease-out var(--d, 0s) infinite;
    opacity: 0.58;
  }}
  @keyframes bPulse {{
    0%, 80%, 100% {{ opacity: 0.56; }}
    91% {{ opacity: 0.92; }}
  }}
  .tr-burst {{
    animation: trBurst 12s cubic-bezier(.16,.88,.3,1) var(--d, 0s) infinite;
    opacity: 0;
  }}
  @keyframes trBurst {{
    0%, 90.5% {{ opacity: 0; transform: translate(0px, 0px) scale(0.4); }}
    92% {{ opacity: 1; transform: translate(calc(var(--tx) * 0.35), calc(var(--ty) * 0.35)) scale(1.2); }}
    99% {{ opacity: 0; transform: translate(var(--tx), var(--ty)) scale(0.2); }}
    100% {{ opacity: 0; transform: translate(0px, 0px) scale(0.2); }}
  }}
  .tr-ring {{
    animation: trRing 12s cubic-bezier(.16,.88,.3,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
    opacity: 0;
  }}
  @keyframes trRing {{
    0%, 90.5% {{ opacity: 0; transform: scale(0.45); }}
    91.5% {{ opacity: 0.95; transform: scale(0.65); }}
    99.5% {{ opacity: 0; transform: scale(1.9); }}
    100% {{ opacity: 0; transform: scale(1.9); }}
  }}

  .border-scan {{ stroke-dasharray: 96 1050; animation: bScan 6.5s linear var(--bd, 0s) infinite; }}
  @keyframes bScan {{ from {{ stroke-dashoffset: 1146; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }}
    .tr-drop {{ opacity: 1 !important; transform: none !important; }}
    .tr-burst, .tr-ring {{ opacity: 0 !important; }}
  }}
]]></style>"""


def generate_svg(mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    if mobile:
        width, height = 600, 488
        hx, hy, header_fs = 24, 34, 20.0
    else:
        width, height = 1200, 266
        hx, hy, header_fs = 28, 28, 15.5

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="achTitle achDesc">',
        f'<title id="achTitle">Achievements — {esc(mode.upper())} {"MOBILE" if mobile else "DESKTOP"}</title>',
        '<desc id="achDesc">Three holographic isometric pedestals: First Place at STEAM Hackathon 2025, Most Innovative Project at ReGenHack 25, and Deep-Sea Rescue presentation at World Ocean Science Congress (WOSC) 2026, Goa.</desc>',
        build_defs(t),
        build_styles(),
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>',
        f'<circle cx="{hx + 4}" cy="{hy - 4}" r="3.2" fill="{t["colors"]["amber"]}" filter="url(#glowS)"/>',
        f'<text x="{hx + 16}" y="{hy}" font-size="{fmt(header_fs)}" font-weight="700" letter-spacing="1.4" fill="{t["text_main"]}" class="mono">ACHIEVEMENTS</text>',
        f'<line x1="{hx}" y1="{hy + 12}" x2="{width - hx}" y2="{hy + 12}" stroke="{t["border"]}" stroke-width="0.8" opacity="0.85"/>',
    ]

    if not mobile:
        pad_x, gap, card_y, card_h = 28, 18, 58, 184
        card_w = (width - 2 * pad_x - 2 * gap) / 3.0
        for i, aw in enumerate(AWARDS):
            xl = pad_x + i * (card_w + gap)
            accent = t["colors"][aw["color_key"]]
            parts.append(
                f'<rect x="{fmt(xl)}" y="{card_y}" width="{fmt(card_w)}" height="{card_h}" rx="10" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<rect x="{fmt(xl)}" y="{card_y}" width="{fmt(card_w)}" height="{card_h}" rx="10" fill="none" stroke="{accent}" stroke-width="1.5" class="border-scan" style="--bd:{fmt(-i * 2.1, 1)}s" opacity="0.85"/>'
                f'<line x1="{fmt(xl + 14)}" y1="{card_y}" x2="{fmt(xl + card_w - 14)}" y2="{card_y}" stroke="{accent}" stroke-width="2"/>'
                + render_pedestal(xl + 74, card_y + 132, 22.0, aw, accent, t, -i * 4.0)
                + f'<text x="{fmt(xl + 146)}" y="{card_y + 52}" font-size="10" letter-spacing="1.6" fill="{accent}" class="mono">{esc(aw["badge"])}</text>'
                + f'<text x="{fmt(xl + 146)}" y="{card_y + 84}" font-size="22" font-weight="700" fill="{t["text_main"]}" class="sans">{esc(aw["title"])}</text>'
                + f'<text x="{fmt(xl + 146)}" y="{card_y + 110}" font-size="13.2" fill="{t["text_sub"]}" class="sans">{esc(aw["sub"])}</text>'
                + f'<text x="{fmt(xl + 146)}" y="{card_y + 138}" font-size="10.2" letter-spacing="1.2" fill="{t["text_muted"]}" class="mono">{esc(aw["meta"])}</text>'
            )
    else:
        pad_x, gap_y, card_h = 22, 14, 126
        card_w = width - 2 * pad_x
        for i, aw in enumerate(AWARDS):
            yt = 66 + i * (card_h + gap_y)
            accent = t["colors"][aw["color_key"]]
            parts.append(
                f'<rect x="{pad_x}" y="{yt}" width="{card_w}" height="{card_h}" rx="10" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["border"]}" stroke-width="1"/>'
                f'<line x1="{pad_x + 14}" y1="{yt}" x2="{pad_x + card_w - 14}" y2="{yt}" stroke="{accent}" stroke-width="2.2"/>'
                + render_pedestal(pad_x + 76, yt + 94, 18.2, aw, accent, t, -i * 4.0)
                + f'<text x="{pad_x + 154}" y="{yt + 38}" font-size="12.2" letter-spacing="1.4" fill="{accent}" class="mono">{esc(aw["badge"])}</text>'
                + f'<text x="{pad_x + 154}" y="{yt + 70}" font-size="24.5" font-weight="700" fill="{t["text_main"]}" class="sans">{esc(aw["title"])}</text>'
                + f'<text x="{pad_x + 154}" y="{yt + 98}" font-size="15.0" fill="{t["text_sub"]}" class="sans">{esc(aw["sub"])}</text>'
                + f'<text x="{pad_x + card_w - 20}" y="{yt + 38}" text-anchor="end" font-size="12.0" fill="{t["text_muted"]}" class="mono">{esc(aw["year"])}</text>'
            )

    parts.append(f'<rect width="{width}" height="{height}" rx="12" filter="url(#grain)" pointer-events="none"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, mode, mobile in [
        ("achievements-dark.svg", "dark", False),
        ("achievements-light.svg", "light", False),
        ("achievements-mobile-dark.svg", "dark", True),
        ("achievements-mobile-light.svg", "light", True),
    ]:
        svg = generate_svg(mode, mobile)
        ET.fromstring(svg)
        out = ASSETS_DIR / filename
        out.write_text(svg, encoding="utf-8")
        kb = out.stat().st_size / 1024.0
        assert kb < 500.0, f"{filename} exceeds 500 KB ({kb:.1f} KB)"
        print(f"Generated {filename:32s}  {kb:5.1f} KB  (valid XML, <500 KB)")


if __name__ == "__main__":
    main()

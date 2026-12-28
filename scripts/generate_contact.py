"""Generate Section 5: Living-Machine Transmission Satellite & Contact Badges.

Satellite unfolds its solar wings with elastic overshoot, then fires animated
signal waves & orbs toward the Email and LinkedIn badges (11.0s loop).
Strictly NO phone number anywhere. Text stays 100% static at opacity: 1.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from iso import IsoCamera, esc, fmt, line_el, mix_color, render_prism

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS_FONT = "'Space Grotesk','Inter','Segoe UI',system-ui,-apple-system,sans-serif"

EMAIL = "akshatawasthi207@gmail.com"
LINKEDIN_HANDLE = "in/akshat-awasthi-0774a0211"


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#040816",
            "bg1": "#081228",
            "border": "#224378",
            "cyan": "#00e5ff",
            "violet": "#a78bfa",
            "magenta": "#ff2e93",
            "bldg_top": "#1c3161",
            "bldg_left": "#132248",
            "bldg_right": "#0a1127",
            "bldg_edge": "#2f5696",
            "icon_bg": "#0b1836",
            "text_main": "#f0f7ff",
            "text_sub": "#a8c4e8",
            "text_muted": "#6e8db8",
            "grain_op": "0.022",
        }
    return {
        "mode": "light",
        "bg0": "#f8fbff",
        "bg1": "#e9f0fb",
        "border": "#9cb5dc",
        "cyan": "#0284c7",
        "violet": "#6d28d9",
        "magenta": "#db2777",
        "bldg_top": "#f8fbff",
        "bldg_left": "#c9d9f3",
        "bldg_right": "#92a9cf",
        "bldg_edge": "#5a74a1",
        "icon_bg": "#e4edf9",
        "text_main": "#0f172a",
        "text_sub": "#2d3c52",
        "text_muted": "#4b5e78",
        "grain_op": "0.015",
    }


def _styles() -> str:
    return f"""
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .sans {{ font-family: {SANS_FONT}; }}

  /* Satellite unfolds solar wings with elastic overshoot (11.0s cycle!) */
  .wing-l, .wing-r {{
    animation: wingUnfold 11s cubic-bezier(.18,.88,.32,1) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes wingUnfold {{
    0%, 72% {{ transform: scaleX(1) scaleY(1); }}
    80% {{ transform: scaleX(0.18) scaleY(0.88); animation-timing-function: ease-in; }}
    84% {{ transform: scaleX(0.18) scaleY(0.88); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    90% {{ transform: scaleX(1.10) scaleY(1.04); animation-timing-function: ease-in-out; }}
    94% {{ transform: scaleX(0.96) scaleY(0.99); }}
    98%, 100% {{ transform: scaleX(1) scaleY(1); }}
  }}
  .sat-bob {{ animation: sbob 5.5s cubic-bezier(.45,.05,.55,.95) infinite; }}
  @keyframes sbob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-2.5px); }} }}

  .dish-flash {{ animation: dishF 11s ease-out infinite; transform-origin: 0px 0px; }}
  @keyframes dishF {{
    0%, 24%, 44%, 64%, 100% {{ transform: scale(1); opacity: 0.9; }}
    10%, 30%, 50% {{ transform: scale(1.65); opacity: 1; }}
  }}

  .sig {{ animation: sigPulse 2.75s cubic-bezier(.16,.88,.3,1) var(--d, 0s) infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes sigPulse {{ 0% {{ opacity: 0.92; transform: scale(0.75); }} 100% {{ opacity: 0; transform: scale(1.42); }} }}

  /* Badge receives pulse flash along its top edge (text stays 100% solid & static!) */
  .edge-recv {{
    animation: edgeR 11s ease-out infinite;
    opacity: 0.65;
  }}
  @keyframes edgeR {{
    0%, 18%, 38%, 58%, 100% {{ opacity: 0.60; }}
    24%, 44%, 64% {{ opacity: 1; }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }}
    .wing-l, .wing-r {{ transform: none !important; }}
  }}
]]></style>"""


def generate_banner(mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    width = 600 if mobile else 1200
    height = 88 if mobile else 84
    cx = width * 0.5
    cy = height * 0.5
    sc = 12.5 if mobile else 13.5
    cam = IsoCamera(origin_x=cx, origin_y=cy + 4, scale=sc)
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=sc)

    # Wings hinged around local body edges so scaleX unfolds physically from the hub!
    hinge_l = cam.project(-0.68, 0.0, 0.08)
    hinge_r = cam.project(0.68, 0.0, 0.08)
    wing_l = render_prism(local, -1.9, 0.0, -0.55, 0.55, -0.05, 0.10, t["cyan"], t["bldg_left"], t["bldg_right"], edge_color=t["cyan"], edge_width=0.55, opacity=0.92)
    wing_r = render_prism(local, 0.0, 1.9, -0.55, 0.55, -0.05, 0.10, t["violet"], t["bldg_left"], t["bldg_right"], edge_color=t["violet"], edge_width=0.55, opacity=0.92)
    tip = cam.project(0, 0, 1.56)

    sat = (
        '<g class="sat-bob">'
        + f'<g transform="translate({fmt(hinge_l[0])},{fmt(hinge_l[1])})"><g class="wing-l">{wing_l}</g></g>'
        + f'<g transform="translate({fmt(hinge_r[0])},{fmt(hinge_r[1])})"><g class="wing-r">{wing_r}</g></g>'
        + render_prism(cam, -0.68, 0.68, -0.68, 0.68, -0.42, 0.62, mix_color(t["bldg_top"], t["cyan"], 0.25), t["bldg_left"], t["bldg_right"], edge_color=t["bldg_edge"], top_rim=t["cyan"], top_rim_opacity=0.9)
        + line_el(cam.project(0, 0, 0.62), cam.project(0, 0, 1.48), t["magenta"], 1.2)
        + f'<g transform="translate({fmt(tip[0])},{fmt(tip[1])})"><circle cx="0" cy="0" r="2.9" fill="{t["magenta"]}" filter="url(#glowS)" class="dish-flash"/></g>'
        + "</g>"
    )

    # Signal arcs radiating out + racing orbs traveling left (to Email) and right (to LinkedIn)
    waves = []
    for i in range(3):
        waves.append(
            f'<path d="M{fmt(cx - 56 - i * 11)},{fmt(cy - 10)} Q{fmt(cx - 64 - i * 12)},{fmt(cy)} {fmt(cx - 56 - i * 11)},{fmt(cy + 10)}" fill="none" stroke="{t["cyan"]}" stroke-width="1.25" class="sig" style="--d:{fmt(i * 0.45, 2)}s"/>'
            f'<path d="M{fmt(cx + 56 + i * 11)},{fmt(cy - 10)} Q{fmt(cx + 64 + i * 12)},{fmt(cy)} {fmt(cx + 56 + i * 11)},{fmt(cy + 10)}" fill="none" stroke="{t["magenta"]}" stroke-width="1.25" class="sig" style="--d:{fmt(i * 0.45, 2)}s"/>'
        )
    orb_l_path = f"M{fmt(tip[0])},{fmt(tip[1])} Q{fmt(cx - 120)},{fmt(cy - 6)} {fmt(cx * 0.45)},{height}"
    orb_r_path = f"M{fmt(tip[0])},{fmt(tip[1])} Q{fmt(cx + 120)},{fmt(cy - 6)} {fmt(width - cx * 0.45)},{height}"
    orbs = (
        f'<circle r="3.4" fill="{t["cyan"]}" filter="url(#glowS)"><animateMotion dur="2.75s" repeatCount="indefinite" path="{orb_l_path}"/></circle>'
        f'<circle r="3.4" fill="{t["magenta"]}" filter="url(#glowS)"><animateMotion dur="2.75s" repeatCount="indefinite" begin="-1.37s" path="{orb_r_path}"/></circle>'
    )

    hx = 24 if mobile else 28
    left_label = f'<text x="{hx}" y="{fmt(cy + 4)}" font-size="{"13.5" if mobile else "10.8"}" letter-spacing="1.8" fill="{t["text_main"]}" font-weight="700" class="mono">CONTACT</text>'
    right_label = f'<text x="{width - hx}" y="{fmt(cy + 4)}" text-anchor="end" font-size="{"12.0" if mobile else "10.2"}" letter-spacing="1.2" fill="{t["text_sub"]}" class="mono">{"OPEN TO WORK" if mobile else "BACKEND &#183; AI/ML &#183; DEVOPS"}</text>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="cTitle cDesc">
<title id="cTitle">Contact — Transmission Relay</title>
<desc id="cDesc">Isometric relay satellite unfolding its solar panels and beaming signals to email and LinkedIn links.</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t['bg0']}"/><stop offset="50%" stop-color="{t['bg1']}"/><stop offset="100%" stop-color="{t['bg0']}"/></linearGradient>
  <linearGradient id="lineG" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.15"/><stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.85"/><stop offset="100%" stop-color="{t['magenta']}" stop-opacity="0.15"/></linearGradient>
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.0" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n" result="g"/><feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer></filter>
</defs>
{_styles()}
<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>
<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t['border']}" stroke-width="1"/>
<line x1="20" y1="1.2" x2="{width - 20}" y2="1.2" stroke="url(#lineG)" stroke-width="1.8"/>
{left_label}
{''.join(waves)}
{orbs}
{sat}
{right_label}
<rect width="{width}" height="{height}" rx="12" filter="url(#grain)" pointer-events="none"/>
</svg>
"""


def generate_badge(kind: str, mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    is_email = kind == "email"
    accent = t["cyan"] if is_email else t["violet"]
    alt = t["magenta"] if is_email else t["cyan"]
    title = "EMAIL" if is_email else "LINKEDIN"
    sub_desktop = EMAIL if is_email else LINKEDIN_HANDLE
    sub_mobile = "Send Mail" if is_email else "Connect"

    if mobile:
        width, height, ix, iy, isz, tx, t_fs, s_fs, ty1, ty2, arrow_x = 290, 92, 16, 20, 52, 82, 18.0, 15.0, 43, 66, 268
    else:
        width, height, ix, iy, isz, tx, t_fs, s_fs, ty1, ty2, arrow_x = 588, 78, 18, 15, 48, 82, 11.2, 16.0, 31, 55, 558

    if is_email:
        ex, ey, ew, eh = ix + 11, iy + 14, isz - 22, isz - 28
        icon_svg = (
            f'<rect x="{fmt(ex)}" y="{fmt(ey)}" width="{fmt(ew)}" height="{fmt(eh)}" rx="3.5" fill="none" stroke="{accent}" stroke-width="2.1"/>'
            f'<polyline points="{fmt(ex)},{fmt(ey + 2)} {fmt(ex + ew * 0.5)},{fmt(ey + eh * 0.58)} {fmt(ex + ew)},{fmt(ey + 2)}" fill="none" stroke="{accent}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
    else:
        icon_svg = f'<text x="{fmt(ix + isz * 0.5)}" y="{fmt(iy + isz * 0.65)}" text-anchor="middle" font-size="{fmt(isz * 0.52)}" font-weight="800" fill="{accent}" class="sans">in</text>'

    sub_text = sub_mobile if mobile else sub_desktop
    desc = f"Email Akshat Awasthi at {EMAIL}" if is_email else f"Open Akshat Awasthi LinkedIn profile ({LINKEDIN_HANDLE})"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="bTitle bDesc">
<title id="bTitle">{esc(title)} — {esc(sub_desktop)}</title>
<desc id="bDesc">{esc(desc)}</desc>
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t['bg0']}"/><stop offset="100%" stop-color="{t['bg1']}"/></linearGradient>
  <linearGradient id="topB" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="{accent}"/><stop offset="60%" stop-color="{alt}" stop-opacity="0.5"/><stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/></linearGradient>
</defs>
{_styles()}
<rect width="{width}" height="{height}" rx="11" fill="url(#bg)"/>
<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="10.5" fill="none" stroke="{t['border']}" stroke-width="1"/>
<line x1="16" y1="1.5" x2="{width - 36}" y2="1.5" stroke="url(#topB)" stroke-width="2.4" class="edge-recv"/>
<rect x="{ix}" y="{iy}" width="{isz}" height="{isz}" rx="9" fill="{t['icon_bg']}" stroke="{accent}" stroke-width="1.2"/>
{icon_svg}
<text x="{tx}" y="{ty1}" font-size="{fmt(t_fs)}" font-weight="700" letter-spacing="1.6" fill="{accent}" class="mono">{esc(title)}</text>
<text x="{tx}" y="{ty2}" font-size="{fmt(s_fs)}" font-weight="600" fill="{t['text_main']}" class="mono">{esc(sub_text)}</text>
<text x="{arrow_x}" y="{fmt(height * 0.5 + 6)}" text-anchor="end" font-size="{"19" if mobile else "18"}" fill="{accent}" class="mono">&#8599;</text>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        for mobile in (False, True):
            suf = f"{'mobile-' if mobile else ''}{mode}"
            for name, svg in [
                (f"contact-banner-{suf}.svg", generate_banner(mode, mobile)),
                (f"contact-email-{suf}.svg", generate_badge("email", mode, mobile)),
                (f"contact-linkedin-{suf}.svg", generate_badge("linkedin", mode, mobile)),
            ]:
                ET.fromstring(svg)
                out = ASSETS_DIR / name
                out.write_text(svg, encoding="utf-8")
                kb = out.stat().st_size / 1024.0
                assert kb < 500.0, f"{name} exceeds 500 KB ({kb:.1f} KB)"
                print(f"Generated {name:36s}  {kb:5.1f} KB  (valid XML, <500 KB)")


if __name__ == "__main__":
    main()

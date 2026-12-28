"""Generate Contact Section: Unfolding Relay Satellite + 3 Clickable Badges.

Includes ONLY verified contact details from Akshat's existing README/resumes:
  - GitHub:   https://github.com/Akshat29-creator
  - Email:    mailto:akshatawasthi207@gmail.com
  - LinkedIn: https://www.linkedin.com/in/akshat-awasthi-0774a0211

Strictly NO phone number anywhere.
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

GITHUB_HANDLE = "@Akshat29-creator"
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
  @keyframes dishF {{ 0%, 24%, 44%, 64%, 100% {{ transform: scale(1); opacity: 0.9; }} 10%, 30%, 50% {{ transform: scale(1.65); opacity: 1; }} }}
  .sig {{ animation: sigPulse 2.75s cubic-bezier(.16,.88,.3,1) var(--d, 0s) infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes sigPulse {{ 0% {{ opacity: 0.92; transform: scale(0.75); }} 100% {{ opacity: 0; transform: scale(1.42); }} }}
  .edge-recv {{ animation: edgeR 11s ease-out var(--d, 0s) infinite; opacity: 0.65; }}
  @keyframes edgeR {{ 0%, 18%, 38%, 58%, 100% {{ opacity: 0.60; }} 24%, 44%, 64% {{ opacity: 1; }} }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }}
    .wing-l, .wing-r {{ transform: none !important; }}
  }}
]]></style>"""


def generate_banner(mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    width = 600 if mobile else 1200
    height = 88 if mobile else 84
    cx, cy = width * 0.5, height * 0.5
    sc = 12.5 if mobile else 13.5
    cam = IsoCamera(origin_x=cx, origin_y=cy + 4, scale=sc)
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=sc)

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

    waves = [
        f'<path d="M{fmt(cx - 56 - i * 11)},{fmt(cy - 10)} Q{fmt(cx - 64 - i * 12)},{fmt(cy)} {fmt(cx - 56 - i * 11)},{fmt(cy + 10)}" fill="none" stroke="{t["cyan"]}" stroke-width="1.25" class="sig" style="--d:{fmt(i * 0.45, 2)}s"/>'
        f'<path d="M{fmt(cx + 56 + i * 11)},{fmt(cy - 10)} Q{fmt(cx + 64 + i * 12)},{fmt(cy)} {fmt(cx + 56 + i * 11)},{fmt(cy + 10)}" fill="none" stroke="{t["magenta"]}" stroke-width="1.25" class="sig" style="--d:{fmt(i * 0.45, 2)}s"/>'
        for i in range(3)
    ]
    # 3 orbs firing straight toward GitHub (left), Email (center), LinkedIn (right)
    orb_l = f"M{fmt(tip[0])},{fmt(tip[1])} Q{fmt(cx - 180)},{fmt(cy - 8)} {fmt(width * 0.17)},{height}"
    orb_c = f"M{fmt(tip[0])},{fmt(tip[1])} L{fmt(cx)},{height}"
    orb_r = f"M{fmt(tip[0])},{fmt(tip[1])} Q{fmt(cx + 180)},{fmt(cy - 8)} {fmt(width * 0.83)},{height}"
    orbs = (
        f'<circle r="3.4" fill="{t["magenta"]}" filter="url(#glowS)"><animateMotion dur="2.75s" repeatCount="indefinite" path="{orb_l}"/></circle>'
        f'<circle r="3.4" fill="{t["cyan"]}" filter="url(#glowS)"><animateMotion dur="2.75s" repeatCount="indefinite" begin="-0.9s" path="{orb_c}"/></circle>'
        f'<circle r="3.4" fill="{t["violet"]}" filter="url(#glowS)"><animateMotion dur="2.75s" repeatCount="indefinite" begin="-1.8s" path="{orb_r}"/></circle>'
    )

    hx = 24 if mobile else 28
    left_label = f'<text x="{hx}" y="{fmt(cy + 4)}" font-size="{"13.5" if mobile else "10.8"}" letter-spacing="1.8" fill="{t["text_main"]}" font-weight="700" class="mono">CONTACT</text>'
    right_label = f'<text x="{width - hx}" y="{fmt(cy + 4)}" text-anchor="end" font-size="{"12.0" if mobile else "10.2"}" letter-spacing="1.2" fill="{t["text_sub"]}" class="mono">{"TRANSMISSION" if mobile else "BACKEND &#183; AI/ML &#183; DEVOPS"}</text>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="cTitle cDesc">
<title id="cTitle">Contact — Transmission Relay</title>
<desc id="cDesc">Isometric relay satellite unfolding its solar panels and beaming signals to GitHub, email, and LinkedIn links.</desc>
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
    if kind == "github":
        accent, alt, title, sub_desktop, sub_mobile, delay = t["magenta"], t["cyan"], "GITHUB", GITHUB_HANDLE, "Profile", "0s"
        desc = f"Open Akshat Awasthi GitHub profile ({GITHUB_HANDLE})"
    elif kind == "email":
        accent, alt, title, sub_desktop, sub_mobile, delay = t["cyan"], t["magenta"], "EMAIL", EMAIL, "Mail", "-0.9s"
        desc = f"Email Akshat Awasthi at {EMAIL}"
    else:
        accent, alt, title, sub_desktop, sub_mobile, delay = t["violet"], t["cyan"], "LINKEDIN", LINKEDIN_HANDLE, "Connect", "-1.8s"
        desc = f"Open Akshat Awasthi LinkedIn profile ({LINKEDIN_HANDLE})"

    if mobile:
        width, height, ix, iy, isz, tx, t_fs, s_fs, ty1, ty2, arrow_x = 194, 86, 11, 21, 44, 64, 15.0, 12.6, 40, 60, 182
    else:
        width, height, ix, iy, isz, tx, t_fs, s_fs, ty1, ty2, arrow_x = 388, 76, 16, 15, 46, 76, 10.6, 13.0, 31, 53, 366

    if kind == "email":
        ex, ey, ew, eh = ix + 10, iy + 13, isz - 20, isz - 26
        icon_svg = (
            f'<rect x="{fmt(ex)}" y="{fmt(ey)}" width="{fmt(ew)}" height="{fmt(eh)}" rx="3" fill="none" stroke="{accent}" stroke-width="2.0"/>'
            f'<polyline points="{fmt(ex)},{fmt(ey + 2)} {fmt(ex + ew * 0.5)},{fmt(ey + eh * 0.58)} {fmt(ex + ew)},{fmt(ey + 2)}" fill="none" stroke="{accent}" stroke-width="1.9" stroke-linejoin="round"/>'
        )
    elif kind == "linkedin":
        icon_svg = f'<text x="{fmt(ix + isz * 0.5)}" y="{fmt(iy + isz * 0.65)}" text-anchor="middle" font-size="{fmt(isz * 0.52)}" font-weight="800" fill="{accent}" class="sans">in</text>'
    else:
        # Recognizable GitHub Octocat mark silhouette (scaled from 24x24 viewport)
        pad = 9.0
        sc_g = (isz - pad * 2.0) / 24.0
        gh_d = (
            "M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.55 "
            "0-.27-.01-1.17-.02-2.12-3.2.69-3.88-1.36-3.88-1.36-.52-1.33-1.28-1.69-1.28-1.69 "
            "-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.71 1.26 3.37.96 "
            ".1-.75.4-1.26.73-1.55-2.55-.29-5.24-1.28-5.24-5.68 0-1.26.45-2.28 1.18-3.09 "
            "-.12-.29-.51-1.46.11-3.04 0 0 .97-.31 3.17 1.18a11 11 0 0 1 5.76 0c2.2-1.49 "
            "3.17-1.18 3.17-1.18.62 1.58.23 2.75.11 3.04.74.81 1.18 1.83 1.18 3.09 0 4.41 "
            "-2.69 5.39-5.25 5.67.41.36.78 1.06.78 2.13 0 1.54-.01 2.78-.01 3.16 0 .31.21.67.8.55 "
            "C20.21 21.39 23.5 17.08 23.5 12 23.5 5.65 18.35.5 12 .5Z"
        )
        icon_svg = f'<g transform="translate({fmt(ix + pad)},{fmt(iy + pad)}) scale({fmt(sc_g, 4)})"><path d="{gh_d}" fill="{accent}"/></g>'

    sub_text = sub_mobile if mobile else sub_desktop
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
<line x1="14" y1="1.5" x2="{width - 24}" y2="1.5" stroke="url(#topB)" stroke-width="2.4" class="edge-recv" style="--d:{delay}"/>
<rect x="{ix}" y="{iy}" width="{isz}" height="{isz}" rx="9" fill="{t['icon_bg']}" stroke="{accent}" stroke-width="1.2"/>
{icon_svg}
<text x="{tx}" y="{ty1}" font-size="{fmt(t_fs)}" font-weight="700" letter-spacing="1.4" fill="{accent}" class="mono">{esc(title)}</text>
<text x="{tx}" y="{ty2}" font-size="{fmt(s_fs)}" font-weight="600" fill="{t['text_main']}" class="mono">{esc(sub_text)}</text>
<text x="{arrow_x}" y="{fmt(height * 0.5 + 6)}" text-anchor="end" font-size="{"16" if mobile else "17"}" fill="{accent}" class="mono">&#8599;</text>
</svg>
"""


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        for mobile in (False, True):
            suf = f"{'mobile-' if mobile else ''}{mode}"
            for name, svg in [
                (f"contact-banner-{suf}.svg", generate_banner(mode, mobile)),
                (f"contact-github-{suf}.svg", generate_badge("github", mode, mobile)),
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

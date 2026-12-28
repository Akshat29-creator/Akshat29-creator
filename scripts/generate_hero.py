"""Generate "THE AKSHAT ENGINE" Living-Machine Hero SVGs (desktop + mobile, dark + light).

Motion design (12.0s staggered CSS/SMIL loop):
  - Cargo drones swoop in, anticipate, drop prefabricated floors that land with
    squash, bounce overshoot, and an expanding isometric shockwave ring.
  - Light pulses travel continuously from the Core Reactor to all 4 districts.
  - Diagonal meteors streak across 3-layer parallax stars behind the city.
  - ALL text stays 100% stationary at opacity:1 on every frame (zero fades/moves).
  - Every frame including t=0 looks complete (staggered towers + permanent districts).
  - Only transform & opacity animate (zero animated blur filters).
"""

from __future__ import annotations

import math
import random
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from glyphs import layout_word_strokes, sample_particles, segments_to_path_d
from iso import (
    IsoCamera,
    esc,
    fmt,
    iso_ring_arc,
    line_el,
    mix_color,
    poly_el,
    polyline_el,
    pts_str,
    render_cylinder,
    render_data_stream,
    render_prism,
    render_windows,
    svg_path_from_points,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

ISLAND_HALF = 6.5
MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS_FONT = "'Space Grotesk','Inter','Segoe UI',system-ui,-apple-system,sans-serif"


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#02040c",
            "bg1": "#060b1c",
            "bg2": "#0a1026",
            "nebula_cyan": "#00e5ff",
            "nebula_violet": "#7c3aed",
            "nebula_magenta": "#ff2e93",
            "cyan": "#00e5ff",
            "cyan_soft": "#67e8f9",
            "violet": "#8b5cf6",
            "violet_soft": "#c4b5fd",
            "magenta": "#f43f8e",
            "magenta_bright": "#ff2e93",
            "amber": "#fbbf24",
            "star": "#e2f1ff",
            "star_tint": "#99f6ff",
            "deck_top": "#0d1630",
            "deck_top_hi": "#142249",
            "deck_edge": "#21386b",
            "grid_line": "#1c335c",
            "grid_major": "#2d609a",
            "skirt_left": "#121f42",
            "skirt_right": "#080f24",
            "hull_left": "#0d1634",
            "hull_mid_left": "#091029",
            "hull_right": "#050919",
            "hull_seam": "#00e5ff",
            "hull_edge": "#234073",
            "bldg_top": "#1d305e",
            "bldg_left": "#132248",
            "bldg_right": "#091026",
            "bldg_edge": "#2c4b85",
            "win_dim": "#101b36",
            "glass_bg": "#070f24",
            "glass_bg_op": "0.86",
            "glass_stroke": "#2b5594",
            "label_bg": "#071026",
            "text_main": "#ecf5ff",
            "text_sub": "#a3c0e6",
            "text_muted": "#7292bd",
            "terminal_cmd": "#00e5ff",
            "terminal_ok": "#4ade80",
            "grain_op": "0.028",
        }
    return {
        "mode": "light",
        "bg0": "#f3f7fe",
        "bg1": "#e4edf9",
        "bg2": "#ede9fb",
        "nebula_cyan": "#0284c7",
        "nebula_violet": "#7c3aed",
        "nebula_magenta": "#db2777",
        "cyan": "#0284c7",
        "cyan_soft": "#0ea5e9",
        "violet": "#6d28d9",
        "violet_soft": "#8b5cf6",
        "magenta": "#db2777",
        "magenta_bright": "#ec4899",
        "amber": "#d97706",
        "star": "#475569",
        "star_tint": "#0284c7",
        "deck_top": "#e7effb",
        "deck_top_hi": "#f7faff",
        "deck_edge": "#859ec7",
        "grid_line": "#c0d0e9",
        "grid_major": "#6c92c9",
        "skirt_left": "#b0c3e4",
        "skirt_right": "#859cc4",
        "hull_left": "#96add4",
        "hull_mid_left": "#7e96c2",
        "hull_right": "#627aa8",
        "hull_seam": "#0284c7",
        "hull_edge": "#516b98",
        "bldg_top": "#f8fbff",
        "bldg_left": "#c9d9f3",
        "bldg_right": "#92a9cf",
        "bldg_edge": "#58709e",
        "win_dim": "#aec2e0",
        "glass_bg": "#ffffff",
        "glass_bg_op": "0.88",
        "glass_stroke": "#8aa6d4",
        "label_bg": "#ffffff",
        "text_main": "#0f172a",
        "text_sub": "#2d3c52",
        "text_muted": "#4b5e78",
        "terminal_cmd": "#0369a1",
        "terminal_ok": "#047857",
        "grain_op": "0.016",
    }


def build_defs(cam: IsoCamera, t: dict[str, Any]) -> str:
    is_dark = t["mode"] == "dark"
    H = ISLAND_HALF
    return f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['bg0']}"/>
    <stop offset="52%" stop-color="{t['bg1']}"/>
    <stop offset="100%" stop-color="{t['bg2']}"/>
  </linearGradient>
  <radialGradient id="nebulaA" cx="24%" cy="22%" r="48%">
    <stop offset="0%" stop-color="{t['nebula_cyan']}" stop-opacity="{'0.18' if is_dark else '0.13'}"/>
    <stop offset="55%" stop-color="{t['nebula_violet']}" stop-opacity="{'0.09' if is_dark else '0.07'}"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="nebulaB" cx="78%" cy="68%" r="48%">
    <stop offset="0%" stop-color="{t['nebula_magenta']}" stop-opacity="{'0.17' if is_dark else '0.10'}"/>
    <stop offset="50%" stop-color="{t['nebula_violet']}" stop-opacity="{'0.10' if is_dark else '0.06'}"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="coreHalo" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{'0.62' if is_dark else '0.28'}"/>
    <stop offset="38%" stop-color="{t['violet']}" stop-opacity="{'0.26' if is_dark else '0.12'}"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="beamGrad" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{'0.44' if is_dark else '0.24'}"/>
    <stop offset="48%" stop-color="{t['violet']}" stop-opacity="{'0.16' if is_dark else '0.09'}"/>
    <stop offset="100%" stop-color="{t['magenta']}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="spireCore" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="{t['violet']}"/>
    <stop offset="50%" stop-color="{t['cyan']}"/>
    <stop offset="100%" stop-color="#ffffff"/>
  </linearGradient>
  <linearGradient id="thrusterGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{'0.85' if is_dark else '0.52'}"/>
    <stop offset="42%" stop-color="{t['violet']}" stop-opacity="{'0.42' if is_dark else '0.26'}"/>
    <stop offset="100%" stop-color="{t['magenta']}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="tetherGrad" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.82"/>
    <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0.08"/>
  </linearGradient>
  <linearGradient id="meteorC" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0"/>
    <stop offset="82%" stop-color="{t['cyan_soft']}" stop-opacity="0.85"/>
    <stop offset="100%" stop-color="#ffffff"/>
  </linearGradient>
  <linearGradient id="meteorM" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['magenta_bright']}" stop-opacity="0"/>
    <stop offset="82%" stop-color="{t['magenta_bright']}" stop-opacity="0.85"/>
    <stop offset="100%" stop-color="#ffffff"/>
  </linearGradient>
  <linearGradient id="nameGrad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{t['cyan']}"/>
    <stop offset="52%" stop-color="{t['violet_soft'] if is_dark else t['violet']}"/>
    <stop offset="100%" stop-color="{t['magenta_bright']}"/>
  </linearGradient>
  <linearGradient id="deckGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['deck_top_hi']}"/>
    <stop offset="100%" stop-color="{t['deck_top']}"/>
  </linearGradient>
  <linearGradient id="hullL" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['hull_left']}"/>
    <stop offset="100%" stop-color="{t['hull_mid_left']}"/>
  </linearGradient>
  <linearGradient id="hullR" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="{t['hull_right']}"/>
    <stop offset="100%" stop-color="{mix_color(t['hull_right'], t['bg0'], 0.35)}"/>
  </linearGradient>
  <linearGradient id="hudLine" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="0.95"/>
    <stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.72"/>
    <stop offset="100%" stop-color="{t['magenta']}" stop-opacity="0.06"/>
  </linearGradient>
  <linearGradient id="hudLineR" x1="1" y1="0" x2="0" y2="0">
    <stop offset="0%" stop-color="{t['magenta']}" stop-opacity="0.95"/>
    <stop offset="50%" stop-color="{t['violet']}" stop-opacity="0.72"/>
    <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0.06"/>
  </linearGradient>
  <linearGradient id="domeGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['cyan_soft']}" stop-opacity="{'0.50' if is_dark else '0.52'}"/>
    <stop offset="55%" stop-color="{t['cyan']}" stop-opacity="{'0.18' if is_dark else '0.24'}"/>
    <stop offset="100%" stop-color="{t['violet']}" stop-opacity="{'0.34' if is_dark else '0.28'}"/>
  </linearGradient>
  <radialGradient id="sonarCone" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{t['cyan_soft']}" stop-opacity="0.78"/>
    <stop offset="100%" stop-color="{t['cyan']}" stop-opacity="0.05"/>
  </radialGradient>
  <radialGradient id="underGlow" cx="50%" cy="18%" r="58%">
    <stop offset="0%" stop-color="{t['cyan']}" stop-opacity="{'0.36' if is_dark else '0.18'}"/>
    <stop offset="50%" stop-color="{t['magenta']}" stop-opacity="{'0.18' if is_dark else '0.10'}"/>
    <stop offset="100%" stop-color="{t['bg0']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="forgeGlow" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="{t['magenta_bright']}" stop-opacity="0.98"/>
    <stop offset="52%" stop-color="{t['amber']}" stop-opacity="0.82"/>
    <stop offset="100%" stop-color="{t['amber']}" stop-opacity="0.08"/>
  </linearGradient>
  <linearGradient id="pdfGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="100%" stop-color="{t['cyan_soft']}"/>
  </linearGradient>
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/>
    <feColorMatrix type="saturate" values="0" in="n" result="g"/>
    <feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer>
  </filter>
  <clipPath id="deckClip">
    <polygon points="{pts_str([cam.project(-H,-H,0), cam.project(H,-H,0), cam.project(H,H,0), cam.project(-H,H,0)])}"/>
  </clipPath>
</defs>"""


def build_styles() -> str:
    return f"""
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .sans {{ font-family: {SANS_FONT}; }}

  /* Subtle floating island hover (transform only, gentle ease) */
  .city-float {{ animation: floatIsland 12s cubic-bezier(.45,.05,.55,.95) infinite; }}
  @keyframes floatIsland {{
    0%, 100% {{ transform: translateY(0px); }}
    25% {{ transform: translateY(-4px); }}
    50% {{ transform: translateY(1px); }}
    75% {{ transform: translateY(-3.5px); }}
  }}

  /* 3-layer parallax stars (transform only) */
  .stars-far {{ animation: stFar 14s cubic-bezier(.45,.05,.55,.95) infinite; }}
  .stars-mid {{ animation: stMid 11s cubic-bezier(.45,.05,.55,.95) infinite; }}
  .stars-near {{ animation: stNear 10s cubic-bezier(.45,.05,.55,.95) infinite; }}
  @keyframes stFar {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(-7px, 3px); }} }}
  @keyframes stMid {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(11px, -5px); }} }}
  @keyframes stNear {{ 0%, 100% {{ transform: translate(0, 0); }} 50% {{ transform: translate(-14px, -6px); }} }}

  /* Diagonal shooting meteors behind city (12s staggered) */
  .meteor-1 {{ animation: meteorA 12s cubic-bezier(.25,.7,.35,1) 0.4s infinite; opacity: 0; }}
  .meteor-2 {{ animation: meteorB 12s cubic-bezier(.25,.7,.35,1) 4.6s infinite; opacity: 0; }}
  .meteor-3 {{ animation: meteorC 12s cubic-bezier(.25,.7,.35,1) 8.4s infinite; opacity: 0; }}
  @keyframes meteorA {{
    0% {{ transform: translate(-120px, -42px) rotate(21deg); opacity: 0; }}
    3% {{ opacity: 0.95; }}
    14% {{ transform: translate(310px, 122px) rotate(21deg); opacity: 0; }}
    100% {{ transform: translate(310px, 122px) rotate(21deg); opacity: 0; }}
  }}
  @keyframes meteorB {{
    0% {{ transform: translate(140px, -54px) rotate(21deg); opacity: 0; }}
    3% {{ opacity: 0.92; }}
    13% {{ transform: translate(540px, 98px) rotate(21deg); opacity: 0; }}
    100% {{ transform: translate(540px, 98px) rotate(21deg); opacity: 0; }}
  }}
  @keyframes meteorC {{
    0% {{ transform: translate(-60px, -30px) rotate(19deg); opacity: 0; }}
    3% {{ opacity: 0.90; }}
    14% {{ transform: translate(340px, 110px) rotate(19deg); opacity: 0; }}
    100% {{ transform: translate(340px, 110px) rotate(19deg); opacity: 0; }}
  }}

  /* Data streams & rotating core rings (linear allowed for rotations & streams) */
  .stream {{ stroke-dasharray: 10 18; animation: flowStream 2.4s linear infinite; }}
  @keyframes flowStream {{ from {{ stroke-dashoffset: 56; }} to {{ stroke-dashoffset: 0; }} }}
  .ring-spin-a {{ stroke-dasharray: 46 26 14 22; animation: flowRing 5.5s linear infinite; }}
  .ring-spin-b {{ stroke-dasharray: 30 22 18 16; animation: flowRingRev 4.2s linear infinite; }}
  @keyframes flowRing {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: -216; }} }}
  @keyframes flowRingRev {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: 172; }} }}

  /* Subtle ambient pulses */
  .tw1 {{ animation: twinkle 3.6s ease-in-out infinite; }}
  .tw2 {{ animation: twinkle 4.8s ease-in-out 1.1s infinite; }}
  .tw3 {{ animation: twinkle 4.1s ease-in-out 2.0s infinite; }}
  @keyframes twinkle {{ 0%, 100% {{ opacity: 0.95; }} 50% {{ opacity: 0.38; }} }}

  .pulse-core {{ animation: pulseCore 3.4s cubic-bezier(.45,.05,.55,.95) infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes pulseCore {{ 0%, 100% {{ opacity: 0.72; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.06); }} }}

  .thruster {{ animation: thrust 2.2s cubic-bezier(.45,.05,.55,.95) infinite; transform-box: fill-box; transform-origin: center top; }}
  @keyframes thrust {{ 0%, 100% {{ opacity: 0.78; transform: scaleY(0.95); }} 50% {{ opacity: 1; transform: scaleY(1.09); }} }}

  .cursor-blink {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}

  /* Typewriter role cycle inside BOOT.SYS (12s loop, always one readable line!) */
  .role-0 {{ animation: roleSwap 12s steps(1) 0s infinite; }}
  .role-1 {{ animation: roleSwap 12s steps(1) -9s infinite; }}
  .role-2 {{ animation: roleSwap 12s steps(1) -6s infinite; }}
  .role-3 {{ animation: roleSwap 12s steps(1) -3s infinite; }}
  @keyframes roleSwap {{
    0%, 24.9% {{ opacity: 1; }}
    25%, 100% {{ opacity: 0; }}
  }}
  .pill-scan {{ stroke-dasharray: 56 460; animation: pillS 5.5s linear infinite; }}
  @keyframes pillS {{ from {{ stroke-dashoffset: 516; }} to {{ stroke-dashoffset: 0; }} }}
  .holo-aura {{ animation: auraP 6.5s cubic-bezier(.45,.05,.55,.95) infinite; transform-origin: center; transform-box: fill-box; }}
  @keyframes auraP {{ 0%, 100% {{ opacity: 0.48; transform: scaleX(0.96); }} 50% {{ opacity: 0.85; transform: scaleX(1.04); }} }}

  .pdf-hover {{ animation: pdfBob 4.0s cubic-bezier(.45,.05,.55,.95) infinite; }}
  @keyframes pdfBob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-5px); }} }}

  .ember {{ animation: emberRise 2.6s cubic-bezier(.2,.7,.3,1) var(--d, 0s) infinite; }}
  @keyframes emberRise {{ 0% {{ transform: translateY(0px); opacity: 0.95; }} 100% {{ transform: translateY(-20px); opacity: 0; }} }}

  .sonar-ping {{ animation: sonarPing 3.2s cubic-bezier(.2,.7,.3,1) infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes sonarPing {{ 0% {{ transform: scale(0.32); opacity: 0.95; }} 100% {{ transform: scale(1.24); opacity: 0; }} }}

  /* ===== LIVING MACHINE: Floor-by-floor modular drop (12s loop, origin exact at 0,0) ===== */
  .mod-floor-1 {{
    animation: dropFloor1 12s cubic-bezier(.2,.8,.3,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes dropFloor1 {{
    0% {{ opacity: 0; transform: translateY(-58px) scale(0.96, 1.05); }}
    8% {{ opacity: 1; transform: translateY(-50px) scale(1, 1); animation-timing-function: cubic-bezier(.36,0,.66,-.45); }}
    11% {{ transform: translateY(-55px) scale(0.98, 1.03); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    16% {{ opacity: 1; transform: translateY(0px) scale(1, 1); animation-timing-function: ease-out; }}
    18.5% {{ transform: translateY(0px) scale(1.18, 0.78); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    22% {{ transform: translateY(-6px) scale(0.94, 1.08); animation-timing-function: ease-in-out; }}
    25% {{ transform: translateY(0px) scale(1.03, 0.97); }}
    28%, 84% {{ opacity: 1; transform: translateY(0px) scale(1, 1); }}
    92%, 100% {{ opacity: 0; transform: translateY(6px) scale(0.92, 0.92); }}
  }}

  .mod-floor-2 {{
    animation: dropFloor2 12s cubic-bezier(.2,.8,.3,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes dropFloor2 {{
    0%, 30% {{ opacity: 0; transform: translateY(-58px) scale(0.96, 1.05); }}
    36% {{ opacity: 1; transform: translateY(-50px) scale(1, 1); animation-timing-function: cubic-bezier(.36,0,.66,-.45); }}
    39% {{ transform: translateY(-55px) scale(0.98, 1.03); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    44% {{ opacity: 1; transform: translateY(0px) scale(1, 1); animation-timing-function: ease-out; }}
    46.5% {{ transform: translateY(0px) scale(1.18, 0.78); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    50% {{ transform: translateY(-6px) scale(0.94, 1.08); animation-timing-function: ease-in-out; }}
    53% {{ transform: translateY(0px) scale(1.03, 0.97); }}
    56%, 84% {{ opacity: 1; transform: translateY(0px) scale(1, 1); }}
    92%, 100% {{ opacity: 0; transform: translateY(6px) scale(0.92, 0.92); }}
  }}

  /* Isometric shockwave rings anchored at exact floor contact center (0,0) */
  .shock-1 {{
    animation: shockWave1 12s cubic-bezier(.16,.88,.3,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
    opacity: 0;
  }}
  @keyframes shockWave1 {{
    0%, 15.8% {{ opacity: 0; transform: scale(0.45); }}
    16.5% {{ opacity: 0.96; transform: scale(0.65); }}
    26% {{ opacity: 0; transform: scale(2.05); }}
    100% {{ opacity: 0; transform: scale(2.05); }}
  }}
  .shock-2 {{
    animation: shockWave2 12s cubic-bezier(.16,.88,.3,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
    opacity: 0;
  }}
  @keyframes shockWave2 {{
    0%, 43.8% {{ opacity: 0; transform: scale(0.45); }}
    44.5% {{ opacity: 0.96; transform: scale(0.65); }}
    54% {{ opacity: 0; transform: scale(2.05); }}
    100% {{ opacity: 0; transform: scale(2.05); }}
  }}

  /* Cargo drone swooping delivery snugly above its own tower (zero pill overlap!) */
  .cargo-drone {{
    animation: droneCarry 12s cubic-bezier(.22,.82,.32,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
    opacity: 0;
  }}
  @keyframes droneCarry {{
    0% {{ opacity: 0; transform: translate(-36px, -74px); }}
    8% {{ opacity: 1; transform: translate(0px, -64px); animation-timing-function: cubic-bezier(.36,0,.66,-.45); }}
    11% {{ transform: translate(0px, -69px); animation-timing-function: ease-out; }}
    16% {{ opacity: 1; transform: translate(0px, -72px); }}
    20% {{ transform: translate(0px, -82px); }}
    26% {{ opacity: 0; transform: translate(36px, -96px); }}
    30% {{ opacity: 0; transform: translate(-36px, -90px); }}
    36% {{ opacity: 1; transform: translate(0px, -82px); animation-timing-function: cubic-bezier(.36,0,.66,-.45); }}
    39% {{ transform: translate(0px, -87px); animation-timing-function: ease-out; }}
    44% {{ opacity: 1; transform: translate(0px, -90px); }}
    48% {{ transform: translate(0px, -100px); }}
    55%, 100% {{ opacity: 0; transform: translate(38px, -112px); }}
  }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{
      animation-duration: 0.001ms !important;
      animation-iteration-count: 1 !important;
      transition-duration: 0.001ms !important;
    }}
    .mod-floor-1, .mod-floor-2 {{ opacity: 1 !important; transform: none !important; }}
    .shock-1, .shock-2, .cargo-drone, .meteor-1, .meteor-2, .meteor-3 {{ opacity: 0 !important; }}
    .role-0 {{ opacity: 1 !important; }}
    .role-1, .role-2, .role-3 {{ opacity: 0 !important; }}
  }}
]]></style>"""


def build_backdrop(width: int, height: int, cam: IsoCamera, t: dict[str, Any], rng: random.Random, mobile: bool) -> str:
    is_dark = t["mode"] == "dark"
    out = [
        f'<rect width="{width}" height="{height}" fill="url(#bg)"/>',
        f'<rect width="{width}" height="{height}" fill="url(#nebulaA)"/>',
        f'<rect width="{width}" height="{height}" fill="url(#nebulaB)"/>',
        f'<ellipse cx="{fmt(cam.origin_x)}" cy="{fmt(cam.origin_y + 12)}" rx="{fmt(width * 0.49)}" ry="{fmt(cam.scale * 8.6)}" fill="none" stroke="{t["cyan"]}" stroke-width="0.65" opacity="{"0.11" if is_dark else "0.14"}" stroke-dasharray="4 10"/>',
        f'<ellipse cx="{fmt(cam.origin_x)}" cy="{fmt(cam.origin_y + 12)}" rx="{fmt(width * 0.42)}" ry="{fmt(cam.scale * 7.4)}" fill="none" stroke="{t["violet"]}" stroke-width="0.6" opacity="{"0.14" if is_dark else "0.15"}"/>',
    ]

    def excluded(x: float, y: float) -> bool:
        if mobile:
            return y <= 182 or y >= 590
        if 190 <= x <= 1010 and 12 <= y <= 150:
            return True
        if (x <= 296 or x >= 904) and 160 <= y <= 338:
            return True
        return y >= 596

    # 3 parallax star layers
    for cls, count, r_lo, r_hi, op_lo, op_hi in [
        ("stars-far", 44 if mobile else 68, 0.5, 1.05, 0.16, 0.42),
        ("stars-mid", 22 if mobile else 32, 0.95, 1.55, 0.30, 0.68),
        ("stars-near", 10 if mobile else 14, 1.45, 2.05, 0.48, 0.88),
    ]:
        items = []
        for _ in range(count):
            sx = rng.uniform(14, width - 14)
            sy = rng.uniform(14, height - 18)
            if excluded(sx, sy):
                continue
            r = rng.uniform(r_lo, r_hi)
            op = rng.uniform(op_lo, op_hi) if is_dark else rng.uniform(op_lo * 0.45, op_hi * 0.45)
            fill = rng.choice([t["star"], t["star_tint"], t["violet_soft"]])
            items.append(f'<circle cx="{fmt(sx)}" cy="{fmt(sy)}" r="{fmt(r, 2)}" fill="{fill}" opacity="{fmt(op, 2)}"/>')
            if cls == "stars-near" and is_dark:
                items.append(
                    f'<path d="M{fmt(sx - 5)},{fmt(sy)}L{fmt(sx + 5)},{fmt(sy)}M{fmt(sx)},{fmt(sy - 5)}L{fmt(sx)},{fmt(sy + 5)}" '
                    f'stroke="{fill}" stroke-width="0.6" opacity="0.45"/>'
                )
        out.append(f'<g class="{cls}">{"".join(items)}</g>')

    # Diagonal shooting meteors behind the city (clear of header text, longer crisp tails!)
    m_y = 220 if mobile else 205
    meteors = [
        (f'<g class="meteor-1"><line x1="0" y1="0" x2="104" y2="0" stroke="url(#meteorC)" stroke-width="2.4" stroke-linecap="round"/><circle cx="104" cy="0" r="2.5" fill="#ffffff"/></g>', 70 if mobile else 150, m_y),
        (f'<g class="meteor-2"><line x1="0" y1="0" x2="92" y2="0" stroke="url(#meteorM)" stroke-width="2.2" stroke-linecap="round"/><circle cx="92" cy="0" r="2.3" fill="#ffffff"/></g>', 60 if mobile else 400, m_y + 150 if mobile else 164),
        (f'<g class="meteor-3"><line x1="0" y1="0" x2="86" y2="0" stroke="url(#meteorC)" stroke-width="2.0" stroke-linecap="round"/><circle cx="86" cy="0" r="2.2" fill="#ffffff"/></g>', 180 if mobile else 720, m_y + 205 if mobile else 390),
    ]
    for svg_m, mx, my in meteors:
        out.append(f'<g transform="translate({mx},{my})">{svg_m}</g>')

    cb = t["cyan"]
    vm = t["magenta_bright"]
    if not mobile:
        out.append(
            f'<g opacity="{"0.38" if is_dark else "0.28"}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="M18,52 L18,18 L64,18 M34,18 L48,32 L92,32" stroke="{cb}" stroke-width="1.2"/>'
            f'<circle cx="92" cy="32" r="2.2" fill="{cb}"/>'
            f'<path d="M{width - 18},52 L{width - 18},18 L{width - 64},18 M{width - 34},18 L{width - 48},32 L{width - 92},32" stroke="{vm}" stroke-width="1.2"/>'
            f'<circle cx="{width - 92}" cy="32" r="2.2" fill="{vm}"/>'
            f'<path d="M18,{height - 52} L18,{height - 18} L64,{height - 18} M34,{height - 18} L48,{height - 32} L84,{height - 32}" stroke="{t["violet"]}" stroke-width="1.2"/>'
            f'<circle cx="84" cy="{height - 32}" r="2.2" fill="{t["violet"]}"/>'
            f'<path d="M{width - 18},{height - 52} L{width - 18},{height - 18} L{width - 64},{height - 18} M{width - 34},{height - 18} L{width - 48},{height - 32} L{width - 84},{height - 32}" stroke="{cb}" stroke-width="1.2"/>'
            f'<circle cx="{width - 84}" cy="{height - 32}" r="2.2" fill="{cb}"/>'
            f"</g>"
        )
    return "".join(out)


def build_island_base(cam: IsoCamera, t: dict[str, Any]) -> str:
    H = ISLAND_HALF
    p = cam.project
    parts: list[str] = [
        f'<ellipse cx="{fmt(cam.origin_x)}" cy="{fmt(cam.origin_y + cam.scale * 6.4)}" rx="{fmt(cam.scale * 12.6)}" ry="{fmt(cam.scale * 3.1)}" fill="url(#underGlow)"/>'
    ]

    thruster_svg = []
    for tx, ty, rad, length_u in [(-2.5, 2.5, 1.15, 3.2), (0.0, 0.0, 1.95, 4.4), (2.5, -2.5, 1.15, 3.2)]:
        tp = p(tx, ty, -3.9 if rad > 1.5 else -3.2)
        rx, ry = cam.ring_radii(rad * 0.62)
        length = length_u * cam.scale
        cone = f"M{fmt(tp[0] - rx)},{fmt(tp[1])}L{fmt(tp[0])},{fmt(tp[1] + length)}L{fmt(tp[0] + rx)},{fmt(tp[1])}Z"
        thruster_svg.append(
            f'<path d="{cone}" fill="url(#thrusterGrad)" class="thruster"/>'
            f'<ellipse cx="{fmt(tp[0])}" cy="{fmt(tp[1] + length * 0.34)}" rx="{fmt(rx * 0.66)}" ry="{fmt(ry * 0.45)}" fill="none" stroke="{t["cyan_soft"]}" stroke-width="0.9" opacity="0.55"/>'
            f'<ellipse cx="{fmt(tp[0])}" cy="{fmt(tp[1])}" rx="{fmt(rx * 0.9)}" ry="{fmt(ry * 0.9)}" fill="{t["cyan"]}" opacity="0.72"/>'
        )
    parts.append(f'<g>{"".join(thruster_svg)}</g>')

    fl_top, fc_top, fr_top = p(-H, H, -0.62), p(H, H, -0.62), p(H, -H, -0.62)
    M = 2.65
    fl_mid, fc_mid, fr_mid = p(-M, M, -4.35), p(M, M, -4.35), p(M, -M, -4.35)
    tip = p(0.55, 0.55, -7.75)

    parts.append(
        poly_el([fl_top, fc_top, fc_mid, fl_mid], "url(#hullL)", t["hull_edge"], 0.72)
        + poly_el([fc_top, fr_top, fr_mid, fc_mid], "url(#hullR)", t["hull_edge"], 0.72)
        + poly_el([fl_mid, fc_mid, tip], mix_color(t["hull_left"], t["bg0"], 0.25), t["hull_edge"], 0.62)
        + poly_el([fc_mid, fr_mid, tip], mix_color(t["hull_right"], t["bg0"], 0.35), t["hull_edge"], 0.62)
    )
    for idx, frac in enumerate((0.25, 0.5, 0.75)):
        xl = -H + (2 * H) * frac
        yl = H - (2 * H) * frac
        col = t["cyan"] if idx == 1 else t["hull_edge"]
        sw = 1.05 if idx == 1 else 0.65
        parts.append(line_el(p(xl, H, -0.62), p(-M + (2 * M) * frac, M, -4.35), col, sw, opacity=0.78 if idx == 1 else 0.6))
        parts.append(line_el(p(H, yl, -0.62), p(M, M - (2 * M) * frac, -4.35), col, sw, opacity=0.68 if idx == 1 else 0.5))
    parts.append(
        polyline_el([fl_mid, fc_mid, fr_mid], t["cyan"], 1.4, opacity=0.78)
        + polyline_el([fl_mid, fc_mid, fr_mid], t["magenta_bright"], 0.85, opacity=0.55, extra='stroke-dasharray="8 14"')
    )

    parts.append(
        poly_el([p(-H, H, -0.62), p(H, H, -0.62), p(H, H, 0), p(-H, H, 0)], t["skirt_left"], t["deck_edge"], 0.75)
        + poly_el([p(H, H, -0.62), p(H, -H, -0.62), p(H, -H, 0), p(H, H, 0)], t["skirt_right"], t["deck_edge"], 0.75)
        + polyline_el([p(-H, H, -0.32), p(H, H, -0.32), p(H, -H, -0.32)], t["hull_seam"], 1.75, opacity=0.92)
        + polyline_el([p(-H, H, -0.32), p(H, H, -0.32), p(H, -H, -0.32)], t["magenta_bright"], 0.95, opacity=0.68, cls="stream")
    )

    deck_pts = [p(-H, -H, 0), p(H, -H, 0), p(H, H, 0), p(-H, H, 0)]
    parts.append(poly_el(deck_pts, "url(#deckGrad)", t["deck_edge"], 0.95))

    grid_lines: list[str] = [
        f'<polygon points="{pts_str(deck_pts)}" fill="none" stroke="{t["cyan"]}" stroke-width="1.45" opacity="0.86"/>'
    ]
    for g in (-4, -2, 0, 2, 4):
        is_major = g == 0
        grid_lines.append(line_el(p(g, -H, 0), p(g, H, 0), t["grid_major"] if is_major else t["grid_line"], 0.9 if is_major else 0.5, opacity=0.68 if is_major else 0.44))
        grid_lines.append(line_el(p(-H, g, 0), p(H, g, 0), t["grid_major"] if is_major else t["grid_line"], 0.9 if is_major else 0.5, opacity=0.68 if is_major else 0.44))
    parts.append(f'<g clip-path="url(#deckClip)">{"".join(grid_lines)}</g>')

    for bx, by, col in [(-H, -H, t["violet"]), (H, -H, t["cyan"]), (-H, H, t["cyan"]), (H, H, t["magenta_bright"])]:
        cp = p(bx, by, 0.03)
        parts.append(f'<circle cx="{fmt(cp[0])}" cy="{fmt(cp[1])}" r="2.8" fill="{col}" filter="url(#glowS)"/>')

    # Data conduits + animated bright light pulses running from Core -> 4 Districts!
    district_feeds = [
        ([(0, 0, 0.05), (-3.85, -3.85, 0.05)], t["amber"], 0.0),
        ([(0, 0, 0.05), (3.85, -3.85, 0.05)], t["violet_soft"] if t["mode"] == "dark" else t["violet"], 0.9),
        ([(0, 0, 0.05), (-3.85, 3.85, 0.05)], t["cyan"], 1.8),
        ([(0, 0, 0.05), (3.85, 3.85, 0.05)], t["magenta_bright"], 2.7),
    ]
    for pts, col, delay in district_feeds:
        parts.append(render_data_stream(cam, pts, col, width=1.65, delay_s=delay * 0.4))
        pa, pb = p(*pts[0]), p(*pts[1])
        path_d = f"M{fmt(pa[0])},{fmt(pa[1])}L{fmt(pb[0])},{fmt(pb[1])}"
        parts.append(
            f'<circle r="3.2" fill="{col}" filter="url(#glowS)">'
            f'<animateMotion dur="3.0s" repeatCount="indefinite" begin="{fmt(-delay, 2)}s" path="{path_d}"/>'
            f"</circle>"
            f'<circle r="1.5" fill="#ffffff">'
            f'<animateMotion dur="3.0s" repeatCount="indefinite" begin="{fmt(-delay, 2)}s" path="{path_d}"/>'
            f"</circle>"
        )

    for pts, col in [
        ([(0, 0, 0.05), (-H + 0.35, 0, 0.05)], t["cyan"]),
        ([(0, 0, 0.05), (H - 0.35, 0, 0.05)], t["magenta"]),
        ([(0, 0, 0.05), (0, -H + 0.35, 0.05)], t["violet"]),
        ([(0, 0, 0.05), (0, H - 0.35, 0.05)], t["cyan_soft"]),
    ]:
        parts.append(render_data_stream(cam, pts, col, width=1.3))

    parts.append(f'<circle cx="{fmt(tip[0])}" cy="{fmt(tip[1])}" r="2.5" fill="{t["cyan"]}" filter="url(#glowS)"/>')
    return "".join(parts)


def make_static_tower(cam: IsoCamera, x0: float, x1: float, y0: float, y1: float, h: float, accent: str, t: dict[str, Any], rng: random.Random, has_spire: bool = False) -> str:
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    top_col = mix_color(t["bldg_top"], accent, 0.16)
    left_col = mix_color(t["bldg_left"], accent, 0.10)
    right_col = mix_color(t["bldg_right"], accent, 0.07)
    rim = mix_color(accent, "#ffffff", 0.36) if t["mode"] == "dark" else accent
    h_base = h * 0.72
    parts = [
        render_prism(cam, x0, x1, y0, y1, 0, h_base, top_col, left_col, right_col, edge_color=t["bldg_edge"], edge_width=0.65, top_rim=rim, top_rim_opacity=0.72, neon_belt_color=accent, neon_belt_z=h_base * 0.52),
        render_windows(cam, x0, x1, y0, y1, 0.16, h_base - 0.12, 0.54, [accent, t["cyan_soft"], "#ffffff"] if t["mode"] == "dark" else [accent, "#ffffff"], t["win_dim"], rng, cols_left=3, cols_right=3, rows=max(2, int(round(h_base * 2.1)))),
    ]
    inset = min(x1 - x0, y1 - y0) * 0.2
    parts.append(render_prism(cam, x0 + inset, x1 - inset, y0 + inset, y1 - inset, h_base, h, mix_color(t["bldg_top"], accent, 0.30), mix_color(t["bldg_left"], accent, 0.18), mix_color(t["bldg_right"], accent, 0.14), edge_color=t["bldg_edge"], edge_width=0.58, top_rim=rim, top_rim_opacity=0.90))
    p_top = cam.project(cx, cy, h + 0.02)
    if has_spire:
        p_tip = cam.project(cx, cy, h + 0.85)
        parts.append(line_el(p_top, p_tip, rim, 1.0, opacity=0.9))
        parts.append(f'<circle cx="{fmt(p_tip[0])}" cy="{fmt(p_tip[1])}" r="2.2" fill="{accent}" filter="url(#glowS)" class="tw1"/>')
    return "".join(parts)


def make_assembly_tower(
    cam: IsoCamera,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    accent: str,
    t: dict[str, Any],
    rng: random.Random,
    delay_s: float,
) -> str:
    """Permanent base floor + 2 modular floors dropped by a cargo drone with squash, bounce & shockwave."""
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    hw, hd = (x1 - x0) * 0.5, (y1 - y0) * 0.5
    rim = mix_color(accent, "#ffffff", 0.38) if t["mode"] == "dark" else accent
    local_cam = IsoCamera(origin_x=0.0, origin_y=0.0, scale=cam.scale)
    rx, ry = cam.ring_radii(hw * 1.15)

    # Permanent grounded base (always visible on frame 0!)
    base_h = 1.08
    parts = [
        render_prism(cam, x0, x1, y0, y1, 0, base_h, mix_color(t["bldg_top"], accent, 0.18), mix_color(t["bldg_left"], accent, 0.10), mix_color(t["bldg_right"], accent, 0.06), edge_color=t["bldg_edge"], edge_width=0.68, top_rim=rim, top_rim_opacity=0.80, neon_belt_color=accent, neon_belt_z=0.55),
        render_windows(cam, x0, x1, y0, y1, 0.16, base_h - 0.12, 0.55, [accent, t["cyan_soft"], "#ffffff"] if t["mode"] == "dark" else [accent, "#ffffff"], t["win_dim"], rng, cols_left=3, cols_right=3, rows=2),
    ]

    # Floor 1 & Floor 2 built around exact local origin (0,0) = center of landing roof!
    for f_idx, (z_land, f_h, f_cls, s_cls) in enumerate([(base_h, 0.92, "mod-floor-1", "shock-1"), (base_h + 0.92, 0.88, "mod-floor-2", "shock-2")]):
        anchor_x, anchor_y = cam.project(cx, cy, z_land)
        shrink = 0.08 * f_idx
        floor_box = render_prism(
            local_cam, -hw + shrink, hw - shrink, -hd + shrink, hd - shrink, 0, f_h,
            mix_color(t["bldg_top"], accent, 0.24 + f_idx * 0.08),
            mix_color(t["bldg_left"], accent, 0.15 + f_idx * 0.05),
            mix_color(t["bldg_right"], accent, 0.10 + f_idx * 0.05),
            edge_color=accent, edge_width=0.72, top_rim=rim, top_rim_opacity=0.92,
            neon_belt_color=accent, neon_belt_z=f_h * 0.45,
        )
        floor_win = render_windows(
            local_cam, -hw + shrink, hw - shrink, -hd + shrink, hd - shrink, 0.12, f_h - 0.12, 0.65,
            [accent, "#ffffff"], t["win_dim"], rng, cols_left=2, cols_right=2, rows=1,
        )
        shock = f'<ellipse cx="0" cy="0" rx="{fmt(rx * (1 - shrink * 0.4))}" ry="{fmt(ry * (1 - shrink * 0.4))}" fill="none" stroke="{accent}" stroke-width="2.0"/>'
        parts.append(
            f'<g transform="translate({fmt(anchor_x)},{fmt(anchor_y)})">'
            f'<g class="{s_cls}" style="--d:{fmt(delay_s, 2)}s">{shock}</g>'
            f'<g class="{f_cls}" style="--d:{fmt(delay_s, 2)}s">{floor_box}{floor_win}</g>'
            f"</g>"
        )

    # Cargo drone swooping over the tower center with subtle tractor beam
    drone_anchor_x, drone_anchor_y = cam.project(cx, cy, base_h)
    drone_body = (
        f'<polygon points="0,-6 13,0 0,6 -13,0" fill="{t["glass_bg"]}" stroke="{accent}" stroke-width="1.35"/>'
        f'<line x1="-17" y1="-2" x2="-9" y2="-2" stroke="{t["cyan_soft"]}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<line x1="9" y1="-2" x2="17" y2="-2" stroke="{t["cyan_soft"]}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<circle cx="0" cy="0" r="2.8" fill="{accent}"/>'
        f'<polygon points="-5,6 5,6 10,36 -10,36" fill="url(#tetherGrad)" opacity="0.58"/>'
    )
    parts.append(
        f'<g transform="translate({fmt(drone_anchor_x)},{fmt(drone_anchor_y)})">'
        f'<g class="cargo-drone" style="--d:{fmt(delay_s, 2)}s">{drone_body}</g>'
        f"</g>"
    )
    return "".join(parts)


def make_noteforge_district(cam: IsoCamera, t: dict[str, Any], rng: random.Random) -> str:
    is_dark = t["mode"] == "dark"
    amber, m_accent = t["amber"], t["magenta_bright"]
    parts = [
        render_prism(cam, -5.55, -2.05, -5.55, -2.05, 0, 0.48, mix_color(t["bldg_top"], amber, 0.20), t["bldg_left"], t["bldg_right"], edge_color=amber, edge_width=0.72, top_rim=amber, top_rim_opacity=0.88),
        render_prism(cam, -5.15, -2.65, -5.15, -2.65, 0.48, 2.55, mix_color(t["bldg_top"], m_accent, 0.22), mix_color(t["bldg_left"], amber, 0.14), t["bldg_right"], edge_color=t["bldg_edge"], edge_width=0.68, top_rim=m_accent, top_rim_opacity=0.85, neon_belt_color=amber, neon_belt_z=2.08),
        poly_el([cam.project(-4.68, -2.65, 0.72), cam.project(-3.18, -2.65, 0.72), cam.project(-3.18, -2.65, 1.62), cam.project(-4.68, -2.65, 1.62)], "url(#forgeGlow)", amber, 1.0, opacity=0.98),
    ]
    for sx, sy, sh in [(-4.72, -4.65, 4.15), (-3.78, -4.75, 3.55)]:
        parts.append(render_cylinder(cam, sx, sy, 2.55, sh, 0.32, mix_color(t["bldg_top"], amber, 0.35), t["bldg_left"], t["bldg_right"], stroke=t["bldg_edge"]))
        pt = cam.project(sx, sy, sh + 0.08)
        parts.append(f'<circle cx="{fmt(pt[0])}" cy="{fmt(pt[1])}" r="2.4" fill="{amber}" class="ember" style="--d:{fmt(rng.uniform(0,1.2), 2)}s"/>')
    card_pts = [cam.project(-5.05, -2.95, 3.65), cam.project(-3.98, -2.95, 3.65), cam.project(-3.98, -2.95, 4.92), cam.project(-5.05, -2.95, 4.92)]
    parts.append(
        '<g class="pdf-hover">'
        + poly_el(card_pts, "url(#pdfGrad)" if is_dark else "#ffffff", t["cyan"], 1.25, opacity=0.97)
        + line_el(cam.project(-4.84, -2.95, 4.54), cam.project(-4.18, -2.95, 4.54), m_accent, 1.4)
        + line_el(cam.project(-4.84, -2.95, 4.26), cam.project(-4.26, -2.95, 4.26), t["violet"], 1.05)
        + line_el(cam.project(-4.84, -2.95, 3.98), cam.project(-4.40, -2.95, 3.98), t["cyan"], 1.05)
        + "</g>"
    )
    return "".join(parts)


def make_researchpilot_district(cam: IsoCamera, t: dict[str, Any]) -> str:
    cx, cy = 3.8, -3.8
    v = t["violet"]
    parts = [
        render_prism(cam, 2.05, 5.55, -5.55, -2.05, 0, 0.44, mix_color(t["bldg_top"], v, 0.22), t["bldg_left"], t["bldg_right"], edge_color=v, edge_width=0.72, top_rim=v, top_rim_opacity=0.88),
        polyline_el(iso_ring_arc(cam, cx, cy, 2.75, 1.85, 135, 315, 28), v, 1.25, opacity=0.60),
        render_cylinder(cam, cx, cy, 0.44, 2.05, 0.94, mix_color(t["bldg_top"], v, 0.34), mix_color(t["bldg_left"], v, 0.22), mix_color(t["bldg_right"], v, 0.14), stroke=t["bldg_edge"]),
        polyline_el(iso_ring_arc(cam, cx, cy, 1.3, 0.95, -45, 135, 20), t["cyan"], 1.3, opacity=0.86),
        render_cylinder(cam, cx, cy, 2.05, 3.45, 0.60, mix_color(t["bldg_top"], v, 0.44), mix_color(t["bldg_left"], v, 0.30), mix_color(t["bldg_right"], v, 0.18), stroke=t["violet_soft"]),
        render_cylinder(cam, cx, cy, 3.45, 4.15, 0.34, mix_color(t["bldg_top"], t["cyan"], 0.48), mix_color(t["cyan"], v, 0.35), mix_color(v, t["bldg_right"], 0.35), stroke=t["cyan_soft"]),
    ]
    tip = cam.project(cx, cy, 5.05)
    parts.append(line_el(cam.project(cx, cy, 4.15), tip, t["cyan_soft"], 1.15))
    parts.append(f'<circle cx="{fmt(tip[0])}" cy="{fmt(tip[1])}" r="3.4" fill="{t["cyan"]}" filter="url(#glowS)" class="pulse-core"/>')
    parts.append(polyline_el(iso_ring_arc(cam, cx, cy, 2.75, 1.85, -45, 135, 28), t["violet_soft"], 1.45, opacity=0.94))
    orbit_d = svg_path_from_points(iso_ring_arc(cam, cx, cy, 2.75, 1.85, 0, 360, 48), close=True)
    for i, col in enumerate((t["cyan"], t["violet_soft"], t["magenta_bright"], t["cyan_soft"], t["amber"])):
        parts.append(f'<circle r="3.4" fill="{col}" filter="url(#glowS)"><animateMotion dur="5.4s" repeatCount="indefinite" begin="{fmt(-i * 1.08, 2)}s" path="{orbit_d}"/></circle>')
    return "".join(parts)


def make_degree_planner_district(cam: IsoCamera, t: dict[str, Any]) -> str:
    c = t["cyan"]
    nodes = [(-4.85, 4.80, 0.96), (-3.65, 4.80, 1.56), (-4.85, 3.30, 1.98), (-3.45, 3.45, 2.66), (-2.55, 2.55, 3.42)]
    parts = [render_prism(cam, -5.55, -2.05, 2.05, 5.55, 0, 0.36, mix_color(t["bldg_top"], c, 0.20), t["bldg_left"], t["bldg_right"], edge_color=c, edge_width=0.72, top_rim=c, top_rim_opacity=0.86)]
    for idx, (nx, ny, nz) in sorted(enumerate(nodes), key=lambda kv: kv[1][0] + kv[1][1]):
        col = t["magenta_bright"] if idx == 4 else (t["violet_soft"] if idx == 3 else c)
        parts.append(render_prism(cam, nx - 0.38, nx + 0.38, ny - 0.38, ny + 0.38, 0.36, nz, mix_color(t["bldg_top"], col, 0.44), mix_color(t["bldg_left"], col, 0.28), mix_color(t["bldg_right"], col, 0.20), edge_color=col, edge_width=0.8, top_rim=col, top_rim_opacity=0.95, neon_belt_color=col, neon_belt_z=nz - 0.28))
        pip = cam.project(nx, ny, nz + 0.26)
        parts.append(f'<circle cx="{fmt(pip[0])}" cy="{fmt(pip[1])}" r="2.6" fill="{col}" filter="url(#glowS)" class="tw{(idx % 3) + 1}"/>')
    for a, b in [(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]:
        parts.append(render_data_stream(cam, [(nodes[a][0], nodes[a][1], nodes[a][2] + 0.26), (nodes[b][0], nodes[b][1], nodes[b][2] + 0.26)], c if b < 4 else t["magenta_bright"], width=1.65, delay_s=a * 0.3))
    return "".join(parts)


def make_deepsea_district(cam: IsoCamera, t: dict[str, Any]) -> str:
    cx, cy = 3.8, 3.8
    c = t["cyan"]
    parts = [render_prism(cam, 2.05, 5.55, 2.05, 5.55, 0, 0.42, mix_color(t["bldg_top"], c, 0.26), t["bldg_left"], t["bldg_right"], edge_color=c, edge_width=0.72, top_rim=c, top_rim_opacity=0.88)]
    base_pt = cam.project(cx, cy, 0.44)
    rx, ry = cam.ring_radii(1.48)
    parts.append(f'<ellipse cx="{fmt(base_pt[0])}" cy="{fmt(base_pt[1])}" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="{mix_color(t["bg0"], c, 0.36)}" stroke="{c}" stroke-width="1.35" opacity="0.95"/>')
    for f in (0.68, 0.40):
        parts.append(f'<ellipse cx="{fmt(base_pt[0])}" cy="{fmt(base_pt[1])}" rx="{fmt(rx * f)}" ry="{fmt(ry * f)}" fill="none" stroke="{t["cyan_soft"]}" stroke-width="0.65" opacity="0.48"/>')
    wedge = f'<path d="M0,0 L{fmt(rx * 0.88)},-11 A{fmt(rx * 0.88)},{fmt(rx * 0.88)} 0 0 1 {fmt(rx * 0.62)},{fmt(rx * 0.62)} Z" fill="url(#sonarCone)" opacity="0.74"/>'
    parts.append(f'<g transform="translate({fmt(base_pt[0])},{fmt(base_pt[1])}) scale(1,{fmt(ry / rx, 3)})"><g>{wedge}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="4.0s" repeatCount="indefinite"/></g></g>')
    parts.append(f'<ellipse cx="{fmt(base_pt[0])}" cy="{fmt(base_pt[1])}" rx="{fmt(rx * 0.80)}" ry="{fmt(ry * 0.80)}" fill="none" stroke="{t["cyan_soft"]}" stroke-width="1.25" class="sonar-ping"/>')
    dome_d = f"M{fmt(base_pt[0] - rx * 0.92)},{fmt(base_pt[1])}A{fmt(rx * 0.92)},{fmt(rx * 0.90)} 0 0 1 {fmt(base_pt[0] + rx * 0.92)},{fmt(base_pt[1])}A{fmt(rx * 0.92)},{fmt(ry * 0.92)} 0 0 1 {fmt(base_pt[0] - rx * 0.92)},{fmt(base_pt[1])}Z"
    parts.append(f'<path d="{dome_d}" fill="url(#domeGrad)" stroke="{t["cyan_soft"]}" stroke-width="1.15" opacity="0.92"/>')
    for k in (-0.48, 0.0, 0.48):
        dx = rx * 0.92 * k
        parts.append(f'<path d="M{fmt(base_pt[0])},{fmt(base_pt[1] - rx * 0.90)} Q{fmt(base_pt[0] + dx * 1.35)},{fmt(base_pt[1] - rx * 0.36)} {fmt(base_pt[0] + dx)},{fmt(base_pt[1] + ry * 0.82 * (1 - abs(k) * 0.45))}" fill="none" stroke="{t["cyan_soft"]}" stroke-width="0.68" opacity="0.56"/>')
    bx, by = cam.project(cx + 0.50, cy - 0.18, 0.56)
    parts.append(f'<circle cx="{fmt(bx)}" cy="{fmt(by)}" r="3.2" fill="{t["magenta_bright"]}" filter="url(#glowS)" class="tw1"/>')
    parts.append(f'<circle cx="{fmt(bx)}" cy="{fmt(by)}" r="7.2" fill="none" stroke="{t["magenta_bright"]}" stroke-width="0.95" class="sonar-ping"/>')
    return "".join(parts)


def make_core_reactor(cam: IsoCamera, t: dict[str, Any], beam_top_y: float) -> str:
    is_dark = t["mode"] == "dark"
    p0 = cam.project(0, 0, 0.08)
    rx1, ry1 = cam.ring_radii(1.38)
    out = [
        f'<ellipse cx="{fmt(p0[0])}" cy="{fmt(p0[1] - 36)}" rx="{fmt(cam.scale * 4.8)}" ry="{fmt(cam.scale * 3.8)}" fill="url(#coreHalo)" class="pulse-core"/>',
        f'<polygon points="{fmt(p0[0] - 16)},{fmt(p0[1] - 12)} {fmt(p0[0] + 16)},{fmt(p0[1] - 12)} {fmt(p0[0] + 62)},{fmt(beam_top_y)} {fmt(p0[0] - 62)},{fmt(beam_top_y)}" fill="url(#beamGrad)" opacity="{"0.66" if is_dark else "0.48"}"/>',
        f'<ellipse cx="{fmt(p0[0])}" cy="{fmt(p0[1])}" rx="{fmt(rx1)}" ry="{fmt(ry1)}" fill="{t["deck_top_hi"]}" stroke="{t["cyan"]}" stroke-width="1.35"/>',
        polyline_el(iso_ring_arc(cam, 0, 0, 1.85, 1.56, 135, 315, 28), t["cyan"], 1.8, opacity=0.56, cls="ring-spin-a"),
        polyline_el(iso_ring_arc(cam, 0, 0, 3.05, 1.18, 135, 315, 28), t["violet_soft"], 1.65, opacity=0.56, cls="ring-spin-b"),
        polyline_el(iso_ring_arc(cam, 0, 0, 4.25, 0.84, 135, 315, 24), t["magenta_bright"], 1.55, opacity=0.54, cls="ring-spin-a"),
        render_cylinder(cam, 0, 0, 0.08, 0.72, 0.98, mix_color(t["bldg_top"], t["cyan"], 0.30), t["bldg_left"], t["bldg_right"], stroke=t["cyan"]),
        render_cylinder(cam, 0, 0, 0.72, 1.28, 0.70, mix_color(t["bldg_top"], t["violet"], 0.34), t["bldg_left"], t["bldg_right"], stroke=t["violet_soft"]),
        poly_el([cam.project(-0.46, 0.46, 1.28), cam.project(0.46, 0.46, 1.28), cam.project(0.16, 0.16, 4.75), cam.project(-0.16, 0.16, 4.75)], mix_color(t["bldg_left"], t["cyan"], 0.28), t["cyan_soft"], 0.85, opacity=0.92),
        poly_el([cam.project(0.46, 0.46, 1.28), cam.project(0.46, -0.46, 1.28), cam.project(0.16, -0.16, 4.75), cam.project(0.16, 0.16, 4.75)], mix_color(t["bldg_right"], t["violet"], 0.26), t["violet_soft"], 0.75, opacity=0.92),
        line_el(cam.project(0, 0, 1.32), cam.project(0, 0, 4.82), "url(#spireCore)", 4.6, opacity=0.92, extra='filter="url(#glowS)"'),
        line_el(cam.project(0, 0, 1.32), cam.project(0, 0, 5.95), "#ffffff" if is_dark else t["cyan"], 1.45, opacity=0.95),
    ]
    for fz, fr, fcol in [(2.15, 0.42, t["cyan"]), (3.15, 0.32, t["violet_soft"]), (4.05, 0.24, t["magenta_bright"])]:
        out.append(polyline_el(iso_ring_arc(cam, 0, 0, fz, fr, -45, 135, 18), fcol, 1.5, opacity=0.92))
    tip = cam.project(0, 0, 6.02)
    out.append(f'<circle cx="{fmt(tip[0])}" cy="{fmt(tip[1])}" r="4.6" fill="{t["cyan"]}" filter="url(#glowS)" class="pulse-core"/>')
    out.append(f'<circle cx="{fmt(tip[0])}" cy="{fmt(tip[1])}" r="2.1" fill="#ffffff"/>')
    out.append(polyline_el(iso_ring_arc(cam, 0, 0, 1.85, 1.56, -45, 135, 28), t["cyan"], 2.05, opacity=0.94, cls="ring-spin-a"))
    out.append(polyline_el(iso_ring_arc(cam, 0, 0, 3.05, 1.18, -45, 135, 28), t["violet_soft"], 1.9, opacity=0.92, cls="ring-spin-b"))
    out.append(polyline_el(iso_ring_arc(cam, 0, 0, 4.25, 0.84, -45, 135, 24), t["magenta_bright"], 1.75, opacity=0.92, cls="ring-spin-a"))
    orbit_d = svg_path_from_points(iso_ring_arc(cam, 0, 0, 1.85, 1.56, 0, 360, 48), close=True)
    for k, col in enumerate((t["cyan"], t["magenta_bright"])):
        out.append(f'<circle r="2.8" fill="{col}" filter="url(#glowS)"><animateMotion dur="6.0s" repeatCount="indefinite" begin="{fmt(-k * 3.0, 1)}s" path="{orbit_d}"/></circle>')
    return "".join(out)


def build_city_structures(cam: IsoCamera, t: dict[str, Any], rng: random.Random, beam_top_y: float) -> str:
    """3 staggered living assembly bays (drones drop floors!) + 5 permanent towers + 4 districts + Core."""
    queue: list[tuple[float, str]] = []

    # 3 staggered active construction bays placed in wide open sky corridors (zero overlap with pills!)
    assembly_bays = [
        (-5.95, -4.65, -1.25, 0.05, t["cyan_soft"], 0.0),      # Left sentinel A (open sky!)
        (4.75, 6.00, -1.25, 0.02, t["magenta_bright"], -4.0),  # Right sentinel B (mid-build at t=0!)
        (-1.28, -0.04, 4.55, 5.79, t["cyan"], -8.0),           # Front-left sentinel C (unobstructed front stage!)
    ]
    for x0, x1, y0, y1, accent, delay in assembly_bays:
        svg = make_assembly_tower(cam, x0, x1, y0, y1, accent, t, rng, delay)
        queue.append((((x0 + x1) * 0.5) + ((y0 + y1) * 0.5), svg))

    # 5 permanent architectural flanking towers
    for px, py, pw, pd, h, accent, spire in [
        (-1.35, -5.85, 1.32, 1.32, 3.35, t["cyan"], True),
        (0.25, -5.85, 1.25, 1.25, 2.55, t["violet_soft"], False),
        (-5.95, 0.45, 1.20, 1.20, 1.95, t["violet"], False),
        (4.75, 0.45, 1.18, 1.18, 1.85, t["cyan"], False),
        (0.35, 4.65, 1.15, 1.15, 1.30, t["amber"], False),
    ]:
        svg = make_static_tower(cam, px, px + pw, py, py + pd, h, accent, t, rng, has_spire=spire)
        queue.append(((px + pw * 0.5) + (py + pd * 0.5), svg))

    queue.append((-7.6, make_noteforge_district(cam, t, rng)))
    queue.append((-0.15, make_researchpilot_district(cam, t)))
    queue.append((-0.10, make_degree_planner_district(cam, t)))
    queue.append((7.6, make_deepsea_district(cam, t)))
    queue.append((0.0, make_core_reactor(cam, t, beam_top_y)))

    queue.sort(key=lambda item: item[0])
    return "".join(item[1] for item in queue)


def build_district_labels(cam: IsoCamera, t: dict[str, Any], mobile: bool) -> str:
    """100% static, crisp, always-readable callout pills."""
    if mobile:
        specs = [
            ((-4.92, -3.05, 4.35), 26, 200, 210, "NoteForge Pro", t["amber"]),
            ((3.8, -3.8, 5.05), 364, 200, 210, "ResearchPilot AI", t["violet_soft"] if t["mode"] == "dark" else t["violet"]),
            ((-4.45, 5.15, 0.85), 26, 546, 204, "Degree Planner", t["cyan"]),
            ((4.55, 4.75, 0.55), 368, 546, 206, "Deep-Sea Rescue", t["magenta_bright"]),
        ]
        bh, fs, dot_r = 34, 15.0, 4.2
    else:
        specs = [
            ((-4.92, -3.05, 4.35), 356, 146, 146, "NoteForge Pro", t["amber"]),
            ((3.8, -3.8, 5.05), 748, 186, 160, "ResearchPilot AI", t["violet_soft"] if t["mode"] == "dark" else t["violet"]),
            ((-4.45, 5.15, 0.90), 268, 468, 146, "Degree Planner", t["cyan"]),
            ((4.55, 4.75, 0.55), 792, 492, 154, "Deep-Sea Rescue", t["magenta_bright"]),
        ]
        bh, fs, dot_r = 25, 10.6, 3.1

    out = []
    for wpt, bx, by, bw, text, col in specs:
        ax, ay = cam.project(*wpt)
        cx = bx + bw * 0.5
        if ay < by:
            lx, ly = cx, by
        elif ay > by + bh:
            lx, ly = cx, by + bh
        elif ax < bx:
            lx, ly = bx, by + bh * 0.5
        else:
            lx, ly = bx + bw, by + bh * 0.5
        out.append(
            f'<g>'
            f'<line x1="{fmt(ax)}" y1="{fmt(ay)}" x2="{fmt(lx)}" y2="{fmt(ly)}" stroke="{col}" stroke-width="1.25" stroke-dasharray="3 3" opacity="0.88"/>'
            f'<circle cx="{fmt(ax)}" cy="{fmt(ay)}" r="{fmt(dot_r * 0.9)}" fill="{col}"/>'
            f'<rect x="{fmt(bx)}" y="{fmt(by)}" width="{fmt(bw)}" height="{bh}" rx="{bh // 2}" fill="{t["label_bg"]}" fill-opacity="0.92" stroke="{col}" stroke-width="1.25"/>'
            f'<circle cx="{fmt(bx + 15)}" cy="{fmt(by + bh * 0.5)}" r="{fmt(dot_r)}" fill="{col}"/>'
            f'<text x="{fmt(bx + 26)}" y="{fmt(by + bh * 0.5 + fs * 0.35)}" font-size="{fmt(fs)}" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(text)}</text>'
            f"</g>"
        )
    return "".join(out)


def build_header_static(width: int, t: dict[str, Any], rng: random.Random, mobile: bool) -> str:
    """100% static, crisp, always-readable particle-letterform header (text never moves or fades!)."""
    is_dark = t["mode"] == "dark"
    cx = width * 0.5
    if mobile:
        segs, start_x, total_w = layout_word_strokes("AKSHAT AWASTHI", height=40.0, tracking=0.22, center_x=cx, top_y=58.0)
        spacing, r_lo, r_hi = 6.2, 2.0, 2.7
        eyebrow_y, eyebrow_w, eyebrow_h, eyebrow_fs = 18, 336, 28, 13.0
        sub_y1, sub_y2, sub_fs = 128, 152, 15.0
        div_y, div_span = 168, 220
    else:
        segs, start_x, total_w = layout_word_strokes("AKSHAT AWASTHI", height=42.0, tracking=0.28, center_x=cx, top_y=52.0)
        spacing, r_lo, r_hi = 6.8, 1.85, 2.55
        eyebrow_y, eyebrow_w, eyebrow_h, eyebrow_fs = 18, 276, 22, 9.5
        sub_y1, sub_y2, sub_fs = 118, 0, 10.8
        div_y, div_span = 133, 240

    particles = sample_particles(segs, spacing=spacing)
    wire_d = segments_to_path_d(segs)

    eyebrow = (
        f'<g>'
        f'<rect x="{fmt(cx - eyebrow_w * 0.5)}" y="{eyebrow_y}" width="{eyebrow_w}" height="{eyebrow_h}" rx="{eyebrow_h // 2}" fill="{t["glass_bg"]}" fill-opacity="{t["glass_bg_op"]}" stroke="{t["glass_stroke"]}" stroke-width="1"/>'
        f'<rect x="{fmt(cx - eyebrow_w * 0.5)}" y="{eyebrow_y}" width="{eyebrow_w}" height="{eyebrow_h}" rx="{eyebrow_h // 2}" fill="none" stroke="url(#nameGrad)" stroke-width="1.5" class="pill-scan"/>'
        f'<circle cx="{fmt(cx - eyebrow_w * 0.5 + 16)}" cy="{fmt(eyebrow_y + eyebrow_h * 0.5)}" r="3.4" fill="{t["cyan"]}" class="tw1"/>'
        f'<text x="{fmt(cx + 8)}" y="{fmt(eyebrow_y + eyebrow_h * 0.5 + eyebrow_fs * 0.36)}" text-anchor="middle" font-size="{fmt(eyebrow_fs)}" letter-spacing="2.0" fill="{t["text_sub"]}" class="mono">THE AKSHAT ENGINE</text>'
        f"</g>"
        f'<ellipse cx="{fmt(cx)}" cy="{fmt(94 if mobile else 76)}" rx="{fmt(238 if mobile else 305)}" ry="{fmt(28 if mobile else 30)}" fill="url(#coreHalo)" class="holo-aura"/>'
    )

    dots_svg = []
    for px, py in particles:
        u = max(0.0, min(1.0, (px - start_x) / max(1.0, total_w)))
        if u < 0.52:
            col = mix_color(t["cyan"], t["violet_soft"] if is_dark else t["violet"], u / 0.52)
        else:
            col = mix_color(t["violet_soft"] if is_dark else t["violet"], t["magenta_bright"], (u - 0.52) / 0.48)
        r = rng.uniform(r_lo, r_hi)
        dots_svg.append(f'<circle cx="{fmt(px)}" cy="{fmt(py)}" r="{fmt(r, 2)}" fill="{col}"/>')

    wire_layer = (
        f'<path d="{wire_d}" fill="none" stroke="url(#nameGrad)" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.28" filter="url(#glowS)"/>'
        f'<path d="{wire_d}" fill="none" stroke="url(#nameGrad)" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round" opacity="0.32"/>'
    )

    sub_svg = (
        f'<text x="{fmt(cx)}" y="{sub_y1}" text-anchor="middle" font-size="{fmt(sub_fs)}" font-weight="600" letter-spacing="1.4" fill="{t["text_main"]}" class="mono">CSE &#183; SRM IST (KTR) &#39;27</text>'
        f'<text x="{fmt(cx)}" y="{sub_y2}" text-anchor="middle" font-size="{fmt(sub_fs - 1.0)}" letter-spacing="1.8" fill="{t["text_sub"]}" class="mono">BACKEND &#183; AI/ML &#183; DEVOPS</text>'
    ) if mobile else (
        f'<text x="{fmt(cx)}" y="{sub_y1}" text-anchor="middle" font-size="{fmt(sub_fs)}" letter-spacing="2.2" fill="{t["text_sub"]}" class="mono">CSE UNDERGRAD &#183; SRM IST (KTR) &#39;27 &#183; BACKEND &#183; AI/ML &#183; DEVOPS</text>'
    )

    divider = (
        f'{sub_svg}'
        f'<line x1="{fmt(cx - div_span)}" y1="{div_y}" x2="{fmt(cx - 14)}" y2="{div_y}" stroke="url(#hudLineR)" stroke-width="1"/>'
        f'<polygon points="{fmt(cx)},{fmt(div_y - 4.5)} {fmt(cx + 5)},{div_y} {fmt(cx)},{fmt(div_y + 4.5)} {fmt(cx - 5)},{div_y}" fill="{t["cyan"]}" opacity="0.95"/>'
        f'<line x1="{fmt(cx + 14)}" y1="{div_y}" x2="{fmt(cx + div_span)}" y2="{div_y}" stroke="url(#hudLine)" stroke-width="1"/>'
    )
    return eyebrow + wire_layer + f'<g filter="url(#glowS)">{"".join(dots_svg)}</g>' + divider


def build_desktop_side_panels(t: dict[str, Any]) -> str:
    """100% static, crisp, always-readable glass panels (no section numbers, zero text fading)."""
    left_card = f"""
<g>
  <rect x="28" y="168" width="252" height="148" rx="10" fill="{t['glass_bg']}" fill-opacity="{t['glass_bg_op']}" stroke="{t['glass_stroke']}" stroke-width="1"/>
  <line x1="28" y1="196" x2="280" y2="196" stroke="{t['glass_stroke']}" stroke-width="0.8"/>
  <line x1="38" y1="168" x2="220" y2="168" stroke="url(#hudLine)" stroke-width="1.6"/>
  <circle cx="45" cy="182" r="3" fill="{t['magenta_bright']}"/>
  <circle cx="57" cy="182" r="3" fill="{t['violet']}"/>
  <circle cx="69" cy="182" r="3" fill="{t['cyan']}"/>
  <text x="84" y="185.5" font-size="9" letter-spacing="1.5" fill="{t['text_muted']}" class="mono">BOOT.SYS</text>
  <text x="44" y="219" font-size="10.2" fill="{t['terminal_cmd']}" class="mono">&gt; init akshat_engine</text>
  <text x="44" y="241" font-size="10.2" fill="{t['text_main']}" class="mono">&gt; Chennai &#183; SRM IST KTR</text>
  <text x="44" y="263" font-size="10.2" fill="{t['text_sub']}" class="mono">&gt; B.Tech CSE (&#39;23&#8211;&#39;27)</text>
  <text x="44" y="285" font-size="10.2" fill="{t['terminal_ok']}" class="mono role-0">&gt; Backend Systems</text>
  <text x="44" y="285" font-size="10.2" fill="{t['violet_soft'] if t['mode'] == 'dark' else t['violet']}" class="mono role-1" opacity="0">&gt; AI / ML Pipelines</text>
  <text x="44" y="285" font-size="10.2" fill="{t['cyan']}" class="mono role-2" opacity="0">&gt; Local-First AI Tools</text>
  <text x="44" y="285" font-size="10.2" fill="{t['magenta_bright']}" class="mono role-3" opacity="0">&gt; Docker &#38; Cloud CI/CD</text>
  <rect x="44" y="295" width="7" height="10" fill="{t['cyan']}" class="cursor-blink"/>
</g>"""

    rows = [
        ("NoteForge Pro", "Local AI PDFs", t["amber"]),
        ("ResearchPilot AI", "5-Agent Loop", t["violet_soft"] if t["mode"] == "dark" else t["violet"]),
        ("Degree Planner", "DAG Scheduler", t["cyan"]),
        ("Deep-Sea Rescue", "Sonar + YOLOv8", t["magenta_bright"]),
    ]
    rows_svg = []
    for i, (title, role, col) in enumerate(rows):
        ry = 220 + i * 24
        rows_svg.append(
            f'<circle cx="937" cy="{ry - 3.5}" r="3" fill="{col}"/>'
            f'<text x="949" y="{ry}" font-size="9.8" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(title)}</text>'
            f'<text x="1156" y="{ry}" text-anchor="end" font-size="8.6" fill="{t["text_muted"]}" class="mono">{esc(role)}</text>'
        )

    right_card = f"""
<g>
  <rect x="920" y="168" width="252" height="148" rx="10" fill="{t['glass_bg']}" fill-opacity="{t['glass_bg_op']}" stroke="{t['glass_stroke']}" stroke-width="1"/>
  <line x1="920" y1="196" x2="1172" y2="196" stroke="{t['glass_stroke']}" stroke-width="0.8"/>
  <line x1="978" y1="168" x2="1162" y2="168" stroke="url(#hudLineR)" stroke-width="1.6"/>
  <circle cx="937" cy="182" r="3" fill="{t['cyan']}" class="tw2"/>
  <text x="948" y="185.5" font-size="9" letter-spacing="1.5" fill="{t['text_muted']}" class="mono">DISTRICTS</text>
  {''.join(rows_svg)}
</g>"""
    return left_card + right_card


def generate_svg(mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    rng = random.Random(20270429)
    if mobile:
        width, height = 600, 616
        cam = IsoCamera(origin_x=300.0, origin_y=390.0, scale=21.2)
        beam_top_y = 172.0
    else:
        width, height = 1200, 640
        cam = IsoCamera(origin_x=600.0, origin_y=386.0, scale=23.4)
        beam_top_y = 112.0

    title = (
        "THE AKSHAT ENGINE — Living floating isometric city for Akshat Awasthi, "
        "CSE undergraduate at SRM IST (KTR), Class of 2027, focusing on Backend, AI/ML, and DevOps. "
        "Cargo drones assemble modular floors while light pulses connect the core reactor to four districts: "
        "NoteForge Pro, ResearchPilot AI, Degree Planner, and Deep-Sea Rescue."
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="engineTitle engineDesc">',
        f'<title id="engineTitle">THE AKSHAT ENGINE — {esc(mode.upper())} {"MOBILE" if mobile else "DESKTOP"}</title>',
        f'<desc id="engineDesc">{esc(title)}</desc>',
        build_defs(cam, t),
        build_styles(),
        build_backdrop(width, height, cam, t, rng, mobile),
        '<g class="city-float">',
        build_island_base(cam, t),
        build_city_structures(cam, t, rng, beam_top_y),
        "</g>",
        build_district_labels(cam, t, mobile),
        build_header_static(width, t, rng, mobile),
        "" if mobile else build_desktop_side_panels(t),
        f'<rect width="{width}" height="{height}" filter="url(#grain)" pointer-events="none"/>',
        "</svg>",
    ]
    return "\n".join(parts) + "\n"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, mode, mobile in [
        ("hero-dark.svg", "dark", False),
        ("hero-light.svg", "light", False),
        ("hero-mobile-dark.svg", "dark", True),
        ("hero-mobile-light.svg", "light", True),
    ]:
        svg = generate_svg(mode, mobile)
        ET.fromstring(svg)
        out = ASSETS_DIR / filename
        out.write_text(svg, encoding="utf-8")
        kb = out.stat().st_size / 1024.0
        assert kb < 500.0, f"{filename} exceeds 500 KB ({kb:.1f} KB)"
        print(f"Generated {filename:24s}  {kb:6.1f} KB  (valid XML, <500 KB)")


if __name__ == "__main__":
    main()

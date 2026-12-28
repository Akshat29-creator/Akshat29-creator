"""Generate Section 2: Living-Machine Tech Stack (6 categories, 3x2 desktop / 2x3 mobile).

Categories strictly verified from Akshat's resumes (_private/) and GitHub repos:
  Backend · AI / ML · Frontend · Databases · DevOps & Cloud · Programming Languages
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from iso import IsoCamera, esc, fmt, line_el, mix_color, poly_el, render_prism

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

CATEGORIES: list[dict[str, Any]] = [
    {
        "id": "backend",
        "title": "BACKEND",
        "color_key": "cyan",
        "cols": 3,
        "items": ["FastAPI", "Node.js", "REST APIs", "WebSockets", "SSE", "SQLAlchemy", "Pydantic", "OAuth", "JWT"],
        "tile_heights": [0.95, 0.72, 0.60, 0.68, 0.56, 0.78, 0.62, 0.52, 0.66],
    },
    {
        "id": "aiml",
        "title": "AI / ML",
        "color_key": "violet",
        "cols": 3,
        "items": ["LLMs", "LangGraph", "Multi-Agent", "RAG", "Vector Search", "LLM Eval", "Ollama", "YOLOv8", "Vision"],
        "tile_heights": [0.92, 0.86, 0.74, 0.80, 0.64, 0.68, 0.76, 0.88, 0.58],
    },
    {
        "id": "frontend",
        "title": "FRONTEND",
        "color_key": "sky",
        "cols": 3,
        "items": ["React", "Next.js", "Tailwind CSS", "Framer Motion", "React Flow", "Zustand", "React Query"],
        "tile_heights": [0.94, 0.88, 0.70, 0.64, 0.76, 0.58, 0.72],
    },
    {
        "id": "databases",
        "title": "DATABASES",
        "color_key": "amber",
        "cols": 2,
        "items": ["PostgreSQL", "pgvector", "MongoDB", "Redis", "MinIO"],
        "tile_heights": [0.96, 0.84, 0.64, 0.80, 0.70],
    },
    {
        "id": "devops",
        "title": "DEVOPS & CLOUD",
        "color_key": "magenta",
        "cols": 3,
        "items": ["Docker", "Compose", "Kubernetes", "AWS", "GH Actions", "OTel", "Prometheus", "Grafana", "Git"],
        "tile_heights": [0.96, 0.74, 0.84, 0.68, 0.82, 0.62, 0.76, 0.66, 0.56],
    },
    {
        "id": "languages",
        "title": "LANGUAGES",
        "color_key": "emerald",
        "cols": 2,
        "items": ["Python", "TypeScript", "C++", "JavaScript", "SQL"],
        "tile_heights": [0.96, 0.90, 0.76, 0.70, 0.64],
    },
]


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#040816",
            "bg1": "#080f24",
            "card_bg": "#081228",
            "card_op": "0.88",
            "card_stroke": "#214275",
            "slab_top": "#101e40",
            "slab_left": "#0b1530",
            "slab_right": "#060c1f",
            "tile_top": "#1c3161",
            "tile_left": "#132248",
            "tile_right": "#0a1127",
            "tile_edge": "#2f5696",
            "pill_bg": "#0d1a36",
            "pill_stroke": "#234375",
            "text_main": "#ecf5ff",
            "text_sub": "#a8c4e8",
            "text_muted": "#6e8db8",
            "grain_op": "0.024",
            "colors": {
                "cyan": "#00e5ff",
                "violet": "#a78bfa",
                "sky": "#38bdf8",
                "amber": "#fbbf24",
                "magenta": "#ff2e93",
                "emerald": "#34d399",
            },
        }
    return {
        "mode": "light",
        "bg0": "#f3f7fe",
        "bg1": "#e7eefb",
        "card_bg": "#ffffff",
        "card_op": "0.92",
        "card_stroke": "#a5bce0",
        "slab_top": "#eaf1fc",
        "slab_left": "#c6d6ef",
        "slab_right": "#9fb4d8",
        "tile_top": "#f8fbff",
        "tile_left": "#cddcf5",
        "tile_right": "#96add4",
        "tile_edge": "#5d79a8",
        "pill_bg": "#eff4fc",
        "pill_stroke": "#bfd0eb",
        "text_main": "#0f172a",
        "text_sub": "#29384e",
        "text_muted": "#4b5e78",
        "grain_op": "0.015",
        "colors": {
            "cyan": "#0284c7",
            "violet": "#6d28d9",
            "sky": "#0369a1",
            "amber": "#d97706",
            "magenta": "#db2777",
            "emerald": "#059669",
        },
    }


def render_iso_cluster(cx: float, cy: float, scale: float, cat: dict[str, Any], accent: str, t: dict[str, Any], mod_idx: int) -> str:
    is_dark = t["mode"] == "dark"
    cam = IsoCamera(origin_x=cx, origin_y=cy, scale=scale)
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=scale)
    cols = cat["cols"]
    n = len(cat["items"])
    rows = (n + cols - 1) // cols

    cell, gap = 0.86, 0.14
    half_x = (cols * cell) * 0.5 + 0.22
    half_y = (rows * cell) * 0.5 + 0.22

    out = [
        render_prism(
            cam, -half_x, half_x, -half_y, half_y, -0.32, 0.0,
            mix_color(t["slab_top"], accent, 0.12), t["slab_left"], t["slab_right"],
            edge_color=accent, edge_width=0.82, top_rim=accent, top_rim_opacity=0.82,
        ),
        line_el(cam.project(-half_x + 0.1, 0, 0.01), cam.project(half_x - 0.1, 0, 0.01), accent, 0.5, opacity=0.32),
        line_el(cam.project(0, -half_y + 0.1, 0.01), cam.project(0, half_y - 0.1, 0.01), accent, 0.5, opacity=0.32),
    ]

    tiles: list[tuple[float, str]] = []
    start_x = -(cols * cell) * 0.5
    start_y = -(rows * cell) * 0.5
    heights = cat["tile_heights"]
    tw = (cell - gap) * 0.5

    for idx in range(n):
        r, c = divmod(idx, cols)
        row_count = min(cols, n - r * cols)
        row_offset = (cols - row_count) * cell * 0.5
        tile_cx = start_x + row_offset + c * cell + gap * 0.5 + tw
        tile_cy = start_y + r * cell + gap * 0.5 + tw
        h = heights[idx % len(heights)]
        rim = mix_color(accent, "#ffffff", 0.42) if is_dark else accent
        ax, ay = cam.project(tile_cx, tile_cy, 0.02)
        tile_svg = render_prism(
            local, -tw, tw, -tw, tw, 0.0, h,
            mix_color(t["tile_top"], accent, 0.24 + (h - 0.5) * 0.35),
            mix_color(t["tile_left"], accent, 0.15),
            mix_color(t["tile_right"], accent, 0.10),
            edge_color=t["tile_edge"], edge_width=0.58, top_rim=rim, top_rim_opacity=0.88,
        )
        die_pts = [local.project(-0.14, -0.14, h + 0.02), local.project(0.14, -0.14, h + 0.02), local.project(0.14, 0.14, h + 0.02), local.project(-0.14, 0.14, h + 0.02)]
        delay = -(mod_idx * 1.35 + (r + c) * 0.26)
        die_extra = f'class="die-glow" style="--d:{fmt(delay, 2)}s"'
        tiles.append((tile_cx + tile_cy, f'<g transform="translate({fmt(ax)},{fmt(ay)})"><g class="tile-wave" style="--d:{fmt(delay, 2)}s">{tile_svg}{poly_el(die_pts, accent, None, 0, extra=die_extra)}</g></g>'))

    tiles.sort(key=lambda kv: kv[0])
    out.append("".join(kv[1] for kv in tiles))
    return "".join(out)


def render_chip_pills(items: list[str], x_start: float, y_start: float, max_w: float, t: dict[str, Any], font_size: float, pill_h: float, gap_x: float, gap_y: float) -> str:
    char_w = font_size * 0.59
    pad_x = 7.0 if font_size < 11 else 9.0
    cur_x, cur_y = x_start, y_start
    out: list[str] = []
    for name in items:
        pw = len(name) * char_w + pad_x * 2
        if cur_x > x_start and cur_x + pw > x_start + max_w:
            cur_x = x_start
            cur_y += pill_h + gap_y
        out.append(
            f'<rect x="{fmt(cur_x)}" y="{fmt(cur_y)}" width="{fmt(pw)}" height="{fmt(pill_h)}" rx="4" '
            f'fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="0.75"/>'
            f'<text x="{fmt(cur_x + pw * 0.5)}" y="{fmt(cur_y + pill_h * 0.5 + font_size * 0.35)}" '
            f'text-anchor="middle" font-size="{fmt(font_size)}" fill="{t["text_sub"]}" class="mono">{esc(name)}</text>'
        )
        cur_x += pw + gap_x
    return "".join(out)


def build_defs(t: dict[str, Any]) -> str:
    is_dark = t["mode"] == "dark"
    return f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t['bg0']}"/><stop offset="100%" stop-color="{t['bg1']}"/></linearGradient>
  <linearGradient id="busGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['colors']['cyan']}"/>
    <stop offset="35%" stop-color="{t['colors']['violet']}"/>
    <stop offset="70%" stop-color="{t['colors']['magenta']}"/>
    <stop offset="100%" stop-color="{t['colors']['emerald']}"/>
  </linearGradient>
  <radialGradient id="topGlow" cx="50%" cy="22%" r="60%">
    <stop offset="0%" stop-color="{t['colors']['violet']}" stop-opacity="{'0.14' if is_dark else '0.07'}"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0"/>
  </radialGradient>
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n" result="g"/><feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer></filter>
</defs>"""


def build_styles() -> str:
    return f"""
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .tile-wave {{ animation: tileWave 12s cubic-bezier(.22,.82,.32,1) var(--d, 0s) infinite; transform-origin: 0px 0px; }}
  @keyframes tileWave {{
    0%, 72%, 100% {{ transform: translateY(0px) scale(1, 1); opacity: 1; }}
    76% {{ transform: translateY(-18px) scale(0.95, 1.06); opacity: 0.92; animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    81% {{ transform: translateY(0px) scale(1, 1); opacity: 1; animation-timing-function: ease-out; }}
    83.5% {{ transform: translateY(0px) scale(1.15, 0.82); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    87% {{ transform: translateY(-4px) scale(0.95, 1.07); animation-timing-function: ease-in-out; }}
    91% {{ transform: translateY(0px) scale(1.02, 0.98); }}
    95% {{ transform: translateY(0px) scale(1, 1); }}
  }}
  .die-glow {{ animation: dieLight 12s ease-out var(--d, 0s) infinite; opacity: 0.78; }}
  @keyframes dieLight {{ 0%, 74%, 100% {{ opacity: 0.76; }} 83% {{ opacity: 1; }} }}
  .mod-bar {{ animation: barG 12s ease-out var(--d, 0s) infinite; opacity: 0.78; }}
  @keyframes barG {{ 0%, 18%, 100% {{ opacity: 0.72; }} 6% {{ opacity: 1; }} }}
  .bus-pulse {{ stroke-dasharray: 12 20; animation: busFlow 2.6s linear infinite; }}
  @keyframes busFlow {{ from {{ stroke-dashoffset: 64; }} to {{ stroke-dashoffset: 0; }} }}
  .energy-orb {{ opacity: 0.92; }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }}
    .tile-wave {{ transform: none !important; opacity: 1 !important; }}
    .energy-orb {{ opacity: 0 !important; }}
  }}
]]></style>"""


def generate_svg(mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    if mobile:
        width, height, header_fs = 600, 770, 20.0
    else:
        width, height, header_fs = 1200, 424, 15.5

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="stackTitle stackDesc">',
        f'<title id="stackTitle">Technology Stack — {esc(mode.upper())} {"MOBILE" if mobile else "DESKTOP"}</title>',
        '<desc id="stackDesc">Six verified isometric technology modules: Backend, AI/ML (including Vector Search), Frontend, Databases, DevOps and Cloud, and Programming Languages.</desc>',
        build_defs(t),
        build_styles(),
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>',
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#topGlow)"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["card_stroke"]}" stroke-width="1"/>',
    ]

    hx, hy = (24, 34) if mobile else (28, 28)
    parts.append(
        f'<circle cx="{hx + 4}" cy="{hy - 4}" r="3.2" fill="{t["colors"]["cyan"]}" filter="url(#glowS)"/>'
        f'<text x="{hx + 16}" y="{hy}" font-size="{fmt(header_fs)}" font-weight="700" letter-spacing="1.4" fill="{t["text_main"]}" class="mono">TECH STACK</text>'
    )
    if not mobile:
        parts.append(
            f'<text x="{width - 28}" y="{hy}" text-anchor="end" font-size="9.5" letter-spacing="1.2" fill="{t["text_muted"]}" class="mono">'
            f"CORE CS: DSA &#183; SYSTEM DESIGN</text>"
        )
    parts.append(f'<line x1="{hx}" y1="{hy + 12}" x2="{width - hx}" y2="{hy + 12}" stroke="{t["card_stroke"]}" stroke-width="0.8" opacity="0.85"/>')

    if not mobile:
        # Roomy 3x2 cyberpunk motherboard grid — wide 369px cards!
        pad_x, gap_x, gap_y, start_y = 28, 18, 16, 56
        card_w = (width - 2 * pad_x - 2 * gap_x) / 3.0  # 369.3 px
        card_h = 166
        for i, cat in enumerate(CATEGORIES):
            row, col = divmod(i, 3)
            xl = pad_x + col * (card_w + gap_x)
            yt = start_y + row * (card_h + gap_y)
            accent = t["colors"][cat["color_key"]]
            sc = 21.5 if cat["cols"] == 3 else 23.0
            parts.append(
                f'<g>'
                f'<rect x="{fmt(xl)}" y="{fmt(yt)}" width="{fmt(card_w)}" height="{card_h}" rx="10" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["card_stroke"]}" stroke-width="1"/>'
                f'<line x1="{fmt(xl + 14)}" y1="{fmt(yt)}" x2="{fmt(xl + card_w - 14)}" y2="{fmt(yt)}" stroke="{accent}" stroke-width="2.0" class="mod-bar" style="--d:{fmt(i * 1.8, 2)}s"/>'
                + render_iso_cluster(xl + 72, yt + 96, sc, cat, accent, t, i)
                + f'<text x="{fmt(xl + 146)}" y="{fmt(yt + 32)}" font-size="11.2" font-weight="700" letter-spacing="1.2" fill="{accent}" class="mono">{esc(cat["title"])}</text>'
                + f'<line x1="{fmt(xl + 146)}" y1="{fmt(yt + 41)}" x2="{fmt(xl + card_w - 16)}" y2="{fmt(yt + 41)}" stroke="{t["card_stroke"]}" stroke-width="0.7" opacity="0.65"/>'
                + render_chip_pills(cat["items"], xl + 146, yt + 54, card_w - 160, t, font_size=9.5, pill_h=23, gap_x=5.5, gap_y=7)
                + "</g>"
            )
            if col < 2:
                px1 = xl + card_w
                parts.append(f'<line x1="{fmt(px1)}" y1="{fmt(yt + card_h * 0.5)}" x2="{fmt(px1 + gap_x)}" y2="{fmt(yt + card_h * 0.5)}" stroke="{accent}" stroke-width="2.0" class="bus-pulse"/>')
                parts.append(f'<circle cx="{fmt(px1)}" cy="{fmt(yt + card_h * 0.5)}" r="2.6" fill="{accent}"/>')
                parts.append(f'<circle cx="{fmt(px1 + gap_x)}" cy="{fmt(yt + card_h * 0.5)}" r="2.6" fill="{t["colors"][CATEGORIES[i + 1]["color_key"]]}"/>')
        # Subtle neon energy bus strictly along the 16px corridor BETWEEN Row 1 and Row 2 (zero text overlap!)
        bus_y = start_y + card_h + gap_y * 0.5
        bus_d = f"M{fmt(pad_x + 20)},{fmt(bus_y)}L{fmt(width - pad_x - 20)},{fmt(bus_y)}"
        parts.append(f'<line x1="{fmt(pad_x + 20)}" y1="{fmt(bus_y)}" x2="{fmt(width - pad_x - 20)}" y2="{fmt(bus_y)}" stroke="url(#busGrad)" stroke-width="1.2" opacity="0.45"/>')
        parts.append(f'<circle class="energy-orb" r="3.4" fill="{t["colors"]["cyan"]}" filter="url(#glowS)"><animateMotion dur="6s" repeatCount="indefinite" path="{bus_d}"/></circle>')
        parts.append(f'<circle class="energy-orb" r="3.4" fill="{t["colors"]["magenta"]}" filter="url(#glowS)"><animateMotion dur="6s" repeatCount="indefinite" begin="-3s" path="{bus_d}"/></circle>')
    else:
        # 2x3 mobile grid with big readable text at 375px!
        pad_x, gap_x, gap_y, start_y = 20, 14, 14, 66
        col_w = (width - 2 * pad_x - gap_x) / 2.0  # 273 px
        row_h = 208
        for i, cat in enumerate(CATEGORIES):
            row, col = divmod(i, 2)
            xl = pad_x + col * (col_w + gap_x)
            yt = start_y + row * (row_h + gap_y)
            accent = t["colors"][cat["color_key"]]
            sc = 16.8 if cat["cols"] == 3 else 18.8
            parts.append(
                f'<g>'
                f'<rect x="{fmt(xl)}" y="{fmt(yt)}" width="{fmt(col_w)}" height="{row_h}" rx="10" fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["card_stroke"]}" stroke-width="1"/>'
                f'<line x1="{fmt(xl + 12)}" y1="{fmt(yt)}" x2="{fmt(xl + col_w - 12)}" y2="{fmt(yt)}" stroke="{accent}" stroke-width="2.2" class="mod-bar" style="--d:{fmt(i * 1.8, 2)}s"/>'
                f'<text x="{fmt(xl + 14)}" y="{fmt(yt + 25)}" font-size="13.2" font-weight="700" letter-spacing="0.8" fill="{accent}" class="mono">{esc(cat["title"])}</text>'
                + render_iso_cluster(xl + col_w * 0.5, yt + 76, sc, cat, accent, t, i)
                + render_chip_pills(cat["items"], xl + 12, yt + 114, col_w - 24, t, font_size=11.0, pill_h=24, gap_x=5, gap_y=6)
                + "</g>"
            )
        parts.append(
            f'<text x="{width * 0.5}" y="{height - 20}" text-anchor="middle" font-size="12" letter-spacing="1.3" fill="{t["text_muted"]}" class="mono">'
            f"CORE CS: DSA &#183; SYSTEM DESIGN</text>"
        )

    parts.append(f'<rect width="{width}" height="{height}" rx="12" filter="url(#grain)" pointer-events="none"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, mode, mobile in [
        ("stack-dark.svg", "dark", False),
        ("stack-light.svg", "light", False),
        ("stack-mobile-dark.svg", "dark", True),
        ("stack-mobile-light.svg", "light", True),
    ]:
        svg = generate_svg(mode, mobile)
        ET.fromstring(svg)
        out = ASSETS_DIR / filename
        out.write_text(svg, encoding="utf-8")
        kb = out.stat().st_size / 1024.0
        assert kb < 500.0, f"{filename} exceeds 500 KB ({kb:.1f} KB)"
        print(f"Generated {filename:26s}  {kb:5.1f} KB  (valid XML, <500 KB)")


if __name__ == "__main__":
    main()

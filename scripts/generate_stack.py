"""Generate Section 2: Living-Machine Tech Stack SVGs (12s wave drop + packet flow).

Matches "THE AKSHAT ENGINE" 30-degree isometric camera, lighting, and palette.
Outputs dark, light, mobile-dark, and mobile-light SVGs with zero JS and
inline prefers-reduced-motion support. All skills come strictly from _private/.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from iso import (
    IsoCamera,
    esc,
    fmt,
    line_el,
    mix_color,
    poly_el,
    render_prism,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"

MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# Strictly verified from Akshat's resumes in _private/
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
        "id": "devops",
        "title": "DEVOPS & CLOUD",
        "color_key": "magenta",
        "cols": 3,
        "items": ["Docker", "Compose", "Kubernetes", "AWS", "GH Actions", "OTel", "Prometheus", "Grafana", "Git"],
        "tile_heights": [0.96, 0.74, 0.84, 0.68, 0.82, 0.62, 0.76, 0.66, 0.56],
    },
    {
        "id": "data",
        "title": "DATABASES",
        "color_key": "amber",
        "cols": 2,
        "items": ["PostgreSQL", "pgvector", "MongoDB", "Redis", "MinIO"],
        "tile_heights": [0.96, 0.84, 0.64, 0.80, 0.70],
    },
    {
        "id": "lang_fe",
        "title": "LANGUAGES & UI",
        "color_key": "sky",
        "cols": 3,
        "items": ["Python", "TypeScript", "C++", "JavaScript", "SQL", "React", "Next.js", "Tailwind"],
        "tile_heights": [0.96, 0.90, 0.72, 0.70, 0.64, 0.80, 0.82, 0.58],
    },
]


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#040816",
            "bg1": "#080f24",
            "card_bg": "#081228",
            "card_op": "0.86",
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
            "grain_op": "0.025",
            "colors": {
                "cyan": "#00e5ff",
                "violet": "#a78bfa",
                "magenta": "#ff2e93",
                "amber": "#fbbf24",
                "sky": "#38bdf8",
            },
        }
    return {
        "mode": "light",
        "bg0": "#f3f7fe",
        "bg1": "#e7eefb",
        "card_bg": "#ffffff",
        "card_op": "0.90",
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
        "grain_op": "0.016",
        "colors": {
            "cyan": "#0284c7",
            "violet": "#6d28d9",
            "magenta": "#db2777",
            "amber": "#d97706",
            "sky": "#0369a1",
        },
    }


def render_iso_cluster(
    cx: float,
    cy: float,
    scale: float,
    cat: dict[str, Any],
    accent: str,
    t: dict[str, Any],
    mod_idx: int,
) -> str:
    """Render a beveled 3D slab carrying extruded tiles that wave-drop, bounce, and light up."""
    is_dark = t["mode"] == "dark"
    cam = IsoCamera(origin_x=cx, origin_y=cy, scale=scale)
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=scale)
    cols = cat["cols"]
    n = len(cat["items"])
    rows = (n + cols - 1) // cols

    cell = 0.88
    gap = 0.14
    half_x = (cols * cell) * 0.5 + 0.24
    half_y = (rows * cell) * 0.5 + 0.24

    out = [
        render_prism(
            cam, -half_x, half_x, -half_y, half_y, -0.34, 0.0,
            mix_color(t["slab_top"], accent, 0.12),
            t["slab_left"], t["slab_right"],
            edge_color=accent, edge_width=0.85, top_rim=accent, top_rim_opacity=0.82,
        ),
        line_el(cam.project(-half_x + 0.1, 0, 0.01), cam.project(half_x - 0.1, 0, 0.01), accent, 0.55, opacity=0.35),
        line_el(cam.project(0, -half_y + 0.1, 0.01), cam.project(0, half_y - 0.1, 0.01), accent, 0.55, opacity=0.35),
    ]

    tiles: list[tuple[float, str]] = []
    start_x = -(cols * cell) * 0.5
    start_y = -(rows * cell) * 0.5
    heights = cat["tile_heights"]
    tw = (cell - gap) * 0.5

    for idx in range(n):
        r = idx // cols
        c = idx % cols
        row_count = min(cols, n - r * cols)
        row_offset = (cols - row_count) * cell * 0.5
        x0 = start_x + row_offset + c * cell + gap * 0.5
        y0 = start_y + r * cell + gap * 0.5
        tile_cx = x0 + tw
        tile_cy = y0 + tw
        h = heights[idx % len(heights)]
        rim = mix_color(accent, "#ffffff", 0.42) if is_dark else accent
        chip_top = mix_color(t["tile_top"], accent, 0.24 + (h - 0.5) * 0.35)
        chip_left = mix_color(t["tile_left"], accent, 0.15)
        chip_right = mix_color(t["tile_right"], accent, 0.10)

        # Anchor at exact base center (0,0) so squash/bounce hugs the slab seam!
        ax, ay = cam.project(tile_cx, tile_cy, 0.02)
        tile_svg = render_prism(
            local, -tw, tw, -tw, tw, 0.0, h,
            chip_top, chip_left, chip_right,
            edge_color=t["tile_edge"], edge_width=0.6,
            top_rim=rim, top_rim_opacity=0.88,
        )
        die_pts = [
            local.project(-0.14, -0.14, h + 0.02),
            local.project(0.14, -0.14, h + 0.02),
            local.project(0.14, 0.14, h + 0.02),
            local.project(-0.14, 0.14, h + 0.02),
        ]
        # Negative stagger across 12s ensures most tiles are landed & lit at t=0!
        delay = -(mod_idx * 1.45 + (r + c) * 0.28)
        die_extra = f'class="die-glow" style="--d:{fmt(delay, 2)}s"'
        tile_html = (
            f'<g transform="translate({fmt(ax)},{fmt(ay)})">'
            f'<g class="tile-wave" style="--d:{fmt(delay, 2)}s">'
            f"{tile_svg}"
            f'{poly_el(die_pts, accent, None, 0, extra=die_extra)}'
            f"</g></g>"
        )
        tiles.append((tile_cx + tile_cy, tile_html))

    tiles.sort(key=lambda kv: kv[0])
    out.append("".join(kv[1] for kv in tiles))
    return "".join(out)


def render_chip_pills(
    items: list[str],
    x_start: float,
    y_start: float,
    max_w: float,
    t: dict[str, Any],
    font_size: float,
    pill_h: float,
    gap_x: float,
    gap_y: float,
) -> str:
    char_w = font_size * 0.59
    pad_x = 6.5 if font_size < 11 else 9.5
    cur_x = x_start
    cur_y = y_start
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
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['bg0']}"/>
    <stop offset="100%" stop-color="{t['bg1']}"/>
  </linearGradient>
  <linearGradient id="busGrad" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{t['colors']['cyan']}"/>
    <stop offset="30%" stop-color="{t['colors']['violet']}"/>
    <stop offset="60%" stop-color="{t['colors']['magenta']}"/>
    <stop offset="82%" stop-color="{t['colors']['amber']}"/>
    <stop offset="100%" stop-color="{t['colors']['sky']}"/>
  </linearGradient>
  <radialGradient id="topGlow" cx="50%" cy="22%" r="60%">
    <stop offset="0%" stop-color="{t['colors']['violet']}" stop-opacity="{'0.14' if is_dark else '0.07'}"/>
    <stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0"/>
  </radialGradient>
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%">
    <feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/>
    <feColorMatrix type="saturate" values="0" in="n" result="g"/>
    <feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer>
  </filter>
</defs>"""


def build_styles() -> str:
    return f"""
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}

  /* Tiles wave-drop, squash, bounce, settle cleanly (12.0s cycle, exact base origin 0,0) */
  .tile-wave {{
    animation: tileWave 12s cubic-bezier(.22,.82,.32,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes tileWave {{
    0%, 72%, 100% {{ transform: translateY(0px) scale(1, 1); opacity: 1; }}
    76% {{ transform: translateY(-20px) scale(0.95, 1.06); opacity: 0.92; animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    81% {{ transform: translateY(0px) scale(1, 1); opacity: 1; animation-timing-function: ease-out; }}
    83.5% {{ transform: translateY(0px) scale(1.16, 0.80); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    87% {{ transform: translateY(-5px) scale(0.94, 1.08); animation-timing-function: ease-in-out; }}
    91% {{ transform: translateY(0px) scale(1.03, 0.97); }}
    95% {{ transform: translateY(0px) scale(1, 1); }}
  }}

  /* Die core lights up brightly right after landing */
  .die-glow {{
    animation: dieLight 12s ease-out var(--d, 0s) infinite;
    opacity: 0.78;
  }}
  @keyframes dieLight {{
    0%, 74%, 100% {{ opacity: 0.75; }}
    83% {{ opacity: 1.0; }}
    92% {{ opacity: 0.95; }}
  }}

  /* Pin flash as energy packet jumps between modules */
  .pin-flash {{
    animation: pinF 12s ease-out var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes pinF {{
    0%, 10%, 100% {{ transform: scale(1); opacity: 0.75; }}
    3% {{ transform: scale(1.65); opacity: 1; }}
  }}

  /* Module top bar glint when packet arrives */
  .mod-bar {{
    animation: barG 12s ease-out var(--d, 0s) infinite;
    opacity: 0.78;
  }}
  @keyframes barG {{
    0%, 18%, 100% {{ opacity: 0.72; }}
    6% {{ opacity: 1; }}
  }}

  .bus-pulse {{ stroke-dasharray: 12 20; animation: busFlow 2.6s linear infinite; }}
  @keyframes busFlow {{ from {{ stroke-dashoffset: 64; }} to {{ stroke-dashoffset: 0; }} }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }}
    .tile-wave {{ transform: none !important; opacity: 1 !important; }}
  }}
]]></style>"""


def generate_svg(mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    if mobile:
        width, height = 600, 694
        header_fs = 20.0
    else:
        width, height = 1200, 358
        header_fs = 15.5

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="stackTitle stackDesc">',
        f'<title id="stackTitle">Tech Stack — Isometric Modules ({esc(mode.upper())} {"MOBILE" if mobile else "DESKTOP"})</title>',
        '<desc id="stackDesc">Verified tech stack grouped into five isometric tile modules: Backend, AI/ML (including Vector Search), DevOps and Cloud, Databases, and Languages and UI. Tiles drop in a wave, bounce, and pass an energy packet between modules.</desc>',
        build_defs(t),
        build_styles(),
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>',
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#topGlow)"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["card_stroke"]}" stroke-width="1"/>',
    ]

    hx = 28 if not mobile else 24
    hy = 28 if not mobile else 34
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
        pad_x, gap, card_y, card_h = 28, 16, 58, 274
        card_w = (width - 2 * pad_x - 4 * gap) / 5.0
        bus_y = card_y + 102

        for i, cat in enumerate(CATEGORIES):
            cx_left = pad_x + i * (card_w + gap)
            accent = t["colors"][cat["color_key"]]
            parts.append(
                f'<g>'
                f'<rect x="{fmt(cx_left)}" y="{card_y}" width="{fmt(card_w)}" height="{card_h}" rx="10" '
                f'fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["card_stroke"]}" stroke-width="1"/>'
                f'<line x1="{fmt(cx_left + 12)}" y1="{card_y}" x2="{fmt(cx_left + card_w - 12)}" y2="{card_y}" stroke="{accent}" stroke-width="2.0" class="mod-bar" style="--d:{fmt(i * 2.2, 2)}s"/>'
                f'<text x="{fmt(cx_left + 14)}" y="{card_y + 22}" font-size="10.2" font-weight="700" letter-spacing="0.9" fill="{t["text_main"]}" class="mono">{esc(cat["title"])}</text>'
                + render_iso_cluster(cx_left + card_w * 0.5, card_y + 98, 22.8 if cat["cols"] == 3 else 24.8, cat, accent, t, i)
                + f'<line x1="{fmt(cx_left + 12)}" y1="{card_y + 156}" x2="{fmt(cx_left + card_w - 12)}" y2="{card_y + 156}" stroke="{t["card_stroke"]}" stroke-width="0.7" opacity="0.65"/>'
                + render_chip_pills(cat["items"], cx_left + 11, card_y + 170, card_w - 22, t, font_size=9.2, pill_h=22, gap_x=4.5, gap_y=7)
                + "</g>"
            )
            if i < len(CATEGORIES) - 1:
                x1 = cx_left + card_w
                x2 = x1 + gap
                next_col = t["colors"][CATEGORIES[i + 1]["color_key"]]
                parts.append(
                    f'<line x1="{fmt(x1)}" y1="{bus_y}" x2="{fmt(x2)}" y2="{bus_y}" stroke="{accent}" stroke-width="2.0" opacity="0.85" class="bus-pulse"/>'
                    f'<g transform="translate({fmt(x1)},{bus_y})"><circle cx="0" cy="0" r="2.8" fill="{accent}" class="pin-flash" style="--d:{fmt(i * 2.2 + 1.2, 2)}s"/></g>'
                    f'<g transform="translate({fmt(x2)},{bus_y})"><circle cx="0" cy="0" r="2.8" fill="{next_col}" class="pin-flash" style="--d:{fmt(i * 2.2 + 1.6, 2)}s"/></g>'
                )

        # Racing glowing energy packet passing from module 1 -> 5 along the bus!
        pkt_path = f"M{fmt(pad_x + card_w * 0.5)},{bus_y}L{fmt(width - pad_x - card_w * 0.5)},{bus_y}"
        parts.append(
            f'<circle r="4.8" fill="{t["colors"]["cyan"]}" filter="url(#glowS)">'
            f'<animateMotion dur="12s" repeatCount="indefinite" path="{pkt_path}"/>'
            f"</circle>"
            f'<circle r="2.2" fill="#ffffff">'
            f'<animateMotion dur="12s" repeatCount="indefinite" path="{pkt_path}"/>'
            f"</circle>"
        )
    else:
        pad_x, gap_x, gap_y = 22, 14, 14
        col_w = (width - 2 * pad_x - gap_x) / 2.0
        row_h = 212
        positions = [
            (pad_x, 66, col_w, row_h),
            (pad_x + col_w + gap_x, 66, col_w, row_h),
            (pad_x, 66 + row_h + gap_y, col_w, row_h),
            (pad_x + col_w + gap_x, 66 + row_h + gap_y, col_w, row_h),
            (pad_x, 66 + 2 * (row_h + gap_y), width - 2 * pad_x, 134),
        ]
        # Vertical glowing spine + packet traveling module to module
        spine_d = f"M{width * 0.5},120L{width * 0.5},{height - 76}"
        parts.append(f'<line x1="{width * 0.5}" y1="120" x2="{width * 0.5}" y2="{height - 76}" stroke="url(#busGrad)" stroke-width="2.4" opacity="0.35" class="bus-pulse"/>')
        for i, cat in enumerate(CATEGORIES):
            cx_left, cy_top, cw, ch = positions[i]
            accent = t["colors"][cat["color_key"]]
            is_wide = i == 4
            iso_cx = cx_left + (92 if is_wide else cw * 0.5)
            iso_cy = cy_top + (82 if is_wide else 80)
            iso_sc = 16.5 if is_wide else (17.5 if cat["cols"] == 3 else 19.5)
            pill_x = cx_left + (182 if is_wide else 12)
            pill_y = cy_top + (44 if is_wide else 118)
            pill_w = cw - (196 if is_wide else 24)
            parts.append(
                f'<g>'
                f'<rect x="{fmt(cx_left)}" y="{fmt(cy_top)}" width="{fmt(cw)}" height="{fmt(ch)}" rx="10" '
                f'fill="{t["card_bg"]}" fill-opacity="{t["card_op"]}" stroke="{t["card_stroke"]}" stroke-width="1"/>'
                f'<line x1="{fmt(cx_left + 12)}" y1="{fmt(cy_top)}" x2="{fmt(cx_left + cw - 12)}" y2="{fmt(cy_top)}" stroke="{accent}" stroke-width="2.2" class="mod-bar" style="--d:{fmt(i * 2.2, 2)}s"/>'
                f'<text x="{fmt(cx_left + 14)}" y="{fmt(cy_top + 25)}" font-size="13.5" font-weight="700" letter-spacing="0.8" fill="{t["text_main"]}" class="mono">{esc(cat["title"])}</text>'
                + render_iso_cluster(iso_cx, iso_cy, iso_sc, cat, accent, t, i)
                + render_chip_pills(cat["items"], pill_x, pill_y, pill_w, t, font_size=11.4, pill_h=24, gap_x=6, gap_y=6)
                + "</g>"
            )
        parts.append(f'<circle r="4.6" fill="{t["colors"]["cyan"]}" filter="url(#glowS)"><animateMotion dur="12s" repeatCount="indefinite" path="{spine_d}"/></circle>')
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

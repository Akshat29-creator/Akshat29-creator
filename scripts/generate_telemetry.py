"""Generate Live GitHub Telemetry & 3D Isometric Contribution Skyline SVGs.

Reads REAL data strictly from data/github_live.json (written by fetch_github.py).
Auto-fits the 3D isometric contribution voxel skyline strictly inside a bounded
glass bay using exact projected extents (zero overlap with KPIs or footer text).
Outputs dark, light, mobile-dark, and mobile-light SVGs with zero JS and
inline prefers-reduced-motion support.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

from iso import IsoCamera, esc, fmt, mix_color, render_prism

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
            "blue": "#38bdf8",
            "violet": "#a78bfa",
            "magenta": "#ff2e93",
            "amber": "#fbbf24",
            "green": "#4ade80",
            "zero_top": "#132245",
            "zero_side": "#0a1329",
            "zero_edge": "#213a66",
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
        "blue": "#0369a1",
        "violet": "#6d28d9",
        "magenta": "#db2777",
        "amber": "#d97706",
        "green": "#059669",
        "zero_top": "#dce6f6",
        "zero_side": "#c0d0ea",
        "zero_edge": "#9bb2d6",
        "text_main": "#0f172a",
        "text_sub": "#2d3c52",
        "text_muted": "#4b5e78",
        "grain_op": "0.014",
    }


def _bar_palette(count: int, max_c: int, t: dict[str, Any]) -> tuple[str, str, str, str]:
    if count <= 0:
        r_col = mix_color(t["zero_side"], "#000000", 0.25) if t["mode"] == "dark" else mix_color(t["zero_side"], "#334155", 0.14)
        return t["zero_top"], t["zero_side"], r_col, t["zero_edge"]
    ratio = count / max(1, max_c)
    if ratio < 0.22:
        col = t["blue"]
    elif ratio < 0.48:
        col = t["cyan"]
    elif ratio < 0.78:
        col = t["violet"]
    else:
        col = t["magenta"]
    top = mix_color(col, "#ffffff", 0.28) if t["mode"] == "dark" else col
    left = mix_color(col, t["bg0"], 0.24 if t["mode"] == "dark" else 0.14)
    right = mix_color(col, t["bg0"], 0.48 if t["mode"] == "dark" else 0.30)
    return top, left, right, col


def build_voxel_city(
    weeks: list[list[int]],
    max_c: int,
    box: tuple[float, float, float, float],
    t: dict[str, Any],
    max_h: float = 2.85,
) -> str:
    """Render an exact-fit 3D isometric contribution voxel skyline strictly inside `box`."""
    bx0, by0, bx1, by1 = box
    n_weeks = len(weeks)
    n_days = 7
    step = 1.0
    bw = 0.78
    ox = -n_weeks * step * 0.5
    oy = -n_days * step * 0.5
    pad = 0.35

    # Compute exact unit-scale projected bounding box across base slab + every voxel bar
    unit_cam = IsoCamera(origin_x=0.0, origin_y=0.0, scale=1.0)
    min_x = float("inf")
    max_x = float("-inf")
    min_y = float("inf")
    max_y = float("-inf")

    def _expand(x: float, y: float, z: float) -> None:
        nonlocal min_x, max_x, min_y, max_y
        px, py = unit_cam.project(x, y, z)
        if px < min_x:
            min_x = px
        if px > max_x:
            max_x = px
        if py < min_y:
            min_y = py
        if py > max_y:
            max_y = py

    for x in (ox - pad, ox + n_weeks * step + pad):
        for y in (oy - pad, oy + n_days * step + pad):
            for z in (-0.36, 0.0):
                _expand(x, y, z)

    for wi, week in enumerate(weeks):
        for di, count in enumerate(week[:7]):
            if count <= 0:
                continue
            x0 = ox + wi * step + (step - bw) * 0.5
            y0 = oy + di * step + (step - bw) * 0.5
            h = 0.42 + (count / max(1, max_c)) * max_h
            for x in (x0, x0 + bw):
                for y in (y0, y0 + bw):
                    _expand(x, y, h)

    unit_w = max(1e-6, max_x - min_x)
    unit_h = max(1e-6, max_y - min_y)
    target_w = bx1 - bx0
    target_h = by1 - by0
    scale = min(target_w / unit_w, target_h / unit_h)

    origin_x = (bx0 + bx1) * 0.5 - ((min_x + max_x) * 0.5) * scale
    origin_y = (by0 + by1) * 0.5 - ((min_y + max_y) * 0.5) * scale
    cam = IsoCamera(origin_x=origin_x, origin_y=origin_y, scale=scale)

    out = [
        render_prism(
            cam, ox - pad, ox + n_weeks * step + pad, oy - pad, oy + n_days * step + pad,
            -0.36, 0.0, t["zero_top"], t["zero_side"],
            mix_color(t["zero_side"], t["bg0"], 0.35),
            edge_color=t["cyan"], edge_width=0.75, top_rim=t["cyan"], top_rim_opacity=0.68,
        )
    ]

    cells: list[tuple[float, str]] = []
    for wi, week in enumerate(weeks):
        for di, count in enumerate(week[:7]):
            x0 = ox + wi * step + (step - bw) * 0.5
            y0 = oy + di * step + (step - bw) * 0.5
            if count <= 0:
                h = 0.08
                top, left, right, edge = _bar_palette(0, max_c, t)
                cells.append((x0 + y0, render_prism(cam, x0, x0 + bw, y0, y0 + bw, 0.0, h, top, left, right, edge_color=edge, edge_width=0.35)))
            else:
                h = 0.42 + (count / max(1, max_c)) * max_h
                top, left, right, edge = _bar_palette(count, max_c, t)
                svg = render_prism(
                    cam, x0, x0 + bw, y0, y0 + bw, 0.0, h, top, left, right,
                    edge_color=edge, edge_width=0.45,
                    top_rim="#ffffff" if t["mode"] == "dark" else edge,
                    top_rim_opacity=0.78,
                )
                delay = -(wi * 0.25)
                cells.append((x0 + y0, f'<g class="vox-glow" style="--d:{fmt(delay, 2)}s">{svg}</g>'))

    cells.sort(key=lambda kv: kv[0])
    out.append("".join(kv[1] for kv in cells))
    return "".join(out)


def _lang_color(item: dict[str, Any], t: dict[str, Any]) -> str:
    if item["name"] == "C" and t["mode"] == "dark":
        return "#94a3b8"
    return item["color"] or t["cyan"]


def generate_svg(snap: dict[str, Any], mode: str, mobile: bool) -> str:
    t = get_theme(mode)
    st = snap["stats"]
    all_weeks = snap["recent_weeks"]
    weeks = all_weeks[-16:] if mobile else all_weeks[-26:]
    max_c = max(1, max((c for w in weeks for c in w), default=1))
    langs = snap["active_languages"][:5]
    lang_total = max(1, sum(x["repos"] for x in langs))

    if mobile:
        width, height = 600, 622
        hx, hy, header_fs = 22, 32, 18.0
    else:
        width, height = 1200, 434
        hx, hy, header_fs = 28, 28, 15.5

    clip_def = (
        '<clipPath id="skyClip"><rect x="28" y="132" width="546" height="274" rx="10"/></clipPath>'
        if not mobile
        else '<clipPath id="skyClip"><rect x="20" y="206" width="560" height="252" rx="10"/></clipPath>'
    )

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="telTitle telDesc">',
        f'<title id="telTitle">Live GitHub Telemetry — {esc(mode.upper())} {"MOBILE" if mobile else "DESKTOP"}</title>',
        f'<desc id="telDesc">Live GitHub metrics for {esc(snap["login"])}: {st["public_repos"]} public repositories, {st["stars"]} stars, {st["followers"]} followers, {st["contributions_365d"]} contributions in the last 365 days across {st["active_days_365d"]} active days. Updated {esc(snap["updated_utc"])}.</desc>',
        f"""<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{t['bg0']}"/><stop offset="100%" stop-color="{t['bg1']}"/></linearGradient>
  <radialGradient id="voxHalo" cx="28%" cy="62%" r="42%"><stop offset="0%" stop-color="{t['violet']}" stop-opacity="{'0.18' if t['mode'] == 'dark' else '0.09'}"/><stop offset="100%" stop-color="{t['bg1']}" stop-opacity="0"/></radialGradient>
  {clip_def}
  <filter id="glowS" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.0" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="grain" x="0%" y="0%" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="2" stitchTiles="stitch" result="n"/><feColorMatrix type="saturate" values="0" in="n" result="g"/><feComponentTransfer in="g"><feFuncA type="linear" slope="{t['grain_op']}"/></feComponentTransfer></filter>
</defs>
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .sans {{ font-family: {SANS_FONT}; }}
  .live-dot {{ animation: lDot 2.2s ease-in-out infinite; }}
  @keyframes lDot {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
  .vox-glow {{ animation: vGlow 7.2s ease-in-out var(--d, 0s) infinite; }}
  @keyframes vGlow {{ 0%, 100% {{ opacity: 0.96; }} 50% {{ opacity: 0.72; }} }}
  .border-scan {{ stroke-dasharray: 120 3000; animation: bScan 8.0s linear infinite; }}
  @keyframes bScan {{ from {{ stroke-dashoffset: 3120; }} to {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }} }}
]]></style>""",
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>',
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#voxHalo)"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["cyan"]}" stroke-width="1.5" class="border-scan" opacity="0.75"/>',
        f'<circle cx="{hx + 4}" cy="{hy - 4}" r="3.4" fill="{t["green"]}" class="live-dot" filter="url(#glowS)"/>',
        f'<text x="{hx + 16}" y="{hy}" font-size="{fmt(header_fs)}" font-weight="700" letter-spacing="1.4" fill="{t["text_main"]}" class="mono">{"LIVE TELEMETRY" if mobile else "LIVE GITHUB TELEMETRY"}</text>',
        f'<text x="{width - hx}" y="{hy}" text-anchor="end" font-size="{"10.5" if mobile else "9.4"}" letter-spacing="1.0" fill="{t["text_muted"]}" class="mono">SYNCED &#183; {esc(snap["updated_utc"])}</text>',
        f'<line x1="{hx}" y1="{hy + 12}" x2="{width - hx}" y2="{hy + 12}" stroke="{t["border"]}" stroke-width="0.8" opacity="0.85"/>',
    ]

    kpis = [
        ("PUBLIC REPOS", str(st["public_repos"]), t["cyan"]),
        ("TOTAL STARS", str(st["stars"]), t["amber"]),
        ("FOLLOWERS", str(st["followers"]), t["violet"]),
        ("CONTRIBS · 365D", str(st["contributions_365d"]), t["magenta"]),
        ("ACTIVE DAYS", str(st["active_days_365d"]), t["green"]),
    ]

    if not mobile:
        # Top row: 5 KPI cards
        pad_x, gap, ky, kh = 28, 14, 54, 62
        kw = (width - 2 * pad_x - 4 * gap) / 5.0
        for i, (label, val, col) in enumerate(kpis):
            xl = pad_x + i * (kw + gap)
            parts.append(
                f'<rect x="{fmt(xl)}" y="{ky}" width="{fmt(kw)}" height="{kh}" rx="8" fill="{t["card_bg"]}" fill-opacity="0.90" stroke="{t["border"]}" stroke-width="0.9"/>'
                f'<line x1="{fmt(xl + 10)}" y1="{ky}" x2="{fmt(xl + kw - 10)}" y2="{ky}" stroke="{col}" stroke-width="2.0"/>'
                f'<text x="{fmt(xl + 14)}" y="{ky + 21}" font-size="9.0" letter-spacing="1.2" fill="{t["text_muted"]}" class="mono">{esc(label)}</text>'
                f'<text x="{fmt(xl + 14)}" y="{ky + 48}" font-size="24" font-weight="700" fill="{t["text_main"]}" class="sans">{esc(val)}</text>'
                f'<circle cx="{fmt(xl + kw - 16)}" cy="{ky + 36}" r="3.2" fill="{col}" opacity="0.88"/>'
            )

        # Lower-left glass bay: Bounded 3D Isometric Contribution Skyline (26 weeks)
        parts.append(
            f'<rect x="28" y="132" width="546" height="274" rx="10" fill="{t["card_bg"]}" fill-opacity="0.92" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="42" y1="132" x2="560" y2="132" stroke="{t["cyan"]}" stroke-width="2.0"/>'
            f'<text x="44" y="154" font-size="9.8" font-weight="700" letter-spacing="1.2" fill="{t["cyan"]}" class="mono">CONTRIBUTION SKYLINE &#183; 26W</text>'
        )
        for li, (lbl, col) in enumerate([("LOW", t["blue"]), ("MID", t["cyan"]), ("HIGH", t["violet"]), ("PEAK", t["magenta"])]):
            lx = 376 + li * 48
            parts.append(f'<rect x="{lx}" y="146" width="7" height="7" rx="1.5" fill="{col}"/><text x="{lx + 10}" y="153" font-size="7.8" fill="{t["text_muted"]}" class="mono">{lbl}</text>')

        parts.append(
            '<g clip-path="url(#skyClip)">'
            + build_voxel_city(weeks, max_c, box=(56, 166, 546, 384), t=t, max_h=2.8)
            + "</g>"
        )
        parts.append(
            f'<text x="44" y="394" font-size="8.6" letter-spacing="0.9" fill="{t["text_muted"]}" class="mono">PEAK {st["max_day"]}/DAY &#183; {st["active_days_365d"]}/365 ACTIVE DAYS</text>'
            f'<text x="558" y="394" text-anchor="end" font-size="8.6" letter-spacing="0.9" fill="{t["text_muted"]}" class="mono">PAST 26 WEEKS &#8594; NOW</text>'
        )

        # Lower-right panel: 365-Day Breakdown + Active Languages
        rx, ry, rw, rh = 592, 132, 580, 274
        parts.append(
            f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="10" fill="{t["card_bg"]}" fill-opacity="0.92" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="{rx + 14}" y1="{ry}" x2="{rx + rw - 14}" y2="{ry}" stroke="{t["magenta"]}" stroke-width="2.0"/>'
            f'<text x="{rx + 18}" y="{ry + 22}" font-size="9.8" font-weight="700" letter-spacing="1.2" fill="{t["magenta"]}" class="mono">CONTRIBUTION BREAKDOWN &#183; 365D</text>'
        )

        # 4 metric tiles inside right panel
        mini_stats = [
            ("COMMITS", str(st["commits_365d"]), t["cyan"]),
            ("PULL REQUESTS", str(st["prs_365d"]), t["violet"]),
            ("LONGEST STREAK", f"{st['longest_streak']}d", t["amber"]),
            ("CURRENT STREAK", f"{st['current_streak']}d", t["green"]),
        ]
        mw = (rw - 36 - 3 * 10) / 4.0
        for i, (lbl, val, col) in enumerate(mini_stats):
            mx = rx + 18 + i * (mw + 10)
            parts.append(
                f'<rect x="{fmt(mx)}" y="{ry + 36}" width="{fmt(mw)}" height="62" rx="7" fill="{t["row_bg"]}" stroke="{t["border"]}" stroke-width="0.7"/>'
                f'<text x="{fmt(mx + 12)}" y="{ry + 56}" font-size="8.2" letter-spacing="0.9" fill="{t["text_muted"]}" class="mono">{esc(lbl)}</text>'
                f'<text x="{fmt(mx + 12)}" y="{ry + 83}" font-size="21" font-weight="700" fill="{col}" class="sans">{esc(val)}</text>'
            )

        # Divider + Active Languages Spectrum
        parts.append(
            f'<line x1="{rx + 18}" y1="{ry + 118}" x2="{rx + rw - 18}" y2="{ry + 118}" stroke="{t["border"]}" stroke-width="0.7" opacity="0.75"/>'
            f'<text x="{rx + 18}" y="{ry + 142}" font-size="9.6" font-weight="700" letter-spacing="1.2" fill="{t["violet"]}" class="mono">ACTIVE LANGUAGES</text>'
            f'<text x="{rx + rw - 18}" y="{ry + 142}" text-anchor="end" font-size="8.6" letter-spacing="0.8" fill="{t["text_muted"]}" class="mono">PRIMARY REPOS PUSHED SINCE 2025</text>'
        )
        bar_x, bar_y, bar_w = rx + 18.0, ry + 154.0, rw - 36.0
        cx_bar = bar_x
        for item in langs:
            sw = (item["repos"] / lang_total) * bar_w
            col = _lang_color(item, t)
            parts.append(f'<rect x="{fmt(cx_bar)}" y="{fmt(bar_y)}" width="{fmt(max(4.0, sw - 2.5))}" height="10" rx="3" fill="{col}"/>')
            cx_bar += sw

        # Clean 2-column language legend grid
        for idx, item in enumerate(langs):
            pct = (item["repos"] / lang_total) * 100.0
            col = _lang_color(item, t)
            lc, lr = idx % 2, idx // 2
            lx = rx + 18 + lc * 276
            ly = ry + 188 + lr * 26
            parts.append(
                f'<rect x="{lx}" y="{ly - 9}" width="260" height="21" rx="4" fill="{t["row_bg"]}" opacity="0.75"/>'
                f'<circle cx="{lx + 11}" cy="{ly + 1.5}" r="3.6" fill="{col}"/>'
                f'<text x="{lx + 22}" y="{ly + 5}" font-size="10.2" font-weight="600" fill="{t["text_main"]}" class="mono">{esc(item["name"])}</text>'
                f'<text x="{lx + 248}" y="{ly + 5}" text-anchor="end" font-size="9.6" fill="{t["text_muted"]}" class="mono">{pct:.0f}% ({item["repos"]} {"repo" if item["repos"] == 1 else "repos"})</text>'
            )
    else:
        # Mobile KPI 3 + 2 grid
        pad_x, gap = 20, 10
        kw3 = (width - 2 * pad_x - 2 * gap) / 3.0
        for i, (label, val, col) in enumerate(kpis[:3]):
            xl = pad_x + i * (kw3 + gap)
            parts.append(
                f'<rect x="{fmt(xl)}" y="58" width="{fmt(kw3)}" height="62" rx="8" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
                f'<line x1="{fmt(xl + 10)}" y1="58" x2="{fmt(xl + kw3 - 10)}" y2="58" stroke="{col}" stroke-width="2.0"/>'
                f'<text x="{fmt(xl + 12)}" y="79" font-size="10.2" letter-spacing="0.8" fill="{t["text_muted"]}" class="mono">{esc(label)}</text>'
                f'<text x="{fmt(xl + 12)}" y="108" font-size="25" font-weight="700" fill="{t["text_main"]}" class="sans">{esc(val)}</text>'
            )
        kw2 = (width - 2 * pad_x - gap) / 2.0
        for i, (label, val, col) in enumerate(kpis[3:]):
            xl = pad_x + i * (kw2 + gap)
            parts.append(
                f'<rect x="{fmt(xl)}" y="130" width="{fmt(kw2)}" height="60" rx="8" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
                f'<line x1="{fmt(xl + 10)}" y1="130" x2="{fmt(xl + kw2 - 10)}" y2="130" stroke="{col}" stroke-width="2.0"/>'
                f'<text x="{fmt(xl + 12)}" y="151" font-size="10.5" letter-spacing="0.8" fill="{t["text_muted"]}" class="mono">{esc(label)}</text>'
                f'<text x="{fmt(xl + 12)}" y="178" font-size="24" font-weight="700" fill="{t["text_main"]}" class="sans">{esc(val)}</text>'
            )

        # Bounded skyline bay
        parts.append(
            f'<rect x="20" y="206" width="560" height="252" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="34" y1="206" x2="566" y2="206" stroke="{t["cyan"]}" stroke-width="2.0"/>'
            f'<text x="34" y="229" font-size="11.2" font-weight="700" letter-spacing="1.0" fill="{t["cyan"]}" class="mono">CONTRIBUTION SKYLINE &#183; 16W</text>'
            f'<text x="566" y="229" text-anchor="end" font-size="10.0" fill="{t["text_muted"]}" class="mono">PEAK {st["max_day"]}/DAY</text>'
            '<g clip-path="url(#skyClip)">'
            + build_voxel_city(weeks, max_c, box=(46, 240, 554, 444), t=t, max_h=2.7)
            + "</g>"
        )

        # Active Languages panel (all 5 shown cleanly!)
        parts.append(
            f'<rect x="20" y="472" width="560" height="130" rx="10" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>'
            f'<line x1="34" y1="472" x2="566" y2="472" stroke="{t["violet"]}" stroke-width="2.0"/>'
            f'<text x="34" y="494" font-size="11.0" font-weight="700" letter-spacing="1.0" fill="{t["violet"]}" class="mono">ACTIVE LANGUAGES (SINCE 2025)</text>'
        )
        bar_x, bar_y, bar_w = 34.0, 506.0, 532.0
        cx_bar = bar_x
        for item in langs:
            sw = (item["repos"] / lang_total) * bar_w
            col = _lang_color(item, t)
            parts.append(f'<rect x="{fmt(cx_bar)}" y="{fmt(bar_y)}" width="{fmt(max(4.0, sw - 2.0))}" height="9" rx="2.5" fill="{col}"/>')
            cx_bar += sw
        for idx, item in enumerate(langs):
            pct = (item["repos"] / lang_total) * 100.0
            col = _lang_color(item, t)
            lx = 34 + (idx % 2) * 270
            ly = 538 + (idx // 2) * 23
            parts.append(
                f'<circle cx="{lx + 5}" cy="{ly - 4}" r="3.8" fill="{col}"/>'
                f'<text x="{lx + 15}" y="{ly}" font-size="12.2" fill="{t["text_sub"]}" class="mono">{esc(item["name"])} {pct:.0f}% ({item["repos"]})</text>'
            )

    parts.append(f'<rect width="{width}" height="{height}" rx="12" filter="url(#grain)" pointer-events="none"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    snap = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for filename, mode, mobile in [
        ("telemetry-dark.svg", "dark", False),
        ("telemetry-light.svg", "light", False),
        ("telemetry-mobile-dark.svg", "dark", True),
        ("telemetry-mobile-light.svg", "light", True),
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

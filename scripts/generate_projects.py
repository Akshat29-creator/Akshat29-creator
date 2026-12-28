"""Generate Section 3: Four Clickable Project Cards (dark, light, mobile-dark, mobile-light).

Each card pairs a bespoke 30-degree isometric diorama matching "THE AKSHAT ENGINE"
with a crisp title, single-line description, verified tags, and repo button.
Zero JS, zero external assets, inline prefers-reduced-motion support.
"""

from __future__ import annotations

import json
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
    line_el,
    mix_color,
    poly_el,
    polyline_el,
    render_cylinder,
    render_data_stream,
    render_prism,
    svg_path_from_points,
)

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
LIVE_DATA_PATH = ROOT / "data" / "github_live.json"


def _load_live_flagship() -> dict[str, dict[str, Any]]:
    if not LIVE_DATA_PATH.exists():
        return {}
    try:
        return json.loads(LIVE_DATA_PATH.read_text(encoding="utf-8")).get("flagship", {})
    except Exception:
        return {}

MONO_FONT = "'JetBrains Mono','Cascadia Code','Fira Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS_FONT = "'Space Grotesk','Inter','Segoe UI',system-ui,-apple-system,sans-serif"

PROJECTS: list[dict[str, Any]] = [
    {
        "slug": "noteforge",
        "code": "01",
        "title": "NoteForge Pro",
        "subtitle": "LOCAL AI STUDY-NOTES STUDIO",
        "subtitle_mob": "LOCAL AI STUDIO",
        "desc": "Turns PDFs, slides, and handwriting into themed, print-ready PDFs via local Ollama.",
        "desc_mob": ["Turns PDFs, slides, and handwriting into", "themed, print-ready PDFs via local Ollama."],
        "tags": ["FastAPI", "PostgreSQL RLS", "pgvector", "Docker", "Ollama"],
        "url": "https://github.com/Akshat29-creator/NoteForge_Pro",
        "accent_key": "amber",
        "alt_color_key": "magenta",
    },
    {
        "slug": "researchpilot",
        "code": "02",
        "title": "ResearchPilot AI",
        "subtitle": "AUTONOMOUS MULTI-AGENT PLATFORM",
        "subtitle_mob": "MULTI-AGENT AI",
        "desc": "Five LangGraph agents run hybrid RAG and an adversarial loop for cited reports.",
        "desc_mob": ["Five LangGraph agents run hybrid RAG and", "an adversarial review loop for cited reports."],
        "tags": ["LangGraph", "Next.js 14", "FastAPI", "pgvector", "OTel"],
        "url": "https://github.com/Akshat29-creator/Research-Pilot",
        "accent_key": "violet",
        "alt_color_key": "cyan",
    },
    {
        "slug": "degreeplanner",
        "code": "03",
        "title": "Degree Planner Agent",
        "subtitle": "ACADEMIC TRAJECTORY OPTIMIZER",
        "subtitle_mob": "DEGREE ROADMAP",
        "desc": "Builds balanced semester roadmaps using topological prerequisite validation.",
        "desc_mob": ["Builds balanced semester roadmaps using", "topological prerequisite validation."],
        "tags": ["Next.js", "FastAPI", "PostgreSQL", "Redis", "Kubernetes"],
        "url": "https://github.com/Akshat29-creator/Degree_Planner_Backend",
        "accent_key": "cyan",
        "alt_color_key": "violet",
    },
    {
        "slug": "deepsea",
        "code": "04",
        "title": "Deep-Sea Rescue",
        "subtitle": "SONAR & AI · TEAM OF 2",
        "subtitle_mob": "SONAR AI · TEAM OF 2",
        "desc": "YOLOv8 sonar detection with polar range/bearing mapping and priority triage.",
        "desc_mob": ["YOLOv8 sonar detection with polar range", "and bearing mapping plus priority triage."],
        "tags": ["Team of 2", "YOLOv8", "FastAPI", "Next.js", "WOSC '26"],
        "url": "https://github.com/Akshat29-creator/Minor_Project",
        "accent_key": "magenta",
        "alt_color_key": "cyan",
    },
]


def get_theme(mode: str) -> dict[str, Any]:
    if mode == "dark":
        return {
            "mode": "dark",
            "bg0": "#050918",
            "bg1": "#091229",
            "stage_bg": "#040814",
            "border": "#224378",
            "slab_top": "#122146",
            "slab_left": "#0b1633",
            "slab_right": "#060c1f",
            "bldg_top": "#1e3263",
            "bldg_left": "#14244d",
            "bldg_right": "#0a1229",
            "bldg_edge": "#2d4e8a",
            "pill_bg": "#0d1b38",
            "pill_stroke": "#24477d",
            "text_main": "#f0f7ff",
            "text_sub": "#a8c4e8",
            "text_muted": "#6e8db8",
            "grain_op": "0.024",
            "colors": {
                "cyan": "#00e5ff",
                "violet": "#a78bfa",
                "magenta": "#ff2e93",
                "amber": "#fbbf24",
            },
        }
    return {
        "mode": "light",
        "bg0": "#f8fbff",
        "bg1": "#eaf1fc",
        "stage_bg": "#e4edf9",
        "border": "#9cb5dc",
        "slab_top": "#eef4fd",
        "slab_left": "#c5d6f0",
        "slab_right": "#9cb2d6",
        "bldg_top": "#f8fbff",
        "bldg_left": "#cad9f3",
        "bldg_right": "#92a9cf",
        "bldg_edge": "#5a73a1",
        "pill_bg": "#edf3fc",
        "pill_stroke": "#b8cbe8",
        "text_main": "#0f172a",
        "text_sub": "#2d3c52",
        "text_muted": "#4b5e78",
        "grain_op": "0.015",
        "colors": {
            "cyan": "#0284c7",
            "violet": "#6d28d9",
            "magenta": "#db2777",
            "amber": "#d97706",
        },
    }


def diorama_noteforge(cam: IsoCamera, t: dict[str, Any]) -> str:
    """Living-machine NoteForge Pro (10.0s loop): sheets drop in, foundry squashes, sparks burst, PDF rises out."""
    amber, mag, violet, cyan = t["colors"]["amber"], t["colors"]["magenta"], t["colors"]["violet"], t["colors"]["cyan"]
    green = "#4ade80" if t["mode"] == "dark" else "#059669"
    is_dark = t["mode"] == "dark"
    base_pt = cam.project(0, 0, 0.0)
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=cam.scale)

    # Podium slab (grounded, static)
    out = [
        render_prism(cam, -3.2, 3.2, -1.7, 1.7, -0.35, 0.0, mix_color(t["slab_top"], amber, 0.14), t["slab_left"], t["slab_right"], edge_color=amber, edge_width=0.8, top_rim=amber, top_rim_opacity=0.82),
    ]

    # Incoming intake rail + outgoing render rail
    out.append(render_data_stream(cam, [(-2.65, 0.25, 0.08), (-1.2, 0.25, 0.08)], amber, width=1.5))
    out.append(render_data_stream(cam, [(1.15, 0.1, 0.08), (2.45, 0.1, 0.08)], cyan, width=1.6))

    # Foundry wrapped in local origin at (0,0,0) so impact squash happens RIGHT on the slab!
    foundry_body = (
        render_prism(local, -1.2, 1.15, -1.2, 1.2, 0.0, 1.95, mix_color(t["bldg_top"], mag, 0.2), mix_color(t["bldg_left"], amber, 0.14), t["bldg_right"], edge_color=t["bldg_edge"], top_rim=mag, top_rim_opacity=0.85, neon_belt_color=amber, neon_belt_z=1.5)
        + poly_el([local.project(-0.85, 1.2, 0.25), local.project(0.75, 1.2, 0.25), local.project(0.75, 1.2, 1.15), local.project(-0.85, 1.2, 1.15)], "url(#forgeGlow)", amber, 0.9, opacity=0.95)
        + poly_el([local.project(-0.72, 1.21, 0.34), local.project(0.62, 1.21, 0.34), local.project(0.62, 1.21, 1.04), local.project(-0.72, 1.21, 1.04)], "#fff7d6" if is_dark else amber, None, 0, extra='class="nf-flare"')
        + render_cylinder(local, -0.7, -0.65, 1.95, 3.02, 0.28, mix_color(t["bldg_top"], amber, 0.35), t["bldg_left"], t["bldg_right"], stroke=t["bldg_edge"])
        + render_cylinder(local, 0.35, -0.7, 1.95, 2.52, 0.26, mix_color(t["bldg_top"], amber, 0.35), t["bldg_left"], t["bldg_right"], stroke=t["bldg_edge"])
    )
    out.append(f'<g transform="translate({fmt(base_pt[0])},{fmt(base_pt[1])})"><g class="nf-foundry">{foundry_body}</g></g>')

    # 8 sparks bursting outward on ballistic arcs during forge impact
    spark_origin = cam.project(-0.05, 1.22, 0.85)
    spark_specs = [
        (-28, -32, amber, 0.0), (-14, -42, "#ffffff", 0.04), (10, -40, mag, 0.08), (26, -28, amber, 0.12),
        (-36, -18, mag, 0.16), (34, -18, "#fff7d6", 0.20), (-8, -48, amber, 0.24), (18, -36, cyan, 0.28),
    ]
    sparks_svg = []
    for sx, sy, scol, sd in spark_specs:
        sparks_svg.append(
            f'<circle cx="0" cy="0" r="2.2" fill="{scol}" class="nf-spark" '
            f'style="--tx:{sx}px;--ty:{sy}px;--d:{fmt(sd, 2)}s"/>'
        )
    out.append(f'<g transform="translate({fmt(spark_origin[0])},{fmt(spark_origin[1])})">{"".join(sparks_svg)}</g>')

    # Twin chimney puffs (subtle secondary motion)
    for idx, (sx, sy, sh) in enumerate([(-0.7, -0.65, 3.06), (0.35, -0.7, 2.56)]):
        pt = cam.project(sx, sy, sh)
        out.append(f'<circle cx="{fmt(pt[0])}" cy="{fmt(pt[1])}" r="2.4" fill="{amber}" class="nf-puff" style="--d:{fmt(idx * 1.1, 2)}s"/>')

    # 5 pipeline stage pips rippling sequentially (analyze -> plan -> write -> verify -> render)
    for idx, col in enumerate([amber, mag, violet, cyan, green]):
        pn = cam.project(-2.4 + idx * 1.2, 1.48, 0.12)
        out.append(
            f'<g transform="translate({fmt(pn[0])},{fmt(pn[1])})">'
            f'<circle cx="0" cy="0" r="2.8" fill="{col}" class="nf-stage" style="--d:{fmt(idx * 0.45, 2)}s"/>'
            f"</g>"
        )

    # Raw sheet dropping INTO the top hopper — lowered & shifted clear of top stage edge and chimneys!
    raw_local = poly_el([local.project(-0.40, 0.0, 0.0), local.project(0.40, 0.0, 0.0), local.project(0.40, 0.0, 0.96), local.project(-0.40, 0.0, 0.96)], "#f8fafc", t["text_muted"], 0.85, opacity=0.96)
    sheet_anchor = cam.project(-0.62, 0.55, 1.55)
    for sd in (0.0, -5.0):
        out.append(
            f'<g transform="translate({fmt(sheet_anchor[0])},{fmt(sheet_anchor[1])})">'
            f'<g class="nf-sheet" style="--d:{fmt(sd, 1)}s">{raw_local}</g>'
            f"</g>"
        )

    # Finished glowing PDF emerging WITH OVERSHOOT (kept safely inside stage frame bounds!)
    pdf_local = (
        poly_el([local.project(-0.50, 0.0, 0.0), local.project(0.50, 0.0, 0.0), local.project(0.50, 0.0, 1.36), local.project(-0.50, 0.0, 1.36)], "#e0f7ff" if is_dark else "#ffffff", cyan, 1.3, opacity=0.98)
        + line_el(local.project(-0.32, 0.0, 0.98), local.project(0.32, 0.0, 0.98), mag, 1.45)
        + line_el(local.project(-0.32, 0.0, 0.68), local.project(0.24, 0.0, 0.68), violet, 1.1)
        + line_el(local.project(-0.32, 0.0, 0.38), local.project(0.14, 0.0, 0.38), cyan, 1.1)
    )
    pdf_anchor = cam.project(2.18, 0.12, 0.42)
    for idx_p, pd in enumerate((0.0, -5.0)):
        r_cls = "nf-keep" if idx_p == 0 else "nf-extra"
        out.append(
            f'<g transform="translate({fmt(pdf_anchor[0])},{fmt(pdf_anchor[1])})">'
            f'<g class="nf-pdf {r_cls}" style="--d:{fmt(pd, 1)}s">{pdf_local}</g>'
            f"</g>"
        )
    return "".join(out)


def diorama_researchpilot(cam: IsoCamera, t: dict[str, Any]) -> str:
    """Living-machine ResearchPilot (12.0s loop): 5 agent drones hand packet around; Reviewer REJECTS once, then APPROVES!"""
    v, c, m, a = t["colors"]["violet"], t["colors"]["cyan"], t["colors"]["magenta"], t["colors"]["amber"]
    green = "#4ade80" if t["mode"] == "dark" else "#059669"

    # 5 stationary/hovering agent stations placed evenly around the isometric ring (r = 1.98)
    # 0=Orch(225° back-left), 1=Research(297° right-back), 2=Analyst(9° right), 3=Writer(81° front), 4=Reviewer(153° left)
    ring_r = 1.98
    ring_z = 1.65
    angles = [225, 297, 9, 81, 153]
    agent_cols = [c, "#38bdf8" if t["mode"] == "dark" else "#0369a1", v, a, m]
    agent_pts = [
        cam.project(ring_r * math.cos(math.radians(dg)), ring_r * math.sin(math.radians(dg)), ring_z)
        for dg in angles
    ]
    # Orbit arcs behind and in front of spire
    out = [
        render_prism(cam, -2.9, 2.9, -2.0, 2.0, -0.35, 0.0, mix_color(t["slab_top"], v, 0.14), t["slab_left"], t["slab_right"], edge_color=v, edge_width=0.8, top_rim=v, top_rim_opacity=0.82),
        polyline_el(iso_ring_arc(cam, 0, 0, ring_z, ring_r, 135, 315, 30), v, 1.3, opacity=0.52),
        render_cylinder(cam, 0, 0, 0.0, 1.45, 0.88, mix_color(t["bldg_top"], v, 0.34), mix_color(t["bldg_left"], v, 0.24), mix_color(t["bldg_right"], v, 0.15), stroke=t["bldg_edge"]),
        polyline_el(iso_ring_arc(cam, 0, 0, 0.85, 0.89, -45, 135, 22), c, 1.3, opacity=0.85),
        render_cylinder(cam, 0, 0, 1.45, 2.55, 0.54, mix_color(t["bldg_top"], c, 0.4), mix_color(t["bldg_left"], v, 0.32), mix_color(t["bldg_right"], v, 0.2), stroke=v),
        render_cylinder(cam, 0, 0, 2.55, 3.05, 0.26, mix_color("#ffffff", c, 0.45), c, v, stroke=c),
    ]
    tip = cam.project(0, 0, 3.55)
    out.append(line_el(cam.project(0, 0, 3.05), tip, c, 1.2))
    out.append(f'<circle cx="{fmt(tip[0])}" cy="{fmt(tip[1])}" r="3.4" fill="{c}" filter="url(#glowS)" class="pulse"/>')
    out.append(polyline_el(iso_ring_arc(cam, 0, 0, ring_z, ring_r, -45, 135, 30), v, 1.5, opacity=0.92))

    # Approval shockwave ring expanding from core spire base on ACCEPT (t = 8.4s -> 10.6s)
    core_mid = cam.project(0, 0, ring_z)
    rx_a, ry_a = cam.ring_radii(1.35)
    out.append(
        f'<g transform="translate({fmt(core_mid[0])},{fmt(core_mid[1])})">'
        f'<ellipse cx="0" cy="0" rx="{fmt(rx_a)}" ry="{fmt(ry_a)}" fill="none" stroke="{green}" stroke-width="2.4" class="rp-approve-ring"/>'
        f"</g>"
    )

    # 5 glowing agent drones (Reviewer shakes magenta on REJECT, pulses green on APPROVE!)
    for idx, (ap, col) in enumerate(zip(agent_pts, agent_cols)):
        cls_extra = "rp-reviewer" if idx == 4 else ("rp-writer" if idx == 3 else "rp-drone")
        ring_col = (
            f'<circle cx="0" cy="0" r="8.2" fill="none" stroke="{m}" stroke-width="1.6" class="rp-reject-ring"/>'
            f'<circle cx="0" cy="0" r="8.2" fill="none" stroke="{green}" stroke-width="1.8" class="rp-accept-ring"/>'
            if idx == 4 else ""
        )
        out.append(
            f'<g transform="translate({fmt(ap[0])},{fmt(ap[1])})">'
            f'<g class="{cls_extra}" style="--d:{fmt(idx * 0.4, 2)}s">'
            f"{ring_col}"
            f'<polygon points="0,-5 8,0 0,5 -8,0" fill="{t["bg0"]}" stroke="{col}" stroke-width="1.4"/>'
            f'<circle cx="0" cy="0" r="2.8" fill="{col}" filter="url(#glowS)"/>'
            f"</g></g>"
        )

    # Packet handoff sequence over 12.0s via SMIL animateMotion + color transitions!
    # Forward loop: Orch -> Res -> Ana -> Wri -> Rev
    fwd_d = f"M{fmt(agent_pts[0][0])},{fmt(agent_pts[0][1])}" + "".join(f"L{fmt(p[0])},{fmt(p[1])}" for p in agent_pts[1:])
    # Reject return: Rev -> inner curve -> Wri
    mid_rx = (agent_pts[4][0] + agent_pts[3][0]) * 0.5
    mid_ry = (agent_pts[4][1] + agent_pts[3][1]) * 0.5 + 14
    rej_d = f"M{fmt(agent_pts[4][0])},{fmt(agent_pts[4][1])}Q{fmt(mid_rx)},{fmt(mid_ry)} {fmt(agent_pts[3][0])},{fmt(agent_pts[3][1])}"
    # Retry: Wri -> Rev
    ret_d = f"M{fmt(agent_pts[3][0])},{fmt(agent_pts[3][1])}L{fmt(agent_pts[4][0])},{fmt(agent_pts[4][1])}"
    # Approve rise: Rev -> Spire Tip
    app_d = f"M{fmt(agent_pts[4][0])},{fmt(agent_pts[4][1])}L{fmt(tip[0])},{fmt(tip[1])}"

    # 1) Cyan forward draft packet (0.0 -> 3.6s)
    out.append(
        f'<circle r="4.0" fill="{c}" filter="url(#glowS)" opacity="0">'
        f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;0.03;0.29;0.31;1" dur="12s" repeatCount="indefinite"/>'
        f'<animateMotion dur="12s" repeatCount="indefinite" path="{fwd_d}" keyPoints="0;1;1" keyTimes="0;0.30;1" calcMode="linear"/>'
        f"</circle>"
    )
    # 2) Magenta rejected packet sent BACK to Writer (4.2 -> 5.8s)
    out.append(
        f'<circle r="4.4" fill="{m}" filter="url(#glowS)" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.34;0.36;0.48;0.50;1" dur="12s" repeatCount="indefinite"/>'
        f'<animateMotion dur="12s" repeatCount="indefinite" path="{rej_d}" keyPoints="0;0;1;1" keyTimes="0;0.35;0.49;1" calcMode="linear"/>'
        f"</circle>"
    )
    # 3) Amber revised packet back to Reviewer (6.2 -> 7.6s)
    out.append(
        f'<circle r="4.0" fill="{a}" filter="url(#glowS)" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.51;0.53;0.63;0.65;1" dur="12s" repeatCount="indefinite"/>'
        f'<animateMotion dur="12s" repeatCount="indefinite" path="{ret_d}" keyPoints="0;0;1;1" keyTimes="0;0.52;0.64;1" calcMode="linear"/>'
        f"</circle>"
    )
    # 4) Green approved packet shoots up to spire beacon (8.2 -> 10.6s)
    out.append(
        f'<circle r="4.4" fill="{green}" filter="url(#glowS)" opacity="0">'
        f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;0.67;0.69;0.88;0.91;1" dur="12s" repeatCount="indefinite"/>'
        f'<animateMotion dur="12s" repeatCount="indefinite" path="{app_d}" keyPoints="0;0;1;1" keyTimes="0;0.68;0.88;1" calcMode="linear"/>'
        f"</circle>"
    )
    return "".join(out)


def diorama_degreeplanner(cam: IsoCamera, t: dict[str, Any]) -> str:
    """Living-machine Degree Planner (11.0s loop): course blocks drop in prerequisite order & unlock paths!"""
    c, v, m = t["colors"]["cyan"], t["colors"]["violet"], t["colors"]["magenta"]
    nodes = [
        (-2.0, 1.15, 0.65),
        (-0.85, 1.25, 1.22),
        (-1.45, -0.45, 1.65),
        (0.15, 0.1, 2.28),
        (1.65, -0.65, 2.95),
    ]
    local = IsoCamera(origin_x=0.0, origin_y=0.0, scale=cam.scale)
    out = [
        render_prism(cam, -2.9, 2.75, -1.9, 2.0, -0.35, 0.0, mix_color(t["slab_top"], c, 0.14), t["slab_left"], t["slab_right"], edge_color=c, edge_width=0.8, top_rim=c, top_rim_opacity=0.82),
    ]

    # Always-present glowing target pads on slab so frame 0 looks structured & complete
    for idx, (nx, ny, _nz) in enumerate(nodes):
        col = m if idx == 4 else (v if idx == 3 else c)
        pad = [cam.project(nx - 0.44, ny - 0.44, 0.03), cam.project(nx + 0.44, ny - 0.44, 0.03), cam.project(nx + 0.44, ny + 0.44, 0.03), cam.project(nx - 0.44, ny + 0.44, 0.03)]
        out.append(poly_el(pad, "none", col, 0.85, opacity=0.42))

    # Course blocks drop sequentially in prerequisite order (0 -> 1,2 -> 3 -> 4)!
    for idx, (nx, ny, nz) in sorted(enumerate(nodes), key=lambda kv: kv[1][0] + kv[1][1]):
        col = m if idx == 4 else (v if idx == 3 else c)
        ax, ay = cam.project(nx, ny, 0.02)
        block_svg = render_prism(
            local, -0.42, 0.42, -0.42, 0.42, 0.0, nz,
            mix_color(t["bldg_top"], col, 0.42),
            mix_color(t["bldg_left"], col, 0.28),
            mix_color(t["bldg_right"], col, 0.2),
            edge_color=col, edge_width=0.8, top_rim=col, top_rim_opacity=0.95,
            neon_belt_color=col, neon_belt_z=nz - 0.25,
        )
        pip_x, pip_y = local.project(0, 0, nz + 0.26)
        block_svg += f'<circle cx="{fmt(pip_x)}" cy="{fmt(pip_y)}" r="3.0" fill="{col}" filter="url(#glowS)"/>'
        # Stagger drops cleanly (capstone 4 triggers shockwave ring!)
        shock = ""
        if idx == 4:
            rx, ry = cam.ring_radii(0.75)
            shock = f'<ellipse cx="0" cy="0" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="none" stroke="{m}" stroke-width="2.0" class="dp-shock"/>'
        out.append(
            f'<g transform="translate({fmt(ax)},{fmt(ay)})">'
            f"{shock}"
            f'<g class="dp-node dp-n{idx}">{block_svg}</g>'
            f"</g>"
        )

    # Prerequisite unlock edges illuminate right after their source block lands!
    for e_idx, (a_i, b_i) in enumerate([(0, 1), (0, 2), (1, 3), (2, 3), (3, 4)]):
        pa = cam.project(nodes[a_i][0], nodes[a_i][1], nodes[a_i][2] + 0.26)
        pb = cam.project(nodes[b_i][0], nodes[b_i][1], nodes[b_i][2] + 0.26)
        col = c if b_i < 4 else m
        out.append(
            f'<line x1="{fmt(pa[0])}" y1="{fmt(pa[1])}" x2="{fmt(pb[0])}" y2="{fmt(pb[1])}" stroke="{col}" stroke-width="2.0" opacity="0.22"/>'
            f'<line x1="{fmt(pa[0])}" y1="{fmt(pa[1])}" x2="{fmt(pb[0])}" y2="{fmt(pb[1])}" stroke="{col}" stroke-width="2.0" class="dp-edge dp-e{e_idx}" filter="url(#glowS)"/>'
        )
    return "".join(out)


def diorama_deepsea(cam: IsoCamera, t: dict[str, Any]) -> str:
    """Living-machine Deep-Sea Rescue (10.0s loop): bubbles rise, sonar sweeps, reticle locks target!"""
    c, m = t["colors"]["cyan"], t["colors"]["magenta"]
    out = [
        render_prism(cam, -2.75, 2.75, -2.1, 2.1, -0.35, 0.0, mix_color(t["slab_top"], c, 0.18), t["slab_left"], t["slab_right"], edge_color=c, edge_width=0.8, top_rim=c, top_rim_opacity=0.84),
    ]
    bp = cam.project(0, 0, 0.04)
    rx, ry = cam.ring_radii(1.72)
    out.append(f'<ellipse cx="{fmt(bp[0])}" cy="{fmt(bp[1])}" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="{mix_color(t["stage_bg"], c, 0.32)}" stroke="{c}" stroke-width="1.35"/>')
    for f in (0.68, 0.4):
        out.append(f'<ellipse cx="{fmt(bp[0])}" cy="{fmt(bp[1])}" rx="{fmt(rx * f)}" ry="{fmt(ry * f)}" fill="none" stroke="{c}" stroke-width="0.65" opacity="0.48"/>')
    wedge = f'<path d="M0,0 L{fmt(rx * 0.88)},-12 A{fmt(rx * 0.88)},{fmt(rx * 0.88)} 0 0 1 {fmt(rx * 0.62)},{fmt(rx * 0.62)} Z" fill="url(#sonarCone)" opacity="0.78"/>'
    out.append(f'<g transform="translate({fmt(bp[0])},{fmt(bp[1])}) scale(1,{fmt(ry / rx, 3)})"><g>{wedge}<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="3.6s" repeatCount="indefinite"/></g></g>')
    out.append(f'<ellipse cx="{fmt(bp[0])}" cy="{fmt(bp[1])}" rx="{fmt(rx * 0.78)}" ry="{fmt(ry * 0.78)}" fill="none" stroke="{c}" stroke-width="1.2" class="sonar-ping"/>')
    dome_d = (
        f"M{fmt(bp[0] - rx * 0.92)},{fmt(bp[1])}"
        f"A{fmt(rx * 0.92)},{fmt(rx * 0.90)} 0 0 1 {fmt(bp[0] + rx * 0.92)},{fmt(bp[1])}"
        f"A{fmt(rx * 0.92)},{fmt(ry * 0.92)} 0 0 1 {fmt(bp[0] - rx * 0.92)},{fmt(bp[1])}Z"
    )
    out.append(f'<path d="{dome_d}" fill="url(#domeGrad)" stroke="{c}" stroke-width="1.15" opacity="0.92"/>')
    for k in (-0.48, 0.0, 0.48):
        dx = rx * 0.92 * k
        out.append(
            f'<path d="M{fmt(bp[0])},{fmt(bp[1] - rx * 0.90)} Q{fmt(bp[0] + dx * 1.35)},{fmt(bp[1] - rx * 0.35)} {fmt(bp[0] + dx)},{fmt(bp[1] + ry * 0.82 * (1 - abs(k) * 0.45))}" '
            f'fill="none" stroke="{c}" stroke-width="0.7" opacity="0.54"/>'
        )

    # 6 rising translucent bubbles floating smoothly around the dome
    bubbles = [
        (-1.55, 0.4, 2.2, 0.0), (-1.15, -0.8, 3.0, -1.6), (1.35, 0.9, 2.4, -3.2),
        (1.65, -0.5, 2.8, -4.8), (-0.45, 1.35, 2.0, -6.2), (0.65, -1.25, 2.6, -7.8),
    ]
    for bx_w, by_w, br, bd in bubbles:
        bpx, bpy = cam.project(bx_w, by_w, 0.15)
        out.append(
            f'<g transform="translate({fmt(bpx)},{fmt(bpy)})">'
            f'<circle cx="0" cy="0" r="{fmt(br, 1)}" fill="none" stroke="{c}" stroke-width="1.1" class="ds-bubble" style="--d:{fmt(bd, 1)}s"/>'
            f"</g>"
        )

    # Target blip + animated corner crosshair reticle that snaps & locks on sonar sweep!
    bx, by = cam.project(0.55, -0.22, 0.25)
    out.append(
        f'<g transform="translate({fmt(bx)},{fmt(by)})">'
        f'<circle cx="0" cy="0" r="3.4" fill="{m}" filter="url(#glowS)" class="ds-blip"/>'
        f'<circle cx="0" cy="0" r="8.2" fill="none" stroke="{m}" stroke-width="1.0" class="sonar-ping"/>'
        f'<g class="ds-reticle">'
        f'<path d="M-11,-5 L-11,-11 L-5,-11 M5,-11 L11,-11 L11,-5 M11,5 L11,11 L5,11 M-5,11 L-11,11 L-11,5" fill="none" stroke="{m}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<line x1="-13" y1="0" x2="-7" y2="0" stroke="{m}" stroke-width="1.0"/>'
        f'<line x1="7" y1="0" x2="13" y2="0" stroke="{m}" stroke-width="1.0"/>'
        f'<line x1="0" y1="-13" x2="0" y2="-7" stroke="{m}" stroke-width="1.0"/>'
        f'<line x1="0" y1="7" x2="0" y2="13" stroke="{m}" stroke-width="1.0"/>'
        f"</g></g>"
    )
    return "".join(out)


DIORAMAS = {
    "noteforge": diorama_noteforge,
    "researchpilot": diorama_researchpilot,
    "degreeplanner": diorama_degreeplanner,
    "deepsea": diorama_deepsea,
}


def build_defs(t: dict[str, Any], accent: str, alt: str) -> str:
    is_dark = t["mode"] == "dark"
    return f"""
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['bg0']}"/>
    <stop offset="100%" stop-color="{t['bg1']}"/>
  </linearGradient>
  <radialGradient id="stageGlow" cx="50%" cy="55%" r="55%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="{'0.24' if is_dark else '0.14'}"/>
    <stop offset="100%" stop-color="{t['stage_bg']}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="forgeGlow" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0%" stop-color="{t['colors']['magenta']}"/>
    <stop offset="55%" stop-color="{t['colors']['amber']}"/>
    <stop offset="100%" stop-color="{t['colors']['amber']}" stop-opacity="0.1"/>
  </linearGradient>
  <linearGradient id="domeGrad" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="{t['colors']['cyan']}" stop-opacity="0.50"/>
    <stop offset="60%" stop-color="{t['colors']['cyan']}" stop-opacity="0.18"/>
    <stop offset="100%" stop-color="{t['colors']['violet']}" stop-opacity="0.34"/>
  </linearGradient>
  <radialGradient id="sonarCone" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="{t['colors']['cyan']}" stop-opacity="0.75"/>
    <stop offset="100%" stop-color="{t['colors']['cyan']}" stop-opacity="0.04"/>
  </radialGradient>
  <linearGradient id="topBar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0%" stop-color="{accent}"/>
    <stop offset="50%" stop-color="{alt}" stop-opacity="0.65"/>
    <stop offset="100%" stop-color="{t['border']}" stop-opacity="0"/>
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
</defs>"""


def build_styles() -> str:
    return f"""
<style><![CDATA[
  .mono {{ font-family: {MONO_FONT}; }}
  .sans {{ font-family: {SANS_FONT}; }}
  .stream {{ stroke-dasharray: 8 14; animation: flow 2.1s linear infinite; }}
  @keyframes flow {{ from {{ stroke-dashoffset: 44; }} to {{ stroke-dashoffset: 0; }} }}
  .pdf-bob {{ animation: bob 3.0s ease-in-out infinite; }}
  @keyframes bob {{ 0%, 100% {{ transform: translateY(0px); }} 50% {{ transform: translateY(-4px); }} }}
  .sheet-in {{ animation: feed 2.7s ease-in-out infinite; }}
  @keyframes feed {{ 0% {{ transform: translate(-8px, -8px); opacity: 0; }} 35% {{ opacity: 0.95; }} 100% {{ transform: translate(6px, 4px); opacity: 0; }} }}
  .ember {{ animation: emb 2.2s ease-out infinite; }}
  @keyframes emb {{ 0% {{ transform: translateY(0); opacity: 0.95; }} 100% {{ transform: translateY(-16px); opacity: 0; }} }}

  /* ===== NOTEFORGE LIVING MACHINE (10.0s cycle, transform & opacity only) ===== */
  .nf-sheet {{
    animation: nfSheetDrop 10s cubic-bezier(.22,.82,.32,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes nfSheetDrop {{
    0% {{ opacity: 0; transform: translate(-42px, -12px) rotate(-7deg) scale(0.9); }}
    7% {{ opacity: 1; transform: translate(-20px, -8px) rotate(-3deg) scale(1); animation-timing-function: cubic-bezier(.36,0,.66,-.45); }}
    12% {{ transform: translate(-4px, -14px) rotate(0deg) scale(0.96, 1.06); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    19% {{ opacity: 1; transform: translate(0px, 8px) rotate(2deg) scale(0.84, 0.72); }}
    21%, 100% {{ opacity: 0; transform: translate(0px, 16px) scale(0.4); }}
  }}
  .nf-foundry {{
    animation: nfSquash 10s ease-out infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes nfSquash {{
    0%, 18%, 34%, 50%, 68%, 84%, 100% {{ transform: scale(1, 1); }}
    20%, 70% {{ transform: scale(1.07, 0.93); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    24%, 74% {{ transform: scale(0.97, 1.04); animation-timing-function: ease-in-out; }}
    28%, 78% {{ transform: scale(1.02, 0.99); }}
  }}
  .nf-flare {{
    animation: nfFlare 10s ease-out infinite;
    opacity: 0;
  }}
  @keyframes nfFlare {{
    0%, 18%, 30%, 68%, 80%, 100% {{ opacity: 0; }}
    20%, 70% {{ opacity: 0.92; }}
  }}
  .nf-spark {{
    animation: nfSpark 10s cubic-bezier(.18,.78,.32,1) var(--d, 0s) infinite;
    opacity: 0;
  }}
  @keyframes nfSpark {{
    0%, 18% {{ opacity: 0; transform: translate(0px, 0px) scale(0.4); }}
    19.5% {{ opacity: 1; transform: translate(calc(var(--tx) * 0.25), calc(var(--ty) * 0.4)) scale(1.1); }}
    28% {{ opacity: 0.85; transform: translate(var(--tx), var(--ty)) scale(0.65); }}
    34% {{ opacity: 0; transform: translate(calc(var(--tx) * 1.15), calc(var(--ty) + 18px)) scale(0.2); }}
    68% {{ opacity: 0; transform: translate(0px, 0px) scale(0.4); }}
    69.5% {{ opacity: 1; transform: translate(calc(var(--tx) * 0.25), calc(var(--ty) * 0.4)) scale(1.1); }}
    78% {{ opacity: 0.85; transform: translate(var(--tx), var(--ty)) scale(0.65); }}
    84%, 100% {{ opacity: 0; transform: translate(calc(var(--tx) * 1.15), calc(var(--ty) + 18px)) scale(0.2); }}
  }}
  .nf-puff {{
    animation: nfPuff 3.2s cubic-bezier(.22,.78,.36,1) var(--d, 0s) infinite;
  }}
  @keyframes nfPuff {{
    0% {{ opacity: 0.92; transform: translateY(0px) scale(0.7); }}
    100% {{ opacity: 0; transform: translateY(-20px) scale(1.3); }}
  }}
  .nf-stage {{
    animation: nfStage 5s cubic-bezier(.2,.85,.3,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes nfStage {{
    0%, 55%, 100% {{ opacity: 0.45; transform: scale(1); }}
    15% {{ opacity: 1; transform: scale(1.75); }}
    32% {{ opacity: 0.95; transform: scale(1.12); }}
  }}
  .nf-pdf {{
    animation: nfPdfRise 10s cubic-bezier(.18,.88,.32,1) var(--d, 0s) infinite;
    transform-origin: 0px 0px;
  }}
  @keyframes nfPdfRise {{
    0%, 34% {{ opacity: 0; transform: translateY(14px) scale(0.35); }}
    42% {{ opacity: 1; transform: translateY(-7px) scale(1.11); animation-timing-function: ease-in-out; }}
    47% {{ opacity: 1; transform: translateY(0px) scale(0.97); }}
    52% {{ opacity: 1; transform: translateY(-3px) scale(1.0); }}
    62% {{ opacity: 1; transform: translateY(2px) scale(1.0); }}
    74% {{ opacity: 1; transform: translateY(-4px) scale(1.0); }}
    84% {{ opacity: 0.92; transform: translateY(-9px) scale(0.98); }}
    92%, 100% {{ opacity: 0; transform: translateY(-15px) scale(0.85); }}
  }}
  .pulse {{ animation: pl 2.6s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes pl {{ 0%, 100% {{ opacity: 0.72; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.12); }} }}
  .border-scan {{ stroke-dasharray: 120 2600; animation: bScan 7.5s linear var(--bd, 0s) infinite; }}
  @keyframes bScan {{ from {{ stroke-dashoffset: 2720; }} to {{ stroke-dashoffset: 0; }} }}
  .seq {{ animation: sq 2.5s ease-in-out var(--d, 0s) infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes sq {{ 0%, 100% {{ opacity: 0.45; }} 45% {{ opacity: 1; }} }}
  .sonar-ping {{ animation: sp 2.6s ease-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes sp {{ 0% {{ transform: scale(0.28); opacity: 0.96; }} 100% {{ transform: scale(1.26); opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ animation-duration: 0.001ms !important; animation-iteration-count: 1 !important; }}
    .nf-sheet, .nf-spark, .nf-flare, .nf-extra, .rp-reject-ring, .rp-approve-ring, .dp-shock, .ds-bubble {{ opacity: 0 !important; }}
    .nf-keep, .dp-node, .dp-edge, .ds-reticle {{ opacity: 1 !important; transform: none !important; }}
  }}

  /* ===== RESEARCHPILOT LIVING MACHINE (12.0s cycle: reject once, then approve!) ===== */
  .rp-drone {{ animation: rpBob 4.2s cubic-bezier(.45,.05,.55,.95) var(--d, 0s) infinite; }}
  @keyframes rpBob {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-2.8px); }} }}
  .rp-reviewer {{ animation: rpRev 12s cubic-bezier(.22,.82,.32,1) infinite; transform-origin: 0px 0px; }}
  @keyframes rpRev {{
    0%, 28%, 40%, 62%, 100% {{ transform: translate(0, 0); }}
    31% {{ transform: translate(-3.5px, 0); }}
    33% {{ transform: translate(3.5px, 0); }}
    35% {{ transform: translate(-2.5px, 0); }}
    37% {{ transform: translate(2px, 0); }}
    67% {{ transform: translateY(-4px) scale(1.12); }}
    71% {{ transform: translateY(0px) scale(1); }}
  }}
  .rp-writer {{ animation: rpWri 12s ease-in-out infinite; transform-origin: 0px 0px; }}
  @keyframes rpWri {{
    0%, 48%, 62%, 100% {{ transform: scale(1); }}
    52% {{ transform: scale(1.22); }}
    56% {{ transform: scale(0.95); }}
    59% {{ transform: scale(1.06); }}
  }}
  .rp-reject-ring {{ animation: rpRejR 12s ease-out infinite; transform-origin: 0px 0px; opacity: 0; }}
  @keyframes rpRejR {{
    0%, 29%, 44%, 100% {{ opacity: 0; transform: scale(0.6); }}
    32% {{ opacity: 0.96; transform: scale(1.0); }}
    42% {{ opacity: 0; transform: scale(1.85); }}
  }}
  .rp-accept-ring {{ animation: rpAccR 12s ease-out infinite; transform-origin: 0px 0px; opacity: 0; }}
  @keyframes rpAccR {{
    0%, 65%, 82%, 100% {{ opacity: 0; transform: scale(0.6); }}
    68% {{ opacity: 0.98; transform: scale(1.0); }}
    80% {{ opacity: 0; transform: scale(1.95); }}
  }}
  .rp-approve-ring {{ animation: rpAppCore 12s cubic-bezier(.16,.88,.3,1) infinite; transform-origin: 0px 0px; opacity: 0; }}
  @keyframes rpAppCore {{
    0%, 68% {{ opacity: 0; transform: scale(0.4); }}
    72% {{ opacity: 0.95; transform: scale(0.75); }}
    88%, 100% {{ opacity: 0; transform: scale(1.95); }}
  }}

  /* ===== DEGREE PLANNER LIVING MACHINE (11.0s prerequisite drop cascade, complete at t=0!) ===== */
  .dp-node {{ transform-origin: 0px 0px; }}
  .dp-n0 {{ animation: dpDrop0 11s cubic-bezier(.2,.82,.32,1) -6.2s infinite; }}
  .dp-n1 {{ animation: dpDrop1 11s cubic-bezier(.2,.82,.32,1) -6.2s infinite; }}
  .dp-n2 {{ animation: dpDrop2 11s cubic-bezier(.2,.82,.32,1) -6.2s infinite; }}
  .dp-n3 {{ animation: dpDrop3 11s cubic-bezier(.2,.82,.32,1) -6.2s infinite; }}
  .dp-n4 {{ animation: dpDrop4 11s cubic-bezier(.2,.82,.32,1) -6.2s infinite; }}
  @keyframes dpDrop0 {{
    0%, 82% {{ opacity: 1; transform: translateY(0) scale(1); }}
    87% {{ opacity: 0.55; transform: translateY(-20px) scale(0.94, 1.04); }}
    90% {{ opacity: 1; transform: translateY(-16px) scale(1); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    94% {{ transform: translateY(0) scale(1.15, 0.82); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    97% {{ transform: translateY(-4px) scale(0.95, 1.05); }}
    100% {{ transform: translateY(0) scale(1); }}
  }}
  @keyframes dpDrop1 {{
    0%, 4% {{ opacity: 0.55; transform: translateY(-22px) scale(0.94, 1.05); }}
    8% {{ opacity: 1; transform: translateY(-18px) scale(1); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    13% {{ transform: translateY(0) scale(1.15, 0.82); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    17% {{ transform: translateY(-4px) scale(0.95, 1.05); }}
    21%, 82% {{ opacity: 1; transform: translateY(0) scale(1); }}
    89%, 100% {{ opacity: 0.55; transform: translateY(-20px) scale(0.94, 1.04); }}
  }}
  @keyframes dpDrop2 {{
    0%, 10% {{ opacity: 0.55; transform: translateY(-22px) scale(0.94, 1.05); }}
    14% {{ opacity: 1; transform: translateY(-18px) scale(1); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    19% {{ transform: translateY(0) scale(1.15, 0.82); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    23% {{ transform: translateY(-4px) scale(0.95, 1.05); }}
    27%, 82% {{ opacity: 1; transform: translateY(0) scale(1); }}
    89%, 100% {{ opacity: 0.55; transform: translateY(-20px) scale(0.94, 1.04); }}
  }}
  @keyframes dpDrop3 {{
    0%, 24% {{ opacity: 0.50; transform: translateY(-22px) scale(0.94, 1.05); }}
    28% {{ opacity: 1; transform: translateY(-18px) scale(1); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    33% {{ transform: translateY(0) scale(1.15, 0.82); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    37% {{ transform: translateY(-4px) scale(0.95, 1.05); }}
    41%, 82% {{ opacity: 1; transform: translateY(0) scale(1); }}
    89%, 100% {{ opacity: 0.50; transform: translateY(-20px) scale(0.94, 1.04); }}
  }}
  @keyframes dpDrop4 {{
    0%, 38% {{ opacity: 0.48; transform: translateY(-22px) scale(0.92, 1.05); }}
    42% {{ opacity: 1; transform: translateY(-18px) scale(1); animation-timing-function: cubic-bezier(.55,0,.92,.55); }}
    47% {{ transform: translateY(0) scale(1.16, 0.80); animation-timing-function: cubic-bezier(.18,.88,.32,1); }}
    51% {{ transform: translateY(-5px) scale(0.95, 1.06); }}
    55%, 82% {{ opacity: 1; transform: translateY(0) scale(1); }}
    89%, 100% {{ opacity: 0.48; transform: translateY(-20px) scale(0.92, 1.04); }}
  }}
  .dp-edge {{ stroke-dasharray: 8 6; }}
  .dp-e0 {{ animation: dpE 11s ease-out -4.8s infinite, flow 2.2s linear infinite; }}
  .dp-e1 {{ animation: dpE 11s ease-out -4.3s infinite, flow 2.2s linear infinite; }}
  .dp-e2 {{ animation: dpE 11s ease-out -3.1s infinite, flow 2.2s linear infinite; }}
  .dp-e3 {{ animation: dpE 11s ease-out -2.7s infinite, flow 2.2s linear infinite; }}
  .dp-e4 {{ animation: dpE 11s ease-out -1.4s infinite, flow 2.2s linear infinite; }}
  @keyframes dpE {{ 0%, 82% {{ opacity: 0.96; }} 90%, 100% {{ opacity: 0.22; }} }}
  .dp-shock {{ animation: dpShock 11s cubic-bezier(.16,.88,.3,1) -6.2s infinite; transform-origin: 0px 0px; opacity: 0; }}
  @keyframes dpShock {{
    0%, 46.5% {{ opacity: 0; transform: scale(0.45); }}
    48% {{ opacity: 0.96; transform: scale(0.75); }}
    60%, 100% {{ opacity: 0; transform: scale(2.1); }}
  }}

  /* ===== DEEP-SEA LIVING MACHINE (10.0s bubbles + reticle target lock) ===== */
  .ds-bubble {{ animation: dsRise 10s cubic-bezier(.25,.7,.4,1) var(--d, 0s) infinite; opacity: 0; }}
  @keyframes dsRise {{
    0% {{ opacity: 0; transform: translate(0px, 0px) scale(0.6); }}
    12% {{ opacity: 0.85; transform: translate(-3px, -10px) scale(0.95); }}
    36% {{ opacity: 0.78; transform: translate(4px, -28px) scale(1.05); }}
    62% {{ opacity: 0.55; transform: translate(-3px, -46px) scale(1.1); }}
    78%, 100% {{ opacity: 0; transform: translate(2px, -58px) scale(1.15); }}
  }}
  .ds-reticle {{ animation: dsLock 10s cubic-bezier(.18,.88,.32,1) infinite; transform-origin: 0px 0px; }}
  @keyframes dsLock {{
    0%, 10% {{ opacity: 0.42; transform: scale(1.85) rotate(45deg); }}
    20% {{ opacity: 1; transform: scale(0.88) rotate(-4deg); }}
    25% {{ opacity: 1; transform: scale(1.0) rotate(0deg); }}
    72% {{ opacity: 1; transform: scale(1.0) rotate(0deg); }}
    82%, 100% {{ opacity: 0.42; transform: scale(1.85) rotate(45deg); }}
  }}
  .ds-blip {{ animation: dsBlip 10s ease-out infinite; }}
  @keyframes dsBlip {{
    0%, 16%, 78%, 100% {{ opacity: 0.65; }}
    20%, 40%, 60% {{ opacity: 1; }}
  }}
]]></style>"""


def render_tags(tags: list[str], x_start: float, y: float, accent: str, t: dict[str, Any], fs: float, h: float, gap: float) -> str:
    cx = x_start
    cw = fs * 0.60
    px = 9.0 if fs < 11 else 10.5
    out = []
    for tag in tags:
        w = len(tag) * cw + px * 2
        out.append(
            f'<rect x="{fmt(cx)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" rx="4" '
            f'fill="{t["pill_bg"]}" stroke="{t["pill_stroke"]}" stroke-width="0.8"/>'
            f'<text x="{fmt(cx + w * 0.5)}" y="{fmt(y + h * 0.5 + fs * 0.35)}" text-anchor="middle" '
            f'font-size="{fmt(fs)}" fill="{t["text_sub"]}" class="mono">{esc(tag)}</text>'
        )
        cx += w + gap
    return "".join(out)


def generate_card(proj: dict[str, Any], mode: str, mobile: bool, live: dict[str, Any] | None = None) -> str:
    t = get_theme(mode)
    accent = t["colors"][proj["accent_key"]]
    alt = t["colors"][proj["alt_color_key"]]
    live = live or {}
    stars = int(live.get("stars") or 0)
    pushed_ym = str(live.get("pushed_ym") or "")
    lic = str(live.get("license") or "")
    lang = str(live.get("language") or "")
    homepage = str(live.get("homepage") or "")
    if mobile:
        width, height = 600, 268
        stage_x, stage_y, stage_w, stage_h = 16, 16, 200, 236
        y_off = 10 if proj["slug"] in ("degreeplanner", "researchpilot") else 0
        sc_off = -1.2 if proj["slug"] == "degreeplanner" else 0.0
        cam = IsoCamera(origin_x=116, origin_y=164 + y_off, scale=21.2 + sc_off)
    else:
        width, height = 1200, 184
        stage_x, stage_y, stage_w, stage_h = 14, 14, 286, 156
        y_off = 8 if proj["slug"] in ("degreeplanner", "researchpilot") else 0
        sc_off = -1.4 if proj["slug"] == "degreeplanner" else 0.0
        cam = IsoCamera(origin_x=157, origin_y=118 + y_off, scale=21.8 + sc_off)

    diorama_svg = DIORAMAS[proj["slug"]](cam, t)
    title_x = stage_x + stage_w + (24 if not mobile else 20)
    b_delay = -int(proj["code"]) * 1.8

    meta_parts = []
    if lang:
        meta_parts.append(lang)
    if stars > 0:
        meta_parts.append(f"&#9733; {stars}")
    if lic:
        meta_parts.append(lic)
    if pushed_ym:
        meta_parts.append(f"UPDATED {pushed_ym}")
    if homepage:
        meta_parts.append("LIVE DEMO")
    meta_str = "  &#183;  ".join(meta_parts)

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="pTitle pDesc">',
        f'<title id="pTitle">{esc(proj["title"])} — {esc(proj["subtitle"])}</title>',
        f'<desc id="pDesc">{esc(proj["desc"])} Built with {", ".join(proj["tags"])}. Click to open repository.</desc>',
        build_defs(t, accent, alt),
        build_styles(),
        f'<rect width="{width}" height="{height}" rx="12" fill="url(#bg)"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{t["border"]}" stroke-width="1"/>',
        f'<rect x="0.75" y="0.75" width="{width - 1.5}" height="{height - 1.5}" rx="11.5" fill="none" stroke="{accent}" stroke-width="1.6" class="border-scan" style="--bd:{fmt(b_delay, 1)}s" opacity="0.88"/>',
        f'<line x1="20" y1="1.2" x2="{width - 120}" y2="1.2" stroke="url(#topBar)" stroke-width="2.2"/>',
        # Isometric stage recess
        f'<rect x="{stage_x}" y="{stage_y}" width="{stage_w}" height="{stage_h}" rx="9" fill="{t["stage_bg"]}" stroke="{t["border"]}" stroke-width="0.9"/>',
        f'<rect x="{stage_x}" y="{stage_y}" width="{stage_w}" height="{stage_h}" rx="9" fill="url(#stageGlow)"/>',
        diorama_svg,
    ]

    if not mobile:
        btn_label = "LIVE + REPO &#8599;" if homepage else "VIEW REPO &#8599;"
        parts.append(
            f'<circle cx="{title_x + 4}" cy="40" r="3.4" fill="{accent}" filter="url(#glowS)"/>'
            f'<text x="{title_x + 15}" y="44" font-size="10.2" letter-spacing="1.6" fill="{accent}" class="mono">{esc(proj["subtitle"])}</text>'
            f'<text x="{width - 28}" y="44" text-anchor="end" font-size="9.5" letter-spacing="0.9" fill="{t["text_muted"]}" class="mono">{meta_str}</text>'
            f'<text x="{title_x}" y="78" font-size="25" font-weight="700" letter-spacing="-0.2" fill="{t["text_main"]}" class="sans">{esc(proj["title"])}</text>'
            f'<text x="{title_x}" y="109" font-size="14.2" fill="{t["text_sub"]}" class="sans">{esc(proj["desc"])}</text>'
            + render_tags(proj["tags"], title_x, 128, accent, t, fs=10.2, h=25, gap=7)
            + f'<rect x="{width - 166}" y="76" width="138" height="38" rx="19" fill="{t["pill_bg"]}" stroke="{accent}" stroke-width="1.35"/>'
            + f'<text x="{width - 97}" y="99.5" text-anchor="middle" font-size="10.8" font-weight="600" letter-spacing="0.7" fill="{t["text_main"]}" class="mono">{btn_label}</text>'
        )
    else:
        parts.append(
            f'<circle cx="{title_x + 4}" cy="40" r="4.0" fill="{accent}" filter="url(#glowS)"/>'
            f'<text x="{title_x + 15}" y="44.5" font-size="12.2" letter-spacing="1.1" fill="{accent}" class="mono">{esc(proj["subtitle_mob"])}</text>'
            f'<text x="{title_x}" y="78" font-size="25" font-weight="700" fill="{t["text_main"]}" class="sans">{esc(proj["title"])}</text>'
            f'<text x="{title_x}" y="112" font-size="15.0" fill="{t["text_sub"]}" class="sans">{esc(proj["desc_mob"][0])}</text>'
            f'<text x="{title_x}" y="134" font-size="15.0" fill="{t["text_sub"]}" class="sans">{esc(proj["desc_mob"][1])}</text>'
            + render_tags(proj["tags"][:3], title_x, 156, accent, t, fs=12.0, h=28, gap=6)
            + f'<rect x="{title_x}" y="200" width="166" height="38" rx="19" fill="{t["pill_bg"]}" stroke="{accent}" stroke-width="1.5"/>'
            + f'<text x="{title_x + 83}" y="224" text-anchor="middle" font-size="13.0" font-weight="600" letter-spacing="0.8" fill="{t["text_main"]}" class="mono">VIEW REPO &#8599;</text>'
        )

    parts.append(f'<rect width="{width}" height="{height}" rx="12" filter="url(#grain)" pointer-events="none"/>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    live_map = _load_live_flagship()
    for proj in PROJECTS:
        live = live_map.get(proj["slug"])
        for mode in ("dark", "light"):
            for mobile in (False, True):
                suffix = f"{'mobile-' if mobile else ''}{mode}"
                name = f"project-{proj['slug']}-{suffix}.svg"
                svg = generate_card(proj, mode, mobile, live)
                ET.fromstring(svg)
                out = ASSETS_DIR / name
                out.write_text(svg, encoding="utf-8")
                kb = out.stat().st_size / 1024.0
                assert kb < 500.0, f"{name} exceeds 500 KB ({kb:.1f} KB)"
                print(f"Generated {name:40s}  {kb:5.1f} KB")


if __name__ == "__main__":
    main()

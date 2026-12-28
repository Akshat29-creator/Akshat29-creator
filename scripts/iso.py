"""Shared isometric projection, lighting, geometry, and safe SVG helpers.

Single source of truth for "THE AKSHAT ENGINE" camera angle and light vector.
All README SVGs (and the companion Three.js city) share this exact orientation:
  - True isometric 30-deg projection (azimuth 45 deg, elevation 35.264 deg)
  - +x points down-right, +y points down-left, +z points straight up
  - Viewer looks from (+x, +y, +z) toward origin (0, 0, 0)
  - Key light comes from upper-left so Top is brightest, Front-Left is lit mid,
    and Front-Right is deep shadow with neon rim catchlights.
"""

from __future__ import annotations

import html
import math
from dataclasses import dataclass
from typing import Iterable, Sequence, Tuple

COS30 = math.cos(math.radians(30.0))  # 0.8660254...
SIN30 = math.sin(math.radians(30.0))  # 0.5
ISO_RING_RATIO = SIN30 / COS30        # tan(30 deg) = 0.5773503...

Point2 = Tuple[float, float]
Point3 = Tuple[float, float, float]


def _normalize(v: Point3) -> Point3:
    mag = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    if mag == 0:
        return (0.0, 0.0, 1.0)
    return (v[0] / mag, v[1] / mag, v[2] / mag)


# Consistent key-light vector across all scenes
KEY_LIGHT: Point3 = _normalize((-0.42, 0.68, 0.82))


@dataclass(frozen=True)
class IsoCamera:
    """Isometric camera converting 3D world coords into SVG 2D pixel coords."""

    origin_x: float
    origin_y: float
    scale: float

    def project(self, x: float, y: float, z: float = 0.0) -> Point2:
        sx = self.origin_x + (x - y) * COS30 * self.scale
        sy = self.origin_y + (x + y) * SIN30 * self.scale - z * self.scale
        return (sx, sy)

    def ring_radii(self, radius: float) -> Tuple[float, float]:
        """Return (rx, ry) of a horizontal world-space circle of given radius."""
        r = radius * math.sqrt(2.0) * self.scale
        return (r * COS30, r * SIN30)


def esc(text: str) -> str:
    """XML/SVG-escape untrusted text safely."""
    return html.escape(str(text), quote=True)


def fmt(val: float, digits: int = 1) -> str:
    """Compact coordinate formatting to keep SVG byte sizes lean."""
    s = f"{val:.{digits}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


def pts_str(points: Sequence[Point2], digits: int = 1) -> str:
    return " ".join(f"{fmt(x, digits)},{fmt(y, digits)}" for x, y in points)


def hex_to_rgb(color: str) -> Tuple[int, int, int]:
    c = color.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))


def rgb_to_hex(rgb: Tuple[int, int, int]) -> str:
    r, g, b = (max(0, min(255, int(round(v)))) for v in rgb)
    return f"#{r:02x}{g:02x}{b:02x}"


def mix_color(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    a = hex_to_rgb(c1)
    b = hex_to_rgb(c2)
    return rgb_to_hex(
        (
            a[0] + (b[0] - a[0]) * t,
            a[1] + (b[1] - a[1]) * t,
            a[2] + (b[2] - a[2]) * t,
        )
    )


def lambert_shade(normal: Point3) -> float:
    """Compute Lambertian factor in [0, 1] against KEY_LIGHT."""
    n = _normalize(normal)
    dot = n[0] * KEY_LIGHT[0] + n[1] * KEY_LIGHT[1] + n[2] * KEY_LIGHT[2]
    return max(0.0, dot)


def box_faces(
    cam: IsoCamera,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
) -> dict[str, list[Point2]]:
    """Return projected visible faces (top, left, right) of an axis-aligned box."""
    p = cam.project
    top = [p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1)]
    left = [p(x0, y1, z0), p(x1, y1, z0), p(x1, y1, z1), p(x0, y1, z1)]
    right = [p(x1, y1, z0), p(x1, y0, z0), p(x1, y0, z1), p(x1, y1, z1)]
    return {"top": top, "left": left, "right": right}


def poly_el(
    points: Sequence[Point2],
    fill: str,
    stroke: str | None = None,
    stroke_width: float = 0.6,
    opacity: float | None = None,
    extra: str = "",
) -> str:
    attrs = [f'points="{pts_str(points)}"', f'fill="{fill}"']
    if stroke:
        attrs.append(f'stroke="{stroke}" stroke-width="{fmt(stroke_width, 2)}" stroke-linejoin="round"')
    if opacity is not None and opacity < 0.999:
        attrs.append(f'opacity="{fmt(opacity, 2)}"')
    if extra:
        attrs.append(extra)
    return f"<polygon {' '.join(attrs)}/>"


def line_el(
    a: Point2,
    b: Point2,
    stroke: str,
    stroke_width: float = 1.0,
    opacity: float | None = None,
    cls: str = "",
    extra: str = "",
) -> str:
    attrs = [
        f'x1="{fmt(a[0])}" y1="{fmt(a[1])}"',
        f'x2="{fmt(b[0])}" y2="{fmt(b[1])}"',
        f'stroke="{stroke}" stroke-width="{fmt(stroke_width, 2)}"',
        'stroke-linecap="round"',
    ]
    if opacity is not None and opacity < 0.999:
        attrs.append(f'opacity="{fmt(opacity, 2)}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if extra:
        attrs.append(extra)
    return f"<line {' '.join(attrs)}/>"


def polyline_el(
    points: Sequence[Point2],
    stroke: str,
    stroke_width: float = 1.0,
    fill: str = "none",
    opacity: float | None = None,
    cls: str = "",
    extra: str = "",
) -> str:
    attrs = [
        f'points="{pts_str(points)}"',
        f'fill="{fill}"',
        f'stroke="{stroke}" stroke-width="{fmt(stroke_width, 2)}"',
        'stroke-linecap="round" stroke-linejoin="round"',
    ]
    if opacity is not None and opacity < 0.999:
        attrs.append(f'opacity="{fmt(opacity, 2)}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if extra:
        attrs.append(extra)
    return f"<polyline {' '.join(attrs)}/>"


def iso_ring_arc(
    cam: IsoCamera,
    cx: float,
    cy: float,
    cz: float,
    radius: float,
    deg_start: float,
    deg_end: float,
    steps: int = 36,
) -> list[Point2]:
    """Sample a horizontal world-space circular arc projected to 2D.

    In our camera (+x down-right, +y down-left), world angle t=45 deg is
    closest to the viewer (front) and t=225 deg is farthest (back).
    Screen-left is t=135 deg; screen-right is t=315 deg (-45 deg).
    """
    pts: list[Point2] = []
    for i in range(steps + 1):
        t = math.radians(deg_start + (deg_end - deg_start) * i / steps)
        pts.append(cam.project(cx + radius * math.cos(t), cy + radius * math.sin(t), cz))
    return pts


def svg_path_from_points(points: Sequence[Point2], close: bool = False) -> str:
    if not points:
        return ""
    head = f"M{fmt(points[0][0])},{fmt(points[0][1])}"
    body = "".join(f"L{fmt(x)},{fmt(y)}" for x, y in points[1:])
    return f"{head}{body}{'Z' if close else ''}"


def render_prism(
    cam: IsoCamera,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    top_fill: str,
    left_fill: str,
    right_fill: str,
    edge_color: str | None = None,
    edge_width: float = 0.55,
    top_rim: str | None = None,
    top_rim_opacity: float = 0.65,
    neon_belt_color: str | None = None,
    neon_belt_z: float | None = None,
    opacity: float | None = None,
) -> str:
    """Render an isometric architectural prism with crisp edge & optional neon belt."""
    f = box_faces(cam, x0, x1, y0, y1, z0, z1)
    out = [
        poly_el(f["left"], left_fill, edge_color, edge_width, opacity),
        poly_el(f["right"], right_fill, edge_color, edge_width, opacity),
        poly_el(f["top"], top_fill, edge_color, edge_width, opacity),
    ]
    if neon_belt_color is not None and neon_belt_z is not None:
        bl = [cam.project(x0, y1, neon_belt_z), cam.project(x1, y1, neon_belt_z), cam.project(x1, y0, neon_belt_z)]
        out.append(polyline_el(bl, neon_belt_color, 1.15, opacity=0.88))
    if top_rim:
        # Highlight key-lit ridges + subtle front corner ridge
        rim_left = [f["top"][3], f["top"][0], f["top"][1]]
        out.append(polyline_el(rim_left, top_rim, 0.9, opacity=top_rim_opacity))
        # Subtle vertical corner catchlight facing viewer
        out.append(line_el(cam.project(x1, y1, z0), cam.project(x1, y1, z1), top_rim, 0.55, opacity=top_rim_opacity * 0.45))
    return "".join(out)


def render_windows(
    cam: IsoCamera,
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
    lit_ratio: float,
    lit_colors: Sequence[str],
    dim_color: str,
    rng,
    cols_left: int = 3,
    cols_right: int = 3,
    rows: int = 4,
    pad_u: float = 0.16,
    pad_v: float = 0.18,
    twinkle_cls_pool: Sequence[str] = ("tw1", "tw2", "tw3", ""),
) -> str:
    """Project crisp parallelogram windows onto left (y=y1) and right (x=x1) faces."""
    parts: list[str] = []
    du = (1.0 - 2 * pad_u) / max(1, cols_left)
    dv = (1.0 - 2 * pad_v) / max(1, rows)
    gap_u = du * 0.28
    gap_v = dv * 0.34

    # Left face (y = y1, varies in x)
    for r in range(rows):
        v0 = pad_v + r * dv + gap_v * 0.5
        v1 = pad_v + (r + 1) * dv - gap_v * 0.5
        za = z0 + (z1 - z0) * v0
        zb = z0 + (z1 - z0) * v1
        for c in range(cols_left):
            u0 = pad_u + c * du + gap_u * 0.5
            u1 = pad_u + (c + 1) * du - gap_u * 0.5
            xa = x0 + (x1 - x0) * u0
            xb = x0 + (x1 - x0) * u1
            is_lit = rng.random() < lit_ratio
            fill = rng.choice(lit_colors) if is_lit else dim_color
            op = rng.uniform(0.62, 0.96) if is_lit else 0.32
            quad = [cam.project(xa, y1, za), cam.project(xb, y1, za), cam.project(xb, y1, zb), cam.project(xa, y1, zb)]
            cls = f' class="{rng.choice(twinkle_cls_pool)}"' if (is_lit and rng.random() < 0.28) else ""
            parts.append(f'<polygon points="{pts_str(quad)}" fill="{fill}" opacity="{fmt(op, 2)}"{cls}/>')

    # Right face (x = x1, varies in y)
    du_r = (1.0 - 2 * pad_u) / max(1, cols_right)
    gap_ur = du_r * 0.28
    for r in range(rows):
        v0 = pad_v + r * dv + gap_v * 0.5
        v1 = pad_v + (r + 1) * dv - gap_v * 0.5
        za = z0 + (z1 - z0) * v0
        zb = z0 + (z1 - z0) * v1
        for c in range(cols_right):
            u0 = pad_u + c * du_r + gap_ur * 0.5
            u1 = pad_u + (c + 1) * du_r - gap_ur * 0.5
            ya = y0 + (y1 - y0) * u0
            yb = y0 + (y1 - y0) * u1
            is_lit = rng.random() < (lit_ratio * 0.85)
            fill = rng.choice(lit_colors) if is_lit else dim_color
            op = rng.uniform(0.55, 0.90) if is_lit else 0.28
            quad = [cam.project(x1, ya, za), cam.project(x1, yb, za), cam.project(x1, yb, zb), cam.project(x1, ya, zb)]
            cls = f' class="{rng.choice(twinkle_cls_pool)}"' if (is_lit and rng.random() < 0.28) else ""
            parts.append(f'<polygon points="{pts_str(quad)}" fill="{fill}" opacity="{fmt(op, 2)}"{cls}/>')

    return "".join(parts)


def render_cylinder(
    cam: IsoCamera,
    cx: float,
    cy: float,
    z0: float,
    z1: float,
    radius: float,
    top_fill: str,
    side_grad_left: str,
    side_grad_right: str,
    stroke: str | None = None,
    steps: int = 24,
) -> str:
    """Render a vertical isometric cylinder from z0 to z1 using projected tangent ellipses."""
    rx, ry = cam.ring_radii(radius)
    p_bot = cam.project(cx, cy, z0)
    p_top = cam.project(cx, cy, z1)
    # Tangent side silhouette at screen-left and screen-right extremes
    body_d = (
        f"M{fmt(p_top[0] - rx)},{fmt(p_top[1])}"
        f"L{fmt(p_bot[0] - rx)},{fmt(p_bot[1])}"
        f"A{fmt(rx)},{fmt(ry)} 0 0 0 {fmt(p_bot[0] + rx)},{fmt(p_bot[1])}"
        f"L{fmt(p_top[0] + rx)},{fmt(p_top[1])}Z"
    )
    # Optional shadow half
    half_d = (
        f"M{fmt(p_top[0])},{fmt(p_top[1] + ry)}"
        f"L{fmt(p_bot[0])},{fmt(p_bot[1] + ry)}"
        f"A{fmt(rx)},{fmt(ry)} 0 0 0 {fmt(p_bot[0] + rx)},{fmt(p_bot[1])}"
        f"L{fmt(p_top[0] + rx)},{fmt(p_top[1])}"
        f"A{fmt(rx)},{fmt(ry)} 0 0 1 {fmt(p_top[0])},{fmt(p_top[1] + ry)}Z"
    )
    stroke_attr = f' stroke="{stroke}" stroke-width="0.55"' if stroke else ""
    return (
        f'<path d="{body_d}" fill="{side_grad_left}"{stroke_attr}/>'
        f'<path d="{half_d}" fill="{side_grad_right}" opacity="0.65"/>'
        f'<ellipse cx="{fmt(p_top[0])}" cy="{fmt(p_top[1])}" rx="{fmt(rx)}" ry="{fmt(ry)}" fill="{top_fill}"{stroke_attr}/>'
    )


def render_data_stream(
    cam: IsoCamera,
    world_pts: Iterable[Point3],
    color: str,
    width: float = 1.6,
    cls: str = "stream",
    delay_s: float = 0.0,
) -> str:
    """Render a glowing animated data conduit along world-space polyline points."""
    pts = [cam.project(x, y, z) for x, y, z in world_pts]
    d = svg_path_from_points(pts)
    style = f' style="animation-delay:{fmt(delay_s, 2)}s"' if delay_s else ""
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{fmt(width * 2.2, 2)}" opacity="0.16" stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{fmt(width, 2)}" class="{cls}" stroke-linecap="round" stroke-linejoin="round"{style}/>'
    )

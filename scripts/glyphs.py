"""Geometric architectural display glyphs sampled into particle point clouds.

Generates pure vector strokes and deterministic particle coordinates for
"AKSHAT AWASTHI" so the SVG name assembly works identically on every OS and
browser without relying on external web fonts.
"""

from __future__ import annotations

import math
from typing import List, Tuple

Segment = Tuple[Tuple[float, float], Tuple[float, float]]
Particle = Tuple[float, float]

# Clean monoline geometric uppercase glyphs in a normalized [0..1] x [0..1] box
# (y=0 top, y=1 bottom). Width overrides allow tight optical kerning.
GLYPHS: dict[str, tuple[float, list[Segment]]] = {
    "A": (
        0.92,
        [
            ((0.02, 1.0), (0.46, 0.0)),
            ((0.46, 0.0), (0.90, 1.0)),
            ((0.18, 0.68), (0.74, 0.68)),
        ],
    ),
    "K": (
        0.84,
        [
            ((0.06, 0.0), (0.06, 1.0)),
            ((0.80, 0.0), (0.08, 0.56)),
            ((0.28, 0.42), (0.82, 1.0)),
        ],
    ),
    "S": (
        0.84,
        [
            ((0.78, 0.16), (0.64, 0.02)),
            ((0.64, 0.02), (0.24, 0.02)),
            ((0.24, 0.02), (0.08, 0.18)),
            ((0.08, 0.18), (0.08, 0.34)),
            ((0.08, 0.34), (0.24, 0.47)),
            ((0.24, 0.47), (0.62, 0.53)),
            ((0.62, 0.53), (0.80, 0.68)),
            ((0.80, 0.68), (0.80, 0.84)),
            ((0.80, 0.84), (0.62, 0.98)),
            ((0.62, 0.98), (0.22, 0.98)),
            ((0.22, 0.98), (0.06, 0.84)),
        ],
    ),
    "H": (
        0.86,
        [
            ((0.06, 0.0), (0.06, 1.0)),
            ((0.80, 0.0), (0.80, 1.0)),
            ((0.06, 0.49), (0.80, 0.49)),
        ],
    ),
    "T": (
        0.82,
        [
            ((0.02, 0.0), (0.80, 0.0)),
            ((0.41, 0.0), (0.41, 1.0)),
        ],
    ),
    "W": (
        1.10,
        [
            ((0.02, 0.0), (0.24, 1.0)),
            ((0.24, 1.0), (0.55, 0.24)),
            ((0.55, 0.24), (0.86, 1.0)),
            ((0.86, 1.0), (1.08, 0.0)),
        ],
    ),
    "I": (
        0.34,
        [
            ((0.17, 0.0), (0.17, 1.0)),
            ((0.04, 0.0), (0.30, 0.0)),
            ((0.04, 1.0), (0.30, 1.0)),
        ],
    ),
    "E": (
        0.78,
        [
            ((0.08, 0.0), (0.08, 1.0)),
            ((0.08, 0.0), (0.76, 0.0)),
            ((0.08, 0.49), (0.64, 0.49)),
            ((0.08, 1.0), (0.76, 1.0)),
        ],
    ),
    "N": (
        0.86,
        [
            ((0.06, 1.0), (0.06, 0.0)),
            ((0.06, 0.0), (0.80, 1.0)),
            ((0.80, 1.0), (0.80, 0.0)),
        ],
    ),
    "G": (
        0.86,
        [
            ((0.80, 0.18), (0.62, 0.02)),
            ((0.62, 0.02), (0.26, 0.02)),
            ((0.26, 0.02), (0.08, 0.22)),
            ((0.08, 0.22), (0.08, 0.78)),
            ((0.08, 0.78), (0.26, 0.98)),
            ((0.26, 0.98), (0.64, 0.98)),
            ((0.64, 0.98), (0.82, 0.80)),
            ((0.82, 0.80), (0.82, 0.52)),
            ((0.82, 0.52), (0.48, 0.52)),
        ],
    ),
    " ": (0.46, []),
}


def layout_word_strokes(
    text: str,
    height: float,
    tracking: float = 0.22,
    center_x: float = 600.0,
    top_y: float = 40.0,
) -> tuple[list[Segment], float, float]:
    """Layout text into world-space 2D line segments centered at center_x."""
    total_w = 0.0
    for i, ch in enumerate(text):
        w, _ = GLYPHS[ch]
        total_w += w * height
        if i < len(text) - 1:
            total_w += tracking * height
    x = center_x - total_w * 0.5
    segs: list[Segment] = []
    for ch in text:
        w, g_segs = GLYPHS[ch]
        for (ax, ay), (bx, by) in g_segs:
            segs.append(((x + ax * height, top_y + ay * height), (x + bx * height, top_y + by * height)))
        x += (w + tracking) * height
    return segs, center_x - total_w * 0.5, total_w


def sample_particles(
    segments: list[Segment],
    spacing: float = 7.5,
) -> List[Particle]:
    """Uniformly sample glowing particles along glyph segments, deduplicating joints."""
    raw: list[Particle] = []
    for (ax, ay), (bx, by) in segments:
        dx = bx - ax
        dy = by - ay
        length = math.hypot(dx, dy)
        steps = max(1, int(round(length / spacing)))
        for i in range(steps + 1):
            t = i / steps
            px = ax + dx * t
            py = ay + dy * t
            # Deduplicate vertices within 2.5 px so corners stay clean
            if not any(math.hypot(px - qx, py - qy) < 2.6 for qx, qy in raw):
                raw.append((px, py))
    return raw


def segments_to_path_d(segments: list[Segment]) -> str:
    parts = []
    for (ax, ay), (bx, by) in segments:
        parts.append(f"M{ax:.1f},{ay:.1f}L{bx:.1f},{by:.1f}")
    return "".join(parts)

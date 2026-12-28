"""Rebuild all profile README SVGs and validate XML, <500 KB, and safety rules."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))

import generate_achievements
import generate_activity
import generate_contact
import generate_divider
import generate_hero
import generate_projects
import generate_stack
import generate_telemetry

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"


def validate_all() -> None:
    svgs = sorted(ASSETS_DIR.glob("*.svg"))
    total_bytes = 0
    max_kb = 0.0
    max_name = ""
    for p in svgs:
        txt = p.read_text(encoding="utf-8")
        ET.fromstring(txt)
        sz = p.stat().st_size
        total_bytes += sz
        kb = sz / 1024.0
        if kb > max_kb:
            max_kb, max_name = kb, p.name
        if sz >= 500 * 1024:
            raise AssertionError(f"{p.name} exceeds 500 KB ({kb:.1f} KB)")
        low = txt.lower()
        for bad in ("<script", "<iframe", "<foreignobject", "javascript:"):
            if bad in low:
                raise AssertionError(f"Forbidden token {bad} in {p.name}")
        urls = [u for u in re.findall(r"https?://[^\s\"')]+", txt) if "www.w3.org/2000/svg" not in u]
        if urls:
            raise AssertionError(f"External URL in {p.name}: {urls}")
    print(f"\nAUDIT PASS: {len(svgs)} SVGs | total {total_bytes/1024:.1f} KB | largest {max_name} ({max_kb:.1f} KB)")


def main() -> None:
    for mod in (
        generate_hero,
        generate_divider,
        generate_telemetry,
        generate_activity,
        generate_stack,
        generate_projects,
        generate_achievements,
        generate_contact,
    ):
        mod.main()
    validate_all()


if __name__ == "__main__":
    main()

"""SVG contact-sheet rendering and editable project export.

The contact sheet is a stick/silhouette diagnostic for checking poses and
timing. It is explicitly NOT final art and makes no claim about the
character's appearance or identity.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from .planner import BONES

_PANEL_W = 180
_PANEL_H = 220
_HEADER_H = 28
# World window mapped into each panel (x right, y up before the SVG flip).
_X_MIN, _X_MAX = -1.05, 1.05
_Y_MIN, _Y_MAX = -1.05, 1.25


def _select_panels(frames: list[dict[str, Any]], max_panels: int) -> list[dict[str, Any]]:
    if len(frames) <= max_panels:
        return list(frames)
    indices = {
        round(i * (len(frames) - 1) / (max_panels - 1)) for i in range(max_panels)
    }
    return [frames[i] for i in sorted(indices)]


def _to_panel(x: float, y: float, origin_x: float, origin_y: float) -> tuple[float, float]:
    px = origin_x + (x - _X_MIN) / (_X_MAX - _X_MIN) * _PANEL_W
    py = origin_y + (_Y_MAX - y) / (_Y_MAX - _Y_MIN) * _PANEL_H
    return px, py


def render_svg(
    frames: list[dict[str, Any]], path: str | Path, *, max_panels: int = 12
) -> Path:
    """Write a contact-sheet SVG of stick figures; returns the path."""
    if not frames:
        raise ValueError("frames must be non-empty")
    if max_panels < 1:
        raise ValueError("max_panels must be at least 1")

    panels = _select_panels(frames, max_panels)
    cols = min(6, len(panels))
    rows = (len(panels) + cols - 1) // cols
    width = cols * _PANEL_W
    height = _HEADER_H + rows * _PANEL_H

    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="8" y="19" font-family="sans-serif" font-size="13" fill="#222222">'
        f"{escape('UAI prototype contact sheet - stick/silhouette diagnostic, not final art')}"
        "</text>",
    ]

    for index, frame in enumerate(panels):
        origin_x = (index % cols) * _PANEL_W
        origin_y = _HEADER_H + (index // cols) * _PANEL_H
        positions = frame["positions"]
        parts.append(
            f'<rect x="{origin_x + 1}" y="{origin_y + 1}" width="{_PANEL_W - 2}" '
            f'height="{_PANEL_H - 2}" fill="none" stroke="#cccccc"/>'
        )
        # Ground line at y = -0.92 (approximate ankle height in rest pose).
        _, ground_y = _to_panel(0.0, -0.92, origin_x, origin_y)
        parts.append(
            f'<line x1="{origin_x + 6}" y1="{ground_y:.1f}" x2="{origin_x + _PANEL_W - 6}" '
            f'y2="{ground_y:.1f}" stroke="#dddddd"/>'
        )
        for parent, child, _length, _rest in BONES:
            x1, y1 = _to_panel(*positions[parent], origin_x, origin_y)
            x2, y2 = _to_panel(*positions[child], origin_x, origin_y)
            parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="#333333" stroke-width="5" stroke-linecap="round"/>'
            )
        for joint, (x, y) in positions.items():
            cx, cy = _to_panel(x, y, origin_x, origin_y)
            if joint == "head":
                parts.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="13" fill="none" '
                    f'stroke="#333333" stroke-width="3"/>'
                )
            else:
                parts.append(
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="#b03060"/>'
                )
        parts.append(
            f'<text x="{origin_x + 8}" y="{origin_y + _PANEL_H - 8}" '
            f'font-family="sans-serif" font-size="11" fill="#555555">'
            f"t={frame['t']:.2f}s</text>"
        )

    parts.append("</svg>")
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parts) + "\n", encoding="utf-8")
    return out


def export_project(
    scene: dict[str, Any], frames: list[dict[str, Any]], path: str | Path
) -> Path:
    """Write an editable JSON project (scene + sampled frames)."""
    project = {
        "format": "uai-project",
        "version": "1.0",
        "editable": True,
        "notes": (
            "Deterministic prototype export. Edit scene.keyframes and re-run "
            "the pipeline; frames are derived data. Stick-figure diagnostic "
            "only - not final art."
        ),
        "scene": scene,
        "frames": frames,
    }
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(project, indent=2) + "\n", encoding="utf-8")
    return out

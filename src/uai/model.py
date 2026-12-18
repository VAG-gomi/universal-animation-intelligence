"""Scene data model and validation for the UAI prototype.

A scene is a plain JSON-compatible dict with fields:
    version, instruction, character{id, identity_anchors}, action,
    duration_s, fps, keyframes[{t, angles{joint: deg}}],
    constraints{joint_limits}

Dataclasses are provided as a typed convenience; ``validate_scene``
accepts either a dict or a ``Scene`` and returns a list of human-readable
error strings (empty list means valid). It never raises on bad input.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

from .planner import ACTIONS, JOINTS

SCENE_VERSION = "1.0"


@dataclass
class Character:
    id: str
    identity_anchors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "identity_anchors": list(self.identity_anchors)}


@dataclass
class Keyframe:
    t: float
    angles: dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {"t": self.t, "angles": dict(self.angles)}


@dataclass
class Scene:
    instruction: str
    character: Character
    action: str
    duration_s: float
    fps: int
    keyframes: list[Keyframe]
    constraints: dict[str, Any] = field(default_factory=dict)
    version: str = SCENE_VERSION

    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "instruction": self.instruction,
            "character": self.character.to_dict(),
            "action": self.action,
            "duration_s": self.duration_s,
            "fps": self.fps,
            "keyframes": [kf.to_dict() for kf in self.keyframes],
            "constraints": self.constraints,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Scene":
        character = data.get("character") or {}
        return cls(
            version=data.get("version", SCENE_VERSION),
            instruction=data.get("instruction", ""),
            character=Character(
                id=character.get("id", ""),
                identity_anchors=list(character.get("identity_anchors") or []),
            ),
            action=data.get("action", ""),
            duration_s=data.get("duration_s", 0.0),
            fps=data.get("fps", 0),
            keyframes=[
                Keyframe(t=kf.get("t", 0.0), angles=dict(kf.get("angles") or {}))
                for kf in (data.get("keyframes") or [])
            ],
            constraints=dict(data.get("constraints") or {}),
        )


def _is_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def validate_scene(scene: Any) -> list[str]:
    """Return a list of validation errors; empty means the scene is valid."""
    if isinstance(scene, Scene):
        scene = scene.to_dict()
    if not isinstance(scene, dict):
        return [f"scene must be a dict, got {type(scene).__name__}"]

    errors: list[str] = []

    version = scene.get("version")
    if not isinstance(version, str) or not version:
        errors.append("version must be a non-empty string")

    instruction = scene.get("instruction")
    if not isinstance(instruction, str) or not instruction.strip():
        errors.append("instruction must be a non-empty string")

    character = scene.get("character")
    if not isinstance(character, dict):
        errors.append("character must be a dict with id and identity_anchors")
    else:
        if not isinstance(character.get("id"), str) or not character["id"].strip():
            errors.append("character.id must be a non-empty string")
        anchors = character.get("identity_anchors")
        if (
            not isinstance(anchors, list)
            or not anchors
            or any(not isinstance(a, str) or not a.strip() for a in anchors)
        ):
            errors.append(
                "character.identity_anchors must be a non-empty list of strings"
            )

    action = scene.get("action")
    if action not in ACTIONS:
        errors.append(f"action must be one of {list(ACTIONS)}, got {action!r}")

    duration = scene.get("duration_s")
    if not _is_number(duration) or duration <= 0:
        errors.append("duration_s must be a positive number")
        duration = None

    fps = scene.get("fps")
    if not isinstance(fps, int) or isinstance(fps, bool) or not (1 <= fps <= 120):
        errors.append("fps must be an integer between 1 and 120")

    keyframes = scene.get("keyframes")
    if not isinstance(keyframes, list) or not keyframes:
        errors.append("keyframes must be a non-empty list")
    else:
        previous_t: float | None = None
        for index, keyframe in enumerate(keyframes):
            where = f"keyframes[{index}]"
            if not isinstance(keyframe, dict):
                errors.append(f"{where} must be a dict")
                continue
            t = keyframe.get("t")
            if not _is_number(t):
                errors.append(f"{where}.t must be a number")
            else:
                if t < 0 or (duration is not None and t > duration):
                    errors.append(f"{where}.t={t} is outside [0, duration_s]")
                if previous_t is not None and t <= previous_t:
                    errors.append(
                        f"{where}.t={t} is not strictly after previous t={previous_t}"
                    )
                previous_t = t
            angles = keyframe.get("angles")
            if not isinstance(angles, dict):
                errors.append(f"{where}.angles must be a dict of joint: degrees")
            else:
                for joint, degrees in angles.items():
                    if joint not in JOINTS:
                        errors.append(f"{where}.angles has unknown joint {joint!r}")
                    elif not _is_number(degrees):
                        errors.append(
                            f"{where}.angles[{joint!r}] must be a finite number"
                        )

    constraints = scene.get("constraints")
    if constraints is not None:
        if not isinstance(constraints, dict):
            errors.append("constraints must be a dict")
        else:
            limits = constraints.get("joint_limits")
            if limits is not None:
                if not isinstance(limits, dict):
                    errors.append("constraints.joint_limits must be a dict")
                else:
                    for joint, bounds in limits.items():
                        if joint not in JOINTS:
                            errors.append(
                                f"constraints.joint_limits has unknown joint {joint!r}"
                            )
                        elif (
                            not isinstance(bounds, (list, tuple))
                            or len(bounds) != 2
                            or not all(_is_number(b) for b in bounds)
                            or bounds[0] > bounds[1]
                        ):
                            errors.append(
                                f"constraints.joint_limits[{joint!r}] must be "
                                "[min, max] with min <= max"
                            )

    return errors

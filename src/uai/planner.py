"""Deterministic keyword planner and 2D skeleton for the UAI prototype.

This is a rule-based baseline only. It makes no claim of intelligence,
understanding, or final animation quality.

Angle convention
----------------
Angles are degrees of *relative* rotation at a joint. A bone's direction is
its rest direction plus the summed angles of its parent joint and all of
that joint's ancestors. Terminal joints (head, wrists, ankles) therefore
carry an orientation angle that is stored and limit-checked but does not
move any further joint, because they have no child bone.

Coordinates are in arbitrary units, x to the character's right, y up.
The rest pose faces the viewer with arms and legs pointing down.
"""

from __future__ import annotations

import math
import re
from typing import Any

# Anatomy required by the Stage 2 spec, in a stable order.
JOINTS: tuple[str, ...] = (
    "pelvis",
    "spine",
    "neck",
    "head",
    "shoulder_l",
    "elbow_l",
    "wrist_l",
    "shoulder_r",
    "elbow_r",
    "wrist_r",
    "hip_l",
    "knee_l",
    "ankle_l",
    "hip_r",
    "knee_r",
    "ankle_r",
)

# (parent, child, length, rest_direction_degrees); 0 deg = +x, 90 deg = +y.
# Bone lengths are constant by construction: forward kinematics only ever
# places a child at parent + length * unit_vector(direction).
BONES: tuple[tuple[str, str, float, float], ...] = (
    ("pelvis", "spine", 0.30, 90.0),
    ("spine", "neck", 0.30, 90.0),
    ("neck", "head", 0.25, 90.0),
    ("spine", "shoulder_l", 0.20, 180.0),
    ("shoulder_l", "elbow_l", 0.28, -90.0),
    ("elbow_l", "wrist_l", 0.26, -90.0),
    ("spine", "shoulder_r", 0.20, 0.0),
    ("shoulder_r", "elbow_r", 0.28, -90.0),
    ("elbow_r", "wrist_r", 0.26, -90.0),
    ("pelvis", "hip_l", 0.12, 180.0),
    ("hip_l", "knee_l", 0.40, -90.0),
    ("knee_l", "ankle_l", 0.40, -90.0),
    ("pelvis", "hip_r", 0.12, 0.0),
    ("hip_r", "knee_r", 0.40, -90.0),
    ("knee_r", "ankle_r", 0.40, -90.0),
)

BONE_LENGTHS: dict[tuple[str, str], float] = {
    (parent, child): length for parent, child, length, _ in BONES
}

# Inclusive (min, max) relative-rotation limits in degrees.
JOINT_LIMITS: dict[str, tuple[float, float]] = {
    "pelvis": (-20.0, 20.0),
    "spine": (-50.0, 50.0),
    "neck": (-40.0, 40.0),
    "head": (-30.0, 30.0),
    "shoulder_l": (-170.0, 170.0),
    "elbow_l": (-150.0, 150.0),
    "wrist_l": (-70.0, 70.0),
    "shoulder_r": (-170.0, 170.0),
    "elbow_r": (-150.0, 150.0),
    "wrist_r": (-70.0, 70.0),
    "hip_l": (-120.0, 120.0),
    "knee_l": (-140.0, 140.0),
    "ankle_l": (-50.0, 50.0),
    "hip_r": (-120.0, 120.0),
    "knee_r": (-140.0, 140.0),
    "ankle_r": (-50.0, 50.0),
}

ACTIONS: tuple[str, ...] = ("wave", "bow", "reach", "idle", "shy_hide")

# Strong action verbs win over the weak adjective "shy", so that e.g.
# "Miss Shy Lady waves" plans a wave rather than a hide.
_STRONG_KEYWORDS: dict[str, str] = {
    "wave": "wave",
    "waves": "wave",
    "waving": "wave",
    "bow": "bow",
    "bows": "bow",
    "bowing": "bow",
    "reach": "reach",
    "reaches": "reach",
    "reaching": "reach",
    "idle": "idle",
    "stand": "idle",
    "stands": "idle",
    "standing": "idle",
    "wait": "idle",
    "waits": "idle",
    "waiting": "idle",
    "hide": "shy_hide",
    "hides": "shy_hide",
    "hiding": "shy_hide",
    "shy_hide": "shy_hide",
}
_WEAK_KEYWORDS: dict[str, str] = {"shy": "shy_hide", "shyly": "shy_hide"}

_STOPWORDS = frozenset(
    {
        "a", "an", "the", "please", "she", "her", "he", "his", "him", "it",
        "to", "for", "at", "me", "us", "and", "then", "character", "girl",
        "lady", "miss", "hello", "now", "gently", "slowly", "quickly",
    }
)

# Keyframe presets as (time_fraction, sparse_angles). Missing joints are 0.
# Shoulder sign note: a positive shoulder_r angle raises the right arm
# outward/upward; a negative shoulder_l angle raises the left arm.
_PRESETS: dict[str, dict[str, Any]] = {
    "idle": {
        "duration_s": 2.0,
        "keyframes": [
            (0.0, {}),
            (0.5, {"spine": 2.0, "shoulder_l": -4.0, "shoulder_r": 4.0}),
            (1.0, {}),
        ],
    },
    "wave": {
        "duration_s": 2.0,
        "keyframes": [
            (0.0, {}),
            (0.25, {"shoulder_r": 150.0, "elbow_r": -20.0, "wrist_r": 10.0,
                    "neck": -5.0}),
            (0.5, {"shoulder_r": 150.0, "elbow_r": 20.0, "wrist_r": -10.0,
                   "neck": -5.0}),
            (0.75, {"shoulder_r": 150.0, "elbow_r": -20.0, "wrist_r": 10.0,
                    "neck": -5.0}),
            (1.0, {}),
        ],
    },
    "bow": {
        "duration_s": 2.0,
        "keyframes": [
            (0.0, {}),
            (0.4, {"pelvis": -10.0, "spine": 45.0, "neck": 20.0,
                   "shoulder_l": 10.0, "shoulder_r": -10.0}),
            (0.6, {"pelvis": -10.0, "spine": 45.0, "neck": 20.0,
                   "shoulder_l": 10.0, "shoulder_r": -10.0}),
            (1.0, {}),
        ],
    },
    "reach": {
        "duration_s": 1.5,
        "keyframes": [
            (0.0, {}),
            (0.5, {"spine": 10.0, "neck": -5.0, "shoulder_r": 90.0,
                   "elbow_r": 0.0}),
            (1.0, {}),
        ],
    },
    "shy_hide": {
        "duration_s": 2.0,
        "keyframes": [
            (0.0, {}),
            (0.4, {"pelvis": -5.0, "spine": 25.0, "neck": 25.0,
                   "shoulder_l": -60.0, "elbow_l": -110.0,
                   "shoulder_r": 60.0, "elbow_r": 110.0}),
            (0.7, {"pelvis": -5.0, "spine": 25.0, "neck": 25.0,
                   "shoulder_l": -60.0, "elbow_l": -110.0,
                   "shoulder_r": 60.0, "elbow_r": 110.0}),
            (1.0, {}),
        ],
    },
}


def forward_kinematics(
    angles: dict[str, float] | None = None,
) -> dict[str, list[float]]:
    """Return {joint: [x, y]} positions for the given relative angles.

    Missing joints default to 0 degrees. Unknown joint names raise
    ValueError so typos cannot silently produce a plausible pose.
    """
    angles = dict(angles or {})
    unknown = sorted(set(angles) - set(JOINTS))
    if unknown:
        raise ValueError(f"unknown joint(s): {', '.join(unknown)}")

    positions: dict[str, list[float]] = {"pelvis": [0.0, 0.0]}
    # Cumulative rotation at each joint (its own angle plus ancestors').
    cumulative: dict[str, float] = {"pelvis": float(angles.get("pelvis", 0.0))}

    # BONES is ordered parent-before-child, so one pass suffices.
    for parent, child, length, rest_deg in BONES:
        direction = math.radians(rest_deg + cumulative[parent])
        px, py = positions[parent]
        positions[child] = [
            px + length * math.cos(direction),
            py + length * math.sin(direction),
        ]
        cumulative[child] = cumulative[parent] + float(angles.get(child, 0.0))

    return {joint: positions[joint] for joint in JOINTS}


def _detect_action(tokens: list[str]) -> tuple[str, str | None]:
    """First strong keyword in text order wins; then weak; else idle."""
    for token in tokens:
        if token in _STRONG_KEYWORDS:
            return _STRONG_KEYWORDS[token], token
    for token in tokens:
        if token in _WEAK_KEYWORDS:
            return _WEAK_KEYWORDS[token], token
    return "idle", None


def parse_instruction(
    text: str,
    *,
    duration_s: float | None = None,
    fps: int = 24,
    character_id: str = "character",
    identity_anchors: list[str] | None = None,
) -> dict[str, Any]:
    """Parse an instruction into a scene dict, deterministically.

    Keyword actions: wave / bow / reach / idle / shy_hide. Anything
    unrecognised defaults to idle and the unknown words are recorded in
    ``unknown_words`` instead of being silently dropped.
    """
    if not isinstance(text, str) or not text.strip():
        raise ValueError("instruction text must be a non-empty string")
    if fps <= 0:
        raise ValueError("fps must be positive")

    tokens = re.findall(r"[a-z_]+", text.lower())
    action, matched = _detect_action(tokens)
    known = set(_STRONG_KEYWORDS) | set(_WEAK_KEYWORDS) | _STOPWORDS
    unknown_words = [token for token in tokens if token not in known]

    preset = _PRESETS[action]
    duration = float(duration_s) if duration_s is not None else preset["duration_s"]
    if duration <= 0:
        raise ValueError("duration_s must be positive")

    keyframes = [
        {
            "t": round(fraction * duration, 6),
            "angles": {joint: float(deg) for joint, deg in sparse.items()},
        }
        for fraction, sparse in preset["keyframes"]
    ]

    return {
        "version": "1.0",
        "instruction": text,
        "character": {
            "id": character_id,
            # Honest placeholder: no real identity reference is supplied to
            # this prototype, so none is claimed.
            "identity_anchors": list(
                identity_anchors or ["unspecified_identity_anchor"]
            ),
        },
        "action": action,
        "duration_s": duration,
        "fps": int(fps),
        "keyframes": keyframes,
        "constraints": {
            "joint_limits": {
                joint: [low, high] for joint, (low, high) in JOINT_LIMITS.items()
            }
        },
        "matched_keyword": matched,
        "unknown_words": unknown_words,
    }

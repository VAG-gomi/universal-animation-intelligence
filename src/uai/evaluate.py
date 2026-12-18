"""Structured evaluation of a scene and its sampled frames.

Every check emits one finding with the fixed keys:
    requirement, expected, observed, status, failure, affected,
    evidence, proposed_correction
``status`` is "pass" or "fail". Passing findings have failure=None and
proposed_correction=None. The evaluator reports; it never silently fixes.
"""

from __future__ import annotations

import math
from typing import Any

from .model import validate_scene
from .planner import BONES, JOINT_LIMITS

# A joint moving more than this between consecutive frames is a continuity
# break (a visible snap), regardless of fps.
MAX_JOINT_DELTA_DEG = 30.0
BONE_LENGTH_TOLERANCE = 1e-6


def _finding(
    requirement: str,
    expected: Any,
    observed: Any,
    passed: bool,
    *,
    failure: str | None = None,
    affected: list[str] | None = None,
    evidence: Any = None,
    proposed_correction: str | None = None,
) -> dict[str, Any]:
    return {
        "requirement": requirement,
        "expected": expected,
        "observed": observed,
        "status": "pass" if passed else "fail",
        "failure": None if passed else failure,
        "affected": affected or [],
        "evidence": evidence,
        "proposed_correction": None if passed else proposed_correction,
    }


def _limits_for(scene: dict[str, Any]) -> dict[str, tuple[float, float]]:
    raw = ((scene.get("constraints") or {}).get("joint_limits")) or {}
    limits = dict(JOINT_LIMITS)
    for joint, bounds in raw.items():
        if joint in limits and isinstance(bounds, (list, tuple)) and len(bounds) == 2:
            limits[joint] = (float(bounds[0]), float(bounds[1]))
    return limits


def evaluate(scene: dict[str, Any], frames: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Run all checks and return the structured findings list."""
    findings: list[dict[str, Any]] = []

    # 1. Scene schema validity.
    errors = validate_scene(scene)
    findings.append(
        _finding(
            "scene_schema_valid",
            "no validation errors",
            f"{len(errors)} validation error(s)",
            not errors,
            failure="; ".join(errors) or None,
            affected=["scene"],
            evidence=errors,
            proposed_correction="Fix the listed scene fields and re-validate.",
        )
    )

    # 2. Joint limits across all sampled frames.
    limits = _limits_for(scene)
    violations: list[dict[str, Any]] = []
    for frame in frames:
        for joint, degrees in (frame.get("angles") or {}).items():
            if joint in limits:
                low, high = limits[joint]
                if degrees < low or degrees > high:
                    violations.append(
                        {"t": frame.get("t"), "joint": joint,
                         "degrees": degrees, "limit": [low, high]}
                    )
    findings.append(
        _finding(
            "joint_limits_respected",
            "every joint angle within its [min, max] limit in every frame",
            f"{len(violations)} violation(s) in {len(frames)} frame(s)",
            not violations,
            failure="joint angle(s) outside anatomical limits" if violations else None,
            affected=sorted({v["joint"] for v in violations}),
            evidence=violations[:10],
            proposed_correction=(
                "Clamp or re-author the offending keyframe angles to within "
                "the joint limits, then re-sample."
            ),
        )
    )

    # 3. Bone-length constancy (FK guarantees it; verify, do not assume).
    max_deviation = 0.0
    worst_bone: str | None = None
    for frame in frames:
        positions = frame.get("positions") or {}
        for parent, child, length, _rest in BONES:
            if parent in positions and child in positions:
                (x1, y1), (x2, y2) = positions[parent], positions[child]
                deviation = abs(math.hypot(x2 - x1, y2 - y1) - length)
                if deviation > max_deviation:
                    max_deviation = deviation
                    worst_bone = f"{parent}->{child}"
    findings.append(
        _finding(
            "bone_lengths_constant",
            f"max deviation from nominal bone length <= {BONE_LENGTH_TOLERANCE}",
            f"max deviation {max_deviation:.3e}",
            max_deviation <= BONE_LENGTH_TOLERANCE,
            failure="a bone changed length between frames" if max_deviation > BONE_LENGTH_TOLERANCE else None,
            affected=[worst_bone] if worst_bone and max_deviation > BONE_LENGTH_TOLERANCE else [],
            evidence={"worst_bone": worst_bone, "max_deviation": max_deviation},
            proposed_correction="Regenerate positions with forward_kinematics; do not hand-edit positions.",
        )
    )

    # 4. Continuity: largest per-frame joint-angle change.
    max_delta = 0.0
    worst_joint: str | None = None
    for earlier, later in zip(frames, frames[1:]):
        joints = set(earlier.get("angles") or {}) | set(later.get("angles") or {})
        for joint in joints:
            delta = abs(
                float((later.get("angles") or {}).get(joint, 0.0))
                - float((earlier.get("angles") or {}).get(joint, 0.0))
            )
            if delta > max_delta:
                max_delta, worst_joint = delta, joint
    findings.append(
        _finding(
            "motion_continuity",
            f"max joint delta between consecutive frames <= {MAX_JOINT_DELTA_DEG} deg",
            f"max delta {max_delta:.3f} deg",
            max_delta <= MAX_JOINT_DELTA_DEG,
            failure="joint angle snaps between consecutive frames" if max_delta > MAX_JOINT_DELTA_DEG else None,
            affected=[worst_joint] if worst_joint and max_delta > MAX_JOINT_DELTA_DEG else [],
            evidence={"worst_joint": worst_joint, "max_delta_deg": max_delta},
            proposed_correction="Add intermediate keyframes, lengthen the segment, or raise fps.",
        )
    )

    # 5. Exactly two wrist endpoints (present in positions, childless in BONES).
    parents = {parent for parent, _c, _l, _r in BONES}
    wrist_joints = sorted(
        {child for _p, child, _l, _r in BONES if child.startswith("wrist_")}
    )
    endpoints = [j for j in wrist_joints if j not in parents]
    present_everywhere = bool(frames) and all(
        all(j in (frame.get("positions") or {}) for j in endpoints) for frame in frames
    )
    wrist_ok = len(endpoints) == 2 and present_everywhere
    findings.append(
        _finding(
            "exactly_two_wrist_endpoints",
            "2 wrist endpoints present in every frame",
            f"{len(endpoints)} wrist endpoint(s): {endpoints}; "
            f"present in every frame: {present_everywhere}",
            wrist_ok,
            failure="wrist endpoint count or presence is wrong" if not wrist_ok else None,
            affected=endpoints,
            evidence={"wrist_endpoints": endpoints, "frames": len(frames)},
            proposed_correction="Restore the wrist_l/wrist_r terminal joints in the skeleton and frames.",
        )
    )

    # 6. Timing monotonic, spanning [0, duration_s].
    times = [frame.get("t") for frame in frames]
    duration = scene.get("duration_s")
    monotonic = all(
        isinstance(t, (int, float)) for t in times
    ) and all(b > a for a, b in zip(times, times[1:]))
    spans = bool(times) and times[0] == 0 and (
        not isinstance(duration, (int, float))
        or abs(times[-1] - duration) < 1e-9
    )
    findings.append(
        _finding(
            "timing_monotonic",
            "frame times strictly increasing from 0 to duration_s",
            f"{len(times)} frame(s), first={times[0] if times else None}, "
            f"last={times[-1] if times else None}",
            monotonic and spans,
            failure="frame times are not strictly increasing over [0, duration_s]"
            if not (monotonic and spans) else None,
            affected=["frames"],
            evidence={"times_head": times[:3], "times_tail": times[-3:]},
            proposed_correction="Re-sample with sample_keyframes at the scene fps and duration.",
        )
    )

    # 7. Identity anchors present (presence only; identity itself is not
    #    verified by this prototype).
    anchors = ((scene.get("character") or {}).get("identity_anchors")) or []
    anchors_ok = bool(anchors) and all(
        isinstance(a, str) and a.strip() for a in anchors
    )
    findings.append(
        _finding(
            "identity_anchors_present",
            "character.identity_anchors is a non-empty list of strings",
            f"{len(anchors)} anchor(s)",
            anchors_ok,
            failure="identity anchors missing or empty" if not anchors_ok else None,
            affected=["character.identity_anchors"],
            evidence={"identity_anchors": anchors},
            proposed_correction="Supply identity anchor references for the character before production use.",
        )
    )

    # 8. Keyframe coverage of the full duration.
    keyframes = scene.get("keyframes") or []
    kf_times = [kf.get("t") for kf in keyframes if isinstance(kf, dict)]
    coverage_ok = (
        len(kf_times) >= 2
        and kf_times[0] == 0
        and isinstance(duration, (int, float))
        and abs(kf_times[-1] - duration) < 1e-9
    )
    findings.append(
        _finding(
            "keyframe_coverage",
            ">=2 keyframes covering t=0 through t=duration_s",
            f"{len(kf_times)} keyframe(s), first={kf_times[0] if kf_times else None}, "
            f"last={kf_times[-1] if kf_times else None}",
            coverage_ok,
            failure="keyframes do not cover the full duration" if not coverage_ok else None,
            affected=["keyframes"],
            evidence={"keyframe_times": kf_times},
            proposed_correction="Add keyframes at t=0 and t=duration_s.",
        )
    )

    return findings

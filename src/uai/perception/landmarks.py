"""Pure-stdlib evaluation of 33 MediaPipe pose landmarks (IMPLEMENTATION).

Anatomy bounds are plausibility checks on extracted points, not proof
that painted anatomy (fingers, costume, hair) is correct. Identity is
explicitly NOT established by pose: proportions are a descriptor only,
owner eye remains the identity gate.
"""
from __future__ import annotations

import math
from typing import Any

LANDMARK_NAMES = [
    "nose", "left_eye_inner", "left_eye", "left_eye_outer",
    "right_eye_inner", "right_eye", "right_eye_outer",
    "left_ear", "right_ear", "mouth_left", "mouth_right",
    "left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
    "left_wrist", "right_wrist", "left_pinky", "right_pinky",
    "left_index", "right_index", "left_thumb", "right_thumb",
    "left_hip", "right_hip", "left_knee", "right_knee",
    "left_ankle", "right_ankle", "left_heel", "right_heel",
    "left_foot_index", "right_foot_index",
]
IDX = {n: i for i, n in enumerate(LANDMARK_NAMES)}
CORE = ["left_shoulder", "right_shoulder", "left_elbow", "right_elbow",
        "left_wrist", "right_wrist", "left_hip", "right_hip",
        "left_knee", "right_knee", "left_ankle", "right_ankle"]
SEGMENTS = {
    "upper_arm_l": ("left_shoulder", "left_elbow"),
    "upper_arm_r": ("right_shoulder", "right_elbow"),
    "forearm_l": ("left_elbow", "left_wrist"),
    "forearm_r": ("right_elbow", "right_wrist"),
    "thigh_l": ("left_hip", "left_knee"),
    "thigh_r": ("right_hip", "right_knee"),
    "shin_l": ("left_knee", "left_ankle"),
    "shin_r": ("right_knee", "right_ankle"),
    "shoulder_width": ("left_shoulder", "right_shoulder"),
    "hip_width": ("left_hip", "right_hip"),
    "torso_l": ("left_shoulder", "left_hip"),
    "torso_r": ("right_shoulder", "right_hip"),
}
# Plausible image-plane ratios; outside = finding, never silent fix.
RATIO_BOUNDS = {
    "forearm_over_upper_arm_l": (0.45, 1.8),
    "forearm_over_upper_arm_r": (0.45, 1.8),
    "shin_over_thigh_l": (0.45, 1.8),
    "shin_over_thigh_r": (0.45, 1.8),
    "shoulder_over_hip_width": (0.6, 3.5),
}
SYMMETRY_PAIRS = [("upper_arm_l", "upper_arm_r"), ("forearm_l", "forearm_r"),
                  ("thigh_l", "thigh_r"), ("shin_l", "shin_r"),
                  ("torso_l", "torso_r")]
SYMMETRY_MAX_REL_DIFF = 0.65  # perspective/occlusion tolerant bound


def _dist(a: dict, b: dict) -> float:
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])


def _angle(a: dict, b: dict, c: dict) -> float:
    """Angle ABC in degrees (image plane)."""
    v1 = (a["x"] - b["x"], a["y"] - b["y"])
    v2 = (c["x"] - b["x"], c["y"] - b["y"])
    n1, n2 = math.hypot(*v1), math.hypot(*v2)
    if n1 == 0 or n2 == 0:
        return float("nan")
    cos = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))
    return math.degrees(math.acos(cos))


def proportion_descriptor(landmarks: list[dict]) -> dict[str, float]:
    """Scale-free proportion ratios (descriptor only, not identity)."""
    if len(landmarks) != 33:
        return {}
    seg = {k: _dist(landmarks[IDX[a]], landmarks[IDX[b]])
           for k, (a, b) in SEGMENTS.items()}

    def ratio(num: str, den: str) -> float:
        return seg[num] / seg[den] if seg[den] > 0 else float("nan")

    return {
        "forearm_over_upper_arm_l": ratio("forearm_l", "upper_arm_l"),
        "forearm_over_upper_arm_r": ratio("forearm_r", "upper_arm_r"),
        "shin_over_thigh_l": ratio("shin_l", "thigh_l"),
        "shin_over_thigh_r": ratio("shin_r", "thigh_r"),
        "shoulder_over_hip_width": ratio("shoulder_width", "hip_width"),
        "torso_over_shoulder_width": (
            (seg["torso_l"] + seg["torso_r"]) / 2 / seg["shoulder_width"]
            if seg["shoulder_width"] > 0 else float("nan")),
        "_segments": seg,  # type: ignore[dict-item]
    }


def evaluate_pose(landmarks: list[dict] | None) -> dict[str, Any]:
    """Structured findings; empty pose = explicit no-detection finding."""
    findings: list[dict[str, Any]] = []

    def add(req: str, ok: bool, expected: Any, observed: Any, correction: str):
        findings.append({
            "requirement": req, "status": "pass" if ok else "fail",
            "expected": expected, "observed": observed,
            "affected": ["perception"],
            "proposed_correction": None if ok else correction})

    if not landmarks:
        add("pose_detected", False, "1 pose, 33 landmarks", 0,
            "No pose: record as no-detection; do not invent landmarks.")
        return {"pose_detected": False, "landmark_count": 0,
                "findings": findings, "passed": 0, "total": 1,
                "anatomy_gate": "not_established",
                "identity_gate": "not_established_by_pose",
                "descriptor": {}}

    add("landmark_count_33", len(landmarks) == 33, 33, len(landmarks),
        "Reject payload; producer must emit all 33 landmarks.")
    if len(landmarks) != 33:
        return {"pose_detected": True, "landmark_count": len(landmarks),
                "findings": findings, "passed": 0, "total": len(findings),
                "anatomy_gate": "fail",
                "identity_gate": "not_established_by_pose", "descriptor": {}}

    vis = [float(lm.get("visibility", 0.0)) for lm in landmarks]
    core_vis = [vis[IDX[n]] for n in CORE]
    add("core_visibility_mean>=0.5", sum(core_vis) / len(core_vis) >= 0.5,
        ">=0.5", round(sum(core_vis) / len(core_vis), 4),
        "Low-visibility core joints: anatomy reading is unreliable.")
    in_frame = sum(1 for lm in landmarks
                   if 0.0 <= lm["x"] <= 1.0 and 0.0 <= lm["y"] <= 1.0)
    add("landmarks_in_frame>=30/33", in_frame >= 30, ">=30", in_frame,
        "Out-of-frame landmarks indicate crop/occlusion, bound the reading.")
    wrists = [n for n in ("left_wrist", "right_wrist")
              if vis[IDX[n]] >= 0.3]
    add("exactly_two_wrists_visible", len(wrists) == 2, 2, len(wrists),
        "Wrist visibility <0.3: hand presence not established by pose; "
        "finger anatomy still needs the hand gate / owner eye.")

    desc = proportion_descriptor(landmarks)
    seg = desc.pop("_segments")  # type: ignore[arg-type]
    for name, (lo, hi) in RATIO_BOUNDS.items():
        val = desc[name]
        add(f"ratio_{name}_in_[{lo},{hi}]", lo <= val <= hi,
            [lo, hi], round(val, 4) if val == val else None,
            "Implausible segment ratio: extraction or anatomy suspect.")
    for left, right in SYMMETRY_PAIRS:
        a, b = seg[left], seg[right]
        rel = abs(a - b) / max(a, b) if max(a, b) > 0 else 1.0
        add(f"symmetry_{left}_vs_{right}<={SYMMETRY_MAX_REL_DIFF}",
            rel <= SYMMETRY_MAX_REL_DIFF, f"<={SYMMETRY_MAX_REL_DIFF}",
            round(rel, 4),
            "Large L/R segment asymmetry: perspective, occlusion, or "
            "anatomy/extraction error; bound, do not average away.")
    angles = {
        "elbow_l": _angle(landmarks[IDX["left_shoulder"]],
                          landmarks[IDX["left_elbow"]],
                          landmarks[IDX["left_wrist"]]),
        "elbow_r": _angle(landmarks[IDX["right_shoulder"]],
                          landmarks[IDX["right_elbow"]],
                          landmarks[IDX["right_wrist"]]),
        "knee_l": _angle(landmarks[IDX["left_hip"]],
                         landmarks[IDX["left_knee"]],
                         landmarks[IDX["left_ankle"]]),
        "knee_r": _angle(landmarks[IDX["right_hip"]],
                         landmarks[IDX["right_knee"]],
                         landmarks[IDX["right_ankle"]]),
    }
    for name, val in angles.items():
        add(f"joint_angle_{name}_in_[5,180]",
            val == val and 5.0 <= val <= 180.0, "[5,180]",
            round(val, 2) if val == val else None,
            "Degenerate joint angle: extraction collapse suspect.")

    passed = sum(1 for f in findings if f["status"] == "pass")
    return {
        "pose_detected": True, "landmark_count": 33, "findings": findings,
        "passed": passed, "total": len(findings),
        "anatomy_gate": "pass_bounded" if passed == len(findings) else "fail",
        # Pose proportions never prove same-girl identity/likeness.
        "identity_gate": "not_established_by_pose",
        "descriptor": {k: round(v, 4) for k, v in desc.items()},
        "joint_angles_deg": {k: round(v, 2) for k, v in angles.items()},
        "core_visibility_mean": round(sum(core_vis) / len(core_vis), 4),
        "core_visibility_min": round(min(core_vis), 4),
    }

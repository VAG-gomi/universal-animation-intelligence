"""Stage 3.1 Anatomy construction + hand gate (IMPLEMENTATION, deterministic).

Countable representation only: skeleton proportions in head-units, two hands,
five fingers/hand, phalanx segment lengths, curl limits, thumb opposition,
finger separation (merged-finger detection), costume constancy. This does NOT
verify painted anatomy in an image; it gates the structured pose that a
renderer/artist must realise. Hidden hands never count as correct.
Evidence: IMPLEMENTATION; gate behaviour EXPERIMENTAL EVIDENCE via tests.
"""
from __future__ import annotations
import math
from typing import Any
from ..planner import BONES, JOINT_LIMITS, forward_kinematics

FINGERS = ("thumb", "index", "middle", "ring", "little")
# phalanx lengths (arbitrary units, hand length ~0.19 vs face/head 0.25 bone)
PHALANX = {"thumb": (0.045, 0.035), "index": (0.040, 0.028, 0.022),
           "middle": (0.045, 0.032, 0.024), "ring": (0.042, 0.030, 0.022),
           "little": (0.032, 0.022, 0.018)}
CURL_LIMITS = (0.0, 110.0)          # degrees per phalanx joint, flexion only
MIN_FINGER_SEPARATION = 0.012       # fingertip distance; below = merged
HAND_PRESETS: dict[str, dict[str, float]] = {  # mean curl deg per finger
    "open_palm": {"thumb":5.0,"index":2.0,"middle":5.0,"ring":9.0,"little":14.0},
    "offering": {"thumb": 20.0, "index": 15.0, "middle": 15.0, "ring": 20.0, "little": 25.0},
    "fist": {"thumb": 55.0, "index": 95.0, "middle": 100.0, "ring": 100.0, "little": 95.0},
    "clutch": {"thumb": 45.0, "index": 70.0, "middle": 75.0, "ring": 72.0, "little": 52.0},
    "hem_pinch": {"thumb": 50.0, "index": 55.0, "middle": 80.0, "ring": 82.0, "little": 60.0},
    "hair_tuck": {"thumb": 30.0, "index": 35.0, "middle": 45.0, "ring": 55.0, "little": 60.0},
}
# Construction sheet: view -> horizontal scale of widths (volume, not sticker).
VIEWS = {"front": 1.0, "three_quarter": 0.82, "side": 0.45, "back": 1.0,
         "three_quarter_back": 0.82}
PROPORTIONS = {"head_unit": 0.25, "shoulder_width": 0.40, "hip_width": 0.24,
               "upper_arm": 0.28, "forearm": 0.26, "hand_length": 0.19,
               "torso": 0.60, "leg": 0.80}  # legs non-canon bound (avatar crop)
COSTUME = {"cardigan_buttons": 3, "cardigan_pockets": 2, "ribbed_cuffs": 2}

def hand_pose(preset: str, side: str = "r", visible: bool = True) -> dict[str, Any]:
    if preset not in HAND_PRESETS: raise ValueError(f"unknown hand preset {preset!r}")
    if side not in ("l", "r"): raise ValueError("side must be 'l' or 'r'")
    sign = 1.0 if side == "r" else -1.0
    fingers = {}
    for i, name in enumerate(FINGERS):
        curl = HAND_PRESETS[preset][name]
        base_x = sign * (i - 2) * 0.030
        # FK chain: direction rotates by curl each phalanx (flexion inward)
        x, y, ang, joints = base_x, 0.0, 90.0 + sign*(i-2)*14.0, [[base_x, 0.0]]  # finger fan
        for seg in PHALANX[name]:
            ang -= sign * curl * 0.55  # flexion mirrors per hand
            x += seg * math.cos(math.radians(ang)); y += seg * math.sin(math.radians(ang))
            joints.append([x, y])
        fingers[name] = {"curl_deg": curl, "joints": joints,
                         "segment_lengths": list(PHALANX[name])}
    return {"side": side, "preset": preset, "visible": visible, "fingers": fingers,
            "thumb_opposition": sign}  # thumb on opposite side per hand

def construction_sheet() -> dict[str, Any]:
    return {"views": {v: {"width_scale": s,
                          "shoulder_width": PROPORTIONS["shoulder_width"] * s,
                          "hip_width": PROPORTIONS["hip_width"] * s}
                      for v, s in VIEWS.items()},
            "proportions_head_units": {k: v / PROPORTIONS["head_unit"]
                                       for k, v in PROPORTIONS.items()},
            "costume_constancy": dict(COSTUME),
            "non_canon": ["legs", "loafers"],  # invented in model sheet; not promoted
            "hand_presets": sorted(HAND_PRESETS)}

def validate_anatomy(angles: dict[str, float] | None = None,
                     hands: list[dict[str, Any]] | None = None,
                     costume: dict[str, int] | None = None) -> dict[str, Any]:
    """Countable gate. Returns errors list; expression unlocked iff zero."""
    errors: list[str] = []
    angles = angles or {}
    for j, deg in angles.items():
        if j not in JOINT_LIMITS: errors.append(f"unknown joint {j}")
        elif not JOINT_LIMITS[j][0] <= deg <= JOINT_LIMITS[j][1]:
            errors.append(f"joint {j}={deg} outside {JOINT_LIMITS[j]}")
    try: pos = forward_kinematics(angles)
    except ValueError as e: errors.append(str(e)); pos = {}
    for p, c, length, _ in BONES:
        if p in pos and c in pos:
            d = math.dist(pos[p], pos[c])
            if abs(d - length) > 1e-6: errors.append(f"bone {p}->{c} length {d:.4f}!={length}")
    hands = hands if hands is not None else [hand_pose("clutch", "l"), hand_pose("hair_tuck", "r")]
    if len(hands) != 2: errors.append(f"exactly 2 hands required, got {len(hands)}")
    if sorted(h.get("side") for h in hands) != ["l", "r"]:
        errors.append("hands must be one left and one right")
    for h in hands:
        if not h.get("visible"): errors.append(f"hand {h.get('side')} hidden: does not count"); continue
        fingers = h.get("fingers") or {}
        if sorted(fingers) != sorted(FINGERS):
            errors.append(f"hand {h['side']} fingers {sorted(fingers)} != 5 named fingers"); continue
        tips = []
        for name in FINGERS:
            f = fingers[name]
            if not CURL_LIMITS[0] <= f["curl_deg"] <= CURL_LIMITS[1]:
                errors.append(f"{h['side']}.{name} curl {f['curl_deg']} outside {CURL_LIMITS}")
            joints = f["joints"]
            if len(joints) != len(PHALANX[name]) + 1:
                errors.append(f"{h['side']}.{name} phalanx count wrong"); continue
            for k, seg in enumerate(PHALANX[name]):
                d = math.dist(joints[k], joints[k + 1])
                if abs(d - seg) > 1e-6:
                    errors.append(f"{h['side']}.{name} segment {k} elongated {d:.4f}!={seg}")
            tips.append(joints[-1])
        for a in range(len(tips)):
            for b in range(a + 1, len(tips)):
                if math.dist(tips[a], tips[b]) < MIN_FINGER_SEPARATION:
                    errors.append(f"hand {h['side']} merged fingers {FINGERS[a]}/{FINGERS[b]}")
        expected_sign = 1.0 if h["side"] == "r" else -1.0
        if h.get("thumb_opposition") != expected_sign:
            errors.append(f"hand {h['side']} thumb opposition wrong side")
    costume = costume or dict(COSTUME)
    for k, v in COSTUME.items():
        if costume.get(k) != v: errors.append(f"costume drift {k}={costume.get(k)}!={v}")
    return {"errors": errors, "error_count": len(errors),
            "anatomy_gate": "pass" if not errors else "fail",
            "expression_unlocked": not errors,
            "evidence_class": "IMPLEMENTATION",
            "bound": "structured pose gate; painted-image anatomy not verified"}

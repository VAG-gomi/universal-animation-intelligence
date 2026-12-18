"""Race-5C: identity descriptor vs decoys + painted-anatomy hand gate.

Protocol docs/RACE5_PROTOCOL_C.md sha256
3548a40482afd2cbf861db0370a250ab7177cd2c2b55d820b179c54666d5171f
pre-registered before scoring; no tuning after.

Descriptor = palette (0.5) + edge orientation (0.3) + pose proportions
(0.2), zero learned parameters. Separation on this set is NOT identity
proof; likeness remains UNKNOWN, owner eye is the identity gate. No
face-recognition/biometric identification is performed.

Hand gate applies stage-3 anatomy proportions (PHALANX/CURL_LIMITS) to
imported MediaPipe hand landmarks. Undetected hands never count as
correct. A pass is bounded plausibility of extracted landmarks, not
proof painted fingers are correct (landmarker always emits 21 points,
so e.g. a 6-finger painting could still fit).
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

from ..perception.landmarks import proportion_descriptor
from ..stage3.anatomy import PHALANX

HOME = Path.home()
ROOT = HOME / "workspace/uai"
WEIGHTS = {"palette": 0.5, "edge": 0.3, "pose": 0.2}
DECOY_AVATARS = [HOME / f"workspace/avatars/"
                 f"avatar-options-1797024823620611362-0-{i}.webp"
                 for i in (1, 2, 3, 4)]

# ---------------------------------------------------------------- descriptor

def palette_hist(img: Image.Image) -> np.ndarray:
    hsv = np.asarray(img.convert("RGB").resize((128, 128)).convert("HSV"),
                     dtype=np.float64)
    h = np.minimum((hsv[..., 0] / 256.0 * 12).astype(int), 11)
    s = np.minimum((hsv[..., 1] / 256.0 * 4).astype(int), 3)
    hist = np.bincount((h * 4 + s).ravel(), minlength=48).astype(np.float64)
    return hist / hist.sum()


def edge_hist(img: Image.Image) -> np.ndarray:
    g = np.asarray(img.convert("L").resize((128, 128)), dtype=np.float64)
    p = np.pad(g, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]
          - p[:-2, :-2] - 2 * p[1:-1, :-2] - p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]
          - p[:-2, :-2] - 2 * p[:-2, 1:-1] - p[:-2, 2:])
    mag = np.hypot(gx, gy)
    ang = np.mod(np.arctan2(gy, gx), math.pi)  # unsigned orientation
    bins = np.minimum((ang / math.pi * 9).astype(int), 8)
    hist = np.bincount(bins.ravel(), weights=mag.ravel(),
                       minlength=9).astype(np.float64)
    total = hist.sum()
    return hist / total if total > 0 else hist


def descriptor(img: Image.Image,
               pose_landmarks: list[dict] | None = None) -> dict[str, Any]:
    pose = None
    if pose_landmarks:
        desc = proportion_descriptor(pose_landmarks)
        desc.pop("_segments", None)
        pose = {k: v for k, v in desc.items()
                if isinstance(v, float) and math.isfinite(v) and v > 0}
        pose = pose or None
    return {"palette": palette_hist(img), "edge": edge_hist(img),
            "pose_ratios": pose}


def descriptor_distance(a: dict, b: dict) -> dict[str, Any]:
    comps: dict[str, float | None] = {
        "palette": float(0.5 * np.abs(a["palette"] - b["palette"]).sum()),
        "edge": float(0.5 * np.abs(a["edge"] - b["edge"]).sum()),
        "pose": None,
    }
    if a["pose_ratios"] and b["pose_ratios"]:
        keys = sorted(set(a["pose_ratios"]) & set(b["pose_ratios"]))
        if keys:
            comps["pose"] = float(min(1.0, np.mean(
                [abs(math.log(a["pose_ratios"][k] / b["pose_ratios"][k]))
                 for k in keys])))
    avail = {k: v for k, v in comps.items() if v is not None}
    wsum = sum(WEIGHTS[k] for k in avail)
    combined = sum(WEIGHTS[k] * v for k, v in avail.items()) / wsum
    return {"combined": round(float(combined), 6),
            "components": {k: (round(v, 6) if v is not None else None)
                           for k, v in comps.items()},
            "missing_components": [k for k, v in comps.items() if v is None]}


def auroc(genuine: list[float], decoy: list[float]) -> float | None:
    """P(genuine distance < decoy distance), ties 0.5. Lower = genuine."""
    if not genuine or not decoy:
        return None
    score = sum(1.0 if g < d else 0.5 if g == d else 0.0
                for g in genuine for d in decoy)
    return score / (len(genuine) * len(decoy))


# ---------------------------------------------------------------- transforms

def _hue_shift(img: Image.Image, degrees: float) -> Image.Image:
    hsv = np.asarray(img.convert("RGB").convert("HSV")).astype(np.int32)
    hsv[..., 0] = (hsv[..., 0] + round(degrees / 360.0 * 256)) % 256
    return Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")


def anchor_breaking(img: Image.Image) -> dict[str, Image.Image]:
    rgb = img.convert("RGB")
    arr = np.asarray(rgb)
    return {
        "decoy_hue90": _hue_shift(rgb, 90),
        "decoy_hue180": _hue_shift(rgb, 180),
        "decoy_grayscale": rgb.convert("L").convert("RGB"),
        "decoy_swap_rb": Image.fromarray(arr[..., ::-1].copy()),
        "decoy_invert": Image.fromarray(255 - arr),
    }


def invariance_controls(img: Image.Image) -> dict[str, Image.Image]:
    rgb = img.convert("RGB")
    return {
        "inv_flip": rgb.transpose(Image.FLIP_LEFT_RIGHT),
        "inv_brightness110": ImageEnhance.Brightness(rgb).enhance(1.10),
        "inv_blur1": rgb.filter(ImageFilter.GaussianBlur(1.0)),
    }


def negative_controls() -> dict[str, Image.Image]:
    rng = np.random.default_rng(0)
    noise = rng.integers(0, 256, (480, 480, 3), dtype=np.uint8)
    return {"control_blank": Image.new("RGB", (480, 480), (128, 128, 128)),
            "control_noise": Image.fromarray(noise)}


# ---------------------------------------------------------------- hand gate

# MediaPipe chains; phalanx segments exclude wrist->MCP (palm).
CHAINS = {"thumb": [1, 2, 3, 4], "index": [5, 6, 7, 8],
          "middle": [9, 10, 11, 12], "ring": [13, 14, 15, 16],
          "little": [17, 18, 19, 20]}
PHALANX_SEGMENTS = {"thumb": [(2, 3), (3, 4)],
                    **{f: [(c[0], c[1]), (c[1], c[2]), (c[2], c[3])]
                       for f, c in CHAINS.items() if f != "thumb"}}
TIPS = [4, 8, 12, 16, 20]


def _p(lm: dict) -> np.ndarray:
    return np.array([lm["x"], lm["y"], lm.get("z", 0.0)], dtype=float)


def evaluate_hand(hand: dict) -> dict[str, Any]:
    """Per-hand criteria a-g of protocol C section 3."""
    lm, world = hand.get("landmarks") or [], hand.get("world") or []
    failed: list[str] = []
    detail: dict[str, Any] = {"handedness": hand.get("handedness")}
    if len(lm) != 21 or len(world) != 21:
        return {"verdict": "fail", "failed": ["a_landmark_count_21"],
                "detail": {"image_landmarks": len(lm),
                           "world_landmarks": len(world), **detail}}
    in_frame = sum(-0.02 <= p["x"] <= 1.02 and -0.02 <= p["y"] <= 1.02
                   for p in lm)
    detail["in_frame"] = f"{in_frame}/21"
    if in_frame < 19:
        failed.append("b_in_frame>=19/21")
    w = [_p(p) for p in world]
    palm = float(np.linalg.norm(w[9] - w[0]))
    detail["palm_world"] = round(palm, 6)
    if palm <= 0:
        failed.append("c_positive_segment_lengths")
    finger_ratio, worst_frac_factor, min_angle = {}, 1.0, 180.0
    for finger, segs in PHALANX_SEGMENTS.items():
        lengths = [float(np.linalg.norm(w[b] - w[a])) for a, b in segs]
        if any(v <= 0 for v in lengths):
            failed.append("c_positive_segment_lengths")
            continue
        total = sum(lengths)
        finger_ratio[finger] = round(total / palm, 4) if palm > 0 else None
        expected = PHALANX[finger]
        exp_total = sum(expected)
        for length, exp in zip(lengths, expected):
            factor = (length / total) / (exp / exp_total)
            worst_frac_factor = max(worst_frac_factor, factor, 1.0 / factor)
        chain = CHAINS[finger]
        joints = chain[1:-1] if finger != "thumb" else [3]
        for j in joints:  # interior angle at PIP/DIP (thumb IP), world
            v1, v2 = w[j - 1] - w[j], w[j + 1] - w[j]
            n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
            if n1 == 0 or n2 == 0:
                min_angle = 0.0
                continue
            cos = float(np.clip(v1 @ v2 / (n1 * n2), -1, 1))
            min_angle = min(min_angle, math.degrees(math.acos(cos)))
    detail["finger_over_palm"] = finger_ratio
    detail["worst_phalanx_fraction_factor"] = round(worst_frac_factor, 4)
    detail["min_interior_angle_deg"] = round(min_angle, 2)
    if worst_frac_factor > 2.0:
        failed.append("d_phalanx_fraction_factor<=2.0")
    for finger, ratio in finger_ratio.items():
        lo, hi = (0.3, 1.2) if finger == "thumb" else (0.4, 1.8)
        if ratio is None or not lo <= ratio <= hi:
            failed.append(f"e_{finger}_over_palm_in_[{lo},{hi}]")
    if min_angle < 60.0:
        failed.append("f_interior_angles_in_[60,180]")
    img_palm = float(np.linalg.norm(_p(lm[9])[:2] - _p(lm[0])[:2]))
    tip_sep = min(float(np.linalg.norm(_p(lm[a])[:2] - _p(lm[b])[:2]))
                  for i, a in enumerate(TIPS) for b in TIPS[i + 1:])
    detail["min_tip_separation_over_palm"] = (
        round(tip_sep / img_palm, 4) if img_palm > 0 else None)
    if img_palm <= 0 or tip_sep / img_palm < 0.03:
        failed.append("g_tip_separation_over_palm>=0.03")
    failed = sorted(set(failed))
    return {"verdict": "pass_bounded" if not failed else "fail",
            "failed": failed, "detail": detail}


def evaluate_hands(hands: list[dict] | None) -> dict[str, Any]:
    """Image-level verdict: 2 opposite hands passing = pass_bounded;
    any failing/duplicate hand = fail; <2 detected = not_established."""
    hands = hands or []
    per_hand = [evaluate_hand(h) for h in hands]
    sides = [h.get("handedness") for h in hands]
    if any(h["verdict"] == "fail" for h in per_hand):
        verdict = "fail"
    elif len(hands) == 2 and len(set(sides)) == 1 and sides[0] is not None:
        verdict = "fail"  # duplicate same-side detection
        per_hand.append({"verdict": "fail",
                         "failed": ["duplicate_same_handedness"],
                         "detail": {"handedness": sides}})
    elif len(hands) == 2:
        verdict = "pass_bounded"
    else:
        verdict = "not_established"
    return {"verdict": verdict, "hands_detected": len(hands),
            "expected_hands": 2, "per_hand": per_hand,
            "bound": "bounded plausibility of extracted landmarks; "
                     "painted finger count not directly verified "
                     "(landmarker always emits 21 points/hand)"}


def make_synthetic_hand(handedness: str = "Right") -> dict:
    """21-landmark hand built from PHALANX proportions (test fixture)."""
    world = [None] * 21
    world[0] = (0.0, 0.0, 0.0)  # wrist; palm wrist->middle MCP = 0.10
    mcp_x = {"index": -0.030, "middle": -0.010, "ring": 0.010,
             "little": 0.028}
    for finger, chain in CHAINS.items():
        if finger == "thumb":
            pts = [(-0.035, 0.030, 0.0)]
            x, y = -0.045, 0.055
            pts.append((x, y, 0.0))
            for seg in PHALANX["thumb"]:
                x -= seg * 0.6
                y += seg * 0.8
                pts.append((x, y, 0.0))
        else:
            x = mcp_x[finger]
            pts = [(x, 0.10, 0.0)]
            y = 0.10
            for seg in PHALANX[finger]:
                y += seg
                x += (mcp_x[finger]) * 0.15  # slight fan
                pts.append((x, y, 0.0))
        for idx, pt in zip(chain, pts):
            world[idx] = pt
    scale, ox, oy = 2.5, 0.5, 0.85
    landmarks = [{"x": ox + p[0] * scale, "y": oy - p[1] * scale, "z": 0.0}
                 for p in world]
    return {"landmarks": landmarks,
            "world": [{"x": p[0], "y": p[1], "z": p[2]} for p in world],
            "handedness": handedness}


# ---------------------------------------------------------------- runner

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def detect_hands(image_path: Path, model_path: Path) -> list[dict]:
    import mediapipe as mp
    from mediapipe.tasks import python as mp_python
    from mediapipe.tasks.python import vision
    array = np.asarray(Image.open(image_path).convert("RGB"))
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=array)
    options = vision.HandLandmarkerOptions(
        base_options=mp_python.BaseOptions(model_asset_path=str(model_path)),
        num_hands=2)
    with vision.HandLandmarker.create_from_options(options) as landmarker:
        result = landmarker.detect(image)
    hands = []
    for i, hand in enumerate(result.hand_landmarks or []):
        world = (result.hand_world_landmarks or [[]] * 99)[i]
        handed = (result.handedness or [[]] * 99)[i]
        hands.append({
            "landmarks": [{"x": l.x, "y": l.y, "z": l.z} for l in hand],
            "world": [{"x": l.x, "y": l.y, "z": l.z} for l in world],
            "handedness": handed[0].category_name if handed else None,
            "handedness_score": (round(handed[0].score, 4)
                                 if handed else None)})
    return hands


def main() -> None:
    from ..perception.run_experiment import DEFAULT_IMAGES
    from ..perception.runner import MODEL_REL, detect_pose

    out_dir = ROOT / "examples/race5"
    gen_dir = out_dir / "generated"
    gen_dir.mkdir(parents=True, exist_ok=True)
    pose_model = ROOT / MODEL_REL
    hand_model = ROOT / "data/external/mediapipe/hand_landmarker.task"

    def entry(name: str, path: Path, kind: str,
              with_hands: bool) -> dict[str, Any]:
        e: dict[str, Any] = {"name": name, "kind": kind, "path": str(path)}
        if not path.exists():
            e["error"] = "missing file, excluded (no substitute)"
            return e
        e["sha256"] = _sha(path)
        e["file_bytes"] = path.stat().st_size
        pose = detect_pose(path, pose_model)
        e["pose_detected"] = pose["landmarks"] is not None
        e["_descriptor"] = descriptor(Image.open(path), pose["landmarks"])
        if with_hands:
            e["hand_gate"] = evaluate_hands(detect_hands(path, hand_model))
        print(name, kind, "pose" if e["pose_detected"] else "NO POSE",
              e.get("hand_gate", {}).get("verdict", ""))
        return e

    entries = [entry(name, path, "genuine", True)
               for name, path in DEFAULT_IMAGES]
    ref = next(e for e in entries if e["name"] == "owner_reference")
    ref_img = Image.open(Path(ref["path"]))

    generated: dict[str, Image.Image] = {}
    generated.update(anchor_breaking(ref_img))
    generated.update(invariance_controls(ref_img))
    generated.update(negative_controls())
    for name, img in generated.items():
        path = gen_dir / f"{name}.png"
        img.convert("RGB").save(path)
        kind = ("decoy_anchor_breaking" if name.startswith("decoy_")
                else "invariance" if name.startswith("inv_") else "control")
        entries.append(entry(name, path, kind,
                             with_hands=name.startswith("control_")))
    for i, path in enumerate(DECOY_AVATARS, 1):
        entries.append(entry(f"decoy_avatar_option_{i}", path,
                             "decoy_other_avatar", True))

    ref_descriptor = ref["_descriptor"]
    for e in entries:
        if "_descriptor" in e:
            e["distance_to_reference"] = descriptor_distance(
                ref_descriptor, e.pop("_descriptor"))
    by_kind: dict[str, list[float]] = {}
    for e in entries:
        if "distance_to_reference" in e and e["name"] != "owner_reference":
            by_kind.setdefault(e["kind"], []).append(
                e["distance_to_reference"]["combined"])
    genuine = by_kind.get("genuine", [])
    decoy_other = by_kind.get("decoy_other_avatar", [])
    decoy_anchor = by_kind.get("decoy_anchor_breaking", [])
    decoys = decoy_other + decoy_anchor
    margin = (min(decoys) - max(genuine)) if genuine and decoys else None
    hand_entries = [e for e in entries if "hand_gate" in e]
    genuine_hands = [e for e in hand_entries if e["kind"] == "genuine"]
    summary = {
        "genuine_queries": len(genuine),
        "decoys_other_avatar": len(decoy_other),
        "decoys_anchor_breaking": len(decoy_anchor),
        "genuine_distance_min_max": [min(genuine), max(genuine)]
        if genuine else None,
        "decoy_distance_min_max": [min(decoys), max(decoys)]
        if decoys else None,
        "invariance_distance_min_max":
            [min(by_kind["invariance"]), max(by_kind["invariance"])]
            if by_kind.get("invariance") else None,
        "control_distances": by_kind.get("control", []),
        "auroc_genuine_vs_all_decoys": auroc(genuine, decoys),
        "auroc_genuine_vs_other_avatar": auroc(genuine, decoy_other),
        "auroc_genuine_vs_anchor_breaking": auroc(genuine, decoy_anchor),
        "margin_min_decoy_minus_max_genuine": margin,
        "descriptor_verdict": (
            "descriptor_separates_on_this_set" if margin is not None
            and margin > 0 else
            "descriptor_does_not_separate_on_this_set"),
        "likeness": "UNKNOWN (owner eye remains identity gate; "
                    "separation/non-separation is not identity proof)",
        "hand_gate_genuine": {
            v: sum(e["hand_gate"]["verdict"] == v for e in genuine_hands)
            for v in ("pass_bounded", "fail", "not_established")},
        "hands_detected_genuine_total": sum(
            e["hand_gate"]["hands_detected"] for e in genuine_hands),
        "hand_gate_controls": {
            e["name"]: e["hand_gate"]["verdict"] for e in hand_entries
            if e["kind"] == "control"},
    }
    payload = {
        "evidence_class": "EXPERIMENTAL EVIDENCE (these images/decoys only)",
        "protocol": {"file": "docs/RACE5_PROTOCOL_C.md",
                     "sha256": _sha(ROOT / "docs/RACE5_PROTOCOL_C.md"),
                     "pre_registered_before_scoring": True,
                     "tuning_after_scoring": False},
        "models": {p.name: {"bytes": p.stat().st_size, "sha256": _sha(p),
                            "licence": "Apache-2.0 (MediaPipe framework + "
                                       "Google model card)",
                            "trainable_by_uai": 0,
                            "imported_parameters": "not_claimed"}
                   for p in (pose_model, hand_model)},
        "descriptor": {"weights": WEIGHTS, "learned_parameters": 0,
                       "face_geometry": "excluded (2/8 detection prior "
                                        "round); not run here"},
        "reference": "owner_reference",
        "images": entries,
        "summary": summary,
        "bounds": [
            "Likeness UNKNOWN: descriptor separation on 7 genuine vs 9 "
            "in-family decoys is not same-girl identity proof; owner "
            "eye (6/6 bar, unmet) remains the gate.",
            "Other-avatar decoy identity UNKNOWN (not the selected "
            "avatar by construction; nothing more asserted).",
            "Anchor-breaking decoys share reference structure; they "
            "test colour-anchor sensitivity only.",
            "Palette/edge descriptors are background- and crop-"
            "sensitive; pose proportions are descriptor only.",
            "Hand gate: landmarker always emits 21 points/hand, so "
            "painted finger count is not directly verified (a "
            "6-finger painting could fit); undetected != correct.",
            "No ground-truth landmarks: landmark accuracy UNKNOWN; "
            "anime domain shift vs human training data unmeasured.",
            "Imported Google models, not UAI-trained; no general/pro/"
            "likeness claim.",
        ],
    }
    out_file = out_dir / "identity_hand.json"
    out_file.write_text(json.dumps(payload, indent=2) + "\n")
    print("wrote", out_file)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

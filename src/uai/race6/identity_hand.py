"""Race-6 Part B: identity descriptor v2 + hand-gate ground truth.

Protocol docs/RACE6_PROTOCOL.md sha256
56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c
pre-registered before scoring; no tuning after seeing distances.

Descriptor v2 (features fixed by protocol; normalisations fixed here
before scoring, equal weights, distance = mean of available
per-feature normalised distances):
 1. masked_palette: race-5 48-bin HSV hist over foreground mask only;
    distance 0.5*L1.
 2. spatial_colour_moments: per RGB channel, intensity-weighted
    centroid (x,y) and spread (std x,y) over mask, coords in [0,1]
    (12 values); distance mean |diff|.
 3. edge_orientation_mask: race-5 9-bin Sobel orientation hist with
    magnitude zeroed outside mask; distance 0.5*L1.
 4. mask_shape: [area fraction, bbox aspect w/(w+h),
    clip(4*eta20,0,1), clip(4*eta02,0,1), clip(0.5+2*eta11,0,1)]
    (eta = normalised central moments of mask); distance mean |diff|.
 5. pose_proportions: race-5 proportion ratios when pose detected;
    distance min(1, mean |log ratio|). Missing pose -> component
    dropped, mean over remaining (equal weights renormalised).
Foreground mask: image resized 128x128; background colour = median of
the four 8x8 corner patches; foreground where RGB Euclidean distance
from background colour > 0.15 * 255*sqrt(3). Empty mask -> all-ones
fallback (flagged), so blank controls still get a descriptor.
Zero learned parameters. Separation on this set is NOT identity proof;
likeness UNKNOWN, owner eye is the identity gate. No face
recognition / biometric identification.

Hand gate GT: synthetic hands with KNOWN landmarks (race-5
make_synthetic_hand, stage-3 PHALANX proportions). Race-6 gate =
race-5 evaluate_hand criteria a-g PLUS a chirality check the race-5
gate lacks: signed cross z of (index-MCP-wrist) x (little-MCP-wrist)
in world coords must be <0 for a Right hand, >0 for Left, under the
synthetic convention (y up, palm facing viewer, z=0 plane). Bound:
2D/planar chirality cannot distinguish palm-vs-back of a real hand;
the check is validated on synthetic GT only and is not asserted for
painted/MediaPipe hands. Finger-count claim only from landmark
geometry, not image. Rendered synthetic hand images -> MediaPipe
detection rate; landmark accuracy UNKNOWN if undetected (and not
claimed if detected: rendered skeleton points are not MediaPipe's
anatomical landmarks).
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from ..perception.landmarks import proportion_descriptor
from ..race5.identity_hand import (
    DECOY_AVATARS, anchor_breaking, auroc, detect_hands, evaluate_hand,
    evaluate_hands, invariance_controls, make_synthetic_hand,
    negative_controls)

HOME = Path.home()
ROOT = HOME / "workspace/uai"
MASK_THRESHOLD = 0.15  # fixed before scoring
FEATURES = ("masked_palette", "spatial_colour_moments",
            "edge_orientation_mask", "mask_shape", "pose_proportions")

# ---------------------------------------------------------------- descriptor

def foreground_mask(img: Image.Image) -> tuple[np.ndarray, bool]:
    """Return (128x128 bool mask, fallback_used)."""
    rgb = np.asarray(img.convert("RGB").resize((128, 128)),
                     dtype=np.float64)
    corners = np.concatenate([
        rgb[:8, :8].reshape(-1, 3), rgb[:8, -8:].reshape(-1, 3),
        rgb[-8:, :8].reshape(-1, 3), rgb[-8:, -8:].reshape(-1, 3)])
    bg = np.median(corners, axis=0)
    dist = np.linalg.norm(rgb - bg, axis=2) / (255.0 * math.sqrt(3.0))
    mask = dist > MASK_THRESHOLD
    if not mask.any():
        return np.ones_like(mask), True
    return mask, False


def masked_palette_hist(img: Image.Image, mask: np.ndarray) -> np.ndarray:
    hsv = np.asarray(img.convert("RGB").resize((128, 128)).convert("HSV"),
                     dtype=np.float64)
    h = np.minimum((hsv[..., 0] / 256.0 * 12).astype(int), 11)
    s = np.minimum((hsv[..., 1] / 256.0 * 4).astype(int), 3)
    hist = np.bincount((h * 4 + s)[mask].ravel(),
                       minlength=48).astype(np.float64)
    return hist / hist.sum()


def spatial_colour_moments(img: Image.Image,
                           mask: np.ndarray) -> np.ndarray:
    rgb = np.asarray(img.convert("RGB").resize((128, 128)),
                     dtype=np.float64) / 255.0
    ys, xs = np.mgrid[0:128, 0:128]
    x = (xs / 127.0)[mask]
    y = (ys / 127.0)[mask]
    out = []
    for c in range(3):
        w = rgb[..., c][mask]
        total = w.sum()
        if total <= 0:
            out += [0.5, 0.5, 0.0, 0.0]
            continue
        cx, cy = float((w * x).sum() / total), float((w * y).sum() / total)
        sx = float(np.sqrt((w * (x - cx) ** 2).sum() / total))
        sy = float(np.sqrt((w * (y - cy) ** 2).sum() / total))
        out += [cx, cy, sx, sy]
    return np.array(out)


def edge_orientation_mask(img: Image.Image,
                          mask: np.ndarray) -> np.ndarray:
    g = np.asarray(img.convert("L").resize((128, 128)), dtype=np.float64)
    p = np.pad(g, 1, mode="edge")
    gx = (p[:-2, 2:] + 2 * p[1:-1, 2:] + p[2:, 2:]
          - p[:-2, :-2] - 2 * p[1:-1, :-2] - p[2:, :-2])
    gy = (p[2:, :-2] + 2 * p[2:, 1:-1] + p[2:, 2:]
          - p[:-2, :-2] - 2 * p[:-2, 1:-1] - p[:-2, 2:])
    mag = np.hypot(gx, gy) * mask
    ang = np.mod(np.arctan2(gy, gx), math.pi)
    bins = np.minimum((ang / math.pi * 9).astype(int), 8)
    hist = np.bincount(bins.ravel(), weights=mag.ravel(),
                       minlength=9).astype(np.float64)
    total = hist.sum()
    return hist / total if total > 0 else hist


def mask_shape(mask: np.ndarray) -> np.ndarray:
    ys, xs = np.nonzero(mask)
    area = float(mask.mean())
    h = float(ys.max() - ys.min() + 1)
    w = float(xs.max() - xs.min() + 1)
    x = xs / 127.0
    y = ys / 127.0
    dx, dy = x - x.mean(), y - y.mean()
    # normalised central moments eta_pq = mu_pq / mu00^((p+q)/2+1),
    # with mu over unit-spaced coords scaled to [0,1]: use means.
    eta20 = float((dx ** 2).mean())
    eta02 = float((dy ** 2).mean())
    eta11 = float((dx * dy).mean())
    return np.array([area, w / (w + h),
                     min(1.0, max(0.0, 4.0 * eta20)),
                     min(1.0, max(0.0, 4.0 * eta02)),
                     min(1.0, max(0.0, 0.5 + 2.0 * eta11))])


def descriptor_v2(img: Image.Image,
                  pose_landmarks: list[dict] | None = None) -> dict:
    mask, fallback = foreground_mask(img)
    pose = None
    if pose_landmarks:
        desc = proportion_descriptor(pose_landmarks)
        desc.pop("_segments", None)
        pose = {k: v for k, v in desc.items()
                if isinstance(v, float) and math.isfinite(v) and v > 0}
        pose = pose or None
    return {"masked_palette": masked_palette_hist(img, mask),
            "spatial_colour_moments": spatial_colour_moments(img, mask),
            "edge_orientation_mask": edge_orientation_mask(img, mask),
            "mask_shape": mask_shape(mask),
            "pose_ratios": pose,
            "mask_area_fraction": round(float(mask.mean()), 6),
            "mask_fallback_all_ones": fallback}


def descriptor_v2_distance(a: dict, b: dict) -> dict[str, Any]:
    comps: dict[str, float | None] = {
        "masked_palette":
            float(0.5 * np.abs(a["masked_palette"]
                               - b["masked_palette"]).sum()),
        "spatial_colour_moments":
            float(np.abs(a["spatial_colour_moments"]
                         - b["spatial_colour_moments"]).mean()),
        "edge_orientation_mask":
            float(0.5 * np.abs(a["edge_orientation_mask"]
                               - b["edge_orientation_mask"]).sum()),
        "mask_shape":
            float(np.abs(a["mask_shape"] - b["mask_shape"]).mean()),
        "pose_proportions": None,
    }
    if a["pose_ratios"] and b["pose_ratios"]:
        keys = sorted(set(a["pose_ratios"]) & set(b["pose_ratios"]))
        if keys:
            comps["pose_proportions"] = float(min(1.0, np.mean(
                [abs(math.log(a["pose_ratios"][k] / b["pose_ratios"][k]))
                 for k in keys])))
    avail = [v for v in comps.values() if v is not None]
    return {"combined": round(float(np.mean(avail)), 6),  # equal weights
            "components": {k: (round(v, 6) if v is not None else None)
                           for k, v in comps.items()},
            "missing_components": [k for k, v in comps.items()
                                   if v is None]}

# ---------------------------------------------------------------- hand GT

def _world(hand: dict) -> list[np.ndarray]:
    return [np.array([p["x"], p["y"], p["z"]], dtype=float)
            for p in hand["world"]]


def _from_world(world: list[np.ndarray], handedness: str) -> dict:
    """Rebuild hand dict; image landmarks use make_synthetic_hand's
    fixed mapping (scale 2.5, offset 0.5/0.85, y flipped)."""
    return {
        "landmarks": [{"x": 0.5 + float(p[0]) * 2.5,
                       "y": 0.85 - float(p[1]) * 2.5, "z": 0.0}
                      for p in world],
        "world": [{"x": float(p[0]), "y": float(p[1]),
                   "z": float(p[2])} for p in world],
        "handedness": handedness}


def mirrored(hand: dict, handedness: str | None = None) -> dict:
    world = [np.array([-p[0], p[1], p[2]]) for p in _world(hand)]
    return _from_world(world, handedness or hand["handedness"])


def chirality_cross(hand: dict) -> float:
    w = _world(hand)
    a, b = w[5] - w[0], w[17] - w[0]
    return float(a[0] * b[1] - a[1] * b[0])


def evaluate_hand_v2(hand: dict) -> dict[str, Any]:
    """Race-5 criteria a-g + chirality/handedness consistency."""
    result = evaluate_hand(hand)
    cross = chirality_cross(hand) if len(hand.get("world") or []) == 21 \
        else None
    result["detail"]["chirality_cross_z"] = (
        round(cross, 6) if cross is not None else None)
    side = hand.get("handedness")
    if cross is not None and side in ("Left", "Right"):
        ok = cross < 0 if side == "Right" else cross > 0
        if not ok:
            result["failed"] = sorted(
                set(result["failed"])
                | {"h_chirality_matches_handedness"})
            result["verdict"] = "fail"
    return result


def synthetic_gt_hands() -> dict[str, dict]:
    """Valid hands + one planted instance per defect class (protocol B).
    All defects planted on the valid Right hand; landmarks known."""
    valid_right = make_synthetic_hand("Right")
    gt: dict[str, dict] = {
        "valid_right": valid_right,
        "valid_left": mirrored(valid_right, "Left"),
    }
    w = _world(valid_right)

    def variant(mutator) -> dict:
        world = [p.copy() for p in w]
        mutator(world)
        return _from_world(world, "Right")

    def merged(world):  # index tip coincident with middle tip
        world[8] = world[12].copy()
    gt["defect_merged_fingers"] = variant(merged)

    def elongated(world):  # middle finger scaled 2.5x from its MCP
        for i in (10, 11, 12):
            world[i] = world[9] + (world[i] - world[9]) * 2.5
    gt["defect_elongated_finger_2p5x"] = variant(elongated)

    def reversed_joint(world):  # index tip folded back over DIP
        seg = world[7] - world[6]
        world[8] = world[7] - seg / np.linalg.norm(seg) \
            * np.linalg.norm(world[8] - world[7])
    gt["defect_reversed_joint_hyperextension"] = variant(reversed_joint)

    def extra_long_phalanx(world):  # index lengths .082/.004/.004,
        # total unchanged (0.09): phalanx-fraction defect only
        direction = world[8] - world[5]
        direction = direction / np.linalg.norm(direction)
        pos = world[5].copy()
        for i, length in zip((6, 7, 8), (0.082, 0.004, 0.004)):
            pos = pos + direction * length
            world[i] = pos.copy()
    gt["defect_extra_long_phalanx_ratio"] = variant(extra_long_phalanx)

    def missing(world):  # little finger collapsed to its MCP (palm)
        for i in (18, 19, 20):
            world[i] = world[17].copy()
    gt["defect_missing_finger_collapsed"] = variant(missing)

    gt["defect_mirrored_handedness"] = mirrored(valid_right, "Right")
    return gt

# ---------------------------------------------------------------- rendering

CHAINS = ([0, 1, 2, 3, 4], [0, 5, 6, 7, 8], [0, 9, 10, 11, 12],
          [0, 13, 14, 15, 16], [0, 17, 18, 19, 20])
RENDER_VARIANTS = [  # fixed before detection: (name, side, rot_deg, scale)
    ("render_right_rot0", "Right", 0.0, 1.0),
    ("render_right_rot-25", "Right", -25.0, 1.0),
    ("render_right_rot25", "Right", 25.0, 1.0),
    ("render_left_rot0", "Left", 0.0, 1.0),
    ("render_left_rot-25", "Left", -25.0, 1.0),
    ("render_left_rot25", "Left", 25.0, 1.0),
    ("render_right_small", "Right", 0.0, 0.7),
    ("render_left_small", "Left", 0.0, 0.7),
]


def render_hand(hand: dict, rotation_deg: float = 0.0,
                scale: float = 1.0, size: int = 512) -> Image.Image:
    theta = math.radians(rotation_deg)
    pts = []
    for p in hand["landmarks"]:
        x, y = (p["x"] - 0.5) * scale, (p["y"] - 0.5) * scale
        rx = x * math.cos(theta) - y * math.sin(theta)
        ry = x * math.sin(theta) + y * math.cos(theta)
        pts.append(((rx + 0.5) * size, (ry + 0.5) * size))
    img = Image.new("RGB", (size, size), (245, 245, 245))
    draw = ImageDraw.Draw(img)
    skin, outline = (222, 184, 150), (160, 120, 90)
    palm = [pts[i] for i in (0, 1, 2, 5, 9, 13, 17)]
    draw.polygon(palm, fill=skin, outline=outline)
    width = max(6, int(0.055 * size * scale))
    for chain in CHAINS:
        draw.line([pts[i] for i in chain], fill=skin, width=width,
                  joint="curve")
        for i in chain:
            r = width / 2
            draw.ellipse([pts[i][0] - r, pts[i][1] - r,
                          pts[i][0] + r, pts[i][1] + r], fill=skin)
    return img

# ---------------------------------------------------------------- runner

def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    from ..perception.run_experiment import DEFAULT_IMAGES
    from ..perception.runner import MODEL_REL, detect_pose

    out_dir = ROOT / "examples/race6"
    gen_dir = out_dir / "generated"
    gen_dir.mkdir(parents=True, exist_ok=True)
    pose_model = ROOT / MODEL_REL
    hand_model = ROOT / "data/external/mediapipe/hand_landmarker.task"

    entries: list[dict[str, Any]] = []

    def entry(name: str, path: Path, kind: str) -> dict[str, Any]:
        e: dict[str, Any] = {"name": name, "kind": kind,
                             "path": str(path)}
        if not path.exists():
            e["error"] = "missing file, excluded (no substitute)"
            entries.append(e)
            return e
        e["sha256"] = _sha(path)
        pose = detect_pose(path, pose_model)
        e["pose_detected"] = pose["landmarks"] is not None
        e["_desc"] = descriptor_v2(Image.open(path), pose["landmarks"])
        e["mask_area_fraction"] = e["_desc"]["mask_area_fraction"]
        e["mask_fallback_all_ones"] = e["_desc"]["mask_fallback_all_ones"]
        entries.append(e)
        print(name, kind, "pose" if e["pose_detected"] else "NO POSE",
              "mask", e["mask_area_fraction"])
        return e

    for name, path in DEFAULT_IMAGES:  # genuine 8 incl. reference
        entry(name, path, "genuine")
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
        entry(name, path, kind)
    for i, path in enumerate(DECOY_AVATARS, 1):
        entry(f"decoy_avatar_option_{i}", path, "decoy_other_avatar")

    ref_desc = ref["_desc"]
    for e in entries:
        if "_desc" in e:
            e["distance_to_reference"] = descriptor_v2_distance(
                ref_desc, e.pop("_desc"))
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

    race5 = json.loads((ROOT / "examples/race5/identity_hand.json")
                       .read_text())["summary"]
    identity_summary = {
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
        "race5_comparison_published": {
            "margin": race5["margin_min_decoy_minus_max_genuine"],
            "auroc_all": race5["auroc_genuine_vs_all_decoys"],
            "auroc_other_avatar": race5["auroc_genuine_vs_other_avatar"],
            "auroc_anchor_breaking":
                race5["auroc_genuine_vs_anchor_breaking"]},
        "likeness": "UNKNOWN (owner eye remains identity gate; "
                    "separation/non-separation is not identity proof)",
    }

    # ---- hand gate GT (known landmarks, no image involved)
    gt = synthetic_gt_hands()
    gt_results = {}
    for name, hand in gt.items():
        r = evaluate_hand_v2(hand)
        gt_results[name] = {"expected": "pass_bounded"
                            if name.startswith("valid") else "fail",
                            "verdict": r["verdict"], "failed": r["failed"],
                            "detail": r["detail"]}
        print(name, r["verdict"], r["failed"])
    valid = [v for k, v in gt_results.items() if k.startswith("valid")]
    defects = [v for k, v in gt_results.items()
               if k.startswith("defect")]
    hand_gt_summary = {
        "valid_pass": f"{sum(v['verdict'] == 'pass_bounded' for v in valid)}"
                      f"/{len(valid)}",
        "defect_fail": f"{sum(v['verdict'] == 'fail' for v in defects)}"
                       f"/{len(defects)}",
        "per_case": gt_results,
    }

    # ---- controls + rendered synthetic hands -> MediaPipe
    control_results = {}
    for name in ("control_blank", "control_noise"):
        hands = detect_hands(gen_dir / f"{name}.png", hand_model)
        control_results[name] = evaluate_hands(hands)
        print(name, control_results[name]["verdict"],
              "hands", len(hands))
    render_results = []
    for name, side, rot, scale in RENDER_VARIANTS:
        hand = gt["valid_right"] if side == "Right" else gt["valid_left"]
        path = gen_dir / f"{name}.png"
        render_hand(hand, rot, scale).save(path)
        hands = detect_hands(path, hand_model)
        detected = len(hands) >= 1
        render_results.append({
            "name": name, "expected_handedness": side,
            "rotation_deg": rot, "scale": scale, "path": str(path),
            "hands_detected": len(hands), "detected": detected,
            "detected_handedness": [h["handedness"] for h in hands],
            "handedness_match": (hands[0]["handedness"] == side
                                 if detected else None),
            "gate_v2_per_hand": [evaluate_hand_v2(h)["verdict"]
                                 for h in hands],
            "landmark_accuracy": "UNKNOWN (rendered skeleton is not "
                                 "MediaPipe anatomical GT)"
            if detected else "UNKNOWN (undetected)"})
        print(name, "detected" if detected else "UNDETECTED",
              render_results[-1]["detected_handedness"])
    n_det = sum(r["detected"] for r in render_results)

    payload = {
        "evidence_class": "EXPERIMENTAL EVIDENCE (these images / "
                          "synthetic hands only)",
        "protocol": {"file": "docs/RACE6_PROTOCOL.md",
                     "sha256": _sha(ROOT / "docs/RACE6_PROTOCOL.md"),
                     "pre_registered_before_scoring": True,
                     "tuning_after_scoring": False},
        "models": {p.name: {"bytes": p.stat().st_size, "sha256": _sha(p),
                            "licence": "Apache-2.0 (MediaPipe framework "
                                       "+ Google model card)",
                            "trainable_by_uai": 0,
                            "imported_parameters": "not_claimed"}
                   for p in (pose_model, hand_model)},
        "descriptor_v2": {
            "features": list(FEATURES), "weights": "equal (mean of "
            "available per-feature normalised distances)",
            "mask": f"corner-median background, RGB distance > "
                    f"{MASK_THRESHOLD} normalised; empty -> all-ones",
            "learned_parameters": 0},
        "reference": "owner_reference",
        "images": entries,
        "identity_summary": identity_summary,
        "hand_gate_gt": hand_gt_summary,
        "hand_controls": {k: {"verdict": v["verdict"],
                              "hands_detected": v["hands_detected"]}
                          for k, v in control_results.items()},
        "rendered_synthetic_hands": {
            "variants": render_results,
            "detection_rate": f"{n_det}/{len(render_results)}",
            "detection_rate_fraction":
                n_det / len(render_results) if render_results else None},
        "bounds": [
            "Likeness UNKNOWN: descriptor separation/non-separation "
            "on 7 genuine vs 9 in-family decoys is not same-girl "
            "identity proof; owner eye remains the gate.",
            "Foreground mask is corner-colour heuristic: images whose "
            "subject touches corners or whose background is textured "
            "can mask wrongly; mask area fractions reported per image.",
            "Spatial colour moments and shape moments are crop- and "
            "pose-sensitive; pose proportions descriptor only.",
            "Hand GT is synthetic planar geometry (z=0): gate pass/"
            "fail counts validate criteria against planted defects, "
            "not painted-hand correctness.",
            "Chirality check validated on synthetic convention only; "
            "palm-vs-back ambiguity means it is not asserted for "
            "painted/MediaPipe hands (gate_v2_per_hand on renders is "
            "descriptive).",
            "Finger-count claim only from landmark geometry, not "
            "image; landmarker always emits 21 points/hand.",
            "Rendered-hand detection rate is for flat synthetic "
            "renders only; landmark accuracy UNKNOWN.",
            "Imported Google models, not UAI-trained; no general/"
            "pro/likeness claim.",
        ],
    }
    out_file = out_dir / "identity_hand.json"
    out_file.write_text(json.dumps(payload, indent=2) + "\n")
    print("wrote", out_file)
    print(json.dumps(identity_summary, indent=2))
    print("hand GT valid", hand_gt_summary["valid_pass"],
          "defects fail", hand_gt_summary["defect_fail"],
          "render detection", f"{n_det}/{len(render_results)}")


if __name__ == "__main__":
    main()

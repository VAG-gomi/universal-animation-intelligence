"""Perception experiment: imported pose model on owner assets + controls.

Run with the workspace venv (mediapipe installed there):
  ~/workspace/venvs/uai/bin/python -m uai.perception.run_experiment
Evidence: EXPERIMENTAL EVIDENCE for landmark extraction on these exact
images only. Anatomy gate is bounded plausibility; identity/likeness
is not established by pose (owner eye remains final).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import time
from pathlib import Path

from .landmarks import LANDMARK_NAMES, evaluate_pose
from .runner import MODEL_REL, detect_pose, model_provenance

HOME = Path.home()
DEFAULT_IMAGES = [
    ("owner_reference", HOME / "workspace/user/files/1002039962_0_qw60.jpg"),
    ("model_sheet_v1",
     HOME / "workspace/your_files/uai-model-sheet/model-sheet-v1.webp"),
    ("avatar_activated",
     HOME / "workspace/avatars/avatar-1797025422350540551-1.webp"),
    ("frame_idle", HOME / "workspace/avatars/.frames/"
     "static-1797025422350540551-1-idle.webp"),
    ("frame_working", HOME / "workspace/avatars/.frames/"
     "static-1797025422350540551-1-working.webp"),
    ("frame_making", HOME / "workspace/avatars/.frames/"
     "static-1797025422350540551-1-making_something.webp"),
    ("frame_milestone", HOME / "workspace/avatars/.frames/"
     "static-1797025422350540551-1-milestone_level_up.webp"),
    ("frame_waking", HOME / "workspace/avatars/.frames/"
     "static-1797025422350540551-1-waking.webp"),
]
CONNECTIONS = [(11, 12), (11, 13), (13, 15), (12, 14), (14, 16),
               (11, 23), (12, 24), (23, 24), (23, 25), (25, 27),
               (24, 26), (26, 28), (0, 11), (0, 12)]


def _controls(out_dir: Path) -> list[tuple[str, Path]]:
    from PIL import Image
    import random
    blank = out_dir / "control_blank.png"
    Image.new("RGB", (480, 480), (128, 128, 128)).save(blank)
    rng = random.Random(0)
    noise = Image.new("RGB", (480, 480))
    noise.putdata([(rng.randrange(256),) * 3 for _ in range(480 * 480)])
    noise_path = out_dir / "control_noise.png"
    noise.save(noise_path)
    return [("control_blank", blank), ("control_noise", noise_path)]


def _overlay(image_path: Path, landmarks: list[dict], out: Path) -> None:
    from PIL import Image, ImageDraw
    img = Image.open(image_path).convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size
    pts = [(lm["x"] * w, lm["y"] * h) for lm in landmarks]
    for a, b in CONNECTIONS:
        draw.line([pts[a], pts[b]], fill=(255, 0, 80), width=max(2, w // 240))
    r = max(3, w // 160)
    for x, y in pts:
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(0, 255, 180))
    img.save(out)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="examples/perception")
    parser.add_argument("--root", default=str(HOME / "workspace/uai"))
    args = parser.parse_args()
    root, out_dir = Path(args.root), Path(args.out)
    if not out_dir.is_absolute():
        out_dir = root / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    model_path = root / MODEL_REL

    entries = []
    for name, path in DEFAULT_IMAGES + _controls(out_dir):
        if not path.exists():
            entries.append({"name": name, "path": str(path),
                            "error": "missing file, skipped"})
            continue
        start = time.perf_counter()
        result = detect_pose(path, model_path)
        elapsed = time.perf_counter() - start
        evaluation = evaluate_pose(result["landmarks"])
        entry = {
            "name": name, "path": str(path),
            "file_bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "detect_seconds": round(elapsed, 3),
            "pose_detected": evaluation["pose_detected"],
            "anatomy_gate": evaluation["anatomy_gate"],
            "identity_gate": evaluation["identity_gate"],
            "passed": evaluation["passed"], "total": evaluation["total"],
            "failed_requirements": [f["requirement"]
                                    for f in evaluation["findings"]
                                    if f["status"] == "fail"],
            "descriptor": evaluation["descriptor"],
            "joint_angles_deg": evaluation.get("joint_angles_deg", {}),
            "core_visibility_mean": evaluation.get("core_visibility_mean"),
            "landmarks": result["landmarks"],
            "landmark_names": LANDMARK_NAMES,
        }
        if result["landmarks"]:
            overlay = out_dir / f"overlay_{name}.png"
            _overlay(path, result["landmarks"], overlay)
            entry["overlay"] = str(overlay)
        entries.append(entry)
        print(name, "detected" if entry["pose_detected"] else "NO POSE",
              entry["anatomy_gate"], f"{entry['passed']}/{entry['total']}",
              entry["failed_requirements"])

    detected = [e for e in entries if e.get("pose_detected")]
    controls = [e for e in entries if e["name"].startswith("control_")]
    # Cross-image proportion consistency (descriptor spread, not identity).
    consistency = {}
    for key in ("forearm_over_upper_arm_l", "shoulder_over_hip_width",
                "torso_over_shoulder_width"):
        vals = [e["descriptor"][key] for e in detected
                if key in e["descriptor"]]
        if len(vals) >= 2:
            consistency[key] = {
                "n": len(vals), "mean": round(statistics.mean(vals), 4),
                "stdev": round(statistics.pstdev(vals), 4),
                "min": round(min(vals), 4), "max": round(max(vals), 4)}
    payload = {
        "evidence_class": "EXPERIMENTAL EVIDENCE (these images only)",
        "provenance": model_provenance(model_path),
        "runtime": "workspace venv ~/workspace/venvs/uai, mediapipe "
                   "1.4.0, CPU, IMAGE mode, num_poses=1",
        "images": entries,
        "summary": {
            "images_total": len(entries),
            "poses_detected": len(detected),
            "controls_detected": sum(1 for e in controls
                                     if e.get("pose_detected")),
            "controls_total": len(controls),
            "anatomy_pass_bounded": sum(
                1 for e in detected if e["anatomy_gate"] == "pass_bounded"),
            "proportion_consistency": consistency,
            "identity_gate": "not_established_by_pose (all images)",
        },
        "bounds": [
            "Imported BlazePose model trained by Google on human data; "
            "anime/avatar domain shift unmeasured against ground truth.",
            "No ground-truth landmarks for these images: detection + "
            "plausibility only, accuracy UNKNOWN.",
            "Pose does not verify fingers, costume, hair, blush, or "
            "same-girl identity; anatomy/identity gates remain owner-eye.",
            "Single pose per image; model sheet contains insets that may "
            "confuse single-pose detection.",
        ],
    }
    out_file = out_dir / "results.json"
    out_file.write_text(json.dumps(payload, indent=2))
    print("wrote", out_file)
    print(json.dumps(payload["summary"], indent=2))


if __name__ == "__main__":
    main()

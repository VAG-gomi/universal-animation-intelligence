"""Real-motion extraction experiment on CMU 35_01 (walk), owner-permitted.

Protocol (fixed before scoring):
- Frame 0 is the converter-added T-pose: excluded.
- Downsample 120fps -> 30fps (every 4th frame) for prediction.
- Selected joints, positions relative to Hips (root translation removed so
  the predictor cannot win by trivial forward drift alone; root speed is
  reported separately).
- Chronological split: first 60% train, last 40% test (same clip/subject:
  NO cross-subject or cross-action generalisation claim).
- Learned: ridge autoregression window=4, closed form. Exact parameter
  count from instantiated weights. Baselines: persistence, linear
  extrapolation. Metric: MSE in squared file-units, plus RMSE.
- Representation: sparse keyframes every 8 sampled frames (linear interp)
  vs persistence-hold reconstruction, same keyframe budget, test segment.
- Anatomy check: parent-child bone lengths constant across frames (FK).
"""
from __future__ import annotations
import argparse, hashlib, json, time
from pathlib import Path
import numpy as np
from .bvh import parse_bvh, extract_positions, forward_kinematics

JOINTS = ["Hips","Head","LeftArm","LeftForeArm","LeftHand","RightArm",
          "RightForeArm","RightHand","LeftUpLeg","LeftLeg","LeftFoot",
          "RightUpLeg","RightLeg","RightFoot"]
WINDOW = 4
LAMBDA = 1e-3
SOURCE_URL = "https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/035/35_01.bvh"

def ridge_fit(X: np.ndarray, Y: np.ndarray, lam: float = LAMBDA) -> np.ndarray:
    d = X.shape[1]
    A = X.T @ X + lam * np.eye(d); A[0,0] -= lam  # do not penalise bias
    return np.linalg.solve(A, X.T @ Y)

def design(series: np.ndarray, window: int = WINDOW):
    X, Y = [], []
    for t in range(window, len(series)):
        X.append(np.concatenate([[1.0], series[t-window:t].ravel()])); Y.append(series[t])
    return np.array(X), np.array(Y)

def run(bvh_path: Path) -> dict:
    t0 = time.perf_counter()
    raw = bvh_path.read_bytes()
    bvh = parse_bvh(raw.decode("utf-8"))
    parse_s = time.perf_counter() - t0
    # anatomy: bone-length constancy over all motion frames (excl T-pose)
    pairs = [(j.parent, j.name, float(np.linalg.norm(j.offset)))
             for j in bvh.joints if j.parent and np.linalg.norm(j.offset) > 0]
    max_dev = 0.0
    for fi in range(1, len(bvh.frames)):
        pos = forward_kinematics(bvh, fi)
        for parent, name, rest in pairs:
            dev = abs(float(np.linalg.norm(pos[name]-pos[parent])) - rest)
            max_dev = max(max_dev, dev)
    idx = list(range(1, len(bvh.frames), 4))          # 120 -> 30 fps
    pos = extract_positions(bvh, JOINTS, idx)          # (T,J,3)
    rel = pos - pos[:, [0], :]                          # relative to Hips
    series = rel.reshape(len(idx), -1)                  # (T, J*3)
    root = pos[:, 0, :]
    root_speed = float(np.mean(np.linalg.norm(np.diff(root, axis=0), axis=1)) * 30.0)
    split = int(len(series) * 0.6)
    Xtr, Ytr = design(series[:split])
    W = ridge_fit(Xtr, Ytr)                             # (1+W*D, D)
    # test: predict each test frame from true history (one-step)
    errs = {"ridge_learned": [], "persistence": [], "linear_extrapolation": []}
    for t in range(max(split, WINDOW), len(series)):
        x = np.concatenate([[1.0], series[t-WINDOW:t].ravel()])
        errs["ridge_learned"].append(np.mean((x @ W - series[t])**2))
        errs["persistence"].append(np.mean((series[t-1] - series[t])**2))
        errs["linear_extrapolation"].append(np.mean((2*series[t-1]-series[t-2] - series[t])**2))
    pred = {k: {"mse_file_units2": float(np.mean(v)),
                "rmse_file_units": float(np.sqrt(np.mean(v)))} for k, v in errs.items()}
    # representation on test segment: keyframe every 8 vs hold, same budget
    test = series[split:]; keys = list(range(0, len(test), 8))
    if keys[-1] != len(test)-1: keys.append(len(test)-1)
    interp = np.empty_like(test); hold = np.empty_like(test)
    for a, b in zip(keys[:-1], keys[1:]):
        for t in range(a, b+1):
            u = 0.0 if b == a else (t-a)/(b-a)
            interp[t] = test[a]*(1-u) + test[b]*u; hold[t] = test[a]
    repr_mse = {"sparse_keyframe_linear": float(np.mean((interp-test)**2)),
                "persistence_hold": float(np.mean((hold-test)**2)),
                "keyframe_count": len(keys), "test_frames": len(test)}
    n_params = int(W.size)
    return {
        "evidence_class": "EXPERIMENTAL EVIDENCE (one real clip, chronological split)",
        "dataset": {
            "name": "CMU Graphics Lab Motion Capture Database, subject 35 trial 01 (walk), BVH conversion by Bruce Hahne",
            "source_url": SOURCE_URL,
            "official_terms_url": "https://mocap.cs.cmu.edu/",
            "licence_terms": "Free for all uses / research; may include in commercially-sold products; may not resell data directly even converted. BVH conversion: no additional restrictions (READMEFIRST.txt).",
            "acknowledgement": "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.",
            "file_bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "frames_in_file": int(len(bvh.frames)), "fps_in_file": bvh.fps,
            "joints_in_file": len(bvh.joints), "joint_names": bvh.joint_names,
            "frame0_tpose_excluded": True,
        },
        "extraction": {
            "selected_joints": JOINTS, "sampled_frames_30fps": len(idx),
            "root_mean_speed_file_units_per_s": root_speed,
            "bone_length_max_deviation_file_units": max_dev,
            "bone_pairs_checked": len(pairs), "parse_seconds": parse_s,
        },
        "prediction_one_step_30fps": {
            "split": f"chronological train first {split} sampled frames, test remaining {len(series)-split}",
            "window": WINDOW, "ridge_lambda": LAMBDA,
            "trainable_parameters": n_params, "non_trainable_parameters": 0,
            "total_parameters": n_params, "imported_parameters": 0,
            "parameter_formula": f"(1+{WINDOW}*{series.shape[1]})*{series.shape[1]}",
            "results": pred,
            "learned_beats_both_baselines": pred["ridge_learned"]["mse_file_units2"] <
                min(pred["persistence"]["mse_file_units2"], pred["linear_extrapolation"]["mse_file_units2"]),
        },
        "representation_test_segment": repr_mse,
        "runtime_seconds_total": time.perf_counter() - t0,
        "bounds": ("One clip, one subject, one action, chronological split: no cross-subject/"
                   "action/style generalisation. BVH is already-solved mocap, not image/video "
                   "perception. File units unconverted. Finger/thumb joints in CMU data are "
                   "not captured motion (official site) and are not used."),
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bvh", default="data/external/cmu/35_01.bvh")
    ap.add_argument("--out", default="examples/real_motion/results.json")
    a = ap.parse_args()
    result = run(Path(a.bvh))
    out = Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()

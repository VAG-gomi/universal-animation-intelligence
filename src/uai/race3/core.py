"""Race-3 core. Protocol docs/RACE3_PROTOCOL.md sha256
ef203d0c13f188d8bdbb22e1c5de647f26aa1d9856bd4a5c4952d5bc87772f80
pre-registered before scoring; no tuning after."""
from __future__ import annotations
import copy, math
import numpy as np
from ..planner import JOINTS, JOINT_LIMITS, parse_instruction
from ..curves import sample_keyframes
from ..evaluate import evaluate as evaluate_scene
from ..race2.core import (GT_NAMES, ema, one_euro, kalman_filter, jitter,
                          lag_x, ridge_small_fit)

HORIZONS = (1, 2, 4, 8, 15)

# ---- 1. multi-step horizon predictor ----
def _rollout(history, h, step_fn):
    hist = [x.copy() for x in history]
    for _ in range(h):
        hist.append(step_fn(hist))
    return hist[-1]

def _kalman_states(series, q=1e-4, r=1e-2):
    """Filtered (x, v) per t, init from first two points (race-2 settings)."""
    T, D = series.shape
    xs = np.zeros_like(series); vs = np.zeros_like(series)
    x = series[1].copy(); v = series[1] - series[0]
    xs[0] = series[0]; xs[1] = x; vs[1] = v
    P = np.tile(np.eye(2), (D, 1, 1)) * r
    F = np.array([[1., 1.], [0., 1.]])
    Q = q * np.array([[.25, .5], [.5, 1.]]); H = np.array([1., 0.])
    for t in range(2, T):
        xp = x + v; Pp = F @ P @ F.T + Q
        S = Pp[:, 0, 0] + r; K = Pp[:, :, 0] / S[:, None]
        innov = series[t] - xp
        x = xp + K[:, 0] * innov; v = v + K[:, 1] * innov
        P = Pp - K[:, :, None] * (H @ Pp)[:, None, :]
        xs[t] = x; vs[t] = v
    return xs, vs

def ridge_direct_fit(series, split, h, lam=1.0):
    """Pooled (x_{t+h}-x_t) = a*(h*v_t) + b*a_prev, train origins only."""
    X, Y = [], []
    for t in range(3, split - h):
        v = series[t] - series[t - 1]
        a_prev = v - (series[t - 1] - series[t - 2])
        X.append(np.stack([h * v, a_prev], axis=1))
        Y.append(series[t + h] - series[t])
    X = np.concatenate(X); Y = np.concatenate(Y)
    w = np.linalg.solve(X.T @ X + lam * np.eye(2), X.T @ Y)
    return float(w[0]), float(w[1])

def horizon_predict(series, split, horizons=HORIZONS):
    """MSE per method per horizon. Returns (table, info)."""
    from ..real_motion.run_experiment import design, ridge_fit
    T = len(series)
    a_s, b_s = ridge_small_fit(series[:split])
    X, Y = design(series[:split]); W = ridge_fit(X, Y)
    kx, kv = _kalman_states(series)
    direct = {h: ridge_direct_fit(series, split, h) for h in horizons}
    methods = ("persistence", "linear", "accel_damped_recursive",
               "ridge_small_recursive", "ridge_direct_h", "kalman_cv",
               "ridge_large_recursive")
    table = {m: {} for m in methods}
    for h in horizons:
        origins = [t for t in range(max(split, 4), T - h)]
        errs = {m: [] for m in methods}
        for t in origins:
            hist = [series[i] for i in range(t - 3, t + 1)]
            v = series[t] - series[t - 1]
            a_prev = v - (series[t - 1] - series[t - 2])
            pred = {}
            pred["persistence"] = series[t]
            pred["linear"] = series[t] + h * v
            pred["accel_damped_recursive"] = _rollout(
                hist, h, lambda hh: hh[-1] + (hh[-1] - hh[-2])
                + 0.25 * ((hh[-1] - hh[-2]) - (hh[-2] - hh[-3])))
            pred["ridge_small_recursive"] = _rollout(
                hist, h, lambda hh: hh[-1] + a_s * (hh[-1] - hh[-2])
                + b_s * ((hh[-1] - hh[-2]) - (hh[-2] - hh[-3])))
            ad, bd = direct[h]
            pred["ridge_direct_h"] = series[t] + ad * (h * v) + bd * a_prev
            pred["kalman_cv"] = kx[t] + h * kv[t]
            pred["ridge_large_recursive"] = _rollout(
                hist, h, lambda hh: np.concatenate(
                    [[1.], np.array(hh[-4:]).ravel()]) @ W)
            for m in methods:
                errs[m].append(np.mean((pred[m] - series[t + h]) ** 2))
        for m in methods:
            table[m][str(h)] = float(np.mean(errs[m]))
    info = {"split": split, "horizons": list(horizons),
            "ridge_small_params": 2, "ridge_small_ab": [a_s, b_s],
            "ridge_direct_params_per_horizon": 2,
            "ridge_direct_ab": {str(h): list(direct[h]) for h in horizons},
            "ridge_large_params": int(W.size)}
    return table, info

# ---- 2. filter selection / frozen ----
def synthetic_trajectory(seed):
    T, fps = 240, 24
    t = np.arange(T) / fps; phase = 0.7 * seed
    gt = np.stack([0.5 + 0.15 * np.sin(2 * np.pi * 0.5 * t + phase)
                   + 0.05 * np.sin(2 * np.pi * 1.3 * t),
                   0.5 + 0.10 * np.cos(2 * np.pi * 0.4 * t + phase)], axis=1)
    rng = np.random.default_rng(seed)
    return gt, gt + rng.normal(0, 0.01, gt.shape)

def filter_candidates():
    cands = []
    for alpha in (0.2, 0.35, 0.5, 0.65, 0.8):
        cands.append({"name": f"ema_a{alpha}", "family": "ema",
                      "params": {"alpha": alpha}})
    for mc in (0.5, 1.0, 2.0, 4.0):
        for beta in (0.0, 0.02, 0.05, 0.1):
            cands.append({"name": f"one_euro_mc{mc}_b{beta}",
                          "family": "one_euro",
                          "params": {"mincutoff": mc, "beta": beta,
                                     "dcutoff": 1.0}})
    for q in (1e-7, 1e-6, 1e-5, 1e-4):
        for r in (1e-4, 1e-3, 1e-2):
            cands.append({"name": f"kalman_q{q:g}_r{r:g}", "family": "kalman",
                          "params": {"q": q, "r": r}})
    return cands

def apply_filter(spec, series, fps=24):
    series = np.asarray(series, dtype=float)
    if spec["family"] == "ema":
        return ema(series, spec["params"]["alpha"])
    if spec["family"] == "one_euro":
        return one_euro(series, fps=fps, **spec["params"])
    if spec["family"] == "kalman":
        return kalman_filter(series, **spec["params"])
    if spec["family"] == "raw":
        return series.copy()
    raise ValueError(spec)

def filter_metrics(gt, est):
    return {"rmse_vs_gt": float(np.sqrt(np.mean((est - gt) ** 2))),
            "jitter": jitter(est), "lag_frames_x": int(lag_x(gt, est))}

def select_filter(selection_seeds=(11, 12, 13)):
    data = [synthetic_trajectory(s) for s in selection_seeds]
    scored = []
    for cand in filter_candidates():
        rmses, jits = [], []
        for gt, noisy in data:
            est = apply_filter(cand, noisy)
            rmses.append(np.sqrt(np.mean((est - gt) ** 2)))
            jits.append(jitter(est))
        scored.append({**cand, "selection_mean_rmse": float(np.mean(rmses)),
                       "selection_mean_jitter": float(np.mean(jits))})
    scored.sort(key=lambda c: (c["selection_mean_rmse"],
                               c["selection_mean_jitter"]))
    per_family = {}
    for fam in ("ema", "one_euro", "kalman"):
        per_family[fam] = next(c for c in scored if c["family"] == fam)
    raw_rmse = float(np.mean([np.sqrt(np.mean((n - g) ** 2))
                               for g, n in data]))
    return {"winner": scored[0], "per_family_winners": per_family,
            "raw_selection_mean_rmse": raw_rmse,
            "n_candidates": len(scored), "ranking_top5": scored[:5]}

# ---- 3. owner-labelled protocol prep ----
LABEL_IMAGES = [
    ("owner_reference", "workspace/user/files/1002039962_0_qw60.jpg"),
    ("model_sheet_v1", "workspace/your_files/uai-model-sheet/model-sheet-v1.webp"),
    ("avatar_activated", "workspace/avatars/avatar-1797025422350540551-1.webp"),
    ("frame_idle", "workspace/avatars/.frames/static-1797025422350540551-1-idle.webp"),
    ("frame_working", "workspace/avatars/.frames/static-1797025422350540551-1-working.webp"),
    ("frame_making", "workspace/avatars/.frames/static-1797025422350540551-1-making_something.webp"),
    ("frame_milestone", "workspace/avatars/.frames/static-1797025422350540551-1-milestone_level_up.webp"),
    ("frame_waking", "workspace/avatars/.frames/static-1797025422350540551-1-waking.webp"),
]
UPPER_BODY_JOINTS = ["nose", "left_shoulder", "right_shoulder",
                     "left_elbow", "right_elbow", "left_wrist", "right_wrist"]

def label_template():
    return {
        "format": "uai-owner-landmark-labels", "version": "1.0",
        "evidence_class": "CONSTRUCTION (template; no labels yet)",
        "instructions": "Fill x,y normalized [0,1] and visibility "
                        "0=absent 1=occluded-estimated 2=visible per joint. "
                        "Upper-body 7 joints first; full 13 optional. "
                        "Do not guess absent joints: visibility 0, x/y null.",
        "labeler": None, "date": None,
        "images": [{"name": name, "path": path,
                    "joints": {j: {"x": None, "y": None, "visibility": None}
                               for j in GT_NAMES}}
                   for name, path in LABEL_IMAGES],
    }

def validate_labels(labels):
    """Structured findings; incomplete is reported, never scored silently."""
    findings = []
    if not isinstance(labels, dict) or labels.get("format") != "uai-owner-landmark-labels":
        return [{"requirement": "label_format", "status": "fail",
                 "failure": "format must be uai-owner-landmark-labels"}]
    for img in labels.get("images", []):
        joints = img.get("joints", {})
        for j in GT_NAMES:
            e = joints.get(j)
            if e is None:
                findings.append({"image": img.get("name"), "joint": j,
                                 "status": "fail", "failure": "joint missing"})
                continue
            vis = e.get("visibility")
            if vis is None:
                findings.append({"image": img.get("name"), "joint": j,
                                 "status": "incomplete",
                                 "failure": "not labelled yet"})
            elif vis not in (0, 1, 2):
                findings.append({"image": img.get("name"), "joint": j,
                                 "status": "fail",
                                 "failure": f"visibility {vis!r} not in 0/1/2"})
            elif vis == 0:
                if e.get("x") is not None or e.get("y") is not None:
                    findings.append({"image": img.get("name"), "joint": j,
                                     "status": "fail",
                                     "failure": "absent joint must have null x/y"})
            else:
                x, y = e.get("x"), e.get("y")
                if not (isinstance(x, (int, float)) and 0 <= x <= 1
                        and isinstance(y, (int, float)) and 0 <= y <= 1):
                    findings.append({"image": img.get("name"), "joint": j,
                                     "status": "fail",
                                     "failure": "x/y must be numbers in [0,1]"})
    return findings

def score_labels(labels, predictions):
    """predictions: {image_name: {joint: (x, y)}}. Visible joints only."""
    per_image = {}
    for img in labels.get("images", []):
        name = img["name"]; pred = predictions.get(name, {})
        errs, occluded = {}, []
        for j in GT_NAMES:
            e = img["joints"].get(j, {})
            if e.get("visibility") == 2 and j in pred:
                errs[j] = math.hypot(pred[j][0] - e["x"], pred[j][1] - e["y"])
            elif e.get("visibility") == 1:
                occluded.append(j)
        if not errs:
            per_image[name] = {"scored_joints": 0, "occluded_joints": occluded,
                               "status": "not_scored_no_visible_labels"}
            continue
        # torso from labelled shoulders/hips when visible
        def pt(j):
            e = img["joints"][j]; return np.array([e["x"], e["y"]])
        torso = None
        if all(img["joints"][j].get("visibility") == 2 for j in
               ("left_shoulder", "right_shoulder", "left_hip", "right_hip")):
            sm = (pt("left_shoulder") + pt("right_shoulder")) / 2
            hm = (pt("left_hip") + pt("right_hip")) / 2
            torso = float(np.linalg.norm(sm - hm))
        vals = np.array(list(errs.values()))
        entry = {"scored_joints": len(errs), "occluded_joints": occluded,
                 "mpjpe_norm": float(vals.mean()),
                 "per_joint_err": {k: float(v) for k, v in errs.items()}}
        if torso:
            entry["mpjpe_over_torso"] = float(vals.mean() / torso)
            entry["pck_0.2_torso"] = float(np.mean(vals <= 0.2 * torso))
            entry["pck_0.5_torso"] = float(np.mean(vals <= 0.5 * torso))
        per_image[name] = entry
    return per_image

def inter_rater(labels_a, labels_b):
    dists = []
    b_by_name = {i["name"]: i for i in labels_b.get("images", [])}
    for img in labels_a.get("images", []):
        other = b_by_name.get(img["name"])
        if not other:
            continue
        for j in GT_NAMES:
            ea, eb = img["joints"].get(j, {}), other["joints"].get(j, {})
            if ea.get("visibility") == 2 and eb.get("visibility") == 2:
                dists.append(math.hypot(ea["x"] - eb["x"], ea["y"] - eb["y"]))
    return {"compared_joints": len(dists),
            "mean_joint_distance_norm": float(np.mean(dists)) if dists else None}

# ---- 4. generative construction (bounded procedural) ----
def _clamp(joint, deg):
    lo, hi = JOINT_LIMITS[joint]
    return min(hi, max(lo, deg))

def generate_candidate(action, seed, control=False):
    scene = parse_instruction(action)
    rng = np.random.default_rng(seed)
    moved = set()
    for kf in scene["keyframes"]:
        moved |= set(kf["angles"])
    kfs = []
    n = len(scene["keyframes"])
    for i, kf in enumerate(scene["keyframes"]):
        angles = {}
        for joint in JOINTS:
            if control:
                lo, hi = JOINT_LIMITS[joint]
                angles[joint] = float(rng.uniform(lo, hi))
            else:
                sigma = 12.0 if joint in moved else 4.0
                if i in (0, n - 1):
                    sigma /= 2
                base = kf["angles"].get(joint, 0.0)
                angles[joint] = _clamp(joint, base + float(rng.normal(0, sigma)))
        kfs.append({"t": kf["t"], "angles": angles})
    out = copy.deepcopy(scene)
    out["keyframes"] = kfs
    out["generative"] = {"method": "procedural_preset_perturbation"
                         if not control else "uniform_random_control",
                         "seed": seed, "trainable_parameters": 0,
                         "bound": "variation around authored preset only"}
    return out

def generative_experiment(n=200, seeds=range(1000, 1200)):
    results = {}
    for action in ("wave", "bow", "reach", "idle", "shy_hide"):
        for control in (False, True):
            accepted, vectors, max_deltas = [], [], []
            first_accepted = None
            for seed in seeds:
                scene = generate_candidate(action, seed, control=control)
                frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                          scene["duration_s"])
                findings = evaluate_scene(scene, frames)
                passed = sum(1 for f in findings if f["status"] == "pass")
                cont = next(f for f in findings
                            if f["requirement"] == "motion_continuity")
                max_deltas.append(cont["evidence"]["max_delta_deg"])
                if passed == len(findings):
                    accepted.append(seed)
                    if first_accepted is None:
                        first_accepted = (seed, scene, frames)
                    vectors.append([kf["angles"][j]
                                    for kf in scene["keyframes"]
                                    for j in JOINTS])
            diversity = None
            if len(vectors) >= 2:
                V = np.array(vectors)
                # exact mean pairwise Euclidean via chunked norms
                sq = np.sum(V ** 2, axis=1)
                d2 = np.maximum(sq[:, None] + sq[None, :] - 2 * V @ V.T, 0)
                iu = np.triu_indices(len(V), 1)
                diversity = float(np.mean(np.sqrt(d2[iu])))
            key = f"{action}_control" if control else action
            results[key] = {
                "candidates": n, "accepted": len(accepted),
                "acceptance_rate": len(accepted) / n,
                "mean_pairwise_keyframe_angle_distance_deg": diversity,
                "max_joint_delta_deg_mean": float(np.mean(max_deltas)),
                "max_joint_delta_deg_max": float(np.max(max_deltas)),
                "first_accepted_seed": first_accepted[0] if first_accepted else None,
                "_first_accepted": first_accepted,
            }
    return results

# ---- 5. camera / light ----
CAMERA_PRESETS = {"wide": 0.8, "medium": 1.0, "close_shy": 1.6,
                  "brave_wide": 0.9}
VIEWPORT = {"x": (-1.05, 1.05), "y": (-1.05, 1.25)}
LIGHT_PRESETS = {
    "warm_safe": {"gain": [1.08, 1.0, 0.88], "intensity": 1.0},
    "cool_fear": {"gain": [0.88, 0.96, 1.12], "intensity": 0.8},
    "glow_making": {"gain": [1.05, 1.02, 0.95], "intensity": 1.15},
    "neutral": {"gain": [1.0, 1.0, 1.0], "intensity": 1.0},
}

def camera_centre(preset, frames):
    if preset == "close_shy":
        pos = frames[0]["positions"]
        pts = [pos[j] for j in ("head", "neck", "shoulder_l", "shoulder_r")]
        return np.mean(np.array(pts), axis=0)
    return np.array([0.0, 0.1])

def apply_camera(frames, preset):
    zoom = CAMERA_PRESETS[preset]
    centre = camera_centre(preset, frames)
    out = []
    for frame in frames:
        positions = {}
        for joint, (x, y) in frame["positions"].items():
            p = zoom * (np.array([x, y]) - centre) + np.array([0.0, 0.1])
            positions[joint] = [float(p[0]), float(p[1])]
        out.append({**frame, "positions": positions})
    return out, {"preset": preset, "zoom": zoom,
                 "centre": [float(centre[0]), float(centre[1])]}

def invert_camera_point(p, zoom, centre):
    return (np.array(p) - np.array([0.0, 0.1])) / zoom + np.array(centre)

def camera_metrics(frames, preset):
    cam_frames, desc = apply_camera(frames, preset)
    (x0, x1), (y0, y1) = VIEWPORT["x"], VIEWPORT["y"]
    vp_area = (x1 - x0) * (y1 - y0)
    areas, offsets, clipped, total = [], [], 0, 0
    max_inv_err = 0.0
    for orig, cam in zip(frames, cam_frames):
        pts = np.array(list(cam["positions"].values()))
        areas.append((pts[:, 0].max() - pts[:, 0].min())
                     * (pts[:, 1].max() - pts[:, 1].min()) / vp_area)
        bc = np.array([(pts[:, 0].min() + pts[:, 0].max()) / 2,
                       (pts[:, 1].min() + pts[:, 1].max()) / 2])
        offsets.append(float(np.linalg.norm(bc - np.array([0.0, 0.1]))))
        clipped += int(np.sum((pts[:, 0] < x0) | (pts[:, 0] > x1)
                              | (pts[:, 1] < y0) | (pts[:, 1] > y1)))
        total += len(pts)
        for joint, p in cam["positions"].items():
            back = invert_camera_point(p, desc["zoom"], desc["centre"])
            max_inv_err = max(max_inv_err, float(np.linalg.norm(
                back - np.array(orig["positions"][joint]))))
    return {**desc, "subject_bbox_area_fraction_mean": float(np.mean(areas)),
            "centre_offset_mean": float(np.mean(offsets)),
            "clipped_joint_frame_fraction": clipped / total,
            "inverse_transform_max_error": max_inv_err}

def apply_light(image_array, preset):
    spec = LIGHT_PRESETS[preset]
    gain = np.array(spec["gain"]) * spec["intensity"]
    return np.clip(image_array.astype(float) * gain, 0, 255)

def light_metrics(image_array, preset):
    out = apply_light(image_array, preset)
    lum = out @ np.array([0.299, 0.587, 0.114])
    return {"preset": preset, **LIGHT_PRESETS[preset],
            "mean_luminance": float(lum.mean()),
            "luminance_std": float(lum.std()),
            "clipped_pixel_fraction": float(np.mean(
                (out <= 0) | (out >= 255)))}

# ---- 6. style-transfer descriptor ----
def image_descriptor(array):
    a = np.asarray(array, dtype=float)
    hist, _ = np.histogramdd(a.reshape(-1, 3), bins=(4, 4, 4),
                             range=((0, 256), (0, 256), (0, 256)))
    hist = (hist / hist.sum()).ravel()
    mx, mn = a.max(axis=2), a.min(axis=2)
    sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    gray = a @ np.array([0.299, 0.587, 0.114])
    gy, gx = np.gradient(gray)
    grad = np.hypot(gx, gy)
    return {"histogram_4x4x4": hist,
            "mean_rgb": a.reshape(-1, 3).mean(axis=0),
            "std_rgb": a.reshape(-1, 3).std(axis=0),
            "mean_saturation": float(sat.mean()),
            "edge_density": float(grad.mean() / 255.0),
            "_gradient": grad}

def descriptor_distance(d1, d2):
    return float(np.sum(np.abs(d1["histogram_4x4x4"] - d2["histogram_4x4x4"]))
                 + np.sum(np.abs(d1["mean_rgb"] - d2["mean_rgb"])) / 255.0)

def histogram_match(source, target):
    """Per-channel deterministic histogram matching (no learned params)."""
    src = np.asarray(source); tgt = np.asarray(target)
    out = np.empty_like(src, dtype=float)
    for c in range(3):
        s_vals, s_inv, s_counts = np.unique(
            src[:, :, c], return_inverse=True, return_counts=True)
        t_vals, t_counts = np.unique(tgt[:, :, c], return_counts=True)
        s_cdf = np.cumsum(s_counts) / s_counts.sum()
        t_cdf = np.cumsum(t_counts) / t_counts.sum()
        mapped = np.interp(s_cdf, t_cdf, t_vals)
        out[:, :, c] = mapped[s_inv].reshape(src.shape[:2])
    return np.clip(out, 0, 255)

def gradient_correlation(a, b):
    ga = image_descriptor(a)["_gradient"].ravel()
    gb = image_descriptor(b)["_gradient"].ravel()
    if ga.std() == 0 or gb.std() == 0:
        return None
    return float(np.corrcoef(ga, gb)[0, 1])

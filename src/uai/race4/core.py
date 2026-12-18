"""Race-4 core. Protocol docs/RACE4_PROTOCOL.md sha256
818fb71c725b1e08120de6f7ba07a54d4e649cd096b98247cbc2fe609c8c08ba
pre-registered before scoring; no tuning after."""
from __future__ import annotations
import copy, math
import numpy as np
from ..planner import JOINTS, JOINT_LIMITS, parse_instruction
from ..curves import sample_keyframes, _angles_at
from ..evaluate import evaluate as evaluate_scene, MAX_JOINT_DELTA_DEG
from ..race3.core import generate_candidate, ridge_direct_fit
from ..race2.core import ridge_small_fit
from ..stage3.creative import parse_compound

HORIZONS = (1, 4, 8, 15, 30)
MAX_VELOCITY_DEG_S = 720.0  # 30 deg/frame at 24 fps reference

# ---- 1. direct-horizon prediction on more clips ----
def _rollout(history, h, step_fn):
    hist = [x.copy() for x in history]
    for _ in range(h):
        hist.append(step_fn(hist))
    return hist[-1]

def horizon_predict4(series, split, horizons=HORIZONS):
    """MSE per method per horizon (race-3 methods, horizons extended)."""
    from ..real_motion.run_experiment import design, ridge_fit
    T = len(series)
    a_s, b_s = ridge_small_fit(series[:split])
    X, Y = design(series[:split]); W = ridge_fit(X, Y)
    # guard: short clips may have no train/test origins at long horizons;
    # recorded as null, never substituted (protocol gap, see RACE4.md)
    direct = {h: (ridge_direct_fit(series, split, h)
                  if split - h > 3 else None) for h in horizons}
    methods = ("persistence", "linear", "accel_damped_recursive",
               "ridge_small_recursive", "ridge_direct_h",
               "ridge_large_recursive")
    table = {m: {} for m in methods}
    for h in horizons:
        origins = [t for t in range(max(split, 4), T - h)]
        if not origins or direct[h] is None:
            for m in methods:
                table[m][str(h)] = None
            continue
        errs = {m: [] for m in methods}
        for t in origins:
            hist = [series[i] for i in range(t - 3, t + 1)]
            v = series[t] - series[t - 1]
            a_prev = v - (series[t - 1] - series[t - 2])
            ad, bd = direct[h]
            pred = {
                "persistence": series[t],
                "linear": series[t] + h * v,
                "accel_damped_recursive": _rollout(
                    hist, h, lambda hh: hh[-1] + (hh[-1] - hh[-2])
                    + 0.25 * ((hh[-1] - hh[-2]) - (hh[-2] - hh[-3]))),
                "ridge_small_recursive": _rollout(
                    hist, h, lambda hh: hh[-1] + a_s * (hh[-1] - hh[-2])
                    + b_s * ((hh[-1] - hh[-2]) - (hh[-2] - hh[-3]))),
                "ridge_direct_h": series[t] + ad * (h * v) + bd * a_prev,
                "ridge_large_recursive": _rollout(
                    hist, h, lambda hh: np.concatenate(
                        [[1.], np.array(hh[-4:]).ravel()]) @ W),
            }
            for m in methods:
                errs[m].append(np.mean((pred[m] - series[t + h]) ** 2))
        for m in methods:
            table[m][str(h)] = float(np.mean(errs[m]))
    info = {"split": split, "n_frames": int(T),
            "ridge_small_params": 2,
            "ridge_direct_params_per_horizon": 2,
            "ridge_large_params": int(W.size)}
    return table, info

# ---- 2. fps-normalised continuity ----
def continuity_metrics(frames):
    """Old max-delta vs new max-velocity from actual frame times."""
    max_delta = 0.0; max_vel = 0.0; worst = None
    vels = []  # (t_mid, joint, velocity)
    for earlier, later in zip(frames, frames[1:]):
        dt = float(later["t"]) - float(earlier["t"])
        if dt <= 0:
            continue
        joints = set(earlier.get("angles") or {}) | set(later.get("angles") or {})
        for joint in joints:
            delta = abs(float((later.get("angles") or {}).get(joint, 0.0))
                        - float((earlier.get("angles") or {}).get(joint, 0.0)))
            vel = delta / dt
            vels.append(((earlier["t"] + later["t"]) / 2, joint, vel))
            if delta > max_delta:
                max_delta = delta
            if vel > max_vel:
                max_vel, worst = vel, joint
    max_accel = 0.0
    by_joint = {}
    for t_mid, joint, vel in vels:
        by_joint.setdefault(joint, []).append((t_mid, vel))
    for joint, seq in by_joint.items():
        for (t1, v1), (t2, v2) in zip(seq, seq[1:]):
            if t2 > t1:
                max_accel = max(max_accel, abs(v2 - v1) / (t2 - t1))
    return {"max_delta_deg": float(max_delta),
            "old_pass": bool(max_delta <= MAX_JOINT_DELTA_DEG),
            "max_velocity_deg_s": float(max_vel),
            "new_pass": bool(max_vel <= MAX_VELOCITY_DEG_S),
            "worst_joint": worst,
            "max_acceleration_deg_s2_descriptive": float(max_accel)}

def sine_frames(freq_hz, fps, duration=2.0, amplitude=60.0):
    steps = int(round(duration * fps))
    frames = []
    for i in range(steps + 1):
        t = duration if i == steps else i / fps
        frames.append({"t": t, "angles": {
            "shoulder_r": amplitude * math.sin(2 * math.pi * freq_hz * t)},
            "positions": {}})
    return frames

# ---- 3. stricter generative acceptance ----
def _preset_vector(action):
    scene = parse_instruction(action)
    moved = set()
    for kf in scene["keyframes"]:
        moved |= set(kf["angles"])
    return scene, moved

def stricter_criteria(scene, action):
    """Criteria (a)-(e) of protocol section 3 for a candidate scene."""
    preset, moved = _preset_vector(action)
    frames = sample_keyframes(scene["keyframes"], scene["fps"],
                               scene["duration_s"])
    cont = continuity_metrics(frames)
    # candidate keyframes align 1:1 with preset keyframes (race-3 gen)
    devs_moved, ranges, preset_ranges = [], {}, {}
    for joint in JOINTS:
        cand = [kf["angles"].get(joint, 0.0) for kf in scene["keyframes"]]
        base = [kf["angles"].get(joint, 0.0) for kf in preset["keyframes"]]
        ranges[joint] = max(cand) - min(cand)
        preset_ranges[joint] = max(base) - min(base)
        if joint in moved:
            devs_moved += [abs(c - b) for c, b in zip(cand, base)]
    end_devs = []
    for idx in (0, -1):
        for joint in JOINTS:
            end_devs.append(abs(scene["keyframes"][idx]["angles"].get(joint, 0.0)
                                - preset["keyframes"][idx]["angles"].get(joint, 0.0)))
    crit = {
        "a_fps_continuity": bool(cont["new_pass"]),
        "b_signature_mad_le_20": bool(np.mean(devs_moved) <= 20.0),
        "c_motion_energy": bool(any(
            ranges[j] >= 0.5 * preset_ranges[j] for j in moved)),
        "d_nonmoved_restraint_le_40": bool(all(
            ranges[j] <= 40.0 for j in JOINTS if j not in moved)),
        "e_return_to_rest_le_15": bool(np.mean(end_devs) <= 15.0),
    }
    detail = {"signature_mad_deg": float(np.mean(devs_moved)),
              "return_to_rest_mad_deg": float(np.mean(end_devs)),
              "max_velocity_deg_s": cont["max_velocity_deg_s"]}
    return crit, detail

def stricter_experiment(n=200, seeds=range(1000, 1200)):
    results = {}
    for action in ("wave", "bow", "reach", "idle", "shy_hide"):
        for control in (False, True):
            old_acc = new_acc = 0
            fail_counts = {}
            for seed in seeds:
                scene = generate_candidate(action, seed, control=control)
                frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                           scene["duration_s"])
                findings = evaluate_scene(scene, frames)
                old_ok = all(f["status"] == "pass" for f in findings)
                crit, _ = stricter_criteria(scene, action)
                for k, ok in crit.items():
                    if not ok:
                        fail_counts[k] = fail_counts.get(k, 0) + 1
                if old_ok:
                    old_acc += 1
                    if all(crit.values()):
                        new_acc += 1
            key = f"{action}_control" if control else action
            results[key] = {
                "candidates": n,
                "old_acceptance_rate": old_acc / n,
                "new_acceptance_rate": new_acc / n,
                "criterion_failure_counts_of_n": fail_counts}
    return results

# ---- 4. novel-verb learning from verified examples ----
# Authored ground-truth templates: (fraction, sparse angles), rest ends.
VERB_TEMPLATES = {
    "dance": [(0.0, {}),
              (0.25, {"spine": 15.0, "shoulder_l": -120.0, "elbow_l": -40.0,
                      "shoulder_r": 40.0, "hip_l": -30.0, "knee_l": 40.0}),
              (0.5, {"spine": -15.0, "shoulder_l": -40.0,
                     "shoulder_r": 120.0, "elbow_r": 40.0,
                     "hip_r": -30.0, "knee_r": 40.0}),
              (0.75, {"spine": 15.0, "shoulder_l": -120.0, "elbow_l": -40.0,
                      "shoulder_r": 40.0, "hip_l": -30.0, "knee_l": 40.0}),
              (1.0, {})],
    "jump": [(0.0, {}),
             (0.25, {"pelvis": 10.0, "spine": 20.0, "hip_l": -50.0,
                     "knee_l": 70.0, "hip_r": -50.0, "knee_r": 70.0,
                     "shoulder_l": 30.0, "shoulder_r": -30.0}),
             (0.5, {"spine": -10.0, "shoulder_l": -160.0,
                    "shoulder_r": 160.0, "hip_l": 20.0, "hip_r": 20.0,
                    "knee_l": 10.0, "knee_r": 10.0}),
             (0.75, {"pelvis": 10.0, "spine": 20.0, "hip_l": -50.0,
                     "knee_l": 70.0, "hip_r": -50.0, "knee_r": 70.0,
                     "shoulder_l": 30.0, "shoulder_r": -30.0}),
             (1.0, {})],
    "clap": [(0.0, {}),
             (0.25, {"shoulder_l": -80.0, "elbow_l": -30.0,
                     "shoulder_r": 80.0, "elbow_r": 30.0, "neck": -5.0}),
             (0.5, {"shoulder_l": -95.0, "elbow_l": -10.0,
                    "shoulder_r": 95.0, "elbow_r": 10.0, "neck": -5.0}),
             (0.75, {"shoulder_l": -80.0, "elbow_l": -30.0,
                     "shoulder_r": 80.0, "elbow_r": 30.0, "neck": -5.0}),
             (1.0, {})],
    "spin": [(0.0, {}),
             (0.25, {"spine": 30.0, "shoulder_l": -90.0,
                     "shoulder_r": 90.0, "hip_l": -40.0, "hip_r": 40.0}),
             (0.5, {"spine": -30.0, "shoulder_l": -90.0,
                    "shoulder_r": 90.0, "hip_l": 40.0, "hip_r": -40.0,
                    "neck": 20.0}),
             (0.75, {"spine": 30.0, "shoulder_l": -90.0,
                     "shoulder_r": 90.0, "hip_l": -40.0, "hip_r": 40.0}),
             (1.0, {})],
    # never trained; abstention probe only
    "swim": [(0.0, {}),
             (0.25, {"spine": 35.0, "shoulder_l": -170.0,
                     "shoulder_r": 30.0, "hip_l": -20.0, "hip_r": 20.0}),
             (0.5, {"spine": 35.0, "shoulder_l": -30.0,
                    "shoulder_r": 170.0, "hip_l": 20.0, "hip_r": -20.0}),
             (0.75, {"spine": 35.0, "shoulder_l": -170.0,
                     "shoulder_r": 30.0, "hip_l": -20.0, "hip_r": 20.0}),
             (1.0, {})],
}
FRACTIONS = (0.0, 0.25, 0.5, 0.75, 1.0)

def _clamp(joint, deg):
    lo, hi = JOINT_LIMITS[joint]
    return min(hi, max(lo, deg))

def template_scene(verb, duration=2.0, fps=24):
    base = parse_instruction("idle", duration_s=duration, fps=fps)
    base["action"] = verb
    base["instruction"] = verb
    base["keyframes"] = [
        {"t": round(f * duration, 6),
         "angles": {j: float(v) for j, v in sparse.items()}}
        for f, sparse in VERB_TEMPLATES[verb]]
    return base

def verb_example(verb, seed):
    rng = np.random.default_rng(seed)
    tmpl = VERB_TEMPLATES[verb]
    moved = set()
    for _, sparse in tmpl:
        moved |= set(sparse)
    scene = template_scene(verb)
    kfs = []
    for i, (f, sparse) in enumerate(tmpl):
        angles = {}
        for joint in JOINTS:
            sigma = 8.0 if joint in moved else 3.0
            if i in (0, len(tmpl) - 1):
                sigma /= 2
            angles[joint] = _clamp(
                joint, sparse.get(joint, 0.0) + float(rng.normal(0, sigma)))
        kfs.append({"t": round(f * 2.0, 6), "angles": angles})
    scene["keyframes"] = kfs
    return scene

def scene_vector(scene):
    """Keyframe-angle vector on the 5-fraction grid (80-dim)."""
    duration = scene["duration_s"]
    vals = []
    for f in FRACTIONS:
        angles = _angles_at(scene["keyframes"], f * duration)
        vals += [float(angles.get(j, 0.0)) for j in JOINTS]
    return np.array(vals)

def known_prototype(action):
    return scene_vector(parse_instruction(action, duration_s=2.0))

def motion_checks_pass(findings):
    """All checks except scene_schema_valid.

    Deviation (RACE4.md): schema enumerates known actions, so a novel
    verb fails schema by construction; motion verification uses the
    other 7 checks and schema rejection is reported, not hidden.
    """
    return all(f["status"] == "pass" for f in findings
               if f["requirement"] != "scene_schema_valid")

def learn_verbs():
    """Returns (prototypes, info). Verified-example filter on training."""
    prototypes, info = {}, {}
    for verb in ("dance", "jump", "clap", "spin"):
        # template itself must verify (protocol section 4)
        tmpl_scene = template_scene(verb)
        frames = sample_keyframes(tmpl_scene["keyframes"], 24, 2.0)
        tmpl_findings = evaluate_scene(tmpl_scene, frames)
        tmpl_ok = motion_checks_pass(tmpl_findings)
        schema_ok = all(f["status"] == "pass" for f in tmpl_findings
                        if f["requirement"] == "scene_schema_valid")
        kept, excluded = [], 0
        for seed in range(2000, 2020):
            ex = verb_example(verb, seed)
            fr = sample_keyframes(ex["keyframes"], 24, 2.0)
            if motion_checks_pass(evaluate_scene(ex, fr)):
                kept.append(scene_vector(ex))
            else:
                excluded += 1
        prototypes[verb] = np.mean(kept, axis=0) if kept else None
        info[verb] = {"template_verified_motion_checks": bool(tmpl_ok),
                      "template_schema_valid": bool(schema_ok),
                      "training_examples": 20, "kept": len(kept),
                      "excluded_unverified": excluded}
    return prototypes, info

ABSTAIN_DISTANCE = 120.0

def classify_vector(vec, prototypes):
    dists = {name: float(np.linalg.norm(vec - proto))
             for name, proto in prototypes.items() if proto is not None}
    best = min(dists, key=dists.get)
    return best, dists

# ---- 5. parallel segment keyframes ----
def _moved_joints(action):
    scene = parse_instruction(action)
    moved = set()
    for kf in scene["keyframes"]:
        moved |= set(kf["angles"])
    return moved

def build_parallel_scene(text, segment_s=2.0, fps=24):
    plan = parse_compound(text)
    keyframes, conflicts_all = [], []
    t0 = 0.0
    for seg_idx, seg in enumerate(plan["segments"]):
        actions = [seg["sequential"]] + list(seg["parallel"])
        scenes = [parse_instruction(a, duration_s=segment_s, fps=fps)
                  for a in actions]
        moved = [_moved_joints(a) for a in actions]
        # ownership: last parallel action moving a joint owns it;
        # sequential owns the rest
        owner = {}
        for joint in JOINTS:
            owner[joint] = 0
            for ai in range(1, len(actions)):
                if joint in moved[ai]:
                    owner[joint] = ai
        conflicts = [j for j in JOINTS
                     if sum(j in m for m in moved) > 1]
        conflicts_all.append({"segment": seg_idx, "actions": actions,
                              "conflict_joints": conflicts,
                              "owner_action_by_joint": {
                                  j: actions[owner[j]] for j in conflicts}})
        fractions = sorted({round(kf["t"] / segment_s, 6)
                            for sc in scenes for kf in sc["keyframes"]})
        for f in fractions:
            angles = {}
            per_action = [_angles_at(sc["keyframes"], f * segment_s)
                          for sc in scenes]
            for joint in JOINTS:
                val = float(per_action[owner[joint]].get(joint, 0.0))
                if val != 0.0:
                    angles[joint] = val
            keyframes.append({"t": round(t0 + f * segment_s, 6),
                              "angles": angles,
                              "segment_action": seg["sequential"],
                              "parallel_actions": list(seg["parallel"])})
        t0 += segment_s
    merged = []
    for kf in keyframes:
        if merged and merged[-1]["t"] == kf["t"]:
            merged[-1] = kf
        else:
            merged.append(kf)
    base = parse_instruction(plan["actions"][0], fps=fps)
    return {**base, "instruction": text, "action": plan["actions"][0],
            "compound_actions": plan["actions"],
            "parallel_plan": plan["segments"],
            "ownership_conflicts": conflicts_all,
            "duration_s": t0, "keyframes": merged}

def signature_ranges(frames, joints=("shoulder_r", "spine", "elbow_r",
                                     "shoulder_l")):
    out = {}
    for joint in joints:
        vals = [float(f["angles"].get(joint, 0.0)) for f in frames]
        out[joint] = float(max(vals) - min(vals)) if vals else 0.0
    return out

# ---- 6. JEPA-style linear latent predictor ----
LATENT_DIM = 8

class LatentPredictor:
    """PCA context/target encoder + ridge latent predictor per horizon.

    JEPA-style architecture only: shared linear encoder, target latent
    from the same encoder (stop-gradient by closed-form construction),
    predictor in latent space, decoder used only for decoded-MSE
    reporting. Not JEPA, not a neural network.
    """
    def __init__(self, latent_dim=LATENT_DIM, lam=1.0):
        self.latent_dim = latent_dim
        self.lam = lam

    def fit_encoder(self, X):
        self.mean_ = X.mean(axis=0)
        _, _, vt = np.linalg.svd(X - self.mean_, full_matrices=False)
        self.components_ = vt[:self.latent_dim]  # (8, D)
        return self

    def encode(self, X):
        return (X - self.mean_) @ self.components_.T

    def decode(self, Z):
        return Z @ self.components_ + self.mean_

    def fit_predictors(self, series_list, splits, horizons=HORIZONS):
        """series_list/splits: parallel lists (train origins per series)."""
        self.predictors_ = {}
        for h in horizons:
            X, Y = [], []
            for series, split in zip(series_list, splits):
                Z = self.encode(series)
                for t in range(1, split - h):
                    X.append(np.concatenate([[1.0], Z[t], Z[t] - Z[t - 1]]))
                    Y.append(Z[t + h])
            if not X:
                self.predictors_[h] = None
                continue
            X = np.array(X); Y = np.array(Y)
            A = X.T @ X + self.lam * np.eye(X.shape[1])
            A[0, 0] -= self.lam
            self.predictors_[h] = np.linalg.solve(A, X.T @ Y)
        return self

    def predict_latent(self, series, t, h):
        Z = self.encode(series[t - 1:t + 1])
        feat = np.concatenate([[1.0], Z[1], Z[1] - Z[0]])
        return feat @ self.predictors_[h]

    def parameter_counts(self):
        enc = int(self.mean_.size + self.components_.size)
        pred = {str(h): (int(w.size) if w is not None else None)
                for h, w in self.predictors_.items()}
        return {"encoder_mean": int(self.mean_.size),
                "encoder_components": int(self.components_.size),
                "encoder_total": enc,
                "predictor_per_horizon": pred,
                "total_one_horizon": enc + next(v for v in pred.values() if v),
                "imported": 0}

def latent_evaluate(model, series, split, horizons=HORIZONS):
    """Decoded MSE + latent MSE + collapse checks on test origins."""
    Z = model.encode(series)
    out = {}
    rng = np.random.default_rng(7)
    for h in horizons:
        origins = [t for t in range(max(split, 4), len(series) - h)]
        if not origins or model.predictors_.get(h) is None:
            out[str(h)] = {"decoded_mse": None, "latent_mse": None,
                           "latent_mse_shuffled_control": None,
                           "predicted_latent_variance_per_dim": None,
                           "predicted_latent_effective_rank": None,
                           "n_origins": 0}
            continue
        dec_errs, lat_errs, shuffled_errs, pred_z = [], [], [], []
        targets = np.array([Z[t + h] for t in origins])
        shuffled = targets[rng.permutation(len(targets))]
        for i, t in enumerate(origins):
            zp = model.predict_latent(series, t, h)
            pred_z.append(zp)
            dec_errs.append(np.mean((model.decode(zp) - series[t + h]) ** 2))
            lat_errs.append(np.mean((zp - Z[t + h]) ** 2))
            shuffled_errs.append(np.mean((zp - shuffled[i]) ** 2))
        pred_z = np.array(pred_z)
        cov = np.cov(pred_z.T)
        eig = np.maximum(np.linalg.eigvalsh(cov), 0)
        eff_rank = float(eig.sum() ** 2 / np.sum(eig ** 2)) if eig.sum() else 0.0
        out[str(h)] = {
            "decoded_mse": float(np.mean(dec_errs)),
            "latent_mse": float(np.mean(lat_errs)),
            "latent_mse_shuffled_control": float(np.mean(shuffled_errs)),
            "predicted_latent_variance_per_dim":
                [float(v) for v in pred_z.var(axis=0)],
            "predicted_latent_effective_rank": eff_rank,
            "n_origins": len(origins)}
    return out

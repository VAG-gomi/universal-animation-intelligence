"""Race49: biomechanics observer + Laban intention retrieval
+ spacing-grammar progress on goal rig (domain step 3).
Protocol RACE49_PROTOCOL.md pre-registered sha 76c9c5cf.
Exam A goal-conditioned: goal keyframe rig state given
(declared). Base = race48 linear_goal; only progress u(t)
differs. Biomechanics/Laban observers only, never a gate."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race36.run import metrics
from uai.race47.run import (G, K, ANCHORS, features, kmeans,
                            assign, rig_for_anchor, fast_warp)
from uai.race48.run import state_to_flow, flow_spacing

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race49")
EPS = 1e-9

def progress_curve(states):
    """states (63,48) -> (61,) cumulative movement fraction
    t=2..62, monotone, u[0]=0, u[-1]=1. Holds flat, hits steep."""
    seg = states[2:63]
    step = np.abs(np.diff(seg, axis=0)).mean(1)      # (60,)
    cum = np.concatenate([[0.0], np.cumsum(step)])
    total = cum[-1]
    if total < EPS:
        return np.arange(61) / 60.0
    return cum / total

def laban_features(states):
    """Seed snapshots t=0..2 + goal displacement only.
    Returns fixed-length feature vector (see protocol)."""
    y0, g = states[2], states[62]
    disp = g - y0
    piv = disp.reshape(K, 4)[:, :2]                  # (K,2)
    seed_vel = (states[2] - states[1]).reshape(K, 4)[:, :2]
    seed_vel0 = (states[1] - states[0]).reshape(K, 4)[:, :2]
    accel = seed_vel - seed_vel0
    weight = np.log1p(np.linalg.norm(accel, axis=1).mean())
    seed_speed = np.linalg.norm(seed_vel, axis=1).mean()
    goal_mag = np.linalg.norm(piv, axis=1).mean()
    time_p = seed_speed / (goal_mag + 1.0)
    direct = (np.linalg.norm(piv.mean(0)) /
              (goal_mag + EPS))
    flow_p = np.log1p(np.linalg.norm(seed_vel, axis=1).std())
    d = disp.reshape(K, 4)
    mags = np.log1p(np.abs(d).mean(0))               # 4 groups
    com = piv.mean(0) / 100.0
    return np.concatenate([[weight, time_p, direct, flow_p],
                           mags, com])

def biomech(states61):
    """Observer only. states61 (61,48) t=2..62."""
    piv = states61.reshape(len(states61), K, 4)[:, :, :2]
    com = piv.mean(1)                                # (61,2)
    vel = np.diff(com, axis=0)
    acc = np.diff(vel, axis=0)
    jerk = np.abs(np.diff(states61, n=3, axis=0)).mean()
    ang = states61[:, 2::4]; ls = states61[:, 3::4]
    viol = float(((np.abs(ang) > np.deg2rad(30)) |
                  (np.exp(ls) < 0.7) | (np.exp(ls) > 1.4)).mean())
    piv_speed = np.linalg.norm(np.diff(piv, axis=0), axis=2).mean(1)
    ang_speed = np.abs(np.diff(ang, axis=0)).mean(1)
    lag, best = 0, -2.0
    for L in range(-5, 6):
        if L < 0:
            a, b = piv_speed[:L], ang_speed[-L:]
        elif L > 0:
            a, b = piv_speed[L:], ang_speed[:-L]
        else:
            a, b = piv_speed, ang_speed
        if a.std() > EPS and b.std() > EPS:
            c = float(np.corrcoef(a, b)[0, 1])
            if c > best:
                best, lag = c, L
    return {
        "com_path": float(np.linalg.norm(vel, axis=1).sum()),
        "com_peak_speed": float(np.linalg.norm(vel, axis=1).max()),
        "momentum_change": float(np.linalg.norm(acc, axis=1).sum()),
        "jerk_cost": float(jerk),
        "joint_violation_frac": viol,
        "secondary_lag": int(lag),
        "secondary_lag_corr": round(best, 4) if best > -2 else None,
    }

def traj_with_progress(y0, g, u):
    """u (61,) -> (61,48) states t=2..62."""
    return y0[None] + u[:, None] * (g - y0)[None]

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE49_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "exam": "A goal-conditioned; goal keyframe rig state "
                   "given (declared); spacing-grammar progress "
                   "retrieved by Laban intention 1-NN; "
                   "biomechanics observer only; anatomy UNKNOWN",
           "external_intelligence_in_loop": False, "folds": {}}
    arms = ("grammar_goal", "linear_goal", "mean_grammar",
            "shuffled_grammar", "copy", "oracle_rig")
    idle_vid = None
    for held in LOOPS:
        train = [n for n in LOOPS if n != held]
        Xtr = []
        for n in train:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                Xtr.append(feat[fg])
        C = kmeans(np.concatenate(Xtr))
        rig = {}
        for n in LOOPS:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                lab = assign(feat, fg, C)
                rig[(n, a)] = (lab, fg) + rig_for_anchor(
                    cache[(n, a)], lab, fg)
        train_segs = [(n, a) for n in train for a in ANCHORS]
        train_curves = [progress_curve(rig[s][2])
                        for s in train_segs]
        train_feats = np.stack([laban_features(rig[s][2])
                                for s in train_segs])
        mu, sd = train_feats.mean(0), train_feats.std(0) + EPS
        train_z = (train_feats - mu) / sd
        mean_curve = np.mean(train_curves, axis=0)
        mean_curve = np.maximum.accumulate(mean_curve)
        mean_curve = mean_curve / mean_curve[-1]
        warp_mae = {k: [] for k in arms}
        state_rmse = {k: [] for k in arms if k != "copy"}
        sp_ratio = {k: [] for k in arms if k != "copy"}
        sp_corr = {k: [] for k in arms if k != "copy"}
        bio = {k: [] for k in arms if k != "copy"}
        bio_actual, nn_dist, far_dist, retrieved = [], [], [], []
        goal_err = []
        for a in ANCHORS:
            lab, fg, states = rig[(held, a)][:3]
            y0, g = states[2], states[62]
            hz = (laban_features(states) - mu) / sd
            dist = np.linalg.norm(train_z - hz[None], axis=1)
            nn, far = int(np.argmin(dist)), int(np.argmax(dist))
            nn_dist.append(float(dist[nn]))
            far_dist.append(float(dist[far]))
            retrieved.append(f"{train_segs[nn][0]}@{train_segs[nn][1]}")
            curves = {
                "grammar_goal": train_curves[nn],
                "linear_goal": np.arange(61) / 60.0,
                "mean_grammar": mean_curve,
                "shuffled_grammar": train_curves[far],
            }
            traj = {k: traj_with_progress(y0, g, u)
                    for k, u in curves.items()}
            traj["oracle_rig"] = states[2:63]
            seed = panels[held][a + 2]
            actual = panels[held][a + 3:a + 63].astype(np.float32)
            disp = cache[(held, a)] - cache[(held, a)][2][None]
            actual_sp = flow_spacing(disp[2:63], fg)
            bio_actual.append(biomech(states[2:63]))
            goal_err.append(float(np.abs(
                traj["grammar_goal"][-1] - g).mean()))
            for name, tr in traj.items():
                gen_states = tr[1:]              # t=3..62
                state_rmse[name].append(float(np.sqrt(np.mean(
                    (gen_states - states[3:63]) ** 2))))
                flow = state_to_flow(gen_states, lab, fg)
                gen = np.stack([fast_warp(
                    seed, flow[t].reshape(G, G, 2)).astype(np.float32)
                    for t in range(60)])
                warp_mae[name].append(float(np.abs(gen - actual).mean()))
                gen_sp = flow_spacing(
                    np.concatenate([np.zeros((1, G * G, 2)), flow]), fg)
                sp_ratio[name].append(float(gen_sp.mean() /
                                            max(actual_sp.mean(), EPS)))
                if gen_sp.std() > EPS and actual_sp.std() > EPS:
                    sp_corr[name].append(float(np.corrcoef(
                        actual_sp, gen_sp)[0, 1]))
                bio[name].append(biomech(tr))
                if held == "idle" and a == 0 and name in (
                        "grammar_goal", "linear_goal"):
                    if name == "grammar_goal":
                        idle_grammar = gen
                    else:
                        idle_linear = gen
            warp_mae["copy"].append(float(np.abs(
                seed.astype(np.float32)[None] - actual).mean()))
            if held == "idle" and a == 0:
                idle_vid = (panels[held][3:63], idle_grammar,
                            idle_linear, seed)
        def bio_mean(rows):
            keys = rows[0].keys()
            out = {}
            for k in keys:
                vals = [r[k] for r in rows if r[k] is not None]
                out[k] = round(float(np.mean(vals)), 4) if vals else None
            return out
        fold = {
            "warp_mae": {k: round(float(np.mean(v)), 4)
                         for k, v in warp_mae.items()},
            "rig_state_rmse": {k: round(float(np.mean(v)), 4)
                               for k, v in state_rmse.items()},
            "spacing_ratio": {k: round(float(np.mean(v)), 4)
                              for k, v in sp_ratio.items()},
            "spacing_corr": {k: (round(float(np.mean(v)), 4)
                                 if v else None)
                             for k, v in sp_corr.items()},
            "biomech": {k: bio_mean(v) for k, v in bio.items()},
            "biomech_actual": bio_mean(bio_actual),
            "nn_dist": round(float(np.mean(nn_dist)), 4),
            "farthest_dist": round(float(np.mean(far_dist)), 4),
            "retrieved": retrieved,
            "goal_error_mean_abs": round(float(np.mean(goal_err)), 8),
        }
        res["folds"][held] = fold
        print(held, json.dumps(fold["warp_mae"]),
              "sp_ratio", fold["spacing_ratio"]["grammar_goal"],
              "sp_corr", fold["spacing_corr"], flush=True)
    def mean_of(section, key):
        return round(float(np.mean(
            [res["folds"][h][section][key] for h in LOOPS])), 4)
    res["mean"] = {
        "warp_mae": {k: mean_of("warp_mae", k) for k in arms},
        "rig_state_rmse": {k: mean_of("rig_state_rmse", k)
                           for k in arms if k != "copy"},
        "spacing_ratio": {k: mean_of("spacing_ratio", k)
                          for k in arms if k != "copy"},
        "spacing_corr": {k: mean_of("spacing_corr", k)
                         for k in arms if k != "copy"},
        "nn_dist": round(float(np.mean(
            [res["folds"][h]["nn_dist"] for h in LOOPS])), 4),
        "farthest_dist": round(float(np.mean(
            [res["folds"][h]["farthest_dist"] for h in LOOPS])), 4),
        "goal_error_mean_abs": round(float(np.mean(
            [res["folds"][h]["goal_error_mean_abs"]
             for h in LOOPS])), 8),
    }
    # biomech mean across folds per arm + actual
    bio_keys = res["folds"][LOOPS[0]]["biomech_actual"].keys()
    def fold_bio_mean(get):
        out = {}
        for bk in bio_keys:
            vals = [get(h)[bk] for h in LOOPS if get(h)[bk] is not None]
            out[bk] = round(float(np.mean(vals)), 4) if vals else None
        return out
    res["mean"]["biomech"] = {
        k: fold_bio_mean(lambda h, k=k: res["folds"][h]["biomech"][k])
        for k in arms if k != "copy"}
    res["mean"]["biomech_actual"] = fold_bio_mean(
        lambda h: res["folds"][h]["biomech_actual"])
    m = res["mean"]; wm = m["warp_mae"]
    viol = m["biomech"]["grammar_goal"]["joint_violation_frac"]
    bars = {
        "B1_grammar_lt_linear": bool(wm["grammar_goal"] < wm["linear_goal"]),
        "B2_grammar_lt_shuffled": bool(
            wm["grammar_goal"] < wm["shuffled_grammar"]),
        "B3_grammar_lt_mean": bool(
            wm["grammar_goal"] < wm["mean_grammar"]),
        "B4_grammar_lt_copy": bool(wm["grammar_goal"] < wm["copy"]),
        "B5_spacing_ratio_in_0.5_1.5": bool(
            0.5 <= m["spacing_ratio"]["grammar_goal"] <= 1.5),
        "B6_spacing_corr_gt_linear": bool(
            m["spacing_corr"]["grammar_goal"] >
            m["spacing_corr"]["linear_goal"]),
        "B7_violations_lt_0.05_goal_reached": bool(
            viol < 0.05 and m["goal_error_mean_abs"] < 1e-6),
    }
    res["bars"] = bars
    res["grammar_examA_pass"] = bool(
        bars["B1_grammar_lt_linear"] and
        bars["B2_grammar_lt_shuffled"] and
        bars["B4_grammar_lt_copy"] and
        bars["B5_spacing_ratio_in_0.5_1.5"] and
        bars["B6_spacing_corr_gt_linear"] and
        bars["B7_violations_lt_0.05_goal_reached"])
    res["kill_triggered"] = bool(
        not bars["B1_grammar_lt_linear"] and
        not bars["B2_grammar_lt_shuffled"])
    res["step3_free_unseen_pass"] = False
    res["likeness"] = "UNKNOWN - owner eyes"
    actual, grammar_gen, linear_gen, seed = idle_vid
    vid = np.concatenate([actual,
        np.clip(np.round(grammar_gen), 0, 255).astype(np.uint8),
        np.clip(np.round(linear_gen), 0, 255).astype(np.uint8),
        np.repeat(seed[None], 60, 0)], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_grammar_vs_linear_vs_copy_idle.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["idle_video_metrics"] = metrics(
        np.clip(grammar_gen, 0, 255), actual.astype(np.float32))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps({"mean": m, "bars": bars,
                      "grammar_examA_pass": res["grammar_examA_pass"],
                      "kill_triggered": res["kill_triggered"],
                      "runtime_s": res["runtime_s"]}, indent=1))

if __name__ == "__main__":
    main()

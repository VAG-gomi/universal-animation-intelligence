"""Race48: DMP goal test in race47 rig space (domain step 2).
Protocol RACE48_PROTOCOL.md pre-registered sha 58228e4b.
Race47 phase dropped (B6 FAIL); only phase-like variable is
DMP canonical progress s=exp(-3u), declared goal clock.
Exam A goal-conditioned: goal keyframe rig state given."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race36.run import metrics
from uai.race47.run import (G, K, ANCHORS, CENTRES, features,
                            kmeans, assign, rig_for_anchor,
                            fast_warp)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race48")
K_SPRING, D_DAMP, N_BASIS, LAM = 25.0, 10.0, 20, 0.1
DT = 1.0 / 60.0
CENTRES_S = np.exp(-3.0 * np.arange(N_BASIS) / (N_BASIS - 1))
_d = np.diff(CENTRES_S)
WIDTHS = 1.0 / (2.0 * np.concatenate([_d, _d[-1:]]) ** 2)

def basis(s):
    """(len(s), N_BASIS) normalised forcing design Phi."""
    psi = np.exp(-WIDTHS[None] * (s[:, None] - CENTRES_S[None]) ** 2)
    return psi * s[:, None] / np.maximum(psi.sum(1, keepdims=True), 1e-12)

def learn_forcing(segments):
    """segments: list of (61,48) states t=2..62. Returns (20,48) w.
    Weighted ridge, weight (g-y0)^2 per segment-dim."""
    u = np.arange(61) * DT
    Phi = basis(np.exp(-3.0 * u))            # (61,20)
    A = np.zeros((N_BASIS, N_BASIS, 48))
    b = np.zeros((N_BASIS, 48))
    for y in segments:
        y0, g = y[0], y[-1]
        vel = np.gradient(y, DT, axis=0)
        acc = np.gradient(vel, DT, axis=0)
        numer = acc - K_SPRING * (g - y) + D_DAMP * vel
        denom = g - y0
        wgt = denom ** 2                      # (48,)
        f_star = numer / np.where(np.abs(denom) < 1e-9, 1e-9, denom)
        # A[:,:,d] += wgt[d] * Phi^T Phi ; b[:,d] += wgt[d]*Phi^T f*
        PtP = Phi.T @ Phi
        A += PtP[:, :, None] * wgt[None, None, :]
        b += (Phi.T @ f_star) * wgt[None, :]
    w = np.zeros((N_BASIS, 48))
    for d in range(48):
        w[:, d] = np.linalg.solve(A[:, :, d] + LAM * np.eye(N_BASIS),
                                  b[:, d])
    return w

def dmp_rollout(y0, v0, g, w):
    """Returns (61,48) states u=0..1 (t=2..62). w=None: no forcing."""
    y, v = y0.copy(), v0.copy()
    out = [y.copy()]
    for i in range(60):
        u = i * DT
        f = basis(np.array([np.exp(-3.0 * u)]))[0] @ w \
            if w is not None else np.zeros(48)
        acc = K_SPRING * (g - y) - D_DAMP * v + (g - y0) * f
        v = v + acc * DT
        y = y + v * DT
        out.append(y.copy())
    return np.stack(out)

def state_to_flow(states, lab, fg):
    """states (T,48) -> flow (T,225,2) displacement vs seed."""
    T = len(states)
    flow = np.zeros((T, G * G, 2))
    for j in range(K):
        m = fg & (lab == j)
        if not m.any():
            continue
        X = CENTRES[m]
        cx = X.mean(0)
        dx = states[:, j * 4]; dy = states[:, j * 4 + 1]
        ang = states[:, j * 4 + 2]; ls = states[:, j * 4 + 3]
        c, s = np.cos(ang), np.sin(ang)
        # row-vector rotation A=[[c,s],[-s,c]] per t
        Xc = X - cx
        rot_x = Xc[None, :, 0] * c[:, None] - Xc[None, :, 1] * s[:, None]
        rot_y = Xc[None, :, 0] * s[:, None] + Xc[None, :, 1] * c[:, None]
        scale = np.exp(ls)[:, None]
        Yx = scale * rot_x + cx[0] + dx[:, None]
        Yy = scale * rot_y + cx[1] + dy[:, None]
        flow[:, m, 0] = Yx - X[None, :, 0]
        flow[:, m, 1] = Yy - X[None, :, 1]
    return flow

def flow_spacing(flow, fg):
    dl = flow[1:] - flow[:-1]
    return np.linalg.norm(dl[:, fg], axis=2).mean(1)

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE48_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "exam": "A goal-conditioned; goal keyframe rig state "
                   "given (declared); race47 phase dropped, DMP "
                   "canonical progress only; anatomy UNKNOWN",
           "external_intelligence_in_loop": False, "folds": {}}
    arms = ("dmp_goal", "dmp_shuffled_goal", "dmp_no_forcing",
            "linear_goal", "copy", "oracle_rig")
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
        w = learn_forcing([rig[(n, a)][2][2:63]
                           for n in train for a in ANCHORS])
        warp_mae = {k: [] for k in arms}
        state_rmse = {k: [] for k in arms if k != "copy"}
        sp_ratio, sp_corr, viol, tot, goal_err = [], [], 0, 0, []
        for a in ANCHORS:
            lab, fg, states, rig_f = rig[(held, a)][:4]
            y0, g = states[2], states[62]
            v0 = (states[2] - states[1]) * 60.0
            g_shuf = rig[(train[0], a)][2][62]
            traj = {
                "dmp_goal": dmp_rollout(y0, v0, g, w),
                "dmp_shuffled_goal": dmp_rollout(y0, v0, g_shuf, w),
                "dmp_no_forcing": dmp_rollout(y0, v0, g, None),
                "linear_goal": y0[None] + (g - y0)[None] *
                               (np.arange(61) * DT)[:, None],
                "oracle_rig": states[2:63],
            }
            seed = panels[held][a + 2]
            actual = panels[held][a + 3:a + 63].astype(np.float32)
            disp = cache[(held, a)] - cache[(held, a)][2][None]
            actual_sp = flow_spacing(disp[2:63], fg)
            for name, tr in traj.items():
                gen_states = tr[1:]              # t=3..62
                state_rmse[name].append(float(np.sqrt(np.mean(
                    (gen_states - states[3:63]) ** 2))))
                flow = state_to_flow(gen_states, lab, fg)
                gen = np.stack([fast_warp(
                    seed, flow[t].reshape(G, G, 2)).astype(np.float32)
                    for t in range(60)])
                warp_mae[name].append(float(np.abs(gen - actual).mean()))
                if name == "dmp_goal":
                    gen_sp = flow_spacing(
                        np.concatenate([np.zeros((1, G * G, 2)), flow]), fg)
                    sp_ratio.append(float(gen_sp.mean() /
                                          max(actual_sp.mean(), 1e-9)))
                    if gen_sp.std() > 0 and actual_sp.std() > 0:
                        sp_corr.append(float(np.corrcoef(
                            actual_sp, gen_sp)[0, 1]))
                    ang = gen_states[:, 2::4]; ls = gen_states[:, 3::4]
                    viol += int(((np.abs(ang) > np.deg2rad(30)) |
                                 (np.exp(ls) < 0.7) |
                                 (np.exp(ls) > 1.4)).sum())
                    tot += ang.size
                    goal_err.append(float(np.abs(tr[-1] - g).mean()))
                    if held == "idle" and a == 0:
                        idle_goal_gen = gen
                if name == "dmp_shuffled_goal" and held == "idle" and a == 0:
                    idle_shuf_gen = gen
            warp_mae["copy"].append(float(np.abs(
                seed.astype(np.float32)[None] - actual).mean()))
            if held == "idle" and a == 0:
                idle_vid = (panels[held][3:63], idle_goal_gen,
                            idle_shuf_gen, seed)
        fold = {
            "warp_mae": {k: round(float(np.mean(v)), 4)
                         for k, v in warp_mae.items()},
            "rig_state_rmse": {k: round(float(np.mean(v)), 4)
                               for k, v in state_rmse.items()},
            "dmp_goal_spacing_ratio": round(float(np.mean(sp_ratio)), 4),
            "dmp_goal_spacing_corr": round(float(np.mean(sp_corr)), 4)
                                     if sp_corr else None,
            "joint_violation_frac": round(viol / max(tot, 1), 4),
            "goal_error_mean_abs": round(float(np.mean(goal_err)), 4),
        }
        res["folds"][held] = fold
        print(held, json.dumps(fold), flush=True)
    def mean_of(section, key):
        return round(float(np.mean(
            [res["folds"][h][section][key] for h in LOOPS])), 4)
    res["mean"] = {
        "warp_mae": {k: mean_of("warp_mae", k) for k in arms},
        "rig_state_rmse": {k: mean_of("rig_state_rmse", k)
                           for k in arms if k != "copy"},
        "dmp_goal_spacing_ratio": round(float(np.mean(
            [res["folds"][h]["dmp_goal_spacing_ratio"]
             for h in LOOPS])), 4),
        "dmp_goal_spacing_corr": round(float(np.mean(
            [res["folds"][h]["dmp_goal_spacing_corr"]
             for h in LOOPS])), 4),
        "joint_violation_frac": round(float(np.mean(
            [res["folds"][h]["joint_violation_frac"]
             for h in LOOPS])), 4),
        "goal_error_mean_abs": round(float(np.mean(
            [res["folds"][h]["goal_error_mean_abs"]
             for h in LOOPS])), 4),
    }
    m = res["mean"]; wm = m["warp_mae"]
    bars = {
        "B1_dmp_goal_lt_copy": bool(wm["dmp_goal"] < wm["copy"]),
        "B2_dmp_goal_lt_shuffled_goal": bool(
            wm["dmp_goal"] < wm["dmp_shuffled_goal"]),
        "B3_dmp_goal_lt_no_forcing": bool(
            wm["dmp_goal"] < wm["dmp_no_forcing"]),
        "B4_dmp_goal_lt_linear_goal": bool(
            wm["dmp_goal"] < wm["linear_goal"]),
        "B5_spacing_ratio_in_0.5_1.5": bool(
            0.5 <= m["dmp_goal_spacing_ratio"] <= 1.5),
        "B6_joint_violations_lt_0.05": bool(
            m["joint_violation_frac"] < 0.05),
    }
    res["bars"] = bars
    res["dmp_examA_pass"] = bool(bars["B1_dmp_goal_lt_copy"] and
        bars["B2_dmp_goal_lt_shuffled_goal"] and
        bars["B3_dmp_goal_lt_no_forcing"] and
        bars["B5_spacing_ratio_in_0.5_1.5"] and
        bars["B6_joint_violations_lt_0.05"])
    res["step3_free_unseen_pass"] = False
    res["likeness"] = "UNKNOWN - owner eyes"
    actual, goal_gen, shuf_gen, seed = idle_vid
    vid = np.concatenate([actual,
        np.clip(np.round(goal_gen), 0, 255).astype(np.uint8),
        np.clip(np.round(shuf_gen), 0, 255).astype(np.uint8),
        np.repeat(seed[None], 60, 0)], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_dmp_goal_vs_shuffled_goal_vs_copy_idle.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["idle_video_metrics"] = metrics(
        np.clip(goal_gen, 0, 255), actual.astype(np.float32))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps({"mean": m, "bars": bars,
                      "dmp_examA_pass": res["dmp_examA_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))

if __name__ == "__main__":
    main()

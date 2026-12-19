"""Race47: rig + phase observability (domain step 1).
Protocol RACE47_PROTOCOL.md pre-registered sha e94c9bef.
Unsupervised screen-cluster parts (anatomy UNKNOWN), similarity
transform per part fitted from snapshot flow, phase = timing
state from spacing. Observability only, no generation claim."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race36.run import metrics

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race47")
G, K, ANCHORS = 15, 12, [0, 15, 30, 45]
_qy, _qx = np.mgrid[0:G, 0:G]
CENTRES = np.stack([(_qx.ravel() + 0.5) * 32,
                    (_qy.ravel() + 0.5) * 32], 1).astype(np.float64)
PART_COLOURS = np.array([
    [255, 80, 80], [80, 255, 80], [80, 120, 255], [255, 200, 60],
    [255, 80, 255], [60, 255, 255], [255, 140, 40], [160, 255, 80],
    [120, 80, 255], [255, 80, 160], [80, 255, 180], [220, 220, 220]],
    np.uint8)

def cell_rgb01(panel):
    c = panel.reshape(G, 32, G, 32, 3).mean((1, 3)).reshape(-1, 3)
    return c / 255.0

def features(panel):
    """(225,5) position+colour; foreground mask colour norm>40."""
    rgb = cell_rgb01(panel)
    feat = np.concatenate([CENTRES / 480.0 * 2, rgb], 1)
    fg = np.linalg.norm(rgb * 255.0, axis=1) > 40
    return feat, fg

def kmeans(X, k=K, seed=47, iters=100):
    rng = np.random.default_rng(seed)
    C = X[rng.choice(len(X), k, replace=False)].copy()
    for _ in range(iters):
        lab = np.argmin(((X[:, None, :] - C[None]) ** 2).sum(2), 1)
        new = np.stack([X[lab == j].mean(0) if (lab == j).any()
                        else C[j] for j in range(k)])
        if np.allclose(new, C):
            C = new; break
        C = new
    return C

def assign(feat, fg, C):
    lab = np.full(G * G, -1, int)
    lab[fg] = np.argmin(((feat[fg][:, None, :] - C[None]) ** 2).sum(2), 1)
    return lab

def similarity(X, Y):
    """Row-vector similarity Y ~= s*(X-cx)@A + cy. Returns
    (pivot_disp, angle, log_scale, A, s, cx, cy)."""
    cx, cy = X.mean(0), Y.mean(0)
    Xc, Yc = X - cx, Y - cy
    U, S, Vt = np.linalg.svd(Xc.T @ Yc)
    A = U @ Vt
    if np.linalg.det(A) < 0:
        U[:, -1] *= -1; A = U @ Vt
    denom = float((Xc ** 2).sum())
    s = float(np.trace(A.T @ (Xc.T @ Yc)) / denom) if denom > 0 else 1.0
    s = max(s, 1e-6)
    angle = float(np.arctan2(A[0, 1], A[0, 0]))
    return cy - cx, angle, float(np.log(s)), A, s, cx, cy

def apply_sim(X, sim):
    _, _, _, A, s, cx, cy = sim
    return s * (X - cx) @ A + cy

def rig_for_anchor(F, lab, fg):
    """F (63,225,2) cumulative flow. Returns states (63,48),
    rig_flow (63,225,2) displacement vs panel2, global_flow,
    shuffled_flow, violations, unknown_parts.
    State rows before t=3 still computed (fit), scored t>=3."""
    disp = F - F[2][None]
    rng = np.random.default_rng(47)
    fg_idx = np.where(fg)[0]
    shuf_lab = lab.copy()
    shuf_lab[fg_idx] = lab[fg_idx][rng.permutation(len(fg_idx))]
    states = np.zeros((63, K * 4))
    rig_flow = np.zeros((63, G * G, 2))
    glob_flow = np.zeros_like(rig_flow)
    shuf_flow = np.zeros_like(rig_flow)
    viol = tot = 0
    unknown = 0
    for t in range(63):
        Y = CENTRES + disp[t]
        gsim = similarity(CENTRES[fg], Y[fg])
        glob_flow[t, fg] = apply_sim(CENTRES[fg], gsim) - CENTRES[fg]
        for j in range(K):
            m = fg & (lab == j)
            if m.sum() < 3:
                if t == 3:
                    unknown += 1
                sim = gsim
                rig_flow[t, m] = apply_sim(CENTRES[m], sim) - CENTRES[m]
                states[t, j * 4:(j + 1) * 4] = [gsim[0][0], gsim[0][1],
                                                gsim[1], gsim[2]]
                continue
            sim = similarity(CENTRES[m], Y[m])
            rig_flow[t, m] = apply_sim(CENTRES[m], sim) - CENTRES[m]
            states[t, j * 4:(j + 1) * 4] = [sim[0][0], sim[0][1],
                                            sim[1], sim[2]]
            if t >= 3:
                tot += 1
                if abs(sim[1]) > np.deg2rad(30) or not (
                        0.7 <= np.exp(sim[2]) <= 1.4):
                    viol += 1
        for j in range(K):
            m = fg & (shuf_lab == j)
            if m.sum() >= 3:
                sim = similarity(CENTRES[m], Y[m])
                shuf_flow[t, m] = apply_sim(CENTRES[m], sim) - CENTRES[m]
            else:
                shuf_flow[t, m] = apply_sim(CENTRES[m], gsim) - CENTRES[m]
    return states, rig_flow, glob_flow, shuf_flow, viol, tot, unknown

def spacing(F, fg):
    dl = np.zeros_like(F); dl[1:] = F[1:] - F[:-1]
    return np.linalg.norm(dl[:, fg], axis=2).mean(1)

def phase_of(s, mu, sd, dsd):
    z = (np.log(s + 0.05) - mu) / sd
    dz = np.zeros_like(z); dz[1:] = (z[1:] - z[:-1]) * sd / dsd
    return np.arctan2(dz, z)

def fast_warp(seed, flow15):
    """Backward warp own pixels, bilinear (cv2 remap equivalent
    of race35 warp_panel construction, faster)."""
    import cv2
    pf = cv2.resize(flow15.astype(np.float32), (480, 480),
                    interpolation=cv2.INTER_LINEAR)
    xs, ys = np.meshgrid(np.arange(480, dtype=np.float32),
                         np.arange(480, dtype=np.float32))
    return cv2.remap(seed, xs - pf[:, :, 0], ys - pf[:, :, 1],
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def overlay(seed, lab, fg, states_t, phi):
    img = (seed.astype(np.float32) * 0.45).astype(np.uint8)
    for idx in np.where(fg)[0]:
        j = lab[idx]
        if j < 0:
            continue
        cy, cx = divmod(int(idx), G)
        y0, x0 = cy * 32 + 12, cx * 32 + 12
        img[y0:y0 + 8, x0:x0 + 8] = PART_COLOURS[j]
    for j in range(K):
        px = int(np.clip(np.mean(CENTRES[fg & (lab == j), 0])
                         + states_t[j * 4], 0, 479)) \
            if (fg & (lab == j)).any() else 0
        py = int(np.clip(np.mean(CENTRES[fg & (lab == j), 1])
                         + states_t[j * 4 + 1], 0, 479)) \
            if (fg & (lab == j)).any() else 0
        img[max(py - 5, 0):py + 6, max(px - 5, 0):px + 6] = 255
    # phase bar bottom: position = (phi+pi)/2pi
    x = int((phi + np.pi) / (2 * np.pi) * 479)
    img[460:478, :] = 30
    img[460:478, max(x - 4, 0):x + 5] = [255, 255, 0]
    return img

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE47_PROTOCOL.md")).read()
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "exam": "observability only; oracle-state reconstruction "
                   "declared; anatomy UNKNOWN (screen clusters)",
           "external_intelligence_in_loop": False, "folds": {}}
    idle_vid = None
    for held in LOOPS:
        train = [n for n in LOOPS if n != held]
        # part centroids from training loops only
        Xtr = []
        for n in train:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                Xtr.append(feat[fg])
        C = kmeans(np.concatenate(Xtr))
        # rig states all loops/anchors under fold centroids
        rig = {}
        for n in LOOPS:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                lab = assign(feat, fg, C)
                rig[(n, a)] = (lab, fg) + rig_for_anchor(
                    cache[(n, a)], lab, fg)
        # phase training statistics
        logs, dlogs = [], []
        for n in train:
            for a in ANCHORS:
                s = spacing(cache[(n, a)], rig[(n, a)][1])
                logs.append(np.log(s[3:] + 0.05))
                dlogs.append(np.diff(np.log(s[2:] + 0.05)))
        mu = float(np.concatenate(logs).mean())
        sd = float(np.concatenate(logs).std()) or 1.0
        dsd = float(np.concatenate(dlogs).std()) or 1.0
        # phase-bin rig-delta means from training
        bin_sum = np.zeros((8, K * 4)); bin_n = np.zeros(8)
        for n in train:
            for a in ANCHORS:
                states = rig[(n, a)][2]
                phi = phase_of(spacing(cache[(n, a)], rig[(n, a)][1]),
                               mu, sd, dsd)
                for t in range(4, 62):
                    b = int((phi[t] + np.pi) / (2 * np.pi) * 8) % 8
                    bin_sum[b] += states[t + 1] - states[t]
                    bin_n[b] += 1
        bin_mean = bin_sum / np.maximum(bin_n[:, None], 1)
        perm = np.random.default_rng(47).permutation(8)
        # held scoring
        resid = {"rig": [], "global": [], "shuffled": []}
        warp_mae = {"rig": [], "oracle": [], "copy": []}
        pred_err = {"phase": [], "persistence": [], "shuffled_phase": []}
        viol = tot = unknown = 0
        for a in ANCHORS:
            lab, fg, states, rig_f, glob_f, shuf_f, v, tt, unk = \
                rig[(held, a)]
            viol += v; tot += tt; unknown += unk
            disp = cache[(held, a)] - cache[(held, a)][2][None]
            for name, fl in (("rig", rig_f), ("global", glob_f),
                             ("shuffled", shuf_f)):
                resid[name].append(float(np.sqrt(np.mean(
                    (fl[3:, fg] - disp[3:, fg]) ** 2))))
            seed = panels[held][a + 2]
            actual = panels[held][a + 3:a + 63].astype(np.float32)
            for name, fl in (("rig", rig_f), ("oracle", disp)):
                gen = np.stack([fast_warp(
                    seed, fl[t].reshape(G, G, 2)).astype(np.float32)
                    for t in range(3, 63)])
                warp_mae[name].append(float(np.abs(gen - actual).mean()))
                if held == "idle" and a == 0 and name == "rig":
                    idle_rig_gen = gen
            warp_mae["copy"].append(float(np.abs(
                seed.astype(np.float32)[None] - actual).mean()))
            phi = phase_of(spacing(cache[(held, a)], fg), mu, sd, dsd)
            for t in range(4, 62):
                b = int((phi[t] + np.pi) / (2 * np.pi) * 8) % 8
                true_d = states[t + 1] - states[t]
                pred_err["phase"].append(float(np.mean(
                    (bin_mean[b] - true_d) ** 2)))
                pred_err["persistence"].append(float(np.mean(
                    ((states[t] - states[t - 1]) - true_d) ** 2)))
                pred_err["shuffled_phase"].append(float(np.mean(
                    (bin_mean[perm[b]] - true_d) ** 2)))
            if held == "idle" and a == 0:
                idle_vid = (panels[held][3:63], idle_rig_gen, lab, fg,
                            states, phi, seed)
        fold = {
            "flow_resid_rmse_px": {k: round(float(np.mean(v)), 4)
                                   for k, v in resid.items()},
            "warp_mae": {k: round(float(np.mean(v)), 4)
                         for k, v in warp_mae.items()},
            "phase_pred_rmse": {k: round(float(np.sqrt(np.mean(v))), 4)
                                for k, v in pred_err.items()},
            "joint_violation_frac": round(viol / max(tot, 1), 4),
            "unknown_parts_mean": round(unknown / len(ANCHORS), 2),
            "fg_cells_mean": round(float(np.mean(
                [rig[(held, a)][1].sum() for a in ANCHORS])), 1),
        }
        res["folds"][held] = fold
        print(held, json.dumps(fold), flush=True)
    def mean_of(section, key):
        return round(float(np.mean(
            [res["folds"][h][section][key] for h in LOOPS])), 4)
    res["mean"] = {
        "flow_resid_rmse_px": {k: mean_of("flow_resid_rmse_px", k)
                               for k in ("rig", "global", "shuffled")},
        "warp_mae": {k: mean_of("warp_mae", k)
                     for k in ("rig", "oracle", "copy")},
        "phase_pred_rmse": {k: mean_of("phase_pred_rmse", k)
                            for k in ("phase", "persistence",
                                      "shuffled_phase")},
        "joint_violation_frac": round(float(np.mean(
            [res["folds"][h]["joint_violation_frac"]
             for h in LOOPS])), 4),
    }
    m = res["mean"]
    bars = {
        "B1_rig_resid_lt_0.7_global": bool(
            m["flow_resid_rmse_px"]["rig"]
            < 0.7 * m["flow_resid_rmse_px"]["global"]),
        "B2_rig_resid_lt_shuffled": bool(
            m["flow_resid_rmse_px"]["rig"]
            < m["flow_resid_rmse_px"]["shuffled"]),
        "B3_rig_warp_lt_copy": bool(
            m["warp_mae"]["rig"] < m["warp_mae"]["copy"]),
        "B4_rig_warp_lt_1.25_oracle": bool(
            m["warp_mae"]["rig"] < 1.25 * m["warp_mae"]["oracle"]),
        "B5_phase_lt_persistence": bool(
            m["phase_pred_rmse"]["phase"]
            < m["phase_pred_rmse"]["persistence"]),
        "B6_phase_lt_shuffled_phase": bool(
            m["phase_pred_rmse"]["phase"]
            < m["phase_pred_rmse"]["shuffled_phase"]),
        "B7_joint_violations_lt_0.05": bool(
            m["joint_violation_frac"] < 0.05),
    }
    res["bars"] = bars
    res["observability_pass"] = bool(
        bars["B1_rig_resid_lt_0.7_global"]
        and bars["B2_rig_resid_lt_shuffled"]
        and bars["B3_rig_warp_lt_copy"]
        and bars["B5_phase_lt_persistence"]
        and bars["B6_phase_lt_shuffled_phase"])
    res["step3_unseen_pass"] = False
    res["likeness"] = "UNKNOWN - owner eyes"
    # video idle actual | rig reconstruction | overlay | copy
    actual, rig_gen, lab, fg, states, phi, seed = idle_vid
    over = np.stack([overlay(seed, lab, fg, states[t], phi[t])
                     for t in range(3, 63)])
    vid = np.concatenate([actual,
        np.clip(np.round(rig_gen), 0, 255).astype(np.uint8),
        over, np.repeat(seed[None], 60, 0)], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1920x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_rig_vs_overlay_vs_copy_idle.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30]).save(os.path.join(OUT, "mid.png"))
    res["idle_video_metrics"] = metrics(
        np.clip(rig_gen, 0, 255), actual.astype(np.float32))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps({"mean": m, "bars": bars,
                      "observability_pass": res["observability_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))

if __name__ == "__main__":
    main()

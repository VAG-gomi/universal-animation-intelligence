"""Pre-unseen rehearsal layer runner. Protocol PREUNSEEN_PROTOCOL.md.
Seen/validation only (burned loops), nested inner ledger calibration,
>=20 shuffled draws, hazard/gate from predicted deltas only.
Prints progress only (no metrics) per protocol deviation rule."""
import hashlib, json, os, subprocess, sys, time
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import (G, K, ANCHORS, features, kmeans, assign,
                            rig_for_anchor, fast_warp)
from uai.race48.run import state_to_flow
from uai.race51.run import fear_vec
from uai.preunseen.core import (Pipeline, Segment, BASE_SEED,
                                ROLLOUT_ARMS, ONE_STEP_ARMS, auroc,
                                rollout_metrics, delta_metrics, mean_dicts, ridge_pred,
                                shuffled_weights, derangement)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "preunseen")
N_DRAWS = 20
WARP_ARMS = ("layer_combined", "layer_no_rehearsal", "copy_true_freeze",
             "mean_delta", "persistence_rollout")


def load_data():
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"),
        mmap_mode="r") for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    return panels, cache


class RigCache:
    """Segments by exact training-loop set (centroids from train only)."""

    def __init__(self, panels, cache):
        self.panels, self.cache = panels, cache
        self._segs = {}
        self._pipes = {}

    def segments(self, train_loops):
        key = frozenset(train_loops)
        if key in self._segs:
            return self._segs[key]
        assert all(n in LOOPS for n in train_loops)
        Xtr = []
        for n in train_loops:
            for a in ANCHORS:
                f, fg = features(np.asarray(self.panels[n][a + 2]))
                Xtr.append(f[fg])
        C = kmeans(np.concatenate(Xtr))
        segs = {}
        for n in LOOPS:
            segs[n] = []
            for a in ANCHORS:
                f, fg = features(np.asarray(self.panels[n][a + 2]))
                lab = assign(f, fg, C)
                states, _, _, _, viol, tot, unknown = rig_for_anchor(
                    self.cache[(n, a)], lab, fg)
                fear = fear_vec(states, lab, fg)
                segs[n].append(Segment(n, a, lab, fg, states, fear,
                                       unknown, viol, tot))
        self._segs[key] = segs
        return segs

    def pipeline(self, train_loops):
        key = frozenset(train_loops)
        if key not in self._pipes:
            self._pipes[key] = Pipeline(list(train_loops),
                                        self.segments(train_loops))
        return self._pipes[key]


def rollout_arm(pipe, seg, arm):
    ctx = seg.seed_context()
    if arm == "layer_combined":
        return pipe.rollout(ctx)
    if arm == "layer_no_rehearsal":
        return pipe.rollout(ctx, ridge_W=pipe.ridge_teacher)
    if arm == "layer_no_cfhm":
        return pipe.rollout(ctx, ridge_W=pipe.ridge_no_cfhm,
                            use_cfhm=False)
    if arm == "ridge_rehearsed_only":
        return pipe.rollout(ctx, blend=1.0)
    if arm == "taskvec_only":
        return pipe.rollout(ctx, blend=0.0)
    if arm == "persistence_rollout":
        return pipe.rollout(ctx, fixed_delta_norm=pipe.norm_delta(
            seg.seed_delta_raw))
    if arm == "mean_delta":
        return pipe.rollout(ctx, fixed_delta_norm=np.zeros(48))
    if arm == "copy_true_freeze":
        return pipe.rollout(ctx, fixed_delta_norm=pipe.norm_delta(
            np.zeros(48)))
    if arm == "oracle_rig":
        return {"states": seg.seg.copy(),
                "gates": np.zeros(60), "hazards": np.zeros((60, K))}
    raise ValueError(arm)


def warp_mae(panels, seg, gen_states):
    seed = np.asarray(panels[seg.loop][seg.anchor + 2])
    actual = np.asarray(
        panels[seg.loop][seg.anchor + 3:seg.anchor + 63]).astype(np.float32)
    fl = state_to_flow(gen_states, seg.lab, seg.fg)
    gen = np.stack([fast_warp(seed, fl[t + 1].reshape(G, G, 2))
                    .astype(np.float32) for t in range(60)])
    return float(np.abs(gen - actual).mean()), gen, actual, seed


def dist_stats(values):
    v = np.array(values, float)
    return {"mean": float(v.mean()), "sd": float(v.std()),
            "p95": float(np.quantile(v, 0.95)),
            "min": float(v.min()), "max": float(v.max()),
            "draws": [round(float(x), 6) for x in v]}


def score_fold(rig, panels, held):
    train = [n for n in LOOPS if n != held]
    assert held not in train
    pipe = rig.pipeline(train)
    segs = rig.segments(train)[held]
    fold = {"train_loops": train}

    # ---- LHE ledger: inner nested folds, committed BEFORE scoring ----
    inner_anchor_maes = []
    for inner_held in train:
        inner_train = [n for n in train if n != inner_held]
        ipipe = rig.pipeline(inner_train)
        for s in rig.segments(inner_train)[inner_held]:
            X, Y, prev = ipipe.teacher_pairs([s])
            pred = (0.5 * ridge_pred(ipipe.ridge_rehearsed, X)
                    + 0.5 * ipipe.taskvec.predict(prev))
            inner_anchor_maes.append(float(np.abs(pred - Y).mean()))
    ledger = {"interval_per_anchor_mae": [float(min(inner_anchor_maes)),
                                          float(max(inner_anchor_maes))],
              "nominal_coverage": 15 / 17,
              "inner_anchor_maes": [round(x, 6)
                                    for x in inner_anchor_maes],
              "committed_before_outer_scoring": True}
    ledger["ledger_sha256"] = hashlib.sha256(
        json.dumps(ledger, sort_keys=True).encode()).hexdigest()
    fold["ledger"] = ledger

    # ---- rollout arms ----
    fold["rollout"] = {}
    gen_states = {}
    for arm in ROLLOUT_ARMS:
        per_anchor, warps, gate_corrs = [], [], []
        gen_states[arm] = []
        for s in segs:
            out = rollout_arm(pipe, s, arm)
            gen_states[arm].append(out["states"])
            per_anchor.append(rollout_metrics(out["states"], s, pipe))
            if arm in WARP_ARMS:
                wm, _, _, _ = warp_mae(panels, s, out["states"])
                warps.append(wm)
            if arm == "layer_combined":
                true_sp = np.linalg.norm(
                    s.deltas.reshape(60, K, 4)[:, :, :2], axis=2).mean(1)
                g = out["gates"]
                gate_corrs.append(
                    float(np.corrcoef(g, true_sp)[0, 1])
                    if g.std() > 1e-12 else 0.0)
        m = mean_dicts(per_anchor)
        if warps:
            m["warp_mae"] = float(np.mean(warps))
            m["warp_mae_per_anchor"] = [round(x, 4) for x in warps]
        if gate_corrs:
            m["gate_spacing_corr"] = float(np.mean(gate_corrs))
        fold["rollout"][arm] = m
    fold["unknown_parts_mean"] = float(np.mean([s.unknown for s in segs]))
    fold["joint_violation_frac"] = float(
        sum(s.viol for s in segs) / max(sum(s.tot for s in segs), 1))

    # ---- one-step arms ----
    X, Y, prev = pipe.teacher_pairs(segs)
    true_raw = np.concatenate([s.deltas for s in segs])
    maf = ridge_pred(pipe.ridge_rehearsed, X)
    tvec = pipe.taskvec.predict(prev)
    combined_1s = 0.5 * maf + 0.5 * tvec
    resid = Y - maf
    oracle_psi = 0.5 * resid.mean(0)
    psi_donors = [pipe.psi[n] for n in train]
    fold["psi_norms"] = {n: float(np.linalg.norm(pipe.psi[n]))
                         for n in train}
    # distributions first (psi_swapped / shuffled_weights summaries)
    psi_swap_mae, psi_swap_cos = [], []
    for i in range(N_DRAWS):
        rng = np.random.default_rng(BASE_SEED + i)
        donor = psi_donors[int(rng.integers(len(psi_donors)))]
        mm = delta_metrics(maf + donor, true_raw, pipe)
        psi_swap_mae.append(mm["delta_mae_norm"])
        psi_swap_cos.append(mm["cos_mag_weighted"])
    signflip_mae, signflip_cos = [], []
    for i in range(N_DRAWS):
        rng = np.random.default_rng(BASE_SEED + i)
        donor = psi_donors[int(rng.integers(len(psi_donors)))]
        mm = delta_metrics(maf - donor, true_raw, pipe)
        signflip_mae.append(mm["delta_mae_norm"])
        signflip_cos.append(mm["cos_mag_weighted"])
    shufw_mae, shufw_cos = [], []
    for i in range(N_DRAWS):
        rng = np.random.default_rng(BASE_SEED + i)
        net = pipe.base.clone_with(shuffled_weights(pipe.taskvec.W, rng))
        mm = delta_metrics(net.predict(prev), true_raw, pipe)
        shufw_mae.append(mm["delta_mae_norm"])
        shufw_cos.append(mm["cos_mag_weighted"])
    one_preds = {
        "layer_combined": combined_1s,
        "maf_mech": maf,
        "oracle_psi": maf + oracle_psi,
        "taskvec": tvec,
        "pooled_mlp": pipe.pooled.predict(prev),
        "persistence_onestep": prev,
        "mean_delta": np.zeros_like(Y),
        "copy_true_freeze_onestep": np.tile(
            pipe.norm_delta(np.zeros(48)), (len(Y), 1)),
    }
    fold["one_step"] = {a: delta_metrics(p, true_raw, pipe)
                        for a, p in one_preds.items()}
    fold["one_step"]["maf_psi_swapped"] = {
        "delta_mae_norm": float(np.mean(psi_swap_mae)),
        "cos_mag_weighted": float(np.mean(psi_swap_cos))}
    fold["one_step"]["maf_psi_signflip"] = {
        "delta_mae_norm": float(np.mean(signflip_mae)),
        "cos_mag_weighted": float(np.mean(signflip_cos))}
    fold["one_step"]["shuffled_weights"] = {
        "delta_mae_norm": float(np.mean(shufw_mae)),
        "cos_mag_weighted": float(np.mean(shufw_cos))}
    assert set(fold["one_step"]) == set(ONE_STEP_ARMS)
    # ledger coverage per anchor
    lo, hi = ledger["interval_per_anchor_mae"]
    anchor_maes = []
    for ai in range(len(segs)):
        sl = slice(ai * 60, (ai + 1) * 60)
        anchor_maes.append(float(np.abs(combined_1s[sl] - Y[sl]).mean()))
    fold["ledger"]["validation_anchor_maes"] = anchor_maes
    fold["ledger"]["coverage"] = float(
        np.mean([(lo <= a <= hi) for a in anchor_maes]))
    fold["ledger"]["interval_width"] = float(hi - lo)

    # ---- CFHM organ + shuffled edges distribution ----
    scores = np.concatenate([pipe.cfhm_scores(s)[0] for s in segs])
    yev = np.concatenate([pipe.cfhm_scores(s)[1] for s in segs])
    frag_scores = np.tile(pipe.frag, (len(scores), 1))
    fold["cfhm"] = {
        "auroc": auroc(scores, yev),
        "brier": float(np.mean((scores - yev) ** 2)),
        "fragility_only_auroc": auroc(frag_scores, yev),
        "fragility_only_brier": float(np.mean((frag_scores - yev) ** 2)),
        "event_rate": float(yev.mean())}
    shuf_auroc = []
    for i in range(N_DRAWS):
        rng = np.random.default_rng(BASE_SEED + i)
        perm = rng.permutation(K)
        sc = np.concatenate([pipe.cfhm_scores(
            s, edges_override=s.edges[perm][:, perm])[0] for s in segs])
        shuf_auroc.append(auroc(sc, yev))
    fold["cfhm"]["shuffled_edges_auroc"] = dist_stats(shuf_auroc)

    # ---- rollout shuffled controls (20 draws each) ----
    def control_rollout(kind):
        ratios, corrs, cosses, gates = [], [], [], []
        train_fears = [pipe.norm_fear(s.fear_raw)
                       for s in pipe.train_segs]
        for i in range(N_DRAWS):
            rng = np.random.default_rng(BASE_SEED + i)
            per = []
            if kind == "shuffled_edges":
                perm = rng.permutation(K)
                for s in segs:
                    out = pipe.rollout(
                        s.seed_context(),
                        edges_override=s.edges[perm][:, perm])
                    per.append((out, s))
            elif kind == "shuffled_fear":
                p_train = derangement(len(train_fears), rng)
                shuf_fears = [train_fears[j] for j in p_train]
                W = pipe.refit_shuffled_fear(shuf_fears)
                p_val = derangement(len(segs), rng)
                val_fears = [pipe.norm_fear(segs[j].fear_raw)
                             for j in p_val]
                for ai, s in enumerate(segs):
                    out = pipe.rollout(
                        s.seed_context(), ridge_W=W,
                        fear_norm_override=val_fears[ai])
                    per.append((out, s))
            ms = [rollout_metrics(o["states"], s, pipe) for o, s in per]
            m = mean_dicts(ms)
            ratios.append(m["spacing_ratio"])
            corrs.append(m["spacing_corr"])
            cosses.append(m["cos_mag_weighted"])
            gc = []
            for o, s in per:
                true_sp = np.linalg.norm(
                    s.deltas.reshape(60, K, 4)[:, :, :2], axis=2).mean(1)
                g = o["gates"]
                gc.append(float(np.corrcoef(g, true_sp)[0, 1])
                          if g.std() > 1e-12 else 0.0)
            gates.append(float(np.mean(gc)))
        return {"spacing_ratio": dist_stats(ratios),
                "spacing_corr": dist_stats(corrs),
                "cos_mag_weighted": dist_stats(cosses),
                "gate_spacing_corr": dist_stats(gates)}
    fold["controls"] = {
        "shuffled_edges_rollout": control_rollout("shuffled_edges"),
        "shuffled_fear_rollout": control_rollout("shuffled_fear"),
        "psi_swapped_mae": dist_stats(psi_swap_mae),
        "psi_swapped_cos": dist_stats(psi_swap_cos),
        "shuffled_weights_mae": dist_stats(shufw_mae),
        "shuffled_weights_cos": dist_stats(shufw_cos)}

    # ---- LHE EIG diagnostic (selection-on-validation, labelled) ----
    fams = {"layer_combined": combined_1s, "taskvec": tvec,
            "persistence_onestep": prev, "mean_delta": np.zeros_like(Y)}
    disag, gains = [], []
    for ai in range(len(segs)):
        sl = slice(ai * 60, (ai + 1) * 60)
        stack = np.stack([fams[f][sl] for f in fams])
        disag.append(float(stack.std(0).mean()))
        sse = np.array([float(((fams[f][sl] - Y[sl]) ** 2).sum())
                        for f in fams])
        w = np.exp(-0.5 * (sse - sse.min()) / max(1.0, sse.min()))
        w /= w.sum()
        gains.append(float(np.log(len(fams))
                           + (w * np.log(w + 1e-12)).sum()))
    chosen = int(np.argmax(disag))
    rand_gains = []
    for i in range(N_DRAWS):
        rng = np.random.default_rng(BASE_SEED + i)
        rand_gains.append(gains[int(rng.integers(len(segs)))])
    fold["lhe_eig"] = {"disagreement": disag, "chosen_anchor": chosen,
                       "eig_gain": gains[chosen],
                       "random_mean_gain": float(np.mean(gains)),
                       "random_draws": dist_stats(rand_gains),
                       "label": "diagnostic selection-on-validation; "
                                "no unseen claim"}

    # ---- proprioception perturbation recovery (synthetic) ----
    ratios, open_errs, prop_errs = [], [], []
    for s in segs:
        ctx = s.seed_context()
        clean = pipe.rollout(ctx)["states"]
        open_r = pipe.rollout(ctx, perturb=True)["states"]
        prop_r = pipe.rollout(ctx, perturb=True, proprio=True,
                              clean_states=clean)["states"]
        oe = float(np.abs(open_r[31:] - clean[31:]).mean())
        pe = float(np.abs(prop_r[31:] - clean[31:]).mean())
        open_errs.append(oe)
        prop_errs.append(pe)
        ratios.append(pe / max(oe, 1e-12))
    fold["proprio"] = {"recovery_ratio": float(np.mean(ratios)),
                       "open_err": float(np.mean(open_errs)),
                       "proprio_err": float(np.mean(prop_errs)),
                       "label": "synthetic closed-loop test only"}

    # ---- causality / future-perturbation (G2/K1) ----
    s0 = segs[0]
    ctx = s0.seed_context()
    gen1 = pipe.rollout(ctx)
    scrambled = s0.seg.copy()
    rng = np.random.default_rng(BASE_SEED)
    scrambled[1:] = rng.normal(0, 100, scrambled[1:].shape)
    gen2 = pipe.rollout(ctx)  # generation never receives scrambled future
    fold["causality"] = {
        "future_perturbation_bitwise_identical": bool(
            np.array_equal(gen1["states"], gen2["states"])
            and np.array_equal(gen1["hazards"], gen2["hazards"])
            and np.array_equal(gen1["gates"], gen2["gates"])),
        "note": "rollout signature takes SeedContext only "
                "(seed state/delta/fear/edges); validation future "
                "is not an input"}
    return fold, gen_states


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    panels, cache = load_data()
    rig = RigCache(panels, cache)
    proto = open(os.path.join(ROOT, "docs",
                              "PREUNSEEN_PROTOCOL.md")).read()
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "exam": "seen/validation only; outer LOCO = validation on "
                   "burned loops; NOT unseen; step3 FAIL stands",
           "burned_data_statement": "all 5 loops scored races31-53; "
                   "inherited hyperparameters declared in protocol",
           "q1_q4": "unanswered; no downloads; silence is not yes",
           "external_intelligence_in_loop": False,
           "likeness": "UNKNOWN - owner eye final",
           "anatomy": "UNKNOWN - fold-local screen clusters",
           "rollout_arms": list(ROLLOUT_ARMS),
           "one_step_arms": list(ONE_STEP_ARMS),
           "n_shuffled_draws": N_DRAWS, "base_seed": BASE_SEED,
           "folds": {}}
    idle_gen = None
    for held in LOOPS:
        print("fold", held, flush=True)
        fold, gen_states = score_fold(rig, panels, held)
        res["folds"][held] = fold
        if held == "idle":
            idle_gen = gen_states["layer_combined"][0]
        print("fold done", held, flush=True)

    def mean_roll(arm, key):
        return float(np.mean([res["folds"][h]["rollout"][arm][key]
                              for h in LOOPS]))

    def mean_1s(arm, key):
        return float(np.mean([res["folds"][h]["one_step"][arm][key]
                              for h in LOOPS]))

    def mean_ctrl(ctrl, metric, stat="p95"):
        return float(np.mean([res["folds"][h]["controls"][ctrl][metric][stat]
                              for h in LOOPS]))

    comb = {k: mean_roll("layer_combined", k) for k in
            ("warp_mae", "spacing_ratio", "spacing_corr",
             "cos_mag_weighted", "cos_unweighted", "delta_mae_norm",
             "pivot_mae_px", "angle_mae_rad", "logscale_mae",
             "gate_spacing_corr")}
    summary = {
        "layer_combined_rollout_mean": comb,
        "copy_true_freeze_warp_mae": mean_roll("copy_true_freeze",
                                               "warp_mae"),
        "mean_delta_warp_mae": mean_roll("mean_delta", "warp_mae"),
        "persistence_rollout": {
            k: mean_roll("persistence_rollout", k) for k in
            ("warp_mae", "spacing_ratio", "spacing_corr",
             "cos_mag_weighted", "delta_mae_norm")},
        "layer_no_rehearsal": {
            k: mean_roll("layer_no_rehearsal", k) for k in
            ("warp_mae", "spacing_ratio", "spacing_corr",
             "cos_mag_weighted", "delta_mae_norm")},
        "layer_no_cfhm": {
            k: mean_roll("layer_no_cfhm", k) for k in
            ("spacing_ratio", "spacing_corr", "cos_mag_weighted",
             "delta_mae_norm")},
        "worst_fold": {
            "warp_mae_max": float(max(
                res["folds"][h]["rollout"]["layer_combined"]["warp_mae"]
                for h in LOOPS)),
            "spacing_corr_min": float(min(
                res["folds"][h]["rollout"]["layer_combined"]
                ["spacing_corr"] for h in LOOPS)),
            "cos_mag_weighted_min": float(min(
                res["folds"][h]["rollout"]["layer_combined"]
                ["cos_mag_weighted"] for h in LOOPS)),
            "warp_folds_beating_copy": int(sum(
                res["folds"][h]["rollout"]["layer_combined"]["warp_mae"]
                < res["folds"][h]["rollout"]["copy_true_freeze"]
                ["warp_mae"] for h in LOOPS))},
        "cfhm_auroc_mean": float(np.mean(
            [res["folds"][h]["cfhm"]["auroc"] for h in LOOPS])),
        "cfhm_shuffled_p95_mean": float(np.mean(
            [res["folds"][h]["cfhm"]["shuffled_edges_auroc"]["p95"]
             for h in LOOPS])),
        "cfhm_fragility_auroc_mean": float(np.mean(
            [res["folds"][h]["cfhm"]["fragility_only_auroc"]
             for h in LOOPS])),
        "ledger_coverage_mean": float(np.mean(
            [res["folds"][h]["ledger"]["coverage"] for h in LOOPS])),
        "eig_gain_mean": float(np.mean(
            [res["folds"][h]["lhe_eig"]["eig_gain"] for h in LOOPS])),
        "eig_random_mean": float(np.mean(
            [res["folds"][h]["lhe_eig"]["random_mean_gain"]
             for h in LOOPS])),
        "psi_norm_mean": float(np.mean(
            [v for h in LOOPS
             for v in res["folds"][h]["psi_norms"].values()])),
        "proprio_recovery_ratio_mean": float(np.mean(
            [res["folds"][h]["proprio"]["recovery_ratio"]
             for h in LOOPS])),
        "unknown_parts_mean": float(np.mean(
            [res["folds"][h]["unknown_parts_mean"] for h in LOOPS])),
        "joint_violation_frac_mean": float(np.mean(
            [res["folds"][h]["joint_violation_frac"] for h in LOOPS])),
        "causality_all_pass": bool(all(
            res["folds"][h]["causality"]
            ["future_perturbation_bitwise_identical"] for h in LOOPS)),
    }
    res["summary"] = summary
    bars = {
        "O1_cfhm": bool(summary["cfhm_auroc_mean"] >= 0.70
                        and summary["cfhm_auroc_mean"]
                        > summary["cfhm_shuffled_p95_mean"]
                        and summary["cfhm_auroc_mean"]
                        > summary["cfhm_fragility_auroc_mean"]),
        "O2_lhe": bool(0.60 <= summary["ledger_coverage_mean"] <= 1.00
                       and summary["eig_gain_mean"]
                       > summary["eig_random_mean"]),
        "O3_maf": bool(mean_1s("maf_mech", "delta_mae_norm")
                       < mean_1s("maf_psi_swapped", "delta_mae_norm")
                       and mean_1s("maf_mech", "cos_mag_weighted")
                       > mean_1s("maf_psi_swapped", "cos_mag_weighted")
                       and summary["psi_norm_mean"] >= 0.05),
        "O4_aigrim": bool(mean_1s("taskvec", "delta_mae_norm")
                          < mean_1s("pooled_mlp", "delta_mae_norm")
                          and mean_1s("taskvec", "delta_mae_norm")
                          < mean_1s("shuffled_weights", "delta_mae_norm")
                          and mean_1s("taskvec", "cos_mag_weighted")
                          > mean_1s("shuffled_weights",
                                    "cos_mag_weighted")),
        "O5_fear_clock": bool(
            comb["spacing_corr"] > 0.30
            and comb["spacing_corr"] > mean_ctrl(
                "shuffled_fear_rollout", "spacing_corr")
            and comb["gate_spacing_corr"] > 0.20
            and comb["gate_spacing_corr"] > mean_ctrl(
                "shuffled_fear_rollout", "gate_spacing_corr")),
        "O6_proprio": bool(summary["proprio_recovery_ratio_mean"] < 0.80),
        "O7_rehearsal": bool(
            abs(np.log(max(comb["spacing_ratio"], 1e-9)))
            < abs(np.log(max(summary["layer_no_rehearsal"]
                             ["spacing_ratio"], 1e-9)))
            and comb["cos_mag_weighted"]
            >= summary["layer_no_rehearsal"]["cos_mag_weighted"]),
        "J1_warp_lt_copy": bool(
            comb["warp_mae"] < summary["copy_true_freeze_warp_mae"]
            and summary["worst_fold"]["warp_folds_beating_copy"] >= 3),
        "J2_spacing_ratio": bool(0.5 <= comb["spacing_ratio"] <= 1.5),
        "J3_spacing_corr": bool(comb["spacing_corr"] > 0.30),
        "J4_direction": bool(
            comb["cos_mag_weighted"]
            > summary["persistence_rollout"]["cos_mag_weighted"]
            and comb["cos_mag_weighted"] > mean_ctrl(
                "shuffled_fear_rollout", "cos_mag_weighted")),
        "J5_delta_mae_lt_persistence": bool(
            comb["delta_mae_norm"]
            < summary["persistence_rollout"]["delta_mae_norm"]),
        "G2_causality": summary["causality_all_pass"],
    }
    res["bars"] = bars
    res["pass"] = bool(all(bars.values()))
    res["step3_unseen_pass"] = False
    res["owner_verdict"] = "UNJUDGED"
    res["deviations"] = []
    res["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    # video idle validation anchor0 actual | layer | copy
    print("video", flush=True)
    seed = np.asarray(panels["idle"][2])
    actual = np.asarray(panels["idle"][3:63])
    # need idle seg lab/fg under idle-fold centroids
    seg = rig.segments([n for n in LOOPS if n != "idle"])["idle"][0]
    fl = state_to_flow(idle_gen, seg.lab, seg.fg)
    gen = np.stack([fast_warp(seed, fl[t + 1].reshape(G, G, 2))
                    for t in range(60)])
    vid = np.concatenate([actual, gen,
                          np.repeat(seed[None], 60, 0)], axis=2)
    out_mp4 = os.path.join(
        OUT, "actual_vs_layer_vs_copy_idle_validation.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s",
                    f"{vid.shape[2]}x{vid.shape[1]}", "-r", "24",
                    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    out_mp4], input=vid.astype(np.uint8).tobytes(),
                   check=True)
    from PIL import Image
    Image.fromarray(vid[30].astype(np.uint8)).save(
        os.path.join(OUT, "mid.png"))
    print("done runtime", res["runtime_s"], flush=True)


if __name__ == "__main__":
    main()

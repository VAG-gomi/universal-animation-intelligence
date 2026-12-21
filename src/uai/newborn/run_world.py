"""Step2 world model scored run per WORLD_MODEL_STEP2_PROTOCOL.md.
Synthetic arm + real LOCO arm, calibration disjoint from scored,
controls by type, baselines beside every prediction number."""
import hashlib, json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.newborn.contracts import Chunk, Unknown
from uai.newborn.core import author_purpose
from uai.newborn.representation import (Record, encode_motion_data)
from uai.newborn.world import (SceneState, consistency, observe,
                               predict)
ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "world_model_step2")
HORIZONS = (1, 4, 8)
PREFIX = 16

# ---------- synthetic material ----------
def synth_traj(rng, T=32, K=12):
    t = np.linspace(0, 1, T)
    path = np.zeros((T, K, 2))
    fam = int(rng.integers(0, 3))
    for k in range(K):
        amp = rng.uniform(3, 16); ph = rng.uniform(0, 2.5)
        direction = rng.uniform(0, 2 * np.pi)
        u = np.array([np.cos(direction), np.sin(direction)])
        if fam == 0:      # excursion-return, fast out slow return
            s = np.sin(np.pi * t ** 0.7 + ph * 0.2)
        elif fam == 1:    # hold then move then hold
            s = np.clip((t - 0.3) / 0.4, 0, 1)
            s = s * s * (3 - 2 * s)
        else:             # opposed oscillation
            s = np.sin(2 * np.pi * t + ph) * (1 if k % 2 else -1)
        path[:, k] = amp * s[:, None] * u[None]
    path -= path[0]
    cents = rng.uniform(80, 400, (K, 2))
    return path, cents

def windows_from_path(path, starts):
    """Library windows: prefix path rel start, future disp rel start."""
    out = []
    for s in starts:
        if s + PREFIX - 1 + max(HORIZONS) >= len(path):
            continue
        lp = path[s:s + PREFIX] - path[s]
        fut = {h: path[s + PREFIX - 1 + h] - path[s]
               for h in HORIZONS}
        out.append((lp, fut))
    return out

def damped_cv(prefix_path, h):
    vel = np.zeros_like(prefix_path)
    vel[1:] = prefix_path[1:] - prefix_path[:-1]; vel[0] = vel[1]
    v = vel[-3:].mean(0); tau = 4.0
    return prefix_path[-1] + v * tau * (1 - np.exp(-h / tau)), v

def ensemble_pred(prefix_path, library, h):
    # reuse world.predict machinery via dummy calibration w=1
    rec = encode_motion_data(prefix_path, ("q", 0, 0),
                             np.zeros((prefix_path.shape[1], 2)))
    st = observe(rec)
    cal = {hh: {"w_ensemble": 1.0, "halfwidth_px": 1.0}
           for hh in HORIZONS}
    return predict(st, library, cal, h)["mean_disp_px"]

def calibrate(queries, library_for):
    """queries: list of (prefix_path, future_dict).
    library_for(i) -> library windows excluding query's source.
    Returns calibration dict + trivial persistence halfwidth."""
    cal, trivial = {}, {}
    for h in HORIZONS:
        errs_w = {w: [] for w in (0, .25, .5, .75, 1.0)}
        pers_err = []
        for i, (pre, fut) in enumerate(queries):
            damp, _ = damped_cv(pre, h)
            ens = ensemble_pred(pre, library_for(i), h)
            for w in errs_w:
                pred = (1 - w) * damp + w * ens
                errs_w[w].extend(np.linalg.norm(
                    pred - fut[h], axis=1).tolist())
            pers_err.extend(np.linalg.norm(
                pre[-1] - fut[h], axis=1).tolist())
        best_w = min(errs_w, key=lambda w: (np.mean(errs_w[w]), w))
        cal[h] = {"w_ensemble": float(best_w),
                  "halfwidth_px": float(max(0.5, np.percentile(
                      errs_w[best_w], 80)))}
        trivial[h] = float(np.percentile(pers_err, 80))
    return cal, trivial

def score_queries(queries, library, cal, trivial):
    """queries: (prefix_path, cents, future_dict, key)"""
    per_h = {}
    for h in HORIZONS:
        err, pers, cv, cover, widths, cos = [], [], [], [], [], []
        abst = 0
        for pre, cents, fut, key in queries:
            rec = encode_motion_data(pre, key, cents)
            st = observe(rec)
            p = predict(st, library, cal, h)
            if isinstance(p, Unknown):
                abst += 1; continue
            e = np.linalg.norm(p["mean_disp_px"] - fut[h], axis=1)
            err.extend(e.tolist())
            pers.extend(np.linalg.norm(pre[-1] - fut[h],
                                       axis=1).tolist())
            _, v = damped_cv(pre, h)
            cv.extend(np.linalg.norm(pre[-1] + v * h - fut[h],
                                     axis=1).tolist())
            cover.extend((e <= p["interval_halfwidth_px"]).tolist())
            widths.extend(p["interval_halfwidth_px"].tolist())
            actual_d = fut[h] - pre[-1]
            pred_d = p["mean_disp_px"] - pre[-1]
            for k in range(len(e)):
                if np.linalg.norm(actual_d[k]) >= 6:
                    cos.append(float(pred_d[k] @ actual_d[k] /
                               (np.linalg.norm(pred_d[k]) *
                                np.linalg.norm(actual_d[k]) + 1e-12)))
        per_h[h] = {
            "mean_err": float(np.mean(err)),
            "persistence_err": float(np.mean(pers)),
            "cv_err": float(np.mean(cv)),
            "ratio_vs_persistence": float(np.mean(err) /
                                          np.mean(pers)),
            "ratio_vs_cv": float(np.mean(err) / np.mean(cv)),
            "coverage80": float(np.mean(cover)),
            "median_halfwidth": float(np.median(widths)),
            "trivial_halfwidth": trivial[h],
            "direction_cos_median_ge6px": (float(np.median(cos))
                                           if cos else None),
            "direction_n": len(cos), "n_objects": len(err),
            "abstain_items": abst, "n_items": len(queries)}
    return per_h

# ---------- real material ----------
def real_segments():
    """LOCO folds: {held: [(loop,anchor,path60,cents)], train...}
    path = pivot disp frames3..62 rel frame3, K=12."""
    from uai.race21.learn import LOOPS
    from uai.race47.run import (ANCHORS, CENTRES, K, assign,
                                features, kmeans, rig_for_anchor)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    z = np.load(os.path.join(ROOT, "examples", "race40",
                             "flow_cache.npz"))
    cache = {(k.rsplit("_", 1)[0], int(k.rsplit("_", 1)[1])):
             z[k].reshape(63, -1, 2).astype(np.float64)
             for k in z.files}
    folds = {}
    for held in LOOPS:
        train = [n for n in LOOPS if n != held]
        Xtr = []
        for n in train:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                Xtr.append(feat[fg])
        C = kmeans(np.concatenate(Xtr))
        segs = {}
        for n in LOOPS:
            for a in ANCHORS:
                feat, fg = features(panels[n][a + 2])
                lab = assign(feat, fg, C)
                states = rig_for_anchor(cache[(n, a)], lab, fg)[0]
                disp = states[:, :K * 4].reshape(63, K, 4)[:, :, :2]
                path = disp[3:] - disp[3]
                cents = np.zeros((K, 2))
                for j in range(K):
                    m = fg & (lab == j)
                    cents[j] = CENTRES[m].mean(0) if m.any() \
                        else CENTRES.mean(0)
                segs[(n, a)] = (path, cents)
        folds[held] = (train, segs)
        print("fold", held, flush=True)
    return folds

def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    proto = open(os.path.join(
        ROOT, "docs", "WORLD_MODEL_STEP2_PROTOCOL.md")).read()
    rng = np.random.default_rng(20261219)
    results = {}

    # ----- synthetic arm -----
    cal_trajs = [synth_traj(np.random.default_rng(101 + i))
                 for i in range(24)]
    scored_trajs = [synth_traj(np.random.default_rng(202 + i))
                    for i in range(24)]
    def query_of(traj):
        path, cents = traj
        pre = path[:PREFIX]
        fut = {h: path[PREFIX - 1 + h] for h in HORIZONS}
        return pre, cents, fut
    cal_q = [(query_of(t)[0], query_of(t)[2]) for t in cal_trajs]
    cal_lib_all = []
    for path, _ in cal_trajs:
        cal_lib_all += windows_from_path(path, [0, 4, 8])
    # calibration library excludes own trajectory windows
    def synth_lib_for(i):
        lib = []
        for j, (path, _) in enumerate(cal_trajs):
            if j != i:
                lib += windows_from_path(path, [0, 4, 8])
        return lib
    cal_s, triv_s = calibrate(cal_q, synth_lib_for)
    scored_q = [(query_of(t)[0], t[1], query_of(t)[2],
                 ("synth", 0, i)) for i, t in enumerate(scored_trajs)]
    synth_scores = score_queries(scored_q, cal_lib_all, cal_s, triv_s)
    results["synthetic"] = {"calibration": {str(h): cal_s[h]
                                            for h in HORIZONS},
                            "scores": {str(h): synth_scores[h]
                                       for h in HORIZONS}}

    # ----- real arm LOCO -----
    folds = real_segments()
    real_per_fold, real_queries_all = {}, []
    # pooled scored queries need per-fold library/cal: score per fold
    fold_scores = {}
    for held, (train, segs) in folds.items():
        # calibration queries: train segments, library inner-LOCO
        cal_q_r, cal_src = [], []
        for n in train:
            for a in (0, 15, 30, 45):
                path, cents = segs[(n, a)]
                pre = path[:PREFIX]
                fut = {h: path[PREFIX - 1 + h] for h in HORIZONS}
                cal_q_r.append((pre, fut)); cal_src.append(n)
        def real_lib_for(i, train=train, segs=segs, cal_src=cal_src):
            lib = []
            for n in train:
                if n == cal_src[i]:
                    continue
                for a in (0, 15, 30, 45):
                    lib += windows_from_path(segs[(n, a)][0],
                                             range(0, 34, 3))
            return lib
        cal_r, triv_r = calibrate(cal_q_r, real_lib_for)
        library = []
        for n in train:
            for a in (0, 15, 30, 45):
                library += windows_from_path(segs[(n, a)][0],
                                             range(0, 34, 3))
        queries = []
        for a in (0, 15, 30, 45):
            path, cents = segs[(held, a)]
            pre = path[:PREFIX]
            fut = {h: path[PREFIX - 1 + h] for h in HORIZONS}
            queries.append((pre, cents, fut, (held, a, 3)))
        fold_scores[held] = {
            "calibration": {str(h): cal_r[h] for h in HORIZONS},
            "scores": {str(h): score_queries(
                queries, library, cal_r, triv_r)[h]
                for h in HORIZONS}}
    # pooled real: mean of fold means weighted equal items/fold
    pooled = {}
    for h in HORIZONS:
        fs = [fold_scores[f]["scores"][str(h)] for f in fold_scores]
        pooled[h] = {
            "mean_err": float(np.mean([f["mean_err"] for f in fs])),
            "persistence_err": float(np.mean(
                [f["persistence_err"] for f in fs])),
            "cv_err": float(np.mean([f["cv_err"] for f in fs])),
            "coverage80": float(np.mean([f["coverage80"]
                                         for f in fs])),
            "median_halfwidth": float(np.median(
                [f["median_halfwidth"] for f in fs])),
            "trivial_halfwidth": float(np.median(
                [f["trivial_halfwidth"] for f in fs])),
            "direction_n": int(sum(f["direction_n"] for f in fs)),
            "n_objects": int(sum(f["n_objects"] for f in fs))}
        pooled[h]["ratio_vs_persistence"] = \
            pooled[h]["mean_err"] / pooled[h]["persistence_err"]
        pooled[h]["ratio_vs_cv"] = pooled[h]["mean_err"] / \
            pooled[h]["cv_err"]
        cos_vals = [f["direction_cos_median_ge6px"] for f in fs
                    if f["direction_cos_median_ge6px"] is not None]
        pooled[h]["direction_cos_median_ge6px"] = \
            float(np.median(cos_vals)) if cos_vals else None
    results["real"] = {"per_fold": fold_scores,
                       "pooled": {str(h): pooled[h] for h in HORIZONS}}

    # ----- state / control checks (synthetic + probes) -----
    checks = {}
    path, cents = scored_trajs[0]
    pre = path[:PREFIX]
    pkt_up = author_purpose("reach_up", 0, confirmed_by_owner=True)
    pkt_dn = author_purpose("reach_down", 0, confirmed_by_owner=True)
    def record_with_goal(pkt):
        rec = encode_motion_data(pre, ("synth", 0, 0), cents,
                                 purpose=pkt)
        slots = dict(rec.slots)
        sem = dict(slots["semantic"])
        sem["target_disp"] = list(pkt.target_disp)
        slots["semantic"] = sem
        return Record(rec.key, slots, rec.provenance)
    rec = record_with_goal(pkt_up)
    st = observe(rec)
    # B1 serialize / corrupt / violations
    rt = SceneState.deserialize(st.serialize())
    checks["serialize_roundtrip"] = isinstance(rt, SceneState) \
        and rt.state_hash == st.state_hash
    checks["corrupt_unknown"] = isinstance(
        SceneState.deserialize(st.serialize()[:-6] + "xxxxxx"),
        Unknown)
    viol_path = pre.copy(); viol_path[:, 0] += np.linspace(
        0, 40, PREFIX)[:, None] * np.array([1.0, 0.0])
    viol_cents = cents.copy(); viol_cents[0] = [470.0, 240.0]
    vst = observe(encode_motion_data(viol_path, ("v", 0, 0),
                                     viol_cents))
    checks["planted_violation_flagged"] = (
        not vst.fields["constraints"][0]["safe_warp_ok"]
        and not vst.fields["constraints"][0]["panel_bounds_ok"]
        and any(e[0] == "constraint_violation" and e[1] == 0
                for e in vst.fields["events"]))
    checks["fields_present"] = all(
        k in st.fields for k in ("objects", "geometry", "poses",
        "motion", "camera", "events", "constraints",
        "uncertainty_px", "goal", "provenance"))
    # B2 locality: single-object swap
    swap_path = pre.copy()
    swap_path[:, 3] += np.linspace(0, 10, PREFIX)[:, None] \
        * np.array([1.0, -0.5])
    sst = observe(encode_motion_data(swap_path, ("synth", 0, 0),
                                     cents, purpose=pkt_up))
    # note: goal target absent here; compare untouched objects
    base = observe(encode_motion_data(pre, ("synth", 0, 0), cents,
                                      purpose=pkt_up))
    untouched = [k for k in range(12) if k != 3]
    checks["single_object_locality"] = bool(
        np.array_equal(base.fields["geometry"]["positions_px"]
                       [untouched],
                       sst.fields["geometry"]["positions_px"]
                       [untouched])
        and np.array_equal(base.fields["motion"]
                           ["velocity_px_frame"][untouched],
                           sst.fields["motion"]
                           ["velocity_px_frame"][untouched])
        and np.array_equal(base.fields["uncertainty_px"][untouched],
                           sst.fields["uncertainty_px"][untouched])
        and not np.array_equal(base.fields["geometry"]
                               ["positions_px"][3],
                               sst.fields["geometry"]
                               ["positions_px"][3]))
    # goal swap: history identical
    gst = observe(record_with_goal(pkt_dn))
    checks["goal_swap_locality"] = bool(
        np.array_equal(st.fields["geometry"]["positions_px"],
                       gst.fields["geometry"]["positions_px"])
        and np.array_equal(st.fields["motion"]["velocity_px_frame"],
                           gst.fields["motion"]["velocity_px_frame"])
        and st.fields["constraints"][0]["goal_distance_px"]
        != gst.fields["constraints"][0]["goal_distance_px"])
    checks["duplicate_identical"] = observe(rec).state_hash == \
        st.state_hash
    # B3 shuffles by type, synthetic scored set
    det = {"frames": 0, "part_labels": 0, "timestamps": 0,
           "clean_false_flag": 0}
    for i, (p, c) in enumerate(scored_trajs):
        pr = p[:PREFIX]
        clean_rec = encode_motion_data(pr, ("s", 0, i), c)
        clean_st = observe(clean_rec)
        if consistency(clean_rec)["verdict"] == "inconsistent":
            det["clean_false_flag"] += 1
        sh = pr.copy()
        idx = np.random.default_rng(500 + i).permutation(
            np.arange(1, PREFIX))
        sh[1:] = sh[idx]; sh = sh - sh[0]
        sh_rec = encode_motion_data(sh, ("s", 0, i), c)
        sh_st = observe(sh_rec)
        if consistency(sh_rec)["verdict"] == "inconsistent" or \
                sh_st.fields["uncertainty_px"].mean() > \
                clean_st.fields["uncertainty_px"].mean():
            det["frames"] += 1
        perm = np.random.default_rng(600 + i).permutation(12)
        pl_rec = encode_motion_data(pr[:, perm], ("s", 0, i), c)
        pl_st = observe(pl_rec)
        dist = np.linalg.norm(
            pl_st.fields["geometry"]["positions_px"]
            - clean_st.fields["geometry"]["positions_px"])
        if consistency(pl_rec)["verdict"] == "inconsistent" or \
                (dist > 1.0 and pl_st.fields["uncertainty_px"].mean()
                 > clean_st.fields["uncertainty_px"].mean()):
            det["part_labels"] += 1
        ts_rec = encode_motion_data(pr, ("s", 0, i), c)
        slots = dict(ts_rec.slots); temp = dict(slots["temporal"])
        temp["timestamps_s"] = list(reversed(temp["timestamps_s"]))
        slots["temporal"] = temp
        ts_rec2 = Record(ts_rec.key, slots, ts_rec.provenance)
        if consistency(ts_rec2)["verdict"] == "inconsistent":
            det["timestamps"] += 1
    checks["shuffle_detection_synth"] = det
    # B4 reversal + time scale
    rev = pre[::-1] - pre[-1]
    rst = observe(encode_motion_data(rev, ("r", 0, 0), cents))
    checks["reversal_velocity_differs"] = bool(not np.allclose(
        rst.fields["motion"]["velocity_px_frame"],
        base.fields["motion"]["velocity_px_frame"]))
    ts2 = observe(encode_motion_data(pre, ("t", 0, 0), cents,
                                     dt=2/12))
    checks["timescale_velocity_changes"] = bool(np.allclose(
        ts2.fields["motion"]["velocity_px_s"],
        base.fields["motion"]["velocity_px_s"] / 2))
    # B7 unknown probes
    u_rec = encode_motion_data(pre, ("u", 0, 0))  # no cents/purpose
    u_st = observe(u_rec)
    checks["unknown_propagation"] = bool(
        isinstance(u_st.fields["geometry"], Unknown)
        and isinstance(u_st.fields["goal"], Unknown)
        and isinstance(u_st.fields["constraints"][0]
                       ["goal_distance_px"], Unknown)
        and not isinstance(u_st.fields["motion"], Unknown))
    # B8 future swap: prefix identical, future differs -> identical
    fut_a = path.copy(); fut_b = path.copy(); fut_b[PREFIX:] += 30
    st_a = observe(encode_motion_data(fut_a[:PREFIX], ("f", 0, 0),
                                      cents))
    st_b = observe(encode_motion_data(fut_b[:PREFIX], ("f", 0, 0),
                                      cents))
    pred_a = predict(st_a, cal_lib_all, cal_s, 4)
    pred_b = predict(st_b, cal_lib_all, cal_s, 4)
    checks["future_swap_identical"] = bool(
        st_a.state_hash == st_b.state_hash
        and np.array_equal(pred_a["mean_disp_px"],
                           pred_b["mean_disp_px"]))
    # shuffled history prediction worse or uncertainty rise
    worse = 0
    for i, (p, c) in enumerate(scored_trajs):
        pr = p[:PREFIX]; fut4 = p[PREFIX - 1 + 4]
        clean_p = predict(observe(encode_motion_data(
            pr, ("s", 0, i), c)), cal_lib_all, cal_s, 4)
        sh = pr.copy()
        idx = np.random.default_rng(500 + i).permutation(
            np.arange(1, PREFIX))
        sh[1:] = sh[idx]; sh = sh - sh[0]
        sh_st = observe(encode_motion_data(sh, ("s", 0, i), c))
        sh_p = predict(sh_st, cal_lib_all, cal_s, 4)
        e_clean = np.linalg.norm(clean_p["mean_disp_px"] - fut4,
                                 axis=1).mean()
        e_sh = np.linalg.norm(sh_p["mean_disp_px"] - fut4,
                              axis=1).mean()
        if e_sh >= e_clean or sh_st.fields["uncertainty_px"].mean() \
                > observe(encode_motion_data(
                    pr, ("s", 0, i), c)).fields[
                        "uncertainty_px"].mean():
            worse += 1
    checks["shuffled_history_worse_or_uncertain"] = worse
    # B9 visual ablation
    v_rec = encode_motion_data(pre, ("synth", 0, 0), cents,
                               purpose=pkt_up,
                               visual={"identity": "corrupted"})
    checks["visual_ablation_identical"] = \
        observe(v_rec).state_hash == base.state_hash
    results["checks"] = checks

    # ----- bars -----
    def skill_ok(scores):
        return all(scores[h]["ratio_vs_persistence"] <= 0.85
                   and scores[h]["ratio_vs_cv"] <= 0.90
                   for h in (4, 8))
    def unc_ok(scores):
        return all(0.65 <= scores[h]["coverage80"] <= 0.95
                   and scores[h]["n_objects"] >= 40
                   for h in HORIZONS) \
            and scores[4]["median_halfwidth"] <= 24.0 \
            and scores[4]["median_halfwidth"] <= \
                scores[4]["trivial_halfwidth"] * 1.5 \
            and scores[1]["median_halfwidth"] < \
                scores[4]["median_halfwidth"] < \
                scores[8]["median_halfwidth"]
    bars = {
        "B1_fidelity": bool(checks["serialize_roundtrip"]
                            and checks["corrupt_unknown"]
                            and checks["planted_violation_flagged"]
                            and checks["fields_present"]),
        "B2_locality": bool(checks["single_object_locality"]
                            and checks["goal_swap_locality"]
                            and checks["duplicate_identical"]),
        "B3_shuffle_detection_synth": bool(
            det["frames"] == 24 and det["part_labels"] == 24
            and det["timestamps"] == 24
            and det["clean_false_flag"] <= 1),
        "B4_reversal_timescale": bool(
            checks["reversal_velocity_differs"]
            and checks["timescale_velocity_changes"]),
        "B5_skill_synth": bool(skill_ok(synth_scores)),
        "B5_skill_real": bool(skill_ok(pooled)),
        "B5_direction_synth": bool(all(
            synth_scores[h]["direction_n"] >= 10
            and synth_scores[h]["direction_cos_median_ge6px"] >= 0.5
            for h in (4, 8))),
        "B5_direction_real": bool(all(
            pooled[h]["direction_n"] >= 10
            and (pooled[h]["direction_cos_median_ge6px"] or 0) >= 0.5
            for h in (4, 8))),
        "B6_uncertainty_synth": bool(unc_ok(synth_scores)),
        "B6_uncertainty_real": bool(unc_ok(pooled)),
        "B7_unknown": bool(checks["unknown_propagation"]),
        "B8_causality": bool(checks["future_swap_identical"]
                             and worse >= 22),
        "B9_laws": bool(checks["visual_ablation_identical"]),
    }
    results.update({
        "protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
        "tier_declared": "PREDICTIVE",
        "bars": bars, "pass": bool(all(bars.values())),
        "claim_ceiling": "PREDICTIVE sentence on frozen set only "
            "if all bars pass; else FAIL kept. Not purpose/agency/"
            "acting/newborn learning; real arm same rig extraction; "
            "step3 unseen FAIL stands",
        "owner_verdict": "UNJUDGED", "likeness": "UNKNOWN",
        "anatomy": "UNKNOWN", "camera": "UNKNOWN (fixed panel "
            "assumption)", "runtime_s": round(time.time() - t0, 1)})
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"),
              indent=1, default=str)
    print(json.dumps({"bars": bars, "pass": results["pass"],
                      "synth": results["synthetic"]["scores"],
                      "real_pooled": results["real"]["pooled"],
                      "checks": checks}, indent=1, default=str))

if __name__ == "__main__":
    main()

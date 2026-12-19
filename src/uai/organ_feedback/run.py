"""Organ-feedback runner. Protocol docs/ORGAN_FEEDBACK_PROTOCOL.md."""
import hashlib, json, os, subprocess, sys, time
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import G
from uai.race48.run import state_to_flow
from uai.race47.run import fast_warp
from uai.preunseen.run import load_data, RigCache, warp_mae
from uai.preunseen.core import rollout_metrics, auroc, derangement
from uai.feedback_loop.core import rollout_theta, default_theta
from uai.organ_feedback.core import (OrganRefs, organ_loop, organ_verdicts,
                                     true_section_spacing, boundary_melt,
                                     clip_theta2, CAP)
from uai.race38.cora import CoraObserver

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "organ_feedback")
N_DRAWS = 20


def mean_ms(ms):
    return {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}


def arm_metrics(pipe, panels, seg, states, warp=True):
    m = rollout_metrics(states, seg, pipe)
    m["log_spacing_err"] = float(abs(np.log(max(m["spacing_ratio"], 1e-6))))
    if warp:
        wm, gen, actual, seed = warp_mae(panels, seg, states)
        m["warp_mae"] = wm
        m.update(boundary_melt(gen, actual))
    return m


def jepa_trust(train):
    """LOCO JEPA trust scalar from training-loop S_t contracts only."""
    from uai.race29.run import features, jepa
    feats = {}
    for c in train:
        ct = json.load(open(os.path.join(
            ROOT, "examples", "race29", f"S_t_{c}.json")))
        feats[c] = features(ct)
    jp = jepa([feats[c][:80] for c in train],
              [feats[c][80:] for c in train], epochs=100)
    h15 = jp["horizons"]["15"]
    trust = float(np.clip(h15["persistence_mse"]
                          / max(h15["jepa_decoded_mse"], 1e-9), 0, 1))
    return trust, {k: h15[k] for k in
                   ("jepa_decoded_mse", "persistence_mse")}


def cora_damping():
    c = CoraObserver()
    c.record("correction",
             "melted overshoot gain destroys identity third panel melted",
             "OWNER-RULED", verified=True, confidence=1.0)
    c.record("correction",
             "ghosting another video delta over frozen seed must reject",
             "OWNER-RULED", verified=True, confidence=1.0)
    recalled = c.recall("melted overshoot gain identity")
    return (0.5 if recalled else 1.0), len(recalled)


def validity(train_segs, refs, rng):
    """B0: spacing-reference score actual vs bad sections."""
    scores, y = [], []
    for s in train_segs:
        sec, _ = true_section_spacing(s)
        scores += list(-np.abs(np.log(np.maximum(sec, 1e-9)
                                      / refs.ref_spacing)))
        y += [1.0] * len(sec)
        seed = s.seg[0]
        bads = [np.repeat(s.seg[:1], 61, 0),
                seed + 2.5 * (s.seg - seed),
                seed + np.cumsum(s.deltas[rng.permutation(60)], 0)]
        # shuffled bad needs seed row prepended to 61 states
        bads[2] = np.vstack([seed, bads[2]])
        for b in bads:
            from uai.organ_feedback.core import section_spacing
            sec_b, _ = section_spacing(b, s)
            scores += list(-np.abs(np.log(np.maximum(sec_b, 1e-9)
                                          / refs.ref_spacing)))
            y += [0.0] * len(sec_b)
    scores, y = np.array(scores), np.array(y)
    shuf = [auroc(scores, y[rng.permutation(len(y))])
            for _ in range(N_DRAWS)]
    return float(auroc(scores, y)), float(np.quantile(shuf, 0.95))


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    panels, cache = load_data()
    rig = RigCache(panels, cache)
    proto = open(os.path.join(ROOT, "docs",
                              "ORGAN_FEEDBACK_PROTOCOL.md"), "rb").read()
    damping, n_recalled = cora_damping()
    res = {"protocol_sha256": hashlib.sha256(proto).hexdigest(),
           "cap": CAP, "n_draws": N_DRAWS,
           "feedback_source": "v1 full-stack organs (causal subset); "
               "identity scoring-only, efficiency cap-only, CORA "
               "verified-rule selector; no proxy judge",
           "owner_label": "third panel melted (prior proxy loop)",
           "cora_damping": damping, "cora_recalled": n_recalled,
           "owner_verdict": "UNJUDGED", "likeness": "UNKNOWN",
           "step3_unseen_pass": False, "folds": {}}
    idle_video = None
    for held in LOOPS:
        print("fold", held, flush=True)
        train = [n for n in LOOPS if n != held]
        pipe = rig.pipeline(train)
        segs_by = rig.segments(train)
        train_segs = [s for n in train for s in segs_by[n]]
        held_segs = segs_by[held]
        trust, jepa_h15 = jepa_trust(train)
        refs = OrganRefs(train_segs, jepa_trust=trust,
                         cora_damping=damping)
        rng = np.random.default_rng(20261219)
        b0_auroc, b0_shuf_p95 = validity(train_segs, refs, rng)
        # transfer theta from training-loop organ feedback
        thetas = []
        for s in [x for x in train_segs if x.anchor in (0, 30)]:
            hist = organ_loop(pipe, s, refs)
            thetas.append(hist[-1]["theta"])
        transfer_theta = clip_theta2({
            "log_gains": np.mean([t["log_gains"] for t in thetas], 0),
            "smoothing": float(np.mean([t["smoothing"] for t in thetas])),
            "spring": float(np.mean([t["spring"] for t in thetas])),
            "gate_sharp": float(np.mean([t["gate_sharp"] for t in thetas])),
            "inward": 0.0})
        arms = {a: [] for a in ("initial", "organ", "transfer",
                                "amount", "sign_flip", "copy")}
        iter_spacing, leakage_ok = [], True
        for seg in held_segs:
            hist = organ_loop(pipe, seg, refs)
            arms["initial"].append(arm_metrics(
                pipe, panels, seg, hist[0]["states"]))
            arms["organ"].append(arm_metrics(
                pipe, panels, seg, hist[-1]["states"]))
            arms["transfer"].append(arm_metrics(
                pipe, panels, seg, rollout_theta(pipe, seg, transfer_theta)))
            h_amt = organ_loop(pipe, seg, refs, amount_only=True)
            arms["amount"].append(arm_metrics(
                pipe, panels, seg, h_amt[-1]["states"]))
            h_sign = organ_loop(pipe, seg, refs, sign=-1.0)
            arms["sign_flip"].append(arm_metrics(
                pipe, panels, seg, h_sign[-1]["states"]))
            copy_states = np.repeat(seg.seg[:1], 61, 0)
            arms["copy"].append(arm_metrics(pipe, panels, seg, copy_states))
            iter_spacing.append([rollout_metrics(h["states"], seg, pipe)
                                 ["spacing_ratio"] for h in hist])
            # leakage: perturb held future deltas + seg future, rerun
            saved_d, saved_seg = seg.deltas.copy(), seg.seg.copy()
            seg.deltas = saved_d[::-1] * 3.0
            seg.seg = saved_seg.copy()
            seg.seg[1:] = seg.seg[1:] * -2.0 + 100.0
            h2 = organ_loop(pipe, seg, refs)
            seg.deltas, seg.seg = saved_d, saved_seg
            leakage_ok &= bool(np.array_equal(hist[-1]["states"],
                                              h2[-1]["states"]))
            if held == "idle" and seg.anchor == 0:
                idle_video = (seg, hist[0]["states"], hist[-1]["states"])
        # shuffled-section control, 20 draws, delta metrics
        shuf_cos, shuf_corr = [], []
        for d in range(N_DRAWS):
            perm = derangement(6, np.random.default_rng(500 + d))
            ms = []
            for seg in held_segs:
                h = organ_loop(pipe, seg, refs, permute=perm)
                ms.append(arm_metrics(pipe, panels, seg, h[-1]["states"],
                                      warp=False))
            mm = mean_ms(ms)
            shuf_cos.append(mm["cos_mag_weighted"])
            shuf_corr.append(mm["spacing_corr"])
        fold = {"jepa_trust": trust, "jepa_h15_train": jepa_h15,
                "ref_spacing": refs.ref_spacing, "ref_cv": refs.ref_cv,
                "expression_cap": refs.expression_cap,
                "b0_auroc": b0_auroc, "b0_shuffled_p95": b0_shuf_p95,
                "iter_spacing_ratios": np.mean(iter_spacing, 0).tolist(),
                "leakage_bitwise": bool(leakage_ok),
                "shuffled_cos_p95": float(np.quantile(shuf_cos, 0.95)),
                "shuffled_corr_p95": float(np.quantile(shuf_corr, 0.95)),
                "transfer_theta": {k: (v.tolist() if isinstance(
                    v, np.ndarray) else v)
                    for k, v in transfer_theta.items()}}
        for a, ms in arms.items():
            fold[a] = mean_ms(ms)
        res["folds"][held] = fold
        print(" done", held, round(time.time() - t0, 1), flush=True)

    def mean_arm(arm, key):
        return float(np.mean([res["folds"][h][arm][key] for h in LOOPS]))

    def fold_wins(arm, key, other, lower=True):
        n = 0
        for h in LOOPS:
            a, b = res["folds"][h][arm][key], res["folds"][h][other][key]
            n += int(a < b if lower else a > b)
        return n

    s = {arm: {k: mean_arm(arm, k) for k in
               ("warp_mae", "spacing_ratio", "spacing_corr",
                "cos_mag_weighted", "delta_mae_norm", "log_spacing_err",
                "boundary_excess")}
         for arm in ("initial", "organ", "transfer", "amount",
                     "sign_flip", "copy")}
    s["b0_auroc"] = float(np.mean([res["folds"][h]["b0_auroc"]
                                   for h in LOOPS]))
    s["b0_shuffled_p95"] = float(np.mean(
        [res["folds"][h]["b0_shuffled_p95"] for h in LOOPS]))
    s["shuffled_cos_p95"] = float(np.mean(
        [res["folds"][h]["shuffled_cos_p95"] for h in LOOPS]))
    s["shuffled_corr_p95"] = float(np.mean(
        [res["folds"][h]["shuffled_corr_p95"] for h in LOOPS]))
    s["iter_spacing_ratios"] = np.mean(
        [res["folds"][h]["iter_spacing_ratios"] for h in LOOPS], 0).tolist()
    res["summary"] = s
    bars = {
        "B0_organ_discrimination": bool(
            s["b0_auroc"] >= 0.80 and s["b0_auroc"] > s["b0_shuffled_p95"]),
        "B1_warp_vs_initial": bool(
            s["organ"]["warp_mae"] < s["initial"]["warp_mae"]
            and fold_wins("organ", "warp_mae", "initial") >= 4
            and all(res["folds"][h]["organ"]["warp_mae"]
                    <= res["folds"][h]["initial"]["warp_mae"] * 1.25
                    for h in LOOPS)),
        "B2_warp_vs_copy": bool(s["organ"]["warp_mae"] < s["copy"]["warp_mae"]),
        "B3_spacing": bool(
            sum(0.5 <= res["folds"][h]["organ"]["spacing_ratio"] <= 1.5
                for h in LOOPS) >= 4
            and fold_wins("organ", "log_spacing_err", "initial") >= 4),
        "B4_direction_cos": bool(
            s["organ"]["cos_mag_weighted"] > s["initial"]["cos_mag_weighted"]
            and s["organ"]["cos_mag_weighted"] > s["shuffled_cos_p95"]
            and s["organ"]["cos_mag_weighted"]
            > s["amount"]["cos_mag_weighted"]),
        "B5_spacing_corr": bool(
            s["organ"]["spacing_corr"] > s["initial"]["spacing_corr"]
            and s["organ"]["spacing_corr"] > s["shuffled_corr_p95"]),
        "B6_melt_boundary": bool(
            s["organ"]["boundary_excess"]
            <= s["initial"]["boundary_excess"] + 0.05),
        "B7_transfer": bool(
            s["transfer"]["log_spacing_err"] < s["initial"]["log_spacing_err"]),
        "B8_leakage_bitwise": bool(all(
            res["folds"][h]["leakage_bitwise"] for h in LOOPS)),
    }
    res["bars"] = bars
    res["pass"] = bool(all(bars.values()))
    # video idle anchor0 actual | initial | organ | copy
    seg, init_states, organ_states = idle_video
    seed = np.asarray(panels["idle"][2])
    actual = np.asarray(panels["idle"][3:63])

    def warp(states):
        fl = state_to_flow(states, seg.lab, seg.fg)
        return np.stack([fast_warp(seed, fl[t + 1].reshape(G, G, 2))
                         for t in range(60)])

    init_panels, organ_panels = warp(init_states), warp(organ_states)
    vid = np.concatenate([actual, init_panels, organ_panels,
                          np.repeat(seed[None], 60, 0)], axis=2)
    out_mp4 = os.path.join(
        OUT, "actual_vs_initial_vs_organ_vs_copy_idle.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s",
                    f"{vid.shape[2]}x{vid.shape[1]}", "-r", "24",
                    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    out_mp4], input=vid.astype(np.uint8).tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30].astype(np.uint8)).save(
        os.path.join(OUT, "mid.png"))
    # TRACE/S_t attachment diagnostic on idle panels (declared bound)
    try:
        from uai.fullstack.core import eye_trace_st
        diag = {}
        for name, pn in (("initial", init_panels), ("organ", organ_panels)):
            contract, summary = eye_trace_st(pn, name=f"organ_{name}")
            diag[name] = {
                "mean_confidence": float(np.mean(
                    [p["confidence"] for p in contract["panels"]])),
                "unknown_frac": float(np.mean(
                    [p["unknown"]["unknown_frac"]
                     for p in contract["panels"]])),
                "summary": summary}
        res["trace_st_diagnostic_idle"] = diag
    except Exception as e:
        res["trace_st_diagnostic_idle"] = {"error": type(e).__name__}
    res["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print("done runtime", res["runtime_s"], "pass", res["pass"], flush=True)


if __name__ == "__main__":
    main()

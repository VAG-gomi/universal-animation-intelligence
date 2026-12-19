"""Organ-vector runner. Protocol docs/ORGAN_VECTOR_PROTOCOL.md."""
import hashlib, json, os, subprocess, sys, time
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import G, K
from uai.race48.run import state_to_flow
from uai.race47.run import fast_warp
from uai.preunseen.run import load_data, RigCache, warp_mae
from uai.preunseen.core import rollout_metrics, derangement
from uai.feedback_loop.core import SECTIONS
from uai.organ_feedback.core import boundary_melt
from uai.organ_vector.core import (VectorRefs, vector_loop, rollout_field,
                                   HORIZONS, CAP)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "organ_vector")
N_DRAWS = 20
EPS = 1e-9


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


def jepa_trusts(train):
    """UNCLIPPED horizon trusts from training S_t contracts only."""
    from uai.race29.run import features, jepa
    feats = {}
    for c in train:
        ct = json.load(open(os.path.join(
            ROOT, "examples", "race29", f"S_t_{c}.json")))
        feats[c] = features(ct)
    jp = jepa([feats[c][:80] for c in train],
              [feats[c][80:] for c in train], epochs=100)
    trusts = np.array([
        jp["horizons"][str(h)]["persistence_mse"]
        / max(jp["horizons"][str(h)]["jepa_decoded_mse"], EPS)
        for h in HORIZONS])
    return trusts, {h: jp["horizons"][h] for h in jp["horizons"]}


def amount_transform(inc, states, seg, refs):
    # per-cell |inc| along GENERATED direction: isolates direction sense
    from uai.organ_vector.core import section_stats
    st = section_stats(np.diff(states, axis=0))
    mv = st["mean_vec"]
    u = mv / (np.linalg.norm(mv, axis=2, keepdims=True) + EPS)
    return np.linalg.norm(inc, axis=2, keepdims=True) * u


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    panels, cache = load_data()
    rig = RigCache(panels, cache)
    proto = open(os.path.join(ROOT, "docs",
                              "ORGAN_VECTOR_PROTOCOL.md"), "rb").read()
    res = {"protocol_sha256": hashlib.sha256(proto).hexdigest(),
           "cap": CAP, "n_draws": N_DRAWS,
           "feedback_source": "v1 organ vectors per section/part, "
               "unsaturated; identity applied zero (never-gate)",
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
        trusts_raw, jepa_h = jepa_trusts(train)
        trusts = trusts_raw / max(trusts_raw.mean(), EPS)  # relative only
        refs = VectorRefs(train_segs, jepa_trusts=trusts)
        # transfer field from training-loop feedback
        tfields = []
        for s in [x for x in train_segs if x.anchor in (0, 30)]:
            tfields.append(vector_loop(pipe, s, refs)[-1]["field"])
        transfer_field = np.mean(tfields, 0)
        arms = {a: [] for a in ("initial", "vector", "transfer",
                                "amount", "sign_flip", "copy")}
        iter_spacing, leakage_ok = [], True
        sig_std = {k: [] for k in ("trace", "st", "jepa", "executive")}
        sig_cv = {k: [] for k in sig_std}
        norm_share = {k: [] for k in sig_std}
        clip_stats = {}
        field_norms, shuf_diff_ratio = [], []
        for seg in held_segs:
            hist = vector_loop(pipe, seg, refs)
            arms["initial"].append(arm_metrics(
                pipe, panels, seg, hist[0]["states"]))
            arms["vector"].append(arm_metrics(
                pipe, panels, seg, hist[-1]["states"]))
            arms["transfer"].append(arm_metrics(
                pipe, panels, seg, rollout_field(pipe, seg, transfer_field)))
            h_amt = vector_loop(pipe, seg, refs,
                                field_transform=amount_transform)
            arms["amount"].append(arm_metrics(
                pipe, panels, seg, h_amt[-1]["states"]))
            h_sign = vector_loop(pipe, seg, refs,
                                 field_transform=lambda inc, st, sg, rf: -inc)
            arms["sign_flip"].append(arm_metrics(
                pipe, panels, seg, h_sign[-1]["states"]))
            copy_states = np.repeat(seg.seg[:1], 61, 0)
            arms["copy"].append(arm_metrics(pipe, panels, seg, copy_states))
            iter_spacing.append([rollout_metrics(h["states"], seg, pipe)
                                 ["spacing_ratio"] for h in hist])
            for k in sig_std:
                arr = hist[0]["vectors"][k]
                sig_std[k].append(float(arr.std()))
                sig_cv[k].append(float(arr.std() / max(np.abs(arr).mean(), EPS)))
                norm_share[k].append(float(np.linalg.norm(arr)))
            rollout_field(pipe, seg, hist[-1]["field"], stats=clip_stats)
            F = hist[-1]["field"]
            field_norms.append(float(np.linalg.norm(F, axis=2).max()))
            rng = np.random.default_rng(20261219)
            perm = derangement(SECTIONS * K, rng)
            Fsh = F.reshape(-1, 2)[perm].reshape(F.shape)
            shuf_diff_ratio.append(float(
                np.linalg.norm(Fsh - F) / max(np.linalg.norm(F), EPS)))
            saved_d, saved_seg = seg.deltas.copy(), seg.seg.copy()
            seg.deltas = saved_d[::-1] * 3.0
            seg.seg = saved_seg.copy()
            seg.seg[1:] = seg.seg[1:] * -2.0 + 100.0
            # seed row seg[0] is seed context (allowed); future scrambled
            h2 = vector_loop(pipe, seg, refs)
            seg.deltas, seg.seg = saved_d, saved_seg
            leakage_ok &= bool(np.array_equal(hist[-1]["states"],
                                              h2[-1]["states"]))
            if held == "idle" and seg.anchor == 0:
                idle_video = (seg, hist[0]["states"], hist[-1]["states"])
        shuf_cos, shuf_corr = [], []
        for d in range(N_DRAWS):
            perm = derangement(SECTIONS * K, np.random.default_rng(500 + d))
            def shuf(inc, st, sg, rf, perm=perm):
                return inc.reshape(-1, 2)[perm].reshape(inc.shape)
            ms = []
            for seg in held_segs:
                h = vector_loop(pipe, seg, refs, field_transform=shuf)
                ms.append(arm_metrics(pipe, panels, seg, h[-1]["states"],
                                      warp=False))
            mm = mean_ms(ms)
            shuf_cos.append(mm["cos_mag_weighted"])
            shuf_corr.append(mm["spacing_corr"])
        fold = {"jepa_trusts_raw_unclipped": trusts_raw.tolist(),
                "jepa_trusts_applied_mean_norm": trusts.tolist(),
                "jepa_horizons_train": jepa_h,
                "ref_spacing": refs.ref_spacing,
                "signal_std_mean": {k: float(np.mean(v))
                                    for k, v in sig_std.items()},
                "field_max_norm_mean": float(np.mean(field_norms)),
                "shuffled_field_diff_ratio": float(np.mean(shuf_diff_ratio)),
                "clip_binding_fraction": float(
                    clip_stats.get("clip_bind", 0)
                    / max(clip_stats.get("clip_total", 1), 1)),
                "signal_cv_mean": {k: float(np.mean(v))
                                   for k, v in sig_cv.items()},
                "organ_norm_share": {k: float(np.mean(v) / max(
                    sum(np.mean(x) for x in norm_share.values()), EPS))
                    for k, v in norm_share.items()},
                "iter_spacing_ratios": np.mean(iter_spacing, 0).tolist(),
                "leakage_bitwise": bool(leakage_ok),
                "shuffled_cos_p95": float(np.quantile(shuf_cos, 0.95)),
                "shuffled_corr_p95": float(np.quantile(shuf_corr, 0.95)),
                "shuffled_cos_draws": shuf_cos,
                "shuffled_corr_draws": shuf_corr}
        for a, ms in arms.items():
            fold[a] = mean_ms(ms)
        res["folds"][held] = fold
        print(" done", held, round(time.time() - t0, 1), flush=True)

    def mean_arm(arm, key):
        return float(np.mean([res["folds"][h][arm][key] for h in LOOPS]))

    def fold_wins(arm, key, other, lower=True):
        return sum(int(res["folds"][h][arm][key]
                       < res["folds"][h][other][key]) if lower else
                   int(res["folds"][h][arm][key]
                       > res["folds"][h][other][key]) for h in LOOPS)

    s = {arm: {k: mean_arm(arm, k) for k in
               ("warp_mae", "spacing_ratio", "spacing_corr",
                "cos_mag_weighted", "delta_mae_norm", "log_spacing_err",
                "boundary_excess")}
         for arm in ("initial", "vector", "transfer", "amount",
                     "sign_flip", "copy")}
    s["shuffled_cos_p95"] = float(np.mean(
        [res["folds"][h]["shuffled_cos_p95"] for h in LOOPS]))
    s["shuffled_corr_p95"] = float(np.mean(
        [res["folds"][h]["shuffled_corr_p95"] for h in LOOPS]))
    s["iter_spacing_ratios"] = np.mean(
        [res["folds"][h]["iter_spacing_ratios"] for h in LOOPS], 0).tolist()
    s["signal_std_mean"] = {
        k: float(np.mean([res["folds"][h]["signal_std_mean"][k]
                          for h in LOOPS]))
        for k in ("trace", "st", "jepa", "executive")}
    res["summary"] = s
    bars = {
        "B0_saturation": bool(
            sum(int(res["folds"][h]["clip_binding_fraction"] < 0.01
                    and res["folds"][h]["signal_cv_mean"]["trace"] > 0.05
                    and res["folds"][h]["signal_cv_mean"]["jepa"] > 0.05
                    and res["folds"][h]["shuffled_field_diff_ratio"] > 0.1)
                for h in LOOPS) >= 4),
        "B1_warp_vs_initial": bool(
            s["vector"]["warp_mae"] < s["initial"]["warp_mae"]
            and fold_wins("vector", "warp_mae", "initial") >= 4
            and all(res["folds"][h]["vector"]["warp_mae"]
                    <= res["folds"][h]["initial"]["warp_mae"] * 1.25
                    for h in LOOPS)),
        "B2_warp_vs_copy": bool(s["vector"]["warp_mae"]
                                < s["copy"]["warp_mae"]),
        "B3_spacing": bool(
            sum(0.5 <= res["folds"][h]["vector"]["spacing_ratio"] <= 1.5
                for h in LOOPS) >= 4
            and fold_wins("vector", "log_spacing_err", "initial") >= 4),
        "B4_direction_cos": bool(
            s["vector"]["cos_mag_weighted"]
            > s["initial"]["cos_mag_weighted"]
            and s["vector"]["cos_mag_weighted"]
            > s["shuffled_cos_p95"] + 0.005
            and s["vector"]["cos_mag_weighted"]
            > s["amount"]["cos_mag_weighted"] + 0.005),
        "B5_spacing_corr": bool(
            s["vector"]["spacing_corr"] > s["initial"]["spacing_corr"]
            and s["vector"]["spacing_corr"]
            > s["shuffled_corr_p95"] + 0.02),
        "B6_melt_boundary": bool(
            s["vector"]["boundary_excess"]
            <= s["initial"]["boundary_excess"] + 0.05),
        "B7_transfer": bool(
            s["transfer"]["log_spacing_err"]
            < s["initial"]["log_spacing_err"]),
        "B8_leakage_bitwise": bool(all(
            res["folds"][h]["leakage_bitwise"] for h in LOOPS)),
    }
    res["bars"] = bars
    res["pass"] = bool(all(bars.values()))
    seg, init_states, vec_states = idle_video
    seed = np.asarray(panels["idle"][2])
    actual = np.asarray(panels["idle"][3:63])

    def warp(states):
        fl = state_to_flow(states, seg.lab, seg.fg)
        return np.stack([fast_warp(seed, fl[t + 1].reshape(G, G, 2))
                         for t in range(60)])

    vid = np.concatenate([actual, warp(init_states), warp(vec_states),
                          np.repeat(seed[None], 60, 0)], axis=2)
    out_mp4 = os.path.join(OUT, "actual_vs_initial_vs_vector_vs_copy_idle.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s",
                    f"{vid.shape[2]}x{vid.shape[1]}", "-r", "24",
                    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    out_mp4], input=vid.astype(np.uint8).tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30].astype(np.uint8)).save(
        os.path.join(OUT, "mid.png"))
    res["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print("done runtime", res["runtime_s"], "pass", res["pass"], flush=True)


if __name__ == "__main__":
    main()

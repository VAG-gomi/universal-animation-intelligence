"""Feedback loop runner. Protocol docs/FEEDBACK_LOOP_PROTOCOL.md
(amended sha f89c6c0f... before scoring). Prints progress only."""
import hashlib, json, os, subprocess, sys, time
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race47.run import G
from uai.race48.run import state_to_flow
from uai.race47.run import fast_warp
from uai.preunseen.run import load_data, RigCache, warp_mae
from uai.preunseen.core import rollout_metrics, auroc
from uai.feedback_loop.core import (Judge, feedback_loop, rollout_theta,
                                    default_theta, bad_transforms,
                                    sections_of, CAP)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "feedback_loop")
N_SHUFFLE = 20


def arm_metrics(pipe, panels, seg, states):
    m = rollout_metrics(states, seg, pipe)
    m["warp_mae"] = warp_mae(panels, seg, states)[0]
    m["log_spacing_err"] = float(abs(np.log(max(m["spacing_ratio"], 1e-6))))
    return m


def mean_ms(ms):
    return {k: float(np.mean([m[k] for m in ms])) for k in ms[0]}


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    panels, cache = load_data()
    rig = RigCache(panels, cache)
    proto = open(os.path.join(ROOT, "docs", "FEEDBACK_LOOP_PROTOCOL.md"),
                 "rb").read()
    res = {"protocol_sha256": hashlib.sha256(proto).hexdigest(),
           "cap": CAP, "n_shuffle": N_SHUFFLE,
           "judge": "Muse proxy diagnostic, not owner eye",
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
        judge = Judge(train_segs, seed=7)
        # judge discrimination on held (scoring only)
        rng = np.random.default_rng(11)
        X, y = [], []
        for seg in held_segs:
            for f in sections_of(seg.deltas, seg.seg[0]):
                X.append(f); y.append(1.0)
            for bad in bad_transforms(seg.deltas, rng).values():
                for f in sections_of(bad, seg.seg[0]):
                    X.append(f); y.append(0.0)
        X, y = np.array(X), np.array(y)
        judge_auroc = auroc(judge.score(X), y)
        shuf_aurocs = []
        for d in range(N_SHUFFLE):
            sj = Judge(train_segs, seed=100 + d, permute=True)
            shuf_aurocs.append(auroc(sj.score(X), y))
        # feedback on held (judge blind to future)
        arms = {"initial": [], "feedback": [], "copy": []}
        iter_scores, iter_spacing = [], []
        final_thetas = []
        for seg in held_segs:
            hist = feedback_loop(pipe, seg, judge)
            arms["initial"].append(arm_metrics(pipe, panels, seg, hist[0]["states"]))
            arms["feedback"].append(arm_metrics(pipe, panels, seg, hist[-1]["states"]))
            copy_states = np.repeat(seg.seg[:1], 61, 0)
            arms["copy"].append(arm_metrics(pipe, panels, seg, copy_states))
            iter_scores.append([h["judge_score"] for h in hist])
            iter_spacing.append([rollout_metrics(h["states"], seg, pipe)["spacing_ratio"]
                                 for h in hist])
            final_thetas.append(hist[-1]["theta"])
            if held == "idle" and seg.anchor == 0:
                idle_video = (seg, hist[0]["states"], hist[-1]["states"])
        # shuffled-judge feedback control
        shuf_final, shuf_scores = [], []
        for d in range(N_SHUFFLE):
            sj = Judge(train_segs, seed=100 + d, permute=True)
            ms, sc = [], []
            for seg in held_segs:
                hist = feedback_loop(pipe, seg, sj)
                ms.append(arm_metrics(pipe, panels, seg, hist[-1]["states"]))
                # score shuffled-feedback output with REAL judge (fair)
                feats = np.array(sections_of(np.diff(hist[-1]["states"], axis=0),
                                             seg.seg[0]))
                sc.append(float(judge.score(feats).mean()))
            shuf_final.append(mean_ms(ms))
            shuf_scores.append(float(np.mean(sc)))
        # transfer: theta from training-loop feedback, no held feedback
        thetas = []
        for seg in train_segs[::2]:
            hist = feedback_loop(pipe, seg, judge)
            thetas.append(hist[-1]["theta"])
        transfer_theta = {
            "log_gains": np.mean([t["log_gains"] for t in thetas], 0),
            "smoothing": float(np.mean([t["smoothing"] for t in thetas])),
            "spring": float(np.mean([t["spring"] for t in thetas])),
            "gate_sharp": float(np.mean([t["gate_sharp"] for t in thetas])),
            "inward": float(np.mean([t["inward"] for t in thetas]))}
        transfer_ms = [arm_metrics(pipe, panels, seg,
                                   rollout_theta(pipe, seg, transfer_theta))
                       for seg in held_segs]
        # future-perturbation bitwise: judge+correction ignore seg.deltas
        seg0 = held_segs[0]
        h1 = feedback_loop(pipe, seg0, judge)
        saved = seg0.deltas.copy()
        seg0.deltas = saved[::-1] * 3.0
        h2 = feedback_loop(pipe, seg0, judge)
        seg0.deltas = saved
        bitwise = bool(np.array_equal(h1[-1]["states"], h2[-1]["states"]))
        fold = {
            "judge_train_auroc": judge.train_auroc,
            "judge_held_auroc": judge_auroc,
            "shuffled_judge_auroc_p95": float(np.quantile(shuf_aurocs, .95)),
            "initial": mean_ms(arms["initial"]),
            "feedback": mean_ms(arms["feedback"]),
            "copy": mean_ms(arms["copy"]),
            "transfer": mean_ms(transfer_ms),
            "shuffled_feedback": {k: float(np.mean([m[k] for m in shuf_final]))
                                  for k in shuf_final[0]},
            "shuffled_feedback_cos_p95": float(np.quantile(
                [m["cos_mag_weighted"] for m in shuf_final], .95)),
            "iter_judge_scores": np.mean(iter_scores, 0).tolist(),
            "iter_spacing_ratios": np.mean(iter_spacing, 0).tolist(),
            "shuffled_final_judge_score_mean": float(np.mean(shuf_scores)),
            "future_perturbation_bitwise": bitwise,
            "final_thetas": final_thetas,
            "transfer_theta": {k: (v.tolist() if isinstance(v, np.ndarray) else v)
                               for k, v in transfer_theta.items()}}
        res["folds"][held] = fold
        print(" done", held, flush=True)
    def mean_arm(arm, key):
        return float(np.mean([res["folds"][h][arm][key] for h in LOOPS]))
    s = {arm: {k: mean_arm(arm, k) for k in
               ("warp_mae", "spacing_ratio", "spacing_corr",
                "cos_mag_weighted", "delta_mae_norm", "log_spacing_err")}
         for arm in ("initial", "feedback", "copy", "transfer",
                     "shuffled_feedback")}
    s["judge_held_auroc"] = float(np.mean(
        [res["folds"][h]["judge_held_auroc"] for h in LOOPS]))
    s["shuffled_auroc_p95"] = float(np.mean(
        [res["folds"][h]["shuffled_judge_auroc_p95"] for h in LOOPS]))
    s["iter_judge_scores"] = np.mean(
        [res["folds"][h]["iter_judge_scores"] for h in LOOPS], 0).tolist()
    s["iter_spacing_ratios"] = np.mean(
        [res["folds"][h]["iter_spacing_ratios"] for h in LOOPS], 0).tolist()
    s["shuffled_final_judge_score"] = float(np.mean(
        [res["folds"][h]["shuffled_final_judge_score_mean"] for h in LOOPS]))
    s["future_perturbation_bitwise_all"] = bool(all(
        res["folds"][h]["future_perturbation_bitwise"] for h in LOOPS))
    res["summary"] = s
    bars = {
        "B1_judge_auroc": bool(s["judge_held_auroc"] >= 0.80
                               and s["judge_held_auroc"] > s["shuffled_auroc_p95"]),
        "B2_spacing": bool(0.5 <= s["feedback"]["spacing_ratio"] <= 1.5
                           and s["feedback"]["log_spacing_err"]
                           < s["initial"]["log_spacing_err"]),
        "B3_direction_cos": bool(
            s["feedback"]["cos_mag_weighted"] > s["initial"]["cos_mag_weighted"]
            and s["feedback"]["cos_mag_weighted"]
            > s["shuffled_feedback"]["cos_mag_weighted"]),
        "B4_warp": bool(s["feedback"]["warp_mae"] < s["initial"]["warp_mae"]
                        and s["feedback"]["warp_mae"] < s["copy"]["warp_mae"]),
        "B5_spacing_corr": bool(s["feedback"]["spacing_corr"]
                                > s["initial"]["spacing_corr"]),
        "B6_judge_score": bool(s["iter_judge_scores"][-1] > s["iter_judge_scores"][0]
                               and s["iter_judge_scores"][-1]
                               > s["shuffled_final_judge_score"]),
        "B7_transfer_spacing": bool(s["transfer"]["log_spacing_err"]
                                    < s["initial"]["log_spacing_err"])}
    res["bars"] = bars
    res["pass"] = bool(all(bars.values()))
    res["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    # video idle anchor0 actual | initial | feedback | copy
    seg, init_states, fb_states = idle_video
    seed = np.asarray(panels["idle"][2])
    actual = np.asarray(panels["idle"][3:63])
    def warp(states):
        fl = state_to_flow(states, seg.lab, seg.fg)
        return np.stack([fast_warp(seed, fl[t + 1].reshape(G, G, 2))
                         for t in range(60)])
    vid = np.concatenate([actual, warp(init_states), warp(fb_states),
                          np.repeat(seed[None], 60, 0)], axis=2)
    out_mp4 = os.path.join(OUT, "actual_vs_initial_vs_feedback_vs_copy_idle.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
                    "-pix_fmt", "rgb24", "-s",
                    f"{vid.shape[2]}x{vid.shape[1]}", "-r", "24",
                    "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    out_mp4], input=vid.astype(np.uint8).tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[30].astype(np.uint8)).save(os.path.join(OUT, "mid.png"))
    print("done runtime", res["runtime_s"], flush=True)


if __name__ == "__main__":
    main()

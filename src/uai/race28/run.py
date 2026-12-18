"""Race28 run: cached fast. Main gen panels reused from
~/workspace/.tmp/race28/gen_main_K*.npy (float16 cache of race26
streamed generation, add-up B1 checks MAE vs race27); correction
panels for helper/shuffled/recon arms stacked in one streamed
matmul per K from race26 cached panels + Gram eig cache."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race25.learn import LOOPS
from uai.race26.learn import var_frac, diagnostics
from uai.race27.resume import stream_apply, arm
from uai.race28.learn import (resid_coeffs, make_samples,
                              ResidualHelperNN, rollout,
                              learn_horizon_gate,
                              coeff_delta_to_panel_weights)
from uai.race19.video import verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race28")
R26 = os.path.join(ROOT, "examples", "race26")
CACHE = os.path.expanduser("~/workspace/.tmp/race28")


def write_mp4(frames, path, fps=24):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    idle = np.load(os.path.join(R26, "cache_panels_idle.npy"))
    seed, actual = idle[2], idle[3:63].astype(float)
    means = {}
    for n in LOOPS:
        p = np.load(os.path.join(R26, f"cache_panels_{n}.npy"), mmap_mode="r")
        means[n] = np.asarray(p, np.float32).mean(0)
    z = np.load(os.path.join(R26, "gram_eig_cache.npz"))
    evals, U = z["evals"], z["U"]
    per_k, gens = {}, {}
    for K in (320, 480):
        Rc = resid_coeffs(evals, U, K)
        X, Y, scale = make_samples(Rc, evals, K)
        helper = ResidualHelperNN(); hist = helper.fit(X, Y)
        rng = np.random.default_rng(28)
        shuf = ResidualHelperNN(); hist_s = shuf.fit(X, Y[rng.permutation(len(Y))])
        print("K", K, "samples", len(X), "loss", hist[0], "->", hist[-1],
              "shuffled", hist_s[0], "->", hist_s[-1],
              "a", round(float(helper.a[0]), 4),
              "a_shuf", round(float(shuf.a[0]), 4),
              round(time.time() - t0, 1), flush=True)
        del X, Y
        gate_h = learn_horizon_gate(helper, Rc, evals, K)
        gate_s = learn_horizon_gate(shuf, Rc, evals, K)
        print("K", K, "gate_h first10", np.round(gate_h[:10], 3),
              "mean", round(float(gate_h.mean()), 3),
              "gate_s mean", round(float(gate_s.mean()), 3),
              round(time.time() - t0, 1), flush=True)
        pred_h = rollout(helper, Rc, evals, K) * gate_h[:, None]
        pred_s = rollout(shuf, Rc, evals, K) * gate_s[:, None]
        resid_seed = Rc[2]
        deltas = {
            "main_plus_helper": pred_h - resid_seed[None, :],
            "main_plus_shuffled_helper": pred_s - resid_seed[None, :],
            "unanchored_recon": np.broadcast_to(-resid_seed[None, :],
                                                pred_h.shape).copy(),
        }
        W = np.concatenate([coeff_delta_to_panel_weights(d, evals, U, K)
                            for d in deltas.values()], axis=0)
        corr = stream_apply(W.astype(np.float32), means)  # (180,480,480,3)
        gen_main = np.load(os.path.join(CACHE, f"gen_main_K{K}.npy")).astype(np.float32)
        arms = {"main_alone": gen_main}
        for i, name in enumerate(deltas):
            arms[name] = gen_main + corr[i * 60:(i + 1) * 60]
        del corr, W
        entry = {"K": K, "K_var_frac": round(var_frac(evals, K), 4),
                 "residual_channels": int(Rc.shape[1]),
                 "helper_params": helper.params_count,
                 "helper_train_loss_history": hist,
                 "shuffled_control_loss_history": hist_s,
                 "learned_AR_skip_a": round(float(helper.a[0]), 4),
                 "shuffled_AR_skip_a": round(float(shuf.a[0]), 4),
                 "horizon_gate_helper": [round(float(g), 4) for g in gate_h],
                 "horizon_gate_shuffled": [round(float(g), 4) for g in gate_s],
                 "v1_nogate_mae": {"K320": {"helper": 1.8329, "shuffled": 1.8222,
                                            "recon": 1.8204},
                                   "K480": {"helper": 0.4035, "shuffled": 0.4044,
                                            "recon": 0.4024}}[f"K{K}"]}
        for name, gen in arms.items():
            entry[name] = arm(actual, gen, seed)
            print("K", K, name, entry[name]["deep_vs_actual"]["mae"],
                  round(time.time() - t0, 1), flush=True)
        mae = {n: entry[n]["deep_vs_actual"]["mae"] for n in arms}
        entry["bars"] = {
            "B1_main_mae_matches_race27_within_0.01": bool(
                abs(mae["main_alone"] - (3.1055 if K == 320 else 0.4477)) <= 0.01),
            "B2_helper_beats_main": bool(mae["main_plus_helper"] < mae["main_alone"]),
            "B3_helper_beats_shuffled": bool(
                mae["main_plus_helper"] < mae["main_plus_shuffled_helper"]),
            "B4_helper_beats_unanchored_recon": bool(
                mae["main_plus_helper"] < mae["unanchored_recon"]),
            "B5_spacing_corr_ge_0.99": bool(
                entry["main_plus_helper"]["deep_vs_actual"]["spacing_corr"] >= 0.99),
            "B6_boundary16_le_actual_plus_0.02": bool(
                entry["main_plus_helper"]["breaking_diagnostics"]["boundary_ratio_16px_gen"]
                <= entry["main_plus_helper"]["breaking_diagnostics"]["boundary_ratio_16px_actual"] + 0.02),
        }
        per_k[f"K_{K}"] = entry
        gens[K] = (arms["main_alone"], arms["main_plus_helper"])
    write_mp4(np.concatenate([actual, gens[480][0], gens[480][1]], axis=2),
              os.path.join(OUT, "actual_vs_main_vs_fixed_helper_K480_idle.mp4"))
    write_mp4(np.concatenate([actual, gens[320][0], gens[320][1]], axis=2),
              os.path.join(OUT, "actual_vs_main_vs_fixed_helper_K320_idle.mp4"))
    mid = 30
    for K in (320, 480):
        Image.fromarray(np.clip(np.round(np.concatenate(
            [actual[mid], gens[K][0][mid], gens[K][1][mid]], axis=1)),
            0, 255).astype(np.uint8)).save(os.path.join(
            OUT, f"actual_vs_main_vs_fixed_helper_K{K}_idle_mid.png"))
    form = verdict_template("race28_fixed_helper_idle")
    form["notes"] = "owner eyes judge; ablation+bars in results.json"
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"), indent=1)
    established = all(per_k[f"K_{K}"]["bars"][b] for K in (320, 480)
                      for b in ("B2_helper_beats_main", "B3_helper_beats_shuffled",
                                "B4_helper_beats_unanchored_recon"))
    res = {"protocol": open(os.path.join(os.path.dirname(__file__),
                                         "learn.py")).read().split('"""')[1],
           "external_intelligence_in_loop": False,
           "ablation": per_k,
           "helper_established_B2_B3_B4_both_K": bool(established),
           "video_shows": "actual | main | main+fixed-helper, K480 and K320",
           "bound": "seen-loop memorised main subspace; helper predicts "
                    "rebuild-error residual dynamics; LOCO FAIL stands",
           "runtime_s": round(time.time() - t0, 1)}
    res["protocol_sha256"] = hashlib.sha256(res["protocol"].encode()).hexdigest()
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print("DONE established", established, res["runtime_s"], flush=True)


if __name__ == "__main__":
    main()

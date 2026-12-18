"""Race27 resume (roadmap step 0): checkpoint/resume, no redo.

Checkpoint preserved verbatim from paused exact run log (K320,
537 training panels): main 3.1055, main+helper 3.1033,
main+shuffled-helper 3.1022. Helper weights were not checkpointed,
so video helper is retrained efficiently; exact checkpoint numbers
remain the K320 cross-check and are NOT overwritten.

Speed amendment declared BEFORE any K480 helper result:
helper training panels subsampled stratified 60/537 (12/loop;
idle phases >=63 only, test horizon idle3..62 excluded), all
60x60 blocks/panel full detail, MLP fit on 72k/216k block samples
(seed27). Test unchanged: idle seed panel2, horizon60, full panels.
Main gen + recon computed in one streamed pass per W matrix from
race26 cached panels + Gram eig cache (no re-extraction, no Gram
redo). Ablation main vs main+helper vs shuffled-helper vs copy at
K320 (resume helper) and K480. Bars fixed here before K480 result:
 B1 main MAE < copy; B2 helper MAE < main; B3 helper MAE <
 shuffled-helper; B4 spacing_corr >= 0.99 (K480) / >=0.99 (K320
 resume, race26 was .9956); B5 boundary16 gen <= actual+0.02;
 B6 main MAE matches race26 (K320 3.1055, K480 0.4477) within .01
 (add-up check); B7 video files exist, 60 frames.
Double-network established only if B2+B3 at both K in resume AND
exact checkpoint B3 (already known FAIL: shuffled 3.1022 < helper
3.1033) -- so overall verdict cannot be upgraded by resume alone;
resume completes K480 + video for owner eyes.
"""
import hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race25.learn import LOOPS
from uai.race26.learn import var_frac, delta_weights, diagnostics
from uai.race27.learn import HelperMLP, block_features, block_targets, apply_helper
from uai.race19.video import deep_numbers, verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race27")
R26 = os.path.join(ROOT, "examples", "race26")
CHECKPOINT_K320_EXACT = {
    "source": "paused exact race27 run log, 537 training panels, "
              "helper weights not checkpointed",
    "K_var_frac": 0.9861,
    "helper_train_loss_history": [0.0034, 0.00332, 0.00332, 0.00332,
        0.00331, 0.00331, 0.00331, 0.00331, 0.0033, 0.0033],
    "shuffled_control_loss_history": [0.00341, 0.00334, 0.00334,
        0.00334, 0.00334, 0.00334, 0.00334, 0.00334, 0.00333, 0.00333],
    "main_alone_mae": 3.1055, "main_plus_helper_mae": 3.1033,
    "main_plus_shuffled_helper_mae": 3.1022,
    "spacing_median_main_helper_shuffled": [1.7922, 1.7991, 1.7799],
    "helper_gain_vs_main": 0.0022, "shuffled_gain_vs_main": 0.0033,
    "B2_helper_beats_main": True, "B3_helper_beats_shuffled": False,
}
TRAIN_PHASES = {n: (list(range(63, 119, 5))[:12] if n == "idle"
                    else list(range(0, 120, 10))) for n in LOOPS}


def stream_apply(W, means):
    """W (m,600) @ deviation panels, streamed per loop from cache."""
    out = np.zeros((len(W), 480 * 480 * 3), np.float32)
    for li, n in enumerate(LOOPS):
        panels = np.load(os.path.join(R26, f"cache_panels_{n}.npy"))
        dev = (panels.astype(np.float32) - means[n][None]).reshape(120, -1)
        del panels
        out += W[:, li * 120:(li + 1) * 120] @ dev
        del dev
    return out.reshape(len(W), 480, 480, 3)


def write_mp4(frames, path, fps=24):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path


def arm(actual, gen, seed):
    rng = np.random.default_rng(27)
    return {"deep_vs_actual": deep_numbers(actual, gen),
            "copy_seed_mae": round(float(np.abs(actual - seed.astype(float)).mean()), 4),
            "shuffled_gen_mae": round(float(np.abs(
                actual - gen[rng.permutation(len(gen))]).mean()), 4),
            "breaking_diagnostics": diagnostics(actual, gen)}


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
    train_idx, train_meta = [], []
    for li, n in enumerate(LOOPS):
        for ph in TRAIN_PHASES[n]:
            train_idx.append(li * 120 + ph); train_meta.append((n, ph))
    assert all(not (n == "idle" and 3 <= ph <= 62) for n, ph in train_meta)
    per_k, gens = {}, {}
    for k in (320, 480):
        print("K", k, "var_frac", round(var_frac(evals, k), 4),
              round(time.time() - t0, 1), flush=True)
        Uk = U[:, :k]; P = (Uk @ Uk.T).astype(np.float32)
        # recon of subsampled training panels (helper teaching data)
        recon = stream_apply(P[train_idx], means)
        for i, (n, ph) in enumerate(train_meta):
            recon[i] += means[n]
        Xs, Ys = [], []
        for li, n in enumerate(LOOPS):  # per-loop: no cross-loop td
            sl = slice(li * 12, (li + 1) * 12)
            panels = np.load(os.path.join(R26, f"cache_panels_{n}.npy"))
            Xl, _ = block_features(recon[sl], np.array(TRAIN_PHASES[n]))
            Yl = block_targets(recon[sl],
                               panels[TRAIN_PHASES[n]].astype(np.float32))
            Xs.append(Xl.reshape(-1, Xl.shape[3])); Ys.append(Yl.reshape(-1, 4))
            del panels, Xl, Yl
        del recon
        Xf = np.concatenate(Xs); Yf = np.concatenate(Ys); del Xs, Ys
        mu, sd = Xf.mean(0), Xf.std(0) + 1e-6
        Xn = ((Xf - mu) / sd).astype(np.float32); del Xf
        rng = np.random.default_rng(27)
        sub = rng.choice(len(Xn), 72000, replace=False)
        helper = HelperMLP(Xn.shape[1]); hist = helper.fit(Xn[sub], Yf[sub])
        shuf = HelperMLP(Xn.shape[1])
        hist_s = shuf.fit(Xn[sub], Yf[sub][rng.permutation(len(sub))])
        del Xn, Yf
        print("K", k, "helper losses", hist[-1], hist_s[-1],
              round(time.time() - t0, 1), flush=True)
        W = delta_weights(U, k, 2, [3 + h for h in range(60)])
        gen_main = seed.astype(np.float32)[None] + stream_apply(W, means)
        class Std:
            def __init__(s, h): s.h = h
            def predict(s, Xq): return s.h.predict(((Xq - mu) / sd).astype(np.float32))
        phases = np.arange(3, 63)
        gen_help = apply_helper(gen_main, phases, Std(helper))
        gen_shuf = apply_helper(gen_main, phases, Std(shuf))
        entry = {"K": k, "K_var_frac": round(var_frac(evals, k), 4),
                 "helper_params": helper.params_count,
                 "helper_train_loss_history": hist,
                 "shuffled_control_loss_history": hist_s,
                 "train_panels_subsampled": 60, "block_samples_fit": 72000}
        for name, gen in (("main_alone", gen_main),
                          ("main_plus_helper", gen_help),
                          ("main_plus_shuffled_helper", gen_shuf)):
            entry[name] = arm(actual, gen, seed)
            print("K", k, name, entry[name]["deep_vs_actual"]["mae"],
                  round(time.time() - t0, 1), flush=True)
        mae = {n: entry[n]["deep_vs_actual"]["mae"] for n in
               ("main_alone", "main_plus_helper", "main_plus_shuffled_helper")}
        entry["bars"] = {
            "B1_main_beats_copy": bool(mae["main_alone"] < entry["main_alone"]["copy_seed_mae"]),
            "B2_helper_beats_main": bool(mae["main_plus_helper"] < mae["main_alone"]),
            "B3_helper_beats_shuffled": bool(mae["main_plus_helper"] < mae["main_plus_shuffled_helper"]),
            "B4_spacing_corr_ge_0.99": bool(entry["main_plus_helper"]["deep_vs_actual"]["spacing_corr"] >= 0.99),
            "B5_boundary16_le_actual_plus_0.02": bool(
                entry["main_plus_helper"]["breaking_diagnostics"]["boundary_ratio_16px_gen"] <=
                entry["main_plus_helper"]["breaking_diagnostics"]["boundary_ratio_16px_actual"] + 0.02),
            "B6_main_mae_matches_race26_within_0.01": bool(
                abs(mae["main_alone"] - (3.1055 if k == 320 else 0.4477)) <= 0.01),
        }
        per_k[f"K_{k}"] = entry; gens[k] = (gen_main, gen_help)
    write_mp4(np.concatenate([actual, gens[320][0], gens[320][1]], axis=2),
              os.path.join(OUT, "actual_vs_main_vs_helper_idle.mp4"))
    write_mp4(np.concatenate([actual, gens[480][1]], axis=2),
              os.path.join(OUT, "actual_vs_learned_helper_K480_idle.mp4"))
    mid = 30
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gens[320][0][mid], gens[320][1][mid]], axis=1)),
        0, 255).astype(np.uint8)).save(
        os.path.join(OUT, "actual_vs_main_vs_helper_idle_mid.png"))
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gens[480][1][mid]], axis=1)), 0, 255).astype(np.uint8)).save(
        os.path.join(OUT, "actual_vs_learned_helper_K480_idle_mid.png"))
    form = verdict_template("race27_double_network_idle")
    form["notes"] = "owner eyes judge learned replica video; ablation+bars in results.json"
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"), indent=1)
    res = {"protocol": __doc__,
           "protocol_sha256": hashlib.sha256(__doc__.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "checkpoint_K320_exact_paused_run": CHECKPOINT_K320_EXACT,
           "resume_ablation": per_k,
           "video_shows": "actual | main K320 | main+helper K320; "
                          "second video actual | main+helper K480",
           "bound": "seen-loop memorized main subspace (K480/600); "
                    "helper per-block DC+gain cannot invent detail/novel "
                    "acting; LOCO FAIL stands; helper training subsampled "
                    "60/537 panels declared speed amendment",
           "runtime_s": round(time.time() - t0, 1)}
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print("DONE", res["runtime_s"], flush=True)


if __name__ == "__main__":
    main()

"""Race26 run: diagnose race25 breaking, full-detail learned replica
(60x60 blocks, all 64 DCT freqs == pixel space, PCA K by declared
var-frac>=0.99 criterion, K sweep + memorization ceiling labelled),
side-by-side actual vs learned, numbers vs copy + breaking metrics."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race22.learn import load_loop
from uai.race25.learn import PhaseOscillatorModel, pose_coef, LOOPS
from uai.race26.learn import (K_SWEEP, VAR_FRAC_CRITERION, gram_eig,
                              var_frac, choose_k, delta_weights,
                              generate, diagnostics)
from uai.race19.video import deep_numbers, verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race26")
R20 = os.path.join(ROOT, "examples", "race20")
PROTOCOL = ("Race26 owner: learned pixels full animation breaking. "
 "Diagnose race25 limits (30x30 pooled macroblocks, 15/64 DCT freqs, "
 "PCA K80); fix full-detail: 60x60 blocks no pooling, all 64 DCT "
 "freqs (invertible == pixel space), phase PCA on full-detail "
 "deviation panels, K smallest in sweep (80,160,320,480; 480 "
 "amended in after var-frac@320=0.9861<0.99 known, before any "
 "K480 result, owner no-limits) with var_frac>=0.99; K=full only "
 "as memorization "
 "ceiling, not deliverable; seed idle panel2 only, 60 panels, "
 "identification as race25; numbers vs copy + boundary/laplacian "
 "breaking metrics vs race25 baseline; seen-loop memorized subspace "
 "bound, LOCO FAIL stands; no external intelligence, no own-output "
 "training, training panels race20 representations of actual loops.")


def write_mp4(frames, fps, path):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path


def arm(actual, gen, seed):
    rng = np.random.default_rng(26)
    return {"deep_vs_actual": deep_numbers(actual, gen),
            "copy_seed_mae": round(float(np.abs(
                actual - seed.astype(float)).mean()), 4),
            "shuffled_gen_mae": round(float(np.abs(
                actual - gen[rng.permutation(len(gen))]).mean()), 4),
            "breaking_diagnostics": diagnostics(actual, gen)}


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    panels_all, hashes = {}, {}
    for n in LOOPS:
        uai = os.path.join(R20, f"{n}_v3_budget1.uai")
        hashes[n] = hashlib.sha256(open(uai, "rb").read()).hexdigest()
        panels, _F, _m = load_loop(uai)
        panels_all[n] = panels
        pc = os.path.join(OUT, f"cache_panels_{n}.npy")
        if not os.path.exists(pc):
            np.save(pc, panels)
        print(n, panels.shape, round(time.time() - t0, 1), flush=True)
    seed = panels_all["idle"][2]
    actual = panels_all["idle"][3:63].astype(float)
    res = {"protocol": PROTOCOL,
           "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "own_output_training": False,
           "raw_trace_overlay_in_replica": False,
           "seed_only": True,
           "training_material": "race20 .uai representation panels of "
           "actual loops (budget1 lossy, same as race25); sha256 below",
           "representation_sha256": hashes,
           "diagnosis_race25_breaking": [
               "30x30 macroblocks: 16px cells, 2x2 DCT blocks pooled "
               "(averaged) -> block artifacts, smeared edges",
               "only DCT u+v<=4 (15/64 freqs): high-freq detail "
               "(hair/plaid/blush/line) has no channel to move "
               "through -> ghosting/breaking when character moves",
               "PCA K=80 truncation on top; spacing magnitude "
               "0.659 vs actual 2.193 = motion energy lost"]}
    # ---- race25 baseline regenerated for breaking metrics
    P_all = {n: pose_coef(panels_all[n]) for n in LOOPS}
    m25 = PhaseOscillatorModel(P_all, {})
    gen25, info25 = m25.generate(seed, 60, "phase")
    res["race25_baseline"] = {**info25, **arm(actual, gen25, seed)}
    print("race25", res["race25_baseline"]["deep_vs_actual"]["mae"],
          res["race25_baseline"]["breaking_diagnostics"],
          round(time.time() - t0, 1), flush=True)
    del P_all, m25, gen25
    # ---- full-detail deviation blocks + Gram eig
    order = LOOPS
    blocks, means = [], {}
    for n in order:
        p = panels_all[n].astype(np.float32)
        means[n] = p.mean(0)
        blocks.append((p - means[n][None]).reshape(len(p), -1))
    cache = os.path.join(OUT, "gram_eig_cache.npz")
    if os.path.exists(cache):
        z = np.load(cache); evals, U = z["evals"], z["U"]
        print("eig cache loaded", flush=True)
    else:
        evals, U = gram_eig(blocks)
        np.savez(cache, evals=evals, U=U)
    k_main = choose_k(evals)
    res["full_detail"] = {
        "construction": "60x60 blocks, no pooling, all 64 DCT freqs "
        "x3 (invertible == pixel space); phase PCA on full-detail "
        "deviation panels",
        "deviation_dim_per_panel": int(blocks[0].shape[1]),
        "n_train_panels": int(sum(len(b) for b in blocks)),
        "var_frac_by_K": {str(k): round(var_frac(evals, k), 4)
                          for k in K_SWEEP},
        "K_criterion": f"smallest sweep K with var_frac>="
                       f"{VAR_FRAC_CRITERION}, declared pre-run",
        "K_main": k_main,
        "identified_loop": info25["identified_loop"],
        "identified_phase": info25["identified_phase"],
        "bound": "seen-loop memorized phase advance in learned "
                 "subspace; not novel acting; LOCO FAIL (race25) "
                 "stands, full detail does not fix transfer"}
    print("eig done K_main", k_main, res["full_detail"]["var_frac_by_K"],
          round(time.time() - t0, 1), flush=True)
    # global indices: loops in LOOPS order, 120 each; idle seed phase 2
    idle_off = order.index("idle") * 120
    seed_idx = idle_off + 2
    future_idx = [idle_off + 3 + h for h in range(60)]
    gen_main = None
    for k in list(K_SWEEP) + ["full_ceiling"]:
        kk = len(evals) if k == "full_ceiling" else k
        W = delta_weights(U, kk, seed_idx, future_idx)
        gen = generate(seed, W, blocks, (480, 480, 3))
        entry = arm(actual, gen, seed)
        if k == "full_ceiling":
            entry["bound"] = ("MEMORIZATION CEILING ONLY: delta = "
                              "stored future trajectory; codec "
                              "memorization, not learning, not "
                              "the deliverable")
        res["full_detail"][f"K_{k}"] = entry
        print("K", k, entry["deep_vs_actual"]["mae"],
              entry["deep_vs_actual"]["spacing_replica_median"],
              entry["breaking_diagnostics"], round(time.time() - t0, 1),
              flush=True)
        if k == k_main:
            gen_main = gen
    write_mp4(np.concatenate([actual, gen_main], axis=2), 24,
              os.path.join(OUT, "actual_vs_learned_fulldetail_idle.mp4"))
    mid = 30
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gen_main[mid]], axis=1)), 0, 255).astype(np.uint8)
        ).save(os.path.join(OUT, "actual_vs_learned_fulldetail_idle_mid.png"))
    # zoom crop face/hair region mid panel for breaking inspection
    z = np.concatenate([actual[mid, 40:240, 140:340],
                        gen_main[mid, 40:240, 140:340]], axis=1)
    z = np.repeat(np.repeat(z, 2, axis=0), 2, axis=1)
    Image.fromarray(np.clip(np.round(z), 0, 255).astype(np.uint8)).save(
        os.path.join(OUT, "zoom_mid_actual_vs_learned.png"))
    form = verdict_template("race26_learned_fulldetail_idle")
    form["notes"] = ("owner eyes judge full-detail learned replica "
                     "(seed panel only); seen-loop memorized subspace "
                     "disclosed; K=full ceiling is memorization, "
                     "not the deliverable; LOCO FAIL stands")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"),
              indent=1)
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print("DONE", res["runtime_s"])


if __name__ == "__main__":
    main()

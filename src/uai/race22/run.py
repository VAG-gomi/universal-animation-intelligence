"""Race22 run: fix construction (block-motion + keyframe-delta DCT),
explicit Q/K/V spatial-temporal attention + ablation, LOCO predict
h1/4/8/15 vs persistence/copy + linear, generate held-out idle 60
panels side-by-side, deep numbers. Machine-only."""
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race22.learn import (LOOPS, load_loop, fit, rollout,
                              delta_panel, NB, D, FREQS)
from uai.race21.learn import owner_verdict, require_unlocked
from uai.race19.video import deep_numbers, verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race22")
R20 = os.path.join(ROOT, "examples", "race20")
PROTOCOL = ("Race22: owner fix race21 + attention algorithm. Learn "
 "block-motion + keyframe-delta DCT (30x30 macroblocks, 15 low freqs "
 "x3=45ch) from race20 representations of actual loops only; "
 "construction adds predicted delta coefficients (expression/area "
 "change, no warp/centroids); explicit single-head local spatial-"
 "temporal Q/K/V attention 27 tokens/query diagonal projections "
 "(not transformer, doubt ranking is not attention) with learned Wv; "
 "ablation attention vs no-attention; LOCO h1/4/8/15 panel MAE vs "
 "persistence/copy + linear; generate held-out idle 60 panels seed "
 "panel2 thought doubt/direction/math/verifier; no external "
 "intelligence, no own-output training; bound codec measurement.")

def write_mp4(frames, fps, path):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path

def main():
    os.makedirs(OUT, exist_ok=True)
    verdicts = {n: owner_verdict(n) for n in LOOPS}
    require_unlocked(verdicts)
    data, hashes = {}, {}
    for n in LOOPS:
        uai = os.path.join(R20, f"{n}_v3_budget1.uai")
        hashes[n] = hashlib.sha256(open(uai, "rb").read()).hexdigest()
        panels, F, _man = load_loop(uai)
        data[n] = (panels, F)
        print(n, panels.shape, F.shape, flush=True)
    res = {"protocol": PROTOCOL,
           "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
           "owner_verdict": "100% PASS race20; race21 FAIL, owner: fix that",
           "external_intelligence_in_loop": False,
           "own_output_training": False,
           "training_material": "race20 .uai representations of actual "
                                "loops (delta DCT measured from "
                                "representation panels), sha256 below",
           "representation_sha256": hashes,
           "space": {"macroblocks": [NB, NB], "freqs": FREQS,
                     "channels": D},
           "loco": {}}
    horizons = [1, 4, 8, 15]
    starts = list(range(10, 110, 10))
    for held in LOOPS:
        train = {n: data[n][1] for n in LOOPS if n != held}
        model = fit(train)
        panels, F = data[held]
        entry = {"train_loops": sorted(train), "params": model.params,
                 "gain_fitted_train": round(model.gain, 4),
                 "attention_beta_mean": round(float(model.beta.mean()), 4),
                 "attention_beta_range": [round(float(model.beta.min()), 4),
                                          round(float(model.beta.max()), 4)],
                 "starts": starts, "horizons": {}}
        arms = ["attention", "no_attention", "persistence",
                "linear", "oracle_macro_delta"]
        sums = {k: {h: 0.0 for h in horizons} for k in arms}
        for start in starts:
            pa, _ = rollout(model, panels, F, start, 15, True)
            pn, _ = rollout(model, panels, F, start, 15, False)
            cur = panels[start].astype(np.float32); po = []
            for h in range(15):
                cur = cur + delta_panel(F[start + h]); po.append(cur.copy())
            dpanel = panels[start].astype(float) - panels[start - 1]
            cand = {"attention": pa, "no_attention": pn,
                    "oracle_macro_delta": np.array(po),
                    "persistence": np.repeat(
                        panels[start][None].astype(float), 15, axis=0),
                    "linear": np.stack([panels[start] + (h + 1) * dpanel
                                        for h in range(15)])}
            for k, v in cand.items():
                for h in horizons:
                    sums[k][h] += float(np.abs(
                        v[h - 1] - panels[start + h].astype(float)).mean())
            del pa, pn, po, cand
        for h in horizons:
            entry["horizons"][str(h)] = {
                k: round(sums[k][h] / len(starts), 4) for k in arms}
        res["loco"][held] = entry
        print(held, entry["horizons"], "gain", entry["gain_fitted_train"],
              "beta", entry["attention_beta_mean"], flush=True)
        if held == "idle":
            idle_model = model
    # generation: idle held out, seed panel 2, 60 panels, thought on
    held = "idle"; panels, F = data[held]
    train_spacing = float(np.median(np.concatenate([
        np.abs(np.diff(data[n][0].astype(float), axis=0)).mean(
            axis=(1, 2, 3)) for n in LOOPS if n != held])))
    gen = {}
    for label, use_attn in (("attention", True), ("no_attention", False)):
        g, log = rollout(idle_model, panels, F, 2, 60, use_attn,
                         thought=True,
                         train_spacing_median=train_spacing)
        actual = panels[3:63].astype(float)
        rng = np.random.default_rng(22)
        gen[label] = {
            "deep_vs_actual": deep_numbers(actual, g),
            "copy_seed_mae": round(float(np.abs(
                actual - panels[2].astype(float)).mean()), 4),
            "shuffled_gen_mae": round(float(np.abs(
                actual - g[rng.permutation(len(g))]).mean()), 4),
            "race21_warp_mae": 28.42,
            "thought_log": log}
        if label == "attention":
            gen_panels = g
    res["generation"] = {"held_loop": held, "panels": 60,
                         "seed": "representation panel 2 (declared) + "
                                 "measured delta context",
                         "train_spacing_median": round(train_spacing, 4),
                         **gen}
    actual = panels[3:63].astype(float)
    write_mp4(np.concatenate([actual, gen_panels], axis=2), 24,
              os.path.join(OUT, "prediction_vs_actual_idle.mp4"))
    mid = 30
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gen_panels[mid]], axis=1)), 0, 255).astype(np.uint8)
        ).save(os.path.join(OUT, "prediction_vs_actual_idle_mid.png"))
    form = verdict_template("race22_generated_idle_prediction")
    form["notes"] = ("owner eyes judge generated sequence; attention "
                     "ablation in results.json")
    with open(os.path.join(OUT, "owner_verdict_form.json"), "w") as f:
        json.dump(form, f, indent=1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("GEN attn MAE", gen["attention"]["deep_vs_actual"]["mae"],
          "noattn", gen["no_attention"]["deep_vs_actual"]["mae"],
          "copy", gen["attention"]["copy_seed_mae"])

if __name__ == "__main__":
    main()

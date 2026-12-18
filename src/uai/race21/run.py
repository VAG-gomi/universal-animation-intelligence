"""Race21 run: record owner 100% PASS, unlock video learning,
learn grammar LOCO from representations only, generate new panels."""
import hashlib, json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import (LOOPS, owner_verdict, require_unlocked,
    load_representation, features, fit_grammar, rollout,
    secondary_lags, timing_grammar, generate_sequence)
from uai.race20.compact import reconstruct_v3
from uai.race19.video import deep_numbers, verdict_template

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race21")
R20 = os.path.join(ROOT, "examples", "race20")
PROTOCOL = ("Race21: owner 100% PASS all fields 5 avatar loops, "
 "video learning unlocked actual animation; learn displacement/"
 "timing/secondary grammar from race20 representation eye "
 "measurements only, LOCO held-out panel prediction h1/4/8/15 vs "
 "persistence+linear, generate new sequence machine thought warp "
 "seed=representation panel0, no external intelligence, no "
 "own-output training; bound codec measurement not semantic.")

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
    with open(os.path.join(OUT, "owner_verdicts.json"), "w") as f:
        json.dump(verdicts, f, indent=1)
    for n, v in verdicts.items():  # record PASS where UNJUDGED stood
        with open(os.path.join(R20, f"verdict_{n}.json"), "w") as f:
            json.dump(v, f, indent=1)
    data, hashes = {}, {}
    for n in LOOPS:
        uai = os.path.join(R20, f"{n}_v3_budget1.uai")
        hashes[n] = hashlib.sha256(open(uai, "rb").read()).hexdigest()
        st, man = load_representation(uai)
        data[n] = features(st)
    res = {"protocol": PROTOCOL,
           "protocol_sha256": hashlib.sha256(PROTOCOL.encode()).hexdigest(),
           "owner_verdict": "100% PASS all fields, 5 loops",
           "learning": "UNLOCKED video, actual animation only",
           "external_intelligence_in_loop": False,
           "own_output_training": False,
           "training_material": "race20 .uai st.json eye measurements "
                                "(actual loops), sha256 below",
           "representation_sha256": hashes, "loco": {}}
    horizons = [1, 4, 8, 15]
    for held in LOOPS:
        train = {n: data[n] for n in LOOPS if n != held}
        model = fit_grammar(train)
        X, S = data[held]
        entry = {"train_loops": sorted(train),
                 "params": model["params"],
                 "n_train_transitions": model["n_train_transitions"],
                 "secondary_lags_train": secondary_lags(train),
                 "timing_train": timing_grammar(train), "horizons": {}}
        for h in horizons:
            errs = {"grammar": [], "persistence": [], "linear": []}
            sp_err, sp_true, sp_pred = [], [], []
            for start in range(2, len(X) - h):
                pred, sp = rollout(model, X, S, start, h)
                true = X[start + 1:start + 1 + h]
                errs["grammar"].append(((pred - true) ** 2).mean())
                errs["persistence"].append(
                    ((X[start] - true) ** 2).mean())
                lin = X[start] + np.outer(np.arange(1, h + 1),
                                          X[start] - X[start - 1])
                errs["linear"].append(((lin - true) ** 2).mean())
                sp_err.append(abs(sp[-1] - S[start + h - 1]))
                sp_true.append(S[start + h - 1]); sp_pred.append(sp[-1])
            entry["horizons"][str(h)] = {
                k: round(float(np.mean(v)), 8) for k, v in errs.items()}
            entry["horizons"][str(h)]["spacing_mae"] = round(
                float(np.mean(sp_err)), 4)
            entry["horizons"][str(h)]["spacing_corr"] = round(float(
                np.corrcoef(sp_true, sp_pred)[0, 1]), 4)
        res["loco"][held] = entry
    # generation demo: idle held out, seed = representation panel0,
    # predicted panels 3..62 vs actual representation panels
    held = "idle"
    train = {n: data[n] for n in LOOPS if n != held}
    model = fit_grammar(train)
    X, S = data[held]
    pred_X, pred_S = rollout(model, X, S, 2, 60)
    rep, _, _ = reconstruct_v3(os.path.join(R20, f"{held}_v3_budget1.uai"))
    seed, actual = rep[2], rep[3:63]
    gen, log = generate_sequence(seed, pred_X, X[2])
    copy_seed = np.repeat(seed[None], len(gen), axis=0)
    rng = np.random.default_rng(21)
    shuffled = gen[rng.permutation(len(gen))]
    res["generation"] = {
        "held_loop": held, "panels": int(len(gen)),
        "seed": "representation panel 2 reconstruction (declared)",
        "deep_vs_actual": deep_numbers(actual, gen),
        "copy_seed_mae": round(float(np.abs(actual - copy_seed).mean()), 4),
        "shuffled_gen_mae": round(float(np.abs(actual - shuffled).mean()), 4),
        "feature_mse_pred_vs_actual": round(float(
            ((pred_X - X[3:63]) ** 2).mean()), 8),
        "thought_log_mean_centroid_err": round(float(np.mean(
            [e["verifier_centroid_err"] for e in log])), 5),
        "thought_log": log}
    write_mp4(np.concatenate([actual, gen], axis=2), 24,
              os.path.join(OUT, "prediction_vs_actual_idle.mp4"))
    mid = len(gen) // 2
    Image.fromarray(np.clip(np.round(np.concatenate(
        [actual[mid], gen[mid]], axis=1)), 0, 255).astype(np.uint8)
        ).save(os.path.join(OUT, "prediction_vs_actual_idle_mid.png"))
    form = verdict_template("race21_generated_idle_prediction")
    form["notes"] = "owner eyes judge generated sequence; learning " \
                    "already unlocked by race20 100% PASS"
    with open(os.path.join(OUT, "owner_verdict_form.json"), "w") as f:
        json.dump(form, f, indent=1)
    with open(os.path.join(OUT, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    for held in LOOPS:
        e = res["loco"][held]["horizons"]
        print(held, {h: (e[h]["grammar"], e[h]["persistence"],
                         e[h]["linear"]) for h in e})
    g = res["generation"]
    print("gen MAE", g["deep_vs_actual"]["mae"], "copy", g["copy_seed_mae"],
          "shuffled", g["shuffled_gen_mae"])

if __name__ == "__main__":
    main()

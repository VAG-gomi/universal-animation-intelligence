"""Race33 run: LOCO confidence-gated velocity, video idle."""
import gc, hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race22.learn import delta_panel
from uai.race19.video import verdict_template
from uai.race31.learn import PCModel, SEED, HORIZON
from uai.race32.learn import (DeltaDynamics, seed_velocity,
                              inner_delta_residuals, horizon_gains,
                              apply_gain)
from uai.race33.learn import confidence_gate, apply_gate, TAU

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race33")
R26 = os.path.join(ROOT, "examples", "race26")
R31 = os.path.join(ROOT, "examples", "race31")


def metrics(actual, gen):
    """actual/gen (60,480,480,3) float; chunked MAE + spacing."""
    mae_f, so, sr = [], [], []
    prev_a = prev_g = None
    for t in range(len(actual)):
        a, g = actual[t], np.clip(gen[t], 0, 255)
        mae_f.append(np.abs(a - g).mean())
        if prev_a is not None:
            so.append(np.abs(a - prev_a).mean())
            sr.append(np.abs(g - prev_g).mean())
        prev_a, prev_g = a, g
    so, sr = np.array(so), np.array(sr)
    return {"mae": round(float(np.mean(mae_f)), 4),
            "mae_first_mid_last": [round(float(mae_f[i]), 4)
                                   for i in (0, 29, 59)],
            "spacing_actual_median": round(float(np.median(so)), 4),
            "spacing_gen_median": round(float(np.median(sr)), 4),
            "spacing_median_ratio": round(
                float(np.median(sr) / max(np.median(so), 1e-9)), 4),
            "spacing_corr": round(float(np.corrcoef(so, sr)[0, 1]), 4)
            if so.std() > 0 and sr.std() > 0 else None}


def gen_panels(seed_panel, delta):
    out = np.empty((len(delta), 480, 480, 3), np.float32)
    for t in range(len(delta)):
        out[t] = seed_panel.astype(np.float32) + delta_panel(delta[t])
    return out


def write_mp4(frames_u8, fps, path):
    h, w = frames_u8.shape[1], frames_u8.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=frames_u8.tobytes())
    assert p.returncode == 0, path


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(R26, f"cache_panels_{n}.npy"))
              for n in LOOPS}
    P = {n: np.load(os.path.join(R31, f"cache_pose_{n}.npy"))
         for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE33_PROTOCOL.md")).read()
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "tau": TAU, "external_intelligence_in_loop": False,
           "own_output_training": False, "folds": {}}
    idle_vid = {}
    for held in LOOPS:
        train = {n: P[n] for n in LOOPS if n != held}
        model = PCModel(train)
        dyn = DeltaDynamics(model, velocity_only=True)
        delta_raw = dyn.delta_coef(
            dyn.rollout_delta_scores(seed_velocity(model, P[held])))
        inner = inner_delta_residuals(train, velocity_only=True)
        gains = horizon_gains(inner)
        gate, gstats = confidence_gate(inner)
        gate_shuf, _ = confidence_gate(inner, shuffled=True)
        arms = {"copy": np.zeros_like(delta_raw),
                "velocity_ungated": delta_raw,
                "velocity_global_gain": apply_gain(delta_raw, gains),
                "confidence_gated": apply_gate(delta_raw, gate),
                "shuffled_confidence": apply_gate(delta_raw, gate_shuf)}
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON].astype(np.float32)
        fold = {"gate": gstats,
                "global_gain_mean": round(float(gains.mean()), 4),
                "arms": {}}
        for name, delta in arms.items():
            gen = gen_panels(panels[held][SEED], delta)
            fold["arms"][name] = metrics(actual, gen)
            if held == "idle" and name in ("confidence_gated",
                                           "velocity_global_gain"):
                idle_vid[name] = np.clip(np.round(gen), 0, 255).astype(np.uint8)
            print(held, name, fold["arms"][name], round(time.time() - t0, 1),
                  flush=True)
            del gen
        res["folds"][held] = fold
        json.dump(res, open(os.path.join(OUT, "results_partial.json"), "w"),
                  indent=1)
        del inner, arms, delta_raw, gate, gate_shuf, model, dyn
        gc.collect()
    names = list(res["folds"]["idle"]["arms"])
    mean = {a: round(float(np.mean([res["folds"][h]["arms"][a]["mae"]
                                    for h in LOOPS])), 4) for a in names}
    spcorr = {a: round(float(np.mean(
        [res["folds"][h]["arms"][a]["spacing_corr"] or 0 for h in LOOPS])), 4)
        for a in names}
    spratio = {a: round(float(np.mean(
        [res["folds"][h]["arms"][a]["spacing_median_ratio"]
         for h in LOOPS])), 4) for a in names}
    res["mean_mae"] = mean; res["mean_spacing_corr"] = spcorr
    res["mean_spacing_median_ratio"] = spratio
    bars = {"B1_conf_beats_copy": mean["confidence_gated"] < mean["copy"],
            "B2_conf_beats_global_and_shuffled":
                mean["confidence_gated"] < mean["velocity_global_gain"]
                and mean["confidence_gated"] < mean["shuffled_confidence"],
            "B3_spacing_corr_gt_0.5": spcorr["confidence_gated"] > 0.5,
            "B4_not_paused_ratio_ge_0.5": spratio["confidence_gated"] >= 0.5}
    res["bars"] = bars
    res["step3_pass"] = bool(bars["B1_conf_beats_copy"]
                             and bars["B2_conf_beats_global_and_shuffled"]
                             and bars["B3_spacing_corr_gt_0.5"])
    actual_idle = panels["idle"][SEED + 1:SEED + 1 + HORIZON]
    vid = np.concatenate([actual_idle, idle_vid["confidence_gated"],
                          idle_vid["velocity_global_gain"]], axis=2)
    write_mp4(vid, 24, os.path.join(
        OUT, "actual_vs_confidence_vs_globalgain_idle_loco.mp4"))
    Image.fromarray(vid[30]).save(os.path.join(OUT, "loco_idle_mid.png"))
    form = verdict_template("race33_loco_idle")
    form["notes"] = ("owner eyes: LOCO unseen idle, actual|confidence-"
                     "gated velocity (move sure, UNKNOWN hold)|global-gain "
                     "velocity; seed context panels 0-2 only")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"),
              indent=1)
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean_mae": mean, "mean_spacing_corr": spcorr,
                      "mean_spacing_median_ratio": spratio, "bars": bars,
                      "step3_pass": res["step3_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))


if __name__ == "__main__":
    main()

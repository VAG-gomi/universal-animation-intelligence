"""Race32 run: LOCO arms, video idle actual|main|best-ablation."""
import gc, hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race22.learn import delta_panel
from uai.race19.video import deep_numbers, verdict_template
from uai.race31.learn import (PCModel, template_delta,
                              jepa_rollout_scores, SEED, HORIZON, K)
from uai.race32.learn import (DeltaDynamics, seed_velocity,
                              inner_delta_residuals, horizon_gains,
                              apply_gain, gained_inner,
                              fit_attention_beta, attention_correction,
                              HorizonHelper)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race32")
R26 = os.path.join(ROOT, "examples", "race26")
R31 = os.path.join(ROOT, "examples", "race31")


def write_mp4(frames, fps, path):
    h, w = frames.shape[1], frames.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=np.clip(np.round(frames), 0, 255).astype(np.uint8).tobytes())
    assert p.returncode == 0, path


def gen_panels(seed_panel, delta):
    return np.array([seed_panel.astype(np.float32) + delta_panel(delta[t])
                     for t in range(len(delta))])


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels, P = {}, {}
    for n in LOOPS:
        panels[n] = np.load(os.path.join(R26, f"cache_panels_{n}.npy"))
        P[n] = np.load(os.path.join(R31, f"cache_pose_{n}.npy"))
    proto = open(os.path.join(ROOT, "docs", "RACE32_PROTOCOL.md")).read()
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "own_output_training": False, "folds": {}}
    idle_gens = {}
    for held in LOOPS:
        train = {n: P[n] for n in LOOPS if n != held}
        model = PCModel(train)
        seed_panel = panels[held][SEED]
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON].astype(float)
        # main: seed-relative delta dynamics, identity constant
        dyn = DeltaDynamics(model)
        dsc = dyn.rollout_delta_scores(seed_velocity(model, P[held]))
        delta_raw = dyn.delta_coef(dsc)
        inner = inner_delta_residuals(train)
        gains = horizon_gains(inner)
        delta_main = apply_gain(delta_raw, gains)
        inner_g = gained_inner(inner, gains)
        # velocity-only ablation
        dyn_v = DeltaDynamics(model, velocity_only=True)
        delta_v_raw = dyn_v.delta_coef(
            dyn_v.rollout_delta_scores(seed_velocity(model, P[held])))
        gains_v = horizon_gains(inner_delta_residuals(
            train, velocity_only=True))
        delta_vel = apply_gain(delta_v_raw, gains_v)
        # attention / helper on gained inner residuals
        beta, scale = fit_attention_beta(inner_g)
        delta_att = delta_main + attention_correction(delta_main, beta,
                                                      scale)
        helper = HorizonHelper(inner_g)
        delta_help = delta_main + helper.correction()
        delta_shuf = delta_main + helper.correction(shuffled=True)
        # JEPA identity-constant: seed score 0 (mean pose)
        jscores, jinfo = jepa_rollout_scores(
            model, np.zeros(K, np.float32), epochs=120)
        delta_jepa = model.delta_coef(jscores, np.zeros(K, np.float32))
        # controls
        delta_templ, tloop, tph = template_delta(model, P[held][SEED])
        s_seed31 = model.seed_score(P[held][SEED])
        delta_r31 = model.delta_coef(model.rollout_scores(s_seed31),
                                     s_seed31)
        arms = {"copy": np.zeros_like(delta_main), "template": delta_templ,
                "race31_main_control": delta_r31,
                "main": delta_main, "main_nogain": delta_raw,
                "velocity_only": delta_vel,
                "main_attention": delta_att, "main_helper": delta_help,
                "main_helper_shuffled": delta_shuf,
                "main_jepa": delta_jepa}
        fold = {"identified_template_loop": tloop, "template_phase": tph,
                "pc_var_frac_K48": round(model.var_frac, 4),
                "gain_first_mid_last": [round(float(gains[i]), 4)
                                        for i in (0, 29, 59)],
                "gain_mean": round(float(gains.mean()), 4),
                "attention_beta_mean": round(float(beta.mean()), 4),
                "jepa": jinfo, "arms": {}}
        for name, delta in arms.items():
            gen = gen_panels(seed_panel, delta)
            fold["arms"][name] = deep_numbers(actual, gen)
            if held == "idle" and name in ("main", "main_attention",
                                           "main_helper", "main_jepa"):
                idle_gens[name] = gen
            del gen
            print(held, name, fold["arms"][name]["mae"],
                  fold["arms"][name].get("spacing_corr"),
                  round(time.time() - t0, 1), flush=True)
        res["folds"][held] = fold
        json.dump(res, open(os.path.join(OUT, "results_partial.json"),
                            "w"), indent=1)
        del inner, inner_g, arms, delta_main, delta_raw, delta_vel
        gc.collect()
    names = list(res["folds"]["idle"]["arms"])
    mean = {a: round(float(np.mean([res["folds"][h]["arms"][a]["mae"]
                                    for h in LOOPS])), 4) for a in names}
    spcorr = {a: round(float(np.mean(
        [res["folds"][h]["arms"][a]["spacing_corr"] or 0 for h in LOOPS])), 4)
        for a in names}
    res["mean_mae"] = mean; res["mean_spacing_corr"] = spcorr
    bars = {"B1_main_beats_copy": mean["main"] < mean["copy"],
            "B2_main_beats_template": mean["main"] < mean["template"],
            "B3_spacing_corr_gt_0.5": spcorr["main"] > 0.5,
            "B4_attention_beats_main": mean["main_attention"] < mean["main"],
            "B4_helper_beats_main_and_shuffled":
                mean["main_helper"] < mean["main"]
                and mean["main_helper"] < mean["main_helper_shuffled"],
            "B4_jepa_beats_main": mean["main_jepa"] < mean["main"],
            "B5_main_beats_race31_control":
                mean["main"] < mean["race31_main_control"]}
    res["bars"] = bars
    res["step3_pass"] = bool(bars["B1_main_beats_copy"]
                             and bars["B2_main_beats_template"]
                             and bars["B3_spacing_corr_gt_0.5"])
    res["step4_animate_reality"] = ("RUN" if res["step3_pass"] else
        "NOT RUN: step3 FAIL kept per protocol, no rescue")
    abl = min(["main_attention", "main_helper", "main_jepa"],
              key=lambda a: mean[a])
    res["video_best_ablation"] = abl
    actual_idle = panels["idle"][SEED + 1:SEED + 1 + HORIZON].astype(float)
    vid = np.concatenate([actual_idle, idle_gens["main"],
                          idle_gens[abl]], axis=2)
    write_mp4(vid, 24, os.path.join(
        OUT, "actual_vs_main_vs_ablation_idle_loco.mp4"))
    Image.fromarray(np.clip(np.round(vid[30]), 0, 255).astype(np.uint8)
                    ).save(os.path.join(OUT, "loco_idle_mid.png"))
    form = verdict_template("race32_loco_idle")
    form["notes"] = ("owner eyes: LOCO unseen idle, actual|main delta-"
                     "dynamics identity-constant|best ablation; seed "
                     "context panels 0-2 only")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"),
              indent=1)
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean_mae": mean, "mean_spacing_corr": spcorr,
                      "bars": bars, "step3_pass": res["step3_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))


if __name__ == "__main__":
    main()

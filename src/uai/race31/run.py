"""Race31 run: LOCO arms panel MAE, video idle actual|main|best-ablation."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race22.learn import delta_panel
from uai.race25.learn import pose_coef
from uai.race19.video import deep_numbers, verdict_template
from uai.race31.learn import (PCModel, template_delta, inner_residuals,
                              fit_attention_beta, attention_correction,
                              Helper, jepa_rollout_scores, SEED, HORIZON)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race31")
R26 = os.path.join(ROOT, "examples", "race26")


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
        pc = os.path.join(OUT, f"cache_pose_{n}.npy")
        if os.path.exists(pc):
            P[n] = np.load(pc)
        else:
            P[n] = pose_coef(panels[n]); np.save(pc, P[n])
        print(n, P[n].shape, round(time.time() - t0, 1), flush=True)
    proto = open(os.path.join(ROOT, "docs", "RACE31_PROTOCOL.md")).read()
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "own_output_training": False, "folds": {}}
    idle_gens = {}
    for held in LOOPS:
        train = {n: P[n] for n in LOOPS if n != held}
        model = PCModel(train)
        seed_panel = panels[held][SEED]
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON].astype(float)
        s_seed = model.seed_score(P[held][SEED])
        scores = model.rollout_scores(s_seed)
        delta_main = model.delta_coef(scores, s_seed)
        delta_templ, tloop, tph = template_delta(model, P[held][SEED])
        inner = inner_residuals(train)
        beta, scale = fit_attention_beta(inner)
        delta_att = delta_main + attention_correction(delta_main, beta, scale)
        helper = Helper(inner)
        seed_resid = ((P[held][SEED] - model.global_mean)
                      - model.recon_dev(s_seed[None])[0]).astype(np.float32)
        delta_help = delta_main + helper.correction(seed_resid)
        delta_shuf = delta_main + helper.correction(seed_resid, shuffled=True)
        delta_unanch = delta_main - seed_resid[None]
        jscores, jinfo = jepa_rollout_scores(model, s_seed)
        delta_jepa = model.delta_coef(jscores, s_seed)
        arms = {"copy": np.zeros_like(delta_main), "template": delta_templ,
                "main": delta_main, "main_attention": delta_att,
                "main_helper": delta_help, "main_helper_shuffled": delta_shuf,
                "main_unanchored": delta_unanch, "main_jepa": delta_jepa}
        fold = {"identified_template_loop": tloop, "template_phase": tph,
                "pc_var_frac_K48": round(model.var_frac, 4),
                "attention_beta_mean": round(float(beta.mean()), 4),
                "helper_alpha_mean": round(float(helper.alpha.mean()), 4),
                "jepa": jinfo, "arms": {}}
        for name, delta in arms.items():
            gen = gen_panels(seed_panel, delta)
            fold["arms"][name] = deep_numbers(actual, gen)
            if held == "idle":
                idle_gens[name] = gen
            print(held, name, fold["arms"][name]["mae"],
                  fold["arms"][name].get("spacing_corr"),
                  round(time.time() - t0, 1), flush=True)
        res["folds"][held] = fold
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
            "B4_jepa_beats_main": mean["main_jepa"] < mean["main"]}
    res["bars"] = bars
    res["step3_pass"] = bool(bars["B1_main_beats_copy"]
                             and bars["B2_main_beats_template"]
                             and bars["B3_spacing_corr_gt_0.5"])
    res["step4_animate_reality"] = ("RUN" if res["step3_pass"] else
        "NOT RUN: step3 FAIL kept per protocol, no rescue")
    # video idle actual | main | best ablation by mean MAE
    abl = min(["main_attention", "main_helper", "main_jepa"],
              key=lambda a: mean[a])
    res["video_best_ablation"] = abl
    actual_idle = panels["idle"][SEED + 1:SEED + 1 + HORIZON].astype(float)
    vid = np.concatenate([actual_idle, idle_gens["main"],
                          idle_gens[abl]], axis=2)
    write_mp4(vid, 24, os.path.join(
        OUT, "actual_vs_main_vs_ablation_idle_loco.mp4"))
    mid = 30
    Image.fromarray(np.clip(np.round(vid[mid]), 0, 255).astype(np.uint8)
                    ).save(os.path.join(OUT, "loco_idle_mid.png"))
    form = verdict_template("race31_loco_idle")
    form["notes"] = ("owner eyes: LOCO unseen idle, actual|main|best "
                     "ablation; seed context panels 0-2 only")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"), "w"),
              indent=1)
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean_mae": mean, "mean_spacing_corr": spcorr,
                      "bars": bars, "step3_pass": res["step3_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))


if __name__ == "__main__":
    main()

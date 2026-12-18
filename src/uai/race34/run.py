"""Race34 run: LOCO connected drive, ablations, video idle."""
import gc, hashlib, json, os, subprocess, sys, time
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race22.learn import delta_panel
from uai.race19.video import verdict_template
from uai.race31.learn import SEED, HORIZON
from uai.race6.identity_hand import descriptor_v2, descriptor_v2_distance
from uai.race34.learn import (st_panels, retrieve, drive_delta,
                              mean_drive, st_envelope_scale,
                              capacitor_envelope, physical_secondary)

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race34")
ID_THRESH = 0.20


def metrics(actual, gen):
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
            "spacing_median_ratio": round(
                float(np.median(sr) / max(np.median(so), 1e-9)), 4),
            "spacing_corr": round(float(np.corrcoef(so, sr)[0, 1]), 4)
            if so.std() > 0 and sr.std() > 0 else None}


def gen_panels(seed_panel, delta, seed_desc=None, gate=False):
    """seed anchor + delta; identity evaluator gate if requested.
    Returns panels, identity stats."""
    out = np.empty((len(delta), 480, 480, 3), np.float32)
    dists, interventions = [], 0
    for t in range(len(delta)):
        d = delta[t]
        for _ in range(4):
            panel = seed_panel.astype(np.float32) + delta_panel(d)
            if seed_desc is None:
                break
            desc = descriptor_v2(Image.fromarray(
                np.clip(np.round(panel), 0, 255).astype(np.uint8)))
            dist = descriptor_v2_distance(seed_desc, desc)["combined"]
            if not gate or dist <= ID_THRESH:
                break
            d = d * 0.9; interventions += 1
        if seed_desc is not None:
            dists.append(dist)
        out[t] = panel
    stats = {"identity_dist_mean": round(float(np.mean(dists)), 4)
             if dists else None,
             "identity_dist_max": round(float(np.max(dists)), 4)
             if dists else None,
             "identity_interventions": interventions}
    return out, stats


def write_mp4(frames_u8, fps, path):
    h, w = frames_u8.shape[1], frames_u8.shape[2]
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", path],
        input=frames_u8.tobytes())
    assert p.returncode == 0, path


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(
        ROOT, "examples", "race26", f"cache_panels_{n}.npy"))
        for n in LOOPS}
    P = {n: np.load(os.path.join(
        ROOT, "examples", "race31", f"cache_pose_{n}.npy"))
        for n in LOOPS}
    ST = {n: st_panels(os.path.join(
        ROOT, "examples", "race29", f"S_t_{n}.json")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs", "RACE34_PROTOCOL.md")).read()
    res = {"protocol_sha256": hashlib.sha256(proto.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "own_output_training": False,
           "identity_in_dynamics_state": False, "folds": {}}
    idle_vid = {}
    for held in LOOPS:
        train = {n: P[n] for n in LOOPS if n != held}
        train_st = {n: ST[n] for n in LOOPS if n != held}
        loop, start, score, cos = retrieve(train, train_st, P[held],
                                           ST[held], use_st=True)
        loop_ns, start_ns, _, _ = retrieve(train, train_st, P[held],
                                           ST[held], use_st=False)
        env, t_rel = capacitor_envelope(ST[held])
        scale = st_envelope_scale(ST[held], ST[loop], start)

        def build(delta, use_env=True, use_phys=True, use_scale=True):
            d = delta * (scale if use_scale else 1.0)
            if use_env:
                d = d * env[:, None, None, None]
            if use_phys:
                d = d + physical_secondary(d, ST[held])
            return d.astype(np.float32)

        base = drive_delta(train, loop, start)
        rng = np.random.default_rng(34)
        incr = np.diff(np.concatenate(
            [np.zeros_like(base[:1]), base], 0), axis=0)
        shuffled = np.cumsum(incr[rng.permutation(HORIZON)], 0)
        arms = {
            "copy": (np.zeros_like(base), False),
            "full": (build(base), True),
            "no_trace": (build(mean_drive(train)), True),
            "no_st": (build(drive_delta(train, loop_ns, start_ns),
                            use_scale=False), True),
            "no_capacitor": (build(base, use_env=False), True),
            "no_physical": (build(base, use_phys=False), True),
            "no_identity_eval": (build(base), False),
            "shuffled_drive": (build(shuffled.astype(np.float32)), True),
        }
        seed_panel = panels[held][SEED]
        seed_desc = descriptor_v2(Image.fromarray(seed_panel))
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON].astype(
            np.float32)
        fold = {"retrieved": {"loop": loop, "start": int(start),
                              "score": round(score, 4),
                              "coef_cos": round(cos, 4),
                              "no_st_loop": loop_ns,
                              "no_st_start": int(start_ns)},
                "st_scale": round(scale, 4),
                "capacitor_t_release": round(t_rel, 2), "arms": {}}
        for name, (delta, gate) in arms.items():
            gen, idstats = gen_panels(seed_panel, delta, seed_desc,
                                      gate=gate)
            fold["arms"][name] = {**metrics(actual, gen), **idstats}
            if held == "idle" and name in ("full", "no_trace"):
                idle_vid[name] = np.clip(np.round(gen), 0, 255).astype(
                    np.uint8)
            print(held, name, fold["arms"][name],
                  round(time.time() - t0, 1), flush=True)
            del gen
        res["folds"][held] = fold
        json.dump(res, open(os.path.join(OUT, "results_partial.json"),
                            "w"), indent=1)
        del arms, base, shuffled; gc.collect()
    names = list(res["folds"]["idle"]["arms"])
    def mean_of(key):
        return {a: round(float(np.mean(
            [res["folds"][h]["arms"][a][key] or 0 for h in LOOPS])), 4)
            for a in names}
    res["mean_mae"] = mean_of("mae")
    res["mean_spacing_corr"] = mean_of("spacing_corr")
    res["mean_spacing_median_ratio"] = mean_of("spacing_median_ratio")
    res["mean_identity_dist"] = mean_of("identity_dist_mean")
    m, sc, sr, idd = (res["mean_mae"], res["mean_spacing_corr"],
                      res["mean_spacing_median_ratio"],
                      res["mean_identity_dist"])
    bars = {"B1_full_beats_copy": m["full"] < m["copy"],
            "B2_not_paused_ratio_ge_0.5": sr["full"] >= 0.5,
            "B3_spacing_corr_gt_0.5": sc["full"] > 0.5,
            "B4_identity_bounded": idd["full"] <= ID_THRESH
                and idd["full"] <= idd["no_identity_eval"],
            "B5_drive_attribution": m["full"] < m["shuffled_drive"]
                and sr["full"] > sr["no_trace"]}
    res["bars"] = bars
    res["step3_pass"] = bool(bars["B1_full_beats_copy"]
                             and bars["B2_not_paused_ratio_ge_0.5"]
                             and bars["B3_spacing_corr_gt_0.5"])
    actual_idle = panels["idle"][SEED + 1:SEED + 1 + HORIZON]
    vid = np.concatenate([actual_idle, idle_vid["full"],
                          idle_vid["no_trace"]], axis=2)
    write_mp4(vid, 24, os.path.join(
        OUT, "actual_vs_full_vs_notrace_idle_loco.mp4"))
    Image.fromarray(vid[30]).save(os.path.join(OUT, "loco_idle_mid.png"))
    form = verdict_template("race34_loco_idle")
    form["notes"] = ("owner eyes: LOCO unseen idle, actual|full "
                     "connected drive (identity anchor, TRACE+S_t+"
                     "capacitor+physical)|no-TRACE ablation; seed "
                     "panels 0-2 only")
    json.dump(form, open(os.path.join(OUT, "owner_verdict_form.json"),
                         "w"), indent=1)
    res["runtime_s"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps({"mean_mae": m, "mean_spacing_corr": sc,
                      "mean_spacing_median_ratio": sr,
                      "mean_identity_dist": idd, "bars": bars,
                      "step3_pass": res["step3_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))


if __name__ == "__main__":
    main()

"""Race36: gate-free warp LOCO acting. See RACE36_PROTOCOL.md.

Owner ruling: the gate components added in race34/35 are removed
from the construction loop entirely -- not imported, not called,
nothing rejects or reshapes output. Construction is warp only:
seed panel own pixels resampled by smoothed block flow, no
additive delta of another video (no ghost). Acting is scored
against held-out actual panels; likeness is not evaluated here.
"""
import hashlib, json, os, re, subprocess, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race31.learn import SEED, HORIZON
from uai.race35.construction import block_flow, smooth_flow, warp_panel

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race36")
BANNED = ["identity_gate", "descriptor", "mediapipe", "pose",
          "hand", "anatomy"]


def boundary16(panel):
    """Diagnostic only: gradient on 16px borders vs inside."""
    g = np.abs(np.diff(panel.astype(np.float32).mean(axis=2), axis=1))
    cols = np.arange(g.shape[1])
    on = g[:, (cols + 1) % 16 == 0].mean()
    off = g[:, (cols + 1) % 16 != 0].mean()
    return float(on / max(off, 1e-9))


def metrics(gen, actual):
    gen = gen.astype(np.float32); actual = actual.astype(np.float32)
    so = np.abs(np.diff(actual, axis=0)).mean(axis=(1, 2, 3))
    sr = np.abs(np.diff(gen, axis=0)).mean(axis=(1, 2, 3))
    return {
        "mae_vs_actual": round(float(np.abs(gen - actual).mean()), 4),
        "spacing_ratio": round(float(np.median(sr) /
                                     max(np.median(so), 1e-9)), 4),
        "spacing_corr": round(float(np.corrcoef(so, sr)[0, 1]), 4)
        if sr.std() > 0 else None,
        "boundary16_median": round(float(np.median(
            [boundary16(gen[t]) for t in range(len(gen))])), 4),
    }


def retrieve(train, seed_panels):
    """Segment in train loops matching seed velocity (motion only)."""
    v_seed = ((seed_panels[SEED].astype(np.float64)
               - seed_panels[SEED - 1])
              + 0.5 * (seed_panels[SEED - 1].astype(np.float64)
                       - seed_panels[SEED - 2])).reshape(-1)
    v_seed /= max(np.linalg.norm(v_seed), 1e-9)
    best = None
    for name, P in train.items():
        for s in range(0, 120 - HORIZON):
            v = (P[s + 1].astype(np.float64) - P[s]).reshape(-1)
            cos = float(v @ v_seed / max(np.linalg.norm(v), 1e-9))
            if best is None or cos > best[2]:
                best = (name, s, cos)
    return best


def main():
    t0 = time.time(); os.makedirs(OUT, exist_ok=True)
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    proto = open(os.path.join(ROOT, "docs",
                              "RACE36_PROTOCOL.md")).read()
    # flow-sequence cache: (loop, start) -> smoothed flows start->t
    flow_cache = {}

    def flows(loop, start):
        if (loop, start) not in flow_cache:
            P = panels[loop]
            flow_cache[(loop, start)] = [
                smooth_flow(block_flow(P[start], P[start + 1 + t]))
                for t in range(HORIZON)]
        return flow_cache[(loop, start)]

    res = {"protocol_sha256": hashlib.sha256(
               proto.encode()).hexdigest(),
           "external_intelligence_in_loop": False,
           "gate_components_in_loop": "none - removed per owner",
           "construction": "warp seed own pixels, no additive delta",
           "likeness": "UNKNOWN - not evaluated, owner eyes",
           "folds": {}}
    idle_gen = None
    for held in LOOPS:
        train = {n: panels[n] for n in LOOPS if n != held}
        seed = panels[held][SEED]
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON]
        loop, start, cos = retrieve(train, panels[held])
        main_gen = np.stack([warp_panel(seed, f)
                             for f in flows(loop, start)])
        mean_flow = [np.mean([flows(n, SEED)[t] for n in train], 0)
                     for t in range(HORIZON)]
        mean_gen = np.stack([warp_panel(seed, f) for f in mean_flow])
        own_flow = smooth_flow(block_flow(panels[held][SEED - 1], seed))
        damp = np.cumsum(0.95 ** np.arange(HORIZON))
        own_gen = np.stack([warp_panel(seed, own_flow * damp[t])
                            for t in range(HORIZON)])
        copy_gen = np.repeat(seed[None], HORIZON, 0)
        fold = {"retrieved": {"loop": loop, "start": int(start),
                              "velocity_cos": round(cos, 4)},
                "actual_boundary16_median": round(float(np.median(
                    [boundary16(actual[t])
                     for t in range(HORIZON)])), 4),
                "main_retrieved_warp": metrics(main_gen, actual),
                "mean_flow_warp": metrics(mean_gen, actual),
                "own_velocity_warp": metrics(own_gen, actual),
                "copy": metrics(copy_gen, actual)}
        res["folds"][held] = fold
        if held == "idle":
            idle_gen = (actual, main_gen, copy_gen)
        print(held, json.dumps(fold), flush=True)

    def mean_arm(arm, key):
        vals = [res["folds"][h][arm][key] for h in LOOPS
                if res["folds"][h][arm][key] is not None]
        return round(float(np.mean(vals)), 4) if vals else None
    res["mean"] = {arm: {k: mean_arm(arm, k) for k in
                    ("mae_vs_actual", "spacing_ratio", "spacing_corr",
                     "boundary16_median")}
                   for arm in ("main_retrieved_warp", "mean_flow_warp",
                               "own_velocity_warp", "copy")}
    res["mean"]["actual_boundary16_median"] = round(float(np.mean(
        [res["folds"][h]["actual_boundary16_median"]
         for h in LOOPS])), 4)
    # removal audit: this file must be clean of banned components
    src = open(__file__).read()
    hits = {b: len(re.findall(rf"\b\w*{b}\w*\b", src, re.I))
            for b in BANNED}
    # the BANNED list itself names them once each; subtract that
    hits = {b: max(c - 1, 0) for b, c in hits.items()}
    res["removal_audit_banned_hits"] = hits
    m = res["mean"]["main_retrieved_warp"]
    bars = {
        "B1_main_mae_lt_copy": bool(
            m["mae_vs_actual"] < res["mean"]["copy"]["mae_vs_actual"]),
        "B2_spacing_ratio_0.5_to_1.5": bool(
            0.5 <= m["spacing_ratio"] <= 1.5),
        "B3_spacing_corr_gt_0.5": bool(
            m["spacing_corr"] is not None and m["spacing_corr"] > 0.5),
        "B4_boundary_le_actual_plus_0.05": bool(
            m["boundary16_median"]
            <= res["mean"]["actual_boundary16_median"] + 0.05),
        "B5_removal_audit_clean": bool(all(v == 0
                                           for v in hits.values())),
    }
    res["bars"] = bars
    res["step3_pass"] = bool(bars["B1_main_mae_lt_copy"]
                             and bars["B2_spacing_ratio_0.5_to_1.5"]
                             and bars["B3_spacing_corr_gt_0.5"])
    # video idle actual | main warp | copy
    actual, main_gen, copy_gen = idle_gen
    vid = np.concatenate([actual,
        np.clip(np.round(main_gen), 0, 255).astype(np.uint8),
        copy_gen], axis=2)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
        "-pix_fmt", "rgb24", "-s", "1440x480", "-r", "24", "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        os.path.join(OUT, "actual_vs_warp_vs_copy_idle_loco.mp4")],
        input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(vid[HORIZON // 2]).save(
        os.path.join(OUT, "loco_idle_mid.png"))
    res["runtime_s"] = round(time.time() - t0, 1)
    res["owner_verdict"] = "UNJUDGED"
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    print(json.dumps({"mean": res["mean"], "bars": bars,
                      "step3_pass": res["step3_pass"],
                      "runtime_s": res["runtime_s"]}, indent=1))


if __name__ == "__main__":
    main()

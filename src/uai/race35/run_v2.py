"""Race35 v2 regression gate on v1 data (burned, labelled)."""
import hashlib, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from uai.race21.learn import LOOPS
from uai.race31.learn import SEED, HORIZON
from uai.race35.identity_gate import (boundary_ratio_panel,
    gate_sequence_v2)
from uai.race35.run import load_mp4_panels

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
OUT = os.path.join(ROOT, "examples", "race35")


def brow(panels):
    return [{"boundary16": boundary_ratio_panel(p, 16)} for p in panels]


def main():
    res = json.load(open(os.path.join(OUT, "results.json")))
    panels = {n: np.load(os.path.join(ROOT, "examples", "race26",
              f"cache_panels_{n}.npy")) for n in LOOPS}
    _, broken_full, broken_notrace = load_mp4_panels(os.path.join(
        ROOT, "examples", "race34",
        "actual_vs_full_vs_notrace_idle_loco.mp4"))
    seed_idle = panels["idle"][SEED]
    seed_b = boundary_ratio_panel(seed_idle, 16)
    g_excess = [r["boundary16"] - seed_b for r in brow(
        panels["idle"][SEED + 1:SEED + 1 + HORIZON])]
    b_excess = [r["boundary16"] - seed_b for r in
                brow(broken_full) + brow(broken_notrace)]
    gp, bp = float(np.percentile(g_excess, 95)), float(
        np.percentile(b_excess, 5))
    thr = (gp + bp) / 2 if bp > gp else None
    v2 = {"amendment_sha256": hashlib.sha256(open(os.path.join(
              ROOT, "docs", "RACE35_PROTOCOL_V2_AMENDMENT.md"),
              "rb").read()).hexdigest(),
          "regression_burned_test": True,
          "excess_calibration": {"genuine_p95": round(gp, 4),
              "broken_p5": round(bp, 4),
              "threshold": round(thr, 4) if thr else None},
          "test": {}}
    for held in [n for n in LOOPS if n != "idle"]:
        seed = panels[held][SEED]
        actual = panels[held][SEED + 1:SEED + 1 + HORIZON]
        others = [n for n in LOOPS if n != held]
        ghost = np.clip(seed.astype(np.float32) + np.mean(
            [panels[n][SEED + 1:SEED + 1 + HORIZON].astype(np.float32)
             - panels[n][SEED].astype(np.float32) for n in others], 0),
            0, 255)
        e = res["test"][held]
        v2["test"][held] = {
            "genuine": gate_sequence_v2(e["genuine"]["sequence"],
                brow(actual), seed, thr,
                e["genuine"]["panel_reject_rate"]),
            "synthetic_ghost": gate_sequence_v2(
                e["synthetic_ghost"]["sequence"], brow(ghost), seed,
                thr, e["synthetic_ghost"]["panel_reject_rate"])}
    # race34 broken + warp from mp4s
    _, warp_panels, _ = load_mp4_panels(os.path.join(
        OUT, "actual_vs_warp_vs_additive_idle_loco.mp4"))
    bthr = res["calibration_panel"]["boundary16"]["threshold"]
    for key, bp, seq in (("race34_broken_full", broken_full,
                          res["calibration_sequences"]["broken"][0]),
                         ("race34_broken_notrace", broken_notrace,
                          res["calibration_sequences"]["broken"][1])):
        rows = brow(bp)
        frac = float(np.mean([r["boundary16"] > bthr for r in rows]))
        v2[key] = gate_sequence_v2(seq, rows, seed_idle, thr, frac)
        v2[key]["panel_boundary_reject_frac"] = round(frac, 4)
    v2["warp_idle"] = gate_sequence_v2(res["warp_idle"]["sequence"],
        brow(warp_panels), seed_idle, thr,
        res["warp_idle"]["panel_reject_rate"])
    v2["genuine_idle"] = gate_sequence_v2(
        res["calibration_sequences"]["genuine_idle"],
        brow(panels["idle"][SEED + 1:SEED + 1 + HORIZON]),
        seed_idle, thr, 0.0)
    held = list(v2["test"])
    v2["bars_regression"] = {
        "B3p_genuine_4of4_accepted": bool(all(
            v2["test"][h]["genuine"]["accepted"] for h in held)),
        "B4p_ghost_4of4_rejected": bool(all(
            not v2["test"][h]["synthetic_ghost"]["accepted"]
            for h in held)),
        "race34_broken_both_rejected": bool(
            not v2["race34_broken_full"]["accepted"]
            and not v2["race34_broken_notrace"]["accepted"]),
        "warp_accepted": bool(v2["warp_idle"]["accepted"]),
        "genuine_idle_accepted": bool(v2["genuine_idle"]["accepted"])}
    res["v2"] = v2
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps(v2, indent=1))


if __name__ == "__main__":
    main()

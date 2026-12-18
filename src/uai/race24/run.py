import json, os, sys, math, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from uai.race11.eye import CLIPS, load_frames
from uai.race24.trace import prepare, trace_prepared, falsifiers, CONFIGS

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
EX = os.path.join(ROOT, "examples", "race24")
OTHER = {"idle":"working","working":"idle","making_something":"waking",
         "waking":"making_something","milestone_level_up":"idle"}

def viz(name, frames, prep, traces):
    sel = [0, 60, 119]; S = 2; W, H = 240*S, 240*S
    sheet = Image.new("RGB", (W*len(sel), (H+30)*len(CONFIGS)+10), (20,20,28))
    d = ImageDraw.Draw(sheet)
    for row, cfg in enumerate(CONFIGS):
        G = CONFIGS[cfg]["grid"]; tr = traces[cfg]
        oy0 = row*(H+30)
        for k, t in enumerate(sel):
            img = Image.fromarray(frames[t].astype(np.uint8)).resize((W, H), Image.NEAREST)
            sheet.paste(img, (k*W, oy0+30)); ox = k*W
            d.text((ox+8, oy0+8), f"{name} {cfg} panel {t}", fill=(255,255,255))
            if t == 0: continue
            pos = prep["grids"][G]["pos"][t-1]
            for e in tr["edges"]:
                if e["t"] != t-1: continue
                gy, gx = divmod(e["from"], G)
                x, y = ox+pos[gy,gx,0]*S, oy0+30+pos[gy,gx,1]*S
                if e["status"].startswith("TRACED") and math.hypot(e["dx"],e["dy"]) > 0.4:
                    d.line([x, y, x+e["dx"]*S*4, y+e["dy"]*S*4], fill=(255,60,60), width=2)
                elif e["status"] == "OCCLUDED":
                    d.ellipse([x-3,y-3,x+3,y+3], outline=(255,200,0), width=2)
                elif e["status"] == "UNKNOWN":
                    d.ellipse([x-2,y-2,x+2,y+2], fill=(120,120,255))
    d.text((10, sheet.height-8), "", fill=(255,255,255))
    p = os.path.join(EX, f"trace_{name}_unlimited.png"); sheet.save(p); return p

def main():
    os.makedirs(EX, exist_ok=True)
    frames = {}; preps = {}; prep_time = {}
    for n in CLIPS:
        frames[n] = load_frames(os.path.join(ROOT,"examples","race11","frames",n))
        t0 = time.time(); preps[n] = prepare(frames[n]); prep_time[n] = round(time.time()-t0,2)
        print(n, "prepare_s", prep_time[n], flush=True)
    results = {"limits_removed": {
        "grid": "12 -> 12/24/48 multi-scale (20/10/5px cells) + neighbour-context fusion",
        "search": "radius1 3x3 -> radius 1/3/6 cells (20/30/30px reach)",
        "signature": "colour+fg+region -> +colour-std texture, edge magnitude, orientation hist, laplacian",
        "threshold": "fixed 1.2 -> adaptive clip(median+5*1.4826*MAD,0.25,1.35) per panel-pair",
        "displacement": "cell-level -> sub-cell fg-centroid refined token positions",
        "occlusion": "UNKNOWN lumped -> OCCLUDED (mutual-best fail/margin/fg-collapse) + BIRTH/DEATH counts"},
        "provenance": "actual_animation only, 5 loops x120 panels, machine-only, no external intelligence",
        "prepare_seconds": prep_time, "clips": {}, "falsifiers": {}}
    for n in CLIPS:
        traces = {}
        results["clips"][n] = {}
        for cfg in CONFIGS:
            t0 = time.time()
            tr = trace_prepared(n, preps[n], list(range(120)), cfg)
            rt = round(time.time()-t0, 2); traces[cfg] = tr
            results["clips"][n][cfg] = {"summary": tr["summary"], "runtime_s": rt,
                                        "tokens_per_panel": CONFIGS[cfg]["grid"]**2}
            print(n, cfg, rt, tr["summary"], flush=True)
        viz(n, frames[n], preps[n], traces)
        with open(os.path.join(EX, f"trace_{n}_fine48.json"), "w") as f:
            json.dump(traces["fine48"], f)
        results["falsifiers"][n] = {}
        for cfg in CONFIGS:
            t0 = time.time()
            results["falsifiers"][n][cfg] = falsifiers(preps[n], preps[OTHER[n]], cfg)
            results["falsifiers"][n][cfg]["runtime_s"] = round(time.time()-t0, 2)
            print("FALS", n, cfg, results["falsifiers"][n][cfg], flush=True)
    F = results["falsifiers"]
    results["bars"] = {}
    for cfg in CONFIGS:
        results["bars"][cfg] = {
          "shuffled_ratio_gt1.15_5of5": all(F[n][cfg]["shuffled"]["cost_ratio"] > 1.15 for n in CLIPS),
          "reversed_corr_gt0.8_5of5": all(F[n][cfg]["reversed"]["displacement_sign_corr"] > 0.8 for n in CLIPS),
          "splice_spike_gt1.5_5of5": all(F[n][cfg]["splice_other_loop"]["spike_ratio"] > 1.5 for n in CLIPS),
          "unknown_occluded_reported": all(
              "unknown_fraction" in results["clips"][n][cfg]["summary"] and
              "occluded_fraction" in results["clips"][n][cfg]["summary"] for n in CLIPS)}
    print("BARS", results["bars"])
    with open(os.path.join(EX, "results.json"), "w") as f: json.dump(results, f, indent=1)

if __name__ == "__main__":
    main()

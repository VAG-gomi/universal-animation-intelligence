import json, os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import numpy as np
from PIL import Image, ImageDraw
from uai.race11.eye import CLIPS, load_frames
from uai.race23.trace import trace_clip, top_movers, falsifiers, REGIONS

ROOT = os.path.join(os.path.dirname(__file__), "..", "..", "..")
EX = os.path.join(ROOT, "examples", "race23")
COLORS = {"hair":(80,160,255),"blush":(255,80,140),"cardigan":(255,190,60),
          "skirt":(160,90,255),"skin":(80,230,160)}

def viz(name, frames, trace):
    sel = [0, 30, 60, 90, 119]
    S = 2; W, H = 240*S, 240*S
    sheet = Image.new("RGB", (W*len(sel), H+56), (20,20,28))
    d = ImageDraw.Draw(sheet)
    for k, t in enumerate(sel):
        img = Image.fromarray(frames[t].astype(np.uint8)).resize((W, H), Image.NEAREST)
        sheet.paste(img, (k*W, 28)); ox = k*W
        d.text((ox+8, 8), f"{name} panel {t}", fill=(255,255,255))
        for r in REGIONS:
            tr = trace["regions"][r]["track"]
            pts = [(ox+tr[i]["centroid"][0]*S, 28+tr[i]["centroid"][1]*S)
                   for i in range(max(0,t-24), t+1) if tr[i]["status"]=="TRACED"]
            if len(pts) > 1: d.line(pts, fill=COLORS[r], width=3)
            if pts: d.ellipse([pts[-1][0]-5, pts[-1][1]-5, pts[-1][0]+5, pts[-1][1]+5],
                              fill=COLORS[r])
        # top mover arrows ending at t
        for e in trace["edges"]:
            if e["t"] == t-1 and e["status"]=="TRACED" and math.hypot(e["dx"],e["dy"])>=20:
                gx, gy = e["from"]%12, e["from"]//12
                x, y = ox+(gx*20+10)*S, 28+(gy*20+10)*S
                d.line([x, y, x+e["dx"]*S, y+e["dy"]*S], fill=(255,60,60), width=3)
    # legend
    for i, r in enumerate(REGIONS):
        d.text((10+i*180, H+36), r, fill=COLORS[r])
    p = os.path.join(EX, f"trace_{name}.png"); sheet.save(p); return p

def timeline(name, trace):
    W, H = 960, 300; img = Image.new("RGB", (W,H), (18,18,24)); d = ImageDraw.Draw(img)
    d.text((10,8), f"{name}: mean displacement px/panel (white)  blush pixels (pink)", fill=(255,255,255))
    disp = [s["mean_displacement_px"] for s in trace["link_stats"]]
    bl = trace["expression_blush_pixels"]
    for series, col in ((disp,(255,255,255)), (bl,(255,80,140))):
        mx = max(series) or 1
        pts = [(20+i*(W-40)/max(1,len(series)-1), H-30-(v/mx)*(H-70)) for i,v in enumerate(series)]
        d.line(pts, fill=col, width=2)
    p = os.path.join(EX, f"timeline_{name}.png"); img.save(p); return p

def main():
    os.makedirs(EX, exist_ok=True)
    frames = {n: load_frames(os.path.join(ROOT,"examples","race11","frames",n)) for n in CLIPS}
    results = {"organ_separation": {
        "A_codec_reconstruction": "race17-20: stored measurements rebuild pixels; NOT eye understanding",
        "B_eye_traceability": "race23: what moved where when, confidence+provenance, UNKNOWN honest; no reconstruction"},
        "provenance": "actual_animation only, 5 loops x120 panels, machine-only, no external intelligence",
        "clips": {}}
    traces = {}
    for n in CLIPS:
        tr = trace_clip(n, frames[n]); traces[n] = tr
        with open(os.path.join(EX, f"trace_{n}.json"), "w") as f: json.dump(tr, f)
        viz(n, frames[n], tr); timeline(n, tr)
        results["clips"][n] = {"summary": tr["summary"], "secondary_lag": tr["secondary_lag"],
            "regions": {r: {k: v[k] for k in ("unknown_panels","mean_speed_px","total_path_px","area_min","area_max","area_cv","reliability")}
                        for r, v in tr["regions"].items()},
            "query_panels_30_60": top_movers(tr, 30, 60)}
        print(n, tr["summary"], tr["secondary_lag"])
    other = {"idle":"working","working":"idle","making_something":"waking",
             "waking":"making_something","milestone_level_up":"idle"}
    results["falsifiers"] = {n: falsifiers(frames[n], frames[other[n]]) for n in CLIPS}
    for n, f in results["falsifiers"].items(): print("FALS", n, f)
    c = results["clips"]; F = results["falsifiers"]
    results["bars"] = {
      "B1_shuffled_cost_higher_5of5": all(F[n]["shuffled"]["cost_ratio"] > 1.15 for n in CLIPS),
      "B2_reversed_sign_corr_gt0.8_5of5": all(F[n]["reversed"]["displacement_sign_corr"] > 0.8 for n in CLIPS),
      "B3_splice_spike_gt1.5_5of5": all(F[n]["splice_other_loop"]["spike_ratio"] > 1.5 for n in CLIPS),
      "B4_unknown_reported": all("unknown_link_fraction" in c[n]["summary"] for n in CLIPS),
      "B5_lag_claims_gated": all(s["claim"] == (abs(s["r"])>=0.3)
                                  for n in CLIPS for s in c[n]["secondary_lag"].values()),
      "B6_provenance_hashes_120": all(len(traces[n]["panel_hashes"])==120 for n in CLIPS)}
    print("BARS", results["bars"])
    with open(os.path.join(EX, "results.json"), "w") as f: json.dump(results, f, indent=1)

if __name__ == "__main__":
    main()

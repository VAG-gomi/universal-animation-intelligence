"""UAI full-stack application: existing organs, one pipeline.

executive/creative -> eye TRACE -> S_t -> JEPA -> construction ->
step1+2 identity/anatomy OBSERVERS -> evaluator -> step6 CORA observer
-> step7 efficiency observer -> UI/API/CLI + video.

Laws: identity/anatomy inside step1+2 report-only, never gate/shrink/
freeze; no external intelligence in loop; construction provenance
declared; unseen FAIL kept. Protocol docs/FULLSTACK_PROTOCOL.md.
"""
from __future__ import annotations
import hashlib, json, subprocess, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path.home() / "workspace/uai"
KNOWN_VERBS = {"wave": .55, "bow": .45, "walk": .6, "idle": .3,
               "hear": .5, "turn": .55, "reach": .6, "dance": .7,
               "jump": .75, "clap": .65, "spin": .7}

# ---------- executive / creative ----------
def executive_plan(instruction: str) -> dict:
    words = [w.strip(".,!?").lower() for w in instruction.split()]
    verb = next((v for v in KNOWN_VERBS if any(w.startswith(v) for w in words)), None)
    shy = 0.65 if any(w in words for w in ("shy", "shyly")) else 0.45
    if verb is None:
        return {"instruction": instruction, "verb": "UNKNOWN", "abstain": True,
                "reason": "unknown verb: abstain, never invent acting",
                "capacitor": {"desire": 0.0, "fear": shy, "shyness_never_zero": True}}
    desire = KNOWN_VERBS[verb]
    return {"instruction": instruction, "verb": verb, "abstain": False,
            "capacitor": {"desire": desire, "fear": shy,
                          "charge": round(desire * shy, 4),
                          "expression_cap": round(1 - shy * 0.6, 4),
                          "leak": "one small leak before release",
                          "shyness_never_zero": True},
            "preserve": ["identity anchors", "shyness in every situation"],
            "modify": [f"{verb} acting", "timing/spacing"],
            "avoid": ["ghosting additive delta", "identity-as-motor",
                      "crossfade as motion proof", "trend art"]}

# ---------- IO ----------
def load_side_by_side(path=ROOT / "examples/restored_main/actual_vs_restored_main_idle.mp4"):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(60, 480, 960, 3)
    return f[:, :, :480].copy(), f[:, :, 480:].copy()

def spacing(panels):
    d = np.abs(np.diff(panels.astype(float), axis=0)).mean(axis=(1, 2, 3))
    return d, float(np.median(d))

def boundary16(panel):
    g = np.abs(np.diff(panel.astype(float).mean(axis=2), axis=1))
    cols = np.arange(g.shape[1])
    on = g[:, cols % 16 == 15].mean(); off = g[:, cols % 16 != 15].mean()
    return float(on / max(off, 1e-9))

# ---------- eye TRACE -> S_t (step1, observer) ----------
def eye_trace_st(panels, name="fullstack_idle"):
    from uai.race11.eye import analyze_clip, REGIONS
    from uai.race24.trace import prepare, trace_prepared
    frames = [np.asarray(Image.fromarray(p).resize((240, 240)), dtype=np.float32)
              for p in panels]
    eye, _ = analyze_clip(name, frames, provenance="fullstack_observer")
    prep = prepare(frames, grids=(48,))
    tr = trace_prepared(name, prep, list(range(len(frames))), "fine48",
                        provenance="fullstack_observer")
    edges = {}
    for e in tr["edges"]:
        edges.setdefault(e["t"], []).append(e)
    out = []
    for f in eye["frames"]:
        t = f["t"]; ls = tr["link_stats"][min(t, len(tr["link_stats"]) - 1)]
        es = edges.get(t, []); traced = [e for e in es if e["status"] == "TRACED"]
        n = max(ls["links"], 1)
        out.append({
            "t": t, "fps": 24,
            "G": {"fg_area_frac": f["fg_area"] / 57600,
                  "bbox_norm": [v / 240 for v in f["bbox"]], "trace_grid": tr["grid"]},
            "A": {"regions": {r: {"area_frac": f["regions"][r]["pixels"] / 57600,
                                  "proxy": "colour_mask_not_semantic"} for r in REGIONS},
                  "identity": "UNKNOWN_not_established"},
            "P": {"pose": "UNKNOWN_no_landmark_gt"},
            "M": {"camera": "UNKNOWN", "articulation": "UNKNOWN",
                  "mean_displacement_px": float(np.mean(
                      [np.hypot(e["dx"], e["dy"]) for e in traced])) if traced else 0.0,
                  "spacing": eye["spacing"][min(t, len(eye["spacing"]) - 1)]},
            "C": {"camera": "UNKNOWN"}, "E": {"occluded": ls["occluded"],
                  "hold": bool(t in eye["holds"])},
            "provenance": {"source": "fullstack_observer",
                           "panel_hash": tr["panel_hashes"][t],
                           "organ": "eye_traceability", "not_codec": True,
                           "observer_only": True},
            "confidence": float(np.mean([e["confidence"] for e in es])) if es else 0.0,
            "unknown": {"unknown_frac": ls["unknown"] / n,
                        "occluded_frac": ls["occluded"] / n,
                        "traced_frac": ls["traced"] / n}})
    return {"clip": name, "contract": "S_t_v1", "organ": "eye_traceability",
            "not_codec": True, "observer_only": True, "panels": out}, tr["summary"]

# ---------- JEPA (step1 predictive, narrow) ----------
def jepa_report():
    from uai.race29.run import features, jepa, CLIPS
    contracts = {c: json.load(open(ROOT / f"examples/race29/S_t_{c}.json")) for c in CLIPS}
    feats = {c: features(ct) for c, ct in contracts.items()}
    return jepa([feats[c][:80] for c in CLIPS], [feats[c][80:] for c in CLIPS])

# ---------- step1+2 identity/anatomy observer (report only) ----------
def identity_anatomy_observer(actual, construction):
    b_a = float(np.median([boundary16(p) for p in actual[::5]]))
    b_c = float(np.median([boundary16(p) for p in construction[::5]]))
    # local 6x6 cell diff construction vs actual (ghosting is local)
    cell = []
    for t in range(0, 60, 5):
        d = np.abs(construction[t].astype(float) - actual[t].astype(float)).mean(axis=2)
        cell.append(float(np.median(d.reshape(6, 80, 6, 80).mean(axis=(1, 3)))))
    pose = "UNKNOWN_mediapipe_not_imported_in_this_python"
    try:
        import mediapipe as mp  # imported model, params not claimed
        det = 0; tot = 0
        with mp.solutions.pose.Pose(static_image_mode=True) as pz:
            for t in range(0, 60, 5):
                tot += 1
                if pz.process(construction[t]).pose_landmarks: det += 1
        pose = {"pose_detect_rate_sampled": det / tot,
                "note": "imported MediaPipe, accuracy UNKNOWN"}
    except Exception as e:
        pose = f"UNKNOWN ({type(e).__name__})"
    return {"boundary16_actual_median": round(b_a, 4),
            "boundary16_construction_median": round(b_c, 4),
            "boundary_excess": round(b_c - b_a, 4),
            "local_cell_mae_median": round(float(np.median(cell)), 4),
            "anatomy_pose": pose, "likeness": "UNKNOWN_owner_eyes",
            "applied_to_output": False,
            "note": "inside step1+2, report only; never gate/shrink/freeze"}

# ---------- evaluator ----------
def evaluator(actual, construction, observer):
    d_a, med_a = spacing(actual); d_c, med_c = spacing(construction)
    mae = float(np.abs(construction.astype(float) - actual.astype(float)).mean())
    ratio = med_c / med_a; corr = float(np.corrcoef(d_a, d_c)[0, 1])
    findings = []
    def add(name, ok, expected, observed, component):
        findings.append({"finding": name, "verdict": "PASS" if ok else "FAIL",
                         "expected": expected, "observed": observed,
                         "component": component,
                         "revision": "none" if ok else "see bounds; do not rescue"})
    add("moving_not_frozen", ratio >= 0.5, "spacing ratio>=0.5", round(ratio, 4), "construction")
    add("timing_corr", corr >= 0.9, "spacing corr>=0.9", round(corr, 4), "temporal")
    add("no_ghost_boundary", observer["boundary_excess"] <= 0.05,
        "boundary excess<=0.05", observer["boundary_excess"], "construction")
    add("mae_bounded_seen", mae <= 3.0, "MAE<=3 seen-loop", round(mae, 4), "construction")
    return {"mae": round(mae, 4), "spacing_ratio": round(ratio, 4),
            "spacing_corr": round(corr, 4), "findings": findings}

# ---------- full pipeline ----------
def run(instruction="Miss Shy Lady idle shyly", outdir=ROOT / "examples/fullstack"):
    from uai.race29.run import audit_keys
    from uai.race38.cora import step6_observer
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    stages, t_all = {}, time.perf_counter()
    def timed(name, fn):
        t0 = time.perf_counter(); r = fn()
        stages[name] = round(time.perf_counter() - t0, 3); return r
    plan = timed("executive_creative", lambda: executive_plan(instruction))
    actual, construction = load_side_by_side()
    hash_before = hashlib.sha256(construction.tobytes()).hexdigest()
    contract, trace_summary = timed("eye_trace_st", lambda: eye_trace_st(construction))
    jp = timed("jepa", jepa_report)
    # construction stage: declared source, copied verbatim (seen-loop main)
    construction_out = timed("construction_declared_source", lambda: construction.copy())
    observer = timed("step12_identity_anatomy_observer",
                     lambda: identity_anatomy_observer(actual, construction_out))
    ev = timed("evaluator", lambda: evaluator(actual, construction_out, observer))
    cora = timed("step6_memory_cora_observer", step6_observer)
    hash_after = hashlib.sha256(construction_out.tobytes()).hexdigest()
    eff = {"stage_seconds": stages,
           "total_seconds": round(time.perf_counter() - t_all, 3),
           "S_C_compute_pixel_saving_observer240": 0.75,
           "R_Q_quality_retained": {"spacing_ratio": ev["spacing_ratio"], "mae": ev["mae"]},
           "long_generated": "NOT_ESTABLISHED beyond 60 panels",
           "phone_fps": "UNKNOWN_no_owner_device_measurement",
           "applied_to_output": False}
    stages["step7_efficiency_observer"] = 0.0
    # video actual | construction | dashboard
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    tmp = Path("/tmp/fullstack"); tmp.mkdir(exist_ok=True)
    for t in range(60):
        canvas = Image.new("RGB", (1440, 480), (16, 16, 22))
        canvas.paste(Image.fromarray(actual[t]), (0, 0))
        canvas.paste(Image.fromarray(construction_out[t]), (480, 0))
        d = ImageDraw.Draw(canvas); p = contract["panels"][t]
        lines = ["UAI FULL STACK - actual | construction | system",
                 f"panel {t}/59  verb={plan['verb']} abstain={plan['abstain']}", "",
                 "EXECUTIVE capacitor desire/fear",
                 f" {plan['capacitor'].get('desire')} / {plan['capacitor'].get('fear')}",
                 "EYE TRACE -> S_t (observer)",
                 f" conf {p['confidence']:.3f} unknown {p['unknown']['unknown_frac']:.3f}",
                 f" spacing {p['M']['spacing']:.2f}px",
                 "JEPA h15 (long only, losses kept)",
                 f" {jp['horizons']['15']['jepa_decoded_mse']:.3f} vs persist "
                 f"{jp['horizons']['15']['persistence_mse']:.3f}",
                 "STEP1+2 identity/anatomy OBSERVER",
                 f" boundary excess {observer['boundary_excess']:.3f} report only",
                 "EVALUATOR", f" MAE {ev['mae']} ratio {ev['spacing_ratio']} corr {ev['spacing_corr']}",
                 "STEP6 CORA verified-only observer",
                 f" recall_ok {cora['heldout_recall_ok']}",
                 "STEP7 long NOT_ESTABLISHED>60 phone UNKNOWN",
                 "", "unseen acting FAIL kept - seen loop only"]
        for j, l in enumerate(lines):
            d.text((972, 12 + j * 25), l, fill=(232, 232, 232), font=font)
        fr = np.asarray(canvas); Image.fromarray(fr).save(tmp / f"{t:03d}.png")
        if t == 30: Image.fromarray(fr).save(outdir / "mid.png")
    video = outdir / "actual_vs_construction_vs_fullstack_idle.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24",
                    "-i", str(tmp / "%03d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(video)], check=True, capture_output=True)
    probe = subprocess.run(["ffprobe", "-v", "error", "-count_frames",
                            "-select_streams", "v:0", "-show_entries",
                            "stream=width,height,nb_read_frames,r_frame_rate",
                            "-of", "json", str(video)], capture_output=True, text=True)
    unknown_plan = executive_plan("Miss Shy Lady swims")
    bars = {
        "B1_all_stages": len(stages) >= 8,
        "B2_observers_no_change": hash_before == hash_after,
        "B3_moving": 0.85 <= ev["spacing_ratio"] <= 1.10 and ev["spacing_corr"] >= 0.99,
        "B4_st_contract_clean": audit_keys(contract) == [],
        "B5_jepa_losses_shown": "15" in jp["horizons"] and "1" in jp["horizons"],
        "B6_cora_verified_only": bool(cora["heldout_recall_ok"]
                                      and cora["shuffled_control_recall_empty"]),
        "B7_evaluator_and_abstain": bool(ev["findings"] and unknown_plan["abstain"]),
        "B8_video_60f": '"nb_read_frames": "60"' in probe.stdout,
    }
    res = {"app": "UAI full stack v1", "protocol_sha256": hashlib.sha256(
               (ROOT / "docs/FULLSTACK_PROTOCOL.md").read_bytes()).hexdigest(),
           "instruction": instruction, "plan": plan,
           "construction_provenance": "restored main race26+28 K480, seen-loop "
               "memorised trajectory, declared; NOT unseen generation",
           "stages_seconds": stages, "trace_summary": trace_summary,
           "st_mean_confidence": round(float(np.mean(
               [p["confidence"] for p in contract["panels"]])), 4),
           "jepa": jp, "step12_observer": observer, "evaluator": ev,
           "step6_cora": cora, "step7_efficiency": eff, "bars": bars,
           "video_probe": json.loads(probe.stdout),
           "bounds": {"unseen_generalisation": "FAIL races31-39 kept",
                      "likeness": "UNKNOWN_owner_eyes",
                      "long_generated": "NOT_ESTABLISHED beyond 60 panels",
                      "phone_fps": "UNKNOWN",
                      "general_UAI": "NOT claimed; integrated app of bounded organs"}}
    bars["B9_bounds_present"] = all(k in res["bounds"] for k in
                                    ("unseen_generalisation", "likeness", "phone_fps"))
    json.dump(contract, open(outdir / "S_t.json", "w"))
    json.dump(plan, open(outdir / "plan.json", "w"), indent=1)
    json.dump(ev, open(outdir / "evaluation.json", "w"), indent=1)
    json.dump(res, open(outdir / "results.json", "w"), indent=1, default=str)
    (outdir / "index.html").write_text(UI_HTML.replace("__SUMMARY__",
        json.dumps({"bars": bars, "evaluator": ev, "bounds": res["bounds"]}, indent=1)))
    return res

UI_HTML = """<!doctype html><meta charset=utf-8><title>UAI Full Stack</title>
<body style="font-family:system-ui;background:#101016;color:#eee;max-width:1100px;margin:auto">
<h1>UAI Full Stack</h1>
<p>actual | construction (seen-loop declared) | system dashboard.
Unseen acting FAIL kept; likeness UNKNOWN owner eyes.</p>
<video controls autoplay loop muted style="width:100%"
 src="actual_vs_construction_vs_fullstack_idle.mp4"></video>
<h2>Plan an instruction</h2>
<input id=i value="Miss Shy Lady waves shyly" style="width:70%">
<button onclick="fetch('/api/plan',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({instruction:i.value})}).then(r=>r.json()).then(j=>o.textContent=JSON.stringify(j,null,1))">Plan</button>
<pre id=o></pre><h2>Results summary</h2><pre>__SUMMARY__</pre></body>"""

"""Race37: step1+2 added as OBSERVERS ONLY around restored main.

Owner ruling: step1 (TRACE->S_t + JEPA) and step2 (identity/anatomy)
should be added too, after restore of the pre-identity moving main.
Law here: observers read restored main panels and REPORT. They never
shrink, freeze, reject, reshape or feed back into main panels.
Output = actual | restored main copied verbatim | observer dashboard.
Protocol docs/RACE37_PROTOCOL.md sha 7ed704fa, bars fixed pre-scoring.
Run with ~/workspace/venvs/uai/bin/python (MediaPipe imported there).
"""
import hashlib, json, os, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path.home() / "workspace/uai/src"))
from uai.race11.eye import analyze_clip, REGIONS
from uai.race24.trace import prepare, trace_prepared
from uai.race29.run import features, jepa, audit_keys, CLIPS
from uai.race6.identity_hand import descriptor_v2, descriptor_v2_distance
from uai.race35.identity_gate import (panel_metrics, local_descriptor,
    sequence_metrics, gate_sequence_v2, boundary_ratio_panel)
from uai.race35.run import pose_hand

ROOT = Path.home() / "workspace/uai"
OUT = ROOT / "examples/race37"
EXCESS_THR = 0.0211  # race35 v2 calibrated, report-only here


def load_restored():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i",
         str(ROOT / "examples/restored_main/actual_vs_restored_main_idle.mp4"),
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(60, 480, 960, 3)
    return f[:, :, :480].copy(), f[:, :, 480:].copy()  # actual, main


def spacing(panels):
    d = np.abs(np.diff(panels.astype(float), axis=0)).mean(axis=(1, 2, 3))
    return d, float(np.median(d))


def down240(panels):
    return [np.asarray(Image.fromarray(p).resize((240, 240)),
                       dtype=np.float32) for p in panels]


def st_contract(main_panels):
    """Step1 observer: eye + TRACE fine48 -> S_t_v1 on main panels."""
    frames = down240(main_panels)
    eye, _flows = analyze_clip("restored_main_idle", frames,
                               provenance="restored_main_observer")
    prep = prepare(frames, grids=(48,))
    tr = trace_prepared("restored_main_idle", prep, list(range(60)),
                        "fine48", provenance="restored_main_observer")
    edges = {}
    for e in tr["edges"]:
        edges.setdefault(e["t"], []).append(e)
    panels = []
    for f in eye["frames"]:
        t = f["t"]
        ls = tr["link_stats"][min(t, len(tr["link_stats"]) - 1)]
        es = edges.get(t, [])
        traced = [e for e in es if e["status"] == "TRACED"]
        dx = float(np.mean([e["dx"] for e in traced])) if traced else 0.0
        dy = float(np.mean([e["dy"] for e in traced])) if traced else 0.0
        disp = float(np.mean([np.hypot(e["dx"], e["dy"])
                              for e in traced])) if traced else 0.0
        conf = float(np.mean([e["confidence"] for e in es])) if es else 0.0
        n = max(ls["links"], 1)
        regions = {r: {"centroid_norm": [
                        (f["regions"][r]["centroid"] or [120, 120])[0] / 240,
                        (f["regions"][r]["centroid"] or [120, 120])[1] / 240],
                       "area_frac": f["regions"][r]["pixels"] / (240 * 240),
                       "proxy": "colour_mask_not_semantic"}
                   for r in REGIONS}
        panels.append({
            "t": t, "fps": 24,
            "G": {"fg_area_frac": f["fg_area"] / (240 * 240),
                  "bbox_norm": [v / 240 for v in f["bbox"]],
                  "fg_centroid_norm": [f["fg_centroid"][0] / 240,
                                       f["fg_centroid"][1] / 240],
                  "trace_grid": tr["grid"], "source_scales_px": [240, 480]},
            "A": {"regions": regions, "identity": "UNKNOWN_not_established"},
            "P": {"pose": "UNKNOWN_no_landmark_gt",
                  "region_centroids_proxy": True},
            "M": {"camera": "UNKNOWN", "root_dx_px": dx, "root_dy_px": dy,
                  "mean_displacement_px": disp, "articulation": "UNKNOWN",
                  "deformation_proxy_unknown_frac": ls["unknown"] / n,
                  "secondary": "UNKNOWN_unless_lag_gated",
                  "spacing": eye["spacing"][min(t, len(eye["spacing"]) - 1)]},
            "C": {"camera": "UNKNOWN_locked_assumed_not_measured"},
            "E": {"birth": ls["birth"], "death": ls["death"],
                  "occluded": ls["occluded"], "ambiguous": ls["ambiguous"],
                  "hold": bool(t in eye["holds"])},
            "provenance": {"source": "restored_main_observer",
                           "panel_hash": tr["panel_hashes"][t],
                           "organ": "eye_traceability", "not_codec": True,
                           "observer_only": True},
            "confidence": conf,
            "unknown": {"unknown_frac": ls["unknown"] / n,
                        "occluded_frac": ls["occluded"] / n,
                        "ambiguous_frac": ls["ambiguous"] / n,
                        "traced_frac": ls["traced"] / n},
        })
    contract = {"clip": "restored_main_idle", "contract": "S_t_v1",
                "organ": "eye_traceability", "not_codec": True,
                "observer_only": True,
                "codec_organ_separate": "restored main, not in contract",
                "panels": panels}
    return contract, tr["summary"], eye


def identity_anatomy_observer(panels, ref_desc, label):
    """Step2 observer: report only. Verdict never applied to output."""
    seed = panels[0]
    sl = local_descriptor(seed)
    rows = [panel_metrics(p, seed, sl) for p in panels]
    pr, hr, wr = pose_hand(panels)
    seq = sequence_metrics(rows, pr, hr, wr)
    bthr = 1.139793  # race35 calibrated boundary16, report only
    panel_reject_rate = float(np.mean(
        [r["boundary16"] > bthr for r in rows]))
    verdict = gate_sequence_v2(seq, rows, seed, EXCESS_THR,
                               panel_reject_rate)
    dists = [descriptor_v2_distance(
        ref_desc, descriptor_v2(Image.fromarray(panels[t])))["combined"]
        for t in range(0, 60, 5)]
    return {
        "label": label,
        "descriptor_v2_distance_to_owner_ref_median": round(
            float(np.median(dists)), 4),
        "descriptor_v2_note": "report only; known blind to ghosting "
                              "(race34 deep read), not a gate",
        "boundary16_median": round(float(np.median(
            [r["boundary16"] for r in rows])), 4),
        "boundary16_seed": round(boundary_ratio_panel(seed, 16), 4),
        "pose_detect_rate": round(pr, 4),
        "hand_detect_rate": round(hr, 4),
        "wrist_range": seq["wrist_range"],
        "race35_v2_verdict_report_only": verdict,
        "panel_boundary_reject_rate_report_only": round(
            panel_reject_rate, 4),
        "applied_to_output": False,
    }


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    actual, main_panels = load_restored()
    main_before = main_panels.copy()
    actual_before = actual.copy()

    # --- Step1 observer: TRACE->S_t on main + JEPA on actual S_t ---
    contract, trace_summary, eye = st_contract(main_panels)
    json.dump(contract, open(OUT / "S_t_restored_main_idle.json", "w"))
    feats_main = features(contract)
    rng = np.random.default_rng(7)
    ordered = np.mean(np.abs(np.diff(feats_main, axis=0)))
    shuffled = np.mean(np.abs(np.diff(
        feats_main[rng.permutation(len(feats_main))], axis=0)))
    shuffled_ratio = float(shuffled / ordered)
    bad_keys = audit_keys(contract)
    contracts5 = {c: json.load(open(ROOT / f"examples/race29/S_t_{c}.json"))
                  for c in CLIPS}
    feats5 = {c: features(ct) for c, ct in contracts5.items()}
    jp = jepa([feats5[c][:80] for c in CLIPS],
              [feats5[c][80:] for c in CLIPS])

    # --- Step2 observer: identity/anatomy report only ---
    ref = descriptor_v2(Image.open(
        Path.home() / "workspace/user/files/1002039962_0_qw60.jpg"))
    id_main = identity_anatomy_observer(main_panels, ref, "restored_main")
    id_actual = identity_anatomy_observer(actual, ref, "actual")

    # --- Output: actual | main verbatim | observer dashboard ---
    # Observers above only read panels; construction copies them.
    assert np.array_equal(main_panels, main_before)
    assert np.array_equal(actual, actual_before)
    out_frames = []
    for t in range(60):
        canvas = Image.new("RGB", (1440, 480), (16, 16, 22))
        canvas.paste(Image.fromarray(actual[t]), (0, 0))
        canvas.paste(Image.fromarray(main_panels[t]), (480, 0))
        d = ImageDraw.Draw(canvas)
        p = contract["panels"][t]
        lines = [
            "OBSERVERS ONLY - main unchanged",
            f"panel {t}/59   actual | main | observer",
            "",
            "STEP1 TRACE->S_t (observer)",
            f" confidence {p['confidence']:.3f}",
            f" unknown {p['unknown']['unknown_frac']:.3f}  "
            f"occluded {p['unknown']['occluded_frac']:.3f}",
            f" eye spacing {p['M']['spacing']:.2f}px  moving",
            f" JEPA h15 {jp['horizons']['15']['jepa_decoded_mse']:.3f} "
            f"< persist {jp['horizons']['15']['persistence_mse']:.3f}",
            "",
            "STEP2 identity/anatomy (report only)",
            f" descriptor dist main "
            f"{id_main['descriptor_v2_distance_to_owner_ref_median']:.3f} "
            f"actual {id_actual['descriptor_v2_distance_to_owner_ref_median']:.3f}",
            f" boundary16 main {id_main['boundary16_median']:.3f} "
            f"actual {id_actual['boundary16_median']:.3f}",
            f" pose main {id_main['pose_detect_rate']:.2f} "
            f"hand {id_main['hand_detect_rate']:.2f}",
            f" verdict(report) "
            f"{'accept' if id_main['race35_v2_verdict_report_only']['accepted'] else 'REJECT-not-applied'}",
            "",
            "no shrink / no freeze / no gate",
            "likeness UNKNOWN owner-eye",
        ]
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
        for j, l in enumerate(lines):
            d.text((972, 18 + j * 27), l, fill=(232, 232, 232), font=font)
        out_frames.append(np.asarray(canvas))
    out_arr = np.stack(out_frames)
    # B1: copied panels pixel-identical pre-encode
    maxdiff_actual = int(np.abs(
        out_arr[:, :, :480].astype(int) - actual.astype(int)).max())
    maxdiff_main = int(np.abs(
        out_arr[:, :, 480:960].astype(int) - main_panels.astype(int)).max())

    tmp = Path("/tmp/race37"); tmp.mkdir(exist_ok=True)
    for i, fr in enumerate(out_arr):
        Image.fromarray(fr).save(tmp / f"{i:03d}.png")
    out_mp4 = OUT / "actual_vs_main_vs_observers_idle.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24",
                    "-i", str(tmp / "%03d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(out_mp4)],
                   check=True, capture_output=True)
    Image.fromarray(out_arr[30]).save(OUT / "mid.png")

    # B2 spacing unchanged, pre- and post-encode
    d_a, med_a = spacing(actual)
    d_m, med_m = spacing(main_panels)
    ratio = med_m / med_a
    corr = float(np.corrcoef(d_a, d_m)[0, 1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_mp4),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    dec = np.frombuffer(raw, np.uint8).reshape(60, 480, 1440, 3)
    _, med_a2 = spacing(dec[:, :, :480])
    _, med_m2 = spacing(dec[:, :, 480:960])
    ratio_post = med_m2 / med_a2
    mae_decoded_main = float(np.abs(
        dec[:, :, 480:960].astype(float) - main_panels.astype(float)).mean())

    # B6 audit: no writes into panel arrays / no verdict branch in code
    src = Path(__file__).read_text()
    audit_hits = [w for w in ("main_panels[", "actual[")
                  if any(w in line and ("=" in line.split(w)[1][:30])
                         and "==" not in line and "assert" not in line
                         and "for " not in line
                         for line in src.splitlines()
                         if "def " not in line and "spacing" not in line
                         and "down240" not in line and "paste" not in line
                         and "descriptor" not in line and "rows" not in line
                         and "seed" not in line and "boundary" not in line
                         and "pose_hand" not in line)]

    h15 = jp["horizons"]["15"]
    bars = {
        "B1_main_pixel_identical_pre_encode": bool(
            maxdiff_main == 0 and maxdiff_actual == 0),
        "B2_spacing_unchanged": bool(
            abs(ratio - 0.9573) < 0.001 and corr >= 0.999
            and abs(ratio_post - ratio) < 0.02),
        "B3_step1_St_observer": bool(
            len(contract["panels"]) == 60 and not bad_keys
            and shuffled_ratio > 2),
        "B4_jepa_observer": bool(
            jp["effective_rank"] > 2
            and h15["shuffled_latent_mse"] > h15["latent_mse"]
            and h15["jepa_decoded_mse"] < h15["persistence_mse"]),
        "B5_step2_identity_anatomy_reported_not_applied": bool(
            id_main["applied_to_output"] is False
            and id_actual["applied_to_output"] is False),
        "B6_observer_only_audit": bool(not audit_hits),
    }
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams",
         "v:0", "-show_entries",
         "stream=width,height,nb_read_frames,r_frame_rate", "-of", "json",
         str(out_mp4)], capture_output=True, text=True)
    res = {
        "protocol_sha256": hashlib.sha256(
            (ROOT / "docs/RACE37_PROTOCOL.md").read_bytes()).hexdigest(),
        "owner_ruling": "step1+2 added too, observers/evaluators only",
        "bars": bars,
        "main_unchanged": {
            "maxdiff_main_pre_encode": maxdiff_main,
            "maxdiff_actual_pre_encode": maxdiff_actual,
            "spacing_median_actual": round(med_a, 4),
            "spacing_median_main": round(med_m, 4),
            "spacing_ratio": round(ratio, 4),
            "spacing_ratio_restored_verification": 0.9573,
            "spacing_corr": round(corr, 4),
            "spacing_ratio_post_encode": round(ratio_post, 4),
            "decoded_main_mae_vs_restored_panels": round(
                mae_decoded_main, 4),
        },
        "step1_observer": {
            "contract": "S_t_v1 on restored main, 60 panels",
            "trace_summary": trace_summary,
            "mean_confidence": round(float(np.mean(
                [p["confidence"] for p in contract["panels"]])), 4),
            "mean_unknown_frac": round(float(np.mean(
                [p["unknown"]["unknown_frac"]
                 for p in contract["panels"]])), 4),
            "forbidden_keys": bad_keys,
            "shuffled_ratio": round(shuffled_ratio, 3),
            "jepa": jp,
            "jepa_losses_kept": "loses h1/h4/h8 vs persistence, "
                                "wins h15 only (race29 narrow)",
        },
        "step2_observer": {"main": id_main, "actual": id_actual},
        "observer_only_audit_hits": audit_hits,
        "video_probe": json.loads(probe.stdout) if probe.stdout else None,
        "runtime_s": round(time.time() - t0, 1),
        "bound": "observers report only, never applied; seen-loop "
                 "memorised main; unseen FAIL stands; likeness "
                 "UNKNOWN owner-eye; MediaPipe imported params "
                 "not claimed, accuracy UNKNOWN",
        "owner_verdict": "UNJUDGED",
    }
    json.dump(res, open(OUT / "results.json", "w"), indent=1, default=str)
    print(json.dumps({"bars": bars, "main_unchanged": res["main_unchanged"],
                      "step1": {k: res["step1_observer"][k] for k in
                                ("trace_summary", "mean_confidence",
                                 "mean_unknown_frac", "shuffled_ratio")},
                      "jepa_h15": h15,
                      "step2_main": id_main, "step2_actual": id_actual,
                      "runtime_s": res["runtime_s"]}, indent=1, default=str))


if __name__ == "__main__":
    main()

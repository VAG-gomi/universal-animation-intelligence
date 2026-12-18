"""Race38: beautiful way. Identity/anatomy inside step1+2 observers
(race37, reused report), step6 memory/CORA + step7 long/efficiency
added as observers on restored main. No feedback, no freeze.
Protocol docs/RACE38_PROTOCOL.md sha 205f6eba pre-registered.
"""
import hashlib, json, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path.home() / "workspace/uai/src"))
from uai.race38.cora import step6_observer

ROOT = Path.home() / "workspace/uai"
OUT = ROOT / "examples/race38"
CLIPS = ["idle", "making_something", "milestone_level_up", "waking", "working"]


def load_restored():
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i",
         str(ROOT / "examples/restored_main/actual_vs_restored_main_idle.mp4"),
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(60, 480, 960, 3)
    return f[:, :, :480].copy(), f[:, :, 480:].copy()


def spacing(panels):
    d = np.abs(np.diff(panels.astype(float), axis=0)).mean(axis=(1, 2, 3))
    return d, float(np.median(d))


def step7_observer(actual, main_panels):
    # Long: continuity log main 60 + actual 5 loops S_t 600 panels.
    d_a, med_a = spacing(actual)
    d_m, med_m = spacing(main_panels)
    loops = {}
    total = 0
    for clip in CLIPS:
        ct = json.load(open(ROOT / f"examples/race29/S_t_{clip}.json"))
        ps = ct["panels"]; total += len(ps)
        loops[clip] = {
            "panels": len(ps),
            "mean_confidence": round(float(np.mean(
                [p["confidence"] for p in ps])), 4),
            "mean_unknown_frac": round(float(np.mean(
                [p["unknown"]["unknown_frac"] for p in ps])), 4),
            "mean_spacing": round(float(np.mean(
                [p["M"]["spacing"] for p in ps])), 4),
        }
    # Efficiency: 240px observer spacing pass vs 480px baseline, timed x5.
    def timed(panels, size):
        small = np.stack([np.asarray(
            Image.fromarray(p).resize((size, size))) for p in panels])
        t0 = time.perf_counter()
        for _ in range(5):
            spacing(small)
        return (time.perf_counter() - t0) / 5
    t480 = timed(main_panels, 480)
    t240 = timed(main_panels, 240)
    mae = float(np.abs(main_panels.astype(float)
                       - actual.astype(float)).mean())
    return {
        "long": {
            "main_panels_logged": 60,
            "actual_loops_panels_logged": total,
            "loops": loops,
            "main_spacing_median": round(med_m, 4),
            "actual_spacing_median": round(med_a, 4),
            "spacing_ratio": round(med_m / med_a, 4),
            "spacing_corr": round(float(np.corrcoef(d_a, d_m)[0, 1]), 4),
            "generated_long_duration_verdict":
                "NOT_ESTABLISHED beyond 60 panels (2.5s); "
                "tiling/replay never upgrades it",
        },
        "efficiency": {
            "S_T_time_speedup_240_vs_480_observer": round(t480 / t240, 3),
            "t480_s_per_pass": round(t480, 4),
            "t240_s_per_pass": round(t240, 4),
            "S_C_compute_pixel_saving": round(1 - (240 * 240) / (480 * 480), 3),
            "R_Q_quality_retained": {
                "spacing_ratio": round(med_m / med_a, 4),
                "mae_main_vs_actual_decoded": round(mae, 4),
            },
            "phone_fps": "UNKNOWN_no_owner_device_measurement",
            "cpu_note": "this VM CPU only; no 700x assumed",
        },
        "applied_to_output": False,
    }


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    actual, main_panels = load_restored()
    main_before, actual_before = main_panels.copy(), actual.copy()
    step12 = json.load(open(ROOT / "examples/race37/results.json"))
    s6 = step6_observer()
    s7 = step7_observer(actual, main_panels)
    assert np.array_equal(main_panels, main_before)
    assert np.array_equal(actual, actual_before)

    font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 19)
    frames = []
    for t in range(60):
        canvas = Image.new("RGB", (1440, 480), (16, 16, 22))
        canvas.paste(Image.fromarray(actual[t]), (0, 0))
        canvas.paste(Image.fromarray(main_panels[t]), (480, 0))
        d = ImageDraw.Draw(canvas)
        lines = [
            "OBSERVERS ONLY - main unchanged",
            f"panel {t}/59  actual | main | observer",
            "",
            "STEP1+2 identity/anatomy inside",
            f" spacing ratio {step12['main_unchanged']['spacing_ratio']:.3f} moving",
            f" identity dist {step12['step2_observer']['main']['descriptor_v2_distance_to_owner_ref_median']:.3f} report",
            "",
            "STEP6 memory/CORA (observer)",
            f" canon {s6['canon_count']}  recall_ok {s6['heldout_recall_ok']}",
            f" shuffled_control_empty {s6['shuffled_control_recall_empty']}",
            " verified corrections only associate",
            "",
            "STEP7 long + efficiency (observer)",
            f" logged main 60 + actual {s7['long']['actual_loops_panels_logged']} panels",
            " long generated NOT_ESTABLISHED >60",
            f" S_T {s7['efficiency']['S_T_time_speedup_240_vs_480_observer']}x  "
            f"S_C {s7['efficiency']['S_C_compute_pixel_saving']}",
            f" R_Q spacing {s7['efficiency']['R_Q_quality_retained']['spacing_ratio']}",
            " phone fps UNKNOWN",
            "",
            "no shrink / no freeze / no gate",
        ]
        for j, l in enumerate(lines):
            d.text((972, 14 + j * 26), l, fill=(232, 232, 232), font=font)
        frames.append(np.asarray(canvas))
    out_arr = np.stack(frames)
    maxdiff_main = int(np.abs(
        out_arr[:, :, 480:960].astype(int) - main_panels.astype(int)).max())
    maxdiff_actual = int(np.abs(
        out_arr[:, :, :480].astype(int) - actual.astype(int)).max())
    tmp = Path("/tmp/race38"); tmp.mkdir(exist_ok=True)
    for i, fr in enumerate(out_arr):
        Image.fromarray(fr).save(tmp / f"{i:03d}.png")
    out_mp4 = OUT / "actual_vs_main_vs_step67_observers_idle.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24",
                    "-i", str(tmp / "%03d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(out_mp4)],
                   check=True, capture_output=True)
    Image.fromarray(out_arr[30]).save(OUT / "mid.png")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_mp4),
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    dec = np.frombuffer(raw, np.uint8).reshape(60, 480, 1440, 3)
    _, med_a2 = spacing(dec[:, :, :480])
    _, med_m2 = spacing(dec[:, :, 480:960])
    ratio = s7["long"]["spacing_ratio"]
    ratio_post = med_m2 / med_a2
    roadmap = (ROOT / "docs/UAI-FULL-DESIGN-ROADMAP.md").read_text()
    bars = {
        "B1_main_pixel_identical": maxdiff_main == 0 and maxdiff_actual == 0,
        "B2_spacing_unchanged": bool(abs(ratio - 0.9573) < 0.001
                                     and s7["long"]["spacing_corr"] >= 0.999
                                     and abs(ratio_post - ratio) < 0.02),
        "B3_step6_cora_verified_only": bool(
            s6["heldout_recall_ok"] and s6["shuffled_control_recall_empty"]
            and not s6["inferred_or_unverified_or_rejected_in_canon"]
            and len(s6["contradictions"]) >= 1
            and s6["anchor_strength_after_forget"] == [1.0]),
        "B4_step7_long_log": bool(
            s7["long"]["main_panels_logged"] == 60
            and s7["long"]["actual_loops_panels_logged"] == 600
            and "NOT_ESTABLISHED" in s7["long"]["generated_long_duration_verdict"]),
        "B5_step7_efficiency_separate": bool(
            s7["efficiency"]["S_T_time_speedup_240_vs_480_observer"] > 0
            and s7["efficiency"]["S_C_compute_pixel_saving"] == 0.75
            and "UNKNOWN" in s7["efficiency"]["phone_fps"]),
        "B6_observer_only": bool(not s6["applied_to_output"]
                                 and not s7["applied_to_output"]),
        "B7_roadmap_beautiful_way": bool(
            "identity/anatomy inside step1+2" in roadmap
            and "6. **Memory/CORA**" in roadmap
            and "7. **Long duration" in roadmap),
    }
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,nb_read_frames,r_frame_rate",
         "-of", "json", str(out_mp4)], capture_output=True, text=True)
    res = {
        "protocol_sha256": hashlib.sha256(
            (ROOT / "docs/RACE38_PROTOCOL.md").read_bytes()).hexdigest(),
        "owner_ruling": "identity/anatomy not separate, inside step1+2 "
                        "observers; keep step6 memory/CORA, step7 long+efficiency",
        "bars": bars,
        "main_unchanged": {"maxdiff_main": maxdiff_main,
                           "maxdiff_actual": maxdiff_actual,
                           "spacing_ratio": ratio,
                           "spacing_corr": s7["long"]["spacing_corr"],
                           "spacing_ratio_post_encode": round(ratio_post, 4)},
        "step12_observers_reused_race37": {
            "spacing_ratio": step12["main_unchanged"]["spacing_ratio"],
            "identity_dist_main": step12["step2_observer"]["main"]
            ["descriptor_v2_distance_to_owner_ref_median"]},
        "step6_cora_observer": s6,
        "step7_long_efficiency_observer": s7,
        "video_probe": json.loads(probe.stdout) if probe.stdout else None,
        "runtime_s": round(time.time() - t0, 1),
        "bound": "observers only; seen-loop memorised main; unseen FAIL "
                 "stands; likeness UNKNOWN; long generated "
                 "NOT_ESTABLISHED; phone fps UNKNOWN",
        "owner_verdict": "UNJUDGED",
    }
    json.dump(res, open(OUT / "results.json", "w"), indent=1, default=str)
    print(json.dumps({"bars": bars, "main": res["main_unchanged"],
                      "step6": s6, "step7": s7,
                      "runtime_s": res["runtime_s"]}, indent=1, default=str))


if __name__ == "__main__":
    main()

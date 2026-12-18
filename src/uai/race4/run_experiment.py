"""Race-4 experiment runner. Protocol pre-registered, hash verified."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
import numpy as np
from .core import (HORIZONS, horizon_predict4, continuity_metrics,
                   sine_frames, stricter_experiment, learn_verbs,
                   verb_example, scene_vector, known_prototype,
                   classify_vector, template_scene, ABSTAIN_DISTANCE,
                   build_parallel_scene, signature_ranges,
                   LatentPredictor, latent_evaluate, motion_checks_pass)
from ..real_motion.bvh import parse_bvh, extract_positions
from ..real_motion.run_experiment import JOINTS as CMU_JOINTS
from ..planner import parse_instruction
from ..curves import sample_keyframes
from ..evaluate import evaluate as evaluate_scene
from ..render import export_project
from ..stage3.creative import build_compound_scene, local_edit

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = "818fb71c725b1e08120de6f7ba07a54d4e649cd096b98247cbc2fe609c8c08ba"
EXISTING = ["02_01", "08_01", "16_01", "35_01"]
CANDIDATES = ["05_01", "09_01", "13_01", "14_01", "15_01", "20_01",
              "25_01", "49_01"]
# observed at download time; oversize excluded per protocol, files deleted
EXCLUDED = {"14_01": {"bytes": 4227101,
                      "sha256": "8eb8626892235ec66f815e7950cbba9e3d9a01a8556dd36c56a336fcab81952e",
                      "reason": ">=2,000,000 bytes, excluded and deleted"},
            "15_01": {"bytes": 4166707,
                      "sha256": "f34bc2257df72cda1e5b68408ece524d5c12aa83d4694a648c3bdbfeb1e7daaa",
                      "reason": ">=2,000,000 bytes, excluded and deleted"}}

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def load_series(clip):
    path = ROOT / f"data/external/cmu/{clip}.bvh"
    bvh = parse_bvh(path.read_text())
    idx = list(range(1, len(bvh.frames), 4))
    pos = extract_positions(bvh, CMU_JOINTS, idx)
    rel = (pos - pos[:, [0], :]).reshape(len(pos), -1)
    return rel, {"bytes": path.stat().st_size, "sha256": sha(path),
                 "bvh_frames": len(bvh.frames), "sampled_frames": len(rel)}

def clips_section(series_by_clip):
    clips = {}
    for clip, (series, meta) in series_by_clip.items():
        split = int(len(series) * 0.6)
        table, info = horizon_predict4(series, split)
        clips[clip] = {"mse_by_method_horizon": table, **info, **meta}
        print(clip, len(series),
              {m: (round(table[m]["30"], 4) if table[m]["30"] is not None else None) for m in table})
    methods = list(next(iter(clips.values()))["mse_by_method_horizon"])
    n = len(clips)
    def avail(m, h):
        return [c["mse_by_method_horizon"][m][str(h)]
                for c in clips.values()
                if c["mse_by_method_horizon"][m][str(h)] is not None]
    mean = {m: {str(h): (float(np.mean(avail(m, h))) if avail(m, h)
                         else None) for h in HORIZONS} for m in methods}
    wins = {m: {str(h): int(sum(
        c["mse_by_method_horizon"][m][str(h)]
        < c["mse_by_method_horizon"]["linear"][str(h)]
        for c in clips.values()
        if c["mse_by_method_horizon"][m][str(h)] is not None))
        for h in HORIZONS} for m in methods if m != "linear"}
    wins_den = {str(h): len(avail("linear", h)) for h in HORIZONS}
    best_counts = {str(h): {} for h in HORIZONS}
    for c in clips.values():
        for h in HORIZONS:
            cand = [m for m in methods
                    if c["mse_by_method_horizon"][m][str(h)] is not None]
            if not cand:
                continue
            best = min(cand,
                       key=lambda m: c["mse_by_method_horizon"][m][str(h)])
            best_counts[str(h)][best] = best_counts[str(h)].get(best, 0) + 1
    return {"clips": clips, "n_clips": n,
            "mean_mse_by_method_horizon": mean,
            "wins_vs_linear": wins, "wins_denominator_per_horizon": wins_den,
            "best_method_counts_per_horizon": best_counts,
            "degradation_ratio_h30_over_h1":
                {m: (mean[m]["30"] / mean[m]["1"]
                     if mean[m]["30"] is not None else None)
                 for m in methods},
            "excluded_candidates": EXCLUDED,
            "bound": "chronological split per clip; action identity "
                     "unverified; 30fps sampled; hips-relative file units"}

def continuity_section():
    test_a = {}
    for action in ("wave", "bow", "reach", "idle", "shy_hide"):
        for fps in (6, 12, 24, 48, 60):
            for dur_label, dur in (("preset", None), ("1.5s", 1.5)):
                scene = parse_instruction(action, duration_s=dur, fps=fps)
                frames = sample_keyframes(scene["keyframes"], fps,
                                           scene["duration_s"])
                test_a[f"{action}_fps{fps}_{dur_label}"] = \
                    continuity_metrics(frames)
    test_b = {}
    for fps in (6, 12, 24, 48, 60):
        scene = parse_instruction("wave", fps=fps)
        frames = sample_keyframes(scene["keyframes"], fps,
                                   scene["duration_s"])
        mid = len(frames) // 2
        frames[mid] = {**frames[mid], "angles": {
            **frames[mid]["angles"],
            "shoulder_r": frames[mid]["angles"].get("shoulder_r", 0.0) + 40.0}}
        test_b[f"fps{fps}"] = continuity_metrics(frames)
    test_c = {}
    for freq, label in ((0.5, "smooth_0.5hz"), (3.0, "fast_3hz_control")):
        for fps in (6, 12, 24, 48, 60):
            test_c[f"{label}_fps{fps}"] = continuity_metrics(
                sine_frames(freq, fps))
    return {"old_rule": "max delta <=30 deg/frame regardless of fps",
            "new_rule": "max velocity <=720 deg/s from actual dt",
            "test_a_authored": test_a,
            "test_a_summary": {
                "old_pass_count": sum(v["old_pass"] for v in test_a.values()),
                "new_pass_count": sum(v["new_pass"] for v in test_a.values()),
                "total": len(test_a)},
            "test_b_planted_snap_40deg": test_b,
            "test_c_sine": test_c,
            "analytic_max_velocity_deg_s": {"0.5hz": 60 * np.pi,
                                            "3hz": 360 * np.pi}}

def verb_section(out):
    prototypes, info = learn_verbs()
    all_protos = dict(prototypes)
    for action in ("wave", "bow", "reach", "idle", "shy_hide"):
        all_protos[action] = known_prototype(action)
    classification, generation = {}, {}
    idle_proto = all_protos["idle"]
    for verb in ("dance", "jump", "clap", "spin"):
        correct, dist_learned, dist_idle = 0, [], []
        for seed in range(3000, 3020):
            vec = scene_vector(verb_example(verb, seed))
            best, _ = classify_vector(vec, all_protos)
            correct += int(best == verb)
            dist_learned.append(float(np.linalg.norm(vec - prototypes[verb])))
            dist_idle.append(float(np.linalg.norm(vec - idle_proto)))
        classification[verb] = {"held_out": 20, "correct": correct,
                                "accuracy": correct / 20}
        # generation from learned prototype
        scene = template_scene(verb)
        proto = prototypes[verb].reshape(5, -1)
        from ..planner import JOINTS
        scene["keyframes"] = [
            {"t": round(f * 2.0, 6),
             "angles": {j: float(proto[i][k]) for k, j in enumerate(JOINTS)
                        if proto[i][k] != 0.0}}
            for i, f in enumerate((0.0, 0.25, 0.5, 0.75, 1.0))]
        frames = sample_keyframes(scene["keyframes"], 24, 2.0)
        findings = evaluate_scene(scene, frames)
        p = export_project(scene, frames, out / f"learned_{verb}.json")
        reloaded = json.loads(Path(p).read_text())
        generation[verb] = {
            "evaluation_passed": sum(f["status"] == "pass" for f in findings),
            "evaluation_total": len(findings),
            "motion_checks_pass": motion_checks_pass(findings),
            "schema_valid": all(
                f["status"] == "pass" for f in findings
                if f["requirement"] == "scene_schema_valid"),
            "mean_distance_prototype_to_heldout": float(np.mean(dist_learned)),
            "mean_distance_idle_to_heldout": float(np.mean(dist_idle)),
            "learned_closer_than_idle":
                bool(np.mean(dist_learned) < np.mean(dist_idle)),
            "export_file": Path(p).name,
            "reload_scene_equal": reloaded["scene"] == scene}
    abstain, nearest = 0, []
    for seed in range(4000, 4020):
        vec = scene_vector(verb_example("swim", seed))
        best, dists = classify_vector(vec, all_protos)
        nearest.append({"nearest": best, "distance": dists[best]})
        abstain += int(dists[best] > ABSTAIN_DISTANCE)
    return {"learning_info": info,
            "stored_parameters": 4 * 5 * 16,
            "classification": classification,
            "classification_overall_accuracy":
                float(np.mean([v["accuracy"] for v in classification.values()])),
            "generation": generation,
            "abstention_unseen_swim": {
                "examples": 20, "abstained": abstain,
                "abstention_rate": abstain / 20,
                "threshold_distance": ABSTAIN_DISTANCE,
                "nearest": nearest},
            "bound": "synthetic authored templates; example-based verb "
                     "acquisition mechanics, not language understanding"}

def parallel_section(out):
    instructions = ["wave while bow", "bow while reaching",
                    "hide while wave then bow", "reach while hide",
                    "wave while wave"]
    results = {}
    for i, text in enumerate(instructions):
        scene = build_parallel_scene(text)
        frames = sample_keyframes(scene["keyframes"], 24,
                                   scene["duration_s"])
        findings = evaluate_scene(scene, frames)
        seg0 = [f for f in frames if f["t"] <= 2.0 + 1e-9]
        old_scene = build_compound_scene(text)
        old_frames = sample_keyframes(old_scene["keyframes"], 24,
                                       old_scene["duration_s"])
        old_seg0 = [f for f in old_frames if f["t"] <= 2.0 + 1e-9]
        p = export_project(scene, frames, out / f"parallel_{i}.json")
        reloaded = json.loads(Path(p).read_text())
        entry = {
            "instruction": text,
            "parallel_plan": scene["parallel_plan"],
            "ownership_conflicts": scene["ownership_conflicts"],
            "frames": len(frames),
            "evaluation_passed": sum(f["status"] == "pass" for f in findings),
            "evaluation_total": len(findings),
            "signature_ranges_segment0_new": signature_ranges(seg0),
            "signature_ranges_segment0_old_parallel_ignored":
                signature_ranges(old_seg0),
            "export_file": Path(p).name,
            "reload_scene_equal": reloaded["scene"] == scene}
        if len(scene["parallel_plan"]) > 1:
            edited = local_edit(scene, 0, "idle")
            outside_before = [kf for kf in scene["keyframes"]
                              if not (0 < kf["t"] < 2.0)]
            outside_after = [kf for kf in edited["keyframes"]
                             if not (0 < kf["t"] < 2.0)]
            entry["local_edit_outside_bit_identical"] = \
                outside_before == outside_after
        results[text] = entry
        print(text, entry["evaluation_passed"], "/",
              entry["evaluation_total"],
              entry["signature_ranges_segment0_new"])
    return results

def jepa_section(series_by_clip, clips_result):
    clip_names = sorted(series_by_clip)
    # (a) within-clip
    within = {}
    for clip in clip_names:
        series, _ = series_by_clip[clip]
        split = int(len(series) * 0.6)
        model = LatentPredictor().fit_encoder(series[:split])
        model.fit_predictors([series], [split])
        within[clip] = {"evaluation": latent_evaluate(model, series, split),
                        "parameters": model.parameter_counts()}
    # (b) cross-clip pooled: first half sorted train, second half test
    half = len(clip_names) // 2
    train_clips, test_clips = clip_names[:half], clip_names[half:]
    train_series = [series_by_clip[c][0] for c in train_clips]
    train_splits = [int(len(s) * 0.6) for s in train_series]
    pooled_X = np.concatenate([s[:sp] for s, sp in
                               zip(train_series, train_splits)])
    pooled = LatentPredictor().fit_encoder(pooled_X)
    pooled.fit_predictors(train_series, train_splits)
    cross = {}
    for clip in test_clips:
        series, _ = series_by_clip[clip]
        split = int(len(series) * 0.6)
        cross[clip] = latent_evaluate(pooled, series, split)
    def mean_decoded(per_clip):
        out = {}
        for h in HORIZONS:
            vals = []
            for v in per_clip.values():
                val = (v["evaluation"][str(h)]["decoded_mse"]
                       if "evaluation" in v else v[str(h)]["decoded_mse"])
                if val is not None:
                    vals.append(val)
            out[str(h)] = float(np.mean(vals)) if vals else None
        return out
    within_mean = mean_decoded(within)
    cross_mean = mean_decoded(cross)
    # baselines from section 1 for comparison (per-clip fitted)
    base_mean = clips_result["mean_mse_by_method_horizon"]
    test_base = {}
    for m in ("persistence", "linear", "ridge_direct_h"):
        test_base[m] = {}
        for h in HORIZONS:
            vals = [clips_result["clips"][c]["mse_by_method_horizon"][m][str(h)]
                    for c in test_clips
                    if clips_result["clips"][c]["mse_by_method_horizon"][m][str(h)]
                    is not None]
            test_base[m][str(h)] = float(np.mean(vals)) if vals else None
    def _wins(get, names):
        out = {}
        for h in HORIZONS:
            wins = den = 0
            for c in names:
                val = get(c, h)
                lin = clips_result["clips"][c]["mse_by_method_horizon"]["linear"][str(h)]
                if val is not None and lin is not None:
                    den += 1
                    wins += int(val < lin)
            out[str(h)] = {"wins": wins, "denominator": den}
        return out
    wins_within = _wins(
        lambda c, h: within[c]["evaluation"][str(h)]["decoded_mse"],
        clip_names)
    wins_cross = _wins(lambda c, h: cross[c][str(h)]["decoded_mse"],
                       test_clips)
    return {"architecture": "linear PCA encoder (latent 8) shared "
                            "context/target, ridge latent predictor per "
                            "horizon, PCA-inverse decoder for reporting "
                            "only; JEPA-style, not JEPA/neural",
            "within_clip": within,
            "within_clip_mean_decoded_mse": within_mean,
            "within_wins_vs_linear": wins_within,
            "cross_clip": {"train_clips": train_clips,
                           "test_clips": test_clips,
                           "per_test_clip": cross,
                           "mean_decoded_mse": cross_mean,
                           "wins_vs_linear": wins_cross,
                           "parameters": pooled.parameter_counts(),
                           "baseline_mean_on_test_clips": test_base,
                           "asymmetry": "ridge_direct_h baseline is "
                                        "per-test-clip fitted; latent "
                                        "model is pooled-train fitted"},
            "baseline_mean_all_clips": {
                m: base_mean[m] for m in
                ("persistence", "linear", "ridge_direct_h",
                 "ridge_large_recursive")}}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="examples/race4")
    args = ap.parse_args()
    out = ROOT / args.out
    out.mkdir(parents=True, exist_ok=True)
    assert sha(ROOT / "docs/RACE4_PROTOCOL.md") == PROTOCOL_SHA, \
        "protocol hash mismatch"
    series_by_clip = {}
    for clip in EXISTING + [c for c in CANDIDATES if c not in EXCLUDED]:
        series_by_clip[clip] = load_series(clip)
    clips_result = clips_section(series_by_clip)
    results = {
        "protocol_sha256": PROTOCOL_SHA,
        "evidence_class": "EXPERIMENTAL EVIDENCE (exact assets/settings)",
        "clips_direct_horizon": clips_result,
        "fps_continuity": continuity_section(),
        "stricter_generative": {
            "by_action": stricter_experiment(),
            "bound": "same candidates as race-3; thresholds "
                     "pre-registered in protocol section 3"},
        "novel_verb_learning": verb_section(out),
        "parallel_segments": parallel_section(out),
        "jepa_style_latent": jepa_section(series_by_clip, clips_result),
    }
    path = out / "results.json"
    path.write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", path, sha(path))

if __name__ == "__main__":
    main()

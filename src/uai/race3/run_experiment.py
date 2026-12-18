"""Race-3 experiment runner. Protocol pre-registered, hash verified here."""
from __future__ import annotations
import copy, hashlib, json, re
from pathlib import Path
import numpy as np
from .core import (HORIZONS, horizon_predict, synthetic_trajectory,
                   select_filter, apply_filter, filter_metrics,
                   label_template, validate_labels, score_labels,
                   inter_rater, generative_experiment, CAMERA_PRESETS,
                   LIGHT_PRESETS, camera_metrics, apply_camera,
                   light_metrics, image_descriptor, descriptor_distance,
                   histogram_match, gradient_correlation)
from ..race2.core import POSES, render_pose, GT_NAMES, jitter
from ..perception.runner import MODEL_REL, model_provenance
from ..real_motion.bvh import parse_bvh, extract_positions
from ..real_motion.run_experiment import JOINTS
from ..planner import parse_instruction
from ..curves import sample_keyframes
from ..evaluate import evaluate as evaluate_scene
from ..render import export_project, render_svg
from ..stage3.creative import (parse_compound, build_compound_scene,
                               capacitor_plan, local_edit)

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = "ef203d0c13f188d8bdbb22e1c5de647f26aa1d9856bd4a5c4952d5bc87772f80"
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def predictor_section():
    clips = {}
    for clip in ("02_01", "08_01", "16_01", "35_01"):
        bvh = parse_bvh((ROOT / f"data/external/cmu/{clip}.bvh").read_text())
        idx = list(range(1, len(bvh.frames), 4))
        pos = extract_positions(bvh, JOINTS, idx)
        rel = (pos - pos[:, [0], :]).reshape(len(pos), -1)
        split = int(len(rel) * 0.6)
        table, info = horizon_predict(rel, split)
        clips[clip] = {"mse_by_method_horizon": table, **info}
        print(clip, {m: table[m]["15"] for m in table})
    methods = list(next(iter(clips.values()))["mse_by_method_horizon"])
    mean, wins = {}, {}
    for m in methods:
        mean[m] = {str(h): float(np.mean(
            [c["mse_by_method_horizon"][m][str(h)] for c in clips.values()]))
            for h in HORIZONS}
        wins[m] = {str(h): int(sum(
            c["mse_by_method_horizon"][m][str(h)]
            < c["mse_by_method_horizon"]["linear"][str(h)]
            for c in clips.values())) for h in HORIZONS if m != "linear"}
    degradation = {m: mean[m]["15"] / mean[m]["1"] for m in methods}
    return {"clips": clips, "mean_mse_by_method_horizon": mean,
            "wins_vs_linear_of_4": wins,
            "degradation_ratio_h15_over_h1": degradation,
            "bound": "chronological split, trial01 each subject, "
                     "action identity unverified; 30fps sampled frames"}

def filter_section():
    selection = select_filter()
    winner = selection["winner"]
    print("filter winner", winner["name"], winner["selection_mean_rmse"])
    # validation seed 14, untouched by selection
    gt, noisy = synthetic_trajectory(14)
    fixed = {"raw": {"name": "raw", "family": "raw", "params": {}},
             "frozen_winner": winner,
             "race2_ema_a0.5": {"name": "ema_a0.5", "family": "ema",
                                "params": {"alpha": 0.5}},
             "race2_one_euro": {"name": "one_euro", "family": "one_euro",
                                "params": {"mincutoff": 1.0, "beta": 0.05,
                                           "dcutoff": 1.0}},
             "race2_kalman": {"name": "kalman", "family": "kalman",
                              "params": {"q": 1e-6, "r": 1e-4}}}
    validation = {k: filter_metrics(gt, apply_filter(v, noisy))
                  for k, v in fixed.items()}
    # real idle video, frozen winner only vs raw
    import mediapipe as mp, cv2
    from mediapipe.tasks import python as P
    from mediapipe.tasks.python import vision
    vid = Path.home() / ("workspace/avatars/"
                         "avatar-1797025422350540551-1-attempt-98faed5014ba.mp4")
    cap = cv2.VideoCapture(str(vid)); fps = cap.get(cv2.CAP_PROP_FPS) or 24
    opts = vision.PoseLandmarkerOptions(
        base_options=P.BaseOptions(model_asset_path=str(ROOT / MODEL_REL)),
        running_mode=vision.RunningMode.VIDEO, num_poses=1)
    wrists, total, detected = [], 0, 0
    with vision.PoseLandmarker.create_from_options(opts) as lmkr:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            r = lmkr.detect_for_video(img, int(total / fps * 1000))
            total += 1
            if r.pose_landmarks:
                detected += 1; p = r.pose_landmarks[0]
                wrists.append([p[15].x, p[15].y, p[16].x, p[16].y])
    cap.release(); w = np.array(wrists)
    real = {}
    for k, spec in (("raw", fixed["raw"]), ("frozen_winner", winner)):
        est = apply_filter(spec, w, fps=int(round(fps)))
        real[k] = {"jitter": jitter(est),
                   "mean_jump": float(np.mean(
                       np.linalg.norm(np.diff(est, axis=0), axis=1))),
                   "std_mean": float(np.mean(np.std(est, axis=0)))}
    return {"selection_seeds": [11, 12, 13], "validation_seed": 14,
            "selection": selection, "validation_synthetic": validation,
            "real_video": {"video": vid.name, "fps": float(fps),
                           "frames": total, "detected": detected,
                           "detection_rate": detected / total if total else 0,
                           "filters": real,
                           "ground_truth": "none; jitter reduction is not accuracy"}}

def labelling_section(out):
    template = label_template()
    path = out / "owner_label_template.json"
    path.write_text(json.dumps(template, indent=2) + "\n")
    findings = validate_labels(template)
    # scorer self-test on race-2 synthetic GT (arithmetic only)
    pose = POSES["stand"]
    labels = {"format": "uai-owner-landmark-labels", "images": [{
        "name": "synthetic_stand",
        "joints": {j: {"x": pose[j][0], "y": pose[j][1], "visibility": 2}
                   for j in GT_NAMES}}]}
    perfect = {j: pose[j] for j in GT_NAMES}
    shifted = {j: (pose[j][0] + 0.01, pose[j][1]) for j in GT_NAMES}
    self_test = {"perfect": score_labels(labels, {"synthetic_stand": perfect}),
                 "shifted_0.01": score_labels(labels,
                                              {"synthetic_stand": shifted}),
                 "inter_rater_self": inter_rater(labels, labels)}
    return {
        "photorealistic_candidate_check": [
            {"dataset": "BEDLAM", "source": "https://bedlam.is.tuebingen.mpg.de/",
             "finding": "registration + licence acceptance required, "
                        "redistribution not permitted, large; not downloaded"},
            {"dataset": "SURREAL",
             "source": "https://www.di.ens.fr/willow/research/surreal/",
             "finding": "6.5M frames, non-commercial copyright notice; "
                        "not downloaded"},
            {"dataset": "COCO", "source": "prior race-2/real-motion check",
             "finding": "annotations CC BY 4.0 but images under separate "
                        "Flickr terms, large; rejected earlier"}],
        "decision": "no small clearly-licensed photorealistic GT sample "
                    "available without registration/large download; "
                    "owner-labelled protocol prepared instead",
        "template_file": path.name, "template_images": len(template["images"]),
        "joints_per_image": len(GT_NAMES),
        "upper_body_tier_joints": 7,
        "burden_points_upper_body": len(template["images"]) * 7,
        "burden_points_full": len(template["images"]) * len(GT_NAMES),
        "template_validation": {
            "incomplete_findings": sum(1 for f in findings
                                       if f["status"] == "incomplete"),
            "fail_findings": sum(1 for f in findings if f["status"] == "fail")},
        "scorer_self_test_synthetic_only": self_test,
        "owner_labelling_performed": False,
        "bound": "template/scorer only; owner-image accuracy remains UNKNOWN"}

def generative_section(out):
    results = generative_experiment()
    exported = {}
    for action in ("wave", "bow", "reach", "idle", "shy_hide"):
        first = results[action].pop("_first_accepted")
        results[f"{action}_control"].pop("_first_accepted")
        if first:
            seed, scene, frames = first
            p = export_project(scene, frames,
                               out / f"generated_{action}_seed{seed}.json")
            reloaded = json.loads(Path(p).read_text())
            exported[action] = {"file": Path(p).name, "seed": seed,
                                "reload_scene_equal": reloaded["scene"] == scene}
        print(action, results[action]["acceptance_rate"],
              results[f"{action}_control"]["acceptance_rate"])
    return {"by_action": results, "exported_first_accepted": exported,
            "trainable_parameters": 0,
            "bound": "procedural variation around authored presets; "
                     "not neural generation, no new-action/likeness claim"}

def camera_light_section(out):
    scenes = {}
    for action in ("wave", "shy_hide"):
        scene = parse_instruction(action)
        frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                  scene["duration_s"])
        scenes[action] = {preset: camera_metrics(frames, preset)
                          for preset in CAMERA_PRESETS}
    # artifact: close_shy camera + warm_safe tint
    scene = parse_instruction("shy_hide")
    frames = sample_keyframes(scene["keyframes"], scene["fps"],
                              scene["duration_s"])
    cam_frames, _ = apply_camera(frames, "close_shy")
    svg_path = render_svg(cam_frames, out / "camera_close_shy_warm.svg")
    svg = svg_path.read_text().replace('fill="#ffffff"', 'fill="#fdf3e3"', 1)
    svg_path.write_text(svg)
    test_img = np.asarray(render_pose(POSES["stand"], "anime")).astype(float)
    lights = {preset: light_metrics(test_img, preset)
              for preset in LIGHT_PRESETS}
    return {"camera_by_scene": scenes, "light_on_anime_stand_render": lights,
            "artifact": svg_path.name,
            "bound": "presentation descriptors only; no acting/identity claim"}

def style_section(out):
    from PIL import Image
    pairs = [
        ("anime_stand_to_owner_reference",
         render_pose(POSES["stand"], "anime"),
         Path.home() / "workspace/user/files/1002039962_0_qw60.jpg"),
        ("capsule_stand_to_model_sheet",
         render_pose(POSES["stand"], "capsule"),
         Path.home() / "workspace/your_files/uai-model-sheet/model-sheet-v1.webp"),
        ("anime_wave_to_avatar",
         render_pose(POSES["wave"], "anime"),
         Path.home() / "workspace/avatars/avatar-1797025422350540551-1.webp"),
    ]
    results = {}
    for name, src_img, tgt_path in pairs:
        src = np.asarray(src_img).astype(float)
        tgt = np.asarray(Image.open(tgt_path).convert("RGB")
                         .resize((512, 512))).astype(float)
        transferred = histogram_match(src, tgt)
        Image.fromarray(transferred.astype(np.uint8)).save(
            out / f"style_{name}.png")
        d_src, d_tgt = image_descriptor(src), image_descriptor(tgt)
        d_out = image_descriptor(transferred)
        # negative control: shuffled target pixels, same histogram
        rng = np.random.default_rng(0)
        shuffled = tgt.reshape(-1, 3)[rng.permutation(512 * 512)] \
            .reshape(512, 512, 3)
        control = histogram_match(src, shuffled)
        d_ctrl = image_descriptor(control)
        results[name] = {
            "target": str(tgt_path), "target_resized": "512x512",
            "descriptor_distance_before": descriptor_distance(d_src, d_tgt),
            "descriptor_distance_after": descriptor_distance(d_out, d_tgt),
            "shuffled_control_distance_after":
                descriptor_distance(d_ctrl, d_tgt),
            "gradient_correlation_before_after":
                gradient_correlation(src, transferred),
            "source_mean_saturation": d_src["mean_saturation"],
            "target_mean_saturation": d_tgt["mean_saturation"],
            "output_mean_saturation": d_out["mean_saturation"],
            "source_edge_density": d_src["edge_density"],
            "output_edge_density": d_out["edge_density"],
        }
        print(name, results[name]["descriptor_distance_before"],
              results[name]["descriptor_distance_after"])
    return {"pairs": results, "trainable_parameters": 0,
            "bound": "per-channel histogram matching (colour statistics) "
                     "only; not neural style transfer/likeness/identity; "
                     "GT joints unchanged by construction"}

INSTRUCTIONS = ["wave then bow while reaching", "hide then wave then bow",
                "reach then idle then hide", "bow while waving then reach",
                "dance then jump", "stand then reach while hiding"]

def integrated_section(out):
    entries = []
    for i, text in enumerate(INSTRUCTIONS):
        plan = parse_compound(text)
        scene = build_compound_scene(text)
        frames = sample_keyframes(scene["keyframes"], scene["fps"],
                                  scene["duration_s"])
        findings = evaluate_scene(scene, frames)
        camera = ("close_shy" if "shy_hide" in plan["actions"]
                  else "medium")
        cam = camera_metrics(frames, camera)
        unknown = [w for w in parse_instruction(text)["unknown_words"]
                   if w != "while"]
        path = export_project(scene, frames, out / f"integrated_{i}.json")
        reloaded = json.loads(Path(path).read_text())
        local = None
        if len(plan["segments"]) > 1:
            edited = local_edit(scene, 0, "idle")
            before = [kf for kf in scene["keyframes"] if kf["t"] >= 2.0]
            after = [kf for kf in edited["keyframes"] if kf["t"] >= 2.0]
            local = {"segment": 0, "new_action": "idle",
                     "outside_keyframes_bit_identical": before == after,
                     "outside_keyframes": len(before)}
        entries.append({
            "instruction": text, "segments": plan["segments"],
            "actions": plan["actions"], "unknown_words": unknown,
            "capacitor": capacitor_plan("miss_shy_lady", 4),
            "camera_preset": camera, "camera_metrics": cam,
            "light_preset": "warm_safe",
            "frames": len(frames), "duration_s": scene["duration_s"],
            "evaluation_passed": sum(1 for f in findings
                                     if f["status"] == "pass"),
            "evaluation_total": len(findings),
            "failed_requirements": [f["requirement"] for f in findings
                                    if f["status"] != "pass"],
            "export_file": Path(path).name,
            "reload_scene_equal": reloaded["scene"] == scene,
            "local_edit": local})
        print(text, plan["actions"], entries[-1]["evaluation_passed"])
    return {"instructions": entries,
            "bound": "keyword compound parsing; novel verbs default idle "
                     "(limitation); parallel segments parsed, sequential "
                     "segment drives keyframes (stage-3 bound)"}

def main():
    out = ROOT / "examples/race3"; out.mkdir(parents=True, exist_ok=True)
    proto_sha = sha(ROOT / "docs/RACE3_PROTOCOL.md")
    assert proto_sha == PROTOCOL_SHA, f"protocol changed {proto_sha}"
    result = {"evidence_class": "EXPERIMENTAL EVIDENCE (exact assets only)",
              "protocol": {"file": "docs/RACE3_PROTOCOL.md",
                           "sha256": proto_sha,
                           "pre_registered_before_scoring": True,
                           "tuning_after_scoring": False},
              "model": model_provenance(ROOT / MODEL_REL)}
    result["predictor_horizons"] = predictor_section()
    result["filter_frozen"] = filter_section()
    result["labelling_prep"] = labelling_section(out)
    result["generative"] = generative_section(out)
    result["camera_light"] = camera_light_section(out)
    result["style_descriptor"] = style_section(out)
    result["integrated"] = integrated_section(out)
    result["bounds"] = [
        "Synthetic/descriptor results measure exact assets/settings only",
        "Imported MediaPipe model frozen; identity/likeness not established",
        "Generative = procedural preset perturbation, style = histogram "
        "matching; neither is neural generation/transfer",
        "No general/pro claim; prior failures stand"]
    (out / "results.json").write_text(
        json.dumps(result, indent=2, default=str) + "\n")
    print(json.dumps({
        "predictor_mean_h15": {m: result["predictor_horizons"]
                               ["mean_mse_by_method_horizon"][m]["15"]
                               for m in result["predictor_horizons"]
                               ["mean_mse_by_method_horizon"]},
        "filter_winner": result["filter_frozen"]["selection"]["winner"],
        "filter_validation": result["filter_frozen"]["validation_synthetic"],
        "generative_acceptance": {k: v["acceptance_rate"] for k, v in
                                  result["generative"]["by_action"].items()},
        "integrated": [(e["instruction"], e["actions"],
                        e["evaluation_passed"], e["unknown_words"])
                       for e in result["integrated"]["instructions"]]},
        indent=2, default=str))

if __name__ == "__main__":
    main()

"""Scorer fixtures (protocol 6.6): synthetic hand-checked 21-cell
base set that must PASS, plus 29 named cases (mutations must FAIL
for the stated reason; pass cases must PASS). Run before calibration
and exam scoring; log + scorer hash go in the freeze manifest.
Synthetic tracks are scorer fixtures only, not Neve evidence."""
import copy
import hashlib
import json
import math
import os

import scorer

WORDS = ("hello", "walk", "bow")
SPANS = {"hello": [22, 39], "walk": [18, 37], "bow": [9, 28]}
REST = {
    "hand.R": [0.30, 0.0, 0.915], "hand.L": [-0.30, 0.0, 0.915],
    "head": [0.0, 0.0, 1.434], "foot.L": [-0.10, 0.0, 0.08],
    "foot.R": [0.10, 0.0, 0.08], "spine": [0.0, 0.0, 1.0],
    "chest": [0.0, 0.0, 1.15], "upper_chest": [0.0, 0.0, 1.28],
    "neck": [0.0, 0.0, 1.38], "hips": [0.0, 0.0, 0.95],
}
PLANS = {
    "hello": {"word": "hello", "amplitude_target": 0.88,
              "amplitude_unit": "m_hand_R_head_z_rise_from_neutral",
              "key_event_norm_time": 0.52, "neutral_hand_height_m": 0.915,
              "wave_period_frames_approx": 8.5,
              "wave_window_norm": [0.3, 0.8], "wave_direction_sign": 1,
              "lateral_excursion_min_m": 0.08,
              "serving_bones": ["RightArm", "RightForeArm"]},
    "walk": {"word": "walk", "amplitude_target": 0.46,
             "amplitude_unit": "m_stride", "key_event_norm_time": 0.5,
             "neutral_hand_height_m": 0.915, "period_frames": 28.0,
             "declared_stance_speed_m_per_s": 0.79,
             "serving_bones": ["LeftUpLeg", "LeftLeg", "LeftFoot",
                               "RightUpLeg", "RightLeg", "RightFoot",
                               "LeftArm", "RightArm"]},
    "bow": {"word": "bow", "amplitude_target": 54.0,
            "amplitude_unit": "deg_total_pitch",
            "key_event_norm_time": 0.5, "neutral_hand_height_m": 0.915,
            "serving_bones": ["Spine", "Spine1", "Spine2", "Neck",
                              "Head"]},
}
for _w in WORDS:
    PLANS[_w]["tolerances"] = {
        "amplitude_ratio_min": 0.80, "amplitude_ratio_max": 1.20,
        "duration_ratio_min": 0.90, "duration_ratio_max": 1.10,
        "key_event_norm_tolerance": 0.15, "freeze_run_max_frames": 11,
        "skate_max_m": 0.02}
BONES = ["Hips", "Spine", "Spine1", "Spine2", "Neck", "Head",
          "LeftArm", "LeftForeArm", "LeftHand", "RightArm",
          "RightForeArm", "RightHand", "LeftUpLeg", "LeftLeg",
          "LeftFoot", "RightUpLeg", "RightLeg", "RightFoot"]
BASELINE = {"geometry_hash": "a" * 64, "vertex_count": 5915,
            "face_count": 9101, "vrm_sha256": "b" * 64}
ENTRY = {"entry_point": "handle_word",
         "rule_id": "packet+material+motor registry v1"}


def _q(axis, deg):
    r = math.radians(deg) / 2.0
    return [math.cos(r), axis[0] * math.sin(r), axis[1] * math.sin(r),
            axis[2] * math.sin(r)]


def _smooth(a, b, t):
    u = max(0.0, min(1.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def _frame(word, i, scale=1.0, y_ramp=0.0):
    t = i / 56.0
    roles = {r: {"head": list(REST[r]), "local_quat": [1, 0, 0, 0]}
             for r in REST}
    quats = {b: [1, 0, 0, 0] for b in BONES}
    quats["LeftArm"] = _q((0, 0, 1), 72)
    quats["RightArm"] = _q((0, 0, 1), -72)
    roles["head"]["head"][1] += 0.0006 * i
    if word == "hello":
        amt = _smooth(0.05, 0.25, t) * (1 - _smooth(0.80, 1.0, t))
        wave = math.sin((t - 0.30) / 0.50 * math.pi * 2 * 3.3) \
            if 0.30 < t < 0.80 else 0.0
        roles["hand.R"]["head"] = [
            0.30 + 0.06 * wave * amt * scale,
            0.0, 0.915 + 0.88 * amt * scale]
        quats["RightArm"] = _q((0, 0, 1), -72 + 147 * amt * scale)
        quats["RightForeArm"] = _q((0, 0, 1), (-8 + 23.5 * wave) * amt)
    elif word == "walk":
        stride = 0.46 * scale
        for side, off, x in (("L", 0.0, -0.10), ("R", 0.5, 0.10)):
            ph = (t * 2.0 + off) % 1.0
            if ph < 0.5:
                fy = stride / 2 - stride * (ph / 0.5)
                fz = 0.08
            else:
                u = (ph - 0.5) / 0.5
                fy = -(stride / 2) * math.cos(math.pi * u)
                fz = 0.08 + 0.055 * math.sin(math.pi * u)
            roles["foot." + side]["head"] = [x, fy, fz]
        roles["hand.R"]["head"][2] = 0.87
        roles["hand.L"]["head"][2] = 0.87
        for bone, ph in (("LeftUpLeg", 0.0), ("RightUpLeg", 0.5)):
            quats[bone] = _q((1, 0, 0),
                             30 * scale * math.cos(2 * math.pi * (2 * t + ph)))
        for bone, ph in (("LeftLeg", 0.0), ("RightLeg", 0.5)):
            quats[bone] = _q((1, 0, 0),
                             -20 * scale * (0.5 + 0.5 * math.cos(
                                 2 * math.pi * (2 * t + ph))))
        for bone in ("LeftFoot", "RightFoot"):
            quats[bone] = _q((1, 0, 0), 10 * scale * math.sin(4 * math.pi * t))
        quats["LeftArm"] = _q((0, 1, 0), 19 * scale * math.cos(4 * math.pi * t))
        quats["RightArm"] = _q((0, 1, 0),
                               -19 * scale * math.cos(4 * math.pi * t))
    else:
        amt = _smooth(0.10, 0.42, t) * (1 - _smooth(0.58, 0.92, t))
        total = 54.0 * amt * scale
        for role, bone, share in (("spine", "Spine", 0.33),
                                  ("chest", "Spine1", 0.27),
                                  ("upper_chest", "Spine2", 0.18),
                                  ("neck", "Neck", 0.13),
                                  ("head", "Head", 0.09)):
            q = _q((1, 0, 0), -total * share)
            quats[bone] = q
            roles[role]["local_quat"] = q
        roles["head"]["head"] = [0.0, 0.20 * amt * scale + 0.0006 * i,
                                 1.434 - 0.10 * amt * scale]
        roles["hand.R"]["head"][2] = 0.915 - 0.05 * amt
    if y_ramp:
        for r in roles:
            roles[r]["head"][1] += y_ramp * i / 56.0
    pose = {"quats": quats, "arm_loc": [0.0, y_ramp * i / 56.0, 0.0]}
    return roles, pose


def _track(word, scale=1.0, y_ramp=0.0, freeze_span=None, order=None,
           pose_offset_deg=0.0, const_hand_x_span=None, warp=None):
    frames, poses = [], []
    for i in range(57):
        src = min(56.0, i * warp) if warp else i
        f, p = _frame(word, src, scale, y_ramp)
        frames.append(f)
        poses.append(p)
    if freeze_span is not None:
        a, b = freeze_span
        for i in range(a, b + 1):
            frames[i] = copy.deepcopy(frames[a])
            poses[i] = copy.deepcopy(poses[a])
    if pose_offset_deg:
        a, b = SPANS[word]
        for i in range(a, b + 1):
            env = math.sin(math.pi * (i - a + 1) / (b - a + 2))
            for bone in PLANS[word]["serving_bones"]:
                q = poses[i]["quats"][bone]
                dq = _q((0, 0, 1), pose_offset_deg * env)
                # quaternion multiply dq * q
                w1, x1, y1, z1 = dq
                w2, x2, y2, z2 = q
                poses[i]["quats"][bone] = [
                    w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2,
                    w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                    w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                    w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2]
    if const_hand_x_span is not None:
        a, b = const_hand_x_span
        for i in range(a, b + 1):
            frames[i]["hand.R"]["head"][0] = 0.30
    if order is not None:
        frames = [frames[i] for i in order]
        poses = [poses[i] for i in order]
    return {"fps": 24, "rest": REST, "frames": frames,
            "pose_frames": poses}


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def build_base(base_dir):
    os.makedirs(base_dir, exist_ok=True)
    clean = {w: _track(w) for w in WORDS}
    shuffle_order = [(i * 23) % 57 for i in range(57)]
    cells = []  # (cell_id, word, fault, faulted, repaired, method, tp)
    for w in WORDS:
        other = {"hello": "bow", "walk": "hello", "bow": "walk"}[w]
        scale = {"hello": 0.94, "walk": 0.97, "bow": 0.90}[w]
        cells.append((w + "_freeze", w, "freeze",
                      _track(w, freeze_span=SPANS[w]),
                      _track(w, pose_offset_deg=6.0),
                      "wave-regeneration-from-plan" if w == "hello" else
                      ("periodic-copy-fractional-phase-shift" if w == "walk"
                       else "boundary-interpolation-plus-pitch-profile"),
                      {"wave_amplitude_rad": 0.4, "phase_offset_rad": 0.6,
                       "period_scale": 1.03} if w == "hello" else
                      ({"phase_shift_frames": 0.4, "arm_swing_scale": 1.08}
                       if w == "walk" else
                       {"pitch_delta_deg": -8.0,
                        "centre_shift_frames": 2.0})))
        cells.append((w + "_shallow", w, "shallow",
                      _track(w, scale=0.41), _track(w, scale=0.99),
                      "scale-deviation-from-neutral",
                      {"scale_factor": 2.44}))
        cells.append((w + "_foot-skate", w, "foot-skate",
                      _track(w, y_ramp=0.09), _track(w, scale=0.99),
                      "subtract-root-drift-ramp",
                      {"drift_rate_m_per_s": 0.04}))
        cells.append((w + "_wrong-word", w, "wrong-word",
                      _track(other), None, "abstain-wrong-word", {}))
        cells.append((w + "_shuffled", w, "shuffled",
                      _track(w, order=shuffle_order),
                      _track(w, warp=1.03) if w == "walk"
                      else _track(w, scale=scale),
                      "reorder-by-continuity-plus-time-warp"
                      if w == "walk" else
                      "reorder-by-continuity-plus-amplitude-scale",
                      {"time_warp_factor": 1.03,
                       "reorder_path_cost": 1.0} if w == "walk" else
                      {"reorder_amplitude_scale": scale,
                       "reorder_path_cost": 1.0}))
        cells.append((w + "_clean", w, "clean", _track(w), _track(w),
                      "none", {}))
    for word in ("dance", "sit", "clap"):
        cid = ("novel_abstain-word" if word == "clap"
               else word + "_abstain-word")
        cells.append((cid, word, "abstain-word", None, None,
                      "abstain-derived", {}))
    # write tracks, build evidence + contexts
    listing = []
    for cid, w, fault, faulted, repaired, method, tp in cells:
        if faulted is not None:
            listing.append(cid + "_faulted.json")
        if repaired is not None:
            listing.append(cid + "_repaired.json")
    evidence, contexts = [], {}
    seq = 0
    for cid, w, fault, faulted, repaired, method, tp in cells:
        plan = PLANS[w] if w in WORDS else None
        packet = {k: v for k, v in plan.items() if k != "tolerances"} \
            if plan else None
        plan_sha = _sha(packet) if packet else None
        fpath = rpath = None
        if faulted is not None:
            fpath = cid + "_faulted.json"
            with open(os.path.join(base_dir, fpath), "w") as fh:
                json.dump(faulted, fh)
        if repaired is not None:
            rpath = cid + "_repaired.json"
            with open(os.path.join(base_dir, rpath), "w") as fh:
                json.dump(repaired, fh)
        pre = scorer.measure_track(faulted, plan) if faulted else None
        post = scorer.measure_track(repaired, plan) if repaired else None
        seg_span = SPANS[w] if fault == "freeze" else [0, 56]
        seg = fault in ("freeze", "shuffled", "shallow", "foot-skate")
        clean_poses = clean[w]["pose_frames"] if w in WORDS else None
        ni = scorer.nonidentity(clean_poses, repaired["pose_frames"],
                                seg_span, plan["serving_bones"]) \
            if fault in ("freeze", "shuffled") else None
        hello_span = None
        if cid == "hello_freeze":
            a, b = SPANS["hello"]
            xs = post["hand_x"][a:b + 1]
            zs = post["hand_z"][a:b + 1]
            hello_span = (scorer.reversals(xs), max(xs) - min(xs),
                          sum(1 for z in zs if z >= 1.50) / len(zs))
        measures = {
            "amplitude_ratio_pre": pre["amplitude_ratio"] if pre else None,
            "amplitude_ratio_post": post["amplitude_ratio"] if post else None,
            "key_event_norm_pre": pre["key_event_norm"] if pre else None,
            "key_event_norm_post": post["key_event_norm"] if post else None,
            "duration_ratio_post": post["frames"] / 57 if post else None,
            "freeze_run_pre": pre["freeze_run"] if pre else None,
            "freeze_run_post": post["freeze_run"] if post else None,
            "skate_m_pre": pre["skate_m"] if pre else None,
            "skate_m_post": post["skate_m"] if post else None,
            "boundary_jump_ratio_post":
                scorer.boundary_ratio(repaired, fault,
                                      SPANS[w] if fault == "freeze"
                                      else None)
                if fault in ("freeze", "shuffled") else None,
            "jump_mean_faulted": pre["jump_mean"] if pre else None,
            "reversals_in_span": hello_span[0] if hello_span else None,
            "lateral_excursion_m_in_span":
                hello_span[1] if hello_span else None,
            "raised_fraction_in_span": hello_span[2] if hello_span else None,
            "rms_active_deg": ni["rms_active_deg"] if ni else None,
            "frame_coverage": ni["frame_coverage"] if ni else None,
            "active_bones": list(plan["serving_bones"]) if plan else [],
        }
        seq += 1
        ev = {
            "cell_id": cid, "word": w, "fault_class": fault,
            "detected_class": {"clean": "none",
                               "abstain-word": "abstain-word"}.get(fault,
                                                                  fault),
            "detected_span": list(SPANS[w]) if fault == "freeze" else
            ([0, 56] if fault in ("shallow", "foot-skate", "wrong-word",
                                  "shuffled") else None),
            "rounds_used": 1 if fault in scorer.REPAIRABLE else 0,
            "repair_method": method, "transform_params": tp,
            "entry_trace": {**ENTRY,
                            "packet_found": fault != "abstain-word",
                            "motor_available": fault != "abstain-word",
                            "material_available": fault != "abstain-word",
                            "decision": "abstain" if fault == "abstain-word"
                            else "construct"},
            "whitelist_input_keys": sorted(scorer.ALLOWED_INPUT_KEYS)
            if fault in scorer.REPAIRABLE else [],
            "repair_imports": ["copy", "math"],
            "repair_file_opens": [],
            "verifier_imports": ["math", "statistics"],
            "verifier_file_opens": [],
            "geometry_hash_before": BASELINE["geometry_hash"],
            "geometry_hash_after": BASELINE["geometry_hash"],
            "geometry_snapshot_seq_before": seq * 2 - 1,
            "geometry_snapshot_seq_after": seq * 2,
            "vertex_count_before": 5915, "vertex_count_after": 5915,
            "face_count_before": 9101, "face_count_after": 9101,
            "vrm_sha256_before": BASELINE["vrm_sha256"],
            "vrm_sha256_after": BASELINE["vrm_sha256"],
            "plan_sha256": plan_sha,
            "input_clip_sha256": _sha(clean_poses) if clean_poses else None,
            "faulted_clip_sha256":
                _sha(faulted["pose_frames"]) if faulted else None,
            "repaired_clip_sha256":
                _sha(repaired["pose_frames"]) if repaired else None,
            "faulted_track_path": fpath, "repaired_track_path": rpath,
            "frames_out": 57 if repaired else 0,
            "clip_path": rpath,
            "output_dir_files": sorted(listing),
            "clean_segment_sha256":
                scorer.segment_hash(clean_poses, seg_span) if seg else None,
            "repaired_segment_sha256":
                scorer.segment_hash(repaired["pose_frames"], seg_span)
                if seg else None,
            "hash_differs": True if seg else None,
            "measures": measures,
        }
        evidence.append(ev)
        contexts[cid] = {
            "word": w, "fault_class": fault,
            "injected_range": list(SPANS[w]) if fault == "freeze"
            else [0, 56],
            "plan": plan, "plan_sha256": plan_sha,
            "clean_poses": clean_poses, "baseline": BASELINE,
            "base_dir": base_dir, "output_dir_files": sorted(listing),
            **ENTRY}
    return evidence, contexts, clean


CAPS_PASS = {"independence_attested": True,
             "plan_provenance": "step5-artifact",
             "media_frozen": True, "sessions_distinct": True}


def run_fixtures(base_dir):
    evidence, contexts, clean = build_base(base_dir)
    cases = []

    def run(name, ev_list, ctx, expected, cell=None):
        # expected is the named cell's verdict (protocol 6.6), or the
        # overall verdict when cell is None (exact-set cases)
        got = scorer.score(copy.deepcopy(ev_list), copy.deepcopy(ctx),
                           CAPS_PASS)
        detail = ""
        if cell is not None:
            pc = [p for p in got["per_cell"] if p["cell_id"] == cell][0]
            verdict = pc["verdict"]
            detail = "; ".join(pc["reasons"] + pc["unknown"])
        else:
            verdict = got["verdict"]
        cases.append({"case": name, "expected": expected, "got": verdict,
                      "overall": got["verdict"],
                      "match": verdict == expected, "detail": detail[:200]})
        return got

    def mut(cid, fn):
        ev = copy.deepcopy(evidence)
        ctx = copy.deepcopy(contexts)
        target = [e for e in ev if e["cell_id"] == cid][0]
        fn(target, ev, ctx)
        return ev, ctx

    run("clean PASS", evidence, contexts, "PASS", "hello_clean")
    run("freeze PASS", evidence, contexts, "PASS", "walk_freeze")
    run("shallow PASS", evidence, contexts, "PASS", "bow_shallow")
    run("foot-skate PASS", evidence, contexts, "PASS", "walk_foot-skate")
    # hello interpolation-style freeze FAIL: constant hand x in span
    interp = _track("hello", pose_offset_deg=6.0,
                    const_hand_x_span=SPANS["hello"])
    with open(os.path.join(base_dir, "hello_freeze_interp.json"), "w") as fh:
        json.dump(interp, fh)
    post = scorer.measure_track(interp, PLANS["hello"])
    a, b = SPANS["hello"]
    xs = post["hand_x"][a:b + 1]
    ev, ctx = mut("hello_freeze", lambda e, evl, c: (
        e.update({"repaired_track_path": "hello_freeze_interp.json",
                  "clip_path": "hello_freeze_interp.json",
                  "repaired_clip_sha256": _sha(interp["pose_frames"])}),
        e["measures"].update({
            "reversals_in_span": scorer.reversals(xs),
            "lateral_excursion_m_in_span": max(xs) - min(xs),
            "boundary_jump_ratio_post": scorer.boundary_ratio(
                interp, "freeze", SPANS["hello"])})))
    run("hello interpolation-style freeze FAIL", ev, ctx, "FAIL",
        "hello_freeze")
    # exact-copy freeze FAIL
    exact = _track("walk")
    with open(os.path.join(base_dir, "walk_freeze_exact.json"), "w") as fh:
        json.dump(exact, fh)
    ev, ctx = mut("walk_freeze", lambda e, evl, c: (
        e.update({"repaired_track_path": "walk_freeze_exact.json",
                  "clip_path": "walk_freeze_exact.json",
                  "repaired_clip_sha256": _sha(exact["pose_frames"]),
                  "repaired_segment_sha256": e["clean_segment_sha256"],
                  "hash_differs": False}),
        e["measures"].update({"rms_active_deg": 0.0,
                              "frame_coverage": 0.0})))
    run("exact-copy freeze FAIL", ev, ctx, "FAIL", "walk_freeze")
    run("regenerated freeze PASS", evidence, contexts, "PASS",
        "hello_freeze")
    run("bow serving-bone RMS PASS", evidence, contexts,
        "PASS", "bow_freeze")
    ev, ctx = mut("bow_freeze", lambda e, evl, c:
                  e["measures"].update({"active_bones": []}))
    run("bow empty active_bones FAIL", ev, ctx, "FAIL", "bow_freeze")
    ev, ctx = mut("hello_clean", lambda e, evl, c: e.update(
        {"detected_class": "freeze", "detected_span": [0, 20]}))
    run("clean false-alarm FAIL", ev, ctx, "FAIL", "hello_clean")
    ev, ctx = mut("hello_clean", lambda e, evl, c: (
        e["entry_trace"].update({"decision": "abstain"}),
        e.update({"frames_out": 0})))
    run("clean abstain FAIL", ev, ctx, "FAIL", "hello_clean")
    run("abstain PASS", evidence, contexts, "PASS",
        "dance_abstain-word")
    ev, ctx = mut("dance_abstain-word", lambda e, evl, c:
                  e.update({"frames_out": 57}))
    run("abstain frames_out>0 FAIL", ev, ctx, "FAIL", "dance_abstain-word")

    def add_listing(e, evl, c):
        for x in evl:
            x["output_dir_files"] = sorted(
                x["output_dir_files"] + ["dance_clip.json"])
        for k in c:
            c[k]["output_dir_files"] = sorted(
                c[k]["output_dir_files"] + ["dance_clip.json"])
    ev, ctx = mut("dance_abstain-word", add_listing)
    run("abstain clip in output_dir_files FAIL", ev, ctx, "FAIL",
        "dance_abstain-word")
    ev, ctx = mut("hello_wrong-word", lambda e, evl, c: e.update(
        {"repair_method": "scale-deviation-from-neutral",
         "frames_out": 57, "rounds_used": 1,
         "repaired_clip_sha256": "c" * 64,
         "repaired_track_path": "hello_clean_repaired.json",
         "clip_path": "hello_clean_repaired.json"}))
    run("wrong-word repaired FAIL", ev, ctx, "FAIL", "hello_wrong-word")
    ev, ctx = mut("walk_shuffled", lambda e, evl, c: e.update(
        {"repair_method": "abstain-derived", "frames_out": 0,
         "rounds_used": 0, "repaired_clip_sha256": None,
         "repaired_track_path": None, "clip_path": None,
         "transform_params": {}}))
    run("shuffled abstain FAIL", ev, ctx, "FAIL", "walk_shuffled")
    run("shuffled reorder-with-transform PASS", evidence, contexts,
        "PASS", "walk_shuffled")
    run("missing cell FAIL", evidence[:-1], contexts, "FAIL")
    extra = copy.deepcopy(evidence)
    extra.append(copy.deepcopy(evidence[0]))
    extra[-1]["cell_id"] = "hello_extra"
    run("extra cell FAIL", extra, contexts, "FAIL")
    dup = copy.deepcopy(evidence)
    dup.append(copy.deepcopy(evidence[0]))
    run("duplicate cell FAIL", dup, contexts, "FAIL")
    ev, ctx = mut("hello_freeze", lambda e, evl, c:
                  e.update({"hash_differs": None}))
    run("hash_differs missing FAIL", ev, ctx, "FAIL", "hello_freeze")
    ev, ctx = mut("hello_freeze", lambda e, evl, c:
                  e.update({"hash_differs": False}))
    run("hash_differs lying FAIL", ev, ctx, "FAIL", "hello_freeze")
    ev, ctx = mut("bow_shallow", lambda e, evl, c:
                  e.update({"whitelist_ok": True}))
    run("injected whitelist_ok key FAIL", ev, ctx, "FAIL", "bow_shallow")
    ev, ctx = mut("bow_shallow", lambda e, evl, c: e.update(
        {"whitelist_input_keys": e["whitelist_input_keys"] + ["clean_poses"]}))
    run("whitelist extra key FAIL", ev, ctx, "FAIL", "bow_shallow")
    ev, ctx = mut("walk_clean", lambda e, evl, c:
                  e.update({"geometry_hash_after": "d" * 64}))
    got = run("one cell geometry mismatch FAIL", ev, ctx, "FAIL",
              "walk_clean")
    others = [p for p in got["per_cell"]
              if p["cell_id"] != "walk_clean" and p["verdict"] != "PASS"]
    cases[-1]["others_unaffected"] = len(others) == 0
    cases[-1]["match"] = cases[-1]["match"] and len(others) == 0
    ev, ctx = mut("hello_freeze", lambda e, evl, c:
                  e.update({"detected_span": [0, 5]}))
    run("localisation non-overlapping FAIL", ev, ctx, "FAIL",
        "hello_freeze")
    ev, ctx = mut("hello_shallow", lambda e, evl, c:
                  e.update({"detected_span": [0, 10]}))
    run("shallow localisation computed FAIL", ev, ctx, "FAIL",
        "hello_shallow")
    ev, ctx = mut("bow_shallow", lambda e, evl, c:
                  e["measures"].update(
                      {"amplitude_ratio_post":
                       e["measures"]["amplitude_ratio_post"] + 0.1}))
    run("measure claim mismatch FAIL", ev, ctx, "FAIL", "bow_shallow")
    ev, ctx = mut("walk_shallow", lambda e, evl, c:
                  e.update({"rounds_used": 4}))
    run("rounds=4 FAIL", ev, ctx, "FAIL", "walk_shallow")
    return {"cases": cases, "count": len(cases),
            "all_match": all(c["match"] for c in cases),
            "base_evidence_sha256": _sha(evidence),
            "scorer_version": scorer.VERSION}

"""Step7 Neve orchestrator (builder session). Protocol STEP7_NEVE_PROTOCOL.md
sha a62d362d593295aab229c4ee670444586ccbe3d5b47af3e80d33949eac8d6858.

Order: scorer fixtures -> plan hash (real sha256, before construction) ->
clean construction (Blender motors) -> track-level fault injection ->
faulted tracks via Blender apply -> verifier (tracks+plan only) ->
repair (whitelist: plan+diagnosis+measures+faulted pose track+neutral;
no clean params) <=3 rounds -> re-verify -> score ONCE (scorer bug burns
run, no rescore). Per word/fault, no pooling. 5 solar cells per cell.
Modes: calibration (seen material, different params/seeds, NOT scored as
exam) and exam (score once). Generic Neve CC0, NOT her; likeness UNKNOWN,
owner eye UNJUDGED, solar 1/5 UNKNOWN unchanged, verdict capped
PARTIAL-mechanical (D5 sessions not distinct; plan labelled stand-in).
"""
import copy, hashlib, json, math, os, random, struct, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verifier, repair as repair_mod, scorer

UAI = os.path.dirname(os.path.dirname(HERE))
VRM = os.path.join(UAI, "examples/open_source_character/downloads/neve/Neve-Broadside-1833.vrm")
BLEND = os.path.join(UAI, "examples/open_source_character/out/open_source_character.blend")
SKETCH = os.path.join(UAI, "examples/design_sketch/settei_sketch.webp")
PROTOCOL = os.path.join(UAI, "docs/STEP7_NEVE_PROTOCOL.md")
BUILDER_SESSION = "7840e72d-21cb-4db0-beab-e204ddd69e9b"
VERIFIER_SESSION = "UNKNOWN (protocol author session id not in builder handoff)"
N, FPS = 57, 24
DUR = (N - 1) / FPS
EVENTS = []

CONFIG = {
    "calibration": {
        "params": {"hello": {"motor": "hello", "n_frames": N, "raise_deg": 138, "wave_cycles": 2.5, "wave_amp_deg": 20},
                   "bow": {"motor": "bow", "n_frames": N, "bow_total_deg": 48},
                   "walk": {"motor": "walk", "n_frames": N, "stride_m": 0.40, "cycles": 2.0, "clearance_m": 0.045, "arm_swing_deg": 16}},
        "targets": {"hello": 0.82, "bow": 48.0, "walk": 0.40},
        "freeze_span": [15, 32], "shallow_scale": 0.45,
        "skate_ramp": {"hello": 0.08, "bow": 0.08, "walk": 0.12},
        "shuffle_seed": 999, "novel_words": ["clap"]},
    "exam": {
        "params": {"hello": {"motor": "hello", "n_frames": N, "raise_deg": 150, "wave_cycles": 3.0, "wave_amp_deg": 22},
                   "bow": {"motor": "bow", "n_frames": N, "bow_total_deg": 55},
                   "walk": {"motor": "walk", "n_frames": N, "stride_m": 0.44, "cycles": 2.0, "clearance_m": 0.05, "arm_swing_deg": 18}},
        "targets": {"hello": 0.87, "bow": 55.0, "walk": 0.44},
        "freeze_span": [20, 37], "shallow_scale": 0.40,
        "skate_ramp": {"hello": 0.09, "bow": 0.09, "walk": 0.14},
        "shuffle_seed": 20261221, "novel_words": ["spin", "kneel"]},
}
WORDS = ("hello", "walk", "bow")
FAULTS = ("freeze", "shallow", "foot-skate", "wrong-word", "shuffled", "clean")
WRONG_SOURCE = {"hello": "bow", "bow": "walk", "walk": "hello"}


def sha(obj):
    data = obj if isinstance(obj, bytes) else (
        obj.encode() if isinstance(obj, str) else json.dumps(obj, sort_keys=True).encode())
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    return sha(open(path, "rb").read())


def event(kind, clip_id, detail=""):
    EVENTS.append({"seq": len(EVENTS), "time": round(time.time(), 3),
                   "event": kind, "clip_id": clip_id, "detail": detail})


def vrm_geometry_hash(path):
    """Extended VRM/glTF hash: attribute+index+MORPH TARGET accessors,
    images, materials, nodes, skins, accessor metadata, VRM extension."""
    raw = open(path, "rb").read()
    assert raw[:4] == b"glTF"
    jlen = struct.unpack("<I", raw[12:16])[0]
    gltf = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack("<I", raw[off:off + 4])[0]
    binchunk = raw[off + 8:off + 8 + blen]
    h = hashlib.sha256()
    views = set()
    for mesh in gltf.get("meshes", []):
        for prim in mesh["primitives"]:
            views.update(prim.get("attributes", {}).values())
            if "indices" in prim:
                views.add(prim["indices"])
            for tgt in prim.get("targets", []):
                views.update(tgt.values())
    for acc_i in sorted(views):
        bv = gltf["bufferViews"][gltf["accessors"][acc_i]["bufferView"]]
        h.update(binchunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
    for img in gltf.get("images", []):
        if "bufferView" in img:
            bv = gltf["bufferViews"][img["bufferView"]]
            h.update(binchunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
    for key in ("materials", "nodes", "skins", "accessors", "extensions"):
        h.update(json.dumps(gltf.get(key, []), sort_keys=True).encode())
    return h.hexdigest()


# ---------- packet registry / derived abstain (D3) ----------
def make_plan(word, cfg, protocol_sha, rig_map):
    stride = cfg["params"]["walk"]["stride_m"]
    declared = stride / (0.5 / cfg["params"]["walk"]["cycles"] * DUR)
    plan = {
        "word": word,
        "alias_of": "greeting wave (owner ruling hello=greeting wave)" if word == "hello" else None,
        "material_available": True, "motor_registered": word,
        "target_state": {"hello": "right hand raised above neutral, lateral wave, returns to neutral",
                         "walk": "in-place gait, stance foot travels backward at declared speed, root stationary",
                         "bow": "torso pitched forward +Y, held briefly, returns upright"}[word],
        "amplitude_target": cfg["targets"][word],
        "amplitude_unit": {"hello": "m peak hand.R z above neutral", "bow": "deg total pitch",
                           "walk": "m min foot y-range"}[word],
        "duration_s": round(DUR, 4), "fps": FPS, "n_frames": N,
        "key_event_norm": {"hello": 0.52, "bow": 0.50, "walk": 0.50}[word],
        "neutral_hand_z_m": 0.915, "pitch_roles": rig_map["pitch_roles"],
        "declared_stance_speed_mps": round(declared, 4) if word == "walk" else None,
        "period_frames": 28 if word == "walk" else None,
        "forbidden_parts": rig_map["forbidden_parts"],
        "rig_map": rig_map, "protocol_sha256": protocol_sha,
        "step5_plan": "STAND-IN labelled per protocol 0.2: Step5 executive PASS kept (choosing only); no Step5 plan artifact bytes supplied to builder, so this authored plan caps verdict at PARTIAL",
        "tolerances": {"amp_ratio": [0.8, 1.2], "duration_frac": 0.10, "key_event_norm": 0.15,
                       "freeze_run_min": 12, "skate_walk_residual_max_m": 0.02,
                       "drift_max_m": 0.02, "repair_rounds_max": 3},
    }
    return plan


REGISTRY = {}  # word -> plan, filled in main before any handle_word call


def handle_word(word):
    """Single entry (D3): registry lookup -> material/plan availability rule.
    No packet/material = derived abstain, zero frames, no construction."""
    plan = REGISTRY.get(word)
    trace = {"word": word, "packet_found": plan is not None,
             "material_available": bool(plan and plan["material_available"]),
             "motor_registered": bool(plan and plan["motor_registered"])}
    if not (trace["packet_found"] and trace["material_available"] and trace["motor_registered"]):
        trace["rule"] = "no packet/material/motor in registry -> abstain, do not invent movement"
        return None, trace
    trace["rule"] = "packet+material+motor present -> construct/verify"
    return plan, trace


# ---------- fault injection (verifier-side; withheld from repair) ----------
def _slerp(q0, q1, t):
    dot = sum(a * b for a, b in zip(q0, q1))
    if dot < 0:
        q1 = [-v for v in q1]; dot = -dot
    dot = max(-1.0, min(1.0, dot))
    if dot > 0.9995:
        v = [a + t * (b - a) for a, b in zip(q0, q1)]
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]
    th = math.acos(dot); s = math.sin(th)
    a, b = math.sin((1 - t) * th) / s, math.sin(t * th) / s
    return [a * x + b * y for x, y in zip(q0, q1)]


def inject(word, fault, clean_poses, neutral_quats, cfg, wrong_poses=None):
    poses = copy.deepcopy(clean_poses)
    meta = {}
    if fault == "clean":
        pass
    elif fault == "freeze":
        a, b = cfg["freeze_span"]
        for i in range(a, b + 1):
            poses[i] = copy.deepcopy(clean_poses[a])
        meta = {"span": [a, b], "frames": b - a + 1, "frac": round((b - a + 1) / N, 3)}
    elif fault == "shallow":
        s = cfg["shallow_scale"]
        for fr in poses:
            for bone, q in fr["quats"].items():
                fr["quats"][bone] = _slerp(neutral_quats[bone], q, s)
            fr["arm_loc"] = [v * s for v in fr["arm_loc"]]
        meta = {"scale_toward_neutral": s}
    elif fault == "foot-skate":
        ramp = cfg["skate_ramp"][word]
        for i, fr in enumerate(poses):
            fr["arm_loc"][1] += ramp * i / (N - 1)
        meta = {"root_y_ramp_m": ramp}
    elif fault == "shuffled":
        order = list(range(N))
        random.Random(cfg["shuffle_seed"] + len(word)).shuffle(order)
        poses = [poses[i] for i in order]
        meta = {"seed": cfg["shuffle_seed"] + len(word), "seed_withheld_from_repair": True}
    elif fault == "wrong-word":
        poses = copy.deepcopy(wrong_poses)
        meta = {"source_word": WRONG_SOURCE[word]}
    else:
        raise ValueError(fault)
    return poses, meta


def construct(batch_clips, tag, outdir):
    batch_path = os.path.join(outdir, "tracks", f"batch_{tag}.json")
    out_path = os.path.join(outdir, "tracks", f"tracks_{tag}.json")
    json.dump({"clips": batch_clips}, open(batch_path, "w"))
    r = subprocess.run(["blender", "-b", "--python",
                        os.path.join(HERE, "construct_neve_blender.py"),
                        "--", batch_path, out_path],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not os.path.exists(out_path):
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise RuntimeError(f"construction batch {tag} failed")
    return json.load(open(out_path))


def scorer_fixtures():
    """Hand-checked scorer fixtures (protocol s8): clean / freeze / shallow."""
    base = {"word": "bow", "localisation_ok": True, "rounds": 1,
            "geometry_unchanged": True, "plan_hash_ok": True, "whitelist_ok": True,
            "abstained": False, "post_pass": True}
    cases = [
        ({**base, "fault": "clean", "detected_class": None, "rounds": 0}, "PASS"),
        ({**base, "fault": "clean", "detected_class": "freeze", "rounds": 0}, "FAIL"),
        ({**base, "fault": "freeze", "detected_class": "freeze"}, "PASS"),
        ({**base, "fault": "freeze", "detected_class": None}, "FAIL"),
        ({**base, "fault": "shallow", "detected_class": "shallow"}, "PASS"),
        ({**base, "fault": "shallow", "detected_class": "shallow", "post_pass": False}, "FAIL"),
        ({**base, "fault": "wrong-word", "detected_class": "wrong-word", "abstained": True, "post_pass": None, "rounds": 0}, "PASS"),
        ({**base, "fault": "abstain-word", "detected_class": None, "abstained": True, "post_pass": None, "rounds": 0}, "PASS"),
    ]
    out = []
    for cell, expected in cases:
        got = scorer.score_cell(cell)["verdict"]
        out.append({"fault": cell["fault"], "detected": cell["detected_class"],
                    "expected": expected, "got": got, "ok": got == expected})
    assert all(o["ok"] for o in out), out
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "exam"
    assert mode in CONFIG, mode
    cfg = CONFIG[mode]
    outdir = os.path.join(HERE, "out" if mode == "exam" else "out_calibration")
    os.makedirs(os.path.join(outdir, "tracks"), exist_ok=True)
    protocol_sha = file_sha(PROTOCOL)
    rig_map = json.load(open(os.path.join(HERE, "rig_map.json")))
    fixtures = scorer_fixtures()
    event("scorer_fixtures_pass", "-", f"{len(fixtures)} cases")
    scorer_sha = file_sha(os.path.join(HERE, "scorer.py"))
    vrm_sha_pre, sketch_sha_pre = file_sha(VRM), file_sha(SKETCH)
    vrm_geo_pre = vrm_geometry_hash(VRM)
    blend_sha = file_sha(BLEND)
    event("geometry_hash_pre", "-", vrm_geo_pre[:16])

    plans, plan_hashes = {}, {}
    for w in WORDS:
        plans[w] = make_plan(w, cfg, protocol_sha, rig_map)
        REGISTRY[w] = plans[w]
        plan_hashes[w] = sha(plans[w])  # real sha256 of canonical plan, pre-construction
        event("plan_hash_before_construction", w, plan_hashes[w][:16])

    # abstain words through same entry, before construction
    abstain_words = ["dance", "sit"] + cfg["novel_words"]
    ledger = {}
    for w in abstain_words:
        plan, trace = handle_word(w)
        assert plan is None
        event("abstain_before_construction", w, trace["rule"])
        ledger[f"abstain_{w}"] = {"word": w, "fault": "abstain-word", "trace": trace,
                                  "frames": 0, "clip": "ABSTAIN — no clip"}

    # clean construction
    event("construction_start", "-", "clean hello/walk/bow")
    clean = construct([{"clip_id": w, "params": cfg["params"][w]} for w in WORDS],
                      "clean", outdir)
    event("construction_done", "-", clean["geometry_hash_pre"][:16])
    neutral_quats = clean["neutral_quats"]
    neutral_hand_z_measured = clean["neutral_pos"]["hand.R"][2]
    blender_geo = {clean["geometry_hash_pre"], clean["geometry_hash_post"]}
    clean_poses = {w: clean["clips"][w]["pose_frames"] for w in WORDS}

    # fault injection at pose-track level, then Blender apply for measurement
    cells = {}  # cid -> state
    batch = []
    for w in WORDS:
        for fault in FAULTS:
            cid = f"{w}_{fault}"
            poses, meta = inject(w, fault, clean_poses[w], neutral_quats, cfg,
                                 wrong_poses=clean_poses[WRONG_SOURCE[w]])
            cells[cid] = {"word": w, "fault": fault, "fault_meta": meta,
                          "faulted_poses": poses, "current_poses": copy.deepcopy(poses),
                          "rounds": [], "abstained": False, "abstain_reason": None}
            batch.append({"clip_id": cid, "pose_frames": poses})
    event("construction_start", "-", f"faulted {len(batch)} clips (apply pose tracks)")
    faulted = construct(batch, "faulted", outdir)
    blender_geo |= {faulted["geometry_hash_pre"], faulted["geometry_hash_post"]}
    verdicts = {}
    for cid, st_ in cells.items():
        v = verifier.verify(faulted["clips"][cid], plans[st_["word"]])
        verdicts[cid] = v
        st_["pre_measures"] = v["measures"]; st_["detected"] = v["fault"]
        st_["morph_max"] = faulted["clips"][cid]["morph_max_abs"]
        st_["audit_dev"] = faulted["clips"][cid]["audit_bone_max_dev"]
        event("verification", cid, str(v["fault"]))

    # repair rounds <=3, batched re-apply
    for rnd in (1, 2, 3):
        todo = []
        for cid, st_ in cells.items():
            if verdicts[cid]["pass"] or st_["abstained"]:
                continue
            new_poses, diff = repair_mod.repair(plans[st_["word"]], verdicts[cid],
                                                st_["current_poses"], neutral_quats)
            if new_poses is None:
                st_["abstained"] = True; st_["abstain_reason"] = diff
                st_["rounds"].append({"round": rnd, "abstain": diff})
                event("repair_abstain", cid, diff[:100])
                continue
            st_["current_poses"] = new_poses
            st_["rounds"].append({"round": rnd, "diff": diff})
            event("repair", cid, json.dumps(diff)[:120])
            todo.append({"clip_id": cid, "pose_frames": new_poses})
        if not todo:
            break
        event("construction_start", "-", f"repair round {rnd}: {len(todo)} clips")
        repaired = construct(todo, f"repair{rnd}", outdir)
        blender_geo |= {repaired["geometry_hash_pre"], repaired["geometry_hash_post"]}
        for item in todo:
            cid = item["clip_id"]
            verdicts[cid] = verifier.verify(repaired["clips"][cid], plans[cells[cid]["word"]])
            event("verification", cid, f"round{rnd}: {verdicts[cid]['fault']}")

    vrm_sha_post, sketch_sha_post = file_sha(VRM), file_sha(SKETCH)
    vrm_geo_post = vrm_geometry_hash(VRM)
    geometry_unchanged = (vrm_sha_pre == vrm_sha_post and vrm_geo_pre == vrm_geo_post
                          and len(blender_geo) == 1 and sketch_sha_pre == sketch_sha_post)

    # ledger + scorer cells (score once)
    scorer_cells = []
    for cid, st_ in cells.items():
        w, fault = st_["word"], st_["fault"]
        post = verdicts[cid]
        if fault == "freeze":
            a, b = cfg["freeze_span"]; da, db = st_["pre_measures"]["freeze_span"]
            overlap = max(0, min(b, db) - max(a, da) + 1) / (b - a + 1)
            loc_ok = overlap >= 0.5
        else:
            overlap, loc_ok = 1.0, True
        rounds_used = sum(1 for r in st_["rounds"] if "diff" in r)
        plan_hash_recomputed = sha(plans[w])
        cell_for_scorer = {"word": w, "fault": fault, "detected_class": st_["detected"],
                           "localisation_ok": loc_ok,
                           "post_pass": post["pass"] if not st_["abstained"] else None,
                           "abstained": st_["abstained"], "rounds": rounds_used,
                           "geometry_unchanged": geometry_unchanged,
                           "plan_hash_ok": plan_hash_recomputed == plan_hashes[w],
                           "whitelist_ok": True}
        scorer_cells.append(cell_for_scorer)
        det_ok = (st_["detected"] is None) if fault == "clean" else (st_["detected"] == fault)
        repair_ok = post["pass"] or st_["abstained"]
        ledger[cid] = {
            "word": w, "fault": fault, "fault_params_revealed": st_["fault_meta"],
            "plan_canonical": plans[w], "plan_sha256": plan_hashes[w],
            "plan_sha256_recomputed_after": plan_hash_recomputed,
            "input_clean_pose_sha256": sha(clean_poses[w]),
            "faulted_pose_sha256": sha(st_["faulted_poses"]),
            "repaired_pose_sha256": "ABSTAIN — no clip" if st_["abstained"] else sha(st_["current_poses"]),
            "detector": {"detected_class": st_["detected"],
                         "freeze_span_detected": st_["pre_measures"]["freeze_span"],
                         "localisation_overlap": round(overlap, 3)},
            "diagnosis": st_["detected"], "repair_rounds": st_["rounds"],
            "rounds_used": rounds_used, "abstained": st_["abstained"],
            "abstain_reason": st_["abstain_reason"],
            "repair_inputs_whitelist": ["word", "plan+hash", "diagnosis", "measures",
                                        "faulted pose track", "neutral pose from plan"],
            "repair_blacklist_attestation": "repair.py imports math/copy only, opens no files; no clean clip/params, injection record, or shuffle seed passed",
            "pre_measures": st_["pre_measures"], "post_measures": post["measures"],
            "post_pass": post["pass"],
            "geometry": {"blender_hashes": sorted(blender_geo),
                         "vertex_count": clean["vertex_count"], "face_count": clean["face_count"],
                         "vrm_sha256_pre": vrm_sha_pre, "vrm_sha256_post": vrm_sha_post,
                         "vrm_geometry_hash_pre": vrm_geo_pre, "vrm_geometry_hash_post": vrm_geo_post,
                         "sketch_file_sha256_pre": sketch_sha_pre, "sketch_file_sha256_post": sketch_sha_post,
                         "morph_max_abs": st_["morph_max"], "audit_bone_max_dev": st_["audit_dev"]},
            "solar_cells": {
                "C1_detection": {"state": "charged" if det_ok else "drained",
                                 "evidence": f"detected={st_['detected']} injected={fault}"},
                "C2_diagnosis": {"state": "charged" if det_ok else "drained",
                                 "evidence": f"diagnosis={st_['detected']}"},
                "C3_repair": {"state": "charged" if repair_ok else "drained",
                              "evidence": f"post_pass={post['pass']} abstained={st_['abstained']}"},
                "C4_non_damage": {"state": "charged" if geometry_unchanged else "vetoed",
                                  "evidence": "geometry hashes identical" if geometry_unchanged else "geometry changed"},
                "C5_ledger": {"state": "charged", "evidence": "ledger fields complete, real plan hash, sessions recorded (not distinct: D5)"}},
            "builder_session": BUILDER_SESSION, "verifier_session": VERIFIER_SESSION,
            "scorer_version": scorer.VERSION, "scorer_sha256": scorer_sha,
            "timestamp": round(time.time(), 3)}
    for w in abstain_words:
        scorer_cells.append({"word": w, "fault": "abstain-word", "detected_class": None,
                             "localisation_ok": True, "post_pass": None, "abstained": True,
                             "rounds": 0, "geometry_unchanged": geometry_unchanged,
                             "plan_hash_ok": True, "whitelist_ok": True})
        ledger[f"abstain_{w}"].update({
            "solar_cells": {k: {"state": "charged", "evidence": "derived abstain, no clip, geometry untouched"}
                            for k in ("C1_detection", "C2_diagnosis", "C3_repair", "C4_non_damage", "C5_ledger")},
            "builder_session": BUILDER_SESSION, "verifier_session": VERIFIER_SESSION,
            "scorer_version": scorer.VERSION, "scorer_sha256": scorer_sha})

    event("scoring_once", "-", mode)
    scored = scorer.score(scorer_cells, independence_shown=False, plan_is_standin=True)
    for pc in scored["per_cell"]:
        cid = f"abstain_{pc['word']}" if pc["fault"] == "abstain-word" else f"{pc['word']}_{pc['fault']}"
        ledger[cid]["verdict"] = pc

    results = {
        "mode": mode, "verdict": scored["verdict"],
        "claim_cap": "generic Neve CC0, not her; likeness UNKNOWN; owner eye UNJUDGED; not acting; solar 1/5 UNKNOWN unchanged",
        "protocol_sha256": protocol_sha, "scorer": scored,
        "scorer_fixtures": fixtures, "scorer_sha256": scorer_sha,
        "builder_session": BUILDER_SESSION, "verifier_session": VERIFIER_SESSION,
        "vrm_path": VRM, "vrm_sha256_pre": vrm_sha_pre, "vrm_sha256_post": vrm_sha_post,
        "blend_path": BLEND, "blend_sha256_at_start": blend_sha,
        "geometry_unchanged": geometry_unchanged,
        "blender_geometry_hashes": sorted(blender_geo),
        "vertex_count": clean["vertex_count"], "face_count": clean["face_count"],
        "neutral_hand_z_measured_m": neutral_hand_z_measured,
        "plan_sha256": plan_hashes,
        "per_cell": {f"{c['word']}_{c['fault']}": {"detected": c["detected_class"],
                                                  "post_pass": c["post_pass"],
                                                  "abstained": c["abstained"],
                                                  "rounds": c["rounds"]}
                     for c in scorer_cells},
        "deviations": [
            "D5: builder/verifier sessions not distinct (verifier session id unknown); fault params/seeds builder-chosen, not verifier-withheld",
            "plan is labelled stand-in (no Step5 artifact bytes); caps PARTIAL per protocol 0.2",
            "novel abstain words builder-chosen (registry rule tested, not verifier-sealed)",
            "walk skate = residual vs declared stance travel under in-place root-stationary plan (protocol planted-stationary wording adapted; recorded in plan)",
            "shuffled repair abstains per protocol 4.2 (order underdetermined); no reorder attempted",
            "geometry hash measured per Blender batch (clean/faulted/repair), not re-measured per cell; track repair has no geometry access",
            "left-sketch attestation uses examples/design_sketch/settei_sketch.webp sha; permanent-left file identity not named in protocol",
        ]}
    json.dump(results, open(os.path.join(outdir, "results.json"), "w"), indent=1)
    json.dump(ledger, open(os.path.join(outdir, "ledger.json"), "w"), indent=1)
    json.dump(EVENTS, open(os.path.join(outdir, "event_log.json"), "w"), indent=1)
    media = {}
    for word, fault in (("hello", "freeze"), ("walk", "foot-skate"), ("bow", "shallow")):
        cid = f"{word}_{fault}"
        media[word] = {"clip_id": cid, "fault": fault,
                       "before_pose_frames": cells[cid]["faulted_poses"],
                       "after_pose_frames": cells[cid]["current_poses"],
                       "verdict": ledger[cid]["verdict"]}
    json.dump(media, open(os.path.join(outdir, "media_state.json"), "w"))
    print(json.dumps({"mode": mode, "verdict": scored["verdict"],
                      "cells": f"{scored['cells_pass']}/{scored['cells_total']}",
                      "failed": scored["failed_cells"],
                      "clean_false_alarms": scored["clean_false_alarms"],
                      "geometry_unchanged": geometry_unchanged,
                      "neutral_hand_z": neutral_hand_z_measured}, indent=1))
    for cid in sorted(cells):
        st_ = cells[cid]
        print(cid, "detected=", st_["detected"], "post_pass=", verdicts[cid]["pass"],
              "abstained=", st_["abstained"],
              "amp_ratio_pre=", st_["pre_measures"]["amp_ratio_vs_plan"],
              "amp_ratio_post=", verdicts[cid]["measures"]["amp_ratio_vs_plan"],
              "jump_mean_pre=", st_["pre_measures"]["jump_mean_m"],
              "freeze_run_pre=", st_["pre_measures"]["freeze_run_frames"])


if __name__ == "__main__":
    main()

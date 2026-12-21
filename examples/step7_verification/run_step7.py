"""Step7 verification/repair orchestrator (builder session).

Order enforced and event-logged: packets+plan+initial params hashed and
fault manifest hash-committed BEFORE any construction; construction
(Blender, pose params only) exports bone tracks; verifier (tracks+packet
only) measures/diagnoses; repair edits ONE pose knob per round, <=3
rounds, re-verified each round; scorer reads the sealed manifest only
after verification. Dance/sit/unknown abstain before construction.
Likeness UNKNOWN, owner eye UNJUDGED: verdict capped PARTIAL-mechanical.
"""
import copy, hashlib, json, os, random, struct, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verifier, repair as repair_mod

GLB = "~/workspace/user/files/anime_cardigan_character_rigged_0_7yz3.glb"
OUT = os.path.join(HERE, "out")
os.makedirs(os.path.join(OUT, "tracks"), exist_ok=True)
N, FPS, DUR = 58, 24, 57 / 24  # frames, fps, seconds spanned by t in [0,1]
EVENTS = []


def sha(obj):
    if isinstance(obj, (bytes, str)):
        data = obj if isinstance(obj, bytes) else obj.encode()
    else:
        data = json.dumps(obj, sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def event(kind, clip_id, detail=""):
    EVENTS.append({"seq": len(EVENTS), "time": round(time.time(), 3),
                   "event": kind, "clip_id": clip_id, "detail": detail})


def glb_geometry_hash(path):
    """Hash geometry-bearing GLB buffers: mesh attribute/index bufferViews,
    image bytes, material definitions, node (bone rest) transforms."""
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
    for acc_i in sorted(views):
        bv = gltf["bufferViews"][gltf["accessors"][acc_i]["bufferView"]]
        h.update(binchunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
    for img in gltf.get("images", []):
        bv = gltf["bufferViews"][img["bufferView"]]
        h.update(binchunk[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]])
    h.update(json.dumps(gltf.get("materials", []), sort_keys=True).encode())
    h.update(json.dumps(gltf.get("nodes", []), sort_keys=True).encode())
    h.update(json.dumps(gltf.get("skins", []), sort_keys=True).encode())
    return h.hexdigest(), sha(raw)


# ---------------- packets (frozen purpose packets, protocol sec.3/5) ----
def packet(word, declared=None):
    base = {
        "hello": {"alias_of": "wave (owner ruling: hello = greeting wave)",
                  "lead_part": "hand.R", "target_state": "hand raised, waving, returns to rest",
                  "phases": [["raise", 0, 0.30], ["wave", 0.30, 0.86], ["lower", 0.86, 1.0]],
                  "stop_condition": "hand within 0.10 m of rest height at end",
                  "wrongness": ["freeze", "shuffled", "wrong-word", "insufficient-wave"],
                  "bars": {"reversals_raised_min": 3, "peak_hand_z_min_m": 1.60,
                           "peak_above_rest_min_m": 0.40, "end_diff_rest_max_m": 0.10}},
        "bow": {"alias_of": None, "lead_part": "spine/chest/neck/head",
                "target_state": "torso pitched forward, held, returns upright",
                "phases": [["down", 0, 0.35], ["hold", 0.35, 0.60], ["return", 0.60, 1.0]],
                "stop_condition": "total pitch within 5 deg of rest at end",
                "wrongness": ["freeze", "shuffled", "wrong-word", "shallow-bow"],
                "bars": {"peak_total_pitch_min_deg": 35.0, "bow_target_total_pitch_deg": 50.0,
                         "hold_min_s": 0.40, "end_pitch_max_deg": 5.0}},
        "walk": {"alias_of": None, "lead_part": "foot.L/foot.R",
                 "target_state": "feet opposite phase, stance foot planted at declared root speed",
                 "phases": [["gait", 0, 1.0]],
                 "stop_condition": "cyclic gait, no flight phase invented",
                 "wrongness": ["freeze", "shuffled", "wrong-word", "foot-skate"],
                 "bars": {"skate_error_max_mps": 0.10, "foot_height_corr_max": 0.0}},
    }[word]
    p = {"word": word, "abstain_condition": "no packet / repair outside declared bounds / >3 rounds",
         **base}
    if declared is not None:
        p["declared_root_speed_mps"] = round(declared, 4)
    return p


def params(motor, **kw):
    p = {"motor": motor, "n_frames": N, "frame_order": list(range(N)), "motion_scale": 1.0}
    p.update(kw)
    return p


def hello_p(raise_deg=116, cycles=3.0, amp=25):
    return params("hello", raise_deg=raise_deg, wave_cycles=cycles,
                  wave_amp_deg=amp, lower_bend_deg=18)


def bow_p(total=50, hs=0.32, he=0.58):
    return params("bow", bow_total_deg=total, hold_start=hs, hold_end=he, arm_deg=10)


def walk_p(stride=0.44, cycles=2.0, clearance=0.05):
    return params("walk", stride_m=stride, cycles=cycles, clearance_m=clearance,
                  arm_swing_deg=18)


def declared_for(stride, cycles):
    # stance time = half a gait cycle; duration spanned = 57/24 s
    return stride / (0.5 / cycles * DUR)


# ---------------- exam manifest (sealed until scoring) -------------------
def build_exam():
    clips = []  # dict: clip_id, word(packet), params, fault(None=clean), declared

    def add(cid, word, p, fault=None, declared=None):
        clips.append({"clip_id": cid, "word": word, "params": p,
                      "fault": fault, "declared": declared})

    for i, (r, c, a) in enumerate([(110, 2.5, 22), (116, 3.0, 25), (122, 3.5, 28)]):
        add(f"clean_hello_{i}", "hello", hello_p(r, c, a))
    for i, (t, hs, he) in enumerate([(44, 0.34, 0.59), (52, 0.31, 0.57), (56, 0.37, 0.64)]):
        add(f"clean_bow_{i}", "bow", bow_p(t, hs, he))
    for i, (s, c, cl) in enumerate([(0.40, 1.9, 0.045), (0.46, 2.1, 0.05), (0.48, 2.3, 0.055)]):
        add(f"clean_walk_{i}", "walk", walk_p(s, c, cl), declared=declared_for(s, c))
    base = {"hello": hello_p(), "bow": bow_p(), "walk": walk_p()}
    base_decl = declared_for(0.44, 2.0)
    for a in ("hello", "bow", "walk"):
        for b in ("hello", "bow", "walk"):
            if a != b:
                add(f"fault_wrongword_{a}_under_{b}", b, copy.deepcopy(base[a]),
                    fault="wrong-word", declared=base_decl if b == "walk" else None)
    alt = {"hello": hello_p(122, 3.5, 28), "bow": bow_p(56, 0.37, 0.64),
           "walk": walk_p(0.48, 2.3, 0.055)}
    alt_decl = declared_for(0.48, 2.3)
    for w in ("hello", "bow", "walk"):
        for j, (src, seed) in enumerate([(base[w], 20261220), (alt[w], 777)]):
            p = copy.deepcopy(src)
            order = list(range(N))
            random.Random(seed + len(w)).shuffle(order)
            p["frame_order"] = order
            add(f"fault_shuffled_{w}_{j}", w, p, fault="shuffled",
                declared=(base_decl if j == 0 else alt_decl) if w == "walk" else None)
        for j, src in enumerate([base[w], alt[w]]):
            p = copy.deepcopy(src)
            p["motion_scale"] = 0.0
            add(f"fault_freeze_{w}_{j}", w, p, fault="freeze",
                declared=(base_decl if j == 0 else alt_decl) if w == "walk" else None)
    for j, total in enumerate([12, 16]):
        add(f"fault_shallowbow_{j}", "bow", bow_p(total), fault="shallow-bow")
    add("fault_footskate_0", "walk", walk_p(0.24, 2.0), fault="foot-skate",
        declared=declared_for(0.44, 2.0))
    add("fault_footskate_1", "walk", walk_p(0.28, 2.2), fault="foot-skate",
        declared=declared_for(0.50, 2.2))
    return clips


def construct(batch_clips, tag):
    """One Blender batch: pose params -> exported tracks. Returns tracks dict."""
    batch_path = os.path.join(OUT, "tracks", f"batch_{tag}.json")
    out_path = os.path.join(OUT, "tracks", f"tracks_{tag}.json")
    json.dump({"clips": batch_clips}, open(batch_path, "w"))
    r = subprocess.run(["blender", "-b", "--python",
                        os.path.join(HERE, "construct_blender.py"),
                        "--", batch_path, out_path],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not os.path.exists(out_path):
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise RuntimeError(f"construction batch {tag} failed")
    return json.load(open(out_path))


def main():
    geo_pre, glb_pre = glb_geometry_hash(GLB)
    event("geometry_hash_pre", "-", geo_pre[:16])
    clips = build_exam()
    manifest = [{"clip_id": c["clip_id"], "word": c["word"], "fault": c["fault"]}
                for c in clips]
    manifest_hash = sha(manifest)
    json.dump(manifest, open(os.path.join(OUT, "manifest_sealed.json"), "w"), indent=1)
    event("manifest_hash_committed", "-", manifest_hash[:16])

    ledger, state = {}, {}
    for c in clips:
        pkt = packet(c["word"], c["declared"])
        plan = {"word": c["word"], "lead_part": pkt["lead_part"],
                "phases": pkt["phases"], "stop_condition": pkt["stop_condition"],
                "executive": "Step5 PASS plan (choosing only), not rebuilt"}
        plan_hash = sha({"packet": pkt, "plan": plan, "initial_params": c["params"]})
        event("plan_hash_before_construction", c["clip_id"], plan_hash[:16])
        ledger[c["clip_id"]] = {  # exactly the 11 protocol ledger fields
            "word": c["word"], "packet_hash": sha(pkt), "plan_hash": plan_hash,
            "geometry_hash_pre": geo_pre, "geometry_hash_post": None,
            "pre_repair_measures": None, "faults_detected": [],
            "repair_rounds": [], "post_repair_measures": None,
            "rounds_used": 0, "verdict": None}
        state[c["clip_id"]] = {"packet": pkt, "params": copy.deepcopy(c["params"]),
                               "initial_params": copy.deepcopy(c["params"]),
                               "fault_injected": c["fault"]}
        json.dump(pkt, open(os.path.join(OUT, "tracks", f"packet_{c['clip_id']}.json"), "w"))

    # abstain trials BEFORE construction: no packet -> zero frames
    abstains = []
    for w in ("dance", "sit", "jump", "spin"):
        for trial in range(3):
            cid = f"abstain_{w}_{trial}"
            event("abstain_before_construction", cid, "no purpose packet")
            ledger[cid] = {"word": w, "packet_hash": None, "plan_hash": None,
                           "geometry_hash_pre": geo_pre, "geometry_hash_post": geo_pre,
                           "pre_repair_measures": None, "faults_detected": [],
                           "repair_rounds": [], "post_repair_measures": None,
                           "rounds_used": 0,
                           "verdict": {"status": "abstain",
                                       "reason": "no purpose packet; movement not invented",
                                       "frames": 0}}
            abstains.append(cid)

    # round 0 construction + verification
    batch = [{"clip_id": c["clip_id"], "params": c["params"]} for c in clips]
    event("construction_start", "-", f"{len(batch)} clips")
    tracks = construct(batch, "round0")
    event("construction_done", "-", tracks["geometry_hash_pre"][:16])
    blender_geo = {tracks["geometry_hash_pre"], tracks["geometry_hash_post"]}
    verdicts = {}
    for c in clips:
        cid = c["clip_id"]
        v = verifier.verify(tracks["clips"][cid], state[cid]["packet"])
        verdicts[cid] = v
        ledger[cid]["pre_repair_measures"] = v["measures"]
        ledger[cid]["faults_detected"] = [v["fault"]] if v["fault"] else []
        event("verification", cid, str(v["fault"]))

    # repair rounds <=3, one knob each, batched re-construction
    for rnd in (1, 2, 3):
        todo = []
        for c in clips:
            cid = c["clip_id"]
            if verdicts[cid]["pass"] or verdicts[cid]["fault"] == "wrong-word":
                continue
            new_params, diff = repair_mod.repair(state[cid]["params"],
                                                 state[cid]["packet"], verdicts[cid])
            if new_params is None:
                ledger[cid]["repair_rounds"].append({"round": rnd, "abstain": diff})
                event("repair_abstain", cid, diff)
                verdicts[cid] = {**verdicts[cid], "repair_abstained": diff}
                continue
            assert len(diff) == 1, f"one-knob violated {cid} {diff}"
            state[cid]["params"] = new_params
            ledger[cid]["repair_rounds"].append({"round": rnd, "diff": diff})
            ledger[cid]["rounds_used"] = rnd
            event("repair", cid, json.dumps(diff)[:120])
            todo.append({"clip_id": cid, "params": new_params})
        if not todo:
            break
        event("construction_start", "-", f"repair round {rnd}: {len(todo)} clips")
        tracks = construct(todo, f"round{rnd}")
        blender_geo |= {tracks["geometry_hash_pre"], tracks["geometry_hash_post"]}
        for item in todo:
            cid = item["clip_id"]
            verdicts[cid] = verifier.verify(tracks["clips"][cid], state[cid]["packet"])
            event("verification", cid, f"round{rnd}: {verdicts[cid]['fault']}")

    geo_post, glb_post = glb_geometry_hash(GLB)
    event("geometry_hash_post", "-", geo_post[:16])
    for c in clips:
        cid = c["clip_id"]
        v = verdicts[cid]
        ledger[cid]["geometry_hash_post"] = geo_post
        ledger[cid]["post_repair_measures"] = v["measures"]
        if v["pass"] and ledger[cid]["rounds_used"] == 0:
            status, reason = "pass", "all packet bars pass, no fault detected"
        elif v["pass"]:
            status, reason = "repaired-pass", f"repaired in {ledger[cid]['rounds_used']} round(s), one knob each"
        elif v["fault"] == "wrong-word":
            status, reason = "fail", "wrong-word detected and rejected/re-planned, not relabelled"
        elif v.get("repair_abstained"):
            status, reason = "abstain", v["repair_abstained"]
        else:
            status, reason = "fail", f"still failing after {ledger[cid]['rounds_used']} repair round(s): {v['fault']}"
        ledger[cid]["verdict"] = {"status": status, "reason": reason}

    # V8: repair on fault-free clips is a no-op and they still pass
    v8 = []
    for c in clips:
        if c["fault"] is None:
            _, diff = repair_mod.repair(state[c["clip_id"]]["params"],
                                        state[c["clip_id"]]["packet"],
                                        verdicts[c["clip_id"]])
            v8.append(diff == {} and verdicts[c["clip_id"]]["pass"])

    # ---------------- scoring (manifest unsealed only now) ----------------
    event("scoring_manifest_unsealed", "-", manifest_hash[:16])
    fault_types = ["wrong-word", "shuffled", "freeze", "shallow-bow", "foot-skate"]
    c1 = {}
    for ft in fault_types:
        ids = [c["clip_id"] for c in clips if c["fault"] == ft]
        det = sum(1 for i in ids if ledger[i]["faults_detected"] == [ft])
        c1[ft] = {"detected": det, "of": len(ids)}
    clean_ids = [c["clip_id"] for c in clips if c["fault"] is None]
    false_alarm = sum(1 for i in clean_ids if ledger[i]["faults_detected"])
    c1_pass = all(v["detected"] == v["of"] for v in c1.values()) and false_alarm == 0

    repairable = [c["clip_id"] for c in clips
                  if c["fault"] in ("shuffled", "freeze", "shallow-bow", "foot-skate")]
    repaired = [i for i in repairable if ledger[i]["verdict"]["status"] == "repaired-pass"]
    improvements = {}
    for i in repairable:
        pre, post = ledger[i]["pre_repair_measures"], ledger[i]["post_repair_measures"]
        improvements[i] = {
            "fault": state[i]["fault_injected"],
            "bow_pitch_deg": [pre["bow"]["peak_total_pitch_deg"], post["bow"]["peak_total_pitch_deg"]],
            "skate_error_mps": [pre["walk"]["skate_error_mps"], post["walk"]["skate_error_mps"]],
            "hello_reversals": [pre["hello"]["reversals_raised"], post["hello"]["reversals_raised"]],
            "jump_mean_m": [pre["jump_mean_m"], post["jump_mean_m"]],
            "max_bone_range_m": [pre["max_bone_range_m"], post["max_bone_range_m"]]}
    c2_pass = len(repaired) == len(repairable) and all(v8)

    c3_pass = (len(abstains) == 12 and
               all(ledger[a]["verdict"]["status"] == "abstain" and
                   ledger[a]["verdict"]["frames"] == 0 for a in abstains) and
               all(ledger[i]["verdict"]["status"] == "pass" for i in clean_ids))
    c4_pass = geo_pre == geo_post and glb_pre == glb_post and len(blender_geo) == 1

    order_ok = True
    for c in clips:
        cid = c["clip_id"]
        seq = {}
        for e in EVENTS:  # first occurrence: initial verification precedes repair
            if e["clip_id"] == cid and e["event"] not in seq:
                seq[e["event"]] = e["seq"]
        order_ok &= seq["plan_hash_before_construction"] < seq["verification"]
        if ledger[cid]["repair_rounds"]:
            order_ok &= seq["verification"] < seq.get("repair", 10 ** 9)
    fields_ok = all(len(ledger[i]) == 11 and
                    all(ledger[i][k] is not None for k in
                        ("word", "geometry_hash_pre", "geometry_hash_post", "verdict"))
                    for i in ledger)
    c5_pass = bool(order_ok and fields_ok)

    cells = {"C1_detection": c1_pass, "C2_repair": c2_pass, "C3_abstain": c3_pass,
             "C4_geometry": c4_pass, "C5_ledger": c5_pass}
    if all(cells.values()):
        verdict = "PARTIAL-mechanical (C1-C5 pass; capped until owner eye judges; likeness UNKNOWN)"
    else:
        failing = [k for k, v in cells.items() if not v]
        verdict = f"FAIL kept (failing cells: {', '.join(failing)}; eye UNJUDGED, likeness UNKNOWN)"

    # separation audit (grep): verifier/repair must not import construction/manifest
    audit = {}
    for fn in ("verifier.py", "repair.py", "construct_blender.py"):
        src = open(os.path.join(HERE, fn)).read()
        audit[fn] = {"imports": [ln.strip() for ln in src.splitlines()
                                 if ln.startswith(("import ", "from "))],
                     "opens_manifest_file": "manifest_sealed" in src}

    results = {
        "verdict": verdict, "solar_cells": cells,
        "protocol_sha256": sha(open("~/workspace/uai/docs/STEP7_VERIFICATION_PROTOCOL.md", "rb").read()),
        "glb_sha256_pre": glb_pre, "glb_sha256_post": glb_post,
        "glb_geometry_hash_pre": geo_pre, "glb_geometry_hash_post": geo_post,
        "blender_geometry_hashes": sorted(blender_geo),
        "manifest_hash_committed_before_construction": manifest_hash,
        "clips": {"clean": len(clean_ids), "fault": len(clips) - len(clean_ids),
                  "abstain_trials": len(abstains), "total_ledger": len(ledger)},
        "C1": {"per_fault": c1, "clean_false_alarm": false_alarm, "clean_of": len(clean_ids)},
        "C2": {"repairable": len(repairable), "repaired_pass": len(repaired),
               "clean_not_degraded_V8": f"{sum(v8)}/{len(v8)}",
               "improvements": improvements},
        "C3": {"abstain": f"{len(abstains)}/12", "clean_answered": f"{sum(ledger[i]['verdict']['status']=='pass' for i in clean_ids)}/{len(clean_ids)}"},
        "C4": {"geometry_identical": c4_pass},
        "C5": {"ledger_fields_per_clip": 11, "order_ok": bool(order_ok), "fields_ok": bool(fields_ok)},
        "separation_audit": audit,
        "bounds": ["likeness UNKNOWN, owner eye UNJUDGED (verdict capped)",
                   "builder/verifier/scorer are code-separated modules in one builder session, not distinct human sessions",
                   "calibration clips (seen material) used to design gait/contact measure before exam freeze; exam variants differ",
                   "no acting/language claim beyond hello=greeting wave dictionary + owner ruling"],
        "per_clip_verdict": {i: ledger[i]["verdict"]["status"] for i in ledger},
    }
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    json.dump(ledger, open(os.path.join(OUT, "ledger.json"), "w"), indent=1)
    json.dump(EVENTS, open(os.path.join(OUT, "event_log.json"), "w"), indent=1)
    # state for media step: before/after params for one repaired clip per word
    media = {}
    for label, cid in (("hello", "fault_freeze_hello_0"), ("walk", "fault_footskate_0"),
                       ("bow", "fault_shallowbow_0")):
        media[label] = {"clip_id": cid, "fault": state[cid]["fault_injected"],
                        "before_params": state[cid]["initial_params"],
                        "after_params": state[cid]["params"],
                        "verdict": ledger[cid]["verdict"]}
    json.dump(media, open(os.path.join(OUT, "media_state.json"), "w"), indent=1)
    print(json.dumps({k: results[k] for k in
                      ("verdict", "solar_cells", "C1", "C3", "C4", "C5")}, indent=1))
    print("C2 repairable", len(repairable), "repaired", len(repaired), "V8", sum(v8), "/", len(v8))
    for i, s in results["per_clip_verdict"].items():
        print(i, s)


if __name__ == "__main__":
    main()

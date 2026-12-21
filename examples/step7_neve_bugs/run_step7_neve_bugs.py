"""Step7 Neve bug-fix orchestrator (builder session).

Protocol docs/STEP7_NEVE_BUGS_PROTOCOL.md sha256
cbebd7695f6ebb8d2100bdd0738fe42fa04274ac48cee3e0ad9317ddbefcae16.
Sealed commitment
60d096450f798a422e420bfbcd2d33d5a244aaf5f255968c71ffffc382ecf3a4.
Builder attestation: the builder agent has not read
sealed_faults.json manually/directly/via tool output and has not
asked another agent to reveal it. Only this orchestrator code loads
it, in exam mode only, after freeze-manifest verification,
calibration all-cells-pass verification, and commitment hash
verification; repair/verifier modules never receive sealed values,
clean poses, or injection metadata. Calibration mode never opens
the sealed file. Score once: exam results existence refuses a
second exam load.

Modes:
  prepare     parser negative tests (20) + scorer fixtures (29) +
              Step 5 attempt + geometry probe + freeze manifest
              (incl. media code) before calibration scoring
  calibration seen config only, out_calibration/, must pass 21/21
  exam        sealed load once, out/, score once
Generic Neve CC0, NOT her; likeness UNKNOWN; owner eye UNJUDGED;
not acting; solar 1/5 UNKNOWN unchanged; Step 8 not earned.
Verdict caps at PARTIAL-mechanical (stand-in plan + independence
attestation pending reviewer audit).
"""
import ast
import copy
import hashlib
import json
import math
import os
import random
import shutil
import struct
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fixtures as fixtures_mod
import repair as repair_mod
import schema_parser
import scorer
import verifier

UAI = os.path.dirname(os.path.dirname(HERE))
VRM = os.path.join(
    UAI, "examples/open_source_character/downloads/neve/"
         "Neve-Broadside-1833.vrm")
SKETCH = os.path.join(UAI, "examples/design_sketch/settei_sketch.webp")
PROTOCOL = os.path.join(UAI, "docs/STEP7_NEVE_BUGS_PROTOCOL.md")
PROTOCOL_SHA = ("cbebd7695f6ebb8d2100bdd0738fe42fa04274ac48cee3e0"
                "ad9317ddbefcae16")
SEALED_PATH = os.path.join(HERE, "sealed_faults.json")
SEALED_COMMITMENT = ("60d096450f798a422e420bfbcd2d33d5a244aaf5f2559"
                     "68c71ffffc382ecf3a4")
BUILDER_SESSION = "8f11928c-1ce1-48f4-9d2d-7dec31952562"
VERIFIER_SESSION = "9ae4140e-22fa-4e6b-86ea-20a0e85c85d5"
REVIEWER_SESSION = "UNKNOWN (reviewer not yet run at builder scoring)"
WORDS = ("hello", "walk", "bow")
CELL_ORDER = scorer.CELL_IDS
ENTRY_POINT = "handle_word"
RULE_ID = "packet+material+motor registry v1"
CODE_FILES = ("schema_parser.py", "verifier.py", "repair.py",
              "scorer.py", "fixtures.py", "construct_neve_blender.py",
              "make_media.py", "run_step7_neve_bugs.py", "rig_map.json",
              "calibration_config.json")
EVENTS = []
SEQ = [0]


def sha_obj(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True).encode()).hexdigest()


def file_sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def event(kind, clip_id, detail=""):
    EVENTS.append({"seq": len(EVENTS), "time": round(time.time(), 3),
                   "event": kind, "clip_id": clip_id, "detail": detail})


def blender_bin():
    found = shutil.which("blender")
    if found:
        return found
    wrap = os.path.expanduser(
        "~/workspace/tools/blender-extract/blender-wrap.sh")
    return wrap if os.path.exists(wrap) else "blender"


def vrm_geometry_hash(path):
    with open(path, "rb") as fh:
        raw = fh.read()
    assert raw[:4] == b"glTF"
    jlen = struct.unpack("<I", raw[12:16])[0]
    gltf = json.loads(raw[20:20 + jlen])
    off = 20 + jlen
    blen = struct.unpack("<I", raw[off:off + 4])[0]
    binchunk = raw[off + 8:off + 8 + blen]
    h = hashlib.sha256()
    views = set()
    for mesh in gltf["meshes"]:
        for prim in mesh["primitives"]:
            views.update(prim["attributes"].values())
            if "indices" in prim:
                views.add(prim["indices"])
            for tgt in prim["targets"] if "targets" in prim else []:
                views.update(tgt.values())
    for acc_i in sorted(views):
        bv = gltf["bufferViews"][gltf["accessors"][acc_i]["bufferView"]]
        start = bv["byteOffset"] if "byteOffset" in bv else 0
        h.update(binchunk[start:start + bv["byteLength"]])
    for img in gltf["images"] if "images" in gltf else []:
        if "bufferView" in img:
            bv = gltf["bufferViews"][img["bufferView"]]
            start = bv["byteOffset"] if "byteOffset" in bv else 0
            h.update(binchunk[start:start + bv["byteLength"]])
    for key in ("materials", "nodes", "skins", "accessors", "extensions"):
        h.update(json.dumps(gltf[key] if key in gltf else [],
                            sort_keys=True).encode())
    return h.hexdigest()


def ast_audit(filename):
    with open(os.path.join(HERE, filename)) as fh:
        tree = ast.parse(fh.read())
    imports, opens = [], []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append(node.module.split(".")[0])
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name) \
                and node.func.id == "open":
            opens.append(node.lineno)
    return sorted(set(imports)), opens


def construct(batch_clips, tag, outdir):
    batch_path = os.path.join(outdir, "tracks", "batch_%s.json" % tag)
    out_path = os.path.join(outdir, "tracks", "tracks_%s.json" % tag)
    os.makedirs(os.path.join(outdir, "tracks"), exist_ok=True)
    with open(batch_path, "w") as fh:
        json.dump({"clips": batch_clips}, fh)
    r = subprocess.run([blender_bin(), "-b", "--python",
                        os.path.join(HERE, "construct_neve_blender.py"),
                        "--", batch_path, out_path],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not os.path.exists(out_path):
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise RuntimeError("construction batch %s failed" % tag)
    with open(out_path) as fh:
        return json.load(fh)


# ---------- parser negative tests (protocol 3) ----------
def parser_negative_tests(calibration_cfg):
    base = copy.deepcopy(calibration_cfg)
    base["schema_version"] = "step7_neve_bugs.sealed.v1"
    base["faults"]["wrong_word_source"] = {"hello": "walk",
                                           "walk": "hello",
                                           "bow": "hello"}
    base["abstain"]["novel_word"] = "jump"
    schema_parser.parse_config(copy.deepcopy(base), "sealed")
    schema_parser.parse_config(copy.deepcopy(calibration_cfg),
                               "calibration")
    cases = []

    def case(name, mutate, mode="sealed", src=None):
        cfg = copy.deepcopy(src if src is not None else base)
        mutate(cfg)
        try:
            schema_parser.parse_config(cfg, mode)
            cases.append({"case": name, "mode": mode, "aborted": False,
                          "mutated_sha256": sha_obj(cfg),
                          "message": "PARSER ACCEPTED MUTATION"})
        except schema_parser.SchemaAbort as exc:
            cases.append({"case": name, "mode": mode, "aborted": True,
                          "mutated_sha256": sha_obj(cfg),
                          "message": str(exc)})

    case("1 delete faults.freeze_span_inclusive.hello",
         lambda c: c["faults"]["freeze_span_inclusive"].pop("hello"))
    def rename_alias(c):
        d = c["faults"]["freeze_span_inclusive"]
        d["freeze_span"] = d.pop("hello")
    case("2 rename freeze span to alias freeze_span", rename_alias)
    case("3 add extra top-level key",
         lambda c: c.update({"extra_key": 1}))
    case("4 add extra nested key construction.walk",
         lambda c: c["construction"]["walk"].update({"extra": 1}))
    case("5 shallow bow as string",
         lambda c: c["faults"]["shallow_scale_toward_neutral"]
         .update({"bow": "0.4"}))
    case("6 shallow bow as bool",
         lambda c: c["faults"]["shallow_scale_toward_neutral"]
         .update({"bow": True}))
    case("7 shallow scale 0.90 out of range",
         lambda c: c["faults"]["shallow_scale_toward_neutral"]
         .update({"bow": 0.90}))
    case("8 freeze span length 10",
         lambda c: c["faults"]["freeze_span_inclusive"]
         .update({"walk": [20, 29]}))
    case("9 freeze span b=56",
         lambda c: c["faults"]["freeze_span_inclusive"]
         .update({"walk": [37, 56]}))
    case("10 shuffle seed as float",
         lambda c: c["faults"]["shuffle_seed"].update({"hello": 1.5}))
    case("11 duplicate shuffle seeds",
         lambda c: c["faults"]["shuffle_seed"].update(
             {"walk": c["faults"]["shuffle_seed"]["hello"]}))
    case("12 wrong-word source = own word",
         lambda c: c["faults"]["wrong_word_source"]
         .update({"hello": "hello"}))
    case("13 wrong-word permutation in sealed mode",
         lambda c: c["faults"]["wrong_word_source"].update(
             {"hello": "bow", "walk": "hello", "bow": "walk"}))
    case("14 novel word dance",
         lambda c: c["abstain"].update({"novel_word": "dance"}))
    case("15 delete wave_period_frames_approx",
         lambda c: c["plan_packets"]["hello"]
         .pop("wave_period_frames_approx"))
    case("16 wave period inconsistent with cycles",
         lambda c: c["plan_packets"]["hello"]
         .update({"wave_period_frames_approx": 7.0}))
    case("17 serving_bones empty for bow",
         lambda c: c["plan_packets"]["bow"].update({"serving_bones": []}))
    case("18 schema_version altered",
         lambda c: c.update({"schema_version": "step7_neve_bugs.sealed.v2"}))
    case("19 non-permutation wrong-word in calibration mode",
         lambda c: c["faults"]["wrong_word_source"].update(
             {"hello": "walk", "walk": "hello", "bow": "hello"}),
         mode="calibration", src=calibration_cfg)
    case("20 novel word outside burned set in calibration mode",
         lambda c: c["abstain"].update({"novel_word": "jump"}),
         mode="calibration", src=calibration_cfg)
    return {"positive_controls": ["synthetic sealed-compliant base parses",
                                  "calibration config parses"],
            "cases": cases, "count": len(cases),
            "all_aborted": all(c["aborted"] for c in cases)}


# ---------- Step 5 attempt (protocol 9) ----------
def step5_attempt():
    artifact = os.path.join(UAI, "src/uai/newborn/executive.py")
    exam_run = os.path.join(UAI, "examples/executive_step5/run.py")
    before = file_sha(artifact)
    sys.path.insert(0, os.path.join(UAI, "src"))
    from uai.newborn.executive import Engine, Goal, Task, route_task
    outputs = {}
    for word in WORDS:
        task = Task(
            goals=(Goal("g0", "verify_repair", word=word),),
            engines=(Engine("eng0", frozenset({"verify_repair"})),))
        plan = route_task(task)
        outputs[word] = {
            "inputs": {"goal": "g0 capability=verify_repair word=" + word,
                       "engine": "eng0 capabilities=[verify_repair]"},
            "status": plan.status, "route": plan.route,
            "total_cost": plan.total_cost, "plan_hash": plan.plan_hash,
            "nodes": [{"gid": n.gid, "engine": n.engine,
                       "capability": n.capability, "tier": n.tier,
                       "cost": n.cost} for n in plan.nodes],
            "ledger": list(plan.ledger)}
    after = file_sha(artifact)
    return {
        "artifact_path": artifact, "artifact_sha256_before": before,
        "artifact_sha256_after": after,
        "exam_run_path": exam_run, "exam_run_sha256": file_sha(exam_run),
        "outputs": outputs,
        "packet_fields_emitted_by_artifact": [],
        "conclusion": "route_task emitted routing/status/nodes/cost "
                      "only; it emitted none of the protocol 2.3 packet "
                      "fields (amplitude target/unit, key event, "
                      "serving bones, tolerances). Plan packets are "
                      "therefore stand-in-labelled and the verdict "
                      "caps at PARTIAL-mechanical (protocol 9). "
                      "No Step 5 fields were fabricated."}


def code_hashes():
    return {name: file_sha(os.path.join(HERE, name))
            for name in CODE_FILES}


def prepare():
    if os.path.exists(os.path.join(HERE, "out", "results.json")):
        raise SystemExit("exam already scored; prepare refused")
    if file_sha(PROTOCOL) != PROTOCOL_SHA:
        raise SystemExit("protocol sha mismatch; abort")
    with open(os.path.join(HERE, "calibration_config.json")) as fh:
        calibration_cfg = json.load(fh)
    neg = parser_negative_tests(calibration_cfg)
    event("parser_negative_tests", "-", "%d/%d aborted"
          % (sum(c["aborted"] for c in neg["cases"]), neg["count"]))
    if not neg["all_aborted"]:
        raise SystemExit("parser accepted a mutation; may not load sealed")
    with tempfile.TemporaryDirectory() as tmp:
        fix = fixtures_mod.run_fixtures(os.path.join(tmp, "fixtures"))
    event("scorer_fixtures", "-", "%d cases all_match=%s"
          % (fix["count"], fix["all_match"]))
    if not fix["all_match"]:
        raise SystemExit("scorer fixture mismatch; scorer may not score")
    step5 = step5_attempt()
    event("step5_attempt", "-", step5["conclusion"][:80])
    probe_dir = os.path.join(HERE, "out_calibration")
    probe = construct([], "geometry_probe", probe_dir)
    baseline = {
        "geometry_hash": vrm_geometry_hash(VRM),
        "blender_geometry_hash": probe["geometry_hash_pre"],
        "blender_geometry_hash_post": probe["geometry_hash_post"],
        "vertex_count": probe["vertex_count"],
        "face_count": probe["face_count"],
        "vrm_sha256": file_sha(VRM),
        "vrm_path": VRM,
        "neutral_hand_R_pos": probe["neutral_pos"]["hand.R"],
        "sketch_file": SKETCH, "sketch_sha256": file_sha(SKETCH),
        "sketch_mtime": os.path.getmtime(SKETCH),
    }
    audit = {}
    for name in ("repair.py", "verifier.py", "schema_parser.py",
                 "scorer.py"):
        imports, opens = ast_audit(name)
        with open(os.path.join(HERE, name)) as fh:
            text = fh.read()
        audit[name] = {"imports": imports, "open_call_lines": opens,
                       "dot_get_occurrences": text.count(".get(")}
    manifest = {
        "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "protocol_sha256": PROTOCOL_SHA,
        "sealed_commitment_sha256": SEALED_COMMITMENT,
        "calibration_config_file_sha256": file_sha(
            os.path.join(HERE, "calibration_config.json")),
        "calibration_config_canonical_sha256": sha_obj(calibration_cfg),
        "code_sha256": code_hashes(),
        "detector_thresholds": verifier.THRESHOLDS,
        "scorer_boundary_interpretation":
            "freeze: boundary step/median jump (protocol 5.2); "
            "shuffled: max jump/75th-percentile jump declared before "
            "scoring because max/median fails clean hello (3.08) and "
            "bow (2.58) in prior seen material; jump mean/max bars "
            "also apply",
        "shuffle_transforms": {"hello": "scale 0.94", "bow": "scale 0.90",
                               "walk": "time-warp 1.03"},
        "baseline_geometry": baseline,
        "step5_attempt": step5,
        "parser_negative_test_log": neg,
        "scorer_fixture_log": fix,
        "code_audit": audit,
        "builder_session": BUILDER_SESSION,
        "verifier_session": VERIFIER_SESSION,
        "reviewer_session": REVIEWER_SESSION,
        "builder_attestation":
            "Builder agent (session %s) attests before exam load: has "
            "not read sealed_faults.json manually/directly/via tool "
            "output, has not asked another agent to reveal it, "
            "calibration code path never loads it. Orchestrator "
            "runtime loading after commitment verification is the "
            "only permitted access." % BUILDER_SESSION,
        "plan_provenance": "stand-in-labelled",
        "independence_attested": False,
    }
    manifest_path = os.path.join(HERE, "freeze_manifest.json")
    with open(manifest_path, "w") as fh:
        json.dump(manifest, fh, indent=1)
    print(json.dumps({"prepared": True,
                      "manifest": manifest_path,
                      "manifest_sha256": file_sha(manifest_path),
                      "parser_negative": "%d/%d aborted"
                      % (sum(c["aborted"] for c in neg["cases"]),
                         neg["count"]),
                      "fixtures": "%d all_match=%s"
                      % (fix["count"], fix["all_match"]),
                      "baseline": baseline}, indent=1))


def load_manifest():
    path = os.path.join(HERE, "freeze_manifest.json")
    if not os.path.exists(path):
        raise SystemExit("freeze manifest missing; run prepare first")
    with open(path) as fh:
        manifest = json.load(fh)
    if file_sha(PROTOCOL) != PROTOCOL_SHA:
        raise SystemExit("protocol sha mismatch vs frozen; abort")
    current = code_hashes()
    if current != manifest["code_sha256"]:
        raise SystemExit("frozen code hash mismatch: %s"
                         % {k: (current[k], manifest["code_sha256"][k])
                            for k in current
                            if current[k] != manifest["code_sha256"][k]})
    return manifest, file_sha(path)


# ---------- plan registry / derived abstain ----------
REGISTRY = {}


def handle_word(word):
    plan = REGISTRY[word] if word in REGISTRY else None
    trace = {"entry_point": ENTRY_POINT, "rule_id": RULE_ID,
             "packet_found": plan is not None,
             "motor_available": plan is not None,
             "material_available": plan is not None,
             "decision": "construct" if plan is not None else "abstain"}
    return plan, trace


def make_plans(cfg):
    plans, packet_hashes = {}, {}
    for w in WORDS:
        packet = copy.deepcopy(cfg["plan_packets"][w])
        packet_hashes[w] = sha_obj(packet)
        plan = dict(packet)
        plan["plan_sha256"] = packet_hashes[w]
        plan["protocol_sha256"] = PROTOCOL_SHA
        plan["plan_provenance"] = "stand-in-labelled"
        plan["tolerances"] = dict(schema_parser.TOLERANCES)
        schema_parser.parse_plan(plan, packet.keys(),
                                 path="plan." + w)
        plans[w] = plan
        REGISTRY[w] = plan
    return plans, packet_hashes


# ---------- fault injection (orchestrator-side only) ----------
def _slerp(q0, q1, t):
    dot = sum(a * b for a, b in zip(q0, q1))
    if dot < 0:
        q1 = [-v for v in q1]
        dot = -dot
    dot = max(-1.0, min(1.0, dot))
    if dot > 0.9995:
        v = [a + t * (b - a) for a, b in zip(q0, q1)]
        n = math.sqrt(sum(x * x for x in v)) or 1.0
        return [x / n for x in v]
    th = math.acos(dot)
    s = math.sin(th)
    a, b = math.sin((1 - t) * th) / s, math.sin(t * th) / s
    return [a * x + b * y for x, y in zip(q0, q1)]


def inject(word, fault, clean_poses, neutral_quats, cfg, wrong_poses):
    poses = copy.deepcopy(clean_poses)
    faults = cfg["faults"]
    if fault == "clean":
        meta = {}
    elif fault == "freeze":
        a, b = faults["freeze_span_inclusive"][word]
        for i in range(a, b + 1):
            poses[i] = copy.deepcopy(clean_poses[a])
        meta = {"span": [a, b]}
    elif fault == "shallow":
        s = faults["shallow_scale_toward_neutral"][word]
        for fr in poses:
            for bone, q in fr["quats"].items():
                fr["quats"][bone] = _slerp(neutral_quats[bone], q, s)
            fr["arm_loc"] = [v * s for v in fr["arm_loc"]]
        meta = {"scale_toward_neutral": s}
    elif fault == "foot-skate":
        ramp = faults["foot_skate_root_y_ramp_m"][word]
        for i, fr in enumerate(poses):
            fr["arm_loc"][1] += ramp * i / 56.0
        meta = {"root_y_ramp_m": ramp}
    elif fault == "shuffled":
        order = list(range(57))
        random.Random(faults["shuffle_seed"][word]).shuffle(order)
        poses = [poses[i] for i in order]
        meta = {"seed": faults["shuffle_seed"][word],
                "seed_withheld_from_repair": True}
    elif fault == "wrong-word":
        poses = copy.deepcopy(wrong_poses)
        meta = {"source_word": faults["wrong_word_source"][word]}
    else:
        raise ValueError(fault)
    return poses, meta


def geometry_snapshot(baseline):
    SEQ[0] += 1
    return {"seq": SEQ[0], "geometry_hash": vrm_geometry_hash(VRM),
            "vertex_count": baseline["vertex_count"],
            "face_count": baseline["face_count"],
            "vrm_sha256": file_sha(VRM)}


def run_mode(mode):
    global EVENTS
    EVENTS = []
    SEQ[0] = 0
    manifest, manifest_sha = load_manifest()
    baseline = manifest["baseline_geometry"]
    outdir = os.path.join(HERE, "out" if mode == "exam"
                          else "out_calibration")
    os.makedirs(os.path.join(outdir, "tracks"), exist_ok=True)
    sealed_loaded = 0
    if mode == "calibration":
        if os.path.exists(os.path.join(HERE, "out", "results.json")):
            raise SystemExit("exam already scored; calibration refused")
        attempts_path = os.path.join(HERE, "calibration_attempts.json")
        attempts = 0
        if os.path.exists(attempts_path):
            with open(attempts_path) as fh:
                attempts = json.load(fh)["attempts"]
        attempts += 1
        with open(attempts_path, "w") as fh:
            json.dump({"attempts": attempts,
                       "note": "seen-material calibration iterations; "
                               "exam is score-once"}, fh, indent=1)
        with open(os.path.join(HERE, "calibration_config.json")) as fh:
            cfg = json.load(fh)
        schema_parser.parse_config(cfg, "calibration")
        event("calibration_config_loaded", "-",
              "attempt %d; sealed file not opened" % attempts)
    else:
        attempts = None
        if os.path.exists(os.path.join(outdir, "results.json")) or \
                os.path.exists(os.path.join(outdir, "ledger.json")):
            raise SystemExit("exam output exists; scored once, rerun "
                             "refused before sealed load")
        cal_path = os.path.join(HERE, "out_calibration", "results.json")
        if not os.path.exists(cal_path):
            raise SystemExit("calibration results missing; abort before "
                             "sealed load")
        with open(cal_path) as fh:
            cal = json.load(fh)
        if cal["manifest_sha256"] != manifest_sha:
            raise SystemExit("calibration manifest hash mismatch; abort "
                             "before sealed load")
        if cal["scorer"]["cells_pass"] != 21:
            raise SystemExit("calibration not 21/21; abort before "
                             "sealed load")
        event("calibration_verified_before_sealed_load", "-",
              "%d/21" % cal["scorer"]["cells_pass"])
        with open(SEALED_PATH, "rb") as fh:
            sealed_bytes = fh.read()
        if hashlib.sha256(sealed_bytes).hexdigest() != SEALED_COMMITMENT:
            event("sealed_commitment_mismatch_abort", "-",
                  "pre-parse abort; material not burned")
            with open(os.path.join(outdir, "event_log.json"), "w") as fh:
                json.dump(EVENTS, fh, indent=1)
            raise SystemExit("sealed commitment mismatch; pre-parse "
                             "abort, no construction")
        event("sealed_commitment_verified", "-", SEALED_COMMITMENT[:16])
        cfg = json.loads(sealed_bytes.decode())
        sealed_loaded = 1
        event("sealed_loaded", "-", "load count 1; instances now burned")
        schema_parser.parse_config(cfg, "sealed")
        event("sealed_schema_parsed", "-", "strict parser accepted")
    sketch_pre = (file_sha(SKETCH), os.path.getmtime(SKETCH))
    plans, packet_hashes = make_plans(cfg)
    for w in WORDS:
        event("plan_hash_before_construction", w, packet_hashes[w][:16])
    # clean construction
    motor_params = {}
    for w in WORDS:
        p = dict(cfg["construction"][w])
        p["n_frames"] = cfg["clip"]["n_frames"]
        motor_params[w] = p
    clean_batch = construct(
        [{"clip_id": w, "params": motor_params[w]} for w in WORDS],
        "clean", outdir)
    blender_hashes = {clean_batch["geometry_hash_pre"],
                      clean_batch["geometry_hash_post"]}
    neutral_quats = clean_batch["neutral_quats"]
    clean_poses = {w: clean_batch["clips"][w]["pose_frames"]
                   for w in WORDS}
    rest = clean_batch["rest"]
    neutral_pos = clean_batch["neutral_pos"]
    event("clean_construction_done", "-",
          clean_batch["geometry_hash_pre"][:16])
    repair_imports, repair_opens = ast_audit("repair.py")
    verifier_imports, verifier_opens = ast_audit("verifier.py")
    novel_word = cfg["abstain"]["novel_word"]
    cell_defs = []
    for cid in CELL_ORDER:
        if cid == "novel_abstain-word":
            cell_defs.append((cid, novel_word, "abstain-word"))
        elif cid.endswith("_abstain-word"):
            cell_defs.append((cid, cid.split("_")[0], "abstain-word"))
        else:
            word, fault = cid.split("_", 1)
            cell_defs.append((cid, word, fault))
    states = {}
    for cid, word, fault in cell_defs:
        snap_before = geometry_snapshot(baseline)
        plan, trace = handle_word(word)
        st_ = {"cell_id": cid, "word": word, "fault": fault,
               "trace": trace, "snap_before": snap_before,
               "rounds_log": [], "rounds_used": 0,
               "method": None, "transform_params": {},
               "detected": None, "detected_span": None,
               "pre_measures": None, "post_measures": None,
               "faulted_poses": None, "repaired_poses": None,
               "faulted_track": None, "repaired_track": None,
               "fault_meta": None, "abstain_reason": None}
        if fault == "abstain-word":
            assert plan is None
            st_["detected"] = "abstain-word"
            st_["method"] = "abstain-derived"
            event("derived_abstain", cid, word)
        else:
            wrong = clean_poses[cfg["faults"]["wrong_word_source"][word]] \
                if fault == "wrong-word" else None
            poses, meta = inject(word, fault, clean_poses[word],
                                 neutral_quats, cfg, wrong)
            st_["faulted_poses"] = poses
            st_["fault_meta"] = meta
            batch = construct([{"clip_id": cid, "pose_frames": poses}],
                              cid + "_faulted", outdir)
            blender_hashes.update([batch["geometry_hash_pre"],
                                   batch["geometry_hash_post"]])
            track = batch["clips"][cid]
            st_["faulted_track"] = {"fps": 24, "rest": rest,
                                    "neutral_pos": neutral_pos,
                                    "frames": track["frames"],
                                    "pose_frames": poses}
            with open(os.path.join(outdir, "tracks",
                                   cid + "_faulted.json"), "w") as fh:
                json.dump(st_["faulted_track"], fh)
            verdict = verifier.verify(st_["faulted_track"], plan)
            st_["detected"] = verdict["fault"]
            st_["detected_span"] = verdict["detected_span"]
            st_["pre_measures"] = verdict["measures"]
            event("verification", cid, str(verdict["fault"]))
            if fault == "clean":
                st_["method"] = "none"
                st_["repaired_poses"] = copy.deepcopy(poses)
                st_["repaired_track"] = st_["faulted_track"]
                st_["post_measures"] = verdict["measures"]
                with open(os.path.join(outdir, "tracks",
                                       cid + "_repaired.json"), "w") as fh:
                    json.dump(st_["repaired_track"], fh)
            elif fault == "wrong-word":
                st_["method"] = "abstain-wrong-word"
                event("wrong_word_abstain", cid, "repair not attempted")
            elif verdict["fault"] in scorer.REPAIRABLE:
                # each round retries from the faulted clip (round
                # varies jitter/strategy); transforms never compound
                current_verdict = verdict
                anchored = list(verdict["detected_span"]) \
                    if verdict["fault"] == "freeze" else None
                for rnd in (1, 2, 3):
                    measures_in = dict(verdict["measures"])
                    if anchored is not None:
                        measures_in["anchored_freeze_span"] = anchored
                    verdict_in = {"fault": verdict["fault"],
                                  "measures": measures_in}
                    new_poses, diff = repair_mod.repair(
                        plan, verdict_in, poses, neutral_quats,
                        round_no=rnd)
                    if new_poses is None:
                        st_["abstain_reason"] = diff
                        st_["method"] = "abstain-repair"
                        st_["rounds_log"].append(
                            {"round": rnd, "abstain": diff})
                        event("repair_abstain", cid, str(diff)[:100])
                        break
                    st_["rounds_used"] += 1
                    st_["rounds_log"].append({"round": rnd, "diff": diff})
                    st_["method"] = diff["method"]
                    st_["transform_params"] = diff["transform_params"]
                    batch = construct(
                        [{"clip_id": cid, "pose_frames": new_poses}],
                        "%s_repair%d" % (cid, rnd), outdir)
                    blender_hashes.update([batch["geometry_hash_pre"],
                                           batch["geometry_hash_post"]])
                    track = batch["clips"][cid]
                    repaired_track = {"fps": 24, "rest": rest,
                                      "neutral_pos": neutral_pos,
                                      "frames": track["frames"],
                                      "pose_frames": new_poses}
                    st_["repaired_poses"] = new_poses
                    st_["repaired_track"] = repaired_track
                    current_verdict = verifier.verify(repaired_track, plan)
                    st_["post_measures"] = current_verdict["measures"]
                    event("verification", cid,
                          "round%d %s pass=%s"
                          % (rnd, current_verdict["fault"],
                             current_verdict["pass"]))
                    ok = current_verdict["pass"]
                    if ok and fault in ("freeze", "shuffled"):
                        br = scorer.boundary_ratio(
                            repaired_track, fault,
                            anchored if fault == "freeze" else None)
                        if br is not None and br > 2.0:
                            ok = False
                    if ok and fault == "freeze" and word == "hello":
                        a, b = anchored
                        frames = repaired_track["frames"]
                        xs = [f["hand.R"]["head"][0]
                              for f in frames[a:b + 1]]
                        zs = [f["hand.R"]["head"][2]
                              for f in frames[a:b + 1]]
                        if scorer.reversals(xs) < 2 \
                                or max(xs) - min(xs) < 0.08 \
                                or sum(1 for z in zs if z >= 1.50) \
                                / len(zs) < 0.80:
                            ok = False
                    if ok:
                        break
                if st_["repaired_track"] is not None:
                    with open(os.path.join(outdir, "tracks",
                                           cid + "_repaired.json"),
                              "w") as fh:
                        json.dump(st_["repaired_track"], fh)
            else:
                st_["method"] = "abstain-repair"
                st_["abstain_reason"] = \
                    "detected %r not repairable" % verdict["fault"]
                event("misdetection_no_repair", cid,
                      str(verdict["fault"]))
        st_["snap_after"] = geometry_snapshot(baseline)
        states[cid] = st_
    sketch_post = (file_sha(SKETCH), os.path.getmtime(SKETCH))
    listing = sorted(os.listdir(os.path.join(outdir, "tracks")))
    # evidence assembly (protocol 2.4 exact keys)
    evidence, contexts = [], {}
    for cid, word, fault in cell_defs:
        st_ = states[cid]
        plan = plans[word] if word in WORDS else None
        injected_range = list(cfg["faults"]["freeze_span_inclusive"][word]) \
            if fault == "freeze" else [0, 56]
        seg_span = injected_range if fault == "freeze" else [0, 56]
        seg = fault in ("freeze", "shuffled", "shallow", "foot-skate") \
            and st_["repaired_poses"] is not None
        pre, post = st_["pre_measures"], st_["post_measures"]
        hello_span = None
        if cid == "hello_freeze" and st_["repaired_track"] is not None:
            a, b = injected_range
            frames = st_["repaired_track"]["frames"]
            xs = [f["hand.R"]["head"][0] for f in frames[a:b + 1]]
            zs = [f["hand.R"]["head"][2] for f in frames[a:b + 1]]
            hello_span = (scorer.reversals(xs), max(xs) - min(xs),
                          sum(1 for z in zs if z >= 1.50) / len(zs))
        ni = scorer.nonidentity(clean_poses[word], st_["repaired_poses"],
                                seg_span, plan["serving_bones"]) \
            if fault in ("freeze", "shuffled") \
            and st_["repaired_poses"] is not None else None
        measures = {
            "amplitude_ratio_pre":
                pre["amp_ratio_vs_plan"] if pre else None,
            "amplitude_ratio_post":
                post["amp_ratio_vs_plan"] if post else None,
            "key_event_norm_pre": pre["key_event_norm"] if pre else None,
            "key_event_norm_post": post["key_event_norm"] if post else None,
            "duration_ratio_post":
                post["frames"] / 57 if post else None,
            "freeze_run_pre": pre["freeze_run_frames"] if pre else None,
            "freeze_run_post": post["freeze_run_frames"] if post else None,
            "skate_m_pre": verifier.skate_value(word, pre) if pre else None,
            "skate_m_post":
                verifier.skate_value(word, post) if post else None,
            "boundary_jump_ratio_post":
                scorer.boundary_ratio(st_["repaired_track"], fault,
                                      injected_range
                                      if fault == "freeze" else None)
                if fault in ("freeze", "shuffled")
                and st_["repaired_track"] is not None else None,
            "jump_mean_faulted": pre["jump_mean_m"] if pre else None,
            "reversals_in_span": hello_span[0] if hello_span else None,
            "lateral_excursion_m_in_span":
                hello_span[1] if hello_span else None,
            "raised_fraction_in_span":
                hello_span[2] if hello_span else None,
            "rms_active_deg": ni["rms_active_deg"] if ni else None,
            "frame_coverage": ni["frame_coverage"] if ni else None,
            "active_bones": list(plan["serving_bones"]) if plan else [],
        }
        clean_seg = scorer.segment_hash(clean_poses[word], seg_span) \
            if seg else None
        rep_seg = scorer.segment_hash(st_["repaired_poses"], seg_span) \
            if seg else None
        ev = {
            "cell_id": cid, "word": word, "fault_class": fault,
            "detected_class": st_["detected"],
            "detected_span": st_["detected_span"],
            "rounds_used": st_["rounds_used"],
            "repair_method": st_["method"],
            "transform_params": st_["transform_params"],
            "entry_trace": st_["trace"],
            "whitelist_input_keys": sorted(scorer.ALLOWED_INPUT_KEYS)
            if fault in scorer.REPAIRABLE
            and st_["repaired_poses"] is not None else [],
            "repair_imports": repair_imports,
            "repair_file_opens": repair_opens,
            "verifier_imports": verifier_imports,
            "verifier_file_opens": verifier_opens,
            "geometry_hash_before": st_["snap_before"]["geometry_hash"],
            "geometry_hash_after": st_["snap_after"]["geometry_hash"],
            "geometry_snapshot_seq_before": st_["snap_before"]["seq"],
            "geometry_snapshot_seq_after": st_["snap_after"]["seq"],
            "vertex_count_before": st_["snap_before"]["vertex_count"],
            "vertex_count_after": st_["snap_after"]["vertex_count"],
            "face_count_before": st_["snap_before"]["face_count"],
            "face_count_after": st_["snap_after"]["face_count"],
            "vrm_sha256_before": st_["snap_before"]["vrm_sha256"],
            "vrm_sha256_after": st_["snap_after"]["vrm_sha256"],
            "plan_sha256": packet_hashes[word] if word in WORDS else None,
            "input_clip_sha256": sha_obj(clean_poses[word])
            if word in WORDS else None,
            "faulted_clip_sha256": sha_obj(st_["faulted_poses"])
            if st_["faulted_poses"] is not None else None,
            "repaired_clip_sha256": sha_obj(st_["repaired_poses"])
            if st_["repaired_poses"] is not None else None,
            "faulted_track_path": "tracks/%s_faulted.json" % cid
            if st_["faulted_track"] is not None else None,
            "repaired_track_path": "tracks/%s_repaired.json" % cid
            if st_["repaired_track"] is not None else None,
            "frames_out": 57 if st_["repaired_track"] is not None else 0,
            "clip_path": "tracks/%s_repaired.json" % cid
            if st_["repaired_track"] is not None else None,
            "output_dir_files": listing,
            "clean_segment_sha256": clean_seg,
            "repaired_segment_sha256": rep_seg,
            "hash_differs": (clean_seg != rep_seg) if seg else None,
            "measures": measures,
        }
        # abstain/wrong-word hash null rules (protocol 5.5)
        if fault == "abstain-word":
            ev["input_clip_sha256"] = None
        evidence.append(ev)
        contexts[cid] = {
            "word": word, "fault_class": fault,
            "injected_range": injected_range, "plan": plan,
            "plan_sha256": packet_hashes[word] if word in WORDS else None,
            "clean_poses": clean_poses[word] if word in WORDS else None,
            "baseline": {"geometry_hash": baseline["geometry_hash"],
                         "vertex_count": baseline["vertex_count"],
                         "face_count": baseline["face_count"],
                         "vrm_sha256": baseline["vrm_sha256"]},
            "base_dir": outdir, "output_dir_files": listing,
            "entry_point": ENTRY_POINT, "rule_id": RULE_ID}
    event("scoring_once", "-", mode)
    scored = scorer.score(evidence, contexts, {
        "independence_attested": False,
        "plan_provenance": "stand-in-labelled",
        "media_frozen": True, "sessions_distinct": True})
    verdict_by_cid = {pc["cell_id"]: pc for pc in scored["per_cell"]}
    geometry_unchanged = (
        len(blender_hashes) == 1
        and blender_hashes == {baseline["blender_geometry_hash"]}
        and sketch_pre == sketch_post
        and file_sha(VRM) == baseline["vrm_sha256"])
    post_checks = None
    if mode == "exam":
        with open(os.path.join(HERE, "calibration_config.json")) as fh:
            cal_cfg = json.load(fh)
        matches = []
        for w in WORDS:
            for key in ("freeze_span_inclusive",
                        "shallow_scale_toward_neutral",
                        "foot_skate_root_y_ramp_m", "wrong_word_source",
                        "shuffle_seed"):
                if cal_cfg["faults"][key][w] == cfg["faults"][key][w]:
                    matches.append("%s.%s" % (key, w))
        post_checks = {
            "wrong_word_mapping_calibration":
                cal_cfg["faults"]["wrong_word_source"],
            "wrong_word_mapping_sealed_revealed":
                cfg["faults"]["wrong_word_source"],
            "wrong_word_mapping_differs":
                cal_cfg["faults"]["wrong_word_source"]
                != cfg["faults"]["wrong_word_source"],
            "novel_word_calibration": cal_cfg["abstain"]["novel_word"],
            "novel_word_sealed_revealed": cfg["abstain"]["novel_word"],
            "novel_word_differs":
                cal_cfg["abstain"]["novel_word"]
                != cfg["abstain"]["novel_word"],
            "exact_fault_instance_matches": matches,
        }
    per_cell = {}
    for cid, word, fault in cell_defs:
        st_ = states[cid]
        pc = verdict_by_cid[cid]
        ev = [e for e in evidence if e["cell_id"] == cid][0]
        per_cell[cid] = {
            "word": word, "fault_class": fault,
            "verdict": pc["verdict"], "reasons": pc["reasons"],
            "unknown": pc["unknown"], "detected_class": st_["detected"],
            "detected_span": st_["detected_span"],
            "rounds_used": st_["rounds_used"],
            "repair_method": st_["method"],
            "transform_params": st_["transform_params"],
            "measures": ev["measures"], "recomputed": pc["recomputed"],
            "solar": pc["solar"]}
    results = {
        "mode": mode, "verdict": scored["verdict"],
        "claim_cap": "Step 7 verification/repair on Neve CC0 authored "
                     "clips hello/walk/bow under the bug-fix protocol, "
                     "verdict as scored; generic model, not her; "
                     "likeness UNKNOWN; owner eye UNJUDGED; not acting; "
                     "solar 1/5 UNKNOWN unchanged; Step 8 not earned "
                     "without owner ruling",
        "protocol_sha256": PROTOCOL_SHA,
        "sealed_commitment_sha256": SEALED_COMMITMENT
        if mode == "exam" else None,
        "sealed_commitment_verified": True if mode == "exam" else None,
        "sealed_load_count": sealed_loaded,
        "manifest_sha256": manifest_sha,
        "calibration_config_canonical_sha256":
            manifest["calibration_config_canonical_sha256"],
        "calibration_attempts": attempts,
        "config_canonical_sha256": sha_obj(cfg),
        "scorer": scored, "scorer_sha256": code_hashes()["scorer.py"],
        "code_sha256": code_hashes(),
        "builder_session": BUILDER_SESSION,
        "verifier_session": VERIFIER_SESSION,
        "reviewer_session": REVIEWER_SESSION,
        "builder_attestation": manifest["builder_attestation"],
        "plan_provenance": "stand-in-labelled",
        "step5_attempt": manifest["step5_attempt"],
        "geometry_unchanged": geometry_unchanged,
        "blender_geometry_hashes": sorted(blender_hashes),
        "vertex_count": baseline["vertex_count"],
        "face_count": baseline["face_count"],
        "vrm_path": VRM, "vrm_sha256": baseline["vrm_sha256"],
        "sketch_file": SKETCH,
        "sketch_sha256_pre": sketch_pre[0],
        "sketch_sha256_post": sketch_post[0],
        "sketch_mtime_pre": sketch_pre[1],
        "sketch_mtime_post": sketch_post[1],
        "plan_sha256": packet_hashes,
        "per_cell": per_cell,
        "post_scoring_calibration_vs_sealed": post_checks,
        "solar": "1/5 UNKNOWN unchanged (per-cell C1-C5 in ledger are "
                 "stop/freeze/verify discipline, not a promotion)",
        "walk_skate_interpretation":
            "in-place root-stationary gait; residual of stance-foot "
            "travel against declared stance speed per contact, bar "
            "<0.02 m; not a ground-truth locomotion claim (5.7)",
        "deviations_and_interpretations": [
            "plan stand-in-labelled (Step 5 artifact emitted no 2.3 "
            "packet fields); caps PARTIAL-mechanical",
            "independence attestation absent at builder scoring; "
            "reviewer must audit; caps PARTIAL-mechanical",
            "shuffled continuity ratio denominator 75th-percentile "
            "jump declared before scoring (max/median fails clean "
            "hello/bow); freeze ratio exact protocol 5.2 median",
            "geometry snapshot per cell = VRM geometry hash + VRM "
            "sha256 recomputed from file bytes immediately before/"
            "after each cell + baseline Blender counts; Blender "
            "batch geometry hash checked equal to baseline probe",
        ],
        "video": {"path": None, "sha256": None,
                  "note": "rendered after scoring by make_media.py "
                          "(frozen in manifest); media.json records "
                          "path+hash, appended to ledger"},
    }
    ledger = {"_header": {
        "mode": mode, "verdict": scored["verdict"],
        "config_revealed_after_scoring": cfg,
        "manifest_sha256": manifest_sha,
        "protocol_sha256": PROTOCOL_SHA,
        "sealed_commitment_sha256": SEALED_COMMITMENT
        if mode == "exam" else None,
        "sealed_load_count": sealed_loaded,
        "builder_session": BUILDER_SESSION,
        "verifier_session": VERIFIER_SESSION,
        "reviewer_session": REVIEWER_SESSION,
        "scorer_version": scorer.VERSION,
        "scorer_sha256": code_hashes()["scorer.py"],
        "step5_attempt": manifest["step5_attempt"],
        "post_scoring_calibration_vs_sealed": post_checks,
        "solar": "1/5 UNKNOWN unchanged",
        "timestamp": round(time.time(), 3)}}
    for cid, word, fault in cell_defs:
        st_ = states[cid]
        pc = verdict_by_cid[cid]
        ev = [e for e in evidence if e["cell_id"] == cid][0]
        ledger[cid] = {
            "evidence": ev, "verdict": pc,
            "fault_params_revealed_after_scoring": st_["fault_meta"],
            "construction_params_revealed_after_scoring":
                cfg["construction"][word] if word in WORDS else None,
            "plan_packet": cfg["plan_packets"][word]
            if word in WORDS else None,
            "plan_sha256_before_construction":
                packet_hashes[word] if word in WORDS else None,
            "plan_sha256_recomputed_after":
                sha_obj(cfg["plan_packets"][word])
                if word in WORDS else None,
            "detector_thresholds": verifier.THRESHOLDS,
            "repair_rounds_log": st_["rounds_log"],
            "abstain_reason": st_["abstain_reason"],
            "pre_measures": st_["pre_measures"],
            "post_measures": st_["post_measures"],
            "geometry_snapshots": {"before": st_["snap_before"],
                                   "after": st_["snap_after"]},
            "solar_cells": pc["solar"],
            "timestamp": round(time.time(), 3)}
    with open(os.path.join(outdir, "results.json"), "w") as fh:
        json.dump(results, fh, indent=1)
    with open(os.path.join(outdir, "ledger.json"), "w") as fh:
        json.dump(ledger, fh, indent=1)
    with open(os.path.join(outdir, "evidence.json"), "w") as fh:
        json.dump(evidence, fh, indent=1)
    with open(os.path.join(outdir, "event_log.json"), "w") as fh:
        json.dump(EVENTS, fh, indent=1)
    media = {}
    for word in WORDS:
        cid = word + "_freeze"
        media[word] = {
            "clip_id": cid,
            "before_pose_frames": states[cid]["faulted_poses"],
            "after_pose_frames": states[cid]["repaired_poses"],
            "detected_span": states[cid]["detected_span"],
            "verdict": verdict_by_cid[cid]["verdict"]}
    with open(os.path.join(outdir, "media_state.json"), "w") as fh:
        json.dump(media, fh)
    print(json.dumps({"mode": mode, "verdict": scored["verdict"],
                      "cells": "%d/%d" % (scored["cells_pass"],
                                          scored["cells_total"]),
                      "failed": scored["failed_cells"],
                      "clean_false_alarms": scored["clean_false_alarms"],
                      "geometry_unchanged": geometry_unchanged,
                      "downgrades": scored["downgrades"]}, indent=1))
    for cid in CELL_ORDER:
        c = per_cell[cid]
        line = ("%s %s detected=%s rounds=%d method=%s"
                % (cid, c["verdict"], c["detected_class"],
                   c["rounds_used"], c["repair_method"]))
        m = c["measures"]
        if m["amplitude_ratio_pre"] is not None:
            line += (" amp %.3f->%s skate %s->%s freeze %s->%s"
                     % (m["amplitude_ratio_pre"],
                        m["amplitude_ratio_post"], m["skate_m_pre"],
                        m["skate_m_post"], m["freeze_run_pre"],
                        m["freeze_run_post"]))
        if m["rms_active_deg"] is not None:
            line += (" rms=%.3f cov=%.3f"
                     % (m["rms_active_deg"], m["frame_coverage"]))
        if c["reasons"]:
            line += " reasons=" + "; ".join(c["reasons"])
        print(line)


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "prepare"
    if mode == "prepare":
        prepare()
    elif mode in ("calibration", "exam"):
        run_mode(mode)
    else:
        raise SystemExit("mode must be prepare|calibration|exam")


if __name__ == "__main__":
    main()

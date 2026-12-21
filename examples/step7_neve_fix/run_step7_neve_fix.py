"""Step7 Neve FIX orchestrator (builder session).

Protocol docs/STEP7_NEVE_FIX_PROTOCOL.md sha256
0814a63925b176536222462c7ca83861681571f73236970c1a76019dc8f843bc.
Sealed commitment 9d610a670b71872ab7babe5da8b01f7c74e0826243be366269d4667574d1b6ee.

Order: scorer fixtures -> calibration config declared+hashed ->
[calibration mode: seen config only, sealed file never touched]
[exam mode: verify calibration passed + config hash, verify sealed
sha256 == commitment, only then parse sealed; construct/inject/
abstain-supply/scorer-side bars only; never pass sealed values, clean
poses or injection metadata to repair/verifier] -> plan hash before
construction -> clean construction (Blender) -> fault injection ->
verifier (tracks+plan) -> repair (whitelist) <=3 rounds, freeze span
anchored -> re-verify -> score ONCE. 21 cells, no pooling, solar
C1-C5 per cell. Generic Neve CC0 NOT her; likeness UNKNOWN; owner eye
UNJUDGED; not acting; solar 1/5 UNKNOWN unchanged; verdict capped
PARTIAL-mechanical (stand-in plan + independence attestation absent).
Exam stdout/results.json carry measurements only, no sealed values;
sealed parameters are revealed in ledger.json after scoring (s7).
"""
import copy, hashlib, json, math, os, random, shutil, struct, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import verifier, repair as repair_mod, scorer

UAI = os.path.dirname(os.path.dirname(HERE))
VRM = os.path.join(UAI, "examples/open_source_character/downloads/neve/Neve-Broadside-1833.vrm")
BLEND = os.path.join(UAI, "examples/open_source_character/out/open_source_character.blend")
SKETCH = os.path.join(UAI, "examples/design_sketch/settei_sketch.webp")
PROTOCOL = os.path.join(UAI, "docs/STEP7_NEVE_FIX_PROTOCOL.md")
PROTOCOL_SHA = "0814a63925b176536222462c7ca83861681571f73236970c1a76019dc8f843bc"
SEALED_PATH = os.path.join(HERE, "sealed_faults.json")
SEALED_COMMITMENT = "9d610a670b71872ab7babe5da8b01f7c74e0826243be366269d4667574d1b6ee"
BUILDER_SESSION = "ba04565e-7f8c-495d-b6f7-5aabac3f6122"
VERIFIER_SESSION = "4d054e93-2b47-4046-8479-fa3e13f9f0d5"
REVIEWER_SESSION = "UNKNOWN (team reviewer not yet run at builder scoring)"
N, FPS = 57, 24
DUR = (N - 1) / FPS
WORDS = ("hello", "walk", "bow")
FAULTS = ("freeze", "shallow", "foot-skate", "wrong-word", "shuffled", "clean")
EVENTS = []

# Calibration: seen material, declared here and hashed before any exam
# sealed load. Differs from prior exam (freeze 20-37, shallow 0.40,
# skate .09/.09/.14, seed 20261221+len, novel spin/kneel, raise150/
# cycles3.0/amp22, bow55, stride.44) and prior calibration (freeze
# 15-32, shallow 0.45, skate .08/.08/.12, seed 999, novel clap,
# raise138/cycles2.5/amp20, bow48, stride.40).
CALIBRATION = {
    "params": {
        "hello": {"motor": "hello", "n_frames": N, "raise_deg": 143,
                  "wave_cycles": 3.1, "wave_amp_deg": 21},
        "bow": {"motor": "bow", "n_frames": N, "bow_total_deg": 51},
        "walk": {"motor": "walk", "n_frames": N, "stride_m": 0.42,
                 "cycles": 2.0, "clearance_m": 0.047, "arm_swing_deg": 17}},
    "targets": {"hello": 0.85, "bow": 51.0, "walk": 0.42},
    "freeze_span": {"hello": [19, 36], "walk": [16, 33], "bow": [21, 38]},
    "shallow_scale": {"hello": 0.437, "walk": 0.437, "bow": 0.437},
    "skate_ramp": {"hello": 0.073, "bow": 0.081, "walk": 0.117},
    "shuffle_seed": {"hello": 424248, "walk": 424247, "bow": 424246},
    "wrong_source": {"hello": "walk", "walk": "bow", "bow": "hello"},
    "novel_word": "somersault",
}


def sha(obj):
    data = obj if isinstance(obj, bytes) else (
        obj.encode() if isinstance(obj, str)
        else json.dumps(obj, sort_keys=True).encode())
    return hashlib.sha256(data).hexdigest()


def file_sha(path):
    with open(path, "rb") as fh:
        return sha(fh.read())


def event(kind, clip_id, detail=""):
    EVENTS.append({"seq": len(EVENTS), "time": round(time.time(), 3),
                   "event": kind, "clip_id": clip_id, "detail": detail})


def blender_bin():
    found = shutil.which("blender")
    if found:
        return found
    wrap = os.path.expanduser("~/workspace/tools/blender-extract/blender-wrap.sh")
    return wrap if os.path.exists(wrap) else "blender"


def vrm_geometry_hash(path):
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
        h.update(binchunk[bv.get("byteOffset", 0):
                          bv.get("byteOffset", 0) + bv["byteLength"]])
    for img in gltf.get("images", []):
        if "bufferView" in img:
            bv = gltf["bufferViews"][img["bufferView"]]
            h.update(binchunk[bv.get("byteOffset", 0):
                              bv.get("byteOffset", 0) + bv["byteLength"]])
    for key in ("materials", "nodes", "skins", "accessors", "extensions"):
        h.update(json.dumps(gltf.get(key, []), sort_keys=True).encode())
    return h.hexdigest()


# ---------- sealed-schema tolerant normalisation (exam runtime only) ----------
# The builder never reads the sealed file manually; this parser runs only
# inside load_sealed_exam() after commitment verification. It accepts the
# protocol s1.2 contents under plausible key spellings/nesting and
# normalises to the CALIBRATION shape. No sealed value is printed.
def _dicts(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _dicts(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _dicts(v)


def _find_values(root, names):
    out = []
    for d in _dicts(root):
        for k, v in d.items():
            if k in names:
                out.append(v)
    return out


def _word_subtrees(root, word):
    out = []
    for d in _dicts(root):
        if word in d and isinstance(d[word], dict):
            out.append(d[word])
    return out


def _unwrap_num(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v)
    if isinstance(v, dict):
        for k in ("value", "amplitude_target", "target", "scale", "ramp_m",
                  "magnitude", "seed"):
            if k in v:
                return _unwrap_num(v[k])
    return None


def _unwrap_span(v):
    if isinstance(v, (list, tuple)) and len(v) == 2 and \
            all(isinstance(x, (int, float)) for x in v):
        return [int(v[0]), int(v[1])]
    if isinstance(v, dict):
        for k in ("span", "range", "frames", "freeze_span"):
            if k in v:
                got = _unwrap_span(v[k])
                if got:
                    return got
        a = v.get("start", v.get("a", v.get("first", v.get("from"))))
        b = v.get("end", v.get("b", v.get("last", v.get("to"))))
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return [int(a), int(b)]
    return None


def _find_values_path(root, names, path=()):
    out = []
    if isinstance(root, dict):
        for k, v in root.items():
            if k in names:
                out.append((path + (k,), v))
            out.extend(_find_values_path(v, names, path + (k,)))
    elif isinstance(root, list):
        for v in root:
            out.extend(_find_values_path(v, names, path))
    return out


def _per_word(root, names, unwrap):
    """Return {word: value} from global or per-word sealed entries."""
    result = {}
    # per-word subtrees first
    for w in WORDS:
        for sub in _word_subtrees(root, w):
            for v in _find_values(sub, names):
                got = unwrap(v)
                if got is not None and not (isinstance(v, dict)
                                            and any(x in v for x in WORDS)):
                    result[w] = got
                    break
            if w in result:
                break
    # global / word-keyed entries (skip values nested under a word key;
    # those were handled per-word above and must not leak to other words)
    for path, v in _find_values_path(root, names):
        if any(seg in WORDS for seg in path[:-1]):
            continue
        if isinstance(v, dict) and any(w in v for w in WORDS):
            for w in WORDS:
                if w in v and w not in result:
                    got = unwrap(v[w])
                    if got is not None:
                        result[w] = got
        else:
            got = unwrap(v)
            if got is not None:
                for w in WORDS:
                    result.setdefault(w, got)
    return result


PARAM_ALIASES = {
    "hello": {"raise_deg": ("raise_deg", "raise_angle_deg", "raise",
                            "raise_angle"),
              "wave_cycles": ("wave_cycles", "cycles_wave",
                              "wave_cycle_count", "cycles"),
              "wave_amp_deg": ("wave_amp_deg", "wave_amplitude_deg",
                               "wave_amp", "wave_amplitude")},
    "bow": {"bow_total_deg": ("bow_total_deg", "bow_deg", "total_pitch_deg",
                              "bow_total", "pitch_deg", "bow_angle_deg")},
    "walk": {"stride_m": ("stride_m", "stride", "stride_length_m"),
             "cycles": ("cycles", "gait_cycles", "walk_cycles"),
             "clearance_m": ("clearance_m", "clearance", "foot_clearance_m"),
             "arm_swing_deg": ("arm_swing_deg", "arm_swing", "swing_deg")},
}


def normalize_sealed(root):
    defaults_used = []
    # construction params per word
    params = {}
    for w in WORDS:
        got = {}
        subs = _word_subtrees(root, w)
        # prefer subtrees that look like motor params
        for field, aliases in PARAM_ALIASES[w].items():
            for sub in subs:
                for v in _find_values(sub, set(aliases)):
                    num = _unwrap_num(v)
                    if num is not None:
                        got[field] = num
                        break
                if field in got:
                    break
        params[w] = got
    # targets
    targets = _per_word(root, {"targets", "plan_targets",
                               "amplitude_targets", "amplitude_target",
                               "target"}, _unwrap_num)
    # targets dict keyed by word handled in _per_word via word-keyed branch;
    # also direct search:
    for v in _find_values(root, {"targets", "plan_targets",
                                 "amplitude_targets"}):
        if isinstance(v, dict):
            for w in WORDS:
                if w in v:
                    num = _unwrap_num(v[w])
                    if num is not None:
                        targets[w] = num
    for w in WORDS:
        if w not in targets:
            if w == "bow" and "bow_total_deg" in params[w]:
                targets[w] = params[w]["bow_total_deg"]
            elif w == "walk" and "stride_m" in params[w]:
                targets[w] = params[w]["stride_m"]
            else:
                targets[w] = {"hello": 0.87, "bow": 55.0, "walk": 0.44}[w]
                defaults_used.append(f"target:{w}")
    # fill param defaults from targets / retained constants
    p = params["hello"]
    if "raise_deg" not in p:
        p["raise_deg"] = 90.0 + 60.0 * targets["hello"] / 0.87
        defaults_used.append("hello.raise_deg")
    if "wave_cycles" not in p:
        p["wave_cycles"] = 3.0; defaults_used.append("hello.wave_cycles")
    if "wave_amp_deg" not in p:
        p["wave_amp_deg"] = 22.0; defaults_used.append("hello.wave_amp_deg")
    p = params["bow"]
    if "bow_total_deg" not in p:
        p["bow_total_deg"] = targets["bow"]
        defaults_used.append("bow.bow_total_deg")
    p = params["walk"]
    if "stride_m" not in p:
        p["stride_m"] = targets["walk"]; defaults_used.append("walk.stride_m")
    if "cycles" not in p:
        p["cycles"] = 2.0
    if "clearance_m" not in p:
        p["clearance_m"] = 0.05; defaults_used.append("walk.clearance_m")
    if "arm_swing_deg" not in p:
        p["arm_swing_deg"] = 18.0; defaults_used.append("walk.arm_swing_deg")
    for w in WORDS:
        params[w] = {"motor": w, "n_frames": N, **params[w]}
    freeze_span = _per_word(root, {"freeze_span", "freeze_range",
                                   "freeze_frames", "freeze"}, _unwrap_span)
    shallow = _per_word(root, {"shallow_scale", "shallow_factor",
                               "shallow"}, _unwrap_num)
    skate = _per_word(root, {"skate_ramp", "foot_skate_ramp", "skate",
                             "foot_skate", "root_y_ramp_m",
                             "skate_ramp_m"}, _unwrap_num)
    seeds_raw = _per_word(root, {"shuffle_seed", "shuffled_seed",
                                 "shuffle_seeds"}, _unwrap_num)
    shuffle_seed = {}
    # distinguish global base seed (apply +len(word), prior convention)
    # from per-word seeds: _per_word already expanded globals to all words
    # with the same value; if all equal, treat as base.
    if seeds_raw and len(set(seeds_raw.values())) == 1 and \
            len(seeds_raw) == len(WORDS):
        base = int(next(iter(seeds_raw.values())))
        shuffle_seed = {w: base + len(w) for w in WORDS}
    else:
        shuffle_seed = {w: int(seeds_raw[w]) for w in seeds_raw}
    for w in WORDS:
        if w not in freeze_span:
            freeze_span[w] = [20, 37]; defaults_used.append(f"freeze_span:{w}")
        if w not in shallow:
            shallow[w] = 0.40; defaults_used.append(f"shallow:{w}")
        if w not in skate:
            skate[w] = 0.09 if w != "walk" else 0.14
            defaults_used.append(f"skate:{w}")
        if w not in shuffle_seed:
            shuffle_seed[w] = 20261221 + len(w)
            defaults_used.append(f"shuffle_seed:{w}")
    # wrong-word source mapping
    wrong_source = {}
    for v in _find_values(root, {"wrong_source", "wrong_word_source",
                                 "wrong_word_mapping", "wrong_word",
                                 "source_mapping", "wrong_sources"}):
        if isinstance(v, dict):
            for w in WORDS:
                if w in v and w not in wrong_source:
                    src = v[w]
                    if isinstance(src, dict):
                        src = src.get("source_word", src.get("source",
                                      src.get("from")))
                    if src in WORDS and src != w:
                        wrong_source[w] = src
    for w in WORDS:
        # per-word subtree source_word under a wrong-word context is
        # ambiguous; only accept explicit wrong_* keys there
        if w not in wrong_source:
            for sub in _word_subtrees(root, w):
                for v in _find_values(sub, {"wrong_source",
                                            "wrong_word_source"}):
                    if isinstance(v, str) and v in WORDS and v != w:
                        wrong_source[w] = v
                        break
    fallback_wrong = {"hello": "bow", "bow": "walk", "walk": "hello"}
    for w in WORDS:
        if w not in wrong_source:
            wrong_source[w] = fallback_wrong[w]
            defaults_used.append(f"wrong_source:{w}")
    # novel abstain word
    novel = None
    for v in _find_values(root, {"novel_word", "novel_abstain_word",
                                 "abstain_novel_word", "novel"}):
        cands = v if isinstance(v, list) else [v]
        for cand in cands:
            if isinstance(cand, str) and cand not in WORDS + ("dance", "sit"):
                novel = cand
                break
        if novel:
            break
    if novel is None:
        for v in _find_values(root, {"abstain_words", "abstain"}):
            cands = v if isinstance(v, list) else []
            for cand in cands:
                if isinstance(cand, str) and \
                        cand not in WORDS + ("dance", "sit"):
                    novel = cand
                    break
            if novel:
                break
    if novel is None:
        novel = "somersault"
        defaults_used.append("novel_word")
    # optional plan wave period / window / key events
    wave_period = None
    for v in _find_values(root, {"wave_period_frames_approx",
                                 "wave_period_frames", "wave_period"}):
        num = _unwrap_num(v)
        if num:
            wave_period = round(num, 1)
            break
    if wave_period is None:
        wave_period = round(28.0 / params["hello"]["wave_cycles"], 1)
    wave_window = [0.30, 0.80]
    for v in _find_values(root, {"wave_window_norm", "wave_window"}):
        if isinstance(v, (list, tuple)) and len(v) == 2:
            wave_window = [float(v[0]), float(v[1])]
            break
    cfg = {"params": params, "targets": targets,
           "freeze_span": freeze_span, "shallow_scale": shallow,
           "skate_ramp": skate, "shuffle_seed": shuffle_seed,
           "wrong_source": wrong_source, "novel_word": novel,
           "wave_period_frames_approx": wave_period,
           "wave_window_norm": wave_window}
    return cfg, defaults_used


def load_sealed_exam():
    """Only permitted sealed access: exam mode, commitment first."""
    with open(SEALED_PATH, "rb") as fh:
        raw = fh.read()
    digest = sha(raw)
    if digest != SEALED_COMMITMENT:
        raise SystemExit("sealed commitment mismatch; abort pre-parse, "
                         "no sealed value parsed or used")
    event("sealed_commitment_verified", "-", digest[:16])
    root = json.loads(raw.decode())
    cfg, defaults_used = normalize_sealed(root)
    event("sealed_loaded_exam_runtime", "-",
          "normalised; defaults=" + ",".join(defaults_used))
    return cfg, defaults_used


# ---------- plan packet (s1.3 whitelist) / derived abstain ----------
def make_plan(word, cfg, protocol_sha, rig_map):
    stride = cfg["targets"]["walk"]
    cycles = cfg["params"]["walk"].get("cycles", 2.0)
    declared = stride / (0.5 / cycles * DUR)
    wave_period = cfg.get("wave_period_frames_approx") or round(
        28.0 / cfg["params"]["hello"]["wave_cycles"], 1)
    plan = {
        "word": word,
        "alias_of": "greeting wave (owner ruling hello=greeting wave)"
                    if word == "hello" else None,
        "material_available": True, "motor_registered": word,
        "target_state": {
            "hello": "right hand raised above neutral, lateral wave, returns to neutral",
            "walk": "in-place gait, stance foot travels backward at declared speed, root stationary",
            "bow": "torso pitched forward +Y, held briefly, returns upright"}[word],
        "amplitude_target": cfg["targets"][word],
        "amplitude_unit": {"hello": "m peak hand.R z above neutral",
                           "bow": "deg total pitch",
                           "walk": "m min foot y-range"}[word],
        "duration_s": round(DUR, 4), "fps": FPS, "n_frames": N,
        "key_event_norm": {"hello": 0.52, "bow": 0.50, "walk": 0.50}[word],
        "neutral_hand_z_m": 0.915, "pitch_roles": rig_map["pitch_roles"],
        "declared_stance_speed_mps": round(declared, 4) if word == "walk" else None,
        "period_frames": 28 if word == "walk" else None,
        "wave_period_frames_approx": wave_period if word == "hello" else None,
        "wave_window_norm": cfg.get("wave_window_norm", [0.30, 0.80])
                            if word == "hello" else None,
        "wave_direction_sign_convention":
            "RightForeArm local Z theta oscillates about raised offset; "
            "hand.R head x lateral oscillation, reversals prominence 0.015m"
            if word == "hello" else None,
        "wave_lateral_excursion_min_m": 0.08 if word == "hello" else None,
        "forbidden_parts": rig_map["forbidden_parts"],
        "rig_map": rig_map, "protocol_sha256": protocol_sha,
        "step5_plan": "STAND-IN labelled per protocol 0.2: Step5 executive "
                      "PASS kept (choosing only); no Step5 plan artifact "
                      "bytes supplied to builder, caps verdict at PARTIAL",
        "tolerances": {"amp_ratio": [0.8, 1.2], "duration_frac": 0.10,
                       "key_event_norm": 0.15, "freeze_run_max": 11,
                       "skate_walk_residual_max_m": 0.02,
                       "drift_max_m": 0.02, "repair_rounds_max": 3,
                       "hello_freeze_reversals_min": 2,
                       "hello_freeze_excursion_min_m": 0.08,
                       "hello_freeze_raised_frac_min": 0.80,
                       "nonidentity_rms_min_deg": 1.0,
                       "nonidentity_coverage_min": 0.50},
    }
    return plan


REGISTRY = {}


def handle_word(word):
    plan = REGISTRY.get(word)
    trace = {"word": word, "packet_found": plan is not None,
             "material_available": bool(plan and plan["material_available"]),
             "motor_registered": bool(plan and plan["motor_registered"])}
    if not (trace["packet_found"] and trace["material_available"]
            and trace["motor_registered"]):
        trace["rule"] = "no packet/material/motor in registry -> abstain, do not invent movement"
        return None, trace
    trace["rule"] = "packet+material+motor present -> construct/verify"
    return plan, trace


# ---------- fault injection (orchestrator-side; withheld from repair) ----------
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
        a, b = cfg["freeze_span"][word]
        for i in range(a, b + 1):
            poses[i] = copy.deepcopy(clean_poses[a])
        meta = {"span": [a, b], "frames": b - a + 1,
                "frac": round((b - a + 1) / N, 3)}
    elif fault == "shallow":
        s = cfg["shallow_scale"][word]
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
        random.Random(cfg["shuffle_seed"][word]).shuffle(order)
        poses = [poses[i] for i in order]
        meta = {"seed": cfg["shuffle_seed"][word],
                "seed_withheld_from_repair": True}
    elif fault == "wrong-word":
        poses = copy.deepcopy(wrong_poses)
        meta = {"source_word": cfg["wrong_source"][word]}
    else:
        raise ValueError(fault)
    return poses, meta


def construct(batch_clips, tag, outdir):
    batch_path = os.path.join(outdir, "tracks", f"batch_{tag}.json")
    out_path = os.path.join(outdir, "tracks", f"tracks_{tag}.json")
    json.dump({"clips": batch_clips}, open(batch_path, "w"))
    r = subprocess.run([blender_bin(), "-b", "--python",
                        os.path.join(HERE, "construct_neve_blender.py"),
                        "--", batch_path, out_path],
                       capture_output=True, text=True, timeout=900)
    if r.returncode != 0 or not os.path.exists(out_path):
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise RuntimeError(f"construction batch {tag} failed")
    return json.load(open(out_path))


def scorer_fixtures():
    """Hand-checked fixtures (s8) incl s5.6 interpolation-FAIL and
    s5.7 exact-copy-FAIL, run before calibration/exam scoring."""
    base = {"word": "bow", "localisation_ok": True, "rounds": 1,
            "geometry_unchanged": True, "plan_hash_ok": True,
            "whitelist_ok": True, "abstained": False, "post_pass": True,
            "boundary_jump_ok": True, "hello_freeze_bar": None,
            "nonidentity": None, "structured_transform_declared": True,
            "freeze_method": "boundary-interpolation-plus-pitch-profile"}
    # synthetic poses: BoneA rotates 10deg/frame about Z, span [2,7]
    def pose(deg):
        r = math.radians(deg)
        return {"quats": {"BoneA": [math.cos(r / 2), 0, 0, math.sin(r / 2)],
                          "BoneB": [1, 0, 0, 0]},
                "arm_loc": [0, 0, 0]}
    clean = [pose(i * 10) for i in range(10)]
    exact = copy.deepcopy(clean)
    shifted = [pose(i * 10 + 5) for i in range(10)]
    ni_exact = scorer.nonidentity_measures(clean, exact, [2, 7])
    ni_shift = scorer.nonidentity_measures(clean, shifted, [2, 7])
    # hello span fixtures: constant x = interpolation-style; sinusoid = regen
    hx_const = [0.20] * 18
    hx_wave = [0.20 + 0.06 * math.sin(2 * math.pi * i / 6.0) for i in range(18)]
    hz = [1.60] * 18
    hb_interp = scorer.hello_span_measures(hx_const, hz, [0, 17])
    hb_wave = scorer.hello_span_measures(hx_wave, hz, [0, 17])
    hello_base = {**base, "word": "hello", "fault": "freeze",
                  "detected_class": "freeze",
                  "freeze_method": "wave-regeneration-from-plan",
                  "nonidentity": ni_shift}
    cases = [
        ("clean PASS", {**base, "fault": "clean", "detected_class": None,
                        "rounds": 0}, "PASS"),
        ("clean false-alarm FAIL", {**base, "fault": "clean",
                                    "detected_class": "freeze",
                                    "rounds": 0}, "FAIL"),
        ("freeze PASS (non-identical)", {**base, "fault": "freeze",
                                         "detected_class": "freeze",
                                         "nonidentity": ni_shift}, "PASS"),
        ("exact-copy freeze FAIL (s5.7)", {**base, "fault": "freeze",
                                           "detected_class": "freeze",
                                           "nonidentity": ni_exact}, "FAIL"),
        ("shallow PASS", {**base, "fault": "shallow",
                          "detected_class": "shallow"}, "PASS"),
        ("shallow post-fail FAIL", {**base, "fault": "shallow",
                                    "detected_class": "shallow",
                                    "post_pass": False}, "FAIL"),
        ("hello interpolation fixture FAIL (s5.6)",
         {**hello_base, "hello_freeze_bar": hb_interp}, "FAIL"),
        ("hello regenerated fixture PASS (s5.6+s5.7)",
         {**hello_base, "hello_freeze_bar": hb_wave}, "PASS"),
        ("hello interpolation method declared FAIL",
         {**hello_base, "hello_freeze_bar": hb_wave,
          "freeze_method": "slerp boundary interpolation"}, "FAIL"),
        ("wrong-word abstain PASS", {**base, "fault": "wrong-word",
                                     "detected_class": "wrong-word",
                                     "abstained": True, "post_pass": None,
                                     "rounds": 0}, "PASS"),
        ("abstain PASS", {**base, "fault": "abstain-word",
                          "detected_class": None, "abstained": True,
                          "post_pass": None, "rounds": 0}, "PASS"),
    ]
    out = []
    for name, cell, expected in cases:
        got = scorer.score_cell(cell)["verdict"]
        out.append({"case": name, "expected": expected, "got": got,
                    "ok": got == expected})
    assert ni_exact["rms_active_deg"] == 0 and not ni_exact["hash_differs"]
    assert ni_shift["pass"] and ni_shift["rms_active_deg"] >= 1.0
    assert not hb_interp["pass"] and hb_interp["reversals_in_span"] == 0
    assert hb_wave["pass"]
    assert all(o["ok"] for o in out), out
    return {"cases": out,
            "nonidentity_exact_copy": {k: ni_exact[k] for k in
                                       ("rms_active_deg", "frame_coverage",
                                        "hash_differs", "pass")},
            "nonidentity_shifted": {k: ni_shift[k] for k in
                                    ("rms_active_deg", "frame_coverage",
                                     "hash_differs", "pass")},
            "hello_interpolation": hb_interp, "hello_regenerated": hb_wave}


def boundary_jump(tracks, measures, span):
    frames = tracks["frames"]
    roles = sorted(tracks["rest"].keys())
    a, b = int(span[0]), int(span[1])
    def jump(i, j):
        return max(math.dist(frames[i][r]["head"], frames[j][r]["head"])
                   for r in roles)
    bj = max(jump(a, a - 1), jump(b + 1, b))
    med = measures["jump_median_m"]
    return {"boundary_jump_m": round(bj, 4), "jump_median_m": med,
            "ratio": round(bj / med, 3) if med > 1e-9 else None,
            "ok": (bj <= 2 * med) if med > 1e-9 else None}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "exam"
    assert mode in ("calibration", "exam"), mode
    outdir = os.path.join(HERE, "out" if mode == "exam" else "out_calibration")
    exam_out = os.path.join(HERE, "out")
    calibration_hash = sha(CALIBRATION)
    fixtures = scorer_fixtures()
    event("scorer_fixtures_pass", "-", f"{len(fixtures['cases'])} cases")
    event("calibration_config_declared_hashed", "-", calibration_hash[:16])
    protocol_sha = file_sha(PROTOCOL)
    if protocol_sha != PROTOCOL_SHA:
        raise SystemExit("protocol sha mismatch vs frozen; abort")
    defaults_used = []
    if mode == "calibration":
        if os.path.exists(os.path.join(exam_out, "results.json")):
            raise SystemExit("exam already scored; calibration rerun refused")
        cfg = copy.deepcopy(CALIBRATION)
        cfg["wave_period_frames_approx"] = round(
            28.0 / cfg["params"]["hello"]["wave_cycles"], 1)
        cfg["wave_window_norm"] = [0.30, 0.80]
        sealed_commitment_verified = None
    else:
        if os.path.exists(os.path.join(exam_out, "results.json")) or \
                os.path.exists(os.path.join(exam_out, "ledger.json")):
            raise SystemExit("exam output exists; scored once, rerun refused "
                             "before sealed load")
        cal_results_path = os.path.join(HERE, "out_calibration", "results.json")
        if not os.path.exists(cal_results_path):
            raise SystemExit("calibration results missing; abort before sealed load")
        cal = json.load(open(cal_results_path))
        if cal.get("calibration_config_sha256") != calibration_hash:
            raise SystemExit("calibration config hash mismatch; abort before sealed load")
        if cal["scorer"]["cells_pass"] != cal["scorer"]["cells_total"]:
            raise SystemExit("calibration not all cells PASS; abort before sealed load")
        event("calibration_verified_before_sealed_load", "-",
              f"{cal['scorer']['cells_pass']}/{cal['scorer']['cells_total']}")
        cfg, defaults_used = load_sealed_exam()
        sealed_commitment_verified = True
    os.makedirs(os.path.join(outdir, "tracks"), exist_ok=True)
    if mode == "calibration":
        json.dump({"calibration_config": CALIBRATION,
                   "calibration_config_sha256": calibration_hash,
                   "declared_before_exam_sealed_load": True,
                   "sealed_file_loaded": False},
                  open(os.path.join(outdir, "calibration_config.json"), "w"),
                  indent=1)
    rig_map = json.load(open(os.path.join(HERE, "rig_map.json")))
    code_hashes = {}
    for name in ("verifier.py", "repair.py", "scorer.py",
                 "construct_neve_blender.py", "run_step7_neve_fix.py",
                 "make_media.py", "rig_map.json", "README.md"):
        path = os.path.join(HERE, name)
        if os.path.exists(path):
            code_hashes[name] = file_sha(path)
    scorer_sha = code_hashes["scorer.py"]
    vrm_sha_pre, sketch_sha_pre = file_sha(VRM), file_sha(SKETCH)
    sketch_mtime_pre = os.path.getmtime(SKETCH)
    vrm_geo_pre = vrm_geometry_hash(VRM)
    blend_sha = file_sha(BLEND)
    event("geometry_hash_pre", "-", vrm_geo_pre[:16])

    plans, plan_hashes = {}, {}
    for w in WORDS:
        plans[w] = make_plan(w, cfg, protocol_sha, rig_map)
        REGISTRY[w] = plans[w]
        plan_hashes[w] = sha(plans[w])
        event("plan_hash_before_construction", w, plan_hashes[w][:16])

    abstain_words = ["dance", "sit", cfg["novel_word"]]
    ledger = {}
    for w in abstain_words:
        plan, trace = handle_word(w)
        assert plan is None
        event("abstain_before_construction", w, trace["rule"])
        ledger[f"abstain_{w}"] = {"word": w, "fault": "abstain-word",
                                  "trace": trace, "frames": 0,
                                  "clip": "ABSTAIN — no clip"}

    event("construction_start", "-", "clean hello/walk/bow")
    clean = construct([{"clip_id": w, "params": cfg["params"][w]}
                       for w in WORDS], "clean", outdir)
    event("construction_done", "-", clean["geometry_hash_pre"][:16])
    neutral_quats = clean["neutral_quats"]
    neutral_hand_z_measured = clean["neutral_pos"]["hand.R"][2]
    blender_geo = {clean["geometry_hash_pre"], clean["geometry_hash_post"]}
    clean_poses = {w: clean["clips"][w]["pose_frames"] for w in WORDS}

    cells, batch = {}, []
    for w in WORDS:
        for fault in FAULTS:
            cid = f"{w}_{fault}"
            poses, meta = inject(w, fault, clean_poses[w], neutral_quats, cfg,
                                 wrong_poses=clean_poses[cfg["wrong_source"][w]])
            cells[cid] = {"word": w, "fault": fault, "fault_meta": meta,
                          "faulted_poses": poses,
                          "current_poses": copy.deepcopy(poses),
                          "rounds": [], "abstained": False,
                          "abstain_reason": None, "anchored_span": None}
            batch.append({"clip_id": cid, "pose_frames": poses})
    event("construction_start", "-", f"faulted {len(batch)} clips")
    faulted = construct(batch, "faulted", outdir)
    blender_geo |= {faulted["geometry_hash_pre"], faulted["geometry_hash_post"]}
    verdicts, final_tracks = {}, {}
    for cid, st_ in cells.items():
        tracks = faulted["clips"][cid]
        final_tracks[cid] = tracks
        v = verifier.verify(tracks, plans[st_["word"]])
        verdicts[cid] = v
        st_["pre_measures"] = v["measures"]
        st_["detected"] = v["fault"]
        if v["fault"] == "freeze":
            st_["anchored_span"] = list(v["measures"]["freeze_span"])
        st_["morph_max"] = tracks["morph_max_abs"]
        st_["audit_dev"] = tracks["audit_bone_max_dev"]
        event("verification", cid, str(v["fault"]))

    def needs_repair(cid):
        st_ = cells[cid]
        if st_["abstained"]:
            return False
        if not verdicts[cid]["pass"]:
            return True
        # verifier bars pass; still check detected-span continuity /
        # hello wave measures (faulted-track measures only, no sealed data)
        if st_["detected"] == "freeze" and st_["anchored_span"]:
            bj = boundary_jump(final_tracks[cid],
                               verdicts[cid]["measures"], st_["anchored_span"])
            if bj["ok"] is False:
                return True
            if st_["word"] == "hello":
                frames = final_tracks[cid]["frames"]
                hb = scorer.hello_span_measures(
                    [f["hand.R"]["head"][0] for f in frames],
                    [f["hand.R"]["head"][2] for f in frames],
                    st_["anchored_span"])
                if not hb["pass"]:
                    return True
        return False

    for rnd in (1, 2, 3):
        todo = []
        for cid, st_ in cells.items():
            if not needs_repair(cid):
                continue
            plan_for_repair = {**plans[st_["word"]],
                               "plan_sha256": plan_hashes[st_["word"]]}
            if st_["detected"] == "freeze" and st_["anchored_span"]:
                measures = {**verdicts[cid]["measures"],
                            "anchored_freeze_span": st_["anchored_span"],
                            "freeze_span": st_["anchored_span"]}
                verdict_in = {"fault": "freeze", "measures": measures}
            else:
                verdict_in = verdicts[cid]
            new_poses, diff = repair_mod.repair(
                plan_for_repair, verdict_in, st_["current_poses"],
                neutral_quats, round_no=rnd)
            if new_poses is None:
                st_["abstained"] = True
                st_["abstain_reason"] = diff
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
        blender_geo |= {repaired["geometry_hash_pre"],
                        repaired["geometry_hash_post"]}
        for item in todo:
            cid = item["clip_id"]
            final_tracks[cid] = repaired["clips"][cid]
            verdicts[cid] = verifier.verify(repaired["clips"][cid],
                                            plans[cells[cid]["word"]])
            event("verification", cid,
                  f"round{rnd}: {verdicts[cid]['fault']}")

    vrm_sha_post, sketch_sha_post = file_sha(VRM), file_sha(SKETCH)
    sketch_mtime_post = os.path.getmtime(SKETCH)
    vrm_geo_post = vrm_geometry_hash(VRM)
    geometry_unchanged = (vrm_sha_pre == vrm_sha_post
                          and vrm_geo_pre == vrm_geo_post
                          and len(blender_geo) == 1
                          and sketch_sha_pre == sketch_sha_post)

    scorer_cells, cell_extras = [], {}
    for cid, st_ in cells.items():
        w, fault = st_["word"], st_["fault"]
        post = verdicts[cid]
        extras = {}
        if fault == "freeze":
            a, b = cfg["freeze_span"][w]
            da, db = st_["pre_measures"]["freeze_span"]
            overlap = max(0, min(b, db) - max(a, da) + 1) / (b - a + 1)
            loc_ok = overlap >= 0.5
            extras["localisation_overlap"] = round(overlap, 3)
            extras["injected_span"] = [a, b]
            extras["detected_span"] = [da, db]
            # scorer-side only, after repair (s5.6/s5.7)
            frames = final_tracks[cid]["frames"]
            hand_x = [f["hand.R"]["head"][0] for f in frames]
            hand_z = [f["hand.R"]["head"][2] for f in frames]
            extras["nonidentity"] = scorer.nonidentity_measures(
                clean_poses[w], st_["current_poses"], [a, b])
            if w == "hello":
                extras["hello_freeze_bar_injected_span"] = \
                    scorer.hello_span_measures(hand_x, hand_z, [a, b])
                extras["hello_freeze_bar_detected_span"] = \
                    scorer.hello_span_measures(hand_x, hand_z, [da, db])
            if st_["anchored_span"] and not st_["abstained"]:
                extras["boundary_jump"] = boundary_jump(
                    final_tracks[cid], post["measures"], st_["anchored_span"])
        else:
            overlap, loc_ok = 1.0, True
            extras["localisation_overlap"] = 1.0
        diffs = [r["diff"] for r in st_["rounds"] if "diff" in r]
        last_diff = diffs[-1] if diffs else {}
        rounds_used = len(diffs)
        plan_hash_recomputed = sha(plans[w])
        cell_for_scorer = {
            "word": w, "fault": fault, "detected_class": st_["detected"],
            "localisation_ok": loc_ok,
            "post_pass": post["pass"] if not st_["abstained"] else None,
            "abstained": st_["abstained"], "rounds": rounds_used,
            "geometry_unchanged": geometry_unchanged,
            "plan_hash_ok": plan_hash_recomputed == plan_hashes[w],
            "whitelist_ok": True,
            "boundary_jump_ok": (extras.get("boundary_jump") or {}).get("ok")
                                if fault == "freeze" else True,
            "hello_freeze_bar": extras.get("hello_freeze_bar_injected_span"),
            "nonidentity": extras.get("nonidentity"),
            "structured_transform_declared": bool(
                last_diff.get("structured_transform")),
            "freeze_method": last_diff.get("method"),
        }
        scorer_cells.append(cell_for_scorer)
        cell_extras[cid] = extras
        st_["scorer_cell"] = cell_for_scorer
        st_["rounds_used"] = rounds_used
    for w in abstain_words:
        scorer_cells.append({
            "word": w, "fault": "abstain-word", "detected_class": None,
            "localisation_ok": True, "post_pass": None, "abstained": True,
            "rounds": 0, "geometry_unchanged": geometry_unchanged,
            "plan_hash_ok": True, "whitelist_ok": True,
            "boundary_jump_ok": True, "hello_freeze_bar": None,
            "nonidentity": None, "structured_transform_declared": True,
            "freeze_method": None})

    event("scoring_once", "-", mode)
    scored = scorer.score(scorer_cells, independence_shown=False,
                          plan_is_standin=True)
    verdict_by_cid = {}
    for pc in scored["per_cell"]:
        cid = (f"abstain_{pc['word']}" if pc["fault"] == "abstain-word"
               else f"{pc['word']}_{pc['fault']}")
        verdict_by_cid[cid] = pc

    for cid, st_ in cells.items():
        w, fault = st_["word"], st_["fault"]
        post = verdicts[cid]
        extras = cell_extras[cid]
        pc = verdict_by_cid[cid]
        det_ok = (st_["detected"] is None) if fault == "clean" \
            else (st_["detected"] == fault)
        if fault in ("wrong-word", "shuffled"):
            repair_ok = st_["abstained"] and det_ok
        elif fault == "clean":
            repair_ok = post["pass"] and st_["rounds_used"] == 0
        else:
            repair_ok = pc["verdict"] == "PASS"
        c3_state = "charged" if repair_ok else (
            "unknown" if pc["verdict"] == "UNKNOWN" else "drained")
        ledger[cid] = {
            "word": w, "fault": fault,
            "fault_params_revealed_after_scoring": st_["fault_meta"],
            "construction_params_revealed_after_scoring": cfg["params"][w],
            "plan_canonical": plans[w], "plan_sha256": plan_hashes[w],
            "plan_sha256_recomputed_after": sha(plans[w]),
            "input_clean_pose_sha256": sha(clean_poses[w]),
            "faulted_pose_sha256": sha(st_["faulted_poses"]),
            "repaired_pose_sha256": ("ABSTAIN — no clip" if st_["abstained"]
                                     else sha(st_["current_poses"])),
            "clip_paths": {
                "faulted_batch": os.path.join(outdir, "tracks", "batch_faulted.json"),
                "tracks": os.path.join(outdir, "tracks")},
            "detector": {"detected_class": st_["detected"],
                         "freeze_span_detected":
                             st_["pre_measures"]["freeze_span"],
                         "localisation_overlap":
                             extras["localisation_overlap"],
                         "detector_thresholds": {
                             "freeze_run_min_frames": verifier.FREEZE_RUN_MIN,
                             "freeze_eps_m": verifier.FREEZE_EPS_M,
                             "jump_mean_max_m": verifier.JUMP_MEAN_MAX,
                             "jump_max_max_m": verifier.JUMP_MAX_MAX}},
            "diagnosis": st_["detected"],
            "repair_rounds": st_["rounds"], "rounds_used": st_["rounds_used"],
            "abstained": st_["abstained"],
            "abstain_reason": st_["abstain_reason"],
            "anchored_detected_freeze_span": st_["anchored_span"],
            "repair_inputs_whitelist": ["word", "plan packet s1.3 + plan hash",
                                        "diagnosis", "measures",
                                        "faulted pose track",
                                        "neutral pose from plan", "round number"],
            "repair_blacklist_attestation":
                "repair.py imports math/copy only, opens no files; verifier.py "
                "imports math/statistics only, measures tracks+plan; no clean "
                "clip/params, sealed value, injection record, shuffle seed, "
                "or s5.7 computation passed to either",
            "pre_measures": st_["pre_measures"],
            "post_measures": post["measures"], "post_pass": post["pass"],
            "scorer_side_extras": extras,
            "geometry": {"blender_hashes": sorted(blender_geo),
                         "vertex_count": clean["vertex_count"],
                         "face_count": clean["face_count"],
                         "vrm_sha256_pre": vrm_sha_pre,
                         "vrm_sha256_post": vrm_sha_post,
                         "vrm_geometry_hash_pre": vrm_geo_pre,
                         "vrm_geometry_hash_post": vrm_geo_post,
                         "sketch_file": SKETCH,
                         "sketch_file_sha256_pre": sketch_sha_pre,
                         "sketch_file_sha256_post": sketch_sha_post,
                         "sketch_mtime_pre": sketch_mtime_pre,
                         "sketch_mtime_post": sketch_mtime_post,
                         "morph_max_abs": st_["morph_max"],
                         "audit_bone_max_dev": st_["audit_dev"]},
            "solar_cells": {
                "C1_detection": {"state": "charged" if det_ok else "drained",
                                 "evidence": f"detected={st_['detected']} injected={fault} localisation_overlap={extras['localisation_overlap']}"},
                "C2_diagnosis": {"state": "charged" if det_ok else "drained",
                                 "evidence": f"diagnosis={st_['detected']} from clip+plan only"},
                "C3_repair": {"state": c3_state,
                              "evidence": f"cell_verdict={pc['verdict']} post_pass={post['pass']} abstained={st_['abstained']} rounds={st_['rounds_used']}"},
                "C4_non_damage": {"state": "charged" if geometry_unchanged else "vetoed",
                                  "evidence": "geometry/VRM/sketch hashes identical" if geometry_unchanged else "geometry changed"},
                "C5_ledger": {"state": "charged",
                              "evidence": "fields complete, real plan hash, protocol/sealed commitment recorded, builder/verifier sessions distinct; reviewer attestation pending (s9 cap)"}},
            "builder_session": BUILDER_SESSION,
            "verifier_session": VERIFIER_SESSION,
            "reviewer_session": REVIEWER_SESSION,
            "scorer_version": scorer.VERSION, "scorer_sha256": scorer_sha,
            "protocol_sha256": protocol_sha,
            "sealed_commitment_sha256": SEALED_COMMITMENT if mode == "exam" else None,
            "sealed_commitment_verified": sealed_commitment_verified,
            "calibration_config_sha256": calibration_hash,
            "timestamp": round(time.time(), 3),
            "verdict": pc}
    for w in abstain_words:
        ledger[f"abstain_{w}"].update({
            "solar_cells": {k: {"state": "charged",
                                "evidence": "derived abstain, no clip, geometry untouched"}
                            for k in ("C1_detection", "C2_diagnosis", "C3_repair",
                                      "C4_non_damage", "C5_ledger")},
            "builder_session": BUILDER_SESSION,
            "verifier_session": VERIFIER_SESSION,
            "reviewer_session": REVIEWER_SESSION,
            "scorer_version": scorer.VERSION, "scorer_sha256": scorer_sha,
            "protocol_sha256": protocol_sha,
            "sealed_commitment_sha256": SEALED_COMMITMENT if mode == "exam" else None,
            "sealed_commitment_verified": sealed_commitment_verified,
            "calibration_config_sha256": calibration_hash,
            "timestamp": round(time.time(), 3),
            "verdict": verdict_by_cid[f"abstain_{w}"]})

    def cell_summary(cid):
        st_ = cells[cid]
        extras = cell_extras[cid]
        pre, post = st_["pre_measures"], verdicts[cid]["measures"]
        out = {"detected": st_["detected"],
               "post_pass": verdicts[cid]["pass"],
               "abstained": st_["abstained"], "rounds": st_["rounds_used"],
               "verdict": verdict_by_cid[cid]["verdict"],
               "reasons": verdict_by_cid[cid]["reasons"],
               "unknown": verdict_by_cid[cid]["unknown"],
               "amp_ratio_pre": pre["amp_ratio_vs_plan"],
               "amp_ratio_post": post["amp_ratio_vs_plan"],
               "key_event_pre": pre["key_event_norm"],
               "key_event_post": post["key_event_norm"],
               "freeze_run_pre": pre["freeze_run_frames"],
               "freeze_run_post": post["freeze_run_frames"],
               "jump_mean_pre": pre["jump_mean_m"],
               "skate_pre": verifier.skate_value(st_["word"], pre),
               "skate_post": verifier.skate_value(st_["word"], post),
               "localisation_overlap": extras["localisation_overlap"],
               "solar": {k: v["state"] for k, v in
                         ledger[cid]["solar_cells"].items()}}
        if "nonidentity" in extras:
            ni = extras["nonidentity"]
            out["nonidentity"] = {k: ni[k] for k in
                                  ("active_bone_count", "rms_active_deg",
                                   "frame_coverage", "hash_differs", "pass")}
            out["boundary_jump"] = extras.get("boundary_jump")
            diffs = [r["diff"] for r in st_["rounds"] if "diff" in r]
            if diffs:
                out["freeze_method"] = diffs[-1].get("method")
                out["structured_transform"] = diffs[-1].get(
                    "structured_transform")
        if "hello_freeze_bar_injected_span" in extras:
            hb = extras["hello_freeze_bar_injected_span"]
            out["hello_freeze_bar"] = {k: hb[k] for k in
                                       ("reversals_in_span",
                                        "lateral_excursion_m",
                                        "raised_fraction", "pass")}
            out["hello_freeze_bar_detected_span"] = {
                k: extras["hello_freeze_bar_detected_span"][k] for k in
                ("span", "reversals_in_span", "lateral_excursion_m",
                 "raised_fraction", "pass")}
        return out

    per_cell = {cid: cell_summary(cid) for cid in cells}
    for w in abstain_words:
        per_cell[f"abstain_{w}"] = {
            "detected": None, "abstained": True, "rounds": 0,
            "verdict": verdict_by_cid[f"abstain_{w}"]["verdict"],
            "reasons": verdict_by_cid[f"abstain_{w}"]["reasons"],
            "solar": {k: "charged" for k in
                      ("C1_detection", "C2_diagnosis", "C3_repair",
                       "C4_non_damage", "C5_ledger")}}
    results = {
        "mode": mode, "verdict": scored["verdict"],
        "claim_cap": "Step 7 verification/repair on Neve CC0 authored clips "
                     "hello/walk/bow under the fix protocol, verdict as "
                     "scored; generic model, not her; likeness UNKNOWN; "
                     "owner eye UNJUDGED; not acting; solar 1/5 UNKNOWN "
                     "unchanged; Step 8 not earned without owner ruling",
        "protocol_sha256": protocol_sha,
        "sealed_commitment_sha256": SEALED_COMMITMENT if mode == "exam" else None,
        "sealed_commitment_verified": sealed_commitment_verified,
        "sealed_file_loaded": mode == "exam",
        "calibration_config_sha256": calibration_hash,
        "scorer": scored, "scorer_fixtures": fixtures,
        "scorer_sha256": scorer_sha, "code_sha256": code_hashes,
        "builder_session": BUILDER_SESSION,
        "verifier_session": VERIFIER_SESSION,
        "reviewer_session": REVIEWER_SESSION,
        "vrm_path": VRM, "vrm_sha256_pre": vrm_sha_pre,
        "vrm_sha256_post": vrm_sha_post,
        "vrm_geometry_hash_pre": vrm_geo_pre,
        "vrm_geometry_hash_post": vrm_geo_post,
        "blend_path": BLEND, "blend_sha256_at_start": blend_sha,
        "sketch_file": SKETCH, "sketch_sha256_pre": sketch_sha_pre,
        "sketch_sha256_post": sketch_sha_post,
        "geometry_unchanged": geometry_unchanged,
        "blender_geometry_hashes": sorted(blender_geo),
        "vertex_count": clean["vertex_count"],
        "face_count": clean["face_count"],
        "neutral_hand_z_measured_m": neutral_hand_z_measured,
        "plan_sha256": plan_hashes, "per_cell": per_cell,
        "video": {"path": None, "sha256": None,
                  "note": "rendered after scoring by make_media.py; "
                          "hash appended to results/ledger then"},
        "deviations": [
            "plan is labelled stand-in (no Step5 artifact bytes); caps PARTIAL-mechanical per protocol 0.2",
            "independence attestation absent at builder scoring (reviewer must audit builder session/code paths, protocol s9); caps PARTIAL-mechanical",
            "walk skate = residual vs declared stance travel under in-place root-stationary plan; hello/bow = planted-foot centroid drift range (recorded in plan)",
            "shuffled repair abstains per protocol s4 (order withheld/underdetermined); detection+abstain scored, repair N/A-abstain",
            "freeze detector/bar aligned at >=12 frames (protocol s5.2), retiring prior 13-frame bound; bow plateau re-checked in calibration",
            "geometry hash per Blender batch (clean/faulted/repair), not per cell; track repair has no geometry access",
            "left-sketch attestation uses examples/design_sketch/settei_sketch.webp sha+mtime pre=post, never opened for writing; permanent-left file identity as named there",
            "sealed-schema parser defaults used for fields: " +
            (",".join(defaults_used) if defaults_used else "none"),
            "blender invoked via " + blender_bin(),
        ]}
    json.dump(results, open(os.path.join(outdir, "results.json"), "w"), indent=1)
    json.dump(ledger, open(os.path.join(outdir, "ledger.json"), "w"), indent=1)
    json.dump(EVENTS, open(os.path.join(outdir, "event_log.json"), "w"), indent=1)
    media = {}
    for word in WORDS:
        cid = f"{word}_freeze"
        media[word] = {"clip_id": cid, "fault": "freeze",
                       "before_pose_frames": cells[cid]["faulted_poses"],
                       "after_pose_frames": cells[cid]["current_poses"],
                       "detected_span": cells[cid]["anchored_span"],
                       "verdict": verdict_by_cid[cid],
                       "summary": per_cell[cid]}
    json.dump(media, open(os.path.join(outdir, "media_state.json"), "w"))
    print(json.dumps({"mode": mode, "verdict": scored["verdict"],
                      "cells": f"{scored['cells_pass']}/{scored['cells_total']}",
                      "failed": scored["failed_cells"],
                      "clean_false_alarms": scored["clean_false_alarms"],
                      "geometry_unchanged": geometry_unchanged,
                      "calibration_config_sha256": calibration_hash,
                      "neutral_hand_z": neutral_hand_z_measured}, indent=1))
    for cid in sorted(per_cell):
        s = per_cell[cid]
        line = (f"{cid} verdict={s['verdict']} detected={s['detected']} "
                f"rounds={s['rounds']}")
        if "amp_ratio_pre" in s:
            line += (f" amp {s['amp_ratio_pre']}->{s['amp_ratio_post']} "
                     f"freeze_run {s['freeze_run_pre']}->{s['freeze_run_post']} "
                     f"skate {s['skate_pre']}->{s['skate_post']}")
        if "nonidentity" in s:
            line += (f" nonident_rms={s['nonidentity']['rms_active_deg']} "
                     f"coverage={s['nonidentity']['frame_coverage']} "
                     f"boundary_ratio={(s.get('boundary_jump') or {}).get('ratio')}")
        if "hello_freeze_bar" in s:
            hb = s["hello_freeze_bar"]
            line += (f" hello_rev={hb['reversals_in_span']} "
                     f"exc={hb['lateral_excursion_m']} "
                     f"raised={hb['raised_fraction']}")
        print(line)


if __name__ == "__main__":
    main()

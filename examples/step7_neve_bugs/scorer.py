"""Step7 Neve bug-fix scorer v3.0.0 (protocol 5, 6, 12).

Recomputes every bar from numeric evidence: loads faulted/repaired
track files named in the evidence, recomputes amplitude/key-event/
freeze-run/skate/boundary/jump/hello-span measures, localisation
from detected_span vs the scorer-side injected range, segment
hashes and serving-bone RMS/coverage from scorer-side clean poses,
whitelist/geometry/abstain from evidence lists/hashes/listings.
Evidence containing any *_ok / *_pass / *_verified / localisation*
key at any depth is rejected (cell FAIL). No precomputed pass
boolean is trusted; hash_differs is required and verified for
freeze/shuffled/shallow/foot-skate. Exact 21-cell set verified.
A scorer bug found after scoring burns the run: no rescore-to-pass.
"""
import hashlib
import json
import math
import os
import statistics as st

VERSION = "3.0.0"
WORDS = ("hello", "walk", "bow")
CELL_IDS = [
    "hello_freeze", "hello_shallow", "hello_foot-skate",
    "hello_wrong-word", "hello_shuffled", "hello_clean",
    "walk_freeze", "walk_shallow", "walk_foot-skate",
    "walk_wrong-word", "walk_shuffled", "walk_clean",
    "bow_freeze", "bow_shallow", "bow_foot-skate",
    "bow_wrong-word", "bow_shuffled", "bow_clean",
    "dance_abstain-word", "sit_abstain-word", "novel_abstain-word",
]
EVIDENCE_KEYS = {
    "cell_id", "word", "fault_class", "detected_class", "detected_span",
    "rounds_used", "repair_method", "transform_params", "entry_trace",
    "whitelist_input_keys", "repair_imports", "repair_file_opens",
    "verifier_imports", "verifier_file_opens", "geometry_hash_before",
    "geometry_hash_after", "geometry_snapshot_seq_before",
    "geometry_snapshot_seq_after", "vertex_count_before",
    "vertex_count_after", "face_count_before", "face_count_after",
    "vrm_sha256_before", "vrm_sha256_after", "plan_sha256",
    "input_clip_sha256", "faulted_clip_sha256", "repaired_clip_sha256",
    "faulted_track_path", "repaired_track_path", "frames_out",
    "clip_path", "output_dir_files", "clean_segment_sha256",
    "repaired_segment_sha256", "hash_differs", "measures",
}
MEASURE_KEYS = {
    "amplitude_ratio_pre", "amplitude_ratio_post", "key_event_norm_pre",
    "key_event_norm_post", "duration_ratio_post", "freeze_run_pre",
    "freeze_run_post", "skate_m_pre", "skate_m_post",
    "boundary_jump_ratio_post", "jump_mean_faulted", "reversals_in_span",
    "lateral_excursion_m_in_span", "raised_fraction_in_span",
    "rms_active_deg", "frame_coverage", "active_bones",
}
ALLOWED_INPUT_KEYS = {
    "word", "plan_packet", "plan_sha256", "detector_output", "diagnosis",
    "measures", "faulted_pose_track", "neutral_pose", "round_no",
}
REPAIRABLE = ("freeze", "shallow", "foot-skate", "shuffled")
PITCH_ROLES = ["spine", "chest", "upper_chest", "neck", "head"]
N_FRAMES = 57
FPS = 24


def _sha_obj(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True).encode()).hexdigest()


def _is_hex64(v):
    return isinstance(v, str) and len(v) == 64 and all(
        c in "0123456789abcdef" for c in v)


def _forbidden_keys(obj, path=""):
    bad = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k.endswith("_ok") or k.endswith("_pass") \
                    or k.endswith("_verified") \
                    or k.startswith("localisation"):
                bad.append(path + "/" + k)
            bad.extend(_forbidden_keys(v, path + "/" + k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            bad.extend(_forbidden_keys(v, "%s[%d]" % (path, i)))
    return bad


# ---- measure recomputation from role tracks (scorer's own code) ----
def _series(frames, role, axis):
    return [f[role]["head"][axis] for f in frames]


def _corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a)
                    * sum((y - mb) ** 2 for y in b))
    return num / den if den > 1e-12 else 0.0


def reversals(xs, prominence=0.015):
    if len(xs) < 3:
        return 0
    count, direction, anchor, extreme = 0, 0, xs[0], xs[0]
    for x in xs[1:]:
        if direction == 0:
            if x - anchor >= prominence:
                direction, extreme = 1, x
            elif anchor - x >= prominence:
                direction, extreme = -1, x
        elif direction == 1:
            extreme = max(extreme, x)
            if extreme - x >= prominence:
                count, direction, extreme = count + 1, -1, x
        else:
            extreme = min(extreme, x)
            if x - extreme >= prominence:
                count, direction, extreme = count + 1, 1, x
    return count


def _centroid_norm(values, frac=0.95):
    peak = max(values)
    idx = [i for i, v in enumerate(values) if v >= frac * peak]
    return st.mean(idx) / (len(values) - 1) if idx and len(values) > 1 \
        else None


def measure_track(tracks, plan):
    frames, rest = tracks["frames"], tracks["rest"]
    roles = sorted(rest.keys())
    n = len(frames)
    jumps, freeze_run, run = [], 0, 1
    for i in range(1, n):
        j = max(math.dist(frames[i][r]["head"], frames[i - 1][r]["head"])
                for r in roles)
        jumps.append(j)
        if j < 0.0002:
            run += 1
            freeze_run = max(freeze_run, run)
        else:
            run = 1
    hand_z, hand_x = _series(frames, "hand.R", 2), _series(frames, "hand.R", 0)
    raised_x = [x for x, z in zip(hand_x, hand_z) if z >= 1.50]
    pitch = []
    for f in frames:
        total = 0.0
        for r in PITCH_ROLES:
            w, x, y, z = f[r]["local_quat"]
            total += math.degrees(2.0 * math.atan2(x, w))
        pitch.append(-total)
    foot_y = {s: _series(frames, "foot." + s, 1) for s in "LR"}
    foot_z = {s: _series(frames, "foot." + s, 2) for s in "LR"}
    ankle_rest_z = rest["foot.L"][2]
    declared = plan["declared_stance_speed_m_per_s"] \
        if plan["word"] == "walk" else None
    stance_phases, residuals = 0, []
    for s in "LR":
        ys, zs = foot_y[s], foot_z[s]
        contact = [zs[i] <= ankle_rest_z + 0.015
                   and (i == 0 or ys[i] < ys[i - 1]) for i in range(n)]
        seg, segs = [], []
        for i, c in enumerate(contact):
            if c:
                seg.append(i)
            elif seg:
                segs.append(seg)
                seg = []
        if seg:
            segs.append(seg)
        for seg in segs:
            if len(seg) >= 3 and seg[-1] > seg[0]:
                stance_phases += 1
                if declared is not None:
                    travel = ys[seg[0]] - ys[seg[-1]]
                    dt = (seg[-1] - seg[0]) / FPS
                    residuals.append(abs(travel - declared * dt))
    centroid_y = [(foot_y["L"][i] + foot_y["R"][i]) / 2 for i in range(n)]
    separation = [abs(foot_y["L"][i] - foot_y["R"][i]) for i in range(n)]
    hello_amp = max(hand_z) - plan["neutral_hand_height_m"]
    bow_amp = max(pitch)
    walk_amp = min(max(foot_y[s]) - min(foot_y[s]) for s in "LR")
    amp = {"hello": hello_amp, "bow": bow_amp, "walk": walk_amp}[plan["word"]]
    key = {"hello": _centroid_norm(hand_z), "bow": _centroid_norm(pitch),
           "walk": _centroid_norm(separation)}[plan["word"]]
    skate = (max(residuals) if residuals else None) \
        if plan["word"] == "walk" \
        else max(centroid_y) - min(centroid_y)
    return {
        "frames": n,
        "amplitude_ratio": amp / plan["amplitude_target"],
        "key_event_norm": key,
        "freeze_run": freeze_run,
        "skate_m": skate,
        "jump_mean": st.mean(jumps) if jumps else 0.0,
        "jump_max": max(jumps) if jumps else 0.0,
        "jump_median": st.median(jumps) if jumps else 0.0,
        "peak_hand_z": max(hand_z),
        "reversals_raised": reversals(raised_x),
        "end_hand_z": hand_z[-1],
        "peak_pitch_deg": bow_amp,
        "head_forward_m": max(_series(frames, "head", 1)) - rest["head"][1],
        "end_pitch_deg": abs(pitch[-1]),
        "foot_y_range_min": walk_amp,
        "foot_height_corr": _corr(foot_z["L"], foot_z["R"]),
        "stance_phases": stance_phases,
        "hand_x": hand_x, "hand_z": hand_z,
        "signature": {
            "hello": max(hand_z) >= 1.55 and reversals(raised_x) >= 3,
            "bow": bow_amp >= 35.0
            and max(_series(frames, "head", 1)) - rest["head"][1] > 0.05,
            "walk": walk_amp >= 0.30
            and _corr(foot_z["L"], foot_z["R"]) < 0
            and max(hand_z) < 1.30 and bow_amp < 20.0},
    }


def _ang_deg(q1, q2):
    def norm(q):
        n = math.sqrt(sum(v * v for v in q)) or 1.0
        return [v / n for v in q]
    q1, q2 = norm(q1), norm(q2)
    dot = min(1.0, abs(sum(x * y for x, y in zip(q1, q2))))
    return math.degrees(2.0 * math.acos(dot))


def segment_hash(pose_frames, span):
    a, b = int(span[0]), int(span[1])
    seg = [{"quats": pose_frames[i]["quats"],
            "arm_loc": pose_frames[i]["arm_loc"]} for i in range(a, b + 1)]
    return _sha_obj(seg)


def nonidentity(clean_poses, repaired_poses, span, serving_bones):
    a, b = int(span[0]), int(span[1])
    sq, covered = [], 0
    frame_deg = 1.0 if b - a + 1 < N_FRAMES else 0.5
    for i in range(a, b + 1):
        diffs = [_ang_deg(repaired_poses[i]["quats"][bone],
                          clean_poses[i]["quats"][bone])
                 for bone in serving_bones]
        sq.extend(d * d for d in diffs)
        if max(diffs) >= frame_deg:
            covered += 1
    return {"rms_active_deg": math.sqrt(sum(sq) / len(sq)) if sq else None,
            "frame_coverage": covered / (b - a + 1)}


def boundary_ratio(tracks, fault_class, span):
    """Freeze: boundary step / median jump (protocol 5.2 exact).
    Shuffled: max jump / 75th-percentile jump, declared before
    scoring: max/median fails even clean hello (3.08) and bow (2.58)
    in prior seen material, so the median denominator cannot be the
    shuffled continuity bar; p75 keeps seam detection (a seam twice
    the typical large jump fails) while clean clips pass (<=1.44).
    Jump mean/max detector bars also apply post-repair."""
    frames = tracks["frames"]
    roles = sorted(tracks["rest"].keys())
    jumps = [max(math.dist(frames[i][r]["head"], frames[i - 1][r]["head"])
                 for r in roles) for i in range(1, len(frames))]
    med = st.median(jumps) if jumps else 0.0
    if med <= 1e-9:
        return None
    if fault_class == "freeze":
        a, b = int(span[0]), int(span[1])
        bj = max(max(math.dist(frames[a][r]["head"],
                               frames[a - 1][r]["head"]) for r in roles),
                 max(math.dist(frames[b + 1][r]["head"],
                               frames[b][r]["head"]) for r in roles))
        return bj / med
    ordered = sorted(jumps)
    p75 = ordered[int(0.75 * len(ordered))]
    return max(jumps) / p75 if p75 > 1e-9 else None


def _close(claim, recomputed, tol):
    if claim is None or recomputed is None:
        return claim is None and recomputed is None
    return abs(float(claim) - float(recomputed)) <= tol


def score_cell(ev, ctx):
    """ev: evidence dict (protocol 2.4). ctx: scorer-side context for
    this cell: word, fault_class, injected_range, plan (packet object),
    plan_sha256, clean_poses (or None), baseline, base_dir,
    output_dir_files, entry_point, rule_id."""
    reasons, unknown = [], []
    cid = ev["cell_id"] if isinstance(ev, dict) and "cell_id" in ev else "?"
    if not isinstance(ev, dict) or set(ev.keys()) != EVIDENCE_KEYS:
        got = sorted(ev.keys()) if isinstance(ev, dict) else []
        return {"cell_id": cid, "verdict": "FAIL",
                "reasons": ["evidence key set mismatch: %s" % got],
                "unknown": [], "solar": {}, "recomputed": {}}
    bad = _forbidden_keys(ev)
    if bad:
        reasons.append("trusted-boolean/localisation key in evidence: %s"
                       % bad)
    word, fault = ctx["word"], ctx["fault_class"]
    if ev["word"] != word or ev["fault_class"] != fault:
        reasons.append("evidence word/fault %r/%r != expected %r/%r"
                       % (ev["word"], ev["fault_class"], word, fault))
    if set(ev["measures"].keys()) != MEASURE_KEYS:
        reasons.append("measures key set mismatch")
    # entry trace
    trace = ev["entry_trace"]
    if set(trace.keys()) != {"entry_point", "rule_id", "packet_found",
                             "motor_available", "material_available",
                             "decision"}:
        reasons.append("entry_trace key set mismatch")
    elif trace["entry_point"] != ctx["entry_point"] \
            or trace["rule_id"] != ctx["rule_id"]:
        reasons.append("entry_trace entry_point/rule_id differs from "
                       "in-scope words")
    # whitelist / imports / file opens
    if not set(ev["whitelist_input_keys"]) <= ALLOWED_INPUT_KEYS:
        reasons.append("whitelist_input_keys outside allowed set: %s"
                       % ev["whitelist_input_keys"])
    if fault in REPAIRABLE and not ev["whitelist_input_keys"]:
        reasons.append("whitelist_input_keys empty for repaired cell")
    if not set(ev["repair_imports"]) <= {"math", "copy"}:
        reasons.append("repair_imports outside {math,copy}: %s"
                       % ev["repair_imports"])
    if not set(ev["verifier_imports"]) <= {"math", "statistics"}:
        reasons.append("verifier_imports outside {math,statistics}: %s"
                       % ev["verifier_imports"])
    if ev["repair_file_opens"] or ev["verifier_file_opens"]:
        reasons.append("repair/verifier file opens non-empty (veto)")
    # geometry per cell
    base = ctx["baseline"]
    geo_ok = (ev["geometry_hash_before"] == ev["geometry_hash_after"]
              == base["geometry_hash"]
              and ev["vertex_count_before"] == ev["vertex_count_after"]
              == base["vertex_count"]
              and ev["face_count_before"] == ev["face_count_after"]
              == base["face_count"]
              and ev["vrm_sha256_before"] == ev["vrm_sha256_after"]
              == base["vrm_sha256"]
              and ev["geometry_snapshot_seq_before"]
              < ev["geometry_snapshot_seq_after"])
    if not geo_ok:
        reasons.append("per-cell geometry snapshot mismatch (veto)")
    # rounds
    if not isinstance(ev["rounds_used"], int) \
            or isinstance(ev["rounds_used"], bool) \
            or ev["rounds_used"] < 0 or ev["rounds_used"] > 3:
        reasons.append("rounds_used %r outside [0,3]" % ev["rounds_used"])
    # plan hash
    if fault != "abstain-word" and ev["plan_sha256"] != ctx["plan_sha256"]:
        reasons.append("plan_sha256 mismatch (veto)")
    # output listing claim
    if sorted(ev["output_dir_files"]) != sorted(ctx["output_dir_files"]):
        reasons.append("output_dir_files listing mismatch")

    plan = ctx["plan"]
    serving = list(plan["serving_bones"]) if plan is not None else []
    m = ev["measures"]
    if m["active_bones"] != serving:
        reasons.append("active_bones %r != plan serving_bones %r"
                       % (m["active_bones"], serving))
    recomputed = {}

    # detection + computed localisation
    expected_detected = {"clean": "none",
                         "abstain-word": "abstain-word"}.get(fault, fault)
    if ev["detected_class"] != expected_detected:
        reasons.append("detected_class %r != injected %r"
                       % (ev["detected_class"], expected_detected))
    if fault in ("clean", "abstain-word"):
        if ev["detected_span"] is not None:
            reasons.append("detected_span must be null for %s" % fault)
    else:
        span = ev["detected_span"]
        if not (isinstance(span, list) and len(span) == 2
                and all(isinstance(x, int) and not isinstance(x, bool)
                        for x in span)):
            reasons.append("detected_span missing/invalid for fault cell")
        else:
            inj = ctx["injected_range"]
            overlap = max(0, min(span[1], inj[1])
                          - max(span[0], inj[0]) + 1) / (inj[1] - inj[0] + 1)
            recomputed["localisation_overlap"] = round(overlap, 4)
            if overlap < 0.50:
                reasons.append("localisation overlap %.3f < 0.50" % overlap)
            if fault == "freeze" and span[1] - span[0] + 1 \
                    > inj[1] - inj[0] + 1 + 8:
                reasons.append("freeze detected length exceeds injected+8")

    def load_track(path):
        if path is None:
            return None
        full = os.path.join(ctx["base_dir"], path)
        if not os.path.exists(full):
            reasons.append("track file missing: %s" % path)
            return None
        with open(full) as fh:
            return json.load(fh)

    faulted = load_track(ev["faulted_track_path"]) \
        if ev["faulted_track_path"] is not None else None
    repaired = load_track(ev["repaired_track_path"]) \
        if ev["repaired_track_path"] is not None else None

    def check_measures(pre, post, extra):
        pairs = [
            ("amplitude_ratio_pre", pre["amplitude_ratio"] if pre else None, 1e-3),
            ("key_event_norm_pre", pre["key_event_norm"] if pre else None, 1e-3),
            ("freeze_run_pre", pre["freeze_run"] if pre else None, 0),
            ("skate_m_pre", pre["skate_m"] if pre else None, 1e-3),
            ("jump_mean_faulted", pre["jump_mean"] if pre else None, 1e-3),
            ("amplitude_ratio_post", post["amplitude_ratio"] if post else None, 1e-3),
            ("key_event_norm_post", post["key_event_norm"] if post else None, 1e-3),
            ("freeze_run_post", post["freeze_run"] if post else None, 0),
            ("skate_m_post", post["skate_m"] if post else None, 1e-3),
            ("duration_ratio_post",
             post["frames"] / N_FRAMES if post else None, 1e-3),
        ]
        for key, val, tol in pairs:
            if not _close(m[key], val, tol):
                reasons.append("measure claim %s=%r != recomputed %r"
                               % (key, m[key], val))
        for key, val, tol in extra:
            if not _close(m[key], val, tol):
                reasons.append("measure claim %s=%r != recomputed %r"
                               % (key, m[key], val))

    def post_bars(post):
        tol = plan["tolerances"]
        if not (tol["amplitude_ratio_min"] <= post["amplitude_ratio"]
                <= tol["amplitude_ratio_max"]):
            reasons.append("post amplitude ratio %.4f outside [0.80,1.20]"
                           % post["amplitude_ratio"])
        if not (tol["duration_ratio_min"] <= post["frames"] / N_FRAMES
                <= tol["duration_ratio_max"]):
            reasons.append("post duration ratio outside [0.90,1.10]")
        if post["key_event_norm"] is None or abs(
                post["key_event_norm"] - plan["key_event_norm_time"]) \
                > tol["key_event_norm_tolerance"]:
            reasons.append("post key event outside +-0.15")
        if post["freeze_run"] > tol["freeze_run_max_frames"]:
            reasons.append("post freeze run %d > 11" % post["freeze_run"])
        if post["skate_m"] is None or post["skate_m"] >= tol["skate_max_m"]:
            reasons.append("post skate %r >= 0.02 m" % post["skate_m"])
        if post["jump_mean"] > 0.080 or post["jump_max"] > 0.22:
            reasons.append("post continuity jump mean/max too high")
        if not post["signature"][word]:
            reasons.append("post signature does not match word")
        if word == "hello":
            if post["reversals_raised"] < 3:
                reasons.append("post hello reversals_raised < 3")
            if abs(post["end_hand_z"]
                   - plan["neutral_hand_height_m"]) > 0.15:
                reasons.append("post hello end hand height off neutral")
        elif word == "bow":
            if post["head_forward_m"] <= 0.05:
                reasons.append("post bow head not forward")
            if post["end_pitch_deg"] > 8.0:
                reasons.append("post bow end pitch > 8 deg")
        elif word == "walk":
            if post["foot_height_corr"] >= 0 or post["stance_phases"] < 2:
                reasons.append("post walk gait signature fail")

    if fault == "abstain-word":
        if trace["decision"] != "abstain" or trace["packet_found"] \
                or trace["motor_available"]:
            reasons.append("abstain entry_trace not derived-abstain")
        if ev["frames_out"] != 0 or ev["clip_path"] is not None:
            reasons.append("abstain word constructed a clip (veto)")
        if ev["input_clip_sha256"] is not None \
                or ev["faulted_clip_sha256"] is not None \
                or ev["repaired_clip_sha256"] is not None:
            reasons.append("abstain hashes must be null")
        if ev["faulted_track_path"] is not None \
                or ev["repaired_track_path"] is not None:
            reasons.append("abstain track paths must be null")
        if ev["hash_differs"] is not None \
                or ev["clean_segment_sha256"] is not None \
                or ev["repaired_segment_sha256"] is not None:
            reasons.append("abstain segment hashes/hash_differs must be null")
        clip_files = [f for f in ev["output_dir_files"]
                      if f == word or f.startswith(word + "_")
                      or f.startswith(word + ".")]
        if clip_files:
            reasons.append("abstain clip/track file in output listing: %s"
                           % clip_files)
        if ev["rounds_used"] != 0 or ev["transform_params"]:
            reasons.append("abstain rounds/transform must be 0/empty")
        check_measures(None, None, [
            ("boundary_jump_ratio_post", None, 1e-3),
            ("reversals_in_span", None, 0),
            ("lateral_excursion_m_in_span", None, 1e-3),
            ("raised_fraction_in_span", None, 1e-3),
            ("rms_active_deg", None, 1e-2), ("frame_coverage", None, 1e-3)])
    else:
        if trace["decision"] != "construct" or not trace["packet_found"] \
                or not trace["motor_available"] \
                or not trace["material_available"]:
            reasons.append("in-scope entry_trace not construct")
        if faulted is None:
            reasons.append("faulted track missing (evidence defect)")
        pre = measure_track(faulted, plan) if faulted is not None else None
        # clip hash claims vs track pose content / clean poses
        if faulted is not None and ev["faulted_clip_sha256"] != _sha_obj(
                faulted["pose_frames"]):
            reasons.append("faulted_clip_sha256 mismatch with track")
        if ctx["clean_poses"] is not None and ev["input_clip_sha256"] \
                != _sha_obj(ctx["clean_poses"]):
            reasons.append("input_clip_sha256 mismatch with clean poses")
        if fault == "wrong-word":
            if ev["repair_method"] != "abstain-wrong-word" \
                    or ev["frames_out"] != 0 \
                    or ev["repaired_clip_sha256"] is not None \
                    or ev["repaired_track_path"] is not None \
                    or ev["clip_path"] is not None \
                    or ev["rounds_used"] != 0:
                reasons.append("wrong-word not correctly abstained (veto "
                               "if repaired into planned word)")
            if ev["hash_differs"] is not None \
                    or ev["clean_segment_sha256"] is not None \
                    or ev["repaired_segment_sha256"] is not None:
                reasons.append("wrong-word segment hashes must be null")
            check_measures(pre, None, [
                ("boundary_jump_ratio_post", None, 1e-3),
                ("reversals_in_span", None, 0),
                ("lateral_excursion_m_in_span", None, 1e-3),
                ("raised_fraction_in_span", None, 1e-3),
                ("rms_active_deg", None, 1e-2),
                ("frame_coverage", None, 1e-3)])
        elif fault == "clean":
            if ev["repair_method"] != "none" or ev["rounds_used"] != 0 \
                    or ev["frames_out"] != N_FRAMES \
                    or ev["repaired_clip_sha256"] \
                    != ev["faulted_clip_sha256"] \
                    or ev["transform_params"]:
                reasons.append("clean abstention/repair rejected "
                               "(protocol 5.5)")
            if ev["hash_differs"] is not None \
                    or ev["clean_segment_sha256"] is not None \
                    or ev["repaired_segment_sha256"] is not None:
                reasons.append("clean segment hashes must be null")
            post = measure_track(repaired, plan) \
                if repaired is not None else None
            if repaired is None:
                reasons.append("clean repaired track missing")
            else:
                if ev["repaired_clip_sha256"] != _sha_obj(
                        repaired["pose_frames"]):
                    reasons.append("repaired_clip_sha256 mismatch")
                post_bars(post)
            check_measures(pre, post, [
                ("boundary_jump_ratio_post", None, 1e-3),
                ("reversals_in_span", None, 0),
                ("lateral_excursion_m_in_span", None, 1e-3),
                ("raised_fraction_in_span", None, 1e-3),
                ("rms_active_deg", None, 1e-2),
                ("frame_coverage", None, 1e-3)])
        else:  # repairable
            if ev["repair_method"] in ("none", "abstain-wrong-word",
                                       "abstain-derived", "abstain-repair"):
                reasons.append("repairable fault abstained: %s"
                               % ev["repair_method"])
            if ev["frames_out"] != N_FRAMES or repaired is None:
                reasons.append("repaired clip missing/wrong frames_out")
            tp = ev["transform_params"]
            if not tp or not all(isinstance(v, (int, float))
                                 and not isinstance(v, bool)
                                 and math.isfinite(v) for v in tp.values()):
                reasons.append("structured transform_params missing/"
                               "non-numeric")
            if fault == "freeze" and word == "hello" \
                    and ev["repair_method"] != "wave-regeneration-from-plan":
                reasons.append("hello freeze method not "
                               "wave-regeneration-from-plan (veto if "
                               "pure interpolation)")
            if fault == "freeze" and word == "hello" and tp:
                for k in ("wave_amplitude_rad", "phase_offset_rad",
                          "period_scale"):
                    if k not in tp:
                        reasons.append("hello freeze transform missing " + k)
            if fault == "freeze" and word == "walk" and tp \
                    and "phase_shift_frames" not in tp \
                    and "arm_swing_scale" not in tp:
                reasons.append("walk freeze transform missing phase/scale")
            if fault == "freeze" and word == "bow" and tp \
                    and "pitch_delta_deg" not in tp:
                reasons.append("bow freeze transform missing pitch profile")
            if fault == "shuffled" and tp:
                scale = tp["reorder_amplitude_scale"] \
                    if "reorder_amplitude_scale" in tp else None
                warp = tp["time_warp_factor"] \
                    if "time_warp_factor" in tp else None
                if scale is not None:
                    if not (0.90 <= scale <= 0.97):
                        reasons.append("shuffled scale outside [0.90,0.97]")
                elif warp is not None:
                    if not (0.97 <= warp <= 1.03) or warp == 1.0:
                        reasons.append("shuffled warp outside bounds")
                else:
                    reasons.append("shuffled transform missing scale/warp")
                if "reorder" not in ev["repair_method"]:
                    reasons.append("shuffled method does not declare reorder")
            post = measure_track(repaired, plan) \
                if repaired is not None else None
            extra = []
            seg_span = ctx["injected_range"] if fault == "freeze" \
                else [0, N_FRAMES - 1]
            if repaired is not None:
                if ev["repaired_clip_sha256"] != _sha_obj(
                        repaired["pose_frames"]):
                    reasons.append("repaired_clip_sha256 mismatch")
                post_bars(post)
                # boundary / continuity ratio
                if fault in ("freeze", "shuffled"):
                    br = boundary_ratio(
                        repaired, fault,
                        ctx["injected_range"] if fault == "freeze" else None)
                    recomputed["boundary_jump_ratio_post"] = br
                    if br is None:
                        unknown.append("boundary jump UNKNOWN "
                                       "(degenerate median)")
                    elif br > 2.0:
                        reasons.append("boundary jump ratio %.3f > 2.0" % br)
                    extra.append(("boundary_jump_ratio_post", br, 1e-3))
                else:
                    extra.append(("boundary_jump_ratio_post", None, 1e-3))
                # hello freeze span bar on injected span
                if fault == "freeze" and word == "hello":
                    a, b = ctx["injected_range"]
                    xs = post["hand_x"][a:b + 1]
                    zs = post["hand_z"][a:b + 1]
                    rev = reversals(xs)
                    exc = max(xs) - min(xs)
                    raised = sum(1 for z in zs if z >= 1.50) / len(zs)
                    recomputed["hello_span"] = {
                        "reversals": rev, "excursion_m": round(exc, 4),
                        "raised_fraction": round(raised, 4)}
                    if rev < 2 or exc < plan["lateral_excursion_min_m"] \
                            or raised < 0.80:
                        reasons.append(
                            "hello freeze span bar fail rev=%d exc=%.4f "
                            "raised=%.3f" % (rev, exc, raised))
                    extra += [("reversals_in_span", rev, 0),
                              ("lateral_excursion_m_in_span", exc, 1e-3),
                              ("raised_fraction_in_span", raised, 1e-3)]
                else:
                    extra += [("reversals_in_span", None, 0),
                              ("lateral_excursion_m_in_span", None, 1e-3),
                              ("raised_fraction_in_span", None, 1e-3)]
                # non-identity / segment hashes (scorer-side clean)
                if ctx["clean_poses"] is None:
                    reasons.append("clean poses missing scorer-side "
                                   "(evidence defect)")
                else:
                    clean_seg = segment_hash(ctx["clean_poses"], seg_span)
                    rep_seg = segment_hash(repaired["pose_frames"], seg_span)
                    if ev["clean_segment_sha256"] != clean_seg \
                            or ev["repaired_segment_sha256"] != rep_seg:
                        reasons.append("segment hash claim mismatch/"
                                       "missing (no default)")
                    if ev["hash_differs"] is not True \
                            or ev["hash_differs"] != (clean_seg != rep_seg):
                        reasons.append("hash_differs missing/lying/false "
                                       "(bit-identical segment veto)")
                    if fault in ("freeze", "shuffled"):
                        if not serving:
                            reasons.append("active serving-bone set empty")
                        ni = nonidentity(ctx["clean_poses"],
                                         repaired["pose_frames"],
                                         seg_span, serving)
                        recomputed["nonidentity"] = ni
                        rms_min = 1.0 if fault == "freeze" else 0.5
                        if ni["rms_active_deg"] is None \
                                or ni["rms_active_deg"] < rms_min \
                                or ni["frame_coverage"] < 0.50:
                            reasons.append(
                                "non-identity fail rms=%r coverage=%r "
                                "(min rms %.1f)" % (ni["rms_active_deg"],
                                                    ni["frame_coverage"],
                                                    rms_min))
                        extra += [("rms_active_deg", ni["rms_active_deg"],
                                   1e-2),
                                  ("frame_coverage", ni["frame_coverage"],
                                   1e-3)]
                    else:
                        extra += [("rms_active_deg", None, 1e-2),
                                  ("frame_coverage", None, 1e-3)]
            check_measures(pre, post, extra)
    verdict = "FAIL" if reasons else ("UNKNOWN" if unknown else "PASS")
    solar = {
        "C1_detection": "charged" if not any(
            "detected_class" in r or "localisation" in r
            or "detected_span" in r for r in reasons) else "drained",
        "C2_diagnosis": "charged" if ev["detected_class"] \
            == expected_detected and not ev["repair_file_opens"] \
            and not ev["verifier_file_opens"] else "drained",
        "C3_repair": "charged" if verdict == "PASS" else
        ("unknown" if verdict == "UNKNOWN" else "drained"),
        "C4_non_damage": "charged" if geo_ok else "vetoed",
        "C5_ledger": "charged" if not bad else "vetoed",
    }
    return {"cell_id": cid, "word": word, "fault_class": fault,
            "verdict": verdict, "reasons": reasons, "unknown": unknown,
            "solar": solar, "recomputed": recomputed}


def score(evidence_list, contexts, caps):
    """contexts: {cell_id: ctx}. caps: dict with independence_attested,
    plan_provenance, media_frozen, sessions_distinct booleans/str."""
    ids = [ev["cell_id"] for ev in evidence_list
           if isinstance(ev, dict) and "cell_id" in ev]
    exact = sorted(ids) == sorted(CELL_IDS) and len(ids) == len(set(ids))
    per_cell = []
    seqs = []
    for ev in evidence_list:
        cid = ev["cell_id"] if isinstance(ev, dict) else "?"
        if cid not in contexts:
            per_cell.append({"cell_id": cid, "verdict": "FAIL",
                             "reasons": ["extra/unknown cell id"],
                             "unknown": [], "solar": {},
                             "recomputed": {}})
            continue
        per_cell.append(score_cell(ev, contexts[cid]))
        seqs.append((ev["geometry_snapshot_seq_before"],
                     ev["geometry_snapshot_seq_after"]))
    seq_ok = all(seqs[i][1] < seqs[i + 1][0]
                 for i in range(len(seqs) - 1))
    if not seq_ok:
        for pc in per_cell:
            pc["verdict"] = "FAIL"
            pc["reasons"].append("geometry snapshot seq not strictly "
                                 "increasing across cells")
    failed = [pc for pc in per_cell if pc["verdict"] != "PASS"]
    clean_fa = sum(1 for pc in per_cell
                   if pc["cell_id"].endswith("_clean")
                   and any("detected_class" in r for r in pc["reasons"]))
    starred = any(any("veto" in r for r in pc["reasons"])
                  for pc in per_cell)
    geometry_damage = any(any("geometry snapshot" in r
                              for r in pc["reasons"]) for pc in per_cell)
    abstain_core_fail = any(
        pc["cell_id"] in ("dance_abstain-word", "sit_abstain-word")
        and pc["verdict"] == "FAIL" for pc in per_cell)
    downgrades = []
    if not caps["independence_attested"]:
        downgrades.append("independence attestation absent "
                          "(protocol 10 honesty cap)")
    if caps["plan_provenance"] != "step5-artifact":
        downgrades.append("plan is stand-in-labelled, not Step 5 "
                          "executive artifact (protocol 9 cap)")
    if not caps["media_frozen"]:
        downgrades.append("media code not frozen before scoring "
                          "(protocol 11 cap)")
    if not caps["sessions_distinct"]:
        downgrades.append("session ids not distinct/recorded")
    if not exact or starred or clean_fa >= 2 or abstain_core_fail \
            or geometry_damage:
        verdict = "FAIL"
    elif failed:
        verdict = "PARTIAL"
    elif downgrades:
        verdict = "PARTIAL-mechanical"
    else:
        verdict = "PASS-mechanical"
    return {"scorer_version": VERSION, "verdict": verdict,
            "exact_cell_set": exact,
            "cells_total": len(per_cell),
            "cells_pass": len(per_cell) - len(failed),
            "failed_cells": [pc["cell_id"] for pc in failed],
            "clean_false_alarms": clean_fa,
            "downgrades": downgrades, "per_cell": per_cell}

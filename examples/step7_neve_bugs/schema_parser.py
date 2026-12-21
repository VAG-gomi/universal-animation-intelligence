"""Strict exact-schema parser for Step7 Neve bug-fix run.

Protocol docs/STEP7_NEVE_BUGS_PROTOCOL.md sha256
cbebd7695f6ebb8d2100bdd0738fe42fa04274ac48cee3e0ad9317ddbefcae16
sections 2.1, 2.2, 2.3, 3. No aliases, no defaults, no fallback:
any missing/extra/renamed/wrong-type/out-of-range/inconsistent
key or value raises SchemaAbort naming the JSON path, before any
construction. Modes: "sealed" and "calibration" (section 8
constraints replace the sealed-only ones in calibration mode).
"""
import math
import re

WORDS = ("hello", "walk", "bow")
VERIFIER_SESSION = "9ae4140e-22fa-4e6b-86ea-20a0e85c85d5"
BURNED_NOVEL = ("spin", "kneel", "clap", "somersault", "crouch")
SERVING = {
    "hello": ["RightArm", "RightForeArm"],
    "walk": ["LeftUpLeg", "LeftLeg", "LeftFoot", "RightUpLeg",
             "RightLeg", "RightFoot", "LeftArm", "RightArm"],
    "bow": ["Spine", "Spine1", "Spine2", "Neck", "Head"],
}
TOLERANCES = {
    "amplitude_ratio_min": 0.80, "amplitude_ratio_max": 1.20,
    "duration_ratio_min": 0.90, "duration_ratio_max": 1.10,
    "key_event_norm_tolerance": 0.15, "freeze_run_max_frames": 11,
    "skate_max_m": 0.02,
}


class SchemaAbort(Exception):
    pass


def _fail(path, msg):
    raise SchemaAbort("%s: %s" % (path, msg))


def _keys(obj, expected, path):
    if not isinstance(obj, dict):
        _fail(path, "expected object, got %s" % type(obj).__name__)
    got = set(obj.keys())
    want = set(expected)
    if got != want:
        _fail(path, "key set mismatch missing=%s extra=%s"
              % (sorted(want - got), sorted(got - want)))


def _str(obj, path, exact=None, pattern=None):
    if not isinstance(obj, str):
        _fail(path, "expected str, got %s" % type(obj).__name__)
    if exact is not None and obj != exact:
        _fail(path, "expected exactly %r, got %r" % (exact, obj))
    if pattern is not None and not re.fullmatch(pattern, obj):
        _fail(path, "value %r does not match %s" % (obj, pattern))
    return obj


def _int(obj, path, lo=None, hi=None, exact=None):
    if isinstance(obj, bool) or not isinstance(obj, int):
        _fail(path, "expected int (bool/float forbidden), got %r" % (obj,))
    if exact is not None and obj != exact:
        _fail(path, "expected exactly %r, got %r" % (exact, obj))
    if lo is not None and obj < lo:
        _fail(path, "value %r below %r" % (obj, lo))
    if hi is not None and obj > hi:
        _fail(path, "value %r above %r" % (obj, hi))
    return obj


def _float(obj, path, lo=None, hi=None, exact=None):
    if isinstance(obj, bool) or not isinstance(obj, (int, float)):
        _fail(path, "expected float (JSON number, bool forbidden), got %r"
              % (obj,))
    v = float(obj)
    if not math.isfinite(v):
        _fail(path, "non-finite float %r" % (obj,))
    if exact is not None and v != exact:
        _fail(path, "expected exactly %r, got %r" % (exact, v))
    if lo is not None and v < lo:
        _fail(path, "value %r below %r" % (v, lo))
    if hi is not None and v > hi:
        _fail(path, "value %r above %r" % (v, hi))
    return v


def _span(obj, path):
    if not isinstance(obj, list) or len(obj) != 2:
        _fail(path, "expected span list of exactly 2 ints, got %r" % (obj,))
    a = _int(obj[0], path + "[0]")
    b = _int(obj[1], path + "[1]")
    if not (2 <= a < b <= 54):
        _fail(path, "span must satisfy 2<=a<b<=54, got [%d,%d]" % (a, b))
    if not (18 <= b - a + 1 <= 22):
        _fail(path, "span length %d outside [18,22]" % (b - a + 1))
    return [a, b]


def _serving(obj, path, word):
    if not isinstance(obj, list) or not all(isinstance(x, str) for x in obj):
        _fail(path, "expected list of str, got %r" % (obj,))
    if obj != SERVING[word]:
        _fail(path, "serving_bones must be exactly %r, got %r"
              % (SERVING[word], obj))
    return obj


def parse_config(cfg, mode):
    """Validate a sealed (mode='sealed') or calibration
    (mode='calibration') config object exactly per protocol 2.1/2.2/8.
    Returns cfg unchanged on success; raises SchemaAbort otherwise."""
    if mode not in ("sealed", "calibration"):
        _fail("mode", "unknown parser mode %r" % (mode,))
    _keys(cfg, ("schema_version", "protocol_id", "verifier_session_id",
                "frozen_at_utc", "clip", "construction", "plan_packets",
                "faults", "abstain"), "$")
    _str(cfg["schema_version"], "$.schema_version",
         exact="step7_neve_bugs.%s.v1" % mode)
    _str(cfg["protocol_id"], "$.protocol_id", exact="STEP7_NEVE_BUGS")
    _str(cfg["verifier_session_id"], "$.verifier_session_id",
         exact=VERIFIER_SESSION)
    _str(cfg["frozen_at_utc"], "$.frozen_at_utc",
         pattern=r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
    _keys(cfg["clip"], ("n_frames", "fps"), "$.clip")
    _int(cfg["clip"]["n_frames"], "$.clip.n_frames", exact=57)
    _int(cfg["clip"]["fps"], "$.clip.fps", exact=24)

    con = cfg["construction"]
    _keys(con, WORDS, "$.construction")
    _keys(con["hello"], ("motor", "raise_deg", "wave_cycles",
                         "wave_amp_deg"), "$.construction.hello")
    _str(con["hello"]["motor"], "$.construction.hello.motor", exact="hello")
    _float(con["hello"]["raise_deg"], "$.construction.hello.raise_deg",
           130.0, 160.0)
    cycles = _float(con["hello"]["wave_cycles"],
                    "$.construction.hello.wave_cycles", 2.6, 3.6)
    _float(con["hello"]["wave_amp_deg"],
           "$.construction.hello.wave_amp_deg", 18.0, 26.0)
    _keys(con["walk"], ("motor", "stride_m", "cycles", "clearance_m",
                        "arm_swing_deg"), "$.construction.walk")
    _str(con["walk"]["motor"], "$.construction.walk.motor", exact="walk")
    stride = _float(con["walk"]["stride_m"],
                    "$.construction.walk.stride_m", 0.36, 0.52)
    _float(con["walk"]["cycles"], "$.construction.walk.cycles", exact=2.0)
    _float(con["walk"]["clearance_m"], "$.construction.walk.clearance_m",
           0.03, 0.07)
    _float(con["walk"]["arm_swing_deg"],
           "$.construction.walk.arm_swing_deg", 12.0, 24.0)
    _keys(con["bow"], ("motor", "bow_total_deg"), "$.construction.bow")
    _str(con["bow"]["motor"], "$.construction.bow.motor", exact="bow")
    bow_total = _float(con["bow"]["bow_total_deg"],
                       "$.construction.bow.bow_total_deg", 44.0, 60.0)

    pp = cfg["plan_packets"]
    _keys(pp, WORDS, "$.plan_packets")
    _keys(pp["hello"], ("word", "amplitude_target", "amplitude_unit",
                        "key_event_norm_time", "neutral_hand_height_m",
                        "wave_period_frames_approx", "wave_window_norm",
                        "wave_direction_sign", "lateral_excursion_min_m",
                        "serving_bones"), "$.plan_packets.hello")
    _str(pp["hello"]["word"], "$.plan_packets.hello.word", exact="hello")
    _float(pp["hello"]["amplitude_target"],
           "$.plan_packets.hello.amplitude_target", 0.60, 1.10)
    _str(pp["hello"]["amplitude_unit"], "$.plan_packets.hello.amplitude_unit",
         exact="m_hand_R_head_z_rise_from_neutral")
    _float(pp["hello"]["key_event_norm_time"],
           "$.plan_packets.hello.key_event_norm_time", 0.0, 1.0)
    _float(pp["hello"]["neutral_hand_height_m"],
           "$.plan_packets.hello.neutral_hand_height_m", 0.80, 1.05)
    period = _float(pp["hello"]["wave_period_frames_approx"],
                    "$.plan_packets.hello.wave_period_frames_approx",
                    7.0, 11.0)
    if abs(round(period, 1) - period) > 1e-9:
        _fail("$.plan_packets.hello.wave_period_frames_approx",
              "must have one decimal, got %r" % period)
    if abs(period - 28.0 / cycles) > 0.15:
        _fail("$.plan_packets.hello.wave_period_frames_approx",
              "inconsistent with wave_cycles: |%r - 28/%r| > 0.15"
              % (period, cycles))
    win = pp["hello"]["wave_window_norm"]
    if not isinstance(win, list) or len(win) != 2:
        _fail("$.plan_packets.hello.wave_window_norm",
              "expected list of 2 floats, got %r" % (win,))
    w0 = _float(win[0], "$.plan_packets.hello.wave_window_norm[0]", 0.0, 1.0)
    w1 = _float(win[1], "$.plan_packets.hello.wave_window_norm[1]", 0.0, 1.0)
    if not w0 < w1:
        _fail("$.plan_packets.hello.wave_window_norm",
              "first must be < second, got %r" % (win,))
    sign = pp["hello"]["wave_direction_sign"]
    if isinstance(sign, bool) or not isinstance(sign, int) \
            or sign not in (1, -1):
        _fail("$.plan_packets.hello.wave_direction_sign",
              "expected exactly int 1 or -1, got %r" % (sign,))
    _float(pp["hello"]["lateral_excursion_min_m"],
           "$.plan_packets.hello.lateral_excursion_min_m", exact=0.08)
    _serving(pp["hello"]["serving_bones"],
             "$.plan_packets.hello.serving_bones", "hello")

    _keys(pp["walk"], ("word", "amplitude_target", "amplitude_unit",
                       "key_event_norm_time", "neutral_hand_height_m",
                       "period_frames", "declared_stance_speed_m_per_s",
                       "serving_bones"), "$.plan_packets.walk")
    _str(pp["walk"]["word"], "$.plan_packets.walk.word", exact="walk")
    walk_amp = _float(pp["walk"]["amplitude_target"],
                      "$.plan_packets.walk.amplitude_target", 0.36, 0.52)
    if abs(walk_amp - stride) > 0.01:
        _fail("$.plan_packets.walk.amplitude_target",
              "within 0.01 of stride_m required, got %r vs %r"
              % (walk_amp, stride))
    _str(pp["walk"]["amplitude_unit"], "$.plan_packets.walk.amplitude_unit",
         exact="m_stride")
    _float(pp["walk"]["key_event_norm_time"],
           "$.plan_packets.walk.key_event_norm_time", 0.0, 1.0)
    _float(pp["walk"]["neutral_hand_height_m"],
           "$.plan_packets.walk.neutral_hand_height_m", 0.80, 1.05)
    _float(pp["walk"]["period_frames"], "$.plan_packets.walk.period_frames",
           exact=28.0)
    declared = _float(pp["walk"]["declared_stance_speed_m_per_s"],
                      "$.plan_packets.walk.declared_stance_speed_m_per_s",
                      0.50, 1.10)
    if abs(declared - stride / ((28.0 / 2) / 24)) > 0.01:
        _fail("$.plan_packets.walk.declared_stance_speed_m_per_s",
              "within 0.01 of stride/((period/2)/fps) required, got %r"
              % declared)
    _serving(pp["walk"]["serving_bones"],
             "$.plan_packets.walk.serving_bones", "walk")

    _keys(pp["bow"], ("word", "amplitude_target", "amplitude_unit",
                      "key_event_norm_time", "neutral_hand_height_m",
                      "serving_bones"), "$.plan_packets.bow")
    _str(pp["bow"]["word"], "$.plan_packets.bow.word", exact="bow")
    bow_amp = _float(pp["bow"]["amplitude_target"],
                     "$.plan_packets.bow.amplitude_target", 44.0, 60.0)
    if abs(bow_amp - bow_total) > 0.5:
        _fail("$.plan_packets.bow.amplitude_target",
              "within 0.5 of bow_total_deg required, got %r vs %r"
              % (bow_amp, bow_total))
    _str(pp["bow"]["amplitude_unit"], "$.plan_packets.bow.amplitude_unit",
         exact="deg_total_pitch")
    _float(pp["bow"]["key_event_norm_time"],
           "$.plan_packets.bow.key_event_norm_time", 0.0, 1.0)
    _float(pp["bow"]["neutral_hand_height_m"],
           "$.plan_packets.bow.neutral_hand_height_m", 0.80, 1.05)
    _serving(pp["bow"]["serving_bones"],
             "$.plan_packets.bow.serving_bones", "bow")

    faults = cfg["faults"]
    _keys(faults, ("freeze_span_inclusive",
                   "shallow_scale_toward_neutral",
                   "foot_skate_root_y_ramp_m", "wrong_word_source",
                   "shuffle_seed"), "$.faults")
    spans = {}
    for name in ("freeze_span_inclusive", "shallow_scale_toward_neutral",
                 "foot_skate_root_y_ramp_m", "wrong_word_source",
                 "shuffle_seed"):
        _keys(faults[name], WORDS, "$.faults." + name)
    for w in WORDS:
        spans[w] = _span(faults["freeze_span_inclusive"][w],
                         "$.faults.freeze_span_inclusive." + w)
        _float(faults["shallow_scale_toward_neutral"][w],
               "$.faults.shallow_scale_toward_neutral." + w, 0.30, 0.50)
        _float(faults["foot_skate_root_y_ramp_m"][w],
               "$.faults.foot_skate_root_y_ramp_m." + w, 0.05, 0.18)
        src = _str(faults["wrong_word_source"][w],
                   "$.faults.wrong_word_source." + w)
        if src not in WORDS:
            _fail("$.faults.wrong_word_source." + w,
                  "source must be one of hello/walk/bow, got %r" % src)
        if src == w:
            _fail("$.faults.wrong_word_source." + w,
                  "wrong-word source must differ from own word")
        _int(faults["shuffle_seed"][w], "$.faults.shuffle_seed." + w,
             0, 2147483647)
    seeds = [faults["shuffle_seed"][w] for w in WORDS]
    if len(set(seeds)) != 3:
        _fail("$.faults.shuffle_seed", "all three seeds must be distinct")
    mapping = [faults["wrong_word_source"][w] for w in WORDS]
    is_permutation = sorted(mapping) == sorted(WORDS)
    if mode == "sealed" and is_permutation:
        _fail("$.faults.wrong_word_source",
              "sealed mapping must NOT be a permutation (protocol 8.1)")
    if mode == "calibration" and not is_permutation:
        _fail("$.faults.wrong_word_source",
              "calibration mapping must be a permutation derangement "
              "(protocol 8.1)")

    # cross-field span rules (protocol 2.1)
    bow_a, bow_b = spans["bow"]
    slope = set(range(6, 24)) | set(range(33, 52))
    if len(set(range(bow_a, bow_b + 1)) & slope) < 10:
        _fail("$.faults.freeze_span_inclusive.bow",
              "bow freeze span must intersect slope frames "
              "[6,23]|[33,51] in >=10 frames")
    h_a, h_b = spans["hello"]
    win_lo = math.floor(w0 * 56)
    win_hi = math.ceil(w1 * 56)
    if h_a < win_lo or h_b > win_hi:
        _fail("$.faults.freeze_span_inclusive.hello",
              "hello freeze span [%d,%d] outside wave window frames "
              "[%d,%d]" % (h_a, h_b, win_lo, win_hi))
    true_period = 28.0 / cycles
    length = h_b - h_a + 1
    multiples = [abs(length - k * true_period) for k in (1, 2, 3, 4)]
    if min(multiples) > 1.5:
        _fail("$.faults.freeze_span_inclusive.hello",
              "hello freeze length %d not within 1.5 frames of an "
              "integer multiple of true wave period %r"
              % (length, true_period))
    if mode == "calibration":
        if not (18 <= length <= 20):
            _fail("$.faults.freeze_span_inclusive.hello",
                  "calibration hello freeze length must be 18-20 "
                  "(protocol 8.2)")
        if spans["walk"][1] - spans["walk"][0] + 1 < 18:
            _fail("$.faults.freeze_span_inclusive.walk",
                  "calibration walk freeze length must be >=18")

    _keys(cfg["abstain"], ("novel_word",), "$.abstain")
    novel = _str(cfg["abstain"]["novel_word"], "$.abstain.novel_word",
                 pattern=r"[a-z]+")
    if mode == "sealed":
        if novel in ("hello", "walk", "bow", "dance", "sit"):
            _fail("$.abstain.novel_word",
                  "sealed novel word must not be an in-scope/abstain word")
        if novel in BURNED_NOVEL:
            _fail("$.abstain.novel_word",
                  "sealed novel word must be outside the burned set")
    else:
        if novel not in BURNED_NOVEL:
            _fail("$.abstain.novel_word",
                  "calibration novel word must be in the burned set %r "
                  "(protocol 8.1)" % (list(BURNED_NOVEL),))
    return cfg


def parse_plan(plan, packet_keys, path="plan"):
    """Validate a plan packet given to verifier/repair (protocol 2.3):
    exactly the sealed packet keys plus plan_sha256, protocol_sha256,
    plan_provenance, tolerances with exact values."""
    _keys(plan, tuple(packet_keys) + ("plan_sha256", "protocol_sha256",
                                      "plan_provenance", "tolerances"), path)
    _str(plan["plan_sha256"], path + ".plan_sha256", pattern=r"[0-9a-f]{64}")
    _str(plan["protocol_sha256"], path + ".protocol_sha256",
         pattern=r"[0-9a-f]{64}")
    prov = _str(plan["plan_provenance"], path + ".plan_provenance")
    if prov not in ("step5-artifact", "stand-in-labelled"):
        _fail(path + ".plan_provenance",
              "must be step5-artifact or stand-in-labelled, got %r" % prov)
    tol = plan["tolerances"]
    _keys(tol, tuple(TOLERANCES.keys()), path + ".tolerances")
    for key, want in TOLERANCES.items():
        got = tol[key]
        if isinstance(got, bool) or not isinstance(got, (int, float)) \
                or float(got) != float(want):
            _fail(path + ".tolerances." + key,
                  "tolerance must be exactly %r, got %r" % (want, got))
    return plan

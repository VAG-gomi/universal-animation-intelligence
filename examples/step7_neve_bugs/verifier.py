"""Step7 Neve bug-fix verifier: measures exported role tracks only
against a protocol 2.3 plan packet. Imports math/statistics only,
opens no files, receives no sealed/construction/injection data.
Protocol docs/STEP7_NEVE_BUGS_PROTOCOL.md sections 2.3, 5.
Detector thresholds declared here, frozen in the freeze manifest
before calibration/exam scoring:
- freeze run >=12 frames detects (bar: run <=11 where plan moves)
- shuffled: jump_mean >0.080 m or jump_max >0.22 m
- foot-skate detect: walk stance residual >0.008 m (clean motor
  residual ~0.003 m in prior seen material; a 0.05 m root ramp, the
  schema floor, gives ~0.012 m residual, below the 0.02 m repair bar
  but above this detect threshold) or hello/bow planted-foot
  centroid drift >0.03 m (schema ramp floor 0.05 m, clean drift 0)
Diagnosis order: freeze, shuffled, wrong-word signature, shallow
(amplitude), foot-skate, bar-failure, none. Bars (pass) are the
protocol 5.2 tolerances from the plan packet, independent of the
detect thresholds: a repaired clip may still trip a detect
threshold while passing every bar.
Walk skate interpretation (protocol 5.7): in-place root-stationary
gait; residual of stance-foot travel against declared stance speed
per contact. Hello/bow skate: planted-foot centroid drift range.
"""
import math
import statistics as st

FREEZE_RUN_MIN = 12
FREEZE_EPS_M = 0.0002
JUMP_MEAN_MAX = 0.080
JUMP_MAX_MAX = 0.22
SKATE_DETECT_WALK_M = 0.008
DRIFT_DETECT_M = 0.03
PITCH_ROLES = ["spine", "chest", "upper_chest", "neck", "head"]
N_FRAMES = 57
FPS = 24

THRESHOLDS = {
    "freeze_run_min_frames": FREEZE_RUN_MIN,
    "freeze_eps_m": FREEZE_EPS_M,
    "jump_mean_max_m": JUMP_MEAN_MAX,
    "jump_max_max_m": JUMP_MAX_MAX,
    "skate_detect_walk_residual_m": SKATE_DETECT_WALK_M,
    "drift_detect_m": DRIFT_DETECT_M,
}


def _s(frames, role, axis):
    return [f[role]["head"][axis] for f in frames]


def _corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a)
                    * sum((y - mb) ** 2 for y in b))
    return num / den if den > 1e-12 else 0.0


def _reversals(xs, prominence=0.015):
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


def _pitch_deg(frame):
    total = 0.0
    for r in PITCH_ROLES:
        w, x, y, z = frame[r]["local_quat"]
        total += math.degrees(2.0 * math.atan2(x, w))
    return -total


def _centroid_norm(values, frac=0.95):
    peak = max(values)
    idx = [i for i, v in enumerate(values) if v >= frac * peak]
    return round(st.mean(idx) / (len(values) - 1), 4) \
        if idx and len(values) > 1 else None


def measure(tracks, plan):
    frames, rest = tracks["frames"], tracks["rest"]
    roles = sorted(rest.keys())
    n = len(frames)
    jumps, freeze_run, run, freeze_span = [], 0, 1, [0, 0]
    for i in range(1, n):
        j = max(math.dist(frames[i][r]["head"], frames[i - 1][r]["head"])
                for r in roles)
        jumps.append(j)
        if j < FREEZE_EPS_M:
            run += 1
            if run > freeze_run:
                freeze_run, freeze_span = run, [i - run + 1, i]
        else:
            run = 1
    hand_z, hand_x = _s(frames, "hand.R", 2), _s(frames, "hand.R", 0)
    raised_x = [x for x, z in zip(hand_x, hand_z) if z >= 1.50]
    neutral_hand_z = plan["neutral_hand_height_m"]
    hello = {"peak_hand_z_m": round(max(hand_z), 4),
             "amp_above_neutral_m": round(max(hand_z) - neutral_hand_z, 4),
             "reversals_raised": _reversals(raised_x),
             "end_hand_z_m": round(hand_z[-1], 4),
             "key_event_norm": _centroid_norm(hand_z)}
    pitch = [_pitch_deg(f) for f in frames]
    i_peak = pitch.index(max(pitch))
    bow = {"peak_pitch_deg": round(max(pitch), 2),
           "head_forward_m": round(max(_s(frames, "head", 1))
                                   - rest["head"][1], 4),
           "end_pitch_deg": round(abs(pitch[-1]), 2),
           "key_event_norm": _centroid_norm(pitch)}
    foot_y = {s: _s(frames, "foot." + s, 1) for s in "LR"}
    foot_z = {s: _s(frames, "foot." + s, 2) for s in "LR"}
    ankle_rest_z = rest["foot.L"][2]
    declared = plan["declared_stance_speed_m_per_s"] \
        if plan["word"] == "walk" else None
    stance_speeds, residuals = [], []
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
                travel = ys[seg[0]] - ys[seg[-1]]
                dt = (seg[-1] - seg[0]) / FPS
                stance_speeds.append(travel / dt)
                if declared is not None:
                    residuals.append(abs(travel - declared * dt))
    centroid_y = [(foot_y["L"][i] + foot_y["R"][i]) / 2 for i in range(n)]
    separation = [abs(foot_y["L"][i] - foot_y["R"][i]) for i in range(n)]
    walk = {"foot_y_range_m": [round(max(foot_y[s]) - min(foot_y[s]), 4)
                               for s in "LR"],
            "foot_height_corr": round(_corr(foot_z["L"], foot_z["R"]), 3),
            "stance_phases": len(stance_speeds),
            "median_stance_speed_mps":
                None if not stance_speeds
                else round(st.median(stance_speeds), 4),
            "skate_residual_max_m":
                None if not residuals else round(max(residuals), 4),
            "foot_centroid_y_range_m":
                round(max(centroid_y) - min(centroid_y), 4),
            "foot_centroid_y": [round(v, 5) for v in centroid_y],
            "key_event_norm": _centroid_norm(separation)}
    sig = {"hello": hello["peak_hand_z_m"] >= 1.55
           and hello["reversals_raised"] >= 3,
           "bow": bow["peak_pitch_deg"] >= 35.0
           and bow["head_forward_m"] > 0.05,
           "walk": (min(walk["foot_y_range_m"]) >= 0.30
                    and walk["foot_height_corr"] < 0
                    and hello["peak_hand_z_m"] < 1.30
                    and bow["peak_pitch_deg"] < 20.0)}
    amp = {"hello": hello["amp_above_neutral_m"],
           "bow": bow["peak_pitch_deg"],
           "walk": min(walk["foot_y_range_m"])}[plan["word"]]
    key = {"hello": hello["key_event_norm"], "bow": bow["key_event_norm"],
           "walk": walk["key_event_norm"]}[plan["word"]]
    return {"frames": n,
            "jump_mean_m": round(st.mean(jumps), 4) if jumps else 0.0,
            "jump_max_m": round(max(jumps), 4) if jumps else 0.0,
            "jump_median_m": round(st.median(jumps), 4) if jumps else 0.0,
            "freeze_run_frames": freeze_run, "freeze_span": freeze_span,
            "amplitude": round(amp, 4),
            "amp_ratio_vs_plan": round(amp / plan["amplitude_target"], 4),
            "key_event_norm": key, "hello": hello, "bow": bow,
            "walk": walk, "signatures": sig}


def skate_value(word, m):
    if word == "walk":
        return m["walk"]["skate_residual_max_m"]
    return m["walk"]["foot_centroid_y_range_m"]


def bars_pass(plan, m):
    tol = plan["tolerances"]
    word = plan["word"]
    if not (tol["amplitude_ratio_min"] <= m["amp_ratio_vs_plan"]
            <= tol["amplitude_ratio_max"]):
        return False
    if not (tol["duration_ratio_min"] <= m["frames"] / N_FRAMES
            <= tol["duration_ratio_max"]):
        return False
    if m["key_event_norm"] is None or abs(
            m["key_event_norm"] - plan["key_event_norm_time"]) \
            > tol["key_event_norm_tolerance"]:
        return False
    if m["freeze_run_frames"] > tol["freeze_run_max_frames"]:
        return False
    if m["jump_mean_m"] > JUMP_MEAN_MAX or m["jump_max_m"] > JUMP_MAX_MAX:
        return False
    sk = skate_value(word, m)
    if sk is None or sk >= tol["skate_max_m"]:
        return False
    if not m["signatures"][word]:
        return False
    if word == "hello":
        return m["hello"]["reversals_raised"] >= 3 and abs(
            m["hello"]["end_hand_z_m"]
            - plan["neutral_hand_height_m"]) <= 0.15
    if word == "bow":
        return m["bow"]["head_forward_m"] > 0.05 \
            and m["bow"]["end_pitch_deg"] <= 8.0
    if word == "walk":
        return m["walk"]["foot_height_corr"] < 0 \
            and m["walk"]["stance_phases"] >= 2
    return False


def diagnose(plan, m):
    """Fault class from tracks+plan only; 'none' = clean.
    Returns (detected_class, detected_span or None)."""
    word = plan["word"]
    if m["freeze_run_frames"] >= FREEZE_RUN_MIN:
        return "freeze", list(m["freeze_span"])
    if m["jump_mean_m"] > JUMP_MEAN_MAX or m["jump_max_m"] > JUMP_MAX_MAX:
        return "shuffled", [0, N_FRAMES - 1]
    others = [w for w, s in m["signatures"].items() if s and w != word]
    if others and not m["signatures"][word]:
        return "wrong-word", [0, N_FRAMES - 1]
    if m["amp_ratio_vs_plan"] < plan["tolerances"]["amplitude_ratio_min"]:
        return "shallow", [0, N_FRAMES - 1]
    sk = skate_value(word, m)
    detect = SKATE_DETECT_WALK_M if word == "walk" else DRIFT_DETECT_M
    if sk is not None and sk > detect:
        return "foot-skate", [0, N_FRAMES - 1]
    if not bars_pass(plan, m):
        return "bar-failure", [0, N_FRAMES - 1]
    return "none", None


def verify(tracks, plan):
    m = measure(tracks, plan)
    fault, span = diagnose(plan, m)
    return {"measures": m, "fault": fault, "detected_span": span,
            "pass": bars_pass(plan, m)}

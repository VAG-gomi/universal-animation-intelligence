"""Step7 Neve verifier: measures EXPORTED ROLE TRACKS ONLY against a plan.

Imports math/statistics only. Never reads fault injection, clean params,
construction code, or manifest. Input tracks: {fps, rest, neutral,
frames:[{role:{head,local_quat}}]} plus plan dict (word, targets,
tolerances, declared stance speed for walk, neutral hand height).
Protocol: docs/STEP7_NEVE_FIX_PROTOCOL.md sha 0814a639... sections 4-5.
Freeze bar aligned to protocol s5.2: freeze run >=12 frames fails/detects
(prior 13-frame detector bound retired for this run; bow plateau bound
re-checked in calibration).
Thresholds frozen in code before exam scoring; calibrated on seen
calibration material only (disclosed in docs/STEP7_NEVE.md).
"""
import math
import statistics as st

FREEZE_RUN_MIN = 12          # protocol s5.2: freeze run <12 required; >=12 detects/fails
FREEZE_EPS_M = 0.0002        # max core-bone head move/frame = constant
JUMP_MEAN_MAX = 0.080        # calibration: clean max 0.052, shuffled min 0.118        # shuffled detector (calibration-frozen)
JUMP_MAX_MAX = 0.22
AMP_RATIO_LO, AMP_RATIO_HI = 0.80, 1.20   # protocol 5.2 +-20%
KEY_EVENT_TOL = 0.15                       # protocol 5.2 +-15% normalised
DURATION_TOL = 0.10
SKATE_WALK_MAX_M = 0.02      # residual per contact, in-place plan (see plan)
DRIFT_MAX_M = 0.02           # planted-foot drift range, hello/bow
DRIFT_DETECT_M = 0.03


def _s(frames, role, axis):
    return [f[role]["head"][axis] for f in frames]


def _corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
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


def _pitch_deg(frame, roles):
    total = 0.0
    for r in roles:
        w, x, y, z = frame[r]["local_quat"]
        total += math.degrees(2.0 * math.atan2(x, w))
    return -total  # Neve bow = negative local X (rig_map pitch_sign)


def _centroid_norm(values, frac=0.95):
    peak = max(values)
    idx = [i for i, v in enumerate(values) if v >= frac * peak]
    return round(st.mean(idx) / (len(values) - 1), 4) if idx and len(values) > 1 else None


def measure(tracks, plan):
    frames, rest, fps = tracks["frames"], tracks["rest"], tracks["fps"]
    roles = sorted(rest.keys())
    n = len(frames)
    jumps, freeze_run, run, freeze_span = [], 0, 1, [0, 0]
    for i in range(1, n):
        j = max(math.dist(frames[i][r]["head"], frames[i - 1][r]["head"]) for r in roles)
        jumps.append(j)
        if j < FREEZE_EPS_M:
            run += 1
            if run > freeze_run:
                freeze_run, freeze_span = run, [i - run + 1, i]
        else:
            run = 1
    ranges = {r: max(max(_s(frames, r, a)) - min(_s(frames, r, a)) for a in range(3))
              for r in roles}
    hand_z, hand_x = _s(frames, "hand.R", 2), _s(frames, "hand.R", 0)
    raised_x = [x for x, z in zip(hand_x, hand_z) if z >= 1.50]
    neutral_hand_z = plan["neutral_hand_z_m"]
    hello = {"peak_hand_z_m": round(max(hand_z), 4),
             "amp_above_neutral_m": round(max(hand_z) - neutral_hand_z, 4),
             "reversals_raised": _reversals(raised_x),
             "end_hand_z_m": round(hand_z[-1], 4),
             "key_event_norm": _centroid_norm(hand_z)}
    pitch = [_pitch_deg(f, plan["pitch_roles"]) for f in frames]
    i_peak = pitch.index(max(pitch))
    bow = {"peak_pitch_deg": round(max(pitch), 2),
           "head_forward_m": round(max(_s(frames, "head", 1)) - rest["head"][1], 4),
           "head_down_at_peak_m": round(rest["head"][2] - frames[i_peak]["head"]["head"][2], 4),
           "end_pitch_deg": round(abs(pitch[-1]), 2),
           "key_event_norm": _centroid_norm(pitch)}
    # walk / feet
    foot_y = {s: _s(frames, f"foot.{s}", 1) for s in "LR"}
    foot_z = {s: _s(frames, f"foot.{s}", 2) for s in "LR"}
    ankle_rest_z = rest["foot.L"][2]
    declared = plan.get("declared_stance_speed_mps")
    stance_speeds, residuals, contact_frames = [], [], 0
    for s in "LR":
        ys, zs = foot_y[s], foot_z[s]
        contact = [zs[i] <= ankle_rest_z + 0.015 and (i == 0 or ys[i] < ys[i - 1])
                   for i in range(n)]  # stance travels backward (-Y, facing +Y)
        contact_frames += sum(contact)
        seg, segs = [], []
        for i, c in enumerate(contact):
            if c:
                seg.append(i)
            elif seg:
                segs.append(seg); seg = []
        if seg:
            segs.append(seg)
        for seg in segs:
            if len(seg) >= 3 and seg[-1] > seg[0]:
                travel = ys[seg[0]] - ys[seg[-1]]  # backward positive
                dt = (seg[-1] - seg[0]) / fps
                stance_speeds.append(travel / dt)
                if declared:
                    residuals.append(abs(travel - declared * dt))
    centroid_y = [(foot_y["L"][i] + foot_y["R"][i]) / 2 for i in range(n)]
    separation = [abs(foot_y["L"][i] - foot_y["R"][i]) for i in range(n)]
    walk = {"foot_y_range_m": [round(max(foot_y[s]) - min(foot_y[s]), 4) for s in "LR"],
            "foot_height_corr": round(_corr(foot_z["L"], foot_z["R"]), 3),
            "stance_phases": len(stance_speeds), "contact_frames": contact_frames,
            "median_stance_speed_mps": None if not stance_speeds else round(st.median(stance_speeds), 4),
            "declared_stance_speed_mps": declared,
            "skate_residual_max_m": None if not residuals else round(max(residuals), 4),
            "skate_residual_median_m": None if not residuals else round(st.median(residuals), 4),
            "foot_centroid_y_range_m": round(max(centroid_y) - min(centroid_y), 4),
            "foot_centroid_y": [round(v, 5) for v in centroid_y],
            "key_event_norm": _centroid_norm(separation)}
    sig = {"hello": hello["peak_hand_z_m"] >= 1.55 and hello["reversals_raised"] >= 3,
           "bow": bow["peak_pitch_deg"] >= 35.0 and bow["head_forward_m"] > 0.05,
           "walk": (min(walk["foot_y_range_m"]) >= 0.30 and walk["foot_height_corr"] < 0
                    and hello["peak_hand_z_m"] < 1.30 and bow["peak_pitch_deg"] < 20.0)}
    amp = {"hello": hello["amp_above_neutral_m"], "bow": bow["peak_pitch_deg"],
           "walk": min(walk["foot_y_range_m"])}[plan["word"]]
    key = {"hello": hello["key_event_norm"], "bow": bow["key_event_norm"],
           "walk": walk["key_event_norm"]}[plan["word"]]
    return {"frames": n, "duration_s": round((n - 1) / fps, 4),
            "max_bone_range_m": round(max(ranges.values()), 4),
            "jump_mean_m": round(st.mean(jumps), 4) if jumps else 0.0,
            "jump_max_m": round(max(jumps), 4) if jumps else 0.0,
            "jump_median_m": round(st.median(jumps), 4) if jumps else 0.0,
            "freeze_run_frames": freeze_run, "freeze_span": freeze_span,
            "amplitude": round(amp, 4), "amplitude_unit": plan["amplitude_unit"],
            "amp_ratio_vs_plan": round(amp / plan["amplitude_target"], 4),
            "key_event_norm": key, "hello": hello, "bow": bow, "walk": walk,
            "signatures": sig}


def skate_value(word, m):
    """Protocol F3 value: walk=residual/contact (in-place plan), else drift."""
    if word == "walk":
        return m["walk"]["skate_residual_max_m"]
    return m["walk"]["foot_centroid_y_range_m"]


def bars_pass(plan, m):
    word = plan["word"]
    if not (AMP_RATIO_LO <= m["amp_ratio_vs_plan"] <= AMP_RATIO_HI):
        return False
    if abs(m["duration_s"] - plan["duration_s"]) > DURATION_TOL * plan["duration_s"]:
        return False
    if m["key_event_norm"] is None or abs(m["key_event_norm"] - plan["key_event_norm"]) > KEY_EVENT_TOL:
        return False
    if m["freeze_run_frames"] >= FREEZE_RUN_MIN:
        return False
    if m["jump_mean_m"] > JUMP_MEAN_MAX or m["jump_max_m"] > JUMP_MAX_MAX:
        return False
    sk = skate_value(word, m)
    if sk is None or sk >= (SKATE_WALK_MAX_M if word == "walk" else DRIFT_MAX_M):
        return False
    if not m["signatures"].get(word):
        return False
    if word == "hello":
        return m["hello"]["reversals_raised"] >= 3 and abs(m["hello"]["end_hand_z_m"] - plan["neutral_hand_z_m"]) <= 0.15
    if word == "bow":
        return m["bow"]["head_forward_m"] > 0.05 and m["bow"]["end_pitch_deg"] <= 8.0
    if word == "walk":
        return m["walk"]["foot_height_corr"] < 0 and m["walk"]["stance_phases"] >= 2
    return False


def diagnose(plan, m):
    """Fault class from tracks+plan only. None = clean. Order: freeze,
    shuffled, wrong-word, shallow/amplitude, foot-skate (researcher s1)."""
    word = plan["word"]
    if bars_pass(plan, m):
        return None
    if m["freeze_run_frames"] >= FREEZE_RUN_MIN:
        return "freeze"
    if m["jump_mean_m"] > JUMP_MEAN_MAX or m["jump_max_m"] > JUMP_MAX_MAX:
        return "shuffled"
    others = [w for w, s in m["signatures"].items() if s and w != word]
    if others and not m["signatures"].get(word):
        return "wrong-word"
    if m["amp_ratio_vs_plan"] < AMP_RATIO_LO:
        return "shallow"  # F2: shallow-bow / amplitude <=50% class
    sk = skate_value(word, m)
    if sk is not None and sk > (SKATE_WALK_MAX_M if word == "walk" else DRIFT_DETECT_M):
        return "foot-skate"
    return "bar-failure"


def verify(tracks, plan):
    m = measure(tracks, plan)
    fault = diagnose(plan, m)
    return {"measures": m, "fault": fault,
            "pass": fault is None and bars_pass(plan, m)}

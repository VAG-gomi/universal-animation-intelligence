"""Step7 verifier: measures EXPORTED BONE TRACKS ONLY against a purpose packet.

Independence (protocol V7): this module imports nothing from construction,
repair, packets or the orchestrator, and never reads the fault-injection
manifest. Input = tracks dict {fps, rest:{bone:[x,y,z]}, frames:[{bone:
{head:[x,y,z], local_quat:[w,x,y,z]}}]} plus the frozen packet dict.
Bars are the frozen protocol STEP7_VERIFICATION_PROTOCOL.md section 5 bars.
"""
import math
import statistics as st


def _series(frames, bone, axis):
    return [f[bone]["head"][axis] for f in frames]


def _corr(a, b):
    ma, mb = st.mean(a), st.mean(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den > 1e-12 else 0.0


def _reversals(xs, prominence=0.015):
    """Direction reversals of a 1-D series with hysteresis prominence (m)."""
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


def _pitch_deg(frame, bone):
    w, x, y, z = frame[bone]["local_quat"]
    return math.degrees(2.0 * math.atan2(x, w))


def measure(tracks, packet):
    frames, rest, fps = tracks["frames"], tracks["rest"], tracks["fps"]
    bones = sorted(rest.keys())
    # generic motion / smoothness
    ranges = {}
    for b in bones:
        ranges[b] = max(max(_series(frames, b, a)) - min(_series(frames, b, a))
                        for a in range(3))
    jumps = []
    for i in range(1, len(frames)):
        jumps.append(max(math.dist(frames[i][b]["head"], frames[i - 1][b]["head"])
                         for b in bones))
    # hello signature
    hand_z = _series(frames, "hand.R", 2)
    hand_x = _series(frames, "hand.R", 0)
    raised_x = [x for x, z in zip(hand_x, hand_z) if z >= 1.50]
    hello = {
        "peak_hand_z_m": round(max(hand_z), 4),
        "rest_hand_z_m": round(rest["hand.R"][2], 4),
        "peak_above_rest_m": round(max(hand_z) - rest["hand.R"][2], 4),
        "reversals_raised": _reversals(raised_x),
        "end_hand_z_diff_rest_m": round(abs(hand_z[-1] - rest["hand.R"][2]), 4),
    }
    # bow signature: total pitch = spine+chest+neck+head local pitch (protocol)
    pitch = [sum(_pitch_deg(f, b) for b in ("spine", "chest", "neck", "head"))
             for f in frames]
    peak_pitch = max(pitch)
    hold_run, run = 0, 0
    for p in pitch:
        run = run + 1 if p >= peak_pitch - 3.0 else 0
        hold_run = max(hold_run, run)
    i_peak = pitch.index(peak_pitch)
    bow = {
        "peak_total_pitch_deg": round(peak_pitch, 2),
        "hold_s": round(hold_run / fps, 3),
        "head_forward_m": round(rest["head"][1] - min(_series(frames, "head", 1)), 4),
        "head_down_at_peak_m": round(rest["head"][2] - frames[i_peak]["head"]["head"][2], 4),
        "end_total_pitch_deg": round(abs(pitch[-1]), 2),
    }
    # walk signature + foot skate (protocol: median over stance phases)
    foot = {s: [_series(frames, f"foot.{s}", a) for a in range(3)] for s in "LR"}
    sole_z = {s: _series(frames, f"foot.{s}", 2) for s in "LR"}  # ankle height; sole = ankle - const offset
    zmin = min(min(sole_z[s]) for s in "LR")
    stance_speeds, contact_frames = [], 0
    per_frame_resid = []
    declared = packet.get("declared_root_speed_mps")
    for s in "LR":
        ys, zs = foot[s][1], sole_z[s]
        # Stance = foot near ground travelling backward (+y, toward heel-off);
        # direction sign defines the phase, speed magnitude is the outcome.
        contact = [zs[i] <= zmin + 0.015 and (i == 0 or ys[i] > ys[i - 1])
                   for i in range(len(frames))]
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
                stance_speeds.append((ys[seg[-1]] - ys[seg[0]]) /
                                     ((seg[-1] - seg[0]) / fps))
        if declared is not None:
            for i in range(1, len(frames)):
                if contact[i] and contact[i - 1]:
                    per_frame_resid.append(abs((ys[i] - ys[i - 1]) * fps - declared))
    median_speed = st.median(stance_speeds) if stance_speeds else None
    walk = {
        "foot_height_corr": round(_corr(sole_z["L"], sole_z["R"]), 3),
        "sole_z_range_m": [round(min(sole_z[s]),4) for s in "LR"] + [round(max(sole_z[s]),4) for s in "LR"],
        "foot_y_range_m": [round(max(foot[s][1]) - min(foot[s][1]), 4) for s in "LR"],
        "stance_phases": len(stance_speeds),
        "contact_frames": contact_frames,
        "median_stance_speed_mps": None if median_speed is None else round(median_speed, 4),
        "declared_root_speed_mps": declared,
        "skate_error_mps": None if (median_speed is None or declared is None)
                           else round(abs(median_speed - declared), 4),
        "per_frame_skate_resid_median_mps": None if not per_frame_resid
                                            else round(st.median(per_frame_resid), 4),
    }
    sig = {
        "hello": hello["peak_hand_z_m"] >= 1.60 and hello["reversals_raised"] >= 3,
        "bow": bow["peak_total_pitch_deg"] >= 35.0 and bow["hold_s"] >= 0.40,
        "walk": (min(walk["foot_y_range_m"]) >= 0.35 and walk["foot_height_corr"] < 0
                 and hello["peak_hand_z_m"] < 1.30 and bow["peak_total_pitch_deg"] < 20.0),
    }
    return {
        "frames": len(frames),
        "max_bone_range_m": round(max(ranges.values()), 4),
        "jump_mean_m": round(st.mean(jumps), 4) if jumps else 0.0,
        "jump_max_m": round(max(jumps), 4) if jumps else 0.0,
        "hello": hello, "bow": bow, "walk": walk, "signatures": sig,
    }


def bars_pass(word, m):
    """Frozen protocol section 5 bars for the packet word."""
    if word in ("hello", "wave"):
        h = m["hello"]
        return (h["reversals_raised"] >= 3 and h["peak_hand_z_m"] >= 1.60
                and h["peak_above_rest_m"] >= 0.40
                and h["end_hand_z_diff_rest_m"] <= 0.10)
    if word == "bow":
        b = m["bow"]
        return (b["peak_total_pitch_deg"] >= 35.0 and b["hold_s"] >= 0.40
                and b["head_forward_m"] > 0 and b["head_down_at_peak_m"] > 0
                and b["end_total_pitch_deg"] <= 5.0)
    if word == "walk":
        w = m["walk"]
        return (w["skate_error_mps"] is not None and w["skate_error_mps"] <= 0.10
                and w["foot_height_corr"] < 0 and w["stance_phases"] >= 2)
    return False


def diagnose(word, m):
    """Fault category from measured output vs packet only. None = no fault."""
    if bars_pass(word, m) and m["jump_max_m"] <= 0.20 and m["jump_mean_m"] <= 0.08:
        return None
    if m["max_bone_range_m"] < 0.01:
        return "freeze"
    if m["jump_max_m"] > 0.20 or m["jump_mean_m"] > 0.08:
        return "shuffled"
    key = "hello" if word in ("hello", "wave") else word
    others = [w for w, s in m["signatures"].items() if s and w != key]
    if others and not m["signatures"].get(key):
        return "wrong-word"
    if word == "bow" and m["bow"]["peak_total_pitch_deg"] < 20.0:
        return "shallow-bow"
    if word == "walk" and (m["walk"]["skate_error_mps"] or 0) > 0.10:
        return "foot-skate"
    if word in ("hello", "wave"):
        return "insufficient-wave"
    return "bar-failure"


def verify(tracks, packet):
    m = measure(tracks, packet)
    fault = diagnose(packet["word"], m)
    return {"measures": m, "fault": fault,
            "pass": fault is None and bars_pass(packet["word"], m)}

"""Step7 Neve repair: track-level, whitelist inputs only (protocol s6).

Inputs: word, plan, verifier diagnosis+measures, FAULTED pose track
(per-frame bone local quats + armature location), neutral pose from plan.
Blacklist honoured by construction: this module imports math/copy only,
opens no files, and receives no clean clip, no clean parameters, no fault
injection record, no shuffle seed/order. Repairs are derived from the
plan + observed faulted track:
- freeze: slerp interpolation between unfrozen boundary poses
  (walk: copy from one declared gait period away within the faulted
  clip itself, plan period_frames; labelled regeneration from observed
  cycle, not restoration of withheld poses)
- shallow (F2): scale deviation-from-neutral by plan_target/measured
- foot-skate (F3): subtract measured planted-foot drift
  (hello/bow: per-frame foot-centroid offset; walk: drift rate =
  declared stance speed - measured median stance speed)
- wrong-word / shuffled: abstain (protocol 4.1/4.2), never force.
Bounds: amplitude scale factor in [1.0, 3.0]; outside = abstain.
"""
import copy
import math

SCALE_BOUNDS = (1.0, 3.0)


def _norm(q):
    n = math.sqrt(sum(v * v for v in q)) or 1.0
    return [v / n for v in q]


def _slerp(q0, q1, t):
    q0, q1 = _norm(q0), _norm(q1)
    dot = sum(a * b for a, b in zip(q0, q1))
    if dot < 0:
        q1 = [-v for v in q1]; dot = -dot
    dot = max(-1.0, min(1.0, dot))
    if dot > 0.9995:
        return _norm([a + t * (b - a) for a, b in zip(q0, q1)])
    theta = math.acos(dot)
    s = math.sin(theta)
    a = math.sin((1 - t) * theta) / s
    b = math.sin(t * theta) / s
    return _norm([a * x + b * y for x, y in zip(q0, q1)])


def repair(plan, verdict, pose_frames, neutral_quats):
    """Returns (new_pose_frames, diff_dict) or (None, reason) to abstain.
    Clean (fault None) returns input unchanged with empty diff."""
    fault, m = verdict["fault"], verdict["measures"]
    word = plan["word"]
    if fault is None:
        return copy.deepcopy(pose_frames), {}
    if fault == "wrong-word":
        return None, "wrong-word: detect + abstain/refuse repair (protocol 4.1)"
    if fault == "shuffled":
        return None, ("shuffled: temporal order withheld; poses are symmetric/"
                      "cyclic so order is underdetermined from plan timing "
                      "alone; abstain (protocol 4.2)")
    frames = copy.deepcopy(pose_frames)
    n = len(frames)
    if fault == "freeze":
        a, b = m["freeze_span"]  # detected constant-pose span, inclusive
        period = plan.get("period_frames")
        if word == "walk" and period:
            for i in range(a, b + 1):
                src = i + period if i + period < n else i - period
                if not (0 <= src < n) or a <= src <= b:
                    return None, "freeze: no unfrozen cycle source in faulted clip; abstain"
                frames[i] = copy.deepcopy(pose_frames[src])
            return frames, {"freeze_repair": "periodic-copy from faulted clip",
                            "span": [a, b], "period_frames": period}
        if a == 0 or b >= n - 1:
            return None, "freeze at clip boundary: no both-side boundaries; abstain"
        f0, f1 = pose_frames[a - 1], pose_frames[b + 1]
        for i in range(a, b + 1):
            t = (i - (a - 1)) / ((b + 1) - (a - 1))
            for bone in frames[i]["quats"]:
                frames[i]["quats"][bone] = _slerp(f0["quats"][bone], f1["quats"][bone], t)
            frames[i]["arm_loc"] = [f0["arm_loc"][k] + t * (f1["arm_loc"][k] - f0["arm_loc"][k])
                                    for k in range(3)]
        return frames, {"freeze_repair": "slerp boundary interpolation", "span": [a, b]}
    if fault == "shallow":
        if m["amplitude"] <= 0:
            return None, "shallow with zero measured amplitude; abstain"
        factor = plan["amplitude_target"] / m["amplitude"]
        lo, hi = SCALE_BOUNDS
        if not (lo <= factor <= hi):
            return None, f"shallow repair scale {factor:.3f} outside bounds {SCALE_BOUNDS}; abstain"
        for fr in frames:
            for bone, q in fr["quats"].items():
                fr["quats"][bone] = _slerp(neutral_quats[bone], q, factor)
            fr["arm_loc"] = [v * factor for v in fr["arm_loc"]]
        return frames, {"shallow_repair": "scale deviation-from-neutral",
                        "factor": round(factor, 4),
                        "measured_amplitude": m["amplitude"],
                        "plan_target": plan["amplitude_target"]}
    if fault == "foot-skate":
        if word == "walk":
            measured = m["walk"]["median_stance_speed_mps"]
            declared = plan["declared_stance_speed_mps"]
            if measured is None:
                return None, "foot-skate with no measured stance speed; abstain"
            drift_rate = declared - measured  # m/s of root drift in +Y
            fps = plan["fps"]
            for i, fr in enumerate(frames):
                fr["arm_loc"][1] -= drift_rate * ((i / fps) - ((n - 1) / fps) / 2)
            return frames, {"skate_repair": "subtract measured root-drift ramp",
                            "drift_rate_mps": round(drift_rate, 4)}
        centroid = m["walk"]["foot_centroid_y"]
        med = sorted(centroid)[len(centroid) // 2]
        for i, fr in enumerate(frames):
            fr["arm_loc"][1] -= (centroid[i] - med)
        return frames, {"skate_repair": "recenter planted-foot centroid",
                        "drift_range_m": m["walk"]["foot_centroid_y_range_m"]}
    return None, f"no declared repair for fault {fault!r}; abstain"

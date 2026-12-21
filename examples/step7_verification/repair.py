"""Step7 repair: ONE pose/clip-parameter knob per round (protocol V1/V6).

Reads only the verifier diagnosis + measures + packet + current clip
parameters. Never touches geometry, mesh, weights, bone rest pose, or
packet bars. Returns (new_params, diff) or (None, reason) to abstain/reject.
Declared parameter bounds are enforced; needing a value outside them
abstains instead of widening bounds.
"""
import copy

BOUNDS = {  # declared pose-parameter bounds, frozen in the packet set
    "motion_scale": (0.0, 1.0),
    "raise_deg": (90.0, 135.0),
    "wave_amp_deg": (10.0, 40.0),
    "bow_total_deg": (35.0, 65.0),
    "stride_m": (0.18, 0.60),
}


def _set(params, knob, value):
    lo, hi = BOUNDS[knob]
    if not (lo <= value <= hi):
        return None, f"repair {knob}={value:.3f} outside declared bounds [{lo},{hi}]"
    new = copy.deepcopy(params)
    old = new[knob]
    new[knob] = round(value, 4)
    return new, {knob: {"old": old, "new": new[knob]}}


def repair(params, packet, verdict):
    fault, m = verdict["fault"], verdict["measures"]
    if fault is None:
        return params, {}  # V8: fault-free clip is left untouched
    if fault == "wrong-word":
        return None, "wrong-word rejected/re-planned, never relabelled or repaired into packet word"
    if fault == "freeze":
        return _set(params, "motion_scale", 1.0)
    if fault == "shuffled":
        # Packet phases require monotonic timing; restoring monotonic frame
        # order is the single timing knob. Frame content/poses unchanged.
        new = copy.deepcopy(params)
        old = new["frame_order"]
        new["frame_order"] = list(range(len(old)))
        return new, {"frame_order": {"old": "shuffled-permutation",
                                     "new": "monotonic-identity"}}
    if fault == "shallow-bow":
        peak = m["bow"]["peak_total_pitch_deg"]
        target = packet["bars"]["bow_target_total_pitch_deg"]
        if peak <= 0:
            return None, "shallow-bow with zero measured pitch: cannot scale, abstain"
        return _set(params, "bow_total_deg", params["bow_total_deg"] * target / peak)
    if fault == "foot-skate":
        speed = m["walk"]["median_stance_speed_mps"]
        declared = packet["declared_root_speed_mps"]
        if not speed or speed <= 0:
            return None, "foot-skate with no positive measured stance speed: abstain"
        return _set(params, "stride_m", params["stride_m"] * declared / speed)
    if fault == "insufficient-wave":
        if m["hello"]["peak_hand_z_m"] < 1.60:
            return _set(params, "raise_deg", min(135.0, params["raise_deg"] * 1.12))
        return _set(params, "wave_amp_deg", min(40.0, params["wave_amp_deg"] * 1.3))
    return None, f"no declared repair knob for fault {fault!r}: abstain/escalate"

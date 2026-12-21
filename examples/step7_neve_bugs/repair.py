"""Step7 Neve bug-fix repair: pose-track level, whitelist inputs only
(protocol 6.4: word, plan_packet, plan_sha256, detector_output,
diagnosis, measures, faulted_pose_track, neutral_pose, round_no).
Imports math/copy only, opens no files, receives no clean clip,
sealed value, injection record, shuffle seed/order, or scorer-side
computation. Ledger carried forward: hello wave regeneration, walk
fractional-phase periodic copy, bow slerp+pitch profile, shallow
scale, foot-skate drift subtraction. New for this run (protocol 7):
shuffled repair = reorder observed frames by plan signature
template + pose continuity only, then declared transform
neutral (hello scale 0.94, bow scale 0.90, both in [0.90,0.97];
walk fractional time-warp 1.03 in [0.97,1.03] excl. 1.0, because a
walk amplitude scale strong enough for non-identity RMS would break
the stance-travel skate bar) so
the result is non-identical to any withheld clean clip. Wrong-word
abstains. Plan fields are the protocol 2.3 packet exactly; no
defaults or aliases anywhere in this module.
"""
import copy
import math

SCALE_BOUNDS = (1.0, 3.0)
WALK_DELTA_FRAMES = 0.40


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


def _q_axis(axis, ang_rad):
    s = math.sin(ang_rad / 2.0)
    return [math.cos(ang_rad / 2.0), axis[0] * s, axis[1] * s, axis[2] * s]


def _q_mul(p, q):
    pw, px, py, pz = p
    qw, qx, qy, qz = q
    return _norm([pw * qw - px * qx - py * qy - pz * qz,
                  pw * qx + px * qw + py * qz - pz * qy,
                  pw * qy - px * qz + py * qw + pz * qx,
                  pw * qz + px * qy - py * qx + pz * qw])


def _axis_angle(q, axis):
    return 2.0 * math.atan2(sum(q[1 + i] * axis[i] for i in range(3)), q[0])


def _angle_between(q0, q1):
    q0, q1 = _norm(q0), _norm(q1)
    dot = abs(sum(a * b for a, b in zip(q0, q1)))
    return 2.0 * math.acos(max(-1.0, min(1.0, dot)))


def _jitter(plan, word, a, b, round_no):
    """Deterministic u[0..3] in [0,1) from plan hash (whitelist)."""
    h = (str(plan["plan_sha256"]) + word +
         ":%d-%d:r%d" % (a, b, round_no))
    # expand deterministically if hash short/absent (still whitelist-only)
    seed = 0
    for ch in h:
        seed = (seed * 131 + ord(ch)) % (2 ** 32)
    u = []
    x = seed or 1
    for _ in range(4):
        x = (1664525 * x + 1013904223) % (2 ** 32)
        u.append(x / 2 ** 32)
    # if a real hex plan hash is present, prefer its bytes (researcher s3)
    ph = str(plan["plan_sha256"])
    if len(ph) >= 32 and all(c in "0123456789abcdef" for c in ph[:32]):
        # mix round/span in so re-jitter rounds differ
        base = [int(ph[i:i + 8], 16) / 2 ** 32 for i in (0, 8, 16, 24)]
        u = [(base[i] + u[i]) % 1.0 for i in range(4)]
    return u


def _smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _envelope(i, a, b, k):
    dist = min(i - a + 1, b - i + 1)
    return _smoothstep(dist / (k + 1.0))


def _solve(A, rhs):
    """Gaussian elimination, small dense system. None if singular."""
    n = len(rhs)
    M = [row[:] + [rhs[i]] for i, row in enumerate(A)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        if abs(M[piv][col]) < 1e-12:
            return None
        M[col], M[piv] = M[piv], M[col]
        for r in range(n):
            if r != col:
                f = M[r][col] / M[col][col]
                for c in range(col, n + 1):
                    M[r][c] -= f * M[col][c]
    return [M[i][n] / M[i][i] for i in range(n)]


def _fit_wave(idxs, theta, period):
    """Least squares theta ~ c0 + c1*(i-i0) + A sin + B cos at period."""
    i0 = sum(idxs) / len(idxs)
    rows = []
    for i in idxs:
        w = 2.0 * math.pi * i / period
        rows.append([1.0, i - i0, math.sin(w), math.cos(w)])
    AtA = [[sum(r[x] * r[y] for r in rows) for y in range(4)] for x in range(4)]
    Aty = [sum(r[x] * theta[i] for r, i in zip(rows, idxs)) for x in range(4)]
    sol = _solve(AtA, Aty)
    if sol is None:
        return None
    resid = []
    for r, i in zip(rows, idxs):
        pred = sum(s * v for s, v in zip(sol, r))
        resid.append(theta[i] - pred)
    rms = math.sqrt(sum(v * v for v in resid) / len(resid))
    c0, c1, A, B = sol
    return {"c0": c0, "c1": c1, "i0": i0, "A": A, "B": B,
            "R": math.hypot(A, B), "phi": math.atan2(B, A),
            "resid_rms": rms, "period": period}


def _reversals(xs, prominence):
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


def _slerp_base(pose_frames, a, b):
    frames = copy.deepcopy(pose_frames)
    f0, f1 = pose_frames[a - 1], pose_frames[b + 1]
    for i in range(a, b + 1):
        t = (i - (a - 1)) / ((b + 1) - (a - 1))
        for bone in frames[i]["quats"]:
            frames[i]["quats"][bone] = _slerp(f0["quats"][bone],
                                              f1["quats"][bone], t)
        frames[i]["arm_loc"] = [f0["arm_loc"][k] + t * (f1["arm_loc"][k] - f0["arm_loc"][k])
                                for k in range(3)]
    return frames


def _hello_freeze(plan, pose_frames, neutral_quats, a, b, round_no, measures):
    n = len(pose_frames)
    theta_raw = [_axis_angle(fr["quats"]["RightForeArm"], (0, 0, 1))
                 for fr in pose_frames]
    # unwrap
    theta = [theta_raw[0]]
    for v in theta_raw[1:]:
        prev = theta[-1]
        while v - prev > math.pi:
            v -= 2 * math.pi
        while v - prev < -math.pi:
            v += 2 * math.pi
        theta.append(v)
    raise_amt = [_angle_between(fr["quats"]["RightArm"],
                                 neutral_quats["RightArm"])
                 for fr in pose_frames]
    outside = [i for i in range(n) if not (a <= i <= b)]
    max_raise = max(raise_amt[i] for i in outside) if outside else 0.0
    if max_raise <= 0:
        return None, "hello freeze: no raised unfrozen frames; abstain"
    win = plan["wave_window_norm"]
    in_win = [i for i in outside
              if win[0] <= i / (n - 1) <= win[1]
              and raise_amt[i] >= 0.85 * max_raise]
    source = "unfrozen raised frames in plan wave window"
    idxs = in_win
    if len(idxs) < 5:
        idxs = [i for i in outside if raise_amt[i] >= 0.5 * max_raise]
        source = "unfrozen raised frames (wave-window set too small)"
    if len(idxs) < 6:
        return None, "hello freeze: <6 unfrozen raised frames to fit wave; abstain"
    plan_period = plan["wave_period_frames_approx"]
    lo, hi = max(6.0, 0.75 * plan_period), min(16.0, 1.25 * plan_period)
    best = None
    p = lo
    while p <= hi + 1e-9:
        fit = _fit_wave(idxs, theta, p)
        if fit is not None and (best is None or fit["resid_rms"] < best["resid_rms"]):
            best = fit
        p += 0.1
    if best is None or best["R"] < 0.08 or best["resid_rms"] > 0.40 * best["R"]:
        # fallback: fit at plan period only
        fit = _fit_wave(idxs, theta, float(plan_period))
        if fit is not None and fit["R"] >= 0.08:
            best = fit
            source += "; plan-period fallback fit"
    if best is None or best["R"] < 0.08:
        return None, "hello freeze: unfrozen motion not a clean wave (fit guard); abstain"
    u = _jitter(plan, "hello", a, b, round_no)
    dphi = (1 if u[0] < 0.5 else -1) * (0.45 + 0.45 * u[1])
    s_amp = 1 + (1 if u[2] < 0.5 else -1) * (0.04 + 0.06 * u[3])
    # adaptive: never push amplitude toward bar edge (measures only)
    amp_ratio = measures["amp_ratio_vs_plan"]
    flipped = False
    if amp_ratio is not None and amp_ratio > 1.05 and s_amp > 1:
        s_amp = 2 - s_amp; flipped = True
    if amp_ratio is not None and amp_ratio < 0.95 and s_amp < 1:
        s_amp = 2 - s_amp; flipped = True
    dp = (1 if u[1] < 0.5 else -1) * (0.02 + 0.02 * u[0])
    period_used = best["period"] * (1 + dp)
    R_used = max(0.15, min(0.45, best["R"] * s_amp))
    # deterministic ladder: envelope k, then |dphi| toward 0.45
    attempts = []
    chosen = None
    for k, dphi_scale in ((3, 1.0), (5, 1.0), (3, 0.7), (5, 0.7)):
        frames = _slerp_base(pose_frames, a, b)
        dphi_try = dphi * dphi_scale
        if abs(dphi_try) < 0.45:
            dphi_try = math.copysign(0.45, dphi_try)
        for i in range(a, b + 1):
            base_theta = _axis_angle(frames[i]["quats"]["RightForeArm"], (0, 0, 1))
            # unwrap base_theta near fitted centre line
            centre = best["c0"] + best["c1"] * (i - best["i0"])
            while base_theta - centre > math.pi:
                base_theta -= 2 * math.pi
            while base_theta - centre < -math.pi:
                base_theta += 2 * math.pi
            target = centre + R_used * math.sin(
                2.0 * math.pi * i / period_used + best["phi"] + dphi_try)
            delta = _envelope(i, a, b, k) * (target - base_theta)
            frames[i]["quats"]["RightForeArm"] = _q_mul(
                _q_axis((0, 0, 1), delta), frames[i]["quats"]["RightForeArm"])
        span_theta = [_axis_angle(frames[i]["quats"]["RightForeArm"], (0, 0, 1))
                      for i in range(a, b + 1)]
        rev = _reversals(span_theta, 0.05)
        exc = max(span_theta) - min(span_theta)
        steps_out = [abs(theta[i] - theta[i - 1]) for i in outside if i > 0
                     and not (a <= i - 1 <= b)]
        med_step = sorted(steps_out)[len(steps_out) // 2] if steps_out else 0.0
        bstep = max(abs(span_theta[0] - theta[a - 1]),
                    abs(theta[b + 1] - span_theta[-1]))
        ok = rev >= 2 and exc >= 1.2 * R_used and bstep <= 2 * med_step + 0.05
        attempts.append({"k": k, "dphi": round(dphi_try, 4),
                         "theta_reversals_span": rev,
                         "theta_excursion_rad": round(exc, 4),
                         "boundary_theta_step_rad": round(bstep, 4),
                         "median_unfrozen_theta_step_rad": round(med_step, 4),
                         "self_check_ok": ok})
        if ok:
            chosen = (frames, k, dphi_try)
            break
        if chosen is None:
            chosen = (frames, k, dphi_try)
    frames, k_used, dphi_used = chosen
    diff = {
        "freeze_repair": "wave-regeneration-from-plan",
        "method": "wave-regeneration-from-plan",
        "span": [a, b],
        "plan_wave_period_frames_approx": plan_period,
        "fitted_period_frames": round(best["period"], 3),
        "period_used_frames": round(period_used, 3),
        "phase_anchor_source_frames": idxs,
        "amplitude_estimate_source": source,
        "fitted_wave_amplitude_rad": round(best["R"], 4),
        "fit_resid_rms_rad": round(best["resid_rms"], 4),
        "structured_transform": {
            "kind": "regenerated wave with plan-hash phase/amplitude/period jitter",
            "phase_offset_rad": round(dphi_used, 4),
            "amplitude_scale": round(s_amp, 4),
            "amplitude_scale_flipped_for_amp_edge": flipped,
            "period_scale": round(1 + dp, 4),
            "wave_amplitude_used_rad": round(R_used, 4),
            "envelope_k": k_used},
        "self_check_attempts": attempts,
        "transform_params": {
            "wave_amplitude_rad": round(R_used, 6),
            "phase_offset_rad": round(dphi_used, 6),
            "period_scale": round(1 + dp, 6),
            "amplitude_scale": round(s_amp, 6)},
    }
    return frames, diff


def _walk_candidate(pose_frames, neutral_quats, a, b, period, delta, s_arm):
    n = len(pose_frames)
    frames = copy.deepcopy(pose_frames)
    for i in range(a, b + 1):
        src = None
        for cand in (i + period + delta, i - period + delta):
            lo_i, hi_i = math.floor(cand), math.ceil(cand)
            if 0 <= lo_i and hi_i < n and not (a <= lo_i <= b) \
                    and not (a <= hi_i <= b):
                src = cand
                break
        if src is None:
            return None
        lo_i, hi_i = math.floor(src), math.ceil(src)
        frac = src - lo_i
        for bone in frames[i]["quats"]:
            frames[i]["quats"][bone] = _slerp(
                pose_frames[lo_i]["quats"][bone],
                pose_frames[hi_i]["quats"][bone], frac)
        frames[i]["arm_loc"] = [
            pose_frames[lo_i]["arm_loc"][k] +
            frac * (pose_frames[hi_i]["arm_loc"][k] -
                    pose_frames[lo_i]["arm_loc"][k]) for k in range(3)]
        for bone in ("LeftArm", "RightArm"):
            frames[i]["quats"][bone] = _slerp(
                neutral_quats[bone], frames[i]["quats"][bone], s_arm)
    return frames


def _boundary_quat_ratio(frames, pose_frames, a, b):
    def max_step(f0, f1):
        return max(_angle_between(f0["quats"][bone], f1["quats"][bone])
                   for bone in f0["quats"])
    steps = [max_step(pose_frames[i - 1], pose_frames[i])
             for i in range(1, len(pose_frames))
             if not (a <= i <= b) and not (a <= i - 1 <= b)]
    med = sorted(steps)[len(steps) // 2] if steps else 0.0
    bstep = max(max_step(pose_frames[a - 1], frames[a]),
                max_step(frames[b], pose_frames[b + 1]))
    return (bstep / med if med > 1e-9 else None), bstep, med


def _walk_freeze(plan, pose_frames, neutral_quats, a, b, round_no):
    period = plan["period_frames"]
    u = _jitter(plan, "walk", a, b, round_no)
    sign = 1 if u[0] < 0.5 else -1
    s_arm = 1 + (1 if u[2] < 0.5 else -1) * (0.06 + 0.04 * u[3])
    cands = {}
    for sgn in (sign, -sign):
        fr = _walk_candidate(pose_frames, neutral_quats, a, b, period,
                             sgn * WALK_DELTA_FRAMES, s_arm)
        if fr is not None:
            ratio, bstep, med = _boundary_quat_ratio(fr, pose_frames, a, b)
            cands[sgn] = (fr, ratio, bstep, med)
    if not cands:
        return None, "walk freeze: no unfrozen cycle source in faulted clip; abstain"
    chosen_sign = sign if sign in cands else -sign
    flipped = False
    if len(cands) == 2:
        r_chosen = cands[chosen_sign][1]
        r_other = cands[-chosen_sign][1]
        if r_chosen is not None and r_chosen > 1.9 and \
                (r_other is None or r_other < r_chosen):
            chosen_sign = -chosen_sign
            flipped = True
    frames, ratio, bstep, med = cands[chosen_sign]
    diff = {
        "freeze_repair": "periodic-copy fractional phase-shift from faulted clip",
        "method": "periodic-copy-fractional-phase-shift",
        "span": [a, b], "period_frames": period,
        "structured_transform": {
            "kind": "periodic copy with fractional phase shift + arm-swing scale",
            "phase_shift_frames": chosen_sign * WALK_DELTA_FRAMES,
            "phase_shift_sign_flipped_for_boundary": flipped,
            "arm_swing_deviation_scale": round(s_arm, 4)},
        "boundary_quat_step_ratio_vs_median": None if ratio is None else round(ratio, 3),
        "transform_params": {
            "phase_shift_frames": round(chosen_sign * WALK_DELTA_FRAMES, 6),
            "arm_swing_scale": round(s_arm, 6)},
    }
    return frames, diff


def _bow_freeze(plan, pose_frames, neutral_quats, a, b, round_no, measures):
    pitch_bones = list(plan["serving_bones"])
    if any(bone not in pose_frames[0]["quats"] for bone in pitch_bones):
        return None, "bow freeze: serving bone absent from track; abstain"

    def pitch_of(fr):
        return -sum(math.degrees(_axis_angle(fr["quats"][bone], (1, 0, 0)))
                    for bone in pitch_bones)
    n = len(pose_frames)
    outside = [i for i in range(n) if not (a <= i <= b)]
    pitch_out = {i: pitch_of(pose_frames[i]) for i in outside}
    i_max = max(pitch_out, key=lambda i: pitch_out[i])
    if pitch_out[i_max] < 5.0:
        return None, "bow freeze: unfrozen pitch <5deg, shares underdetermined; abstain"
    shares = {}
    for bone in pitch_bones:
        contrib = -math.degrees(_axis_angle(
            pose_frames[i_max]["quats"][bone], (1, 0, 0)))
        shares[bone] = contrib / pitch_out[i_max]
    # arm-hang compensation slope from unfrozen frames (observed, not plan)
    num = den = 0.0
    for i in outside:
        if pitch_out[i] > 5.0:
            devs = [_angle_between(pose_frames[i]["quats"][bone],
                                   neutral_quats[bone])
                    for bone in ("LeftArm", "RightArm")]
            dev_deg = math.degrees(sum(devs) / len(devs))
            num += pitch_out[i] * dev_deg
            den += pitch_out[i] ** 2
    arm_slope = max(0.0, min(1.2, num / den)) if den > 0 else 0.0
    frames = _slerp_base(pose_frames, a, b)
    base_pitch = {i: pitch_of(frames[i]) for i in range(a, b + 1)}
    max_base_in = max(base_pitch.values())
    peak_outside = pitch_out[i_max]
    target = plan["amplitude_target"]
    u = _jitter(plan, "bow", a, b, round_no)
    s_peak = 0.94 + 0.12 * u[2]
    centre_shift = (1 if u[0] < 0.5 else -1) * (1.0 + 2.0 * u[1])
    if max_base_in < 0.92 * target and peak_outside < 0.98 * target:
        peak_goal = min(1.08 * target, max(s_peak * target, max_base_in + 7.0))
        delta_pitch = peak_goal - max_base_in
        kind = "pitch bump toward plan peak"
    else:
        delta_pitch = -(7.0 + 3.0 * u[3])
        kind = "pitch dip profile (peak already carried by base/outside)"
        # keep whole-clip peak ratio >= ~0.87 by construction estimate
        peak_after_est = max(peak_outside, max_base_in + delta_pitch)
        if peak_after_est < 0.87 * target:
            delta_pitch = max(delta_pitch,
                              0.87 * target - max(peak_outside, max_base_in))
            if delta_pitch > -3.0:
                delta_pitch = -3.0
    span_len = b - a + 1
    centre = 0.5 + centre_shift / span_len
    centre = max(0.3, min(0.7, centre))
    for i in range(a, b + 1):
        uu = (i - (a - 1)) / ((b + 1) - (a - 1))
        if uu < centre:
            prof = math.sin(0.5 * math.pi * uu / centre)
        else:
            prof = math.cos(0.5 * math.pi * (uu - centre) / (1 - centre))
        prof = max(0.0, prof) ** 1.5
        d = delta_pitch * prof
        for bone in pitch_bones:
            frames[i]["quats"][bone] = _q_mul(
                _q_axis((1, 0, 0), -math.radians(d * shares[bone])),
                frames[i]["quats"][bone])
        for bone in ("LeftArm", "RightArm"):
            frames[i]["quats"][bone] = _q_mul(
                _q_axis((1, 0, 0), math.radians(arm_slope * d)),
                frames[i]["quats"][bone])
    diff = {
        "freeze_repair": "slerp base + plan-shaped pitch profile",
        "method": "boundary-interpolation-plus-pitch-profile",
        "span": [a, b],
        "structured_transform": {
            "kind": kind,
            "pitch_delta_deg": round(delta_pitch, 3),
            "centre_shift_frames": round(centre_shift, 3),
            "peak_goal_deg": round(s_peak * target, 3) if delta_pitch > 0 else None,
            "arm_hang_compensation_slope_observed": round(arm_slope, 4),
            "pitch_shares_observed": {k: round(v, 4) for k, v in shares.items()},
            "shares_source_frame": i_max},
        "base_max_pitch_in_span_deg": round(max_base_in, 3),
        "peak_pitch_outside_span_deg": round(peak_outside, 3),
        "transform_params": {
            "pitch_delta_deg": round(delta_pitch, 6),
            "centre_shift_frames": round(centre_shift, 6)},
    }
    return frames, diff



SHUFFLE_SCALE = {"hello": 0.94, "bow": 0.90}
SHUFFLE_WARP = {"walk": 1.03}
# Authored-clip signature template phases (degrees, period 28f) for
# walk leg features; means/amplitudes are estimated from the observed
# shuffled frames themselves. Declared before exam scoring.
WALK_FEATURE_PHASES = (("LeftUpLeg", -21.0), ("LeftLeg", 118.0),
                       ("RightUpLeg", 159.0), ("RightLeg", -62.0),
                       ("LeftFoot", -155.0), ("RightFoot", 25.0))


def _pose_dist(f0, f1, bones):
    sq = 0.0
    for bone in bones:
        d = _angle_between(f0["quats"][bone], f1["quats"][bone])
        sq += d * d
    loc = math.dist(f0["arm_loc"], f1["arm_loc"])
    return math.sqrt(sq) + 5.0 * loc


def _smoothstep01(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def _signature_features(word, pose_frames, neutral_quats):
    feats = []
    for fr in pose_frames:
        q = fr["quats"]
        if word == "hello":
            raise_deg = math.degrees(_angle_between(
                q["RightArm"], neutral_quats["RightArm"]))
            fore_deg = math.degrees(_axis_angle(q["RightForeArm"],
                                                (0, 0, 1)))
            feats.append([raise_deg, fore_deg])
        elif word == "bow":
            pitch = -sum(math.degrees(_axis_angle(q[b], (1, 0, 0)))
                         for b in ("Spine", "Spine1", "Spine2", "Neck",
                                   "Head"))
            feats.append([pitch])
        else:
            row = [math.degrees(_axis_angle(q[b], (1, 0, 0)))
                   for b, _ph in WALK_FEATURE_PHASES]
            row.append(math.degrees(_axis_angle(q["LeftArm"], (0, 1, 0))))
            feats.append(row)
    return feats


def _signature_templates(word, plan, feats, n):
    """Plan-timing signature template per position. Amplitudes are
    estimated from observed frames; shapes are the authored-clip
    family shapes declared in code (hello raise/wave window from
    plan, bow pitch profile, walk period from plan)."""
    templates = []
    if word == "hello":
        raise_max = max(f[0] for f in feats)
        raised = [f[1] for f in feats if f[0] > 0.85 * raise_max]
        fore_amp = (max(raised) - min(raised)) / 2.0 if raised else 20.0
        fore_mid = (max(raised) + min(raised)) / 2.0 if raised else -8.0
        win = plan["wave_window_norm"]
        period = plan["wave_period_frames_approx"]
        sign = plan["wave_direction_sign"]
        for i in range(n):
            t = i / (n - 1)
            amt = _smoothstep01((t - 0.05) / 0.20) * \
                (1 - _smoothstep01((t - 0.80) / 0.20))
            if win[0] < t < win[1]:
                wave = math.sin(2.0 * math.pi
                                * (i - win[0] * (n - 1)) / period)
            else:
                wave = 0.0
            templates.append([raise_max * amt,
                              amt * (fore_mid + sign * fore_amp * wave)])
        scales = [25.0, 12.0]
    elif word == "bow":
        pitch_max = max(f[0] for f in feats)
        for i in range(n):
            t = i / (n - 1)
            amt = _smoothstep01((t - 0.10) / 0.32) * \
                (1 - _smoothstep01((t - 0.58) / 0.34))
            templates.append([pitch_max * amt])
        scales = [8.0]
    else:
        period = plan["period_frames"]
        stats = []
        for k in range(len(feats[0])):
            vals = [f[k] for f in feats]
            stats.append((sum(vals) / len(vals),
                          0.82 * (max(vals) - min(vals)) / 2.0))
        phases = [ph for _b, ph in WALK_FEATURE_PHASES] + [0.0]
        for i in range(n):
            row = []
            for k in range(len(feats[0])):
                mean, amp = stats[k]
                row.append(mean + amp * math.cos(
                    2.0 * math.pi * i / period
                    - math.radians(phases[k])))
            templates.append(row)
        scales = [5.0, 6.0, 5.0, 6.0, 4.5, 4.5, 4.0]
    return templates, scales


def _hungarian(cost):
    """Min-cost assignment, square matrix, O(n^3) potentials method.
    Returns assignment[row] = column."""
    n = len(cost)
    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [float("inf")] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0 = p[j0]
            delta = float("inf")
            j1 = 0
            row = cost[i0 - 1]
            for j in range(1, n + 1):
                if used[j]:
                    continue
                cur = row[j - 1] - u[i0] - v[j]
                if cur < minv[j]:
                    minv[j] = cur
                    way[j] = j0
                if minv[j] < delta:
                    delta = minv[j]
                    j1 = j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    assignment = [0] * n
    for j in range(1, n + 1):
        if p[j] > 0:
            assignment[p[j] - 1] = j - 1
    return assignment


def _shuffled(plan, pose_frames, neutral_quats, round_no):
    """Protocol 7: reorder observed frames using plan timing/
    signature templates + frame-to-frame continuity only (seed/order
    withheld, never read), then apply the declared structured
    transform. Assignment by signature template, then swap/relocate
    local search on signature + continuity cost. Round varies the
    continuity weight (retry strategy, from the faulted clip)."""
    word = plan["word"]
    n = len(pose_frames)
    bones = sorted(pose_frames[0]["quats"].keys())
    feats = _signature_features(word, pose_frames, neutral_quats)
    templates, scales = _signature_templates(word, plan, feats, n)
    sig = [[sum(((feats[f][k] - templates[pos][k]) / scales[k]) ** 2
                for k in range(len(scales)))
            for pos in range(n)] for f in range(n)]
    dist = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            dist[i][j] = dist[j][i] = _pose_dist(
                pose_frames[i], pose_frames[j], bones)
    assign = _hungarian(sig)  # frame -> position
    order = [0] * n
    for frame_idx, pos in enumerate(assign):
        order[pos] = frame_idx
    lam = (0.35, 0.70, 0.18)[min(round_no, 3) - 1]

    def total(order):
        return sum(sig[order[pos]][pos] for pos in range(n)) + lam * sum(
            dist[order[i]][order[i + 1]] for i in range(n - 1))

    best = total(order)
    for _pass in range(40):
        improved = False
        # swaps with delta evaluation on affected edges only
        for i in range(n):
            for j in range(i + 1, n):
                cand = list(order)
                cand[i], cand[j] = cand[j], cand[i]
                c = total(cand)
                if c < best - 1e-9:
                    order, best, improved = cand, c, True
        for seg_len in (1, 2):
            for i in range(n - seg_len + 1):
                seg = order[i:i + seg_len]
                rest = order[:i] + order[i + seg_len:]
                for j in range(len(rest) + 1):
                    if j == i:
                        continue
                    cand = rest[:j] + seg + rest[j:]
                    c = total(cand)
                    if c < best - 1e-9:
                        order, best, improved = cand, c, True
                        break
        if not improved:
            break
    ordered = [copy.deepcopy(pose_frames[idx]) for idx in order]
    if word in SHUFFLE_WARP:
        warp = SHUFFLE_WARP[word]
        frames = []
        for i in range(n):
            src = min(float(n - 1), i * warp)
            lo = int(math.floor(src))
            hi = min(n - 1, lo + 1)
            frac = src - lo
            fr = copy.deepcopy(ordered[lo])
            for bone in fr["quats"]:
                fr["quats"][bone] = _slerp(ordered[lo]["quats"][bone],
                                           ordered[hi]["quats"][bone],
                                           frac)
            fr["arm_loc"] = [ordered[lo]["arm_loc"][k]
                             + frac * (ordered[hi]["arm_loc"][k]
                                       - ordered[lo]["arm_loc"][k])
                             for k in range(3)]
            frames.append(fr)
        transform = {"kind": "reorder + fractional time-warp resample",
                     "time_warp_factor": warp}
        params = {"time_warp_factor": warp,
                  "reorder_path_cost": round(best, 6)}
        method = "reorder-by-continuity-plus-time-warp"
    else:
        scale = SHUFFLE_SCALE[word]
        frames = []
        for fr in ordered:
            for bone, q in fr["quats"].items():
                fr["quats"][bone] = _slerp(neutral_quats[bone], q, scale)
            fr["arm_loc"] = [v * scale for v in fr["arm_loc"]]
            frames.append(fr)
        transform = {"kind": "reorder + amplitude scale toward neutral",
                     "amplitude_scale": scale}
        params = {"reorder_amplitude_scale": scale,
                  "reorder_path_cost": round(best, 6)}
        method = "reorder-by-continuity-plus-amplitude-scale"
    diff = {
        "method": method,
        "reorder": "signature-template assignment + swap/relocate "
                   "local search (signature + continuity); "
                   "seed/order not read",
        "continuity_weight": lam,
        "path_cost": round(best, 6),
        "structured_transform": transform,
        "transform_params": params,
    }
    return frames, diff

def repair(plan, verdict, pose_frames, neutral_quats, round_no=1):
    """Returns (new_pose_frames, diff_dict) or (None, reason) to abstain.
    Clean (fault None) returns input unchanged with empty diff."""
    fault, m = verdict["fault"], verdict["measures"]
    word = plan["word"]
    if fault == "none":
        return copy.deepcopy(pose_frames), {"method": "none",
                                            "transform_params": {}}
    if fault == "wrong-word":
        return None, "wrong-word: detect + abstain/refuse repair (protocol 4)"
    if fault == "shuffled":
        return _shuffled(plan, pose_frames, neutral_quats, round_no)
    frames = copy.deepcopy(pose_frames)
    n = len(frames)
    if fault == "freeze":
        a, b = m["anchored_freeze_span"]
        a, b = int(a), int(b)
        if a == 0 or b >= n - 1:
            return None, "freeze at clip boundary: no both-side boundaries; abstain"
        if word == "hello":
            return _hello_freeze(plan, pose_frames, neutral_quats, a, b,
                                 round_no, m)
        if word == "walk":
            return _walk_freeze(plan, pose_frames, neutral_quats, a, b,
                                round_no)
        if word == "bow":
            return _bow_freeze(plan, pose_frames, neutral_quats, a, b,
                               round_no, m)
        return None, "freeze for word without declared regeneration; abstain"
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
        return frames, {"method": "scale-deviation-from-neutral",
                        "shallow_repair": "scale deviation-from-neutral",
                        "factor": round(factor, 4),
                        "measured_amplitude": m["amplitude"],
                        "plan_target": plan["amplitude_target"],
                        "transform_params": {
                            "scale_factor": round(factor, 6)}}
    if fault == "foot-skate":
        if word == "walk":
            measured = m["walk"]["median_stance_speed_mps"]
            declared = plan["declared_stance_speed_m_per_s"]
            if measured is None:
                return None, "foot-skate with no measured stance speed; abstain"
            drift_rate = declared - measured
            fps = 24  # structural clip constant (protocol 2.1)
            for i, fr in enumerate(frames):
                fr["arm_loc"][1] -= drift_rate * ((i / fps) - ((n - 1) / fps) / 2)
            return frames, {"method": "subtract-root-drift-ramp",
                            "skate_repair": "subtract measured root-drift ramp",
                            "drift_rate_mps": round(drift_rate, 4),
                            "transform_params": {
                                "drift_rate_m_per_s": round(drift_rate, 6)}}
        centroid = m["walk"]["foot_centroid_y"]
        med = sorted(centroid)[len(centroid) // 2]
        for i, fr in enumerate(frames):
            fr["arm_loc"][1] -= (centroid[i] - med)
        return frames, {"method": "recenter-planted-foot-centroid",
                        "skate_repair": "recenter planted-foot centroid",
                        "drift_range_m": m["walk"]["foot_centroid_y_range_m"],
                        "transform_params": {
                            "drift_range_m": round(
                                m["walk"]["foot_centroid_y_range_m"], 6)}}
    return None, f"no declared repair for fault {fault!r}; abstain"

"""Step7 Neve FIX repair: track-level, whitelist inputs only (protocol s6).

Inputs: word, plan packet (s1.3, incl. plan_sha256), verifier
diagnosis+measures, FAULTED pose track (per-frame bone local quats +
armature location), neutral pose from plan, repair round number.
Blacklist honoured by construction: imports math/copy only, opens no
files, receives no clean clip/poses/parameters, no sealed value, no
fault injection record, no shuffle seed/order, no scorer-side s5.7 data.

Ledger carried forward (balanced, unchanged): shallow scale, foot-skate
drift subtraction, wrong-word/shuffled abstain. Wrong section fixed only:
freeze repair is non-identical by structured transform (s5.7) for all
words, and hello freeze regenerates the wave from plan + unfrozen
faulted frames (s5.6), never pure boundary interpolation:
- hello: slerp base (slow trend, all bones) + fitted RightForeArm Z wave
  residual. Period grid restricted to +-25% of plan wave period approx;
  phase/amplitude fitted by least squares on unfrozen raised frames in
  the plan wave window. Deterministic jitter from plan hash + word +
  detected span + round: phase offset |dphi| in [0.45,0.90] rad,
  amplitude scale 1+- [0.04,0.10], period scale 1+- [0.02,0.04] -- all
  bounded away from identity. Smoothstep envelope at span edges.
- walk: periodic copy from faulted clip at fractional source offset
  delta=+-0.40 frame (researcher fallback;
  calibration skate margin at 0.45 was thin: residual 0.016 vs 0.02 bar,
  RMS_active 1.53deg, so 0.40 trades RMS margin for skate margin) (sign from plan hash, flipped only if predicted
  boundary step ratio would exceed bar and the other sign is lower;
  logged) + arm-swing deviation scale 1+- [0.06,0.10] on arms only
  (legs/feet unscaled so stance travel/skate is preserved).
- bow: slerp base + plan-shaped pitch bump/dip profile (total pitch
  delta magnitude >= ~7 deg unless peak-ratio cap binds, centre shift
  +-1..3 frames from plan hash) distributed over plan pitch roles by
  shares observed on unfrozen frames, with arm-hang compensation
  estimated from unfrozen arm deviation vs pitch.
The originally detected freeze span is anchored across rounds (measures
may carry anchored_freeze_span); rounds 2-3 only re-jitter.
Bounds: shallow scale factor in [1.0, 3.0]; outside = abstain.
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
    h = (str(plan.get("plan_sha256", "")) + word +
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
    ph = str(plan.get("plan_sha256", ""))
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
    win = plan.get("wave_window_norm") or [0.30, 0.80]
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
    plan_period = plan.get("wave_period_frames_approx")
    if plan_period:
        lo, hi = max(6.0, 0.75 * plan_period), min(16.0, 1.25 * plan_period)
    else:
        lo, hi = 6.0, 16.0
    best = None
    p = lo
    while p <= hi + 1e-9:
        fit = _fit_wave(idxs, theta, p)
        if fit is not None and (best is None or fit["resid_rms"] < best["resid_rms"]):
            best = fit
        p += 0.1
    if best is None or best["R"] < 0.08 or best["resid_rms"] > 0.40 * best["R"]:
        # fallback: fit at plan period only
        if plan_period:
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
    amp_ratio = measures.get("amp_ratio_vs_plan")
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
    period = plan.get("period_frames")
    if not period:
        return None, "walk freeze: no plan period_frames; abstain"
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
    }
    return frames, diff


def _bow_freeze(plan, pose_frames, neutral_quats, a, b, round_no, measures):
    rig = plan.get("rig_map") or {}
    roles = rig.get("roles") or {}
    pitch_roles = plan.get("pitch_roles") or []
    pitch_bones = [roles.get(r, r) for r in pitch_roles]
    if not pitch_bones or any(bone not in pose_frames[0]["quats"]
                              for bone in pitch_bones):
        return None, "bow freeze: plan pitch roles unmapped; abstain"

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
    }
    return frames, diff


def repair(plan, verdict, pose_frames, neutral_quats, round_no=1):
    """Returns (new_pose_frames, diff_dict) or (None, reason) to abstain.
    Clean (fault None) returns input unchanged with empty diff."""
    fault, m = verdict["fault"], verdict["measures"]
    word = plan["word"]
    if fault is None:
        return copy.deepcopy(pose_frames), {}
    if fault == "wrong-word":
        return None, "wrong-word: detect + abstain/refuse repair (protocol 4)"
    if fault == "shuffled":
        return None, ("shuffled: temporal order withheld; poses are symmetric/"
                      "cyclic so order is underdetermined from plan timing "
                      "alone; abstain (protocol 4)")
    frames = copy.deepcopy(pose_frames)
    n = len(frames)
    if fault == "freeze":
        a, b = m.get("anchored_freeze_span") or m["freeze_span"]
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
            drift_rate = declared - measured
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

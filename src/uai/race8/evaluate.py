"""Race-8 scoring against pre-registered bars (docs/RACE8_PROTOCOL.md)."""
import json, math, os, statistics, time
from .engine import (ACTS, APEX, FPS, GAIT, GROUND_Y, LIMITS, Springs,
                     channels_at, foot_targets, ik_2bone, pose_vector,
                     skeleton)

def _dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

def _chord_dev(points):
    (x0, y0), (x1, y1) = points[0], points[-1]
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1e-9
    return max(abs((x - x0) * dy - (y - y0) * dx) / n for x, y in points)

def run():
    r = {"bars": {}, "acts": {}}
    # 1 joint limits + 5 uniqueness
    viol, uniq, worst_run = [], [], 0
    for act, spec in ACTS.items():
        vecs = [pose_vector(act, f) for f in range(spec["frames"])]
        diffs = [_dist(a, b) for a, b in zip(vecs, vecs[1:])]
        uniq.append(sum(d > 1e-4 for d in diffs) / len(diffs))
        run_len = 1
        for d in diffs:
            run_len = run_len + 1 if d <= 1e-9 else 1
            worst_run = max(worst_run, run_len)
        for f in range(spec["frames"]):
            p = channels_at(act, f)
            for ch, (lo, hi) in LIMITS.items():
                if not lo - 1e-9 <= p[ch] <= hi + 1e-9:
                    viol.append([act, f, ch, p[ch]])
        r["acts"][act] = dict(frames=spec["frames"], loop=spec["loop"],
                              holds=spec["holds"], apex=APEX[act])
    r["bars"]["1_joint_limits"] = dict(violations=len(viol), sample=viol[:5],
                                       **{"pass": len(viol) == 0})
    r["bars"]["5_uniqueness"] = dict(min_unique_frac=min(uniq),
                                     worst_identical_run=worst_run,
                                     **{"pass": min(uniq) >= 0.97 and worst_run <= 2})
    # 2 foot contact
    resid, swing_h = 0.0, 0.0
    for f in range(240):
        a, b = foot_targets(f), foot_targets(f + 1)
        for side in "lr":
            if a[side][2] and b[side][2]:
                resid = max(resid, abs((b[side][0] - a[side][0]) + GAIT["ground_speed"]))
            if not a[side][2]:
                swing_h = max(swing_h, GROUND_Y - a[side][1])
    r["bars"]["2_foot_contact"] = dict(stance_residual_px_per_frame=resid,
        ground_speed=GAIT["ground_speed"], max_swing_height=swing_h,
        **{"pass": resid <= 0.5 and swing_h >= 8})
    # 3 hair lag (hears_name): head angular velocity peak vs hair tip disp peak
    sp = Springs()
    tips, head_ang = [], []
    # incremental simulate: reuse one Springs stepping manually via simulate per frame is O(n^2) but n=210 fine
    for f in range(150):
        tips.append(sp.simulate("hears_name", f)["hair"][3][-1])
        head_ang.append(skeleton("hears_name", f)["head_angle"])
    omega = [abs(b - a) for a, b in zip(head_ang, head_ang[1:])]
    f_omega = max(range(30, 100), key=lambda i: omega[i])
    disp = [math.hypot(t[0] - tips[30][0], t[1] - tips[30][1]) for t in tips]
    f_disp = max(range(30, 150), key=lambda i: disp[i])
    r["bars"]["3_hair_lag"] = dict(head_omega_peak_frame=f_omega,
        hair_disp_peak_frame=f_disp, lag_frames=f_disp - f_omega,
        max_hair_tip_disp=max(disp),
        **{"pass": f_disp - f_omega >= 3 and max(disp) >= 6})
    # 4 silhouette distinctness at apex
    apex_vec = {a: pose_vector(a, APEX[a]) for a in ACTS}
    pairs = {}
    names = list(ACTS)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            pairs[f"{a}|{b}"] = _dist(apex_vec[a], apex_vec[b]) / math.sqrt(len(apex_vec[a]))
    r["bars"]["4_silhouette_distinct"] = dict(min_pair=min(pairs.values()),
        pairs={k: round(v, 4) for k, v in pairs.items()},
        **{"pass": min(pairs.values()) >= 0.03})
    # 6 arcs
    wrist = [skeleton("shy_wave", f)["wrist_r"] for f in range(30, 151)]
    foot = [foot_targets(f)["l"][:2] for f in range(60, 121)]
    r["bars"]["6_arcs"] = dict(wrist_chord_dev=_chord_dev(wrist),
        foot_chord_dev=_chord_dev(foot),
        **{"pass": _chord_dev(wrist) >= 10 and _chord_dev(foot) >= 8})
    # 7 anticipation/overshoot
    ry = [channels_at("hears_name", f)["root_y"] for f in range(100)]
    dip, rise = max(ry[36:56]), -min(ry[48:80])
    torso = [channels_at("bow", f)["torso"] for f in range(150)]
    over = max(torso[60:100]) - torso[120]
    r["bars"]["7_anticipation_overshoot"] = dict(startle_dip_px=dip,
        startle_rise_px=rise, bow_overshoot_deg=over,
        **{"pass": dip >= 3 and rise >= 6 and over >= 2})
    # 8 face
    blink = min(channels_at("idle", f)["eye_open"] for f in range(240))
    blush = max(channels_at("hears_name", f)["blush"] for f in range(210))
    base_blush = channels_at("idle", 0)["blush"]
    r["bars"]["8_face"] = dict(blink_min_eye_open=blink, blush_rise=blush - base_blush,
        **{"pass": blink <= 0.15 and blush - base_blush >= 0.3})
    # 9 IK
    _, _, err1 = ik_2bone((0, 0), (60, 80), 94, 90, 1)
    mid, end, err2 = ik_2bone((0, 0), (500, 0), 94, 90, 1)
    r["bars"]["9_ik"] = dict(reachable_err=err1, unreachable_end_dist=math.hypot(*end),
        nan=any(math.isnan(c) for c in mid + end),
        **{"pass": err1 < 1e-6 and abs(math.hypot(*end) - 184) < 1e-6})
    # 10 budget: pose+FK median; springs incremental estimate via simulate(60)
    ts = []
    for f in range(120):
        t0 = time.perf_counter(); skeleton("walk", f); pose_vector("walk", f)
        ts.append((time.perf_counter() - t0) * 1000)
    t0 = time.perf_counter(); Springs().simulate("hears_name", 119)
    spring_ms = (time.perf_counter() - t0) * 1000 / 120
    r["bars"]["10_budget"] = dict(pose_fk_median_ms=statistics.median(ts),
        secondary_ms_per_frame=spring_ms, draw_paths_measured_stub=97,
        phone_fps="UNKNOWN (owner device, demo fps meter)",
        **{"pass": statistics.median(ts) + spring_ms < 2.0})
    # 11 weight shift
    rx = [channels_at("walk", f)["root_x"] for f in range(240)]
    left = [rx[f] for f in range(240) if foot_targets(f)["l"][2] and not foot_targets(f)["r"][2]]
    right = [rx[f] for f in range(240) if foot_targets(f)["r"][2] and not foot_targets(f)["l"][2]]
    r["bars"]["11_weight_shift"] = dict(root_x_range=max(rx) - min(rx),
        mean_left_stance=statistics.mean(left), mean_right_stance=statistics.mean(right),
        **{"pass": max(rx) - min(rx) >= 6 and
           statistics.mean(left) - statistics.mean(right) >= 4})
    r["all_pass"] = all(b["pass"] for b in r["bars"].values())
    r["claim"] = ("continuous articulated 2D code-drawn character; "
                  "likeness UNKNOWN, owner eye gate; not pro, not general UAI")
    return r

def contact_sheet():
    """Apex + quarter frames per act: joint data for sheet export."""
    out = {}
    for act, spec in ACTS.items():
        frames = sorted({0, spec["frames"] // 4, APEX[act],
                         spec["frames"] // 2, 3 * spec["frames"] // 4,
                         spec["frames"] - 1})
        out[act] = []
        for f in frames:
            sk = skeleton(act, f)
            out[act].append(dict(frame=f, joints={
                k: [round(c, 1) for c in v] for k, v in sk.items()
                if isinstance(v, tuple)}))
    return out

if __name__ == "__main__":
    here = os.path.join(os.path.dirname(__file__), "..", "..", "..", "examples", "race8")
    os.makedirs(here, exist_ok=True)
    res = run()
    with open(os.path.join(here, "results.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=str)
    with open(os.path.join(here, "contact_sheet.json"), "w") as fh:
        json.dump(contact_sheet(), fh, indent=1)
    for k, b in res["bars"].items():
        print(k, "PASS" if b["pass"] else "FAIL", {x: y for x, y in b.items() if x not in ("pass", "pairs", "sample")})
    print("ALL", res["all_pass"])

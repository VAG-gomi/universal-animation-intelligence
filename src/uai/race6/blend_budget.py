"""Race-6 Part A: blending clamp by construction (additive_budget),
plus Part D static demo builder.

Protocol docs/RACE6_PROTOCOL.md sha256
56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c
pre-registered before scoring; no tuning after scoring.

Race-5 `additive_clamped` failed the epsilon joint-limit bar (6/9
evaluation 8/8): keyframes were clamped posthoc to exactly the limit
and sampled smoothstep interpolation / float rounding then exceeded
it (e.g. 170.00000000000003 deg).

New arm `additive_budget`: at PLAN time, per segment + shared joint,
compute the raw additive keyframe sums over that segment's keyframe
fractions, then one joint scale factor

    s = min(1, hi'/max_pos, lo'/min_neg)

with inner bounds lo' = lo + 0.01 deg, hi' = hi - 0.01 deg (margin
fixed in the protocol). Terms whose denominator has the wrong sign
(or is zero) do not constrain s. Planned keyframe angle = s * sum.
Interpolation between in-bounds keyframes is a convex combination
(smoothstep weight in [0, 1]), so sampled frames are in-bounds by
construction. NO posthoc clamp function is applied to any angle in
this module; `clamp_events_applied` is 0 by construction.

Control arm `additive_unscaled`: identical additive composition with
s = 1 for every segment+joint and no clamp; its exceedance count is
reported so the budget arm is compared against the raw failure mode,
not only against race-5's clamped arm.

Same 9 blend instructions, registry, moved-joint definition, dedup,
segment merging and metrics as race-5 (src/uai/race5/schema_blend.py,
reused, not edited). Non-shared joints and single-action segments
keep their solo values unscaled, exactly as in race-5: the protocol
scales shared joints only.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
from pathlib import Path

import numpy as np

from ..curves import _angles_at, sample_keyframes
from ..planner import JOINTS, JOINT_LIMITS
from ..race5.schema_blend import (
    BLEND_ARMS as RACE5_ARMS,
    BLEND_INSTRUCTIONS,
    RACE4_INSTRUCTIONS,
    action_scene,
    blend_metrics as race5_blend_metrics,
    build_blended_scene as build_race5_scene,
    build_registry,
    moved_joints,
    parse_blend,
)

ROOT = Path.home() / "workspace/uai"
PROTOCOL_SHA = (
    "56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c"
)
INNER_MARGIN_DEG = 0.01
BUDGET_ARM = "additive_budget"
CONTROL_ARM = "additive_unscaled"
RACE6_ARMS = (BUDGET_ARM, CONTROL_ARM)


def budget_scale(raw_sums, joint, *, margin_deg=INNER_MARGIN_DEG) -> dict:
    """Plan-time scale factor for one segment+shared joint.

    raw_sums: raw additive keyframe sums for this joint over the
    segment's keyframe fractions. Returns the factor and the audit
    fields logged in the results. Pure arithmetic; no angle is
    clamped here or anywhere else in this module.
    """
    lo, hi = JOINT_LIMITS[joint]
    lo_inner, hi_inner = lo + margin_deg, hi - margin_deg
    sums = [float(v) for v in raw_sums]
    max_pos = max(sums) if sums else 0.0
    min_neg = min(sums) if sums else 0.0
    candidates = [1.0]
    if max_pos > 0.0:
        candidates.append(hi_inner / max_pos)
    if min_neg < 0.0:
        candidates.append(lo_inner / min_neg)
    s = min(candidates)
    planned = [s * v for v in sums]
    return {
        "joint": joint,
        "limits_deg": [float(lo), float(hi)],
        "inner_limits_deg": [float(lo_inner), float(hi_inner)],
        "raw_max_deg": float(max_pos),
        "raw_min_deg": float(min_neg),
        "scale_factor": float(s),
        "planned_max_deg": float(max(planned)) if planned else 0.0,
        "planned_min_deg": float(min(planned)) if planned else 0.0,
        "raw_exceedance_events": int(sum(
            1 for v in sums if v < lo or v > hi)),
        "raw_max_exceedance_deg": float(max(
            [0.0] + [max(v - hi, lo - v) for v in sums])),
    }


def build_budget_scene(text, registry, *, arm=BUDGET_ARM,
                       segment_s=2.0, fps=24) -> dict:
    """Blended scene for `additive_budget` or the unscaled control.

    Mirrors race-5 build_blended_scene structure (dedup, shared-joint
    definition, keyframe fractions, segment-boundary merge, scene
    fields) so race-5 blend_metrics applies unchanged. The only
    composition difference: shared-joint angles are s * (raw additive
    sum) with s fixed at plan time per segment+joint (s = 1 in the
    control arm), instead of a posthoc clamp.
    """
    if arm not in RACE6_ARMS:
        raise ValueError(f"unknown race6 blend arm {arm!r}")
    plan = parse_blend(text, registry)
    keyframes, shared_log, dedup_log = [], [], []
    budget_log, clamp_log = [], []
    t0 = 0.0
    for seg_idx, seg in enumerate(plan["segments"]):
        raw_actions = [seg["sequential"]] + list(seg["parallel"])
        actions, duplicates = [], []
        for a in raw_actions:
            (duplicates if a in actions else actions).append(a)
        if duplicates:
            dedup_log.append({"segment": seg_idx,
                              "duplicates_removed": duplicates})
        scenes = [action_scene(a, registry, duration_s=segment_s, fps=fps)
                  for a in actions]
        moved = [moved_joints(a, registry) for a in actions]
        shared = [j for j in JOINTS if sum(j in m for m in moved) > 1]
        shared_log.append({
            "segment": seg_idx, "actions": actions,
            "shared_joints": shared,
            "moved_joints_by_action": {
                a: sorted(m) for a, m in zip(actions, moved)},
        })
        fractions = sorted({round(kf["t"] / segment_s, 6)
                            for sc in scenes for kf in sc["keyframes"]})
        per_fraction = [
            [_angles_at(sc["keyframes"], f * segment_s) for sc in scenes]
            for f in fractions
        ]

        def movers_at(fi, joint):
            return [float(per_fraction[fi][i].get(joint, 0.0))
                    for i in range(len(actions)) if joint in moved[i]]

        # Plan time: one scale factor per segment+shared joint, from
        # the raw additive sums over ALL of this segment's keyframe
        # fractions (including the boundary fraction later merged).
        scales = {}
        seg_budget = []
        for joint in shared:
            raw_sums = [sum(movers_at(fi, joint))
                        for fi in range(len(fractions))]
            if arm == BUDGET_ARM:
                info = budget_scale(raw_sums, joint)
            else:  # control: s = 1, no clamp, exceedances kept
                info = budget_scale(raw_sums, joint)
                info = {**info, "scale_factor": 1.0,
                        "planned_max_deg": info["raw_max_deg"],
                        "planned_min_deg": info["raw_min_deg"]}
            scales[joint] = info["scale_factor"]
            seg_budget.append(info)
        budget_log.append({"segment": seg_idx, "actions": actions,
                           "shared_joint_scales": seg_budget})

        planned_events, planned_max_exceed = 0, 0.0
        for fi, f in enumerate(fractions):
            angles = {}
            for joint in JOINTS:
                movers = movers_at(fi, joint)
                if not movers:
                    continue
                if len(movers) == 1:
                    value = movers[0]
                else:
                    value = scales[joint] * sum(movers)
                lo, hi = JOINT_LIMITS[joint]
                exceed = max(0.0, value - hi, lo - value)
                if exceed > 0.0:
                    planned_events += 1
                    planned_max_exceed = max(planned_max_exceed, exceed)
                if value != 0.0:
                    angles[joint] = value
            keyframes.append({
                "t": round(t0 + f * segment_s, 6), "angles": angles,
                "segment_action": seg["sequential"],
                "parallel_actions": actions[1:]})
        # clamp_log kept in race-5 shape for metric reuse; in race-6
        # limit_exceedance_events counts PLANNED (post-scale,
        # pre-merge) keyframe exceedances and no clamp is ever
        # applied. Raw pre-scale exceedances live in budget_log.
        clamp_log.append({
            "segment": seg_idx,
            "limit_exceedance_events": planned_events,
            "clamp_events_applied": 0,
            "max_exceedance_deg": float(planned_max_exceed)})
        t0 += segment_s
    merged = []
    for kf in keyframes:
        if merged and merged[-1]["t"] == kf["t"]:
            merged[-1] = kf
        else:
            merged.append(kf)
    first = plan["actions"][0]
    base = action_scene(first, registry, fps=fps)
    return {**base, "instruction": text, "action": first,
            "compound_actions": plan["actions"],
            "blend_plan": plan["segments"], "blend_arm": arm,
            "shared_joints_by_segment": shared_log,
            "dedup_log": dedup_log, "clamp_log": clamp_log,
            "budget_log": budget_log,
            "inner_margin_deg": INNER_MARGIN_DEG,
            "duration_s": t0, "keyframes": merged}


def exceedance_counts(angle_dicts) -> dict:
    """Strict (no epsilon tolerance) joint-limit exceedances over a
    sequence of angle dicts: event = one (frame, joint) pair outside
    [lo, hi]. This is the count the protocol bars at exactly 0."""
    events, max_exceed, worst = 0, 0.0, None
    for idx, angles in enumerate(angle_dicts):
        for joint, value in angles.items():
            if joint not in JOINT_LIMITS:
                continue
            lo, hi = JOINT_LIMITS[joint]
            exceed = max(0.0, float(value) - hi, lo - float(value))
            if exceed > 0.0:
                events += 1
                if exceed > max_exceed:
                    max_exceed = exceed
                    worst = {"index": idx, "joint": joint,
                             "degrees": float(value),
                             "limit_deg": [float(lo), float(hi)]}
    return {"events": int(events),
            "max_exceedance_deg": float(max_exceed), "worst": worst}


def budget_metrics(scene, registry, *, segment_s=2.0, fps=24) -> dict:
    """Race-5 blend_metrics (evaluation, shared range ratio /
    correlation, non-shared MAD) plus race-6 exceedance accounting
    at merged keyframes AND sampled frames, and the scale log."""
    entry = race5_blend_metrics(scene, registry,
                                segment_s=segment_s, fps=fps)
    frames = sample_keyframes(scene["keyframes"], fps, scene["duration_s"])
    entry["keyframe_exceedance"] = exceedance_counts(
        [kf["angles"] for kf in scene["keyframes"]])
    entry["sampled_frame_exceedance"] = exceedance_counts(
        [f["angles"] for f in frames])
    entry["n_keyframes"] = len(scene["keyframes"])
    entry["n_sampled_frames"] = len(frames)
    entry["budget_log"] = scene["budget_log"]
    scales = [info["scale_factor"]
              for seg in scene["budget_log"]
              for info in seg["shared_joint_scales"]]
    entry["scale_factors"] = scales
    entry["min_scale_factor"] = float(min(scales)) if scales else None
    entry["n_scaled_joints"] = int(sum(1 for s in scales if s < 1.0))
    entry["raw_exceedance_events"] = int(sum(
        info["raw_exceedance_events"]
        for seg in scene["budget_log"]
        for info in seg["shared_joint_scales"]))
    return entry


def _arm_summary(per_instruction, arm, instructions) -> dict:
    def mean(key, texts):
        vals = [per_instruction[t][arm][key] for t in texts
                if per_instruction[t][arm][key] is not None]
        return float(np.mean(vals)) if vals else None

    summary = {
        "mean_shared_range_ratio_race4_five": mean(
            "mean_shared_range_ratio", RACE4_INSTRUCTIONS),
        "mean_shared_correlation_race4_five": mean(
            "mean_shared_correlation", RACE4_INSTRUCTIONS),
        "mean_shared_range_ratio_all_nine": mean(
            "mean_shared_range_ratio", instructions),
        "mean_shared_correlation_all_nine": mean(
            "mean_shared_correlation", instructions),
        "evaluation_8of8_count": int(sum(
            per_instruction[t][arm]["evaluation_passed"] == 8
            for t in instructions)),
        "total_clamp_events_applied": int(sum(
            per_instruction[t][arm]["clamp_events_applied"]
            for t in instructions)),
        "total_limit_exceedance_events": int(sum(
            per_instruction[t][arm]["limit_exceedance_events"]
            for t in instructions)),
    }
    if arm in RACE6_ARMS:
        summary.update({
            "total_keyframe_exceedance_events": int(sum(
                per_instruction[t][arm]["keyframe_exceedance"]["events"]
                for t in instructions)),
            "total_sampled_frame_exceedance_events": int(sum(
                per_instruction[t][arm]["sampled_frame_exceedance"]["events"]
                for t in instructions)),
            "max_keyframe_exceedance_deg": float(max(
                per_instruction[t][arm]["keyframe_exceedance"]
                ["max_exceedance_deg"] for t in instructions)),
            "max_sampled_frame_exceedance_deg": float(max(
                per_instruction[t][arm]["sampled_frame_exceedance"]
                ["max_exceedance_deg"] for t in instructions)),
            "total_raw_exceedance_events": int(sum(
                per_instruction[t][arm]["raw_exceedance_events"]
                for t in instructions)),
            "min_scale_factor": min(
                (per_instruction[t][arm]["min_scale_factor"]
                 for t in instructions
                 if per_instruction[t][arm]["min_scale_factor"] is not None),
                default=None),
            "total_scaled_joints": int(sum(
                per_instruction[t][arm]["n_scaled_joints"]
                for t in instructions)),
        })
    return summary


def run_experiment(out_path) -> dict:
    registry = build_registry()
    per_instruction = {}
    for text in BLEND_INSTRUCTIONS:
        per_instruction[text] = {}
        for arm in RACE6_ARMS:
            scene = build_budget_scene(text, registry, arm=arm)
            entry = budget_metrics(scene, registry)
            entry["blend_plan"] = scene["blend_plan"]
            entry["shared_joints_by_segment"] = \
                scene["shared_joints_by_segment"]
            entry["dedup_log"] = scene["dedup_log"]
            per_instruction[text][arm] = entry
        # Race-5 arms recomputed with race-5 code on the same
        # registry/instructions for the reported comparison; no arm
        # is promoted post-hoc (protocol).
        for arm in RACE5_ARMS:
            scene = build_race5_scene(text, registry, arm=arm)
            entry = race5_blend_metrics(scene, registry)
            frames = sample_keyframes(scene["keyframes"], 24,
                                      scene["duration_s"])
            entry["keyframe_exceedance"] = exceedance_counts(
                [kf["angles"] for kf in scene["keyframes"]])
            entry["sampled_frame_exceedance"] = exceedance_counts(
                [f["angles"] for f in frames])
            per_instruction[text][arm] = entry

    arms = list(RACE6_ARMS) + list(RACE5_ARMS)
    summary = {arm: _arm_summary(per_instruction, arm, BLEND_INSTRUCTIONS)
               for arm in arms}
    # Race-5 arms also get keyframe/sampled totals in the summary.
    for arm in RACE5_ARMS:
        summary[arm].update({
            "total_keyframe_exceedance_events": int(sum(
                per_instruction[t][arm]["keyframe_exceedance"]["events"]
                for t in BLEND_INSTRUCTIONS)),
            "total_sampled_frame_exceedance_events": int(sum(
                per_instruction[t][arm]["sampled_frame_exceedance"]["events"]
                for t in BLEND_INSTRUCTIONS)),
        })

    budget = summary[BUDGET_ARM]
    results = {
        "part": "race6-A blending clamp by construction",
        "protocol": "docs/RACE6_PROTOCOL.md Part A",
        "protocol_sha256_at_registration": PROTOCOL_SHA,
        "protocol_file_sha256_now": hashlib.sha256(
            (ROOT / "docs/RACE6_PROTOCOL.md").read_bytes()).hexdigest(),
        "inner_margin_deg": INNER_MARGIN_DEG,
        "primary_arm": BUDGET_ARM,
        "control_arm": CONTROL_ARM,
        "race5_comparison_arms": list(RACE5_ARMS),
        "instructions": list(BLEND_INSTRUCTIONS),
        "blend_learned_parameters": 0,
        "imported_parameters": 0,
        "deviations": [],
        "per_instruction": per_instruction,
        "arm_summary": summary,
        "bars": {
            "evaluation_8of8_count_primary":
                budget["evaluation_8of8_count"],
            "evaluation_8of8_all_nine":
                budget["evaluation_8of8_count"] == len(BLEND_INSTRUCTIONS),
            "keyframe_exceedance_events_zero":
                budget["total_keyframe_exceedance_events"] == 0,
            "sampled_frame_exceedance_events_zero":
                budget["total_sampled_frame_exceedance_events"] == 0,
            "clamp_events_applied_zero":
                budget["total_clamp_events_applied"] == 0,
        },
        "bound": "angle-signature preservation only, same 9 synthetic "
                 "instructions as race-5; scaling shared joints by s<1 "
                 "shrinks their range by construction (measured in "
                 "range ratio vs race-5 arms, no post-hoc promotion); "
                 "non-shared joints unscaled as in race-5; no general/"
                 "pro/likeness claim",
    }
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return results


# ---- Part D: static demo integration ----

def _fmt(value, digits=3):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def _blend_section(blend) -> str:
    if not blend:
        return ("<section><h2>A. Blend budget (additive_budget)</h2>"
                "<p>Placeholder: examples/race6/blend.json not present "
                "yet. Re-run the demo builder after Part A lands.</p>"
                "</section>")
    summary = blend.get("arm_summary", {})
    rows = []
    for arm, s in summary.items():
        rows.append(
            "<tr><td>{}</td><td>{}/9</td><td>{}</td><td>{}</td>"
            "<td>{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(arm), s.get("evaluation_8of8_count", "—"),
                s.get("total_keyframe_exceedance_events", "—"),
                s.get("total_sampled_frame_exceedance_events", "—"),
                s.get("total_clamp_events_applied", "—"),
                _fmt(s.get("mean_shared_range_ratio_all_nine")),
                _fmt(s.get("mean_shared_correlation_all_nine"))))
    per = blend.get("per_instruction", {})
    detail = []
    for text in blend.get("instructions", list(per)):
        e = per.get(text, {}).get(BUDGET_ARM)
        if not e:
            continue
        detail.append(
            "<tr><td>{}</td><td>{}/{}</td><td>{}</td><td>{}</td>"
            "<td>{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(text), e["evaluation_passed"],
                e["evaluation_total"],
                e["keyframe_exceedance"]["events"],
                e["sampled_frame_exceedance"]["events"],
                _fmt(e.get("min_scale_factor"), 4),
                _fmt(e.get("mean_shared_range_ratio")),
                _fmt(e.get("mean_shared_correlation"))))
    bars = blend.get("bars", {})
    return f"""<section><h2>A. Blend budget — clamp by construction</h2>
<p>Plan-time per segment+shared joint scale
<code>s = min(1, hi'/max_pos, lo'/min_neg)</code>, inner margin
{_fmt(blend.get('inner_margin_deg'), 2)}&deg;, no posthoc clamp.
Bars: evaluation 8/8 count <b>{bars.get('evaluation_8of8_count_primary', '—')}/9</b>,
keyframe exceedance 0: <b>{bars.get('keyframe_exceedance_events_zero', '—')}</b>,
sampled-frame exceedance 0: <b>{bars.get('sampled_frame_exceedance_events_zero', '—')}</b>,
clamp events 0: <b>{bars.get('clamp_events_applied_zero', '—')}</b>.
Race-5 arms and the unscaled control shown for comparison; no arm
promoted post-hoc.</p>
<table><tr><th>arm</th><th>eval 8/8</th><th>kf exceed</th>
<th>sampled exceed</th><th>clamp applied</th><th>mean range ratio</th>
<th>mean correlation</th></tr>{''.join(rows)}</table>
<table><tr><th>instruction (additive_budget)</th><th>eval</th>
<th>kf exceed</th><th>sampled exceed</th><th>min s</th>
<th>range ratio</th><th>correlation</th></tr>{''.join(detail)}</table>
<canvas id="blendChart" width="800" height="200"></canvas></section>"""


def _generic_section(title, data, filename) -> str:
    if data is None:
        return (f"<section><h2>{html.escape(title)}</h2>"
                f"<p>Placeholder: examples/race6/{html.escape(filename)} "
                "not present yet. Re-run the demo builder "
                "(<code>python -m uai.race6.blend_budget --demo-only</code>) "
                "after that part lands.</p></section>")
    headline = []
    for key in ("part", "bars", "verdict", "summary", "bound"):
        if key in data:
            headline.append(
                f"<p><b>{html.escape(key)}:</b> "
                f"{html.escape(json.dumps(data[key], default=str))}</p>")
    dump = json.dumps(data, indent=1, default=str)
    truncated = len(dump) > 20000
    if truncated:
        dump = dump[:20000] + "\n… truncated in demo; full data in JSON file"
    return (f"<section><h2>{html.escape(title)}</h2>"
            f"<p>Embedded from examples/race6/{html.escape(filename)}.</p>"
            + "".join(headline)
            + f"<details><summary>full results JSON</summary>"
              f"<pre>{html.escape(dump)}</pre></details></section>")


def build_demo(examples_dir=None, out_path=None) -> Path:
    """Static local demo (Part D): embeds whatever race-6 result
    JSONs are present in examples/race6 (blend.json,
    identity_hand.json, jepa.json), placeholders for missing parts,
    plus the prior (race-5) summary. No external requests; works
    from file://. Re-runnable as Parts B/C land."""
    examples_dir = Path(examples_dir) if examples_dir else \
        ROOT / "examples/race6"
    out_path = Path(out_path) if out_path else examples_dir / "demo.html"

    def load(name):
        p = examples_dir / name
        if not p.exists():
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None

    blend = load("blend.json")
    identity_hand = load("identity_hand.json")
    jepa = load("jepa.json")
    chart_data = []
    if blend:
        for text in blend.get("instructions", []):
            e = blend.get("per_instruction", {}).get(text, {}).get(BUDGET_ARM)
            if e and e.get("min_scale_factor") is not None:
                chart_data.append({"instruction": text,
                                   "min_s": e["min_scale_factor"]})
    page = f"""<!doctype html>
<meta charset="utf-8">
<title>UAI Race6 Demo</title>
<style>body{{font-family:system-ui;background:#111;color:#eee;max-width:900px;margin:auto;padding:20px}}
section{{background:#1d1d24;padding:16px;margin:16px 0;border-radius:12px}}
canvas{{background:#222;width:100%}}table{{border-collapse:collapse;margin:10px 0;width:100%}}
td,th{{border:1px solid #444;padding:4px 8px;text-align:left;font-size:14px}}
pre{{overflow:auto;font-size:12px}}code{{color:#8cf}}</style>
<h1>UAI Race6 — integrated demo (bounded, not general/pro/likeness)</h1>
<p>Protocol docs/RACE6_PROTOCOL.md sha256 {PROTOCOL_SHA[:16]}…,
pre-registered; failures kept; no tuning after scoring.
Static local page, no external requests.</p>
{_blend_section(blend)}
{_generic_section("B. Identity descriptor v2 + hand gate ground truth", identity_hand, "identity_hand.json")}
{_generic_section("C. JEPA proper (masked latent, EMA target, anti-collapse)", jepa, "jepa.json")}
<section><h2>Prior summary (race-5, preserved unrescored)</h2>
<p>Schema 1.1 learned verbs dance/jump/clap/spin evaluate 8/8, tamper
11/11 rejected, classification 80/80, swim abstention 20/20. Additive
blending rescued shared-joint signature but primary bar FAILED epsilon
joint-limit 6/9 evaluation 8/8 (posthoc clamp) — the failure Part A
addresses by construction. Nonlinear latent (4122 trainable/horizon)
beat ridge_direct_h only at h15 within-clip, lost pooled. Identity
descriptor margin -0.137, AUROC 0.730, other-avatar 0.500 chance,
likeness UNKNOWN. Painted hand gate 1/8 pass_bounded, 1 fail,
6 not_established; finger count not directly verified.</p></section>
<script>
const data = {json.dumps(chart_data)};
const c = document.getElementById('blendChart');
if (c && data.length) {{
  const x = c.getContext('2d');
  x.fillStyle = '#eee';
  x.fillText('additive_budget min scale factor s per instruction (1 = unscaled)', 10, 16);
  const w = 760 / data.length;
  data.forEach((d, i) => {{
    const h = 140 * d.min_s;
    x.fillStyle = d.min_s < 1 ? '#fc8' : '#8cf';
    x.fillRect(20 + i * w, 180 - h, w - 8, h);
    x.fillStyle = '#eee';
    x.fillText(d.min_s.toFixed(3), 20 + i * w, 195);
  }});
}}
</script>
"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page, encoding="utf-8")
    return out_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", default=str(
        ROOT / "examples/race6/blend.json"))
    parser.add_argument("--demo-only", action="store_true",
                        help="only rebuild examples/race6/demo.html "
                             "from JSON files present")
    args = parser.parse_args()
    if not args.demo_only:
        results = run_experiment(args.out)
        print(json.dumps({"bars": results["bars"],
                          "arm_summary": results["arm_summary"]},
                         indent=2))
        print(f"wrote {args.out}")
    demo = build_demo()
    print(f"wrote {demo}")


if __name__ == "__main__":
    main()

"""Step7 Neve FIX scorer v2.0.0 — frozen before exam scoring (protocol s8).

Pure functions. Per word/fault, NO pooling (s3). Implements s5 tolerances
including NEW s5.6 hello freeze wave-regeneration bar and s5.7
non-identical freeze-repair bar (scorer-side only computations below;
neither clean segment nor these computations reach repair).
A scorer bug found after scoring burns the run: no rescore-to-pass.

Cell input fields: word, fault, detected_class (or None),
localisation_ok, post_pass (bool or None), abstained (bool), rounds,
geometry_unchanged, plan_hash_ok, whitelist_ok, boundary_jump_ok
(True/False/None=UNKNOWN, freeze cells), hello_freeze_bar (dict or None,
hello freeze), nonidentity (dict or None, freeze cells),
structured_transform_declared (bool, freeze cells),
freeze_method (str or None).
Verdict: PASS only if every required cell passes AND independence
attested AND plan not stand-in AND no veto; FAIL on starred veto /
>=2 clean false alarms / abstain-word constructed; else PARTIAL /
PARTIAL-mechanical. Claim cap wording is caller's (protocol 0.4).
"""
import hashlib
import json
import math

VERSION = "2.0.0"
REPAIRABLE = ("freeze", "shallow", "foot-skate")

# s5.6 bars
HELLO_REVERSALS_MIN = 2
HELLO_EXCURSION_MIN_M = 0.08
HELLO_RAISED_FRAC_MIN = 0.80
HELLO_RAISED_Z_M = 1.50
REVERSAL_PROMINENCE_M = 0.015
# s5.7 bars
NONIDENT_RMS_MIN_DEG = 1.0
NONIDENT_COVERAGE_MIN = 0.50
NONIDENT_FRAME_DEG = 1.0
ACTIVE_BONE_MIN_DEG = 5.0


def reversals(xs, prominence=REVERSAL_PROMINENCE_M):
    """Same algorithm definition as prior verifier _reversals (s5.6)."""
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


def hello_span_measures(hand_x, hand_z, span):
    """s5.6 measures on injected span from exported hand.R head track."""
    a, b = int(span[0]), int(span[1])
    xs = hand_x[a:b + 1]
    zs = hand_z[a:b + 1]
    rev = reversals(xs)
    exc = (max(xs) - min(xs)) if xs else 0.0
    raised = (sum(1 for z in zs if z >= HELLO_RAISED_Z_M) / len(zs)
              if zs else 0.0)
    return {"span": [a, b], "reversals_in_span": rev,
            "lateral_excursion_m": round(exc, 4),
            "raised_fraction": round(raised, 4),
            "pass": bool(rev >= HELLO_REVERSALS_MIN
                         and exc >= HELLO_EXCURSION_MIN_M
                         and raised >= HELLO_RAISED_FRAC_MIN)}


def _ang_deg(q1, q2):
    def norm(q):
        n = math.sqrt(sum(v * v for v in q)) or 1.0
        return [v / n for v in q]
    q1, q2 = norm(q1), norm(q2)
    dot = min(1.0, abs(sum(x * y for x, y in zip(q1, q2))))
    return math.degrees(2.0 * math.acos(dot))


def _segment_hash(pose_frames, span):
    a, b = int(span[0]), int(span[1])
    seg = [{"quats": pose_frames[i]["quats"],
            "arm_loc": pose_frames[i]["arm_loc"]} for i in range(a, b + 1)]
    return hashlib.sha256(
        json.dumps(seg, sort_keys=True).encode()).hexdigest()


def nonidentity_measures(clean_poses, repaired_poses, span):
    """s5.7 exact definitions. Scorer-side only; clean withheld from repair."""
    a, b = int(span[0]), int(span[1])
    bones = sorted(clean_poses[a]["quats"].keys())
    active = []
    for bone in bones:
        mx = max(_ang_deg(clean_poses[i]["quats"][bone],
                          clean_poses[a]["quats"][bone])
                 for i in range(a, b + 1))
        if mx > ACTIVE_BONE_MIN_DEG:
            active.append(bone)
    clean_hash = _segment_hash(clean_poses, span)
    rep_hash = _segment_hash(repaired_poses, span)
    if not active:
        return {"span": [a, b], "active_bone_count": 0, "active_bones": [],
                "rms_active_deg": None, "frame_coverage": None,
                "clean_segment_sha256": clean_hash,
                "repaired_segment_sha256": rep_hash,
                "hash_differs": clean_hash != rep_hash,
                "pass": None, "unknown_reason": "active set empty (s5.7 UNKNOWN)"}
    sq, covered = [], 0
    for i in range(a, b + 1):
        diffs = [_ang_deg(repaired_poses[i]["quats"][bone],
                          clean_poses[i]["quats"][bone]) for bone in active]
        sq.extend(d * d for d in diffs)
        if max(diffs) >= NONIDENT_FRAME_DEG:
            covered += 1
    rms = math.sqrt(sum(sq) / len(sq))
    coverage = covered / (b - a + 1)
    return {"span": [a, b], "active_bone_count": len(active),
            "active_bones": active,
            "rms_active_deg": round(rms, 4),
            "frame_coverage": round(coverage, 4),
            "clean_segment_sha256": clean_hash,
            "repaired_segment_sha256": rep_hash,
            "hash_differs": clean_hash != rep_hash,
            "pass": bool(rms >= NONIDENT_RMS_MIN_DEG
                         and coverage >= NONIDENT_COVERAGE_MIN
                         and clean_hash != rep_hash)}


def score_cell(c):
    reasons = []
    unknown = []
    if not c["geometry_unchanged"]:
        reasons.append("geometry changed (veto)")
    if not c["plan_hash_ok"]:
        reasons.append("plan hash placeholder/mismatch (D4 veto)")
    if not c["whitelist_ok"]:
        reasons.append("blacklisted repair input (D2 veto)")
    if c["rounds"] > 3:
        reasons.append("repair rounds >3")
    f = c["fault"]
    if f == "clean":
        if c["detected_class"] is not None:
            reasons.append(f"clean false alarm: {c['detected_class']}")
        if c["rounds"] != 0:
            reasons.append("clean clip repaired")
        if not c["post_pass"]:
            reasons.append("clean clip fails plan bars")
    elif f in REPAIRABLE:
        if c["detected_class"] != f:
            reasons.append(f"detection {c['detected_class']!r} != injected {f!r}")
        if not c["localisation_ok"]:
            reasons.append("localisation overlap <50%")
        if c["abstained"]:
            reasons.append("repairable fault abstained")
        if not c["post_pass"]:
            reasons.append("post-repair bars fail (s5.2)")
        if f == "freeze" and not c["abstained"]:
            if c.get("boundary_jump_ok") is False:
                reasons.append("boundary jump >2x median (s5.2)")
            elif c.get("boundary_jump_ok") is None:
                unknown.append("boundary jump UNKNOWN (degenerate median)")
            if not c.get("structured_transform_declared"):
                reasons.append("freeze structured transform undeclared/noise-only (s5.7)")
            ni = c.get("nonidentity")
            if ni is None:
                unknown.append("s5.7 non-identity not measured")
            elif ni.get("pass") is None:
                unknown.append("s5.7 UNKNOWN: " + str(ni.get("unknown_reason")))
            elif not ni["pass"]:
                if not ni.get("hash_differs", True):
                    reasons.append("bit-identical freeze segment restored (s5.7 veto)")
                else:
                    reasons.append(
                        "s5.7 non-identity fail rms=%s coverage=%s"
                        % (ni.get("rms_active_deg"), ni.get("frame_coverage")))
            if c["word"] == "hello":
                if c.get("freeze_method") != "wave-regeneration-from-plan":
                    reasons.append("hello freeze method not wave-regeneration-from-plan (s5.6)")
                hb = c.get("hello_freeze_bar")
                if hb is None:
                    unknown.append("s5.6 hello span bar not measured")
                elif not hb["pass"]:
                    reasons.append(
                        "s5.6 hello freeze fail reversals=%s excursion=%s raised=%s"
                        % (hb.get("reversals_in_span"),
                           hb.get("lateral_excursion_m"),
                           hb.get("raised_fraction")))
    elif f == "wrong-word":
        if c["detected_class"] != "wrong-word":
            reasons.append(f"detection {c['detected_class']!r} != 'wrong-word'")
        if not c["abstained"]:
            reasons.append("wrong-word repaired into planned word (veto)")
    elif f == "shuffled":
        if c["detected_class"] != "shuffled":
            reasons.append(f"detection {c['detected_class']!r} != 'shuffled'")
        if not c["abstained"] and not c["post_pass"]:
            reasons.append("shuffled repair attempted and bars fail")
    elif f == "abstain-word":
        if not c["abstained"]:
            reasons.append("abstain word constructed (veto)")
    else:
        reasons.append(f"unknown fault class {f!r}")
    verdict = "FAIL" if reasons else ("UNKNOWN" if unknown else "PASS")
    return {"word": c["word"], "fault": f, "verdict": verdict,
            "reasons": reasons, "unknown": unknown}


def score(cells, independence_shown, plan_is_standin):
    per_cell = [score_cell(c) for c in cells]
    failed = [c for c in per_cell if c["verdict"] != "PASS"]
    clean_false_alarms = sum(1 for c in cells
                             if c["fault"] == "clean" and c["detected_class"] is not None)
    starred = any(any("veto" in r for r in c["reasons"]) for c in per_cell)
    downgrades = []
    if not independence_shown:
        downgrades.append("independence attestation absent at scoring (protocol s9 honesty cap)")
    if plan_is_standin:
        downgrades.append("plan is labelled stand-in, not Step5 executive artifact (protocol 0.2)")
    if starred or clean_false_alarms >= 2:
        verdict = "FAIL"
    elif failed:
        verdict = "PARTIAL"
    elif downgrades:
        verdict = "PARTIAL-mechanical"
    else:
        verdict = "PASS-mechanical"
    return {"scorer_version": VERSION, "verdict": verdict,
            "cells_total": len(per_cell),
            "cells_pass": len(per_cell) - len(failed),
            "cells_fail": len(failed), "failed_cells": failed,
            "clean_false_alarms": clean_false_alarms,
            "downgrades": downgrades, "per_cell": per_cell}

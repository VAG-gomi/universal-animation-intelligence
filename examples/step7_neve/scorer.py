"""Step7 Neve scorer v1.0.0 — frozen before exam scoring (protocol s8).

Pure function over ledger cells. Per word/fault, NO pooling (s3).
A scorer bug found after scoring burns the run: no rescore-to-pass.
Cell input fields: word, fault, detected_class (or None), localisation_ok,
post_pass (bool or None), abstained (bool), rounds, geometry_unchanged,
plan_hash_ok, whitelist_ok.
Expected behaviour per protocol s4/s5:
- clean: no detection, no repair, post_pass
- freeze/shallow/foot-skate: detected class matches, repaired post_pass
- wrong-word: detected, abstained from repair
- shuffled: detected, abstained (repair N/A-abstain) or repaired post_pass
- abstain words (fault='abstain-word'): abstained, no clip
Verdict: PASS only if every required cell passes AND independence shown
AND no veto; FAIL on starred veto / >=2 clean false alarms / abstain-word
constructed; else PARTIAL. Claim cap wording is caller's (protocol 0.4).
"""
VERSION = "1.0.0"
REPAIRABLE = ("freeze", "shallow", "foot-skate")


def score_cell(c):
    reasons = []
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
            reasons.append("post-repair bars fail")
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
    return {"word": c["word"], "fault": f,
            "verdict": "PASS" if not reasons else "FAIL", "reasons": reasons}


def score(cells, independence_shown, plan_is_standin):
    per_cell = [score_cell(c) for c in cells]
    failed = [c for c in per_cell if c["verdict"] != "PASS"]
    clean_false_alarms = sum(1 for c in cells
                             if c["fault"] == "clean" and c["detected_class"] is not None)
    starred = any(any("veto" in r for r in c["reasons"]) for c in per_cell)
    downgrades = []
    if not independence_shown:
        downgrades.append("D5 sessions not distinct / independence not shown")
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

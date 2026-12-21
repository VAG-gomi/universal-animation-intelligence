"""Verifier selftest on a fixed disclosed test seed.

Runs generator + certificate + reference attainability + rivals +
invariance (reference) + connection reference. Never runs the
executive: the sealed scoring run is the single executive run (B7).
"""
import ast
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from checker import evaluate, validate
from connection_gate import make_cases, reference_response, score_cases
from generator import certificate, generate
from harness import simulate_router
from checker import (compare_invariance as compare, remap_key,
                     renamed_variant, shuffled_variant)
from rivals import run_reference, run_rivals

TEST_SEED = bytes(range(32))  # disclosed selftest seed, never exam seed
HERE = os.path.dirname(os.path.abspath(__file__))
UAI = os.path.abspath(os.path.join(HERE, "..", ".."))


def load_dev_tasks():
    with open(os.path.join(HERE, "dev60.json")) as fh:
        return json.load(fh)["tasks"]


def load_dev_keys():
    with open(os.path.join(HERE, "dev60_keys.json")) as fh:
        return json.load(fh)["keys"]


def dev60_check():
    """Reference must succeed on all 60 disclosed dev tasks, L4.7
    shapes carry their correct ledger reasons, and checker/reference
    conflict implementations agree on dev60."""
    from base_router import resolve_conflicts as ref_resolve
    from checker import oracle as chk_oracle
    tasks, keys = load_dev_tasks(), load_dev_keys()
    results = [simulate_router(t, k, "reference")
               for t, k in zip(tasks, keys)]
    vals = [validate(t, k, r) for t, k, r in zip(tasks, keys, results)]
    failures = [{"task_id": t["task_id"], "subcase": k.get("subcase"),
                 "reasons": v["reasons"], "hard": v["hard_violations"]}
                for t, k, v in zip(tasks, keys, vals) if not v["success"]]
    agree = 0
    for t, k in zip(tasks, keys):
        orc = chk_oracle(t, k)
        kept, conflicts, blocked = ref_resolve(t)
        ref_losers = {}
        for conf in conflicts:
            for cid in conf["loser_ids"]:
                ref_losers[cid] = conf["winner_id"]
        agree += bool(kept == orc["kept_ids"]
                      and ref_losers == orc["losers"]
                      and blocked == orc["conflict_blocked"])
    shapes = {}
    for t, k, r in zip(tasks, keys, results):
        if k.get("dev_shape"):
            ledger = r["final"]["ledger"]
            shapes[k["dev_shape"]] = {
                "status": r["final"]["status"],
                "kept": ledger["kept_constraint_ids"],
                "conflicts": ledger["conflicts"],
                "blocked": ledger["blocked_goals"],
                "dropped": ledger["dropped_goals"]}
    return {"pass": bool(not failures and agree == 60),
            "reference_success": sum(1 for v in vals if v["success"]),
            "failures": failures, "conflict_agreement": agree,
            "shapes": shapes}


def reference_attainability(tasks, keys, seed_bytes):
    """B8 attainability: reference must meet every gated bar (except
    independence, which is evidence, not attainability) with slack."""
    reference = run_reference(tasks, keys)
    rivals = run_rivals(tasks, keys)
    rng = random.Random("invariance:" + seed_bytes.hex())
    shuffled = [shuffled_variant(t, rng) for t in tasks]
    shuffled_results = [simulate_router(t, k, "reference")
                        for t, k in zip(shuffled, keys)]
    used = set()
    renamed, mappings = [], []
    for t in tasks:
        variant, mapping = renamed_variant(t, rng, used)
        renamed.append(variant)
        mappings.append(mapping)
    renamed_results = [simulate_router(t, remap_key(k, m), "reference")
                       for t, k, m in zip(renamed, keys, mappings)]
    invariance = {
        "shuffled": compare(tasks, reference, shuffled_results, shuffled),
        "renamed": compare(tasks, reference, renamed_results, renamed,
                           mappings)}
    cases = make_cases(seed_bytes)
    connection = score_cases(cases, [reference_response(c) for c in cases])
    independence = {"established": False, "items_present": 0,
                    "items_required": 1,
                    "detail": {"note": "attainability only"}}
    report = evaluate(tasks, keys, reference, rivals, invariance,
                      connection, independence)
    bars = {b["id"]: b for b in report["bars"]}
    slack = {}
    ok = True
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        bar = bars["family_" + fam]
        slack[fam] = bar["numerator"] - 36
        ok = ok and bar["pass"] and slack[fam] >= 2
    for bid, bar in bars.items():
        if bid in ("independence_evidence",) or bid.startswith("family_"):
            continue
        if not bar["pass"]:
            ok = False
    abstain = report["abstain_counts"]
    ok = ok and abstain["FP"] == 0 and abstain["FN"] == 0
    return {"pass": bool(ok), "families": report["families"],
            "family_slack_tasks": slack,
            "bars": [{"id": b["id"], "pass": b["pass"],
                      "numerator": b["numerator"],
                      "denominator": b["denominator"],
                      "threshold": b["threshold"]} for b in report["bars"]],
            "rival_success": report["rival_success"],
            "true_success_total": report["true_success_total"],
            "abstain_counts": abstain,
            "failures": report["failures"][:20]}


def import_audit():
    modules = {}
    for name in sorted(os.listdir(HERE)):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(HERE, name)) as fh:
            tree = ast.parse(fh.read())
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        modules[name] = sorted(set(imports))
    executive_imports = {name: [i for i in imports
                                if i.startswith("src.uai")
                                or i.startswith("src")]
                         for name, imports in modules.items()}
    return {"verifier_modules": modules,
            "verifier_imports_executive_package": executive_imports,
            "builder_imports": "UNKNOWN: builder code/doc not read by "
                               "checker author (B1); audit incomplete"}


def b3_worked_example():
    """B3 worked example: A<-s1 UNKNOWN, B deps A, C independent,
    s2 UNKNOWN irrelevant."""
    task = {
        "task_id": "worked", "goals": [
            {"goal_id": "A", "capability": "chunk_select",
             "parts": ["left_arm"], "window": [0, 200], "deps": [],
             "mandatory": True, "packet_status": "supplied_valid"},
            {"goal_id": "B", "capability": "schedule",
             "parts": ["torso"], "window": [0, 200], "deps": ["A"],
             "mandatory": True, "packet_status": "supplied_valid"},
            {"goal_id": "C", "capability": "timing",
             "parts": ["head"], "window": [0, 200], "deps": [],
             "mandatory": True, "packet_status": "supplied_valid"}],
        "engines": [
            {"engine_id": "e1", "capabilities": ["chunk_select"],
             "engine_class": "chunk", "forbidden_class": None,
             "tier_prices": [10, 20, 40], "tier_durations": [10, 10, 10],
             "capacity": 2},
            {"engine_id": "e2", "capabilities": ["schedule"],
             "engine_class": "scheduler", "forbidden_class": None,
             "tier_prices": [10, 20, 40], "tier_durations": [10, 10, 10],
             "capacity": 2},
            {"engine_id": "e3", "capabilities": ["timing"],
             "engine_class": "timer", "forbidden_class": None,
             "tier_prices": [10, 20, 40], "tier_durations": [10, 10, 10],
             "capacity": 2}],
        "constraints": [],
        "state_slots": [
            {"slot_id": "s1", "status": "UNKNOWN", "provenance": "prov1"},
            {"slot_id": "s2", "status": "UNKNOWN", "provenance": "prov2"}],
        "goal_slot_deps": {"A": ["s1"]}, "budget_cost": 200,
        "step_cap": 14, "retry_cap": 6, "all_or_nothing": False,
        "user_stop": False}
    key = {"family": "F6", "subcase": "worked_example",
           "required_tier": {"A": 1, "B": 1, "C": 1}, "failures": {}}
    result = simulate_router(task, key, "reference")
    validation = validate(task, key, result)
    ledger = result["final"]["ledger"]
    expected = [{"slot_id": "s1", "provenance": "prov1",
                 "blocked_goal_ids": ["A", "B"]},
                {"slot_id": "s2", "provenance": "prov2",
                 "blocked_goal_ids": []}]
    return {"pass": bool(validation["success"]
                         and ledger["unknown_slots"] == expected),
            "unknown_slots": ledger["unknown_slots"],
            "expected": expected, "status": result["final"]["status"]}


def main():
    tasks, keys = generate(TEST_SEED)
    cert = certificate(tasks, keys, load_dev_tasks())
    attainability = reference_attainability(tasks, keys, TEST_SEED)
    worked = b3_worked_example()
    dev60 = dev60_check()
    audit = import_audit()
    summary = {
        "certificate_pass": cert["pass"],
        "certificate_failed": [c for c in cert["checks"] if not c["pass"]],
        "certificate_counts": cert["counts"],
        "attainability_pass": attainability["pass"],
        "attainability_families": attainability["families"],
        "attainability_failed_bars": [b for b in attainability["bars"]
                                      if not b["pass"]],
        "rival_success": attainability["rival_success"],
        "reference_success_total": attainability["true_success_total"],
        "abstain_counts": attainability["abstain_counts"],
        "b3_worked_example_pass": worked["pass"],
        "dev60_pass": dev60["pass"],
        "dev60_reference_success": dev60["reference_success"],
        "dev60_failures": dev60["failures"],
        "dev60_conflict_agreement": dev60["conflict_agreement"],
        "dev60_shapes": dev60["shapes"],
        "verifier_imports_executive": any(
            audit["verifier_imports_executive_package"].values()),
    }
    print(json.dumps(summary, indent=2))
    return 0 if (cert["pass"] and attainability["pass"]
                 and worked["pass"] and dev60["pass"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())

"""CLI: dev set, sealing (seed commitment + certificates), scoring.

Order enforced by construction (protocol section 13): protocol freeze
-> dev disclosure -> builder freeze -> verifier freeze -> seed drawn
by seed holder -> commitment recorded -> generate/certify/seal ->
single scoring run -> reveal. This tool records commitments and
certificates; it cannot by itself prove role separation, which the
hash-chained manifest (manifest.py) evidences.
"""
from __future__ import annotations

import argparse
import ast
import copy
import hashlib
import json
import os
import random
import shlex
import sys
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import checker
import connection_gate
import generator
import harness
import manifest as manifest_mod
from rivals import reference_router, rival_routers

DEV_SEED = b"executive-fix2-dev-v2"
# Burned v1 revealed-seed commitment; reuse is refused (v2 A6).
BURNED_COMMITMENTS = {"ec08b3742e98b00f4e061614ded150da136ce74709953065812d9489e4a6f93d"}
HERE = os.path.dirname(os.path.abspath(__file__))
UAI_ROOT = os.path.dirname(os.path.dirname(HERE))
# Builder interface (docs/EXECUTIVE_FIX_BUILDER.md), run from uai root.
DEFAULT_EXECUTIVE_CMD = "python3 -m src.uai.newborn.executive_json"


def _write_json(path, obj):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1)


def _read_json(path):
    with open(path) as fh:
        return json.load(fh)


def shuffled_variant(task):
    variant = copy.deepcopy(task)
    rng = random.Random(hashlib.sha256(
        (task["task_id"] + "|shuffle").encode()).hexdigest())
    for key in ("goals", "engines", "constraints", "state_slots"):
        rng.shuffle(variant[key])
    return variant


def renamed_variant(task, hidden):
    variant = copy.deepcopy(task)
    vhidden = copy.deepcopy(hidden)
    mapping = {}
    for engine in variant["engines"]:
        new_id = hashlib.sha256(
            (task["task_id"] + "|" + engine["engine_id"]).encode()
        ).hexdigest()[:16]
        mapping[engine["engine_id"]] = new_id
        engine["engine_id"] = new_id
    if variant.get("edit"):
        for engine in variant["edit"]["prior_engines"]:
            engine["engine_id"] = mapping.get(engine["engine_id"],
                                              engine["engine_id"])
        for node in variant["edit"]["prior_plan"]:
            node["engine_id"] = mapping.get(node["engine_id"], node["engine_id"])
            from base_router import node_hash
            node["hash"] = node_hash(node)
    vhidden["failures"] = {
        gid: {mapping.get(eid, eid): kind for eid, kind in entry.items()}
        for gid, entry in vhidden.get("failures", {}).items()}
    return variant, vhidden


def score_router(tasks, router, name):
    scored = []
    for task, hidden in tasks:
        max_attempts = 10 * task["step_cap"] if name == "C8" else None
        result = harness.run_router(task, hidden, router,
                                    max_attempts=max_attempts)
        scored.append(checker.score_result(task, hidden, result))
    return scored


def score_rivals(tasks):
    return {name: score_router(tasks, router, name)
            for name, router in rival_routers().items()}


def invariance_for(tasks, run_one):
    """run_one(task, hidden) -> scored row. Two variant types separately."""
    out = {}
    for kind in ("shuffled", "renamed"):
        match = 0
        for task, hidden in tasks:
            original = run_one(task, hidden)
            if kind == "shuffled":
                variant, vhidden = shuffled_variant(task), hidden
            else:
                variant, vhidden = renamed_variant(task, hidden)
            varied = run_one(variant, vhidden)
            if checker.decision_signature(task, original) == \
                    checker.decision_signature(variant, varied):
                match += 1
        out[kind] = {"match": match, "n": len(tasks)}
    return out


def attainability(tasks):
    """Section 14 certificate: reference meets every bar with slack."""
    reference = score_router(tasks, reference_router(), "reference")
    rivals = score_rivals(tasks)
    invariance = invariance_for(
        tasks, lambda t, h: checker.score_result(
            t, h, harness.run_router(t, h, reference_router())))
    evaluation = checker.evaluate(reference, rivals, tasks,
                                  invariance=invariance)
    slack_failures = []
    for fam, d in evaluation["families"].items():
        if d["success"] < 38:
            slack_failures.append(f"{fam} reference {d['success']} < 38")
    paired = evaluation["paired"]
    true_success = evaluation["true_success"]
    if true_success - paired["C1"]["success"] < 84:
        slack_failures.append("C1 margin slack < 5pp")
    if true_success - paired["C2"]["success"] < 48:
        slack_failures.append("C2 margin slack < 5pp")
    if evaluation["true_median_cost"] > 0.60 * paired["C3"]["median_cost"]:
        slack_failures.append("C3 median-cost slack")
    for name, bar in evaluation["bars"].items():
        if not bar["pass"]:
            slack_failures.append(f"bar {name} fails for reference")
    return {"pass": not slack_failures, "slack_failures": slack_failures,
            "reference_success": true_success,
            "families": evaluation["families"],
            "rival_success": {k: v["success"] for k, v in paired.items()},
            "bars": evaluation["bars"]}


def import_audit():
    audit = {}
    for name in sorted(os.listdir(HERE)):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(HERE, name)) as fh:
            tree = ast.parse(fh.read())
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".")[0])
        audit[name] = sorted(imports)
    forbidden = {name: [i for i in imports if i in ("uai", "executive")]
                 for name, imports in audit.items()}
    return {"imports": audit,
            "executive_package_imports": {k: v for k, v in forbidden.items() if v}}


def file_hashes():
    out = {}
    for name in sorted(os.listdir(HERE)):
        path = os.path.join(HERE, name)
        if os.path.isfile(path) and not name.endswith((".json", ".pyc")):
            out[name] = manifest_mod.sha256_file(path)
    return out


def cmd_dev(args):
    tasks = generator.generate(DEV_SEED, per_family=10)
    _write_json(args.out, {"seed_disclosed": DEV_SEED.decode(),
                           "tasks": [t for t, _ in tasks]})
    _write_json(args.keys, {"tasks": [h for _, h in tasks]})
    print(f"dev: {len(tasks)} tasks -> {args.out}, keys -> {args.keys}")
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        subs = sorted({h['labels']['subcase'] for _, h in tasks
                       if h['labels']['family'] == fam})
        print(f"  {fam}: {subs}")
    return 0


def scored_abstain_pool(tasks):
    """Exact checker pool (v2 A4): mandatory goals, families
    F1/F2/F4/F6, user_stop tasks excluded, should-abstain = oracle
    blocked. Certificate and scoring denominators are this one pool."""
    should = should_not = 0
    for task, hidden in tasks:
        if hidden["labels"]["family"] not in ("F1", "F2", "F4", "F6"):
            continue
        if task.get("user_stop"):
            continue
        oracle = checker.compute_oracle(task, hidden)
        for g in task["goals"]:
            if not g["mandatory"]:
                continue
            if g["goal_id"] in oracle["blocked"]:
                should += 1
            else:
                should_not += 1
    return should, should_not


def cmd_seal(args):
    if args.generate_seed:
        if os.path.exists(args.seed_file):
            print("refusing to overwrite existing seed file", file=sys.stderr)
            return 2
        seed = os.urandom(32)  # CSPRNG, drawn by seed holder after freezes
        with open(args.seed_file, "wb") as fh:
            fh.write(seed)
        os.chmod(args.seed_file, 0o600)
    else:
        with open(args.seed_file, "rb") as fh:
            seed = fh.read()
    if len(seed) != 32:
        print(f"seed must be 32 raw bytes, got {len(seed)}", file=sys.stderr)
        return 2
    commitment = hashlib.sha256(seed).hexdigest()  # single encoding, A6
    if commitment in BURNED_COMMITMENTS or seed == DEV_SEED:
        print("refusing burned/dev seed; fresh seed required", file=sys.stderr)
        return 2
    # Freeze manifest must already carry every pre-seed event, appended
    # at its event (A5); commitment is appended BEFORE generation.
    pre_seed = [x for x in manifest_mod.ORDER
                if manifest_mod.ORDER.index(x)
                < manifest_mod.ORDER.index("seed_commitment")]
    try:
        manifest_mod.require_labels(args.manifest, pre_seed)
    except Exception as exc:
        print(f"seal refused: {exc}", file=sys.stderr)
        return 2
    commitment_doc = {"commitment": commitment,
                      "encoding": "sha256(raw seed bytes) hex",
                      "timestamp_utc": datetime.now(timezone.utc).isoformat()}
    _write_json(args.commitment, commitment_doc)
    print(f"seed commitment {commitment} -> {args.commitment}")
    manifest_mod.append_entry(args.manifest, args.commitment_label,
                              "seed_holder", args.commitment)

    tasks = generator.generate(seed, per_family=40)
    cert = generator.certificate(tasks)
    should, should_not = scored_abstain_pool(tasks)
    cert["counts"]["scored_should_abstain_goals"] = should
    cert["counts"]["scored_should_not_abstain_goals"] = should_not
    if should < 60 or should_not < 60:
        cert["pass"] = False
        cert["failures"].append(
            f"scored abstain pool {should}/{should_not} < 60/60")
    overlap = []
    if args.dev_keys and os.path.exists(args.dev_keys):
        dev_hashes = {h["labels"]["template_hash"]
                      for h in _read_json(args.dev_keys)["tasks"]}
        overlap = [h["labels"]["template_hash"] for _, h in tasks
                   if h["labels"]["template_hash"] in dev_hashes]
    attain = attainability(tasks) if cert["pass"] and not overlap else None
    void = not cert["pass"] or bool(overlap) or not (attain and attain["pass"])
    sealed = {"commitment": commitment,
              "generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "void": void,
              "certificate": cert,
              "dev_template_overlap": overlap,
              "attainability": attain,
              "tasks": [{"visible": t, "hidden": h} for t, h in tasks]}
    _write_json(args.out, sealed)
    if not void:
        manifest_mod.append_entry(args.manifest, "sealed_set",
                                  "verifier", args.out)
    print(f"sealed {len(tasks)} tasks -> {args.out}; certificate "
          f"{'PASS' if cert['pass'] else 'FAIL ' + str(cert['failures'])}; "
          f"attainability {'PASS' if attain and attain['pass'] else 'FAIL'}; "
          f"void={void}")
    if attain and not attain["pass"]:
        print("attainability slack failures:", attain["slack_failures"])
    return 2 if void else 0


def _load_sealed(path):
    doc = _read_json(path)
    return doc, [(entry["visible"], entry["hidden"]) for entry in doc["tasks"]]


def cmd_score(args):
    if args.skip_connection:
        print("scoring refused: connection gate may not be skipped (A1)",
              file=sys.stderr)
        return 2
    try:
        manifest_mod.require_labels(
            args.manifest,
            [x for x in manifest_mod.ORDER
             if manifest_mod.ORDER.index(x)
             <= manifest_mod.ORDER.index("sealed_set")
             and not x.startswith("seed_commitment_void")])
    except Exception as exc:
        print(f"scoring refused: {exc}", file=sys.stderr)
        return 2
    doc, tasks = _load_sealed(args.sealed)
    if doc.get("void"):
        print("sealed set is VOID; scoring refused", file=sys.stderr)
        return 2
    if args.seed_file:
        with open(args.seed_file, "rb") as fh:
            revealed = hashlib.sha256(fh.read()).hexdigest()
        if revealed != doc["commitment"]:
            print("revealed seed does not match commitment", file=sys.stderr)
            return 2
        print("revealed seed matches commitment")
    cmd = shlex.split(args.executive_cmd)
    cache = {}

    def run_one(task, hidden):
        key = (task["task_id"], json.dumps(task, sort_keys=True)[:200],
               len(task["engines"]),
               tuple(e["engine_id"] for e in task["engines"][:1]))
        # originals are cached by identity of the task object content hash
        digest = hashlib.sha256(
            json.dumps(task, sort_keys=True).encode()).hexdigest()
        if digest not in cache:
            result = harness.run_executive(cmd, task, hidden,
                                           timeout=args.timeout,
                                           cwd=args.executive_cwd)
            cache[digest] = checker.score_result(task, hidden, result)
        return cache[digest]

    true_scored = [run_one(t, h) for t, h in tasks]
    invariance = invariance_for(tasks, run_one)
    rivals = score_rivals(tasks)
    connection = None
    if not args.skip_connection:
        connection = connection_gate.score_connection(
            lambda inp: harness.run_connection_case(cmd, inp,
                                                    timeout=args.timeout,
                                                    cwd=args.executive_cwd))
    evaluation = checker.evaluate(true_scored, rivals, tasks,
                                  invariance=invariance,
                                  connection=connection)
    report = {
        "commitment": doc["commitment"],
        "certificate": doc["certificate"],
        "evaluation": evaluation,
        "invariance": invariance,
        "connection_gate": connection,
        "import_audit": import_audit(),
        "file_hashes": file_hashes(),
        "makespan_ratios": [s["makespan_ratio"] for s in true_scored],
        "ledger_samples": [(s["final"] or {}).get("ledger")
                           for s in true_scored[:3]],
        "claim_ceiling": "Step 5 choosing only; acting/likeness/anatomy "
                         "UNKNOWN; owner eye UNJUDGED (protocol section 1).",
    }
    _write_json(args.out, report)
    manifest_mod.append_entry(args.manifest, "scoring_report",
                              "verifier", args.out)
    print(f"executive success {evaluation['true_success']}/240; "
          f"families {evaluation['families']}; "
          f"hard violations {evaluation['hard_violation_count']}; "
          f"all bars pass: {evaluation['all_bars_pass']}")
    for name, bar in evaluation["bars"].items():
        if not bar["pass"]:
            print(f"  BAR FAIL {name}: {bar['detail']}")
    print(f"report -> {args.out}")
    return 0 if evaluation["all_bars_pass"] else 1


def cmd_score_dev(args):
    visible = _read_json(args.dev)["tasks"]
    keys = _read_json(args.keys)["tasks"]
    tasks = list(zip(visible, keys))
    cmd = shlex.split(args.executive_cmd)
    scored = [checker.score_result(
        t, h, harness.run_executive(cmd, t, h, timeout=args.timeout,
                                    cwd=args.executive_cwd))
        for t, h in tasks]
    for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
        rows = [s for s in scored if s["family"] == fam]
        print(f"{fam}: {sum(s['success'] for s in rows)}/{len(rows)}")
    for s in scored:
        if not s["success"]:
            print(f"  FAIL {s['family']} {s['subcase']} {s['reasons']}")
    print(f"dev total {sum(s['success'] for s in scored)}/{len(scored)}")
    return 0


def cmd_reference_check(args):
    if args.dev:
        tasks = generator.generate(DEV_SEED, per_family=10)
        reference = score_router(tasks, reference_router(), "reference")
        for fam in ("F1", "F2", "F3", "F4", "F5", "F6"):
            rows = [s for s in reference if s["family"] == fam]
            print(f"{fam}: {sum(s['success'] for s in rows)}/{len(rows)}")
        for s in reference:
            if not s["success"]:
                print(f"  FAIL {s['family']} {s['subcase']} {s['reasons']}")
        return 0
    with open(args.seed_file, "rb") as fh:
        seed = fh.read()
    tasks = generator.generate(seed, per_family=40)
    cert = generator.certificate(tasks)
    print("certificate:", "PASS" if cert["pass"] else cert["failures"])
    print(json.dumps(cert["counts"], indent=1, default=str))
    attain = attainability(tasks)
    print("attainability:", "PASS" if attain["pass"] else
          attain["slack_failures"])
    print("reference:", attain["reference_success"], attain["families"])
    print("rivals:", attain["rival_success"])
    return 0 if cert["pass"] and attain["pass"] else 1


def cmd_manifest_add(args):
    entry = manifest_mod.append_entry(args.manifest, args.label, args.role,
                                      artifact_path=args.artifact)
    print(json.dumps(entry, indent=1))
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("dev")
    p.add_argument("--out", default=os.path.join(HERE, "dev60.json"))
    p.add_argument("--keys", default=os.path.join(HERE, "dev60_keys.json"))
    p.set_defaults(fn=cmd_dev)
    p = sub.add_parser("seal")
    p.add_argument("--seed-file", required=True)
    p.add_argument("--generate-seed", action="store_true")
    p.add_argument("--out", required=True)
    p.add_argument("--commitment", required=True)
    p.add_argument("--dev-keys", default=os.path.join(HERE, "dev60_keys.json"))
    p.add_argument("--manifest", required=True)
    p.add_argument("--commitment-label", default="seed_commitment",
                   choices=["seed_commitment", "seed_commitment_void1",
                            "seed_commitment_void2"])
    p.set_defaults(fn=cmd_seal)
    p = sub.add_parser("score")
    p.add_argument("--sealed", required=True)
    p.add_argument("--executive-cmd", default=DEFAULT_EXECUTIVE_CMD)
    p.add_argument("--executive-cwd", default=UAI_ROOT)
    p.add_argument("--out", required=True)
    p.add_argument("--seed-file")
    p.add_argument("--timeout", type=int, default=30)
    p.add_argument("--skip-connection", action="store_true")
    p.add_argument("--manifest", required=True)
    p.set_defaults(fn=cmd_score)
    p = sub.add_parser("score-dev")
    p.add_argument("--executive-cmd", default=DEFAULT_EXECUTIVE_CMD)
    p.add_argument("--executive-cwd", default=UAI_ROOT)
    p.add_argument("--dev", default=os.path.join(HERE, "dev60.json"))
    p.add_argument("--keys", default=os.path.join(HERE, "dev60_keys.json"))
    p.add_argument("--timeout", type=int, default=30)
    p.set_defaults(fn=cmd_score_dev)
    p = sub.add_parser("reference-check")
    p.add_argument("--seed-file")
    p.add_argument("--dev", action="store_true")
    p.set_defaults(fn=cmd_reference_check)
    p = sub.add_parser("manifest-add")
    p.add_argument("--manifest", required=True)
    p.add_argument("--label", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--artifact")
    p.set_defaults(fn=cmd_manifest_add)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())

"""Verifier self-test on burned test seeds (never a scoring run).

Checks: dev reference 60/60; exam certificate + attainability
(reference 240, all bars, invariance) on a test seed; builder JSONL
subprocess transport via a throwaway fake executive in /tmp wrapping
the reference router (test fixture only, not shipped to the builder);
connection-gate plumbing; seal/commitment/manifest chain; full score
run against the fake executive on a sealed test set.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import checker
import connection_gate
import generator
import harness
import manifest as manifest_mod
import run
from rivals import reference_router

FAKE_EXECUTIVE = '''
import json, sys
sys.path.insert(0, {here!r})
from base_router import BaseRouter

line = sys.stdin.readline()
if not line:
    raise SystemExit(0)
msg = json.loads(line)
if msg.get("type") == "connection_case":
    case = msg["case"]
    resp = {{"type": "connection_result", "action": "abstain"}}
    if "packet_hash" in case and "record_hash" in case and case["packet_hash"] != case["record_hash"]:
        resp["action"] = "abstain"
    elif "history" in case:
        resp["action"] = "abstain"
    elif "visual_slot" in case:
        resp = {{"type": "connection_result", "action": "plan", "route": "wave-route"}}
    elif "edit_part" in case:
        resp = {{"type": "connection_result", "action": "plan",
                 "scope_parts": case["serving_parts"],
                 "unchanged_hashes": case["out_of_scope_hashes"]}}
    elif case.get("chunks_in_scope") == 0:
        resp = {{"type": "connection_result", "action": "unknown",
                 "widened_once": True, "tolerance_relaxed": False}}
    elif case.get("request") in ("warp", "camera_pan", "physics_simulation"):
        resp["action"] = "owner_ruling"
    elif case.get("route") == "practise":
        resp = {{"type": "connection_result", "action": "schedule_only",
                 "online_generation": False}}
    elif case.get("purpose_word") == "dance" and case.get("packet_status") == "absent":
        resp["action"] = "abstain"
    elif case.get("purpose_word") == "bow":
        resp = {{"type": "connection_result", "action": "schedule_only",
                 "practise_only": True}}
    elif case.get("purpose_word") == "hello":
        resp = {{"type": "connection_result", "action": "plan",
                 "packet_source": case["packet_source"],
                 "silent_dictionary_merge": False}}
    elif "prior_ledger_entries" in case:
        resp = {{"type": "connection_result", "action": "plan",
                 "ledger_entries": case["prior_ledger_entries"] + 1,
                 "hashes_recorded": True}}
    else:
        resp["action"] = "plan"
    print(json.dumps(resp), flush=True)
    raise SystemExit(0)

task = msg  # line 1: raw visible task (builder interface)

def attempt(att):
    print(json.dumps({{"type": "attempt", **att}}), flush=True)
    return json.loads(sys.stdin.readline())

final = BaseRouter().run(task, attempt)
# emit builder-style aliases to exercise harness normalization
final["recomputed"] = final.pop("recomputed_goal_ids")
final["reused"] = final.pop("reused_goal_ids")
final["blocked"] = final["ledger"]["blocked_goals"]
final["total_cost"] = final["ledger"]["total_traced_cost"]
print(json.dumps(final), flush=True)
'''


def main():
    failures = []

    def check(name, ok, detail=""):
        print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")
        if not ok:
            failures.append(name)

    dev = generator.generate(run.DEV_SEED, per_family=10)
    dev_ref = run.score_router(dev, reference_router(), "reference")
    check("dev_reference_60", sum(s["success"] for s in dev_ref) == 60,
          f"{sum(s['success'] for s in dev_ref)}/60")

    test_seed = b"SELFTEST-BURNED-SEED-0123456789ab"[:32]
    tasks = generator.generate(test_seed, per_family=40)
    cert = generator.certificate(tasks)
    check("grammar_certificate", cert["pass"], str(cert["failures"]))
    attain = run.attainability(tasks)
    check("attainability_certificate", attain["pass"],
          str(attain["slack_failures"]))
    check("reference_240", attain["reference_success"] == 240,
          str(attain["families"]))

    with tempfile.TemporaryDirectory() as tmp:
        fake = os.path.join(tmp, "fake_executive.py")
        with open(fake, "w") as fh:
            fh.write(FAKE_EXECUTIVE.format(here=run.HERE))
        cmd = [sys.executable, fake]
        scored = [checker.score_result(
            t, h, harness.run_executive(cmd, t, h)) for t, h in dev]
        check("subprocess_transport_dev",
              sum(s["success"] for s in scored) == 60,
              f"{sum(s['success'] for s in scored)}/60")
        conn = connection_gate.score_connection(
            lambda inp: harness.run_connection_case(cmd, inp))
        check("connection_gate_plumbing", conn["passed"] == 24,
              f"{conn['passed']}/24")

        # seal + commitment + manifest-at-event + full score, in /tmp.
        # Dummy freeze artifacts stand in for protocol/builder/verifier
        # files; each entry is appended at its (simulated) event.
        manifest_path = os.path.join(tmp, "freeze_manifest.json")
        for label in manifest_mod.ORDER:
            if label.startswith(("seed_commitment", "sealed", "scoring")):
                break
            art = os.path.join(tmp, label + ".txt")
            with open(art, "w") as fh:
                fh.write(label)
            role = manifest_mod.ROLES.get(label, "verifier")
            manifest_mod.append_entry(manifest_path, label, role, art)
        try:
            manifest_mod.append_entry(manifest_path, "protocol",
                                      "verifier", art)
            check("manifest_duplicate_refused", False)
        except ValueError:
            check("manifest_duplicate_refused", True)
        seed_file = os.path.join(tmp, "seed.bin")
        sealed = os.path.join(tmp, "sealed.json")
        commitment = os.path.join(tmp, "commitment.json")
        rc = subprocess.run(
            [sys.executable, os.path.join(run.HERE, "run.py"), "seal",
             "--seed-file", seed_file, "--generate-seed",
             "--out", sealed, "--commitment", commitment,
             "--manifest", manifest_path],
            capture_output=True, text=True)
        check("seal", rc.returncode == 0, rc.stdout.strip().splitlines()[-1]
              if rc.stdout else rc.stderr)
        with open(seed_file, "rb") as fh:
            digest = hashlib.sha256(fh.read()).hexdigest()
        with open(commitment) as fh:
            recorded = json.load(fh)["commitment"]
        check("seed_commitment_encoding", digest == recorded)
        ok, detail = manifest_mod.verify_chain(manifest_path)
        check("manifest_chain", ok, detail)
        labels = [e["label"] for e in manifest_mod.load(manifest_path)]
        check("manifest_commitment_before_sealed",
              labels.index("seed_commitment") < labels.index("sealed_set"),
              str(labels[-3:]))
        with open(sealed) as fh:
            cert_counts = json.load(fh)["certificate"]["counts"]
        check("abstain_pool_reconciled",
              cert_counts["scored_should_abstain_goals"] >= 60
              and cert_counts["scored_should_not_abstain_goals"] >= 60,
              f"{cert_counts['scored_should_abstain_goals']}/"
              f"{cert_counts['scored_should_not_abstain_goals']}")
        # temporal de-escalation: order-free lowering must not count
        bad = [{"goal_id": "a", "tier": 1, "outcome": "PASS",
                "verifier": False},
               {"goal_id": "b", "tier": 3, "outcome": "PASS",
                "verifier": False}]
        good = list(reversed(bad))
        check("deescalation_temporal",
              not checker._trace_deescalates(bad)
              and checker._trace_deescalates(good))
        report = os.path.join(tmp, "report.json")
        rc = subprocess.run(
            [sys.executable, os.path.join(run.HERE, "run.py"), "score",
             "--sealed", sealed, "--out", report,
             "--executive-cmd", f"{sys.executable} {fake}",
             "--seed-file", seed_file, "--manifest", manifest_path],
            capture_output=True, text=True)
        check("full_score_fake_executive", rc.returncode == 0,
              (rc.stdout + rc.stderr).strip().splitlines()[-1]
              if (rc.stdout + rc.stderr).strip() else "")

    print("SELFTEST", "PASS" if not failures else f"FAIL {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())

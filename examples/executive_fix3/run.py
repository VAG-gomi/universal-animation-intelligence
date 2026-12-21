"""Seal + single scoring run for executive fix3 (B6/B7/B8).

Order: freeze manifest entries -> draw 32-byte CSPRNG seed (0600,
outside builder paths, never overwrite) -> commitment recorded in
commitment.json + manifest BEFORE generation -> generate + grammar
certificate + reference attainability (VOID before scoring on
failure, max two void regenerations) -> seal -> single scoring run
(executive 240 + invariance 480 + connection 24 via public JSON
interface only; rivals C1-C8 same session) -> reveal seed, verify
commitment, publish report, burn set. No retune/rescore.
"""
import hashlib
import json
import os
import random
import secrets
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from checker import evaluate
from connection_gate import make_cases, score_cases
from generator import certificate, generate
from harness import run_executive_connection, run_executive_task, simulate_router
from invariance import compare, remap_key, renamed_variant, shuffled_variant
from manifest import Manifest, sha256_file
from rivals import DESCRIPTIONS, run_rivals
from selftest import import_audit, load_dev_tasks, reference_attainability

HERE = os.path.dirname(os.path.abspath(__file__))
UAI = os.path.abspath(os.path.join(HERE, "..", ".."))
PROTOCOL = os.path.join(UAI, "docs", "EXECUTIVE_FIX3_PROTOCOL.md")
PROTOCOL_SHA = "6e4f2c4b706bcff9f6f19326f9fa71bd27cbc7f23a7c9b251eae1e6e644dc047"
BUILDER_SHA_SUPPLIED = \
    "ddd3ec1e97c5ad0c4d83cb9c735eb3dfbf26e990a51f5f17924f314b04e53265"
BURNED_COMMITMENTS = {
    "ec08b3742e98b00f4e061614ded150da136ce74709953065812d9489e4a6f93d",
    # fix2 commitment prefix c2c2c177... full value not in protocol;
    # prefix refusal applied in draw_seed
}
CHECKER_SESSION = "8381c2d1-016d-4903-8f8b-431d5b58e852"


def draw_seed(path):
    if os.path.exists(path):
        raise SystemExit("seed file exists, refusing overwrite: " + path)
    seed = secrets.token_bytes(32)
    commitment = hashlib.sha256(seed).hexdigest()
    if commitment in BURNED_COMMITMENTS or commitment.startswith("c2c2c177"):
        raise SystemExit("burned seed commitment refused")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(seed)
    os.chmod(path, 0o600)
    return seed, commitment


def independence_detail(manifest):
    labels = [e["label"] for e in manifest.entries]
    items = {
        "protocol_hash_matches_supplied":
            sha256_file(PROTOCOL) == PROTOCOL_SHA,
        "grammar_artifact_present": "grammar" in labels,
        "dev60_artifact_present": "dev60" in labels,
        "builder_code_hash_supplied_by_parent": "builder_code" in labels,
        "builder_capacity_read_and_hashed": False,
        "verifier_artifacts_hashed_before_seed": all(
            label in labels for label in (
                "verifier_base_router", "verifier_generator",
                "verifier_checker", "verifier_rivals", "verifier_harness",
                "verifier_connection_gate", "verifier_manifest",
                "verifier_run", "verifier_selftest")),
        "seed_commitment_before_generation": "seed_commitment" in labels,
        "manifest_hash_chain_valid": manifest.verify_chain(),
        "external_anchors_per_stage": False,
        "builder_import_audit": False,
        "roles_with_session_identifiers": False,
    }
    return {
        "established": False,
        "items_present": sum(1 for v in items.values() if v),
        "items_required": len(items),
        "detail": {
            "items": items,
            "manifest_labels": labels,
            "limits": [
                "No external anchors: uai tree is not a git repository "
                "and no substitute anchor was named before stage 1, so "
                "B6 stage anchors are missing (kill K17 if PASS claimed).",
                "Protocol/grammar/dev60/builder_code manifest entries "
                "were appended by the checker author at scoring-session "
                "time, not at their original freeze times; the manifest "
                "is therefore partly reconstructed.",
                "Builder code and builder capacity doc were not read by "
                "the checker author (B1); builder_code hash is "
                "parent-supplied and unverified by the checker, builder "
                "capacity and builder import audit are UNKNOWN.",
                "Checker/seed-holder role session: " + CHECKER_SESSION
                + "; builder and reviewer session identifiers UNKNOWN "
                "to the checker author.",
                "Honest label: bars as measured, independence "
                "consistent at most, NOT established. PASS is capped "
                "regardless of bars; Step 6 not earned by this run.",
            ]}}


def main():
    manifest_path = os.path.join(HERE, "freeze_manifest.json")
    if os.path.exists(manifest_path):
        raise SystemExit("freeze_manifest.json exists; refusing re-run "
                         "(single scoring run, set burned after scoring)")
    if sha256_file(PROTOCOL) != PROTOCOL_SHA:
        raise SystemExit("protocol hash mismatch")
    manifest = Manifest(manifest_path)
    checker_role = "grammar_checker_author:" + CHECKER_SESSION
    manifest.append("protocol", "protocol_author:UNKNOWN", PROTOCOL)
    manifest.append("grammar", checker_role, os.path.join(HERE, "GRAMMAR.md"))
    manifest.append("dev60", checker_role,
                    os.path.join(UAI, "examples", "executive_fix2",
                                 "dev60.json"),
                    note="disclosed dev material from fix2; dev instances "
                         "burned for exam use")
    manifest.append("builder_code", "builder:UNKNOWN_IDENTIFIER",
                    supplied_hash=BUILDER_SHA_SUPPLIED,
                    note="parent-supplied frozen hash; builder code/doc "
                         "not read by checker author; unverified")
    for label, filename in (
            ("verifier_base_router", "base_router.py"),
            ("verifier_generator", "generator.py"),
            ("verifier_checker", "checker.py"),
            ("verifier_rivals", "rivals.py"),
            ("verifier_harness", "harness.py"),
            ("verifier_connection_gate", "connection_gate.py"),
            ("verifier_manifest", "manifest.py"),
            ("verifier_run", "run.py"),
            ("verifier_selftest", "selftest.py")):
        manifest.append(label, checker_role, os.path.join(HERE, filename))
    print("verifier artifacts frozen in manifest", flush=True)

    dev_tasks = load_dev_tasks()
    voids = []
    tasks = keys = cert = attainability = seed = commitment = None
    for attempt in range(3):
        seed_path = "/tmp/executive_fix3_seed%s.bin" % (
            "" if attempt == 0 else "_void%d" % attempt)
        seed, commitment = draw_seed(seed_path)
        # commitment recorded BEFORE generation/scoring (B7 step 3)
        commitment_record = {
            "commitment_sha256_raw_seed": commitment,
            "recorded_before_generation": True,
            "seed_file": seed_path, "seed_file_mode": "0600",
            "attempt": attempt,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(os.path.join(HERE, "commitment.json"), "w") as fh:
            json.dump(commitment_record, fh, indent=2)
        label = "seed_commitment" if attempt == 0 \
            else "seed_commitment_void%d" % attempt
        manifest.append(label, "seed_holder:" + CHECKER_SESSION,
                        supplied_hash=commitment,
                        note="commitment recorded before generation; "
                             "seed file mode 0600 outside builder paths")
        print("seed commitment recorded before generation:", commitment,
              flush=True)
        tasks, keys = generate(seed)
        cert = certificate(tasks, keys, dev_tasks)
        attainability = reference_attainability(tasks, keys, seed)
        print("certificate pass:", cert["pass"],
              "attainability pass:", attainability["pass"], flush=True)
        if cert["pass"] and attainability["pass"]:
            break
        voids.append({"attempt": attempt, "commitment": commitment,
                      "certificate_failed": [c for c in cert["checks"]
                                             if not c["pass"]],
                      "attainability_failed_bars": [
                          b for b in attainability["bars"] if not b["pass"]]})
        tasks = keys = None
        if attempt == 2:
            report = {"verdict": "VOID", "voids": voids,
                      "note": "certificate/attainability failed three "
                              "times; no executive score computed; "
                              "new protocol version required"}
            with open(os.path.join(HERE, "report.json"), "w") as fh:
                json.dump(report, fh, indent=2)
            print("VOID after three certificate failures", flush=True)
            return 2
    cases = make_cases(seed)
    sealed = {"tasks": tasks, "keys": keys, "connection_cases": cases,
              "seed_commitment": commitment}
    sealed_path = os.path.join(HERE, "sealed.json")
    with open(sealed_path, "w") as fh:
        json.dump(sealed, fh)
    manifest.append("sealed_set", checker_role, sealed_path,
                    note="240 tasks + keys + 24 connection cases")
    print("sealed set hashed in manifest; single scoring run starts",
          flush=True)

    # ---- single scoring run ----
    exec_results = []
    for i, (task, key) in enumerate(zip(tasks, keys)):
        exec_results.append(run_executive_task(task, key, timeout=10.0))
        if (i + 1) % 40 == 0:
            print("executive tasks %d/240" % (i + 1), flush=True)
    rng = random.Random("invariance:" + seed.hex())
    shuffled = [shuffled_variant(t, rng) for t in tasks]
    shuffled_results = []
    for i, (task, key) in enumerate(zip(shuffled, keys)):
        shuffled_results.append(run_executive_task(task, key, timeout=10.0))
        if (i + 1) % 80 == 0:
            print("invariance shuffled %d/240" % (i + 1), flush=True)
    used = set()
    renamed, mappings = [], []
    for task in tasks:
        variant, mapping = renamed_variant(task, rng, used)
        renamed.append(variant)
        mappings.append(mapping)
    renamed_results = []
    for i, (task, key, mapping) in enumerate(zip(renamed, keys, mappings)):
        renamed_results.append(run_executive_task(
            task, remap_key(key, mapping), timeout=10.0))
        if (i + 1) % 80 == 0:
            print("invariance renamed %d/240" % (i + 1), flush=True)
    invariance = {
        "shuffled": compare(tasks, exec_results, shuffled_results, shuffled),
        "renamed": compare(tasks, exec_results, renamed_results, renamed,
                           mappings)}
    responses = []
    for case in cases:
        result = run_executive_connection(case, timeout=10.0)
        responses.append(result["response"])
    connection = score_cases(cases, responses)
    print("connection gate %d/24" % connection["passed"], flush=True)
    rivals = run_rivals(tasks, keys)
    independence = independence_detail(manifest)
    evaluated = evaluate(tasks, keys, exec_results, rivals, invariance,
                         connection, independence)
    bars = evaluated["bars"]
    gated_pass = sum(1 for b in bars if b["pass"])
    gated_fail = [b["id"] for b in bars if not b["pass"]]
    if not gated_fail:
        verdict = "PASS"
    elif any(f["success"] >= 36 for f in evaluated["families"].values()):
        verdict = "PARTIAL"
    else:
        verdict = "FAIL"
    seed_revealed = seed.hex()
    commitment_verified = hashlib.sha256(seed).hexdigest() == commitment
    report = {
        "verdict": verdict,
        "gated_bars_pass": gated_pass, "gated_bars_total": len(bars),
        "gated_bars_failed": gated_fail,
        "protocol_sha256": PROTOCOL_SHA,
        "builder_code_sha256_parent_supplied_unverified":
            BUILDER_SHA_SUPPLIED,
        "seed_commitment_sha256_raw_seed": commitment,
        "seed_revealed_hex": seed_revealed,
        "seed_commitment_verified_after_scoring": commitment_verified,
        "seed_drawn_after_verifier_freeze": True,
        "void_regenerations": voids,
        "certificate": cert,
        "attainability_certificate": attainability,
        "bars": bars,
        "families": evaluated["families"],
        "true_success_total": evaluated["true_success_total"],
        "rival_success": evaluated["rival_success"],
        "rival_descriptions": DESCRIPTIONS,
        "paired_counts": evaluated["paired_counts"],
        "abstain_counts_B2": evaluated["abstain_counts"],
        "failures": evaluated["failures"],
        "per_task": evaluated["per_task"],
        "non_gated_measured_not_counted": evaluated["non_gated"],
        "invariance": invariance,
        "connection": {"passed": connection["passed"],
                       "distinct_inputs": connection["distinct_inputs"],
                       "input_hashes": connection["input_hashes"],
                       "per_case": connection["per_case"]},
        "independence": independence,
        "import_audit": import_audit(),
        "manifest_entries": manifest.entries,
        "claim_ceiling": "Choosing over declared contracts only "
                         "(v1 section 1). Acting, understanding, learned "
                         "language, purpose learning, engine/downstream "
                         "quality, likeness/anatomy (UNKNOWN), avatar "
                         "transfer, production readiness NOT claimed. "
                         "Owner eye UNJUDGED, final for acting. PARTIAL "
                         "is not PASS and does not earn Step 6.",
        "set_burned": True,
        "burned_note": "This 240 set, seed, and connection cases are "
                       "burned after this single scoring run: no "
                       "retune, rescore, or reuse as exam instances.",
    }
    report_path = os.path.join(HERE, "report.json")
    with open(report_path, "w") as fh:
        json.dump(report, fh, indent=2)
    manifest.append("scoring_report", checker_role, report_path)
    report["manifest_entries"] = manifest.entries
    with open(report_path, "w") as fh:
        json.dump(report, fh, indent=2)
    write_doc(report)
    print("verdict", verdict, "gated %d/%d" % (gated_pass, len(bars)),
          "failed", gated_fail, flush=True)
    print("families", evaluated["families"], flush=True)
    return 0


def write_doc(report):
    bars = report["bars"]
    lines = []
    lines.append("# EXECUTIVE FIX3 — UAI Step 5, fresh exam result")
    lines.append("")
    lines.append("## Short plain card")
    lines.append("")
    lines.append("> Same choosing exam, fresh 240 tasks, no bar lowered. "
                 "Verdict: **%s** — gated bars %d/%d PASS. Choosing "
                 "only; acting not claimed; **owner eye UNJUDGED**, "
                 "final for acting. Step 6 is not earned unless every "
                 "gated bar passed with independence established."
                 % (report["verdict"], report["gated_bars_pass"],
                    report["gated_bars_total"]))
    lines.append("")
    fam = report["families"]
    lines.append("Families: " + ", ".join(
        "%s %d/40" % (name, fam[name]["success"])
        for name in ("F1", "F2", "F3", "F4", "F5", "F6"))
        + ". Total task success %d/240." % report["true_success_total"])
    lines.append("")
    if report["gated_bars_failed"]:
        lines.append("Failed gated bars: "
                     + ", ".join("`%s`" % b
                                 for b in report["gated_bars_failed"])
                     + ".")
    else:
        lines.append("No gated bar failed.")
    lines.append("")
    lines.append("## Results table (every gated bar)")
    lines.append("")
    lines.append("| Bar | Result | Numerator | Denominator | Pool | "
                 "Threshold |")
    lines.append("|---|---|---|---|---|---|")
    for bar in bars:
        lines.append("| %s | %s | %s | %s | %s | %s |" % (
            bar["name"], "PASS" if bar["pass"] else "FAIL",
            bar["numerator"], bar["denominator"], bar["pool"],
            bar["threshold"]))
    lines.append("")
    abstain = report["abstain_counts_B2"]
    lines.append("Abstain (B2): TP %d, FP %d, FN %d, TN %d; precision "
                 "%s, recall %s; FP allowance floor(TP/19) = %d."
                 % (abstain["TP"], abstain["FP"], abstain["FN"],
                    abstain["TN"], abstain["precision"],
                    abstain["recall"],
                    abstain["fp_allowance_floor_TP_div_19"]))
    lines.append("")
    lines.append("Rivals (success/240): " + ", ".join(
        "%s %d" % (name, report["rival_success"][name])
        for name in ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"))
        + ". Paired counts overall and per family are in `report.json`.")
    lines.append("")
    lines.append("## Seed, certificate, attainability")
    lines.append("")
    lines.append("- Seed commitment `sha256(raw seed)` recorded before "
                 "generation: `%s`." % report["seed_commitment_sha256_raw_seed"])
    lines.append("- Seed revealed after scoring: `%s`; commitment "
                 "verified: %s."
                 % (report["seed_revealed_hex"],
                    report["seed_commitment_verified_after_scoring"]))
    lines.append("- Grammar certificate PASS: %s. Counts: `%s`."
                 % (report["certificate"]["pass"],
                    json.dumps(report["certificate"]["counts"])))
    lines.append("- Reference attainability PASS: %s; reference "
                 "families %s; reference total %d/240. Certificate "
                 "numbers are in `report.json`, not prose only."
                 % (report["attainability_certificate"]["pass"],
                    json.dumps(report["attainability_certificate"]
                               ["families"]),
                    report["attainability_certificate"]
                    ["true_success_total"]))
    lines.append("- Void regenerations before scoring: %d."
                 % len(report["void_regenerations"]))
    lines.append("")
    lines.append("## Independence evidence limits (plain)")
    lines.append("")
    for limit in report["independence"]["detail"]["limits"]:
        lines.append("- " + limit)
    lines.append("")
    lines.append("## Bounds")
    lines.append("")
    lines.append("- " + report["claim_ceiling"])
    lines.append("- " + report["burned_note"])
    lines.append("- Every failure instance with reason codes, per-task "
                 "executed/blocked sets and ledgers, traces (attempts), "
                 "paired counts, connection full inputs/responses, "
                 "import audit, and manifest are in "
                 "`examples/executive_fix3/report.json`; sealed "
                 "instances and keys in `examples/executive_fix3/"
                 "sealed.json`. A reviewer can recompute every gated "
                 "bar from report + sealed instances + keys without "
                 "reading builder or checker code.")
    lines.append("- Prior Step 1-4 bounds stand unrepaired; fix1/fix2 "
                 "PARTIAL results stand as-is.")
    lines.append("")
    doc_path = os.path.join(UAI, "docs", "EXECUTIVE_FIX3.md")
    with open(doc_path, "w") as fh:
        fh.write("\n".join(lines))


if __name__ == "__main__":
    raise SystemExit(main())

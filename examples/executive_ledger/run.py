"""Seal + single scoring run for executive ledger (protocol v4 L5/L6).

Order: anchor declaration -> protocol -> grammar -> dev60 ->
dev60_keys -> builder_code (hashes computed from files by scorer,
code/doc not read) -> builder_capacity (hash only) -> verifier
artifacts -> stage anchor -> CSPRNG seed (32 bytes, mode 0600,
outside builder paths, never overwrite, burned commitments refused)
-> commitment recorded + anchored BEFORE generation -> generate +
certificate (incl. L4.6 F4 determinacy) + reference attainability
(VOID before scoring on failure, max two void regenerations) ->
seal + anchor -> single scoring run (executive 240 + invariance
480 + connection 24 via subprocess JSONL only; rivals C1-C8 same
session) -> reveal seed, verify commitment, publish report + doc,
burn set. No retune/rescore. Independence bounds are honest:
anchors declared after protocol/builder work began, local git only,
builder/reviewer session identifiers unknown -> independence not
established, PASS capped, PARTIAL kept if any bar fails.
"""
import hashlib
import json
import os
import random
import secrets
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from checker import compare_invariance, evaluate, remap_key, \
    renamed_variant, shuffled_variant
from connection_gate import make_cases, score_cases
from generator import certificate, generate
from harness import run_executive_connection, run_executive_task, \
    simulate_router
from manifest import Manifest, git_anchor, sha256_file
from rivals import DESCRIPTIONS, run_rivals
from selftest import import_audit, load_dev_tasks, reference_attainability

HERE = os.path.dirname(os.path.abspath(__file__))
UAI = os.path.abspath(os.path.join(HERE, "..", ".."))
PROTOCOL = os.path.join(UAI, "docs", "EXECUTIVE_LEDGER_PROTOCOL.md")
BUILDER_DOC = os.path.join(UAI, "docs", "EXECUTIVE_LEDGER_BUILDER.md")
CHECKER_SESSION = "b304f20c-4a77-47d5-b046-fe2078420fe8"
BURNED_PREFIXES = ("ec08b374", "c2c2c177", "ae391e69")


def builder_code_hashes():
    """Hash every .py file in the entrypoint package directory.
    Filenames + hashes only; code is not read by the checker author.
    Bound: without reading imports/capacity doc, the exact runtime
    load set is unknown, so the whole package directory is hashed."""
    package = os.path.join(UAI, "src", "uai", "newborn")
    files = {}
    for name in sorted(os.listdir(package)):
        if name.endswith(".py"):
            files["src/uai/newborn/" + name] = sha256_file(
                os.path.join(package, name))
    combined = hashlib.sha256(json.dumps(
        files, sort_keys=True).encode()).hexdigest()
    return {"files": files, "combined_sha256": combined,
            "bound": "whole entrypoint package directory hashed; exact "
                     "runtime load set unknown without reading builder "
                     "code/capacity doc (independence)"}


def draw_seed(path):
    if os.path.exists(path):
        raise SystemExit("seed file exists, refusing overwrite: " + path)
    seed = secrets.token_bytes(32)
    commitment = hashlib.sha256(seed).hexdigest()
    if commitment.startswith(BURNED_PREFIXES):
        raise SystemExit("burned seed commitment refused")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(seed)
    os.chmod(path, 0o600)
    return seed, commitment


def independence_detail(manifest, anchors, builder_hashes,
                        builder_hashes_after):
    labels = [e["label"] for e in manifest.entries]
    items = {
        "anchor_declaration_before_sealing":
            "anchor_declaration" in labels,
        "anchor_declaration_before_stage1": False,
        "protocol_artifact_hashed": "protocol" in labels,
        "grammar_artifact_present": "grammar" in labels,
        "dev60_artifact_present": "dev60" in labels,
        "dev60_keys_artifact_present": "dev60_keys" in labels,
        "builder_code_hash_computed_by_scorer": "builder_code" in labels,
        "builder_capacity_hashed": "builder_capacity" in labels,
        "builder_code_unchanged_during_scoring":
            builder_hashes == builder_hashes_after,
        "verifier_artifacts_hashed_before_seed": all(
            label in labels for label in (
                "verifier_base_router", "verifier_generator",
                "verifier_checker", "verifier_rivals", "verifier_harness",
                "verifier_connection_gate", "verifier_manifest",
                "verifier_run", "verifier_selftest")),
        "seed_commitment_before_generation": "seed_commitment" in labels,
        "manifest_canonical_order_and_chain": manifest.verify_chain(),
        "stage_anchors_recorded": all(
            anchors.get(stage) for stage in
            ("verifier_artifacts", "seed_commitment", "sealed_set")),
        "external_third_party_anchors": False,
        "builder_import_audit": False,
        "roles_with_session_identifiers": False,
        "dev60_disclosure_to_builder_before_freeze_verified": False,
    }
    return {
        "established": False,
        "items_present": sum(1 for v in items.values() if v),
        "items_required": len(items),
        "detail": {
            "items": items,
            "manifest_labels": labels,
            "anchors": anchors,
            "limits": [
                "Anchor declaration was written before sealing but "
                "after the protocol freeze and after builder work had "
                "begun; L5 stage-1-before-declaration and stages "
                "1-3 external anchors are missing (K17/K23 if "
                "independence claimed).",
                "Anchors are local git commits in "
                "examples/executive_ledger/.git containing the "
                "manifest snapshot: not a third-party timestamp, "
                "not a pushed public repository, not owner receipt.",
                "Builder code and builder capacity doc were not read "
                "by the checker author; hashes were computed from "
                "files only. Builder/reviewer session identifiers "
                "are unknown to the checker author (L2 fails).",
                "Dev60 disclosure to the builder before builder "
                "freeze cannot be verified by the checker author.",
                "Checker/seed-holder session: " + CHECKER_SESSION + ".",
                "Honest label: bars as measured, independence "
                "consistent at most, NOT established. PASS is capped "
                "regardless of bars; Step 6 not earned by this run.",
            ]}}


def ledger_reconciliation(bars, families):
    by_id = {b["id"]: b for b in bars}

    def entry(name, base, carried, bar_ids):
        return {"entry": name, "base_fix2": base,
                "carried_repair_fix3": carried,
                "fresh": {bid: {"pass": by_id[bid]["pass"],
                                "numerator": by_id[bid]["numerator"],
                                "denominator": by_id[bid]["denominator"]}
                          for bid in bar_ids},
                "state": "re-proved" if all(by_id[bid]["pass"]
                                            for bid in bar_ids)
                         else "REGRESSED (recorded, not excused)"}

    return [
        entry("F4 conflict accounting (traced wrong section, L4)",
              "family 39/40, winner 39/40, loser 40/40",
              "family 27/40, winner 31/40, loser 33/40 under "
              "unfrozen checker rule; L4 freeze is the repair",
              ["family_F4", "f4_winner", "f4_loser", "f4_silent"]),
        entry("Abstain precision/recall (B2)",
              "precision FAIL 0.9474 FP11",
              "precision PASS 0.985 FP3, recall 1.0",
              ["abstain_precision", "abstain_recall"]),
        entry("UNKNOWN ledger (B3)", "FAIL 62/63", "PASS 67/67",
              ["unknown_ledger", "unknown_taint_recall"]),
        entry("Connection gate (B5)", "24/24 action-level only",
              "24/24 distinct inputs, full responses",
              ["connection_gate"]),
        entry("Families F1/F2/F3/F5/F6",
              "38/37/40/40/37", "40/40/40/40/36 (F6 at bar under "
              "undefined reason rule)",
              ["family_F1", "family_F2", "family_F3", "family_F5",
               "family_F6"]),
        entry("Rivals C1-C8, invariance, de-escalation, budget",
              "PASS", "PASS",
              ["rival_C1", "rival_C2", "rival_C3", "rival_C4",
               "rival_C5", "rival_C6", "rival_C7", "rival_C8",
               "invariance_shuffled", "invariance_renamed",
               "deescalation", "budget_compliance"]),
        entry("Independence evidence (L5)",
              "not established (no anchors)",
              "not established (manifest partly reconstructed, "
              "dev60_keys/builder_capacity missing)",
              ["independence_evidence"]),
    ]


def main():
    manifest_path = os.path.join(HERE, "freeze_manifest.json")
    if os.path.exists(manifest_path):
        raise SystemExit("freeze_manifest.json exists; refusing re-run "
                         "(single scoring run, set burned after scoring)")
    if not os.path.exists(BUILDER_DOC):
        raise SystemExit("builder doc missing; not sealing/scoring")
    manifest = Manifest(manifest_path)
    checker_role = "grammar_checker_author:" + CHECKER_SESSION
    anchors = {}
    manifest.append("anchor_declaration", checker_role,
                    os.path.join(HERE, "anchor_declaration.md"),
                    note="declared before sealing; bounds stated in "
                         "the declaration (not before stage 1)")
    anchors["anchor_declaration"] = git_anchor(HERE, "anchor_declaration")
    manifest.append("protocol", "protocol_author:unknown_session",
                    PROTOCOL, external_anchor=anchors["anchor_declaration"])
    manifest.append("grammar", checker_role,
                    os.path.join(HERE, "GRAMMAR.md"))
    manifest.append("dev60", checker_role,
                    os.path.join(HERE, "dev60.json"),
                    note="disclosed dev material L4.7, burned for exam use")
    manifest.append("dev60_keys", checker_role,
                    os.path.join(HERE, "dev60_keys.json"))
    builder_hashes = builder_code_hashes()
    hashes_path = os.path.join(HERE, "builder_code_hashes.json")
    with open(hashes_path, "w") as fh:
        json.dump(builder_hashes, fh, indent=2)
    manifest.append("builder_code", "builder:unknown_session",
                    hashes_path,
                    note="hashes computed from files by scorer; code "
                         "not read; combined sha256 "
                         + builder_hashes["combined_sha256"])
    manifest.append("builder_capacity", "builder:unknown_session",
                    BUILDER_DOC,
                    note="hash only; builder doc not read by checker "
                         "author")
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
    anchors["verifier_artifacts"] = git_anchor(HERE, "verifier_artifacts")
    print("verifier artifacts frozen + anchored:",
          anchors["verifier_artifacts"], flush=True)

    dev_tasks = load_dev_tasks()
    voids = []
    tasks = keys = cert = attainability = seed = commitment = None
    for attempt in range(3):
        seed_path = "/tmp/executive_ledger_seed%s.bin" % (
            "" if attempt == 0 else "_void%d" % attempt)
        seed, commitment = draw_seed(seed_path)
        commitment_record = {
            "commitment_sha256_raw_seed": commitment,
            "recorded_before_generation": True,
            "seed_file": seed_path, "seed_file_mode": "0600",
            "attempt": attempt,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                       time.gmtime())}
        with open(os.path.join(HERE, "commitment.json"), "w") as fh:
            json.dump(commitment_record, fh, indent=2)
        label = "seed_commitment" if attempt == 0 \
            else "seed_commitment_void%d" % attempt
        manifest.append(
            label, "seed_holder:" + CHECKER_SESSION,
            supplied_hash=commitment,
            note="commitment recorded before generation; seed file "
                 "mode 0600 outside builder paths; burned "
                 "commitments refused in code",
            external_anchor=anchors["verifier_artifacts"])
        anchors["seed_commitment"] = git_anchor(HERE, "seed_commitment")
        print("seed commitment recorded + anchored before generation:",
              commitment, anchors["seed_commitment"], flush=True)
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
                          b for b in attainability["bars"]
                          if not b["pass"]
                          and b["id"] != "independence_evidence"]})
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
                    note="240 tasks + keys + 24 connection cases",
                    external_anchor=anchors["seed_commitment"])
    anchors["sealed_set"] = git_anchor(HERE, "sealed_set")
    print("sealed set hashed + anchored; single scoring run starts",
          flush=True)

    # ---- single scoring run (subprocess JSONL only) ----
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
        "shuffled": compare_invariance(tasks, exec_results,
                                       shuffled_results, shuffled),
        "renamed": compare_invariance(tasks, exec_results,
                                      renamed_results, renamed, mappings)}
    responses = []
    for case in cases:
        result = run_executive_connection(case, timeout=10.0)
        responses.append(result["response"])
    connection = score_cases(cases, responses)
    print("connection gate %d/24" % connection["passed"], flush=True)
    rivals = run_rivals(tasks, keys)
    builder_hashes_after = builder_code_hashes()
    independence = independence_detail(manifest, anchors, builder_hashes,
                                       builder_hashes_after)
    evaluated = evaluate(tasks, keys, exec_results, rivals, invariance,
                         connection, independence)
    bars = evaluated["bars"]
    assert len(bars) == 41, len(bars)
    gated_pass = sum(1 for b in bars if b["pass"])
    gated_fail = [b["id"] for b in bars if not b["pass"]]
    if not gated_fail and independence["established"]:
        verdict = "PASS"
    elif any(f["success"] >= 36 for f in evaluated["families"].values()):
        verdict = "PARTIAL"
    else:
        verdict = "FAIL"
    report = {
        "verdict": verdict,
        "gated_bars_pass": gated_pass, "gated_bars_total": len(bars),
        "gated_bars_failed": gated_fail,
        "protocol_sha256": sha256_file(PROTOCOL),
        "builder_code_hashes": builder_hashes,
        "builder_code_unchanged_during_scoring":
            builder_hashes == builder_hashes_after,
        "seed_commitment_sha256_raw_seed": commitment,
        "seed_revealed_hex": seed.hex(),
        "seed_commitment_verified_after_scoring":
            hashlib.sha256(seed).hexdigest() == commitment,
        "seed_drawn_after_freezes_and_anchors": True,
        "anchors": anchors,
        "void_regenerations": voids,
        "certificate": cert,
        "attainability_certificate": attainability,
        "ledger_reconciliation_L1": ledger_reconciliation(
            bars, evaluated["families"]),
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
        "manifest_entries_up_to_sealed_set": manifest.entries,
        "manifest_note": "final scoring_report entry is in "
                         "freeze_manifest.json (report is not rewritten "
                         "after hashing, so its manifest hash verifies)",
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
    manifest.append("scoring_report", checker_role, report_path,
                    external_anchor=anchors["sealed_set"])
    anchors["scoring_report"] = git_anchor(HERE, "scoring_report")
    write_doc(report, anchors)
    print("verdict", verdict, "gated %d/%d" % (gated_pass, len(bars)),
          "failed", gated_fail, flush=True)
    print("families", evaluated["families"], flush=True)
    return 0


def write_doc(report, anchors):
    bars = report["bars"]
    lines = []
    lines.append("# EXECUTIVE LEDGER — UAI Step 5, fresh exam result")
    lines.append("")
    lines.append("## Short plain card")
    lines.append("")
    lines.append("> Started from the 231/240 ledger, fixed only the "
                 "traced wrong section (F4 conflict accounting, "
                 "protocol v4 L4), fresh sealed 240 scored from "
                 "0/240, no bar lowered. Verdict: **%s** — gated "
                 "bars %d/%d PASS. Choosing only; acting not "
                 "claimed; **owner eye UNJUDGED**, final for acting. "
                 "Step 6 is not earned unless every gated bar passed "
                 "with independence established."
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
    lines.append("## Ledger reconciliation (L1: carried knowledge, "
                 "fresh proof)")
    lines.append("")
    lines.append("| Entry | Base (fix2) | Carried repair (fix3) | "
                 "Fresh state |")
    lines.append("|---|---|---|---|")
    for entry in report["ledger_reconciliation_L1"]:
        lines.append("| %s | %s | %s | %s |" % (
            entry["entry"], entry["base_fix2"],
            entry["carried_repair_fix3"], entry["state"]))
    lines.append("")
    lines.append("Fresh numbers per entry are in `report.json` "
                 "(`ledger_reconciliation_L1`). A regression is "
                 "recorded against its ledger entry, never excused "
                 "by it; no ledger credit was carried into any bar.")
    lines.append("")
    lines.append("## Results table (every gated bar, 41)")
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
    lines.append("## Seed, certificate, attainability, anchors")
    lines.append("")
    lines.append("- Seed commitment `sha256(raw seed)` recorded and "
                 "anchored before generation: `%s`."
                 % report["seed_commitment_sha256_raw_seed"])
    lines.append("- Seed revealed after scoring: `%s`; commitment "
                 "verified: %s."
                 % (report["seed_revealed_hex"],
                    report["seed_commitment_verified_after_scoring"]))
    lines.append("- Grammar certificate PASS: %s (incl. L4.6 F4 "
                 "determinacy %s, checker/reference conflict "
                 "agreement %s). Counts: `%s`."
                 % (report["certificate"]["pass"],
                    report["certificate"]["counts"].get(
                        "f4_binding_exact_search"),
                    report["certificate"]["counts"].get(
                        "checker_reference_agreement"),
                    json.dumps(report["certificate"]["counts"])))
    lines.append("- Reference attainability PASS: %s; reference "
                 "families %s; reference total %d/240 (independence "
                 "excluded from attainability: it is evidence, not "
                 "attainability). Certificate numbers are in "
                 "`report.json`, not prose only."
                 % (report["attainability_certificate"]["pass"],
                    json.dumps(report["attainability_certificate"]
                               ["families"]),
                    report["attainability_certificate"]
                    ["true_success_total"]))
    lines.append("- Void regenerations before scoring: %d."
                 % len(report["void_regenerations"]))
    lines.append("- Stage anchors (local git commits, bounds below): "
                 "`%s`." % json.dumps(anchors))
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
                 "import audit, manifest entries, and the L4.6 F4 "
                 "determinacy certificate are in "
                 "`examples/executive_ledger/report.json`; sealed "
                 "instances and keys in `examples/executive_ledger/"
                 "sealed.json`; final manifest in "
                 "`examples/executive_ledger/freeze_manifest.json`. "
                 "A reviewer can recompute every gated bar from "
                 "report + sealed instances + keys without reading "
                 "builder or checker code.")
    lines.append("- Prior Step 1-4 bounds stand unrepaired; "
                 "fix1/fix2/fix3 PARTIAL results stand as-is.")
    lines.append("")
    doc_path = os.path.join(UAI, "docs", "EXECUTIVE_LEDGER.md")
    with open(doc_path, "w") as fh:
        fh.write("\n".join(lines))


if __name__ == "__main__":
    raise SystemExit(main())

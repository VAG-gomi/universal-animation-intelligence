"""Seal + single scoring run for executive anchor (protocol v5 A1-A4, incorporating v4 L5/L6).

Order (stages 0-4 already anchored before this module runs):
anchor declaration -> protocol -> grammar+dev60+dev60_keys ->
dev60 disclosure receipt + builder_code (hashes computed from
files, code not read) + builder_capacity -> verifier artifacts ->
CSPRNG seed (32 bytes, mode 0600,
outside builder paths, never overwrite, burned commitments refused)
-> commitment recorded + anchored BEFORE generation -> generate +
certificate (incl. L4.6 F4 determinacy) + reference attainability
(VOID before scoring on failure, max two void regenerations) ->
seal + anchor -> single scoring run (executive 240 + invariance
480 + connection 24 via subprocess JSONL only; rivals C1-C8 same
session) -> reveal seed, verify commitment, publish report + doc,
burn set. No retune/rescore. Independence (v5 A1-A3): stage-0
declaration first, per-stage git + OpenTimestamps anchors, exact
session id per role from own context, dev60 disclosure receipt
before builder freeze; any missing/late anchor, session id, or
receipt -> independence not established, PASS capped, PARTIAL kept
if any bar fails. The seed holder/scorer must supply its own exact
session id via EXECUTIVE_ANCHOR_SCORER_SESSION; it must be pairwise
distinct from protocol/grammar-checker/builder session ids or this
module refuses to draw a seed. This module never reconstructs the
manifest: it continues the anchored stages 0-4 manifest only.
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
from manifest import (Manifest, VERIFIER_LABELS, anchor_stage,
                      canonical_sha256, evaluate_independence,
                      sha256_file)
from rivals import DESCRIPTIONS, run_rivals
from selftest import import_audit, load_dev_tasks, reference_attainability

HERE = os.path.dirname(os.path.abspath(__file__))
UAI = os.path.abspath(os.path.join(HERE, "..", ".."))
PROTOCOL = os.path.join(UAI, "docs", "EXECUTIVE_ANCHOR_PROTOCOL.md")
BUILDER_DOC = os.path.join(UAI, "docs", "EXECUTIVE_ANCHOR_BUILDER.md")
CHECKER_SESSION = "887928e8-cfad-4267-b47b-ba8fa1081295"  # grammar/checker author, own context
BURNED_PREFIXES = ("ec08b374", "c2c2c177", "ae391e69", "0ffa18eb")  # + v4 commitment (v5 A4)


def builder_code_hashes(builder_entry):
    """Re-hash exactly the files listed in the anchored builder_code
    entry. Filenames + hashes only; builder code is not read."""
    files = {}
    for rel in sorted(builder_entry["files"]):
        files[rel] = sha256_file(os.path.join(UAI, rel))
    return {"files": files,
            "combined_sha256": canonical_sha256(files),
            "bound": "anchored builder_code file list re-hashed; "
                     "builder code not read by checker/scorer"}


def scorer_session(manifest):
    """Seed holder/scorer exact session id from its own context,
    supplied via environment; must differ from every prior role."""
    session = os.environ.get("EXECUTIVE_ANCHOR_SCORER_SESSION", "")
    prior = {e.get("session_id") for e in manifest.entries}
    if not session or session in prior:
        raise SystemExit(
            "EXECUTIVE_ANCHOR_SCORER_SESSION must be the scorer's "
            "own exact session id, pairwise distinct from protocol/"
            "grammar-checker/builder ids; refusing seed draw")
    return session


def load_anchors():
    with open(os.path.join(HERE, "anchors.json")) as fh:
        return json.load(fh)


def stage_anchor_pointers(anchors, stage):
    for record in anchors.get("stages", []):
        if record.get("stage") == stage:
            return record["anchor_commit"], record["ots_proof_sha256"]
    raise SystemExit("missing stage %d anchor; refusing" % stage)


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
                        builder_hashes_after,
                        reviewer_session_id=None):
    """V5 A1-A3 counting (manifest.evaluate_independence): complete
    only if stages 0-6 anchored in order, OTS proofs present and
    hash-matching, dev60 receipt hashes match, import audits pass
    both directions, and role session ids are pairwise distinct."""
    return evaluate_independence(
        manifest.entries, anchors, HERE, UAI,
        builder_code_unchanged=(builder_hashes
                                == builder_hashes_after),
        reviewer_session_id=reviewer_session_id, through_stage=6)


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
        entry("Independence evidence (v5 A1-A3, traced wrong "
              "section)",
              "v4: 240/240 tasks, 40/41 bars, independence "
              "12/17 not established (declaration late, local "
              "git only, session ids unknown, dev60 disclosure "
              "unverifiable)",
              "v5: declaration first, per-stage git+OTS anchors, "
              "exact distinct session ids, dev60 receipt; bars/"
              "semantics unchanged",
              ["independence_evidence"]),
    ]


def main():
    """Stages 5-7 continuation of the anchored v5 manifest.

    Refuses unless stages 0-4 are anchored in order (manifest chain
    + anchors.json + OTS proofs), builder hashes still match the
    anchored entry, and no seed/sealed/report entry exists yet
    (single scoring run; never reconstruct, never re-run)."""
    manifest_path = os.path.join(HERE, "freeze_manifest.json")
    if not os.path.exists(manifest_path):
        raise SystemExit("freeze_manifest.json missing; stages 0-4 "
                         "must be anchored before scoring")
    manifest = Manifest(manifest_path)
    if not manifest.verify_chain():
        raise SystemExit("manifest hash chain invalid; refusing")
    names = [e["name"] for e in manifest.entries]
    for done in ("seed_commitment", "sealed_set", "scoring_report"):
        if done in names:
            raise SystemExit(done + " already present; refusing "
                             "re-run (single scoring run)")
    if not all(label in names for label in VERIFIER_LABELS):
        raise SystemExit("verifier artifacts not frozen (stage 4); "
                         "refusing seed draw")
    anchors = load_anchors()
    pre = evaluate_independence(manifest.entries, anchors, HERE, UAI,
                                through_stage=4)
    stage4_items = {k: v for k, v in
                    pre["detail"]["items"].items()
                    if k not in ("builder_code_unchanged_during_scoring",
                                 "seed_commitment_before_sealed_set",
                                 "sealed_set_hashed_before_scoring")}
    if not all(stage4_items.values()):
        raise SystemExit("stages 0-4 independence items incomplete: "
                         + json.dumps(stage4_items))
    builder_entry = manifest.get("builder_code")
    builder_hashes = builder_code_hashes(builder_entry)
    if builder_hashes["combined_sha256"] != builder_entry["sha256"]:
        raise SystemExit("builder code hash differs from anchored "
                         "entry; refusing")
    session = scorer_session(manifest)
    scorer_role = "seed_holder_scorer"
    author = ("executive-anchor-scorer", "scorer@localhost")
    prev_commit, prev_ots = stage_anchor_pointers(anchors, 4)

    dev_tasks = load_dev_tasks()
    voids = []
    tasks = keys = cert = attainability = seed = commitment = None
    for attempt in range(3):
        seed_path = "/tmp/executive_anchor_seed%s.bin" % (
            "" if attempt == 0 else "_void%d" % attempt)
        seed, commitment = draw_seed(seed_path)
        commitment_record = {
            "commitment_sha256_raw_seed": commitment,
            "recorded_before_generation": True,
            "seed_file": seed_path, "seed_file_mode": "0600",
            "attempt": attempt,
            "session_id": session,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                                       time.gmtime())}
        with open(os.path.join(HERE, "commitment.json"), "w") as fh:
            json.dump(commitment_record, fh, indent=2)
        label = "seed_commitment" if attempt == 0 \
            else "seed_commitment_void%d" % attempt
        manifest.append(
            label, 5, scorer_role, session,
            artifact="commitment.json (sha256 of raw seed bytes; "
                     "seed itself never committed/sent)",
            supplied_hash=commitment,
            prev_anchor_commit=prev_commit,
            prev_ots_proof_sha256=prev_ots,
            extra={"note": "commitment anchored before generation; "
                           "seed file mode 0600 outside builder "
                           "paths; burned commitments refused in "
                           "code incl. v4 0ffa18eb...; void cap 2"})
        # Stage 5 anchor BEFORE any generation (manifest snapshot
        # only; commitment.json hash-only may be committed too).
        record, _ = anchor_stage(
            HERE, manifest, 5,
            "stage5: seed commitment freeze manifest (attempt %d)"
            % attempt,
            ["freeze_manifest.json", "commitment.json"],
            author[0], author[1], scorer_role, session,
            prev_commit, prev_ots,
            extra_record={"commitment_sha256_raw_seed": commitment,
                          "attempt": attempt})
        if not record.get("ots_proof_sha256"):
            raise SystemExit("stage5 OTS submission failed, "
                             "recorded in anchors.json; independence "
                             "capped, refusing generation: "
                             + json.dumps(record))
        anchors = load_anchors()
        print("seed commitment anchored before generation:",
              commitment, record["anchor_commit"], flush=True)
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
        prev_commit, prev_ots = (record["anchor_commit"],
                                 record["ots_proof_sha256"])
        if attempt == 2:
            report = {"verdict": "VOID", "voids": voids,
                      "note": "certificate/attainability failed "
                              "three times (void cap 2 exceeded); "
                              "no executive score computed; new "
                              "protocol version required"}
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
    prev_commit, prev_ots = stage_anchor_pointers(anchors, 5)
    manifest.append(
        "sealed_set", 6, scorer_role, session,
        artifact="sealed.json", artifact_path=sealed_path,
        prev_anchor_commit=prev_commit,
        prev_ots_proof_sha256=prev_ots,
        extra={"note": "240 tasks + keys + 24 connection cases; "
                       "hash anchored before scoring, content "
                       "sealed until after scoring (not committed)"})
    # Stage 6 anchor: manifest snapshot only, sealed content stays out.
    record, _ = anchor_stage(
        HERE, manifest, 6, "stage6: sealed-set hash freeze manifest",
        ["freeze_manifest.json"], author[0], author[1],
        scorer_role, session, prev_commit, prev_ots,
        extra_record={"sealed_set_sha256":
                      manifest.get("sealed_set")["sha256"]})
    if not record.get("ots_proof_sha256"):
        raise SystemExit("stage6 OTS submission failed, recorded in "
                         "anchors.json; independence capped, "
                         "refusing scoring: " + json.dumps(record))
    anchors = load_anchors()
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
    builder_hashes_after = builder_code_hashes(builder_entry)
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
        "verdict_note": "PASS here is scoring-time; stage-7 report "
                        "anchor + reviewer refutation (distinct "
                        "session) must complete before the PASS "
                        "claim stands / Step 6 is earned",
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
        "scorer_session_id": session,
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
    prev_commit, prev_ots = stage_anchor_pointers(anchors, 6)
    manifest.append(
        "scoring_report", 7, scorer_role, session,
        artifact="report.json", artifact_path=report_path,
        prev_anchor_commit=prev_commit,
        prev_ots_proof_sha256=prev_ots,
        extra={"note": "single scoring run report; anchored before "
                       "reviewer refutation begins"})
    record, anchors_commit = anchor_stage(
        HERE, manifest, 7, "stage7: scoring report freeze manifest",
        ["freeze_manifest.json", "report.json"],
        author[0], author[1], scorer_role, session,
        prev_commit, prev_ots,
        extra_record={"verdict_scoring_time": verdict,
                      "gated_bars_pass": gated_pass,
                      "gated_bars_total": len(bars)})
    anchors = load_anchors()
    write_doc(report, anchors)
    print("verdict", verdict, "gated %d/%d" % (gated_pass, len(bars)),
          "failed", gated_fail, flush=True)
    print("families", evaluated["families"], flush=True)
    print("stage7 anchor", record["anchor_commit"],
          "ots", record.get("ots_proof_sha256"),
          "anchors_commit", anchors_commit, flush=True)
    return 0


def write_doc(report, anchors):
    bars = report["bars"]
    lines = []
    lines.append("# EXECUTIVE ANCHOR — UAI Step 5, fresh exam result (protocol v5)")
    lines.append("")
    lines.append("## Short plain card")
    lines.append("")
    lines.append("> Started from the 240/240 ledger, fixed only the "
                 "traced wrong section (independence anchoring, "
                 "protocol v5 A1-A4; bars/semantics unchanged), "
                 "fresh sealed 240 scored from "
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
    lines.append("- Stage anchors (git commit + OpenTimestamps "
                 "proof per stage, bounds below): `%s`."
                 % json.dumps(anchors))
    lines.append("")
    lines.append("## Independence evidence (items in report.json; limits plain)")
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
                 "`examples/executive_anchor/report.json`; sealed "
                 "instances and keys in `examples/executive_anchor/"
                 "sealed.json`; final manifest in "
                 "`examples/executive_anchor/freeze_manifest.json`. "
                 "A reviewer can recompute every gated bar from "
                 "report + sealed instances + keys without reading "
                 "builder or checker code. Stage-7 anchor and "
                 "reviewer refutation follow this report.")
    lines.append("- Prior Step 1-4 bounds stand unrepaired; "
                 "fix1/fix2/fix3 PARTIAL results stand as-is.")
    lines.append("")
    doc_path = os.path.join(UAI, "docs", "EXECUTIVE_ANCHOR.md")
    with open(doc_path, "w") as fh:
        fh.write("\n".join(lines))


if __name__ == "__main__":
    raise SystemExit(main())

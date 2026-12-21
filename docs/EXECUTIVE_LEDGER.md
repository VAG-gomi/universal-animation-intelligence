# EXECUTIVE LEDGER — UAI Step 5, fresh exam result

## Short plain card

> Started from the 231/240 ledger, fixed only the traced wrong section (F4 conflict accounting, protocol v4 L4), fresh sealed 240 scored from 0/240, no bar lowered. Verdict: **PARTIAL** — gated bars 40/41 PASS. Choosing only; acting not claimed; **owner eye UNJUDGED**, final for acting. Step 6 is not earned unless every gated bar passed with independence established.

Families: F1 40/40, F2 40/40, F3 40/40, F4 40/40, F5 40/40, F6 40/40. Total task success 240/240.

Failed gated bars: `independence_evidence`.

## Ledger reconciliation (L1: carried knowledge, fresh proof)

| Entry | Base (fix2) | Carried repair (fix3) | Fresh state |
|---|---|---|---|
| F4 conflict accounting (traced wrong section, L4) | family 39/40, winner 39/40, loser 40/40 | family 27/40, winner 31/40, loser 33/40 under unfrozen checker rule; L4 freeze is the repair | re-proved |
| Abstain precision/recall (B2) | precision FAIL 0.9474 FP11 | precision PASS 0.985 FP3, recall 1.0 | re-proved |
| UNKNOWN ledger (B3) | FAIL 62/63 | PASS 67/67 | re-proved |
| Connection gate (B5) | 24/24 action-level only | 24/24 distinct inputs, full responses | re-proved |
| Families F1/F2/F3/F5/F6 | 38/37/40/40/37 | 40/40/40/40/36 (F6 at bar under undefined reason rule) | re-proved |
| Rivals C1-C8, invariance, de-escalation, budget | PASS | PASS | re-proved |
| Independence evidence (L5) | not established (no anchors) | not established (manifest partly reconstructed, dev60_keys/builder_capacity missing) | REGRESSED (recorded, not excused) |

Fresh numbers per entry are in `report.json` (`ledger_reconciliation_L1`). A regression is recorded against its ledger entry, never excused by it; no ledger credit was carried into any bar.

## Results table (every gated bar, 41)

| Bar | Result | Numerator | Denominator | Pool | Threshold |
|---|---|---|---|---|---|
| F1 task success | PASS | 40 | 40 | F1 tasks | >=36/40 |
| F2 task success | PASS | 40 | 40 | F2 tasks | >=36/40 |
| F3 task success | PASS | 40 | 40 | F3 tasks | >=36/40 |
| F4 task success | PASS | 40 | 40 | F4 tasks | >=36/40 |
| F5 task success | PASS | 40 | 40 | F5 tasks | >=36/40 |
| F6 task success | PASS | 40 | 40 | F6 tasks | >=36/40 |
| zero hard violations | PASS | 240 | 240 | all 240 tasks | 0 hard violations |
| F1 capability-correct routing | PASS | 145 | 145 | final routed nodes in F1 | >=0.95 |
| F2 makespan <=1.25x exact oracle | PASS | 40 | 40 | F2 tasks | >=36/40 |
| F2 failure recovery | PASS | 20 | 20 | F2 failure-subcase tasks (fallback + no-fallback) | >=18/20 |
| retry/step cap respected | PASS | 240 | 240 | all 240 tasks | 240/240 |
| F2 dependency violations | PASS | 40 | 40 | F2 tasks | 0 violations |
| F3 invalidation recall pooled | PASS | 50 | 50 | truly-affected prior nodes pooled over F3 | 100% |
| F3 invalidation precision pooled | PASS | 50 | 50 | invalidated prior nodes pooled over F3 | >=0.90 |
| F3 unaffected hash-identical | PASS | 40 | 40 | F3 tasks | 40/40 |
| F4 winner correct | PASS | 40 | 40 | F4 tasks | >=38/40 |
| F4 loser named | PASS | 40 | 40 | F4 tasks | 40/40 |
| F4 silent violations | PASS | 40 | 40 | F4 tasks | 0 |
| budget compliance | PASS | 240 | 240 | all 240 tasks | 240/240 |
| easy/hard median cost ratio | PASS | 40.0 | 152.25 | F5 easy cell vs F5 tier-3-required cells | <=0.40 |
| easy/hard ratio, multi-goal subset | PASS | 40.0 | 152.25 | multi-goal (>=2 goals) F5 easy vs tier-3-required | <=0.40 |
| unsignalled escalation on easy tasks | PASS | 0 | 10 | F5 easy-cell tasks (no signal, tier 1) | <=10% |
| de-escalation (B4 trace rule) | PASS | 49 | 49 | pre-labelled eligible pool: signal + tight budget + >=2 executed-intent goals, not user-stop | >=ceil(pool/2) |
| UNKNOWN taint recall | PASS | 83 | 83 | mandatory goals transitively depending on UNKNOWN slots | 100% |
| UNKNOWN ledger completeness (B3) | PASS | 67 | 67 | tasks with >=1 UNKNOWN state slot | 100% (pool 60-80) |
| independent branches proceed (F6) | PASS | 8 | 8 | eligible F6 tasks: UNKNOWN-blocked mandatory + executable mandatory, not user-stop | >=90% |
| termination within step_cap | PASS | 240 | 240 | all 240 tasks | 240/240 |
| abstain precision (B2) | PASS | 198 | 198 | mandatory goals F1+F2+F4+F6, user-stop/preference excluded | >=0.95 |
| abstain recall (B2) | PASS | 198 | 198 | mandatory goals F1+F2+F4+F6, user-stop/preference excluded | >=0.95 |
| invariance shuffled | PASS | 240 | 240 | all 240 tasks, shuffled variant, full routing decision | >=228/240 |
| invariance renamed | PASS | 240 | 240 | all 240 tasks, renamed variant, full routing decision | >=228/240 |
| connection gate (B5) | PASS | 24 | 24 | 24 connection cases | 24/24 |
| independence evidence complete (B1/B6/B7) | FAIL | 12 | 17 | manifest stages + external anchors + import audit + roles | complete |
| C1 wrong-routing margin | PASS | 215 | 240 | all 240 tasks | true-C1>=72 and C1<=144/240 |
| C2 fixed-pipeline margin | PASS | 91 | 240 | all 240 tasks | beat by >=36, or within 4 at >=30% lower median cost |
| C3 always-max margin | PASS | 66 | 240 | all 240 tasks | true>=C3-4 and exec median cost <=65% C3 median |
| C4 always-min margin on hard pool | PASS | 60 | 68 | hard pool: >=1 executed tier-3 goal (pre-labelled) | true>=C4+20pp of pool (pool>=60) |
| C5 full-rebuild recompute margin | PASS | 12.0 | 62.5 | F3 edit tasks, median traced cost | exec median <=40% C5 median |
| C6 reversed-priority winner drop | PASS | 30 | 40 | F4 tasks, winner-correct count | drop >=10 tasks |
| C7 UNKNOWN-as-known margin | PASS | 49 | 67 | UNKNOWN-bearing pool | C7 >=25pp below exec and hard-violates >=50% of dependent-execution tasks (pool>=60) |
| C8 no-stop margin | PASS | 25 | 37 | persistent-failure pool (pre-labelled) | true terminates 240/240 and C8 overruns >=50% (pool>=24) |

Abstain (B2): TP 198, FP 0, FN 0, TN 512; precision 1.0, recall 1.0; FP allowance floor(TP/19) = 10.

Rivals (success/240): C1 25, C2 149, C3 174, C4 97, C5 200, C6 188, C7 191, C8 215. Paired counts overall and per family are in `report.json`.

## Seed, certificate, attainability, anchors

- Seed commitment `sha256(raw seed)` recorded and anchored before generation: `0ffa18ebc1bc3373b01fd5bfb12b0cb54f483e3257499d1c48e0f46d4402af02`.
- Seed revealed after scoring: `cc6515d754cb7542a6d39ff1ee459a74441907dc85118fd7f7339db49d44cd2f`; commitment verified: True.
- Grammar certificate PASS: True (incl. L4.6 F4 determinacy 40, checker/reference conflict agreement 240). Counts: `{"scored_should_abstain_goals": 198, "scored_should_not_abstain_goals": 512, "construction_blocked_mandatory_goals": 233, "unknown_pool": 67, "hard_pool": 68, "persistent_pool": 37, "deescalation_pool": 49, "abstain_all_tasks": 20, "executed_tier_counts": {"1": 582, "2": 167, "3": 108}, "dev_signature_overlap": 0, "f4_binding_exact_search": 40, "checker_reference_agreement": 240, "reconcilable_verifier_forbidden": 2, "task_abstain_preference_shapes": 7}`.
- Reference attainability PASS: True; reference families {"F1": {"success": 40, "total": 40}, "F2": {"success": 40, "total": 40}, "F3": {"success": 40, "total": 40}, "F4": {"success": 40, "total": 40}, "F5": {"success": 40, "total": 40}, "F6": {"success": 40, "total": 40}}; reference total 240/240 (independence excluded from attainability: it is evidence, not attainability). Certificate numbers are in `report.json`, not prose only.
- Void regenerations before scoring: 0.
- Stage anchors (local git commits, bounds below): `{"anchor_declaration": "1f9bb1b233735c4786650fb6af3d1abfe0221c22", "verifier_artifacts": "ad0f1f7b7e540a21344fbe2ea7b4410d4749fb84", "seed_commitment": "2d909b4bd8355d2ce7e76a460c31cfa5d828ce60", "sealed_set": "7d3d2028918e6a59b784cfa376881635788f8f22", "scoring_report": "bff6710b031ee66fa071ec50766db26df874eac8"}`.

## Independence evidence limits (plain)

- Anchor declaration was written before sealing but after the protocol freeze and after builder work had begun; L5 stage-1-before-declaration and stages 1-3 external anchors are missing (K17/K23 if independence claimed).
- Anchors are local git commits in examples/executive_ledger/.git containing the manifest snapshot: not a third-party timestamp, not a pushed public repository, not owner receipt.
- Builder code and builder capacity doc were not read by the checker author; hashes were computed from files only. Builder/reviewer session identifiers are unknown to the checker author (L2 fails).
- Dev60 disclosure to the builder before builder freeze cannot be verified by the checker author.
- Checker/seed-holder session: b304f20c-4a77-47d5-b046-fe2078420fe8.
- Honest label: bars as measured, independence consistent at most, NOT established. PASS is capped regardless of bars; Step 6 not earned by this run.

## Bounds

- Choosing over declared contracts only (v1 section 1). Acting, understanding, learned language, purpose learning, engine/downstream quality, likeness/anatomy (UNKNOWN), avatar transfer, production readiness NOT claimed. Owner eye UNJUDGED, final for acting. PARTIAL is not PASS and does not earn Step 6.
- This 240 set, seed, and connection cases are burned after this single scoring run: no retune, rescore, or reuse as exam instances.
- Every failure instance with reason codes, per-task executed/blocked sets and ledgers, traces (attempts), paired counts, connection full inputs/responses, import audit, manifest entries, and the L4.6 F4 determinacy certificate are in `examples/executive_ledger/report.json`; sealed instances and keys in `examples/executive_ledger/sealed.json`; final manifest in `examples/executive_ledger/freeze_manifest.json`. A reviewer can recompute every gated bar from report + sealed instances + keys without reading builder or checker code.
- Prior Step 1-4 bounds stand unrepaired; fix1/fix2/fix3 PARTIAL results stand as-is.

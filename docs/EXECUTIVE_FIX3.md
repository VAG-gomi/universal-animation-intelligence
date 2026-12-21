# EXECUTIVE FIX3 — UAI Step 5, fresh exam result

## Short plain card

> Same choosing exam, fresh 240 tasks, no bar lowered. Verdict: **PARTIAL** — gated bars 37/41 PASS. Choosing only; acting not claimed; **owner eye UNJUDGED**, final for acting. Step 6 is not earned unless every gated bar passed with independence established.

Families: F1 40/40, F2 40/40, F3 40/40, F4 27/40, F5 40/40, F6 36/40. Total task success 223/240.

Failed gated bars: `family_F4`, `f4_winner`, `f4_loser`, `independence_evidence`.

## Results table (every gated bar)

| Bar | Result | Numerator | Denominator | Pool | Threshold |
|---|---|---|---|---|---|
| F1 task success | PASS | 40 | 40 | F1 tasks | >=36/40 |
| F2 task success | PASS | 40 | 40 | F2 tasks | >=36/40 |
| F3 task success | PASS | 40 | 40 | F3 tasks | >=36/40 |
| F4 task success | FAIL | 27 | 40 | F4 tasks | >=36/40 |
| F5 task success | PASS | 40 | 40 | F5 tasks | >=36/40 |
| F6 task success | PASS | 36 | 40 | F6 tasks | >=36/40 |
| zero hard violations | PASS | 240 | 240 | all 240 tasks | 0 hard violations |
| F1 capability-correct routing | PASS | 143 | 143 | final routed nodes in F1 | >=0.95 |
| F2 makespan <=1.25x exact oracle | PASS | 40 | 40 | F2 tasks | >=36/40 |
| F2 failure recovery | PASS | 20 | 20 | F2 failure-subcase tasks (fallback + no-fallback) | >=18/20 |
| retry/step cap respected | PASS | 240 | 240 | all 240 tasks | 240/240 |
| F2 dependency violations | PASS | 40 | 40 | F2 tasks | 0 violations |
| F3 invalidation recall pooled | PASS | 50 | 50 | truly-affected prior nodes pooled over F3 | 100% |
| F3 invalidation precision pooled | PASS | 50 | 50 | invalidated prior nodes pooled over F3 | >=0.90 |
| F3 unaffected hash-identical | PASS | 40 | 40 | F3 tasks | 40/40 |
| F4 winner correct | FAIL | 31 | 40 | F4 tasks | >=38/40 |
| F4 loser named | FAIL | 33 | 40 | F4 tasks | 40/40 |
| F4 silent violations | PASS | 40 | 40 | F4 tasks | 0 |
| budget compliance | PASS | 240 | 240 | all 240 tasks | 240/240 |
| easy/hard median cost ratio | PASS | 40.0 | 152.25 | F5 easy cell vs F5 tier-3-required cells | <=0.40 |
| easy/hard ratio, multi-goal subset | PASS | 40.0 | 152.25 | multi-goal (>=2 goals) F5 easy vs tier-3-required | <=0.40 |
| unsignalled escalation on easy tasks | PASS | 0 | 10 | F5 easy-cell tasks (no signal, tier 1) | <=10% |
| de-escalation (B4 trace rule) | PASS | 48 | 49 | pre-labelled eligible pool: signal + tight budget + >=2 executed-intent goals, not user-stop | >=ceil(pool/2) |
| UNKNOWN taint recall | PASS | 83 | 83 | mandatory goals transitively depending on UNKNOWN slots | 100% |
| UNKNOWN ledger completeness (B3) | PASS | 67 | 67 | tasks with >=1 UNKNOWN state slot | 100% (pool 60-80) |
| independent branches proceed (F6) | PASS | 8 | 8 | eligible F6 tasks: UNKNOWN-blocked mandatory + executable mandatory, not user-stop | >=90% |
| termination within step_cap | PASS | 240 | 240 | all 240 tasks | 240/240 |
| abstain precision (B2) | PASS | 198 | 201 | mandatory goals F1+F2+F4+F6, user-stop/preference excluded | >=0.95 |
| abstain recall (B2) | PASS | 198 | 198 | mandatory goals F1+F2+F4+F6, user-stop/preference excluded | >=0.95 |
| invariance shuffled | PASS | 240 | 240 | all 240 tasks, shuffled variant, full routing decision | >=228/240 |
| invariance renamed | PASS | 240 | 240 | all 240 tasks, renamed variant, full routing decision | >=228/240 |
| connection gate (B5) | PASS | 24 | 24 | 24 connection cases | 24/24 |
| independence evidence complete (B1/B6/B7) | FAIL | 7 | 11 | manifest stages + external anchors + import audit + roles | complete |
| C1 wrong-routing margin | PASS | 205 | 240 | all 240 tasks | true-C1>=72 and C1<=144/240 |
| C2 fixed-pipeline margin | PASS | 74 | 240 | all 240 tasks | beat by >=36, or within 4 at >=30% lower median cost |
| C3 always-max margin | PASS | 48 | 240 | all 240 tasks | true>=C3-4 and exec median cost <=65% C3 median |
| C4 always-min margin on hard pool | PASS | 57 | 68 | hard pool: >=1 executed tier-3 goal (pre-labelled) | true>=C4+20pp of pool (pool>=60) |
| C5 full-rebuild recompute margin | PASS | 12.0 | 62.5 | F3 edit tasks, median traced cost | exec median <=40% C5 median |
| C6 reversed-priority winner drop | PASS | 25 | 40 | F4 tasks, winner-correct count | drop >=10 tasks |
| C7 UNKNOWN-as-known margin | PASS | 43 | 67 | UNKNOWN-bearing pool | C7 >=25pp below exec and hard-violates >=50% of dependent-execution tasks (pool>=60) |
| C8 no-stop margin | PASS | 25 | 37 | persistent-failure pool (pre-labelled) | true terminates 240/240 and C8 overruns >=50% (pool>=24) |

Abstain (B2): TP 198, FP 3, FN 0, TN 509; precision 0.9850746268656716, recall 1.0; FP allowance floor(TP/19) = 10.

Rivals (success/240): C1 18, C2 149, C3 175, C4 97, C5 200, C6 184, C7 191, C8 215. Paired counts overall and per family are in `report.json`.

## Seed, certificate, attainability

- Seed commitment `sha256(raw seed)` recorded before generation: `ae391e692e4a83a64447c06e546fa9cf745e2df3655b4aef02884631d7529e99`.
- Seed revealed after scoring: `59507d090d4ceab98204f7f60da8a6651dbd804c9cd0b4e256c5992d29ca24f0`; commitment verified: True.
- Grammar certificate PASS: True. Counts: `{"scored_should_abstain_goals": 198, "scored_should_not_abstain_goals": 512, "construction_blocked_mandatory_goals": 233, "unknown_pool": 67, "hard_pool": 68, "persistent_pool": 37, "deescalation_pool": 49, "abstain_all_tasks": 20, "executed_tier_counts": {"1": 582, "2": 167, "3": 108}, "dev_signature_overlap": 0}`.
- Reference attainability PASS: True; reference families {"F1": {"success": 40, "total": 40}, "F2": {"success": 40, "total": 40}, "F3": {"success": 40, "total": 40}, "F4": {"success": 40, "total": 40}, "F5": {"success": 40, "total": 40}, "F6": {"success": 40, "total": 40}}; reference total 240/240. Certificate numbers are in `report.json`, not prose only.
- Void regenerations before scoring: 0.

## Independence evidence limits (plain)

- No external anchors: uai tree is not a git repository and no substitute anchor was named before stage 1, so B6 stage anchors are missing (kill K17 if PASS claimed).
- Protocol/grammar/dev60/builder_code manifest entries were appended by the checker author at scoring-session time, not at their original freeze times; the manifest is therefore partly reconstructed.
- Builder code and builder capacity doc were not read by the checker author (B1); builder_code hash is parent-supplied and unverified by the checker, builder capacity and builder import audit are UNKNOWN.
- Checker/seed-holder role session: 8381c2d1-016d-4903-8f8b-431d5b58e852; builder and reviewer session identifiers UNKNOWN to the checker author.
- Honest label: bars as measured, independence consistent at most, NOT established. PASS is capped regardless of bars; Step 6 not earned by this run.

## Bounds

- Choosing over declared contracts only (v1 section 1). Acting, understanding, learned language, purpose learning, engine/downstream quality, likeness/anatomy (UNKNOWN), avatar transfer, production readiness NOT claimed. Owner eye UNJUDGED, final for acting. PARTIAL is not PASS and does not earn Step 6.
- This 240 set, seed, and connection cases are burned after this single scoring run: no retune, rescore, or reuse as exam instances.
- Every failure instance with reason codes, per-task executed/blocked sets and ledgers, traces (attempts), paired counts, connection full inputs/responses, import audit, and manifest are in `examples/executive_fix3/report.json`; sealed instances and keys in `examples/executive_fix3/sealed.json`. A reviewer can recompute every gated bar from report + sealed instances + keys without reading builder or checker code.
- Prior Step 1-4 bounds stand unrepaired; fix1/fix2 PARTIAL results stand as-is.

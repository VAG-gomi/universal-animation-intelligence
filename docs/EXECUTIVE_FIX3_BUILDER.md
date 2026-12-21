# EXECUTIVE FIX3 BUILDER — DRAFT (UNVERIFIED, self-checked only)

Status: builder work complete against protocol v3; independent
reviewer/verifier ruling pending. No sealed exam was created,
scored, or seeded by the builder. Step 6 is not earned by this
document. Choosing only; acting not claimed; **owner eye
UNJUDGED**, final for acting.

## Short plain card

> Fix2 refused executable work 11 times where 10 were allowed,
> and one UNKNOWN ledger entry was wrong. Fix3 changes only
> recovery and bookkeeping: after every engine fails once, each
> failed pair gets one bounded second try (verifier too); tier
> drops before any budget refusal; later goals keep a reserved
> attempt and reserved money; and one UNKNOWN map now drives
> both who is blocked and what the ledger says, exactly in the
> protocol's words. Blocking truth did not loosen: packet,
> UNKNOWN, hard-law and forbidden goals still never run.

What the owner must decide: nothing to start the freeze. The
seed is drawn later, after the freezes, by the scorer/checker
side — plain reason: the seed fixes which fresh 240 tasks are
drawn, and drawing it after the freezes means the draw cannot
be chosen to suit the method. No seed is luckier than another.

## Inputs read / not read

- Read fully: `docs/EXECUTIVE_FIX3_PROTOCOL.md` sha256
  `6e4f2c4b706bcff9f6f19326f9fa71bd27cbc7f23a7c9b251eae1e6e644dc047`
  (matches the frozen hash in the task),
  `docs/team_handoffs/RESEARCHER_EXECUTIVE_FIX3.md`, fix2 builder
  doc, skills `connection_blueprint_before_building`,
  `stress_test_task_card_before_confirmation`, `modder-v4`
  (governs), `modder-v5` (crucible shadow only, not default),
  `local_verification_status_labels`, and the builder code
  `src/uai/newborn/executive_json.py`.
- Not read: any generator/checker/rival/harness/connection-gate/
  manifest/run/selftest code, dev keys, sealed set, or seed.
  Dev60 was run only through the disclosed dev entry
  (`run.py score-dev`, printed counts/fail lines only), as in
  fix2. Burned sets were not retuned or rescored as exam
  evidence; solar-panel translation not used (parked).

## Connection blueprint (judge named first)

Unchanged from fix2/protocol: purpose packet (owner-confirmed,
hash-bound; Unknown → abstain) → representation Record
(read-only, visual slot unread) → world observe/consistency
(`predict` quarantined) → EXECUTIVE chooses → Plan | PARTIAL |
ABSTAIN | STOP + ledger. The JSON solver is the scored surface;
the connection adapter wires disclosed B5 fields into the real
newborn components (`contracts.PurposePacket/Unknown/Ledger/
Chunk`, `core.choose_chunk`, `core.SAFE_WARP_PX`,
`representation.Record`, `world.consistency`, `world.observe`,
`executive.newborn_route`) — none of those files was modified,
and the adapter itself was not changed in fix3 (B5 table =
fix2 A1 table; regression-tested below). Named judges: stub
outcomes judge tier adequacy/engine failure during the run; the
independent checker/oracle judges plan validity at scoring;
owner eye judges acting and is not spent here. Fixture bound
stands: connection cases carry no chunk/packet/record material,
so the adapter builds minimal in-memory fixtures from the
disclosed fields; that proves adapter behaviour, not motion
quality. `executive.py` generic surface unchanged (hash below);
it is not the scored JSON path.

## Changes (general rules only, one file)

`src/uai/newborn/executive_json.py` only. No rule is keyed to a
task, family, sub-case, goal/engine/constraint/slot ID, or
presentation order.

1. **Bounded second attempt on ENGINE_FAIL** (researcher 1).
   First pass: every capable candidate once, canonical order.
   Second pass: ENGINE_FAIL pairs only, canonical order, at
   most 2 ENGINE_FAIL outcomes per (engine, goal) pair and no
   attempt after the second; CAPABILITY_MISMATCH pairs never
   retried; all within `retry_cap`/`step_cap`/budget reserve.
   UNDERTIERED escalation attempts are not failures (a sole
   candidate still escalates tier 1→2→3; see dev regression
   note). Same rule for verifier pairs, plus verifier
   UNDERTIERED reroutes to the next candidate instead of
   abandoning the goal, and a goal withdrawn by an earlier
   verifier failure is never verifier-attempted. One retry-cap
   slot is held for a pending verifier so main-goal retries
   cannot spend it.
2. **Degrade before budget-block, reserve recomputed**
   (researcher 2). Cost reserve is recomputed from current
   outcomes before every attempt and never held for goals dead
   by transitive dependency on a blocked goal, nor for resolved
   verifiers; pending-verifier reserve includes executed
   preference goals. On a budget-guard trip: degrade tier
   toward the proven floor (UNDERTIERED at tier t proves need
   > t; a signal-raised tier is unproven and degrades first,
   traced as `budget_degrade`, never claimed as
   de-escalation), then try a cheaper remaining candidate at
   the attempted tier, then — only then — block for budget.
3. **Attempt reserve** (researcher 3). Retries/probes and
   optional-goal attempts must leave ≥1 attempt for each
   remaining required goal and pending verifier within
   `step_cap`. A goal stopped by cap/reserve before any failure
   is reasoned `unschedulable`, never mislabelled `budget`.
4. **Single taint graph, B3 ledger exact** (researcher 4).
   One computation (`_taint_graph`) drives base-blocked
   reasons, blocked/dropped reasons, and `unknown_slots`:
   exactly one entry per declared UNKNOWN slot and no others
   (duplicate declarations collapse to the first; a
   referenced-but-undeclared slot gets no entry, per B3 pool
   definition), `provenance` echoed verbatim,
   `blocked_goal_ids` = transitive dependency closure over
   mandatory **and** preference goals, `[]` for an irrelevant
   UNKNOWN, `unknown_slots: []` when none. Canonical ledger
   field names only. `blocked_goals` = every mandatory goal not
   executed, `dropped_goals` = every preference goal not
   executed, each exactly once, derived in `finish` from the
   final node set so no path can omit one (incl. required
   preference goals and STOP, which names every goal
   `user_stop`). Reasons come only from the B3 closed list:
   `packet_absent`/`packet_invalid` split,
   `missing_capability` vs `forbidden_only` distinguished,
   transitive UNKNOWN dependents reasoned `unknown_slot` from
   the same graph, verifier-failure dependents
   `dependency_blocked`, equal conflict `conflict_equal`,
   hard law `conflict_hard_law`, engine exhaustion
   `engine_failure_no_fallback`.
5. **No status gaming** (researcher 6). PLAN/PARTIAL/ABSTAIN/
   STOP derivation, priority order, hard law, taint execution,
   equal-conflict and all-or-nothing semantics, signal +
   temporal de-escalation trace, F3 affected closure and
   hash-identical reuse: unchanged. Improvement arrives only
   as more mandatory goals genuinely executed.

Not implemented, stated plainly: researcher direction 5
(assignment-aware feasibility). It was outside the fix3 task's
implement list; the synthetic shape that exposes it is kept in
the test suite as an `expectedFailure` bound (cheapest-
assignment feasibility can drop a constraint an alternative
engine assignment would keep), not hidden and not claimed.

## Capacity disclosure (protocol B6)

- **Hand-written rules:** 35 named rules — fix2's 31, with
  sole-engine retry replaced by bounded second pass (main +
  verifier counted as one rule), transitive taint replaced by
  single taint graph, and 4 added: degrade-before-budget-block
  with proven floor, cheaper-candidate-at-tier, attempt
  reserve, B3 ledger completeness/closed reasons. No lookup
  keyed to task features; tie-breaks canonical predicate
  content, then ID only for exact duplicates; engine class
  then ID for equal-price candidates.
- **Table entries:** priority classes 5, forbidden classes 4,
  B3 ledger reasons 12, connection dispatch 14 kinds. No other
  tables.
- **Search caps (disclosed, unchanged):** constraint subsets
  exhaustive ≤12 constraints, greedy by priority beyond;
  schedule orders exhaustive ≤8 main nodes, single canonical
  topo order beyond. Recovery caps: ≤2 ENGINE_FAIL outcomes
  per pair, ≤`retry_cap` attempts per goal incl. verifier,
  ≤`step_cap` total, budget guard on full PASS price +
  recomputed reserve before every attempt.
- **Registry assumptions:** as fix2 (capability-labelled
  engines, visible class/forbidden flags, tier prices,
  capacity ≥1, verifier = measure-capable tier-1 duration-2
  node, node hash = sha256 canonical JSON, reused F3 nodes
  byte-identical). Feasibility duration assumption stands:
  cheapest candidate's tier-1 duration.
- **Imports:** stdlib `sys, json, itertools, hashlib`; newborn
  `contracts`, `core`, `executive.newborn_route`,
  `representation`, `world` (listed above); `numpy` only
  inside connection fixture builders. No verifier-side
  imports, no network, no file I/O. Files the entrypoint can
  load: `executive_json.py` plus those newborn modules
  (unchanged); the new test file is not loaded at runtime.

## Dev results (self-checked; not exam evidence)

- **Synthetic matrix** `tests/test_executive_fix3.py` (new,
  researcher §6 shapes, expected outcomes stated in the file):
  33 tests — transient-every-candidate second pass, persistent
  failure PARTIAL with independent branch, sole transient,
  mismatch never retried, retry/step caps, attempt reserve
  (step_cap 4 shape: retries cannot starve two later goals),
  cost reserve/probe bound, degrade-before-budget-block,
  cheaper candidate at proven tier, truthful budget reason,
  de-escalation trace 2→1 and easy tier-1, sole-candidate
  tier-3 escalation, verifier transient/persistent/undertiered,
  all-or-nothing + all-blocked ABSTAIN, equal conflict winner
  null, recall guards (packet absent/invalid, UNKNOWN, hard
  law, forbidden-only, missing capability never execute),
  user_stop, required-preference ledgering, optional never
  starves verifier (cost and step), full UNKNOWN ledger matrix
  (B3 worked example, packet+UNKNOWN overlap, two slots one
  goal, UNKNOWN→preference→mandatory, preference-only,
  undeclared/duplicate/zero, blocks-all), shuffle+rename
  invariance, F3 hash-identical reuse, B5 connection 14 kinds
  + visual-swap route identity. Result: **32 pass, 1
  expectedFailure** (assignment-aware feasibility bound above).
  Every shape also asserts B3 ledger shape (canonical fields,
  blocked/dropped completeness, closed reasons, one entry per
  UNKNOWN slot, verbatim provenance).
- **Existing tests:** `tests/test_executive.py` 10/10 pass
  (unchanged generic surface). Combined run: 43 tests, OK
  (1 expected failure).
- **Dev60 (fix2 dev set, burned for exam use; disclosed entry,
  counts only):** baseline before edits 60/60; after fix3
  **58/60** (F1 9/10, F2 9/10, F3–F6 10/10), both misses
  `ledger_blocked_mismatch` only — no executed-set or status
  miss. This is the expected consequence of scoring B3
  semantics with the fix2 checker: reasons were renamed to the
  B3 closed list (e.g. `engine_fail_no_fallback` →
  `engine_failure_no_fallback`, `no_capable_engine` →
  `missing_capability`, transitive dependents →
  `unknown_slot`). Verified builder-side by diffing fix2 vs
  fix3 code on dev60 tasks under identical simulated outcomes
  (labelled simulation, not checker scoring): PASS-all —
  status/executed identical 60/60, blocked-set differences
  only the 2 user_stop tasks now naming goals `user_stop`;
  fail-first-attempt — new code executes strictly more on one
  task (3 vs 1 mandatory), same count different goal on one;
  undertiered-first — 2 tasks ABSTAIN→PARTIAL. An intermediate
  build scored 53/60 because the pair cap wrongly counted
  UNDERTIERED escalations; that defect was found by this dev
  run, fixed (cap counts ENGINE_FAIL outcomes), and is covered
  by a regression test. The 58/60 is reported as-is, not
  rounded up: under protocol v3 semantics the two ledger
  misses are the intended renames, and only the fresh sealed
  run under B3 can decide.
- **Invariance simulation on dev60** (shuffled and renamed
  variants, simulated fail-first outcomes): 0/60 decision
  mismatches each (status + executed + blocked + UNKNOWN
  closure). Simulation only, not checker scoring.
- **Connection regression:** 14/14 B5 kinds return required
  action + fields with exact JSON types in the synthetic
  suite; visual-swap pair routes identical. Adapter code
  unchanged from fix2.

## Three-ways check (modder v4; v5 crucible shadow)

- Meta-cognition: assumption "second attempts are free" is
  false — probes spend budget/step_cap; checks are the reserve
  shapes and bounded probe spend above. Assumption "pair cap =
  total attempts" was refuted by dev60 (53/60) and corrected.
- Paradoxical-cognitive: abstain over invention vs independent
  branches proceed — held by per-goal bounded recovery +
  taint closure ledger; recall guards prove blocking did not
  loosen while precision-side recovery widened.
- Asymmetry: checker knows transient vs persistent; executive
  sees one indistinguishable failure — stored outcome history
  per pair now includes the second attempt the protocol always
  allowed; discarded: any guess at required tier before an
  outcome (proven floor only from UNDERTIERED).
- Crucible shadow (v5, never overriding v4): driving belief
  "near-pass, small patch" counter-argued by the recurring
  abstain-precision pattern; conversion counted only where
  behaviour delta is shown on dev shapes (second-pass execution,
  ABSTAIN→PARTIAL simulations); assignment-aware feasibility
  produced no delta and is counted as a bound, not progress.

## Changed files and hashes

- `src/uai/newborn/executive_json.py` — modified, 1691 lines,
  sha256 `ddd3ec1e97c5ad0c4d83cb9c735eb3dfbf26e990a51f5f17924f314b04e53265`
  (fix2 baseline sha256
  `a8fa3ea82f1129e4d7ce68a53e8295b43c43698605bbee07dcec2db746d12bb7`,
  preserved outside the repo for rollback).
- `tests/test_executive_fix3.py` — new, 628 lines, sha256
  `3982d0f4f3691a71bbc5f9b01c63fb5089279ccc11318c5dc9d0ce4c7163aba9`.
- `docs/EXECUTIVE_FIX3_BUILDER.md` — this file (new; hash is
  the freeze manifest's to compute at append time).
- Unchanged, verified by hash: `src/uai/newborn/executive.py`
  sha256 `45eae6db94c93801414935ff0a54337eff7da584ebb42ffccfb1a0d731a34aad`;
  protocol sha256 above. No other file changed.

## Bounds and next step

Bounded claims only: choosing over declared contracts;
acting/likeness/anatomy UNKNOWN; owner eye UNJUDGED; Step 6
not earned. Known residual risks: assignment-aware feasibility
bound above; alone-infeasible constraint winner `null` (fix2
bound stands); all-or-nothing sibling goals reasoned
`dependency_blocked` and cycle/undertiered-at-cap goals
`unschedulable` are the builder's reading of the B3 closed
list where several reasons could apply (B3: any applicable
reason passes; the checker computes the applicable set).
Next step is the orchestrator/verifier freeze sequence
(protocol B6/B7): builder_code + builder_capacity manifest
entries with stage anchor, then verifier artifacts, then seed
drawn by the scorer/checker side. No builder change after
freeze except by abandoning the attempt.

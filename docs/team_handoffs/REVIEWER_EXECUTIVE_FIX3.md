# REVIEWER — Executive fix3 (Step 5), independent refutation

## Short plain card

> Verdict: **PARTIAL kept, Step 6 not earned, owner eye UNJUDGED.**
> The headline arithmetic recomputes: 223/240, gated 37/41, the two
> fix2 failures are repaired on this set (abstain precision
> 198/201, UNKNOWN ledger 67/67). But refutation found the F4/F6
> failures are mostly not clean builder failures: 7 F4 tasks were
> failed for keeping two constraints the builder observably
> satisfied together, under a conflict rule the protocol/grammar
> never stated; all 4 F6 failures (and 3 more F4) are a
> preference-drop reason the protocol never defined for that
> shape. Independence is still not established (no anchors,
> reconstructed manifest). Choosing only; acting not claimed.
> This set is burned: no retune, no rescore, no upgraded verdict.

## What was recomputed (OBSERVED, from report.json + sealed.json)

- Families F1 40, F2 40, F3 40, F4 27, F5 40, F6 36 = 223/240;
  zero hard-violation tasks. Matches report.
- Abstain B2 recomputed goal-by-goal: TP 198, FP 3, FN 0, TN 509;
  precision 0.9851 ≥ 0.95 (allowance 10), recall 1.0. Pool bounds
  198 ∈ [150,250], should-not 512 ≥ 400. (Excluded-count split
  differs by ordering only: preference 29 + user-stop 21 vs
  reported 30 + 20; total excluded identical.)
- UNKNOWN ledger B3 recomputed from sealed inputs (transitive
  slot closure, provenance echo, exactly-one-entry): pool 67,
  complete 67, and no bad `unknown_slots` in all 240. Taint:
  83 tainted mandatory goals, 0 executed.
- De-escalation B4 trace rule recomputed: 48/49 eligible
  (required 25). Budget overruns 0, attempts over step_cap 0.
- Connection B5: 24 cases, 24 distinct input hashes, full
  response objects recorded, required fields present with exact
  types (visual-swap route identical across pair, scope/hash
  echoes exact, `widened_once:true`/`tolerance_relaxed:false`,
  practise/hello/ledger fields exact). Fix2's action-only and
  20-distinct downgrades are repaired.
- Rivals: paired counts internally consistent (both+true-only
  = 223 and both+rival-only = rival success for C1–C8, overall
  sums 240). Margins recompute: C1 205 ≥ 72 and C1 18 ≤ 144;
  C2 +74 ≥ 36; C3 cost ratio 0.45 ≤ 0.65; C4 pool 68, 65 vs 8;
  C5 ratio 0.192 ≤ 0.40; C6 winner drop 31→6 = 25 ≥ 10;
  C7 pool 67, 61 vs 18, hard-violates 40/40 dependent tasks;
  C8 pool 37, overruns 25/37 ≥ 50%, true terminates 240/240.
- Gated counting B8: exactly 41 bars, 37 PASS / 4 FAIL
  (`family_F4`, `f4_winner`, `f4_loser`, `independence_evidence`),
  every bar carries non-empty detail, non-gated items
  (task-level abstain, makespan ratios, ledger-schema 223/240,
  wall-clock) listed separately and not counted. Fix2's
  counting downgrade is repaired.
- Seed: `sha256(bytes.fromhex(revealed))` = commitment
  `ae391e69…` verified; 32-byte seed, void regenerations 0.
  Commitment-before-generation rests on the manifest/commitment
  timestamps (see independence below), not on an anchor.

## Refutation 1 — F4 kept/conflicts: undisclosed checker semantics

All 7 `ledger_kept_wrong` + `ledger_conflicts_wrong` failures
(the whole `f4_loser` deficit and 7 of 9 `f4_winner` misses)
are one shape: `verifier_required` (higher priority) paired with
`engine_class_forbidden: measurer` (adjacent lower priority).
The builder kept both, executed every oracle mandatory goal with
correct status, and ran the verifier on a `measurer_alt` engine
(PASS in trace) — both predicates observably satisfied: a
verifier node exists, and no final node uses class `measurer`.
Grammar defines the verifier as "attempted on a measure-capable
non-forbidden engine" and conflict resolution as "keep the
highest-priority **satisfiable** subset"; nothing states
verifier-vs-forbidden-measurer is irreconcilable. The checker
(`base_router.predicates_conflict`) hard-codes that pair as a
conflict, so the oracle drops the forbidden constraint and names
it loser. That is semantics scored but never frozen (protocol
B1/K9; B4 winner-correct requires kept set correct — correct
under which disclosed rule is the gap). Downgrade: `family_F4`,
`f4_winner`, `f4_loser` failures are **not established as builder
failures**; they measure a checker/protocol disagreement. The
reference attainability certificate cannot repair this: the
reference shares the same `resolve_conflicts`, so its 240/240
proves the exam is passable by an implementation that shares
the checker's unstated rule, not that the rule was disclosed.
No rescore of the burned set is performed or implied.

Genuine F4 builder failures remain: 2 `equal_irreconcilable`
tasks ABSTAIN where PARTIAL was correct (the 3 abstain FPs;
whole-task-abstain pattern from fix2, reduced but not gone),
and blocked-reason over-attribution (`conflict_equal` named for
dependents/other-cause goals in 4 tasks, where B3 allows only an
applicable reason).

## Refutation 2 — preference-drop ledger reason: protocol gap, both sides invent

All 4 F6 failures and 3 F4 failures are solely
`ledger_dropped_reason_wrong`: an executable preference goal
(no deps, cheapest cost 10) dropped because the whole task
ABSTAINed (all mandatory blocked). Builder named
`dependency_blocked`/`conflict_equal` (false: no dependency, no
conflict on that goal). Checker allows only `budget` for an
executable preference goal (false in 6 of 7: budget 35–50 >
cheapest 10; true only in the budget-5 task). B3 freezes the
reason list and "any applicable reason passes" but never defines
the applicable reason for a preference goal dropped by
whole-task abstain — the exact shape researcher §7.2 flagged
and protocol v3 left unresolved. Downgrade: F6 36/40 is at-bar
only under an undefined reason rule; these 7 task failures are
**protocol-gap failures, not established builder failures**
(and the builder's labels are also untruthful — neither side's
reason is defensible as written). K20 is not triggered because
no PASS was claimed; the honest label is PARTIAL with this
bound attached.

## Independence: not established (downgrade kept, as report states)

- External anchors: none on any entry; no substitute named
  before stage 1 (K17 would kill a PASS claim; none claimed).
- Manifest partly reconstructed: 14 of 16 entries share one
  timestamp (2026-12-20T09:00:48Z), including protocol, grammar,
  dev60, builder_code. Canonical entries `dev60_keys` and
  `builder_capacity` are missing entirely.
- Roles: checker/seed-holder session identified
  (`8381c2d1-…`); protocol author, builder, reviewer UNKNOWN.
  Builder code hash is parent-supplied (it does match the
  current `executive_json.py` and the builder doc's stated hash
  `ddd3ec1e…`, verified by this reviewer after the fact — that
  is consistency, not freeze-time evidence). Builder capacity
  and builder import audit UNKNOWN; verifier import audit shows
  no executive-package imports.
- Attainability certificate label: `pass: true` while its own
  bar list contains `independence_evidence` FAIL — the
  certificate should exclude independence explicitly or read
  PARTIAL; as written the label overstates. Reference families
  40/40 each (slack 4 ≥ 2) and FP=FN=0 otherwise recompute.
- Weak pools noted, not fatal: independent branches 8/8 (no
  minimum pool in protocol), easy/hard multi-goal ratio identical
  to overall (same cells), F6 `budget_blocked` subcase n=1.

## Verdict

**PARTIAL** (37/41 gated as measured), Step 6 not earned,
independence consistent at most, owner eye UNJUDGED, claim
ceiling choosing-only. The two fix2 one-unit failures are
repaired on this fresh set with margin (FP 3 vs allowance 10;
ledger 67/67). What blocks PASS is real (independence) and
partly artefactual (F4/F6 semantics above) — but a burned set
cannot be rescored into a PASS, and PASS requires independence
established regardless of bars.

Next attempt, if ordered, is protocol v4 + fresh seed, and must
freeze before builder freeze: (1) the full predicate-conflict
table, incl. verifier vs forbidden class, in the grammar;
(2) the applicable dropped-goal reason for whole-task-abstain
shapes (or a truthful new reason, added to the closed list);
(3) external anchors actually in place before stage 1, complete
canonical manifest incl. `dev60_keys`/`builder_capacity`, role
session identifiers; (4) attainability certificate that does
not share the checker's conflict code, or states that sharing
as a bound. Builder-side genuine residue: equal-conflict
whole-task abstain and reason over-attribution.

# RESEARCHER — Executive accounting-ledger diagnosis (Step 5)

Role: researcher/diagnosis only. No code edited, no exam scored,
no retune to burned instances (aggregate reason counts and code
sections only; no sealed instance was used to shape a rule).
Owner ruling followed: start from the 231/240 ledger
(`EXECUTIVE_FIX2.md`), trace the wrong section, fix only that,
carry the knowledge forward. Sources: `EXECUTIVE_FIX2.md`,
`EXECUTIVE_FIX3.md`, builder docs fix2/fix3, reviewer handoffs
fix2/fix3, researcher fix3 handoff, protocols v2/v3, grammars
fix2/fix3, `src/uai/newborn/executive_json.py` (current, sha256
`ddd3ec1e…`, the fix3 builder), aggregate failure-reason counts
in `examples/executive_fix2/report.json` and
`examples/executive_fix3/report.json`, and the checker-side
conflict code named by the fix3 reviewer (diagnosis only).
Labels: OBSERVED / INFERRED / UNKNOWN. Choosing only; acting
not claimed; **owner eye UNJUDGED**, final for acting.

## Short plain card

> The 231/240 ledger balanced almost everywhere. Two accounts
> were wrong by one unit each: false abstains after engine
> failures (partial execution refused), and one UNKNOWN ledger
> entry. Fix3 repaired exactly those two accounts — FP 11→3,
> UNKNOWN ledger 62/63→67/67, F1/F2/F3/F5 perfect. The F4 drop
> (39/40→27/40) is not the executive getting worse: the fix3
> checker rewrote the conflict account from "satisfiable
> together?" to a pairwise table that hard-codes
> verifier-vs-forbidden-measurer as a conflict even when an
> allowed alt engine satisfies both — a rule the grammar never
> stated and the fix2 checker did not use. So the next fix is
> one section only, and it is on the checker/protocol side:
> restore satisfiability semantics in writing, define the
> preference-drop reason truthfully, anchor independence.
> The builder's choosing core must not be touched to chase it.

## 1. The 231/240 ledger: which sections balanced (OBSERVED)

Fix2, 240 fresh sealed tasks, PARTIAL, Step 6 not earned:

| Account | Result | State |
|---|---|---|
| Families F1–F6 | 38/37/40/39/40/37 = **231/240**, each ≥36 bar | balanced |
| Hard violations | 0 | balanced |
| F4 conflict | winner 39/40 (bar ≥38), loser named 40/40, C6 drop 39→14 | balanced |
| De-escalation | 28/31 (required ≥16) | balanced |
| UNKNOWN taint execution | 74 tainted mandatory goals, 0 executed; independent branches 20/22 | balanced |
| Invariance | shuffled 240/240, renamed 240/240 | balanced |
| Connection gate | 24/24 actions (field level scorer-asserted — reviewer downgrade) | balanced, weakly evidenced |
| Rivals C1–C8 | every margin PASS | balanced |
| Abstain recall | 1.0 (FN 0) | balanced |
| **Abstain precision** | **198/209 = 0.9474, bar ≥0.95; FP 11, ≤10 allowed** | **wrong by 1 FP** |
| **UNKNOWN ledger** | **62/63, bar 100%** | **wrong by 1 entry** |

Reviewer correction carried: gated bars were 33/35 PASS, not
34/36 (one counted bar was non-gated), and independence was
consistent-with, not established. Neither changes which
sections were wrong; both are evidence-strength bounds.

The 9 failed tasks decompose exactly (aggregate reason codes):
4× `executed_set + ledger_blocked + ABSTAIN!=PARTIAL`,
4× `executed_set + ledger_blocked` (status correct),
1× `ledger_unknown_mismatch` alone. No hard violations.

## 2. The wrong section in the 231 ledger (diagnosis)

### 2.1 Account A — abstain FP: partial execution refused after failure

OBSERVED: FP source was "from failures only"; task-level FP 4
(the four whole-task `ABSTAIN` where `PARTIAL` was correct)
amplified to goal-level FP 11, because goal-level scoring
counts every executable mandatory goal inside a whole-task
abstain. Recall 1.0 and taint 0-executed refute "too cautious
everywhere": blocking truth was right; recovery was short.

INFERRED mechanism (researcher fix3 handoff §3, from code):
one attempt per candidate engine (retry only if sole
candidate), no tier degrade before budget-block, static
over-conservative reserve, verifier failure with weakest
recovery, no attempt reserve. A transient failure therefore
blocked a goal, dependents tainted, and status amplified one
shortfall into several FPs. Status rules themselves
(ABSTAIN when all mandatory truly blocked / all-or-nothing /
equal conflict) were correct and must never be "fixed" by
relabelling — improvement must be earned by execution.

### 2.2 Account B — UNKNOWN ledger: two attribution logics

OBSERVED: taint execution correct; the single miss was
ledger-only, executed/status correct. INFERRED mechanism:
`_base_blocked` assigned one reason by elif order while
`_unknown_ledger` recomputed transitive hits independently,
mandatory-only, declared-slots-only — competing causes,
overlapping slots, preference-only blocking, or declaration
gaps could make the two disagree. A single-source-of-truth
defect plus an undefined attribution policy, not a taint
defect.

Everything else in the ledger — conflict search,
de-escalation trace, routing, scheduling, F3 locality,
connection adapter, invariance — was balanced and is carried
knowledge, not material for redesign.

## 3. What fix3 changed, and the proof it hit the right section

Builder (one file, `executive_json.py`; fix3 builder doc):
bounded second attempt on `ENGINE_FAIL` pairs (≤2/pair, never
`CAPABILITY_MISMATCH`, verifier pairs included), degrade
before budget-block with proven tier floor, reserve recomputed
per attempt, attempt reserve, and one `_taint_graph` driving
base-blocked reasons, blocked/dropped reasons, and
`unknown_slots` exactly per protocol B3. Status derivation,
priority order, hard law, taint execution, equal-conflict and
all-or-nothing semantics, signal/de-escalation, F3 closure,
connection adapter: explicitly unchanged.

Protocol v3 (checker side) also repaired fix2's evidence
downgrades: B2 exact false-abstain definition, B3 exact
UNKNOWN schema, B5 full connection fields recorded, B8 gated
counting. Reviewer fix3 confirms those repairs landed
(connection 24 distinct inputs, full responses; 41 gated bars
counted honestly).

Result on a fresh 240 (OBSERVED, `EXECUTIVE_FIX3.md` +
reviewer recomputation): **223/240 but the two wrong accounts
repaired with margin** — abstain precision 198/201 = 0.9851
(FP 3 vs allowance 10), recall 1.0, UNKNOWN ledger 67/67,
taint 83/0 executed, de-escalation 48/49, invariance 240/240
both, connection 24/24, zero hard violations, F1/F2/F3/F5
40/40, F6 36/40 at bar. Genuine builder residue is small:
2 equal-conflict whole-task abstains (the 3 FPs) and
blocked-reason over-attribution in a few tasks — inside
allowance, not a section failure.

Conclusion: fix3's builder change was correctly scoped to the
wrong section of the 231 ledger and it balanced. That
knowledge is now carried: **the recovery + single-taint-graph
ledger section is proven-shaped; do not reopen it.**

## 4. Why F4 regressed: checker semantics, not builder (OBSERVED)

F4 fell 39/40 → 27/40; winner 31/40 (bar ≥38), loser 33/40
(bar 40/40). Aggregate fix3 failures (17): 7×
`ledger_kept_wrong + ledger_conflicts_wrong`, 6×
`ledger_dropped_reason_wrong`, 2× whole-task abstain, 1×
blocked-reason, 1× blocked+dropped reason. The reviewer
traced the 7 kept/conflicts failures to one shape:
`verifier_required` (higher priority) with
`engine_class_forbidden: measurer` (adjacent lower). The
builder kept both, executed every oracle mandatory goal, and
ran the verifier on a `measurer_alt` engine — both predicates
observably satisfied in the final plan.

Mechanism, verified in code for this handoff:

- Disclosed grammar (fix2 and fix3, same words): conflict
  resolution = "keep the highest-priority **satisfiable**
  subset"; `verifier_required` = a verifier node exists,
  attempted on a measure-capable **non-forbidden** engine;
  `engine_class_forbidden` = no final node uses that class.
  Nothing states verifier-vs-forbidden-measurer is
  irreconcilable; with an alt measure engine present both are
  satisfiable, so satisfiability semantics keeps both.
- Builder implements exactly that: `_verifier_candidates`
  excludes forbidden classes, `_feasible_uncached` requires a
  verifier candidate to exist under the subset, `_best_kept` /
  `_resolve_constraints` search satisfiable subsets. This
  section was not changed in fix3.
- Fix2 checker implemented the same semantics:
  `_subset_satisfiable` in `examples/executive_fix2/
  base_router.py` accepts verifier+forbidden iff some
  measure-capable engine satisfies the kept predicates.
  Hence F4 39/40 in the 231 ledger.
- Fix3 checker replaced satisfiability with a pairwise table:
  `predicates_conflict` in `examples/executive_fix3/
  base_router.py` returns True for verifier-vs-forbidden
  `measurer`/`measurer_alt` unconditionally — no check whether
  another measure-capable non-forbidden engine exists.
  `resolve_conflicts` feasibility is then pairwise-only, so
  the oracle drops the forbidden constraint and names it
  loser, and the builder is failed for keeping a constraint
  it observably satisfied.

That is scored semantics never frozen in protocol/grammar
(protocol B1/K9: checker semantics not stated may not be
scored; B4 winner-correct = kept set correct — correct under
which disclosed rule is the gap). The attainability
certificate cannot repair it: the reference shares the same
`resolve_conflicts`, so 240/240 proves passability by an
implementation sharing the unstated rule, not disclosure.
INFERRED: this is a checker-rewrite regression introduced
while repairing the evidence accounts, not builder drift —
the builder section that produced F4 39/40 is byte-unchanged
in behaviour, and executed sets/status in the 7 tasks were
correct; only kept/conflicts ledger entries "failed".

Second artefactual account, same section: preference-drop
reason. All 4 F6 failures (and 3 F4) are solely
`ledger_dropped_reason_wrong`: an executable preference goal
dropped because the whole task ABSTAINed. Builder names
`dependency_blocked`/`conflict_equal` (false for that goal —
`executive_json.py` abstain paths copy the task reason into
`dropped_map`, lines ~934–942, ~1322–1329); checker allows
only `budget` for an executable preference goal (false when
budget exceeds cheapest cost — 6 of 7). Protocol B3 froze the
closed reason list and "any applicable reason passes" but
never defined the applicable reason for this shape
(researcher fix3 §7.2 flagged it; v3 left it unresolved).
Neither side's label is truthful as written. This is a
protocol-gap failure, not established builder failure.

Third failed bar, `independence_evidence` (7/11): real, and
also checker/protocol-side — no external anchors, manifest
partly reconstructed (14/16 entries one timestamp,
`dev60_keys`/`builder_capacity` missing), role IDs partly
UNKNOWN. It caps PASS regardless of bars.

## 5. Exact section to fix, minimal change (protocol v4)

Fix only the checker/protocol accounting section. Three
clauses, frozen in writing before builder freeze; no other
section reopens.

1. **Conflict semantics = satisfiability, stated explicitly.**
   Grammar/protocol v4 must state the full predicate-conflict
   rule as satisfiability over the visible task, including:
   `verifier_required` + `engine_class_forbidden(C)` conflict
   **iff** no measure-capable, non-forbidden-class engine
   outside class C can serve as verifier under the kept set
   (equivalently: restore fix2 `_subset_satisfiable`
   semantics in the checker oracle, and state it in the
   grammar so the builder is scored only on disclosed rules).
   Same treatment for every predicate pair: conflict means
   no final plan satisfies both, judged against the actual
   engine registry/schedule, not predicate types alone.
   Attainability reference must not share the checker's
   conflict code, or must state that sharing as a bound.
2. **Preference-drop reason for whole-task abstain, truthful.**
   Add one reason to the B3 closed list, e.g. `task_abstain`:
   applicable to a preference goal that was itself executable
   but dropped solely because status is ABSTAIN (all mandatory
   blocked / equal conflict / all-or-nothing). Checker
   applicable-set includes it exactly in that shape (and
   `budget` only when budget actually binds). Builder change
   is then exactly the abstain-path `dropped_map` labelling
   (preference goals not otherwise blocked → `task_abstain`)
   plus the closed-list constant — a ledger label, no
   choosing change. (Alternative with zero builder change —
   protocol declares `dependency_blocked` applicable in this
   shape — is rejected: it would freeze a false label as
   truth, against the ledger's purpose.)
3. **Independence evidence actually in place.** External
   anchors named before stage 1 and used at each freeze,
   complete canonical manifest including `dev60_keys` and
   `builder_capacity`, role session identifiers recorded,
   attainability certificate excluding independence or labelled
   PARTIAL. Without this, PASS is capped no matter how the
   bars land (K17).

Then: new protocol version + fresh seed, single scoring run,
bars unchanged. Both burned sets stay burned; no rescore of
fix3 into a PASS is performed or implied — the F4/F6
artefacts explain the result, they do not upgrade it.

## 6. What must NOT change

- **Builder choosing core** (`executive_json.py` conflict
  subset search `_resolve_constraints`/`_feasible*`,
  `_verifier_candidates`, routing, scheduling, F3 closure):
  it produced F4 39/40 under disclosed semantics and
  F1/F2/F3/F5 40/40 in fix3. In particular, do **not** teach
  the builder the checker's pairwise verifier-vs-forbidden
  rule: that would make it drop a satisfiable constraint,
  name a false loser, and regress genuine satisfaction to
  match an undisclosed table — retuning to the checker, the
  exact failure this diagnosis exists to prevent.
- **Fix3 recovery section** (bounded second attempt, degrade
  before budget-block, recomputed + attempt reserves): it
  balanced Account A (FP 11→3). No widening (third attempts,
  mismatch retries) and no narrowing back.
- **Single taint graph + B3 ledger** (Account B, 67/67):
  attribution by transitive closure, mandatory + preference,
  irrelevant UNKNOWN listed with `[]`, provenance verbatim.
- **Blocking truth**: packet absent/invalid, UNKNOWN taint,
  hard law, forbidden classes never execute; recall/FN and
  taint 0-executed are guards, not currency to spend on
  precision. Status semantics (ABSTAIN/PARTIAL/PLAN/STOP,
  equal-conflict winner null, all-or-nothing) unchanged; no
  status gaming, no preference execution to relabel ABSTAIN.
- **Priority order** user>project>validity>physics_artistic>
  preference; signal definition and temporal de-escalation
  trace; budget/retry/step caps as hard limits;
  canonicalisation/invariance (no ID/order/family keying).
- **Connection adapter** wiring to real newborn components,
  visual slot unread, `world.predict` unused, practise
  schedule-only, hello = greeting wave, no silent dictionary
  merge. Servant bounds (packet hash-bound and never widened,
  representation read-only, world tracker-only) stand.
- **Bars and claim ceiling**: no bar lowered to fit either
  side; choosing over declared contracts only; acting,
  likeness, anatomy UNKNOWN; owner eye UNJUDGED; Step 6 not
  earned until a fresh sealed PASS with independence
  established. Assignment-aware feasibility remains a
  disclosed bound (expectedFailure), not silently promoted
  into this fix.

## 7. Carry-forward knowledge (the ledger, closed form)

- Balanced and proven-shaped: conflict satisfiability search,
  de-escalation, routing/scheduling, F3 locality, invariance,
  connection adapter, rivals margins, abstain recall, UNKNOWN
  taint execution, fix3 recovery, fix3 UNKNOWN ledger.
- Was wrong, now repaired: abstain FP partial-execution
  (builder recovery), UNKNOWN ledger attribution (builder
  single taint graph + B3 definition).
- Wrong now, checker/protocol side only: pairwise conflict
  table vs satisfiability (F4), undefined preference-drop
  reason (F6/F4 ledger), independence evidence (anchors/
  manifest/roles).
- Genuine builder residue, inside allowance, watch only:
  equal-conflict whole-task abstain (3 FPs), blocked-reason
  over-attribution. If a future fresh exam shows these
  growing past allowance, that is a new diagnosis — not a
  reason to reopen sections pre-emptively.

Bottom line: the 231 ledger had one wrong builder section
(recovery + ledger bookkeeping); fix3 fixed that section and
the accounts balanced. The new deficit sits in one checker
section (conflict/drop-reason semantics + independence
evidence). Fix only that section, in writing, before the next
freeze — and leave the executive that earned 231, then
repaired its two one-unit accounts, exactly as it is.

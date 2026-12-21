# EXECUTIVE LEDGER BUILDER — DRAFT (UNVERIFIED, self-checked only)

Status: builder work complete against protocol v4 §L4/§L1.3
scope; independent reviewer/verifier ruling pending. No sealed
exam was created, scored, or seeded by the builder; no dev60 or
sealed material was read. Step 6 is not earned by this document.
Choosing only; acting not claimed; **owner eye UNJUDGED**, final
for acting.

## Short plain card

> Start from the 231/240 ledger, never zero. The traced wrong
> section was F4 conflict accounting. Builder-side, only two
> labels in that section changed: a preference goal dropped
> because the whole task abstained now says so truthfully
> (`task_abstain_all_mandatory_blocked`), and an equal-priority
> conflict now blocks only the goals it directly binds while
> independent goals still work (PARTIAL, not whole-task
> ABSTAIN). The choosing core that earned F4 39/40, the fix3
> recovery that repaired abstain precision, and the single
> UNKNOWN taint graph are untouched. The builder was **not**
> taught the checker's pairwise verifier rule: verifier +
> forbidden-measurer with a measure-capable alt engine still
> keeps both constraints, because both are satisfiable.

What the owner must decide: nothing to start the freeze. The
seed is drawn later, after the freezes and anchors, by the
scorer/checker side — plain reason: the seed fixes which fresh
240 tasks are drawn, and drawing it after the freezes means the
draw cannot be chosen to suit the method. No seed is luckier
than another.

## Inputs read / not read

- Read: `docs/EXECUTIVE_LEDGER_PROTOCOL.md` sha256
  `67a6b1dbb204b735e5fbdada04d4f89da10f5ad79cabbbc793645d9427deb9fc`
  (§L1 ledger, §L4 conflict semantics, §L5 capacity duties),
  `docs/team_handoffs/RESEARCHER_EXECUTIVE_LEDGER.md` sha256
  `8cb8cb6c19fd9764c075a405cb9bd51a5ce1065cbd3f2d3de09386b951b9f8e6`,
  `docs/EXECUTIVE_FIX2_BUILDER.md` sha256
  `3b0672c3ce5ce70fdd5f77fce586b97174459d075d3f48a4ddd2bc0bd9fe7c0a`
  and `docs/EXECUTIVE_FIX3_BUILDER.md` sha256
  `c55ce41859cf9c8b69eca31fbab2d9bd69f66a93083a709ab81a59a03716ddd6`
  (the task named these two under `docs/team_handoffs/`; they
  live directly under `docs/` — read from there), and the
  builder code `src/uai/newborn/executive_json.py`.
- Not read: any generator/checker/rival/harness/connection-gate/
  manifest/run/selftest code, dev keys, dev60 instances, sealed
  set, or seed. Burned fix2/fix3 sets were not retuned or
  rescored; aggregate ledger entries only, via the protocol and
  researcher handoff. Solar-panel translation not used (parked).

## Connection blueprint (judge named first; unchanged)

Purpose packet (owner-confirmed, hash-bound; Unknown → abstain)
→ representation Record (read-only, visual slot unread) → world
observe/consistency (`predict` quarantined, Step 2 predictive
FAIL stands) → EXECUTIVE chooses who works, in what order, on
which parts, with how much compute, or "don't know, stop" →
PLAN | PARTIAL | ABSTAIN | STOP + ledger. The JSON solver is
the scored surface; the connection adapter wires disclosed
fields into the real newborn components
(`contracts.PurposePacket/Unknown/Ledger/Chunk`,
`core.choose_chunk`, `core.SAFE_WARP_PX`,
`representation.Record`, `world.consistency`, `world.observe`,
`executive.newborn_route`) — none of those files was modified,
and the adapter itself was not changed in this fix. Named
judges: stub outcomes judge tier adequacy/engine failure during
the run; the independent checker/oracle judges plan validity
under §L4 at scoring; owner eye judges acting and is not spent
here. Fixture bound stands: connection cases carry no
chunk/packet/record material, so the adapter builds minimal
in-memory fixtures from the disclosed fields; that proves
adapter behaviour, not motion/engine quality.

## Changes (general rules only, one code file, §L1.3 scope)

`src/uai/newborn/executive_json.py` only (1691 → 1814 lines).
No rule is keyed to a task, family, sub-case, goal/engine/
constraint/slot ID, or presentation order.

1. **Truthful preference-drop label, whole-task ABSTAIN only
   (§L4.5 †).** `task_abstain_all_mandatory_blocked` added to
   the closed reason list (12 → 13 entries). In all three
   whole-task ABSTAIN paths — early (every mandatory goal
   base-blocked, budget-blocked single/all-or-nothing shape, or
   all-or-nothing with a mandatory goal blocked), late
   all-or-nothing after attempts, and late no-mandatory-executed
   — every preference goal not in the final plan
   (executed-then-discarded under all-or-nothing included) is
   ledgered in `dropped_goals` with †, never a copied
   `dependency_blocked`/`conflict_equal`/`budget` task reason.
   Preference-only, dropped-list-only: mandatory goals still
   name their direct blocking cause, and † never appears in
   PLAN/PARTIAL (a budget drop there stays `budget`) or STOP
   (stays `user_stop`). Per §L4.5 † is applicable whether or
   not the preference goal was otherwise executable; where a
   direct cause also applies, either reason passes.
2. **Equal-conflict PARTIAL residue (§L4.4/§L4.5, inside F4).**
   An equal-priority irreconcilable set no longer abstains the
   whole task by itself. After the kept set and conflicts are
   fixed (winner `null`, both/all members losers — unchanged),
   only its direct-scope goals block with `conflict_equal`:
   the scoped goal of a predicate, or, when no predicate names
   a goal, goals stranded by the union of task-wide forbidden
   classes, goals wholly inside a forbidden part window on a
   part they touch, or goals touching both
   simultaneous-forbidden parts. Dependents block with
   `dependency_blocked`, never `conflict_equal`; a non-direct
   mandatory sibling under all-or-nothing likewise never names
   `conflict_equal`. Independent goals proceed: PARTIAL when
   any mandatory goal executes, ABSTAIN only when none does or
   all-or-nothing holds. `required`/`optional` are recomputed
   with the same formula as `_base_blocked`, excluding the
   equal-blocked goals; the UNKNOWN taint graph is untouched.

Explicitly **not** changed: the satisfiable-subset conflict
search (`_resolve_constraints` kept-set/winner attribution,
`_feasible*`, `_best_kept`), `_verifier_candidates`, routing,
scheduling, F3 closure/reuse, fix3 bounded second attempt /
degrade-before-budget-block / recomputed and attempt reserves,
the single `_taint_graph` and B3 UNKNOWN ledger, priority
order, hard law, signal/de-escalation trace, connection
adapter, status derivation beyond the equal-conflict abstain
removal above. No pairwise verifier-vs-forbidden rule was
taught (dev check 7 below proves both-kept via a
measure-capable alt class still holds).

## Capacity disclosure (protocol §L5)

- **Hand-written rules:** 37 named rules — fix3's 35, plus 2:
  whole-task-abstain preference labelling (†), and
  equal-conflict direct-scope blocking with PARTIAL
  continuation. No lookup keyed to task features; tie-breaks
  canonical predicate content, then ID only for exact
  duplicates; engine class then ID for equal-price candidates.
  Direct-scope determination reads only predicate fields
  (goal/part/class/window) and visible goal/engine declarations.
- **Table entries:** priority classes 5, forbidden classes 4,
  ledger reasons 13 (B3's 12 + †), connection dispatch 14
  kinds. No other tables.
- **Search caps (disclosed, unchanged):** constraint subsets
  exhaustive ≤12 constraints, greedy by priority beyond;
  schedule orders exhaustive ≤8 main nodes, single canonical
  topo order beyond. Recovery caps unchanged: ≤2 ENGINE_FAIL
  outcomes per (engine, goal) pair, ≤`retry_cap` attempts per
  goal incl. verifier, ≤`step_cap` total, budget guard on full
  PASS price + recomputed reserve before every attempt.
- **Registry assumptions:** as fix2/fix3 (capability-labelled
  engines, visible class/forbidden flags, tier prices 1/2/4 ×
  base, capacity ≥1, verifier = measure-capable non-forbidden
  tier-1 duration-2 node, node hash = sha256 canonical JSON,
  reused F3 nodes byte-identical). Feasibility duration
  assumption stands: cheapest candidate's tier-1 duration.
  Assignment-aware feasibility remains a disclosed bound
  (expectedFailure in the fix3 suite), not promoted here.
- **Imports:** stdlib `sys, json, itertools, hashlib`; newborn
  `contracts`, `core`, `executive.newborn_route`,
  `representation`, `world` (above); `numpy` only inside
  connection fixture builders. No verifier-side imports; no
  network; no file I/O.
- **Files the frozen entrypoint can load** (hashes at builder
  freeze; scorer/checker recomputes `builder_code` from files,
  never parent-supplied unverified):
  `src/uai/newborn/executive_json.py` sha256
  `5173bc52dbc91273e6c634d269a81de643d2830c1f793e7dc01915e645031f7f`
  (1814 lines; pre-fix fix3 baseline sha256
  `ddd3ec1e97c5ad0c4d83cb9c735eb3dfbf26e990a51f5f17924f314b04e53265`,
  1691 lines, preserved outside the repo for rollback);
  unchanged newborn modules `contracts.py`
  `24be718a3dbdd1e2635cddacc1f8229d38a7c833e747f1b23e7ebeeaa8b02154`,
  `core.py`
  `094500b351d2b3048b7d3740849fd3c817f2748db373be77dd72f8dd283d8c9a`,
  `executive.py`
  `45eae6db94c93801414935ff0a54337eff7da584ebb42ffccfb1a0d731a34aad`,
  `representation.py`
  `cffb547c8f1ddf22ab48ee0960af2e4f7a595610dc4febd1b5c46f889c97889a`,
  `world.py`
  `8003bf678dab39662412b5b93379dd423e94421331a8f5a3a1d37dc6d6074627`.
  This capacity doc's hash is the freeze manifest's to compute
  at append time. No other file was changed by the builder;
  test files were not edited (see the one outdated expectation
  below).

## Dev results (self-checked; not exam evidence)

- **Synthetic dev matrix** (12 constructed shapes from §L4.5/
  §L4.7 semantics, scripted stub outcomes, no dev/sealed
  instance; run from `/tmp`, not added to the repo because the
  builder scope is code + this doc only): **12/12 pass** —
  † on early all-mandatory-blocked ABSTAIN with executable
  preference and fitting budget; † under all-or-nothing; † on
  late failure ABSTAIN; equal disjoint-windows PARTIAL
  (independent mandatory + preference execute, direct goal
  `conflict_equal`, dependent `dependency_blocked`, winner
  `null`, neither constraint kept); equal task-wide
  forbidden-class PARTIAL (stranded goal blocked, independent
  class executes); equal all-mandatory ABSTAIN with † and zero
  attempts; verifier+forbidden-measurer both kept via
  `measurer_alt`, verifier on the alt engine, no conflict
  entry; PLAN preference budget drop stays `budget`; STOP
  stays `user_stop`; equal + all-or-nothing ABSTAIN (sibling
  `dependency_blocked`, never `conflict_equal`; preference †);
  preference-scoped equal bound (below); PARTIAL carries no †.
- **Existing tests:** `python3 -m unittest tests.test_executive
  tests.test_executive_fix3` — 43 tests, **1 failure, 1
  expected failure**. The failure is exactly the intended
  semantics change: `test_all_or_nothing_and_all_blocked_abstain`
  still expects the preference goal dropped as
  `dependency_blocked`; it now correctly (per §L4.5) reads
  `task_abstain_all_mandatory_blocked`. That one expectation
  needs updating by whoever owns the test file at freeze; the
  builder did not edit tests, per scope. All other tests,
  including equal-conflict single-goal ABSTAIN with winner
  `null`, UNKNOWN ledger, recovery, invariance, F3 reuse and
  connection kinds, pass unchanged. Baseline before edits was
  43 tests OK (1 expected failure).
- No dev60 scoring was run: the disclosed dev material for v4
  (§L4.7) is verifier-side to supply, and pre-† checker
  semantics would mislabel the very shapes this fix repairs.
  Synthetic shapes above stand in as dev checks, labelled as
  such, not checker scoring.

## Three-ways check (modder v4; v5 crucible shadow)

- Meta-cognition: assumption "equal conflict = whole-task
  abstain" was the residue, refuted by §L4.4 and the fix3 FP
  trace; check is the PARTIAL shapes above. Assumption "† for
  every preference drop in ABSTAIN is truthful" rests on
  §L4.5's explicit applicability (otherwise-executable or
  itself-blocked); check is that † is emitted only from the
  three ABSTAIN paths, each qualifying (every mandatory
  blocked, or all-or-nothing with a mandatory blocked).
- Paradoxical-cognitive: carry the 231 ledger and prove from
  zero; abstain over invention and blanket refusal is failure.
  Held by changing only the traced section's labels/blocking
  scope while every bar is re-earned fresh, and by
  direct-scope blocking that lets independent branches proceed
  instead of amplifying one conflict into whole-task refusal.
- Asymmetry: builder sees §L4 semantics, never instances;
  checker sees instances, never builder code. Stored:
  kept/winner/loser/reason as mechanically checkable entries.
  Discarded: causal storytelling about why a preference goal
  "really" dropped beyond §L4.5's applicable set.
- Crucible shadow (v5, never overriding v4): driving belief
  "one section was wrong, fix it and the ledger passes"
  counter-argued by the recurring whole-task-abstain pattern
  across fix1–fix3. Conversion rule from the protocol: if
  whole-task-abstain-where-PARTIAL recurs in v4 failures, it
  counts as a failed transformation, named as such — the
  equal-conflict PARTIAL shapes above are the builder-side
  evidence offered against that recurrence, not a pass claim.

## Bounds and next step

Bounded claims only: choosing over declared contracts;
acting/likeness/anatomy UNKNOWN; owner eye UNJUDGED; Step 6
not earned; no bar pre-passed by the ledger. Known residual
bounds, stated plainly: (a) an equal conflict scoped only to a
preference goal is not detected as equal — feasibility is
required-goal scoped (unchanged choosing core), so the
preference goal drops at scheduling as `unschedulable` while
mandatory goals execute; §L4.6 F4 instances scope winner/loser
goals as oracle-executed, so this shape is outside the
certified F4 pool as written, but it is a bound, not hidden.
(b) Equal sets with no goal-scoped predicate and no stranded/
covered/both-parts goal block nothing; both constraints are
still losers with winner `null`. (c) Alone-infeasible
constraint winner `null` and assignment-aware feasibility
bounds from fix2/fix3 stand. Next step is the
orchestrator/verifier freeze sequence (protocol §L5):
`builder_code` + `builder_capacity` manifest entries with
stage anchor, then verifier artifacts, then the seed drawn by
the scorer/checker side. No builder change after freeze except
by abandoning the attempt.

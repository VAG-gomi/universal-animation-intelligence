# EXECUTIVE FIX2 BUILDER — capacity disclosure + freeze record

Plain card: the v1 executive chose well except conflict pairs,
de-escalation, abstain precision, and the connection adapter.
This fix replaces pairwise conflict guessing with an exact
satisfiable-subset search, makes de-escalation temporal (clean
PASS at tier ≥2, next new goal starts at tier 1), blocks only
goals with a named visible/hidden-outcome reason, and wires the
disclosed A1 connection fields into the real newborn components.
Choosing only; acting not claimed; **owner eye UNJUDGED**.

- Builder code: `src/uai/newborn/executive_json.py`
  sha256 `a8fa3ea82f1129e4d7ce68a53e8295b43c43698605bbee07dcec2db746d12bb7`
  (1386 lines; the only builder file changed. Baseline v1 code
  sha256 `c70e5b5b5f78eed60e0e93a8e12867a15f0a577a5ac0eba5a2ca55e593d866d6`
  preserved outside the repo for rollback.)
- Protocol: `docs/EXECUTIVE_FIX2_PROTOCOL.md` (A1–A7 over v1
  §§1–2, 4–10, 12, 14–17). Grammar:
  `examples/executive_fix2/GRAMMAR.md`. Dev: `dev60.json` only.
  Checker/generator/rivals/harness/connection-gate/manifest/run/
  selftest/dev-keys/sealed/seed were not read. Dev scoring was
  run through the disclosed dev entry (`run.py score-dev`) and
  its printed family counts only.
- Dev result (freeze candidate, single run): **60/60**
  (F1–F6 10/10 each), up from baseline 58/60
  (F4 equal-irreconcilable PARTIAL≠ABSTAIN, F6 abstain ledger).
  Dev is burned for exam use; no sealed claim is made here.

## Connection blueprint (what reads what)

```
visible task JSON ──> Solver (this file)
  goals/engines/constraints/slots/budget/edit
  ├─ exact constraint-subset search + exact schedule search
  ├─ stub loop: attempt ──> outcome (PASS/UNDERTIERED/
  │    ENGINE_FAIL/CAPABILITY_MISMATCH) ──> escalate/reroute/
  │    de-escalate/block, ledgered
  └─ final PLAN|PARTIAL|ABSTAIN|STOP + nodes + ledger + trace

connection_case ──> adapter (this file)
  disclosed fields ──> PurposePacket + Record fixtures
  ──> executive.newborn_route (real, unchanged)
        ├─ contracts.Unknown / PurposePacket / Ledger
        ├─ core.choose_chunk + SAFE_WARP_PX (24px)
        ├─ representation.Record (visual slot carried, unread)
        └─ world.consistency + world.observe (predict unused)
  ──> A1 connection_result (action + disclosed fields)
```

Real components read by the adapter, per A1 bound:
`contracts.PurposePacket/Unknown/Ledger/Chunk`,
`core.choose_chunk`, `core.SAFE_WARP_PX`,
`representation.Record`, `world.consistency`, `world.observe`,
`executive.newborn_route`. None of those files was modified.
`practise.SectionModel` is deliberately **not** invoked:
practise is offline scheduling only, online generation is
forbidden. `world.predict` is never imported or used.
Identity/visual slot is carried in the Record and never read by
observe/consistency/routing, so a visual-slot swap leaves the
route bit-identical (verified in adapter self-test).

Bound, stated plainly: A1 cases carry no chunk library, packet
material, or record material — only the disclosed fields. The
adapter builds minimal in-memory PurposePacket/Record/Chunk
fixtures from those fields and runs the real components above;
the returned action/route is their decision mapped to the A1
schema. Identity fields the table requires echoed
(`scope_parts`, `unchanged_hashes`, `packet_source`) are echoed
exactly from the input, never recomputed. `supplied_valid`
status + hash presence are validated; the case hash cannot be
verified against packet contents that are not supplied. This
proves adapter behaviour against the disclosed schema, not
motion/engine quality.

## The four fixes

1. **F4 conflict (adjacent + equal).** Kept set = lexicographically
   highest-priority satisfiable subset by exact search: a subset
   is feasible iff every executable mandatory goal (plus its
   executable deps) can be assigned a capable non-forbidden
   engine and scheduled (deps, windows ∩ `window_must_be_within`,
   `part_forbidden_in_window` intervals, same-part non-overlap,
   engine capacity, verifier presence, reused F3 nodes fixed)
   satisfying it. This catches joint incompatibilities pairwise
   rules missed (e.g. user forbids class X + project forbids the
   only alternative class → project is loser, goal executes on
   the alternative) and keeps compatible pairs v1 dropped
   (overlapping windows, partial part/window overlap, multiple
   `max_tier`). Loser winner = pairwise-infeasible higher kept
   constraint, else jointly-infeasible higher kept set, else
   related higher kept; hard-law required class → winner
   `hard_law`, goal blocks. Equal-priority minimal infeasible
   subset (each proper subset feasible) → all members losers,
   `winner_id: null`, task ABSTAINs with every mandatory goal
   named blocked, no attempts. Adjacent pairs
   user>project>validity>physics_artistic>preference all go
   through the same search; no pair is special-cased.
2. **De-escalation (temporal, A3).** Signal = an actual conflict
   (a named loser) or an UNKNOWN slot present. First new goal
   starts tier 2 on signal (tier 1 otherwise), capped by kept
   `max_tier` and by a budget-reserve guard so a tight budget
   cannot starve remaining required goals. After a clean PASS
   at tier ≥2, the next new goal starts at tier 1 — the exact
   trace sequence A3 counts. Verifier attempts are deferred
   after all main goals so they cannot disturb that order.
   Escalation only on `UNDERTIERED` (+1, cap 3 / kept max_tier;
   undertiered at cap blocks the goal). No unsignalled start
   above tier 1.
3. **Abstain precision/recall (A4).** A mandatory goal blocks
   only for a named reason: packet absent/invalid, UNKNOWN slot
   (transitive), no capable non-forbidden engine, hard-law
   conflict, equal conflict (all mandatory), dependency blocked,
   every candidate engine failed (reroute through all capable
   candidates; sole-engine transient gets exactly one retry,
   never a third attempt on the same pair), kept `max_tier`
   below required tier, budget (reserve-guarded; single-goal /
   all-or-nothing budget-blocked shapes abstain with no
   attempts), verifier failure (goal + dependents withdrawn).
   Independent branches always proceed. Preference goals are
   optional: executed only after mandatory goals and only
   within budget reserve, dropped (named) otherwise, never
   counted as abstentions. ABSTAIN (equal / all-or-nothing /
   all-mandatory-blocked) names **every** mandatory goal in
   `blocked_goals`; PARTIAL names exactly the unexecuted
   mandatory goals; PLAN names none. UNKNOWN ledger lists every
   UNKNOWN slot with the mandatory goals it blocks transitively
   (empty list for irrelevant UNKNOWNs).
4. **Connection adapter (A1).** All 14 disclosed kinds handled
   from their disclosed fields only, in an order that resolves
   field overlap (ledger before hash-mismatch, bow before
   practise, hello-source before packet status): hash mismatch
   → abstain (real packet/record agreement check in
   `newborn_route`); inconsistent history → abstain (real
   `world.consistency` over a Record built from the history
   timestamps); visual swap → plan, route from `newborn_route`,
   visual slot unread; local edit → plan, `scope_parts` /
   `unchanged_hashes` echoed exactly; no chunk in scope →
   `unknown`, `widened_once: true`, `tolerance_relaxed: false`
   (real `choose_chunk` returns Unknown); warp beyond the
   case `safe_limit` or `SAFE_WARP_PX` / camera pan / physics
   → `owner_ruling`; practise → `schedule_only`,
   `online_generation: false`; dance packet-less → abstain;
   sit supplied-valid → plan; bow → `schedule_only`,
   `practise_only: true`; hello → plan, `packet_source` echoed,
   `silent_dictionary_merge: false`; ledger → plan,
   `ledger_entries` = prior + 1 via real `contracts.Ledger`
   append, `hashes_recorded: true`. Exact JSON types
   (booleans are booleans). Adapter self-test over one
   constructed case per kind (16 cases incl. both warp signs
   and a visual pair): all returned the A1-required action and
   fields; visual pair routes identical.

## Capacity disclosure (A7)

- **Hand-written rules:** 31 named rules — priority order (1),
  hard-law class set (1), base-block reasons (5: packet,
  UNKNOWN, no-capable, missing-dep/cycle, hard-law), transitive
  taint (1), exact subset feasibility (1), lexicographic kept
  objective (1), equal-MIS detection (1), winner attribution
  (3 arms), signal definition (1), start-tier + reserve guard
  (1), temporal de-escalation (1), escalation cap (1), reroute
  + sole-engine single retry (1), budget-blocked shapes (1),
  all-or-nothing / all-blocked ABSTAIN ledger (1), preference
  optionality (1), verifier deferral + failure withdrawal (1),
  F3 affected closure (1), exact makespan schedule (1),
  connection kind dispatch (14 kinds, counted as 1 dispatch
  table below). No rule is keyed to a task, family, sub-case,
  goal/engine/constraint ID, or presentation order.
- **Table entries:** priority classes 5, forbidden classes 4,
  connection dispatch 14 kinds. No other tables. No lookup
  keyed to task features; tie-breaks are canonical predicate
  content, then ID only to break exact-duplicate ties
  (shuffle-invariant), engine class then ID for equal-price
  candidates (rename-invariant at class level).
- **Search caps (disclosed):** constraint subsets exhaustive
  for ≤12 constraints (grammar tasks carry ≤6 in dev), greedy
  by priority beyond that; equal-MIS detection likewise ≤12.
  Schedule orders exhaustive over dependency-respecting
  permutations for ≤8 main nodes (grammar goals ≤6), single
  canonical topo order beyond that. Feasibility results cached
  per constraint subset. Worst dev task in-process 0.035 s
  (simulated outcomes); subprocess cost is interpreter +
  numpy import.
- **Registry assumptions:** engines are capability-labelled
  with visible `engine_class` / `forbidden_class`, tier prices
  1/2/4 × base, capacity ≥1; durations vary by tier (dev60:
  uniform across engines within every task — feasibility uses
  the cheapest candidate's tier-1 duration, the longest, so a
  feasible subset stays feasible at any executed tier ≥1).
  Verifier nodes: `measure`-capable non-forbidden engine,
  tier 1, duration 2, window may extend 20 past goal window,
  parts empty (grammar). Node hash = sha256 of canonical JSON
  (`sort_keys`, default separators) of the node without `hash`
  — verified against dev60 prior-plan hashes. Reused F3 nodes
  are emitted byte-identical to the prior plan, hash included;
  a prior verifier node is likewise reused, otherwise a kept
  `verifier_required` on a reused goal is attempted fresh.
- **Imports:** stdlib `sys, json, itertools, hashlib`;
  newborn `contracts (Chunk, Ledger, PurposePacket, Unknown)`,
  `core (SAFE_WARP_PX, choose_chunk)`,
  `executive (newborn_route)`, `representation (Record)`,
  `world (consistency, observe)`; `numpy` only inside the
  connection fixture builders (transitively via newborn
  modules). No verifier-side imports; no network; no file I/O.
- **Budget/caps:** traced cost is the sum of attempt charges
  (harness `cost_charged` when reported); an attempt is never
  made if its full PASS price plus the cheapest-tier-1 reserve
  for remaining required goals and pending verifiers would
  exceed `budget_cost`. Attempts ≤ `step_cap` total and
  ≤ `retry_cap` per goal including verifier attempts.
  `user_stop` → STOP, zero attempts, ledger still names kept
  constraints, conflicts, and UNKNOWN slots.

## Three-ways check (modder v4, recorded before building)

- Meta-cognition: assumption named — the oracle's blocked set
  is the §4.3 set, so ABSTAIN must name every mandatory goal
  blocked or the ledger itself mismatches (dev F4-equal and
  F6-abstain failures both carried `ledger_blocked_mismatch`).
  Check: equal/aon/all-blocked paths name all mandatory.
- Paradoxical-cognitive: start tier 2 on signal (de-escalation
  needs a tier ≥2 clean PASS) vs tight budgets (tier 2 costs
  double). Held together by the reserve guard: tier 2 only
  when remaining required goals still fit at tier 1, then
  de-escalate immediately after the pass. Check: synthetic
  tight-budget signal task traces tiers 2,1,1 within budget.
- Asymmetry: the checker sees required tier/failure schedule;
  the executive sees only outcomes. Stored: outcome history
  per goal. Discarded: any guess at required tier before an
  outcome. Check: escalation only on `UNDERTIERED`, reroute
  only on failure outcomes, no visible field predicts tier.

## Stress checks run (dev + synthetic, no sealed material)

- Dev60 via disclosed dev entry: 60/60 (baseline 58/60).
- Synthetic shapes (constructed from protocol/grammar, not
  dev instances): adjacent forbidden/forbidden,
  validity/physics_artistic, physics_artistic/preference,
  required/required, three-way joint elimination, overlapping
  vs disjoint windows, equal disjoint windows → ABSTAIN-all,
  partial part/window overlap both kept, multiple `max_tier`
  kept + cap block, verifier vs forbidden measure classes
  (incl. joint), temporal de-escalation trace 2→1, reroute,
  sole-engine transient retry, all-or-nothing base-blocked
  (zero attempts, blocked-all ledger) and mid-plan failure
  (ABSTAIN, blocked-all ledger). All behaved as specified.
- Invariance (simulated deterministic outcomes, labelled as
  simulation, not checker scoring): dev60 shuffled and
  engine-renamed variants, decision = status + executed
  (goal, engine class, tier, kind) + kept/loser predicate sets
  + blocked set + recomputed/reused: 0/60 mismatches each.
- Existing `tests/test_executive.py`: 10/10 pass (unchanged
  `executive.py` surface).
- Refutation attempted: compatible-constraint signal (narrowed
  signal to actual conflict/UNKNOWN so a lone compatible
  constraint cannot raise start tier against a tight budget);
  verifier on reused F3 goal (now attempted/reused, not
  skipped); retry cap counting verifier attempts; duplicate-
  constraint tie-break made shuffle-invariant; factorial caps
  disclosed above. Known residual risks, not hidden:
  alone-infeasible constraint with no related higher kept
  constraint is dropped with `winner_id: null` (exact-subset
  semantics; no winner exists to name); feasibility duration
  assumption above; first-goal failure can consume the
  de-escalation opportunity when exactly two goals execute.

## Freeze

Manifest entries 5 (`builder_code`) and 6
(`builder_capacity`) are appended at this freeze, in canonical
order after protocol → grammar → dev60 → dev60_keys, via the
manifest tool; hashes are computed by the tool at append time.
No builder change after this point except by abandoning the
attempt. Seed, sealed set, and scoring are verifier/seed-holder
steps (A5/A6) and are not builder work.

Claim ceiling: choosing over declared contracts only, whatever
the sealed score. Acting, likeness, anatomy, understanding,
engine/downstream quality: not claimed. Owner eye UNJUDGED.

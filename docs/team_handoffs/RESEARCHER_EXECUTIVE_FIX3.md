# RESEARCHER — Executive fix3 diagnosis (Step 5, after fix2 PARTIAL)

Role: researcher/diagnoser only. No code edited, no exam scored,
no sealed instance inspected. Sources: fix2/fix1 result docs,
reviewer handoffs (fix, fix2), researcher Step 5 connection map,
`src/uai/newborn/executive.py`, `executive_json.py`,
`examples/executive_fix2/report.json`, fix2 builder/protocol
(status semantics §4.3 via fix protocol + grammar).
Labels: OBSERVED = in code/report read; INFERRED = diagnosis;
UNKNOWN = not established. Burned sets: no retune/rescore.
Solar idea: parked, not used here.

## Short plain card

> She does not abstain too much everywhere. She abstains
> correctly when she must (recall 1.0, zero tainted goals run).
> The loss is after engine failures: recovery stops early —
> one try per engine, no cheaper-tier fallback try, verifier
> gets no retry — and then one blocked goal can turn the
> whole task ABSTAIN, so one failure is counted as several
> false abstains. The UNKNOWN ledger miss is a bookkeeping
> split: the ledger lists UNKNOWN effects with different
> logic than the blocked-goal reasons, so overlapping causes
> can disagree. Fix recovery and bookkeeping; do not loosen
> UNKNOWN, packet, or hard-law blocking.

## 1. What fix2 actually failed (OBSERVED)

- 231/240, families 38/37/40/39/40/37 (all pass), zero hard
  violations, C1–C8 margins pass, invariance 240/240 both,
  connection actions 24/24 (field level scorer-asserted,
  reviewer downgrade), F4 winner 39/40, de-escalation 28/31,
  UNKNOWN taint 74 tainted mandatory goals, 0 executed,
  independent branches 20/22.
- Failed, each by one unit: abstain precision 198/209 =
  0.9474 (bar ≥0.95, FP 11 where ≤10 allowed), recall 1.0;
  UNKNOWN ledger 62/63 (bar 100%).
- 9 task failures. Four are `ABSTAIN != PARTIAL` (whole-task
  abstain where partial execution was correct), in failure
  sub-cases; report states the abstain-precision FP source is
  "from failures only". Four more are executed-set +
  ledger-blocked mismatch with status correct. One is the
  UNKNOWN-ledger mismatch alone (executed/status correct).
- Task-level abstain (measured, not gated): FP 4 = the four
  whole-task abstains. Goal-level FP 11 > 4, so false
  abstention is amplified per goal inside tasks, not only
  one-goal-per-task. Which exact code path fired in each
  burned task is UNKNOWN by design — this diagnosis is from
  code paths + aggregate shape, and every direction below is
  a general rule with a dev falsification test, not a patch
  aimed at a burned instance.

## 2. Connection map (what the executive is wired to)

```
visible task JSON ──> executive_json.Solver  (exam surface)
  goals/engines/constraints/slots/budget/edit
  ├─ _base_blocked: packet / UNKNOWN slot / no-capable /
  │    missing-dep / cycle / hard-law + transitive taint
  ├─ exact-ish constraint subset search (kept/losers/equal)
  ├─ stub loop: attempt -> PASS/UNDERTIERED/ENGINE_FAIL/
  │    CAPABILITY_MISMATCH -> escalate/reroute/de-escalate/block
  └─ final PLAN|PARTIAL|ABSTAIN|STOP + nodes + ledger + trace

connection_case ──> adapter in executive_json.py
  disclosed fields -> PurposePacket + Record fixtures
  -> executive.newborn_route (real servants, unchanged)
       contracts PurposePacket/Unknown/Ledger/Chunk
       core.choose_chunk + SAFE_WARP_PX (direction from chunks)
       representation.Record (read-only; visual slot unread)
       world.consistency + world.observe (tracker only)
  -> A1 connection_result

executive.route_task / edit_plan (generic surface, tests)
  Task -> Plan; priority conflicts, UNKNOWN taint, budget
  degrade/drop-preference, local edit hash-identical reuse.
  Not the scored JSON path; must not silently diverge in
  status/ledger semantics from it.
```

Servant bounds carried, unchanged by fix3: PURPOSE packet is
owner-confirmed and hash-bound, executive never authors/widens
it; representation is a read-only notebook, Unknown slots are
never filled; world model is tracker only, `predict`
quarantined (Step 2 FAIL); practise is offline scheduling
only, never online generation (Step 3 not established);
recorded chunks supply direction, tolerance never relaxed;
hello = greeting wave by owner ruling, no silent dictionary
merge; bow practise-only / material-insufficient; dance/sit
packet-less abstain. Choosing only; acting/likeness/anatomy
UNKNOWN; owner eye UNJUDGED.

## 3. Diagnosis A — false abstains: recovery stops early, status amplifies

### 3.1 The amplifier (OBSERVED code, INFERRED effect)

Status rules themselves follow §4.3 and must not be "fixed"
away: ABSTAIN is correct when every mandatory goal is truly
blocked, or `all_or_nothing` and any mandatory goal is
blocked. The FP damage is upstream + amplification:

- `solve()` early `abstain_all` (executive_json.py:760):
  equal-conflict, budget-blocked shape, all-mandatory
  base-blocked, or all-or-nothing + any mandatory
  base-blocked → ABSTAIN, every mandatory goal named blocked,
  zero attempts. One false upstream block here converts every
  should-execute mandatory goal in the task into an FP.
- Final path (:1003–1028): all-or-nothing + any mandatory
  unexecuted → ABSTAIN with executed nodes discarded; no
  mandatory executed → ABSTAIN. A single genuinely-or-falsely
  blocked mandatory goal therefore either discards successful
  independent work (all-or-nothing) or, when recovery failed
  for the rest, names the whole task abstain.
- Goal-level scoring counts each unexecuted mandatory goal,
  so whole-task abstain is the multiplier that turns a small
  recovery shortfall into FP 11 against a ≤10 allowance.
  Fix direction is never "emit PARTIAL anyway" — that would
  break §4.3, ledger-blocked truth, and recall. Fix is:
  fewer goals falsely blocked upstream, so PARTIAL/PLAN is
  earned by execution.

### 3.2 Recovery exploration is narrower than the protocol allows (OBSERVED)

Protocol §4.4: on `ENGINE_FAIL` reroute to a capable
fallback; same (engine, goal) failing twice → no third
attempt on that pair; retries per goal ≤ `retry_cap` (6 in
grammar); total calls ≤ `step_cap`. Blocked (§4.3) requires
attempts fail "with no capable fallback within retry cap";
grammar: "every capable constraint-satisfying engine
*persistently* fails". Transient vs persistent is
indistinguishable at first failure. Against that, `run_goal`
(:829–912):

1. **One attempt per candidate; retry only if sole candidate**
   (:904). With ≥2 candidates each failing a first attempt
   transiently, the goal blocks `engine_fail_no_fallback`
   although a second attempt on an already-tried pair is
   protocol-legal and `retry_cap` is unspent. This is the
   clearest eager-abstain path in failure sub-cases
   (persistent-failure / failure-nofallback shapes are where
   the ABSTAIN≠PARTIAL failures sit). INFERRED as a leading
   cause; dev test in §6 decides.
2. **No tier degrade on reroute/retry.** Tier is set from the
   signal start (tier 2 on conflict/UNKNOWN) or raised on
   `UNDERTIERED`, and never lowered after `ENGINE_FAIL`,
   which carries no tier information. The budget guard
   (`spent + price + reserve > budget: break`) then abandons
   remaining candidates at the expensive tier although a
   tier-1 fallback attempt — legal, and informative
   (`UNDERTIERED` would prove tier need) — was never tried.
   Signal tier also persists across failures: de-escalation
   fires only after a clean tier≥2 PASS, so a failure-first
   task keeps paying tier-2 prices/probe charges, eating the
   budget slack (solvable budgets are ≥1.10× reference cost)
   until later independent goals budget-block. Failure tasks
   are exactly where FP concentrated.
3. **Reserve guard is static and over-conservative.**
   `reserve` is computed once per goal (:848) as cheapest
   tier-1 cost of remaining required goals + pending
   verifiers, then compared against full PASS price of the
   current attempt. It is not recomputed as outcomes land
   (goals block, verifiers resolve, dependents taint), and it
   reserves verifier cost for goals that may never execute.
   Before blocking for budget, the code does not try the
   cheapest legal exploration (lower tier, cheaper candidate
   at attempted tier). A budget block should be the last
   resort after degrade options (§4.3: "budget cannot fund it
   after preference goals are dropped and tiers degraded"),
   not the first guard trip.
4. **Verifier failure withdraws goal + dependents, with the
   weakest recovery** (:936–991): one attempt per verifier
   candidate, no sole-engine retry (asymmetry vs main goals),
   `UNDERTIERED` breaks with no reroute, budget break with no
   cheaper option. A transient verifier failure thus blocks a
   mandatory goal that itself PASSed, taints dependents, and
   can flip PARTIAL→ABSTAIN. Same bounded-retry rule should
   govern verifier `ENGINE_FAIL` pairs.
5. **Attempt-budget starvation is unguarded.** Cost has a
   reserve; `step_cap`/`retry_cap` do not. Early goals can
   spend attempts (signal tier probes, reroutes) until a
   later independent goal breaks on cap with `tried` empty
   and is mislabelled `budget`. Any added retries (fix 1)
   make this worse unless attempts are reserved per remaining
   required goal + verifier, like cost.
6. **Feasibility/schedule search is cheapest-assignment only.**
   `_specs_for`/`_feasible` (:390/:445) test a constraint
   subset using only the cheapest candidate engine per goal
   (tier-1 duration), and `_final_nodes` (:1030) places only
   the already-chosen engine/tier, dropping optional nodes
   then placing ignoring deadlines. A subset judged
   infeasible (→ loser dropped, or false equal-conflict →
   whole-task ABSTAIN) or a PASSed goal judged
   schedule-infeasible might be feasible under another
   capable engine assignment (capacity/duration differ by
   engine). "Exact subset search" is exact over subsets, not
   over assignments — disclosed duration assumption in the
   builder doc covers duration, not engine choice. This is a
   plausible contributor to the executed-set mismatches with
   correct status, and a rarer whole-abstain trigger via
   false equal-conflict. Lower confidence than 1–4; dev
   shapes must prove or refute it before builder spends on
   assignment search.

Checked and refuted as primary causes: `UNDERTIERED` at
`max_tier` cap blocking without reroute is correct if
required tier is a goal property (cap < required ⇒ blocked
§4.3); rerouting same-tier would waste probes. Base-blocked
reasons (packet/UNKNOWN/no-capable/hard-law/cycle) match
§4.3 and recall 1.0 / taint 0-executed say they are not
under-blocking; there is no evidence they over-block except
through 6. Preference-goal handling is excluded from FP by
definition. One semantics gap to clarify in protocol v3, not
to exploit: §4.3 PARTIAL = "at least one goal executed" vs
code requiring a mandatory execution before optional goals
run — executing preference goals to relabel ABSTAIN as
PARTIAL would be gaming; builder must not do it unless the
protocol explicitly defines that status.

## 4. Diagnosis B — UNKNOWN ledger: two attribution logics diverge

OBSERVED: taint execution is correct (74 tainted mandatory,
0 executed; independent branches 20/22). The one miss is
ledger-only, status/executed correct. Code has two separate
computations that can disagree:

- `_base_blocked` (:203) assigns each goal ONE reason by
  elif order: packet_absent → unknown_slot → no_capable →
  missing_dependency, then hard_law, then depends_blocked.
- `_unknown_ledger` (:654) independently recomputes, per
  UNKNOWN slot, direct slot-dep goals + transitive
  dependents, intersected with mandatory goals, with slot
  provenance echoed. It ignores competing causes, optional
  goals, and slot declaration gaps.

General divergence shapes (any one suffices; which fired is
UNKNOWN and must not be chased in the burned set):

1. **Competing cause overlap.** A goal both packet-absent
   (or no-capable / hard-law) and UNKNOWN-dependent is
   reasoned `packet_absent` in blocked_goals but listed as
   UNKNOWN-blocked in unknown_slots — or vice versa under an
   oracle that attributes root cause only. Overlays compose
   in the grammar, so overlaps are expected shapes, not
   edge cases.
2. **Multiple UNKNOWN slots, one goal.** Each slot lists the
   full transitive hit set; an oracle attributing each
   blocked goal to one slot (or to the union once) mismatches
   the per-slot duplication.
3. **Optional/preference goals dropped.** `hit & mandatory`
   silently omits tainted preference goals and UNKNOWNs that
   block only preference goals (listed with empty
   blocked_goal_ids, same as truly irrelevant UNKNOWNs).
   §4.5 says ledger names "every UNKNOWN slot and what it
   blocked" without the mandatory-only qualifier the builder
   doc assumed.
4. **Declaration gaps.** Ledger iterates declared
   `state_slots` only; a slot referenced in `goal_slot_deps`
   but undeclared never appears (and `_base_blocked` treats
   missing slot as not-UNKNOWN). Duplicate slot_ids collapse
   in the dict. Either drops an entry while execution stays
   correct via other blocks — matching the observed
   ledger-only miss shape.
5. **Irrelevant UNKNOWN inclusion.** Every UNKNOWN slot is
   listed, empty list if it blocks no mandatory goal. If the
   oracle omits irrelevant slots (or expects them), inclusion
   policy alone mismatches. Builder chose inclusion; protocol
   never pinned it.

Root cause, general: ledger is recomputed beside the
decision instead of emitted from the same taint graph that
blocked the goals, and the attribution rule (all-cause
transitive vs root-cause, mandatory-only vs all goals,
include-irrelevant vs omit) was never defined in protocol.
That is a specification + single-source-of-truth defect, not
a taint defect. Do not touch taint execution to fix it.

## 5. Fix directions (general rules only)

For builder, in priority order; each is a rule over visible
fields + outcomes, keyed to no task/family/ID/order:

1. **Bounded second pass on ENGINE_FAIL.** After every
   capable candidate has failed once, retry ENGINE_FAIL pairs
   in canonical candidate order, at most 2 attempts per
   (engine, goal) pair, within retry_cap/step_cap/budget
   reserve. Never retry CAPABILITY_MISMATCH pairs (capability
   fact, not transient), never a third attempt on a pair.
   Persistent failure still blocks — after the bounded pass,
   with reason naming persistent exhaustion. Same rule for
   verifier ENGINE_FAIL pairs.
2. **Degrade before budget-block.** Before any goal blocks
   for budget, exhaust cheaper legal exploration: fallback/
   retry at tier 1 when tier need is unproven for that goal
   (no UNDERTIERED seen), candidates ordered by price at
   attempted tier. Recompute reserve after every outcome;
   reserve only for still-required, still-executable goals
   and their pending verifiers. Budget-block reason only
   when cheapest exploration + recomputed reserve exceeds
   budget. Keep signal start-tier and A3 de-escalation trace
   semantics; lowering after ENGINE_FAIL must be traced as
   budget degrade, not claimed as de-escalation.
3. **Attempt reserve.** Mirror cost reserve for step_cap:
   before spending a retry/probe attempt, reserve ≥1 attempt
   for each remaining required goal and pending verifier.
   Cap-blocked goals get a truthful reason, never `budget`.
4. **Single taint graph for ledger.** Compute UNKNOWN taint
   once (slot → direct goals → transitive dependents, with
   competing-cause flags), drive base_blocked reasons,
   blocked_goals, and unknown_slots from it so they cannot
   diverge. Ledger every UNKNOWN slot that is declared OR
   referenced in goal_slot_deps; duplicate slot_ids are a
   visible-input defect to name, not collapse silently.
   Attribution policy itself must come from protocol v3
   (see §7) — builder implements the stated policy, does not
   guess the checker.
5. **Assignment-aware feasibility, only if dev proves the
   gap.** If synthetic shapes show cheapest-only feasibility
   dropping a keepable constraint / false equal-conflict /
   schedule-infeasible PASSed goal, extend feasibility and
   final placement to search capable-engine assignments
   (bounded, disclosed cap) before declaring infeasible.
   If dev cannot produce the shape under grammar ranges,
   record it as a bounded assumption and spend nothing.
6. **No status gaming.** ABSTAIN/PARTIAL/PLAN derivation
   stays §4.3. Improvement must arrive as more mandatory
   goals genuinely executed (PARTIAL earned), never as
   relabelling, preference execution, or naming fewer blocked
   goals than truly unexecuted.

## 6. What builder must prove on dev (not the burned exam)

New synthetic shapes built from protocol/grammar semantics +
dev60 as regression only (labelled burned-for-exam, never as
exam evidence). Each shape: expected status/executed/blocked/
ledger stated before running; shuffle + rename invariance on
every shape; traced cost and attempt counts reported.

Abstain/recovery matrix:
- Transient failure on every candidate's first attempt,
  ≥2 candidates → goal executes on bounded second pass;
  PARTIAL/PLAN earned. Persistent failure on every candidate
  → goal blocks after ≤2 attempts/pair, dependents block,
  independent branch executes, PARTIAL (not ABSTAIN) when an
  independent mandatory goal executes.
- Sole-engine transient (existing behaviour preserved);
  CAPABILITY_MISMATCH never retried; no pair attempted 3×;
  retry_cap/step_cap never exceeded, including verifier
  attempts in the count.
- Failure-first under signal + tight budget: tier degrade on
  fallback fits budget and executes, or blocks with truthful
  budget reason after cheapest exploration; later independent
  goals not starved (cost + attempt reserve both shown).
- Verifier transient failure (sole and multi-candidate) →
  goal + dependents survive; verifier persistent failure →
  withdrawal still correct and ledgered.
- All-or-nothing + one truly blocked mandatory → ABSTAIN,
  all mandatory named blocked (semantics preserved, not
  weakened); all-mandatory truly blocked → ABSTAIN; equal
  conflict → ABSTAIN with winner null. Recall guards: packet-
  absent, UNKNOWN-tainted, hard-law, forbidden-class goals
  still never execute (FN must stay 0-shaped on dev).
- Assignment shapes for direction 5: cheapest engine
  capacity/duration-infeasible, alternative capable engine
  feasible → constraint kept / goal scheduled; or proof the
  shape cannot occur under grammar ranges, recorded as bound.
- Cost discipline: added probes bounded and reported per
  shape; easy/hard cost shape and de-escalation trace
  (clean tier≥2 PASS → next goal lower) still fire; no
  unsignalled tier>1 start introduced by retry logic.

UNKNOWN ledger matrix (against protocol v3 attribution rule,
once stated): UNKNOWN + packet-absent overlap; UNKNOWN +
no-capable overlap; two UNKNOWN slots hitting one goal;
UNKNOWN → preference goal → mandatory dependent; UNKNOWN
blocking only preference goals; irrelevant UNKNOWN;
referenced-but-undeclared slot; duplicate slot_id; UNKNOWN
blocks-all. For each: unknown_slots, blocked_goals reasons,
executed set, and status mutually consistent from the one
taint graph; tainted mandatory goals never execute;
independent branches proceed.

Regression: dev60 family counts, existing
`tests/test_executive.py`, connection adapter self-test
(14 kinds, visual-swap route identity), F3 locality
hash-identical reuse — all reported with the change, plus
capacity disclosure updated (new rules counted, caps stated).

## 7. Protocol v3 clarifications needed before builder freeze

Researcher recommendation to verifier/owner; builder must
not invent these:

1. UNKNOWN ledger attribution: all-cause transitive vs
   root-cause only; mandatory-only vs all blocked goals;
   include vs omit irrelevant UNKNOWN slots; per-slot
   duplication when slots overlap; referenced-undeclared and
   duplicate slot handling.
2. PARTIAL definition when only preference goals execute and
   every mandatory goal is blocked.
3. Report completeness (reviewer fix2 downgrades): count
   only gated bars; record connection response fields, not
   only actions; per-bar detail for budget/termination/retry
   bars; external anchor for freeze manifest so independence
   is established, not merely consistent.
4. New protocol version + fresh seed for any next scoring;
   fix2 set burned, no retune/rescore. Bars unchanged unless
   owner rules otherwise — precision 0.95 / ledger 100% are
   not to be lowered to fit the builder.

## 8. Risks

- **Cost/budget regression.** Second-pass retries and tier
  probes spend traced cost; persistent-failure tasks pay up
  to 2× probe charges per pair. Could break budget
  compliance, easy/hard ratio, C2/C3/C5 cost margins, or
  de-escalation pool behaviour if retries disturb trace
  order. Mitigation is the reserve guards + dev cost shapes;
  kill criterion: any dev shape where recovery spending
  starves a later required goal that previously executed.
- **Recall/taint regression.** Any change that executes a
  goal previously blocked must prove the block was false
  (transient failure, budget degrade), never that blocking
  was loosened. UNKNOWN/packet/hard-law/forbidden paths are
  untouched; FN 0 and taint 0-executed are the guards.
- **C8/termination.** More attempts per goal approaches
  retry/step caps; attempt reserve is required, and
  persistent shapes must still terminate inside caps.
- **Assignment search blow-up.** Direction 5 expands search
  space; only with disclosed caps and dev proof of need.
- **Ledger policy guess.** Implementing attribution before
  protocol v3 states it repeats the fix1 connection-field
  error: scoring an undisclosed expectation. Sequence:
  protocol states policy → dev shapes encode it → builder
  implements → freeze.
- **Overfitting by diagnosis.** These directions come from
  aggregate failure shape + code reading. If dev shapes
  refute a direction (e.g. transient-all-candidates cannot
  occur under grammar failure overlays), drop it and record
  the refutation; do not keep it as insurance.

## 9. Three-ways check (modder v4; v5 crucible as shadow)

- Meta-cognition: assumption named — "abstain precision fail
  = too cautious overall" is refuted by recall 1.0 and
  failure-only FP source. Measurement (goal-level FP) is not
  the thing (whole-task status); the multiplier between them
  is the diagnosis. What would change my mind: dev shapes
  showing recovery already exhausts protocol-legal attempts
  before blocking.
- Paradoxical-cognitive: abstain-over-invention vs
  independent-branches-proceed, both standing laws. Mechanism
  holding both: block only the failed/tainted branch after
  bounded recovery, execute the rest, ledger both. Precision
  vs recall is not a trade to spend: recall margin must not
  be bought by executing tainted goals.
- Asymmetry: checker knows transient vs persistent and the
  oracle blocked set; executive sees one indistinguishable
  failure. Stored: outcome history. Discarded today: second
  attempt on a pair, tier-at-failure information, reserve
  recomputation, competing-cause flags in ledger. Judge
  asymmetry: one blocked goal can cost many FP goals via
  whole-task ABSTAIN, so recovery completeness is worth more
  than its probe cost — bounded by caps and reserves.
- Crucible shadow (v5, not governing): driving belief "more
  retries fix precision" counter-argued by cost/starvation
  risks above; kill criteria are the dev shapes in §6. A
  direction that produces no behaviour delta on dev is a
  failed transformation, counted, not reported as progress.

## 10. Must not change

Priority order user>project>validity>physics_artistic>
preference; hard-law wins; forbidden classes never routed;
packet-absent/invalid blocks; UNKNOWN taint blocks
transitively and independent branches proceed; equal-priority
irreconcilable → ABSTAIN winner null; all-or-nothing and
all-blocked ABSTAIN semantics; user_stop → STOP zero attempts;
canonicalisation/invariance (no ID/order/family keying);
F3 affected closure + hash-identical reuse; signal definition
and temporal de-escalation trace; budget/retry/step caps as
hard limits; connection adapter wiring to real servants with
visual slot unread and predict unused; practise schedule-only;
claim ceiling (choosing only, owner eye UNJUDGED, Step 6 not
earned until a fresh sealed PASS under a new protocol).

Bottom line: fix2 is one recovery rule and one bookkeeping
rule short, not one idea short. Bounded retry + degrade-
before-budget-block + attempt reserve address the FP
amplifier without touching blocking truth; single-taint-graph
ledger + protocol-stated attribution address the 62/63.
Prove each on synthetic dev shapes first; anything dev
refutes gets dropped, and the next exam is a new protocol
version with a fresh seed.

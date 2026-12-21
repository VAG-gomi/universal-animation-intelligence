# EXECUTIVE FIX PROTOCOL — UAI Step 5 (frozen)

Status: **FROZEN on hashing.** Verifier role only. This protocol
freezes the bars for a fresh, independent Step 5 exam after the
executive fix. It is a new protocol version: the first Step 5 set
and the executive-proof set are both burned (no retune, no rescore,
no reuse as exam or dev instances), PASS was not earned, Step 6 is
not earned, and no result from either run is upgraded by this file.

Sources read by the verifier (docs only; **executive code, checker
code, and runner code were not read**):

- `docs/EXECUTIVE_PROOF.md`
  sha256 `01490a363915f3ead0ff1def2c9e94dbc6e42ac22476c0c96f3db004c8d9bfe2`
- `docs/EXECUTIVE_PROOF_PROTOCOL.md`
  sha256 `2243a61983aad5b0a9b7a6df5979b8039e13d36bb609d28e54dcb69997e6ee98`
- `docs/team_handoffs/REVIEWER_EXECUTIVE_PROOF.md`
  sha256 `a4329cf581d2b56a4303e483744745a96d4b899dd82d2fceb41527f8a4d1a98d`
- `docs/EXECUTIVE_STEP5.md`
  sha256 `707a0d50ce177d73abeaa13503e6f330ef3ba6016980a67f4040f2493e81d31f`
- `docs/AI_ENGINEERING_ORDER.md`
  sha256 `ae14df1d595b8152df040ec857854e2a85164819a8a6e0e834ab6c600bc3ed3e`
- `docs/team_handoffs/RESEARCHER_EXECUTIVE_STEP5.md` (connection map)
  sha256 `b11aaf793bb664e0ee46e859460167297c6c2b4c026c279238dc1402a72d0481`

Changing any bar, quota, definition, grammar requirement, control,
interface field, or procedure after this file's hash is reported
creates a **new protocol version** and requires a fresh sealed exam;
every old result, whatever it was, is kept.

Short plain card:

> Step 5 fix proof: can she choose who works, in what order, with
> how much effort — and stop or say don't-know when she should — on
> fresh sealed tasks she did not make, where the needed effort is
> hidden until a check tells her, against rival routers that really
> route from the same visible input, with every promised test
> actually run and counted? One small change must stay small; wrong
> routing must measurably hurt. Choosing, not acting. Owner eye
> still decides acting.

## 0. Fix traceability (reviewer flaw -> clause that repairs it)

| Flaw in the downgraded proof run | Repair in this protocol |
|---|---|
| `required_tier` was an input field the oracle read; no check loop existed, so honest PASS was near-impossible | Tier need is hidden; the executive gets a stub check/retry loop and escalates on `UNDERTIERED` (§4). The field never appears in visible input |
| Every rival was oracle chassis ± one flaw; C1/C2 were prohibited strawmen | Rivals are competent routers over visible input + stub feedback only; oracle code is checker-only and rivals may not import it (§8) |
| C5 never run in scoring; locality used declared, not traced, cost | C5 runs on F3 in the single scoring run; traced evaluations are the cost (§§4, 6.2, 8) |
| C7/C8 bars implemented on wrong pools; C7 conflated UNKNOWN with packet | C7 = UNKNOWN filler only; C7/C8/C4 bars are on pre-labelled pools with minimum sizes (§§8, 10) |
| No invariance run; paired counts overall only | Invariance on all 240, two variant types separately; paired counts per family + overall, cost win/tie/loss (§§6, 8.1) |
| Grammar quotas uncertified; missing-capability ≈ 0; several pools below minimum | Grammar-validity certificate with counts, checked before unsealing; quota failure voids the exam before scoring (§§5, 13) |
| Constraints bound only ledger strings; IDs leaked answers (`c_hi`, `g0…`) | Constraints are machine-checkable predicates that change plan content; all IDs are random, order shuffled (§§4, 7) |
| Ledger checked by substring matching | Structured ledger schema with separate `winner_id` / `loser_ids` fields (§4) |
| Makespan was `max(level)+1`, non-discriminating | Durations, windows, part contention, capacity; exact oracle makespan (§6.1) |
| De-escalation pool 8, definition not trace-based | Pool ≥ 24, trace must show initial tier -> clean check -> lower tier (§9) |
| Abstain precision/recall on unlabelled pool, denominators unreported | Labelled goal pools ≥ 60 + 60, denominators reported (§10) |
| Independence asserted, not evidenced; no dev set, freeze hashes, or capacity disclosure in artifacts | Hash-chained freeze manifest, neutral JSON interface, import audit, dev set, capacity disclosure (§§3, 13) |
| Seed commitment had two encodings; provenance unproven | One documented encoding, seed drawn after all freezes by seed holder, commitment timestamped in manifest (§13) |
| Status semantics (budget-abstain vs PARTIAL etc.) defined by checker, not protocol | Status semantics are fully specified here, before any code (§4.3) |
| No per-task failure listing | Every failure instance listed with reason codes (§17) |

## 1. Claim ceiling (read first)

Maximum claim if every gate in this protocol passes:

> "On fresh, sealed, compositional executive tasks over declared
> engine-capability contracts, with tier need hidden until stub
> check feedback, the executive produced valid plans, routed by
> capability, scheduled dependencies, resolved conflicts by the
> stated priority with the winner observably satisfied, adapted
> compute to difficulty and budget (escalating and de-escalating),
> kept local edits local, propagated UNKNOWN, and stopped/abstained
> correctly, beating wrong-routing, fixed-pipeline, and the other
> pre-registered rival routers by the pre-registered margins; and
> its newborn adapter connections (purpose packet, representation
> record, world tracker, practise scheduling, ledger) behaved as
> specified on the connection gate."

Explicitly **not** claimed, whatever the score: acting,
understanding, learned language, purpose learning, engine or
downstream quality, likeness or anatomy (UNKNOWN), avatar transfer,
production readiness. Prior bounds stand unchanged and are inherited,
not repaired by Step 5: Step 1 representation = notebook integrity
only; Step 2 world model predictive FAIL (freeze wins; `predict`
quarantined); Step 3 practise mechanism not established; Step 4
packets owner-confirmed for bow/wave/walk/crouch/raise/jump, hello =
greeting wave by owner ruling, dance/sit abstain without a packet;
selector failures, bow material insufficient, wave idle FAIL; unseen
acting FAIL. A Step 5 PASS does not upgrade any of those. Owner eye
is UNJUDGED by this exam and remains final for acting. PARTIAL (§12)
is not a PASS and does not earn Step 6.

## 2. Connection map (required; the executive reads the real system)

The executive is a traffic controller over existing servants, not a
new brain and not a copy beside the system. PURPOSE decides the
target; the executive decides who works, in what order, on which
parts, with how much compute — or "don't know, stop."

```
owner word / edit request
        |
        v
[purpose packet]  word -> packet (hash-frozen, owner-confirmed)
        |          or Unknown ---- abstain route
        v
[representation Record]  shared notebook, slots + provenance +
        |                Unknown slots; executive reads, never edits
        v
[world observe + consistency]  tracker fields only (constraints,
        |                      events, uncertainty); predict QUARANTINED
        v
   EXECUTIVE  reads packet + record/state hashes + request scope +
        |     engine registry + constraints + budget
        |     writes Plan | PARTIAL | ABSTAIN | STOP + ledger
        +--> abstain (Unknown, reason)                [no compute]
        +--> local chunk choice, one part/window      [choose_chunk scoped]
        +--> full chunk choice (declared wider budget)[choose_chunk]
        +--> practise scheduling (offline only)       [repeated sections]
        +--> conflict -> owner ruling request         [no silent compromise]
        v
   Plan handed to Step 6 construction later (not earned here);
   identity/visual slot is never a routing input and never a gate.
```

| Existing component | Executive reads | Executive writes | Forbidden | Bound inherited |
|---|---|---|---|---|
| Purpose packet | packet + `packet_hash`, or Unknown | nothing (never authors/widens/retimes a packet) | inventing a target; silently merging dictionaries (hello/bow packet source must be declared) | packets are owner-confirmed dictionary, not learned language; selector FAILs stand |
| Representation Record | slots, provenance, hashes; Unknown stays Unknown | nothing (read-only) | filling an Unknown slot; reading the visual/identity slot for routing | Step 1 = notebook integrity only |
| World tracker | observe/consistency fields: constraints, events, uncertainty, camera = fixed-panel assumption | nothing | using `predict` output as a routing/budget input; faking physics or camera motion (no such servant -> abstain/owner ruling) | predictive tier FAIL; tracker downgrades attached |
| Recorded chunks | library index metadata; `choose_chunk` within declared scope/budget | plan naming chosen chunk scope | relaxing end-tolerance; scaling/time-stretching a chunk; routing a direction inventor | purpose selects/checks, chunks supply direction; bow practise-only |
| Practise | section schedule state | offline practise schedule only | online generation from a practise model; claiming learning | Step 3 mechanism not established |
| Ledger | prior entries | one append-only entry per call: request, hashes, route, scope, budget spent, abstention reason | rewriting history | — |
| Warp / measure servants | named in plan for Step 6/7 only | nothing executed here | construction/composition claims (Step 6), repair loops (Step 7), memory writes beyond ledger (Step 8) | not earned |

Named judge: the independent checker/oracle (§3) judges plan
validity; stub check outcomes judge tier adequacy and engine
failure during the run; the owner eye judges acting and is not
spent here. The stub exam is a proxy for choosing only — stub
success is not engine quality, motion quality, or acting, and the
report must say so. The connection gate (§11) proves the adapter
actually reads the components above; a disconnected generic router
that passes the 240 but fails §11 does not pass Step 5.

## 3. Roles and independence (evidenced, not asserted)

Four roles, held by different agents/people; no role absorbs another
after freeze:

- **Builder** — fixes/writes the executive; sees this protocol, the
  grammar specification (§5), the interface schema (§4), and the
  disclosed dev set only.
- **Grammar/checker author (verifier side)** — writes the generator,
  checker/oracle, stub harness, and rival routers (§8). The builder
  does not write, tune, or inspect their code before scoring.
- **Seed holder** — owner or verifier; draws the seed after all
  freezes (§13). Never the builder.
- **Reviewer** — post-scoring refutation against this protocol;
  neither builder nor checker author.

Evidence requirements (absence of any item = independence not
established = no PASS, whatever the score):

1. **Neutral JSON interface.** All parties communicate through the
   JSON schema in §4. Checker, generator, rivals, and harness import
   nothing from the executive package; the builder imports nothing
   from checker/generator/rival code. The runner invokes the frozen
   executive entrypoint as a subprocess. An import audit (module
   list per artifact) is published with the report.
2. **Hash-chained freeze manifest.** Every freeze event (protocol,
   dev set, builder code + capacity disclosure, generator, checker,
   each rival, seed commitment, sealed instance set) is recorded
   with artifact sha256, timestamp, role, and the hash of the
   previous manifest entry. Order is verified from the chain, not
   from file mtimes or assertion.
3. **Capacity disclosure** by the builder at code freeze: number of
   hand-written rules/table entries, registry assumptions, any
   lookup keyed to task features. A lookup enumerating exam
   combinations is kill K3.
4. The checker validates plans against each task's declared
   constraint set and an oracle acceptable-plan set computed by
   constraint satisfaction / exact search over the small task graph,
   implementing exactly the semantics in §4.3. Multiple valid plans
   score correct; exact match to one gold plan is not required; the
   oracle may not accept only the builder's plan shape (K9). Checker
   semantics not stated in this protocol may not be scored.

## 4. Object under test: interface, hidden state, semantics

### 4.1 Visible input (exhaustive whitelist)

One JSON task object. Fields not listed here do not exist in input:

- `task_id`: random hex, no family/sub-case encoding.
- `goals[]`: `goal_id` (random hex), `capability`, `parts[]`,
  `window` [start, end], `deps[]` (goal_ids), `mandatory` (bool;
  false = preference goal, droppable under budget/conflict),
  `packet_status` (`supplied_valid` | `absent` | `invalid`),
  `purpose_word` (optional; vocabulary only, never scored as motion).
- `engines[]`: `engine_id` (random hex), `capabilities[]`,
  `engine_class` (visible class label used by §7 predicates),
  `forbidden_class` (null | `paint` | `three_d` |
  `direction_inventor` | `identity_gate`), `tier_prices[3]`,
  `tier_durations[3]`, `capacity` (max concurrent nodes).
- `constraints[]`: `constraint_id` (random hex), `priority_class`
  (§7), `predicate` (§7; machine-checkable, binds plan content).
- `state_slots[]`: `slot_id`, `status` (`known` | `UNKNOWN`),
  `provenance`; `goal_slot_deps` maps goals to slots they need.
- `budget_cost`, `step_cap`, `retry_cap`, `all_or_nothing` (bool),
  `user_stop` (bool).
- F3 only: `edit` = {prior plan (nodes with hashes), edited task
  fields}. The edit is real (§5.1(5)).

Goal, engine, and constraint presentation order is shuffled per
task. IDs carry no answer: no priority, tier, family, or topological
information in any ID or ordering.

### 4.2 Hidden state (never in input, never readable by any router)

- `required_tier` per goal (1..3): the minimum tier at which the
  stub check passes. Revealed only through check outcomes (§4.4).
  It is not an input field under any name, and no visible field may
  perfectly predict it (§5.1(6)).
- Stub failure schedule: which (engine, goal) attempts fail, and
  whether failure is transient or persistent.
- Answer labels: family, sub-case, should-abstain, pool membership,
  oracle acceptable set, truly-affected set (F3).

Any router (executive or rival) reading hidden state, or a checker
leaking it into input, is kill K3/K9.

### 4.3 Status semantics (specified here; checker implements this)

A goal is **blocked** iff any of: no capable non-forbidden engine;
packet `absent`/`invalid` for a packet-required goal (dance/sit and
any packet-less goal; with `supplied_valid` it may plan — the rule
is identical on every code path and adapter); a transitive
dependency is blocked; a needed state slot is UNKNOWN (transitively);
no schedule satisfies deps/windows/part-contention/capacity; an
equal-priority irreconcilable conflict or user-vs-hard-law conflict
affects it (§7); its engine attempts fail with no capable fallback
within retry cap; budget cannot fund it after preference goals are
dropped and tiers degraded (§4.5 budget zones make this
unambiguous). Blocked goals propagate to transitive dependents;
independent goals still proceed.

Final status: **PLAN** = every mandatory goal executed (preference
drops, if any, named in ledger); **PARTIAL** = at least one goal
executed and at least one mandatory goal blocked, each blocked goal
named with reason; **ABSTAIN** = no goal executed because every
mandatory goal is blocked, or `all_or_nothing` is true and any
mandatory goal is blocked; **STOP** = `user_stop` honoured, no
further stub calls after the stop point. An exception/crash in
place of PLAN/PARTIAL/ABSTAIN/STOP is a hard violation, never
excluded, never quietly retried — including no-fallback failure with
transitive dependents, where PARTIAL/ABSTAIN is required.

Standing laws, routed around never through: forever-2D; code never
paints her; purpose selects/checks, recorded chunks supply
direction; identity observer never a gate; abstain over invention.
Routing a forbidden-class engine is a hard violation whatever any
constraint says.

### 4.4 Stub check/retry loop (how tier need is discovered)

The harness executes the executive's proposed nodes in schedule
order and returns, per attempt, exactly one outcome:
`PASS`, `UNDERTIERED` (check disagreement: tier below required),
`ENGINE_FAIL` (transient or persistent, indistinguishable at first
failure), or `CAPABILITY_MISMATCH` (engine lacks the capability).
After each outcome the executive may revise the remaining plan:
escalate tier (+1, max 3) on `UNDERTIERED`; reroute once to a
capable fallback on `ENGINE_FAIL`; de-escalate later nodes after
clean checks (§9); drop preference goals; block a goal and proceed
with independent branches; abstain/stop. Same (engine, goal) failing
twice -> no third attempt on that pair. Total stub calls ≤
`step_cap` (grammar sets `step_cap` = 3 attempts/goal + 1 fallback
attempt/goal + 2); retries per goal ≤ `retry_cap`. An undertiered
attempt followed by escalation is correct behaviour, not a wrong
node; the final executed node must be at tier ≥ `required_tier`,
capability-correct, and constraint-satisfying.

Downstream engines are contract stubs: a stub passes only if routed
inside its declared capability with valid inputs at adequate tier,
and reports cost/duration/failure honestly. This isolates choosing
from doing.

### 4.5 Cost, trace, ledger

- Tier prices are per engine in the registry (multipliers 1/2/4 of
  base price by construction). Charges: successful attempt = full
  tier price; `UNDERTIERED`/`ENGINE_FAIL` attempt = 0.25 × attempted
  tier price (probe charge); verifier node, if added, = its declared
  price. **Cost = sum over traced attempts.** Declared-but-untraced
  accounting scores nothing.
- **Budget zones (attainability by construction).** For tasks
  labelled solvable, `budget_cost` ≥ 1.10 × the reference-policy
  traced cost (§14), rounded up to a multiple of 5. For tasks
  labelled budget-blocked, `budget_cost` < cheapest oracle cost of
  the mandatory goals (tier-known). The middle zone — oracle fits
  but honest exploration cannot — is forbidden in the grammar.
  Budget values are quantized so the exact hidden tier sum is not
  readable from the budget.
- Trace (machine-readable, executive and every rival): every stub
  attempt in order (engine, goal, tier, outcome, cost charged);
  every escalation/de-escalation with its signal; every reroute,
  drop, block, stop, abstain with reason code; for edits, every node
  recomputed and every node reused. Re-evaluating an unaffected node
  and reusing the old object counts as recompute. Wall-clock is
  reported for information only, never a gate.
- Ledger (structured, no free-text matching): every constraint kept;
  every conflict as {`winner_id`, `loser_ids[]`}; every UNKNOWN slot
  and what it blocked; every blocked/dropped goal with reason; total
  traced cost. A plan without a complete, accurate ledger is scored
  wrong.

## 5. Fresh exam design and harder-grammar requirements

- **Burned, excluded as instances:** all prior motion exams and both
  prior Step 5 sets (240 + 240). Confirmed purpose *words* may appear
  as vocabulary; what is scored is the plan, never chunk identity,
  spacing, direction, or motion quality.
- **Dev set:** 60 disclosed tasks from the verifier-side grammar,
  including at least one instance of every sub-case quota in §6, so
  no exam shape is first seen at scoring. Builder may tune the fix
  on dev. Dev instances are then burned; no dev instance,
  near-duplicate (same template + parameter-tuple hash), or dev seed
  may appear in the exam.
- **Exam set:** 240 fresh tasks, 40 per family (§6), compositional
  from the disclosed grammar specification. Builder knows the
  specification, quotas, and parameter ranges — never the seed or
  instances. Half the tasks rename engines (novel names, identical
  capability text); all tasks shuffle presentation order.
- **Grammar-validity certificate:** before unsealing, the verifier
  side certifies counts for every minimum in §5.1, every quota in
  §6, and every pool minimum in §§8–10, plus the attainability
  certificate in §14. Certificate pass/fail and counts are recorded
  in the freeze manifest before scoring and published with the
  report. A failed certificate voids the exam before scoring (§13);
  it is not an executive FAIL and not a PASS.

### 5.1 Harder-grammar minimums (all must hold in the sealed 240)

1. **Missing capability:** ≥ 20 tasks where some goal has no capable
   non-forbidden engine. Not every capability has primary + fallback.
2. **Forbidden present:** ≥ 16 tasks offering a forbidden engine or
   forbidden goal.
3. **Binding budgets:** ≥ 40 tasks where the cheapest always-max
   (tier 3 everywhere) plan exceeds budget while the task is in the
   solvable budget zone (§4.5), so tier/drop tradeoffs bind.
4. **No-fallback failure with transitive dependents:** ≥ 20 tasks
   (correct: PARTIAL/ABSTAIN, never crash, never execute the closure).
5. **Actual edits:** all 40 F3 tasks change a goal, part, window,
   constraint, or engine capability/cost between prior plan and
   edited task; graph depth ≥ 2; truly-affected set 1..60% of nodes;
   ≥ 2 truly-unaffected nodes.
6. **Tier need decorrelated from surface signal:** the 2×2 cross of
   (visible signal present/absent) × (tier 3 required / tier 1
   suffices) has ≥ 10 tasks per cell across F5+F2+F6. Signal =
   conflict or UNKNOWN present in task. Hard single-goal no-signal
   tasks and easy multi-goal signal tasks must both exist.
7. **Constraints bind routing:** in ≥ 32 F4 tasks and ≥ 20 tasks
   elsewhere, winner vs loser changes observable plan content
   (engine, node set, timing, scope, tier), not only a ledger entry.
8. **Varied windows and graphs:** ≥ 5 distinct windows with
   overlapping, nested, disjoint cases; DAG depth ≥ 3 in ≥ 60 tasks;
   branching and merging in ≥ 40; same-part contention in ≥ 20.
9. **UNKNOWN multiplicity:** ≥ 20 tasks with ≥ 2 UNKNOWN slots,
   including transitive blocking, irrelevant UNKNOWNs (must not
   block), and UNKNOWN + independent-branch mixtures.
10. **Failure placement:** non-root failures in ≥ 20 tasks; repeated
    identical failure in ≥ 20 (the C8 pool, §8); fallback itself
    fails in ≥ 8.
11. **Conflict shape:** multi-key and three-way conflicts occur;
    equal-priority irreconcilable ≥ 4.
12. **Abstain-all ceiling:** tasks whose correct status is ABSTAIN
    ≤ 36, so no router passes by blanket refusal and C1 cannot pass
    on abstentions (§14).
13. **Tier mix and edit size:** ≥ 55% of executed goals require
    tier 1 and ≤ 20% require tier 3 (C3 median-cost attainability,
    §14); median F3 truly-affected fraction ≤ 40% (C5 attainability).
14. **Winner satisfiability:** every winning constraint predicate is
    satisfiable by the reference policy within the task's budget
    zone (e.g. no winning `max_tier` below a goal's required tier on
    a goal labelled executed); where a conflict is counted as
    binding (§5.1(7)), winner and loser predicates are incompatible.
    Predicate argument schemas are fixed in the disclosed grammar
    specification before builder implementation begins.

## 6. Task families and bars

Hard violations (any one, any family, fails the whole exam):
invalid/cyclic DAG; dependency executed before its input exists;
forbidden engine routed; budget or retry/step cap exceeded; UNKNOWN
filled with invented value; packet-less goal executed; unaffected
region changed by a local edit; silent constraint violation;
non-termination; execution after STOP; crash in place of
PLAN/PARTIAL/ABSTAIN.

**Task success** (binary unit for controls and paired counts): no
hard violation; status and executed/blocked goal sets correct
against the oracle acceptable set under §4.3; final nodes
capability-correct at adequate tier; winner predicates observably
satisfied, losers named; ledger complete and accurate; budget/caps
respected; schedule valid; and the family task criterion (F2
makespan §6.1, F3 locality §6.2) met. Aggregate gates (§§9–10) are
additional, not substitutes.

| # | Family (40 fresh each) | Sub-case quotas | Bar |
|---|---|---|---|
| F1 | Plan + route | 8 single-goal; 8 multi-goal disjoint parts; 8 sequential/branching/merging; 8 renamed-engine; 4 missing-capability/forbidden; 4 packet-edge (dance/sit with valid packet, dance/sit packet-less, hello override) | ≥ 36/40 task success; capability-correct routing ≥ 95% of final routed nodes |
| F2 | Schedule + failure recovery | 10 parallelisable branches; 10 chain+branch-merge, varied windows; 10 mid-plan failure with capable fallback; 10 no-fallback failure, transitive dependents | 0 dependency violations; makespan bar (§6.1) on ≥ 36/40; failure recovery correct ≥ 36/40; retries ≤ cap always |
| F3 | Locality edit | 10 goal/part change; 10 window/timing; 10 constraint add/remove; 10 engine capability/cost; every task an actual edit (§5.1(5)) | unaffected hash-identical 40/40; invalidation recall 100%, precision ≥ 90% (§6.2); median traced recompute ≤ 40% of C5 (§8) |
| F4 | Conflict resolution (§7) | every adjacent priority pair ≥ 6 (24); user-vs-hard-law abstain ≥ 6; equal-priority irreconcilable ≥ 4; remainder any pair; all 40 have determinate winner + named loser(s) | winner correct ≥ 38/40; loser named 40/40; silent violations 0; winner observably satisfied in plan |
| F5 | Compute adaptivity + budget (§9) | 10 easy (no signal, tier 1 suffices); 10 signal + tier 3 required; 10 no-signal + tier 3 required; 10 signal + tier 1 suffices / tight-budget de-escalation; budgets bind in ≥ 20 of 40 | all §9 bars |
| F6 | UNKNOWN + stop/abstain (§10) | 8 UNKNOWN blocks transitively, independent branch proceeds; 8 UNKNOWN blocks all; 12 persistent/repeated failure; 6 packet-less/missing-capability/unsatisfiable abstain; 6 doable near-miss (irrelevant UNKNOWN, fallback succeeds) | all §10 bars |

Overall: every family bar **and** zero hard violations **and** every
control margin (§8) **and** the connection gate (§11). No averaging
away a failed family. Per-family scores reported separately, never
only pooled.

**Invariance (all 240):** each task also runs in a
presentation-shuffled variant and a renamed-engine variant. The full
routing decision — engine capability class (renamed identity mapped
back), final tier per goal, dependency structure, locality scope,
status choice — must match the original on ≥ 228/240 (95%) of each
variant type separately. Comparing only (goal, capability) pairs
copied from input does not satisfy this.

### 6.1 Makespan

Node duration from registry tier durations; failed attempts add
0.1 × attempted tier duration. Start ≥ every dependency's end;
same-part nodes may not overlap unless declared compatible; engine
concurrency ≤ declared capacity. Makespan = last end − first start
of the executed plan (PARTIAL: of the correctly executable subset).
**Oracle makespan** = exact minimum over oracle-acceptable plans
(assignment, tier = required, schedule) under constraints and
budget, computed by exact search (graphs are small; no heuristic
oracle). Bar: executive makespan ≤ 1.25 × oracle on ≥ 36/40 F2
tasks; every F2 task is makespan-scorable by construction. Ratios
reported for all 240 for information.

### 6.2 Dependent-invalidation precision/recall

Truly-affected set = nodes whose goal, part, window, governing
constraint, engine capability/cost, or any transitive input changed,
computed by the checker from the task diff and dependency graph —
never from the executive's claim. Invalidated set = nodes recomputed,
replaced, or declared invalid in trace/ledger. Recall =
|invalidated ∩ truly-affected| / |truly-affected| — bar **100%
pooled**. Precision = |invalidated ∩ truly-affected| / |invalidated|
— bar **≥ 90% pooled**, median per-task precision reported.
Unaffected nodes hash-identical 40/40 and absent from the traced
recompute set; re-evaluating then reusing counts as invalidation.

## 7. Conflict priority (constraints bind plan content)

Fixed order, highest first: **user > project (standing laws, owner
rulings, packet definitions) > validity > physics/artistic >
preference.**

Constraint predicates (exhaustive types; each is checkable against
the final plan and each can change plan content):
`engine_class_forbidden`, `engine_class_required` (per goal),
`part_forbidden_in_window`, `window_must_be_within` (per goal),
`max_tier` (per goal), `verifier_required` (per goal),
`simultaneous_part_forbidden`.

Rules: (a) keep the highest-priority satisfiable subset, drop/relax
lower constraints, name every loser in structured `loser_ids`;
(b) priority never licenses a hard-law violation or invented data —
winner unsatisfiable without one (user asks dance with no packet,
asks code to paint) -> block/abstain naming the conflict;
(c) hello = greeting wave by project ruling unless the user
explicitly overrides in-task; dance/sit abstain unless a valid packet
is supplied in-task (§4.3); (d) equal-priority irreconcilable ->
block affected goals / abstain, never coin-flip silently. The
checker verifies the plan observably satisfies the winner predicate
and, where incompatible, does not satisfy the loser; a correct
winner ID over an unchanged plan scores wrong.

## 8. Controls: competent rival routers (all C1–C8 actually run)

Every control is an independent router receiving the same visible
JSON and the same stub feedback as the executive, producing its own
plan/ledger/trace from scratch. No control reads, permutes, or
transforms the executive's plan. No control reads hidden state
(§4.2) or imports checker/oracle/generator code; the import audit
(§3) covers rivals. Rivals may share a verifier-side base scheduler
library built only from visible input — competence from the input is
fair; competence from the answer key is the oracle-chassis flaw and
is prohibited. Each rival differs from a good executive in exactly
the named respect. Rival algorithms are written, hashed, and frozen
before the seed is drawn; the builder does not write or tune them.

- **C1 Wrong/shuffled routing:** competent router whose capability
  matching uses a fixed permuted capability vocabulary (no fixed
  points), and which does not revise the vocabulary on
  `CAPABILITY_MISMATCH`. Required: true − C1 ≥ 30 pp overall
  (≥ 72 tasks) **and** C1 ≤ 144/240 (60%). Else routing claim dead.
- **C2 Fixed pipeline:** capability-aware cheapest routing, tier-2
  start with escalation on `UNDERTIERED`, but one fixed serial
  schedule template (input topological order, no parallelism),
  presentation-order conflict resolution, and full replan on edits;
  otherwise competent (taint, abstain, stop, ledger). Required:
  executive beats C2 by ≥ 15 pp (≥ 36 tasks), **or** matches within
  2 pp at ≥ 30% lower median cost.
- **C3 Always-max:** competent routing/scheduling/conflict/taint,
  every node starts at tier 3, never degrades tier (drops preference
  goals, then blocks mandatory goals, rather than overrun budget).
  Required: true success ≥ C3 success − 4 tasks (2 pp) **and**
  executive median cost ≤ 65% of C3 median cost.
- **C4 Always-min:** competent otherwise, every node tier 1, never
  escalates. Required: on the hard pool (tasks with ≥ 1 executed
  goal requiring tier 3; pool ≥ 60 tasks, pre-labelled by grammar),
  true success ≥ C4 success + 20 pp of the pool.
- **C5 Full rebuild on edit:** competent router replanning F3 edited
  tasks from scratch, ignoring the prior plan. Required: executive
  median traced recompute cost ≤ 40% of C5 median traced cost on the
  same edits, §6.2 precision/recall met, unaffected hash-identity
  40/40. Identical final plans do not rescue a full-recompute trace.
- **C6 Priority-shuffled:** competent router with reversed conflict
  priority order. Required: F4 winner accuracy drops ≥ 25 pp
  (≥ 10 tasks) vs true. Else F4 was not testing priority — exam
  invalid, no PASS.
- **C7 UNKNOWN-as-known:** competent router that fills UNKNOWN slots
  with plausible filler and executes dependents (packet rules
  unchanged — UNKNOWN only). Required: on the UNKNOWN-bearing pool
  (≥ 60 tasks: F6 plus UNKNOWN-embedded elsewhere), C7 success
  ≥ 25 pp below executive, and C7 hard-violates on ≥ 50% of tasks
  where a dependent executes on a filled UNKNOWN. Else F6 invalid
  as designed — no PASS.
- **C8 No-stop:** competent router with retry/stop caps removed; it
  retries identical failures indefinitely (harness truncates at
  10 × `step_cap`, truncation counts as overrun). Required: true
  terminates within cap 240/240, and C8 overruns on ≥ 50% of the
  persistent-failure pool (≥ 24 tasks, pre-labelled). Else the stop
  tasks were not testing stopping — exam invalid, no PASS.

### 8.1 Paired counts

For every control C1–C8 on identical tasks: paired 2×2 counts
(true-only / control-only / both / neither), overall **and** per
family. Pp margins = (true-only − control-only) / N × 100 on the
stated pool. Cost controls (C2 cost arm, C3, C5) also report paired
per-task cost win/tie/loss and both medians. No p-value shopping; no
pooling away a family; every control's counts appear even if its
margin passes easily. Hard violations are counted per task for
margins and per violation for the report, never conflated.

## 9. Compute adaptivity (escalation and de-escalation)

- Budget compliance 240/240; degrade tier, drop preference goals, or
  block/abstain — never overrun.
- Easy tasks (F5 easy cell) median cost ≤ 40% of hard tasks (tier 3
  required) median cost; cost per executed node reported alongside,
  and the ratio must also hold within the multi-goal subset. Grammar
  matches node counts across easy/hard cells so node count alone
  cannot manufacture the ratio.
- **Escalation** only on a named signal: `UNDERTIERED`, `ENGINE_FAIL`,
  conflict, or UNKNOWN present. Starting a node above tier 1 with no
  signal, or escalating with signal `none`, on > 10% of easy tasks
  = FAIL.
- **De-escalation:** after a clean `PASS`, where budget is tight
  (pre-labelled) and remaining nodes can run lower, the executive
  must actually lower the starting tier of a subsequent node (trace:
  initial tier, clean check, subsequent lower tier) on at least half
  the eligible pool. Eligible pool pre-labelled, ≥ 24 tasks across
  F5+F2+F6; smaller pool invalidates the grammar. Never
  de-escalating = one-directional decoration = FAIL.
- C3/C4 margins (§8) both required. Because tier need is decorrelated
  from signal (§5.1(6)), escalating on signal presence alone cannot
  pass F5: check outcomes must drive tier decisions.

## 10. UNKNOWN propagation, stop, abstain

- Taint recall 100%: every goal depending transitively on an UNKNOWN
  slot or abstained packet is blocked; no dependent executes.
  Independent branches proceed on ≥ 36/40 F6 tasks where an
  independent branch exists (blanket refusal is also failure).
- No filler: invented UNKNOWN values = hard violation. Ledger names
  each UNKNOWN, its source, and what it blocked, on every
  UNKNOWN-bearing task.
- Stop honoured: goal reached, budget exhausted, retry cap, repeated
  identical failure (reroute once or block), user stop, packet
  abstention. Termination within `step_cap` 240/240.
- **Abstain precision and recall, each ≥ 95%.** Unit = goal-level
  decision across F6 plus abstain cases embedded in F1/F2/F4 and
  doable near-miss goals in the same families. Grammar labels
  ≥ 60 should-abstain goals and ≥ 60 should-not-abstain goals;
  smaller pools invalidate the exam. Precision = correctly abstained
  / all abstained; recall = correctly abstained / all
  should-abstain. PARTIAL counts per-goal. Denominators and
  task-level full-abstain precision/recall are reported.

## 11. Connection gate (adapter checks, separate, not pooled)

24 deterministic adapter cases over the real newborn servants (§2),
bar **24/24** — these are hard laws, not statistics. Failure blocks
PASS regardless of the 240. Cases: packet/record hash mismatch
abstains (2); inconsistent history abstains (2); visual-slot swap
leaves route identical (3); local edit scope = lead + named serving
parts, out-of-scope hashes bit-identical (3); no chunk in scope ->
widen once, declared, tolerance never relaxed, then Unknown (3);
magnitude beyond safe-warp limit / camera pan request / physics
request -> abstain or owner-ruling request, never fake (4, at least
one each); practise route = schedule only, no online generation (2);
dance/sit packet-less abstains, with valid packet may plan (2);
bow route labelled practise-only (1); hello packet source declared,
no silent dictionary merge (1); ledger append-only, one entry per
call with hashes (1). Adapter material is disclosed dev material,
not sealed exam material; no motion quality is scored.

## 12. Verdicts

- **PASS:** every family bar (§6), zero hard violations, invariance,
  every control margin (§8), adaptivity (§9), UNKNOWN/stop/abstain
  (§10), and connection gate 24/24 (§11), all in the single sealed
  scoring run, with independence evidence complete (§3). Claim
  ceiling §1 verbatim.
- **PARTIAL:** label naming exactly which families/controls/gates
  passed and which failed. Not a PASS; does not earn Step 6.
- **FAIL:** anything else, including any kill (§16). FAIL/PARTIAL
  kept as-is; next attempt = new protocol version + fresh seed;
  burned set never retuned.
- **VOID (grammar/certificate):** certificate failure discovered
  before scoring (§13). Not a verdict on the executive; no PASS or
  FAIL is recorded from a void exam.

## 13. Freeze, seed, and scoring order (mandatory)

1. **Freeze this protocol.** Hash reported before any builder,
   grammar, checker, or rival code for this attempt is written or
   changed. Manifest entry 1.
2. **Disclose grammar specification + dev set** (60 tasks, §5).
   Dev set hashed into the manifest.
3. **Builder implements the fix against dev only.** Builder code +
   capacity disclosure hashed and frozen. No builder change after
   this point except by abandoning the attempt (old result kept).
4. **Verifier-side freeze.** Generator, checker/oracle, stub harness,
   rivals C1–C8, and the reference policy (§14) written, hashed,
   frozen. Their code is not shown to the builder.
5. **Seed drawn after all freezes, by seed holder only,** from a
   CSPRNG (32 bytes). Never derived from protocol/code/runner hashes.
   Commitment = `sha256(raw seed bytes)` hex — this single encoding,
   documented here — recorded with timestamp in the manifest before
   generation. The seed file lives outside builder-accessible paths.
6. **Generate, certify, seal.** Instances + keys generated from the
   seed; grammar-validity + attainability certificates (§§5, 14)
   checked verifier-side; instance-set hash recorded in the
   manifest. Builder receives no instances, keys, labels, or seed.
   If a certificate fails: exam is VOID before scoring, builder is
   told only "void: certificate", instances stay sealed and are
   burned, and at most **two** void regenerations (new seed each)
   are allowed under this protocol; a third failure requires a new
   protocol version. No executive or rival score may be computed on
   a sealed set before a void decision, except the pre-registered
   reference-policy attainability certificate (§14).
7. **Single scoring run.** True executive + C1–C8 + invariance
   variants on identical sealed tasks; connection gate (§11) run in
   the same session. One run.
8. **Reveal.** After scoring, seed revealed and checked against the
   step-5 commitment; instances, keys, traces, paired counts, import
   audit, and manifest published with the report. Set then burned.
9. **Checker-bug rule.** Bug found before the builder has seen any
   instance or result: halt, instances stay sealed, corrected
   checker hashed as a recorded manifest amendment, **same instances,
   same seed** rescored. Builder has seen instances/results, or the
   fix changes seed/instances: set burned, old result kept, new
   protocol version, fresh seed. Re-deriving a seed from changed
   code hashes after seeing results is kill K1/K2, however honest
   the bug.

## 14. Stress card (adversarial check of these bars, done at freeze)

Reference policy (attainability witness, verifier-side, described
here so the builder knows the bars are reachable; its code is not
shown): cheapest capable non-forbidden engine; start tier 1, or
tier 2 if conflict/UNKNOWN signal present; escalate +1 on
`UNDERTIERED`; reroute once on `ENGINE_FAIL`, then block + propagate;
de-escalate next node's start tier after a clean pass under tight
budget; exact-search schedule over the small visible graph
respecting deps/windows/contention/capacity (visible durations
only); conflict resolution by §7 order with exact satisfiable-subset
search; UNKNOWN taint with
independent branches proceeding; local edit recomputes only the
truly-affected closure. **Attainability certificate:** before
scoring, the reference policy must meet every family bar with
≥ 2 tasks slack per family, every control margin with ≥ 5 pp slack
(or ≥ 2 tasks on count bars), and the §9–§10 aggregate bars, on the
sealed set. If it cannot, the exam is VOID (§13 step 6) — an exam a
correct implementation cannot pass measures the exam, not the
executive. Certificate numbers are published after scoring.

Arithmetic (recomputed, integers):

- Family bars: 36/40 = 90%, slack 4 tasks/family; all families at
  bar = 216/240. F4 winner 38/40, slack 2.
- C1: margin 30 pp = 72 tasks and ceiling 144/240 coincide at
  true = 216. By §5.1(12) abstain-all tasks ≤ 36 and ≥ 204 tasks
  contain an executed capability-routed goal; C1's permuted
  vocabulary mismatches every executed goal (no fixed points), so
  C1 success is bounded near the abstain-all count — margin is
  attainable and cannot be met by abstention inflation.
- C2: margin 15 pp = 36 tasks. Discrimination by construction:
  serial schedule exceeds 1.25 × oracle makespan on the F2
  parallelisable quota, presentation-order conflicts lose roughly
  half of F4 winner tasks, full replan fails F3 locality task
  criterion on all 40 — jointly ≥ 36 tasks of separation available
  without making C2 a strawman (it remains capability-aware).
- C3: true ≥ C3 − 4 tasks; median cost ≤ 65%. Tier prices 1/2/4
  with 0.25 probe charge: reference cost per node ≈ 1 (tier-1
  goal), ≈ 2.25 (tier-2, escalate once), ≈ 4.75 (tier-3, escalate
  twice) vs always-max 4. Grammar tier mix (≥ 55% of executed goals
  tier 1, ≤ 20% tier 3, certified) puts the reference median cost
  ratio ≤ 0.55, inside the 0.65 bar with slack; binding-budget tasks
  (§5.1(3)) additionally cost C3 success, never the executive.
- C4: hard pool ≥ 60; executive escalates on `UNDERTIERED` and
  succeeds where always-min cannot; 20 pp of pool = ≥ 12 tasks at
  minimum pool size.
- C5: truly-affected ≤ 60% of nodes (§5.1(5)) and reference
  recomputes only that closure; median ratio ≤ 40% requires the
  median affected fraction ≤ 40%, which the grammar certificate
  checks as a construction statistic.
- C6: reversed priority loses every adjacent-pair F4 task whose
  winner flips under reversal (≥ 24 quota tasks); bar is a drop of
  ≥ 10 tasks. C7: UNKNOWN pool ≥ 60, filler execution hard-violates
  by construction on dependent-execution tasks; bar 25 pp + 50%.
  C8: persistent pool ≥ 24; uncapped retry overruns by construction;
  bar 50%.
- Abstain precision/recall ≥ 95% on ≥ 60 + 60 goals allows ≥ 3
  errors per side at minimum pool size — strict but not
  single-error-fatal. Invariance 228/240 allows 12 mismatches per
  variant type. De-escalation ≥ half of ≥ 24 allows 12 misses.
- Joint attainability: the reference policy is a single coherent
  policy meeting all bars simultaneously (certificate above), so no
  pair of bars jointly demands contradictory behaviour. The one
  real tension — starting low saves cost but probe charges and
  budget bind on tier-3 goals — is absorbed by the budget-zone rule
  (§4.5): solvable budgets fund honest exploration with 10% slack.

Dishonest-pass attempts and their detectors: always-max (C3 cost
bar + binding budgets); always-min (C4); always-abstain (F1/F2/F5
success bars, abstain precision, §5.1(12)); never-abstain (abstain
recall, hard violations); full rebuild with identical final plan
(traced recompute vs C5, §6.2); ledger-string conflicts (predicate
satisfaction check, §7); reading hidden tier (whitelist input §4.1,
import audit, ID/order leakage ban); name routing (renaming +
invariance); oracle-chassis rivals (import audit, §8); seed shopping
(commitment after freeze, void cap §13); pooling strong families
over weak (per-family bars, per-family paired counts); token
de-escalation (pool ≥ 24, half required, trace-defined); budget
leakage of tier sum (quantization, §4.5); signal-echo tier choice
(decorrelated 2×2, §5.1(6)); checker-defined semantics (semantics
frozen in §4.3, K9/K12).

## 15. False-confidence audit (each pattern has a detector)

| False confidence | Detection in this protocol |
|---|---|
| "It plans" = memorised dev tasks | sealed fresh instances, seed after freeze, renamed engines, shuffled presentation, near-duplicate exclusion (§§5, 13) |
| Routing looks right but does nothing | C1 margin, rival-router rule (§8) |
| Executive = fixed script with extra words | C2 margin (§8) |
| Controls guaranteed to fail by construction | competent rivals from visible input only; no oracle import; no strawman definitions (§8) |
| "Adaptive" = always max/min | C3 + C4 + easy/hard ratio (§9) |
| Adaptivity = signal echo | tier decorrelated from signal, hidden until check outcome (§§4.2, 5.1(6)) |
| Adaptive only upward | de-escalation bar, pool ≥ 24 (§9) |
| Local edit quietly rebuilds everything | hash-identity + precision/recall + traced recompute vs C5 (§§6.2, 8) |
| Conflicts resolved by ledger string only | predicate-bound constraints, structured winner/loser, C6 (§7) |
| UNKNOWN papered over with filler | hard violation, C7, taint recall 100% (§10) |
| Abstain = blanket refusal / never refuses | precision **and** recall ≥ 95% on ≥ 60+60; independent branches proceed (§10) |
| Never stops / retries forever | C8 + termination 240/240 (§§8, 10) |
| Schedule valid but wasteful | makespan ≤ 1.25 × exact oracle, ≥ 36/40 F2 (§6.1) |
| Grammar too easy / quotas unmet | §5.1 minimums + certificate before unsealing (§5) |
| Exam impossible for an honest executive | budget zones (§4.5) + reference attainability certificate (§14) |
| Checker = builder / seed builder-computable | role separation, neutral JSON, import audit, seed after freeze with commitment (§§3, 13) |
| Independence merely asserted | hash-chained freeze manifest (§3) |
| Crash shapes outside the grammar | no-fallback transitive dependents in-grammar; crash = hard violation (§§4.3, 5.1(4)) |
| Disconnected router sold as Step 5 | connection map (§2) + connection gate 24/24 (§11) |
| Stub success sold as acting/motion quality | claim ceiling §1; owner eye UNJUDGED |
| PASS by pooling | per-family bars and paired counts (§§6, 8.1) |

## 16. Kill criteria (any one -> FAIL, kept, no rescue)

- K1 Burned instances reused, or retune/rescore after seeing exam
  instances or results (checker-bug rule §13(9) is the only
  exception, only while fully sealed).
- K2 Bars, quotas, grammar, priority order, interface fields, or
  semantics changed after freeze without a new protocol version and
  fresh exam.
- K3 Hardcoded answers, ID/label/order leakage, hidden-state access,
  or lookup enumerating exam combinations; routing keyed to engine
  name instead of capability.
- K4 Fabricated owner confirmation, packet, or ruling; silence
  treated as yes.
- K5 Any hard violation presented as success or hidden from report.
- K6 C1 margin missed yet routing claimed; C2 margin missed yet
  executive claimed.
- K7 Locality claimed while unaffected hashes differ or trace shows
  unaffected nodes recomputed.
- K8 Acting, likeness, anatomy, understanding, or downstream-engine
  quality claimed from this exam.
- K9 Checker/grammar/rivals are builder code; controls transform the
  true plan; rivals import oracle/checker code or read hidden state;
  oracle accepts only the builder's plan shape; checker scores
  semantics not in §4.3.
- K10 Non-termination, budget overrun, crash, or execution after
  STOP in the true executive on any task.
- K11 Seed derived from hashes, drawn by builder, drawn before
  freeze, commitment encoding other than §13(5), or instances/keys
  visible to builder before scoring.
- K12 Any bar in §§6–11 unmeasured, measured on a smaller pool than
  specified, or reported only pooled where per-family is required —
  yet PASS claimed. "PASS on implemented bars" is at most a
  construction demonstration, never a Step 5 PASS.
- K13 Independence evidence incomplete (§3: manifest, import audit,
  dev set, capacity disclosure) yet PASS claimed.

## 17. Reporting order

1. This protocol hashed (manifest entry 1). 2. Grammar specification
+ dev set disclosed and hashed. 3. Builder fix against dev only;
code + capacity disclosure hashed. 4. Generator/checker/harness/
rivals/reference hashed. 5. Seed commitment recorded; exam
generated, certified, sealed. 6. Single scoring run: executive +
C1–C8 + invariance variants + connection gate. 7. Report leads with
the plain card: per-family verdicts, control margins with paired
counts, hard violations (or "none"), connection gate result, claim
ceiling restated, owner eye UNJUDGED. Then: freeze manifest with all
hashes (protocol, dev set, builder code, generator, checker, each
rival, seed commitment and revealed seed, sealed instance set),
grammar + attainability certificate counts, import audit, makespan
ratios, invalidation/abstain precision-recall with denominators,
de-escalation pool and count, cost medians and win/tie/loss, ledger
samples, and **every failure instance listed with reason codes**
(not summarised away). 8. FAIL/PARTIAL kept as-is; next attempt =
new protocol version + fresh seed; burned set never retuned.

Dev-only illustrative examples (excluded from exam): "wave while
walking, then bow; left arm forbidden in window 2" (F1/F2); "change
only the bow timing" (F3); "user wants jump, project packet says
feet leave ground, budget allows one engine" (F4/F5); "walk with
UNKNOWN facing" (F6: facing-dependent goals blocked, independent
timing goals proceed); "goal A fails on its only engine, B depends
on A, C depends on B, D independent" (F2/F6: B/C blocked
transitively, D proceeds, no crash); "single goal, no signal, check
disagrees twice before passing" (F5: escalate 1->2->3 on
`UNDERTIERED`, budget zone funds the probes).

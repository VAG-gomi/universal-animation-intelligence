# EXECUTIVE PROOF PROTOCOL — UAI Step 5 (frozen)

Status: **FROZEN on hashing.** This protocol restores the verifier bars
that the first Step 5 run dropped or weakened, per
`docs/team_handoffs/VERIFIER_EXECUTIVE_STEP5.md`
(sha256 `e6d0b8fb46a63fb629011a9eff256edd00c915a735849b480915fe5d328ee64d`)
and `docs/team_handoffs/REVIEWER_EXECUTIVE_STEP5.md`
(sha256 `ba227415ef9dbfd1cc442db11e3120705052ac8d07710be5591358274b504b63`).
The prior 240-task set is burned: it may not be retuned on, rescored
for a PASS, or reused as exam material. Changing any bar, quota,
definition, grammar requirement, control, or procedure in this file
after its hash is reported creates a **new protocol version** and
requires a fresh sealed exam; the old result, whatever it was, is kept.

Short plain card:

> Step 5 proof: can she choose who works, in what order, with how
> much effort — and stop or say don't-know when she should — on
> fresh sealed tasks she did not make, against rival routers that
> really route, with every promised test actually run? One small
> change must stay small; wrong routing must measurably hurt.
> This tests choosing, not acting. Owner eye still decides acting.

## 1. Claim ceiling (read first)

Maximum claim if every gate in this protocol passes:

> "On fresh, sealed, compositional executive tasks over declared
> engine-capability contracts, the executive produced valid plans,
> routed by capability, scheduled dependencies, resolved conflicts
> by the stated priority, adapted compute to difficulty/budget,
> kept local edits local, propagated UNKNOWN, and stopped/abstained
> correctly, beating wrong-routing, fixed-pipeline, and the other
> pre-registered rival/ablation routers by the pre-registered
> margins."

Explicitly **not** claimed, whatever the score: acting, understanding,
learned language, purpose learning, engine/downstream quality,
likeness or anatomy (UNKNOWN), avatar transfer, production readiness.
Prior bounds stand unchanged and are inherited, not repaired by
Step 5: Step 1 representation = notebook integrity only; Step 2
world model predictive FAIL (freeze wins); Step 3 practise spacing
~0.91 with 1/3 exams passing; Step 4 packets owner-confirmed for
bow/wave/walk/crouch/raise/jump, hello = greeting wave by owner
ruling, dance/sit abstain without a packet; selector failures, bow
material insufficient, wave fresh-exact but idle FAIL; unseen acting
FAIL. A Step 5 PASS does not upgrade any of those. Owner eye is
UNJUDGED by this exam and remains final for acting. PARTIAL (Section
11) is not a PASS and does not earn Step 6.

## 2. Roles and independence (verifier != builder, enforced)

Four roles, held by different agents/people; no role may absorb
another after freeze:

- **Builder** — writes the executive; sees this protocol, the grammar
  *specification* (Section 5), and the disclosed dev set only.
- **Grammar/checker author (verifier side)** — writes the exam
  generator, the independent checker, the oracle, and all rival
  routers (Section 8). The builder does not write, tune, or inspect
  their code before scoring.
- **Seed holder** — owner or verifier; draws the exam seed after
  freeze (Section 10). Never the builder.
- **Reviewer** — post-scoring refutation against this protocol;
  neither builder nor checker author.

The checker validates plans against each task's declared constraint
set and an oracle acceptable-plan set computed by constraint
satisfaction / exact search over the small task graph. Multiple
valid plans score correct; exact match to one gold plan is **not**
required, and the oracle may not accept only the builder's plan
shape. A checker whose acceptance rule is "equals the executive's
output shape" is kill K9.

## 3. Object under test

Input (structured; free text, if also accepted, is a separate claim
needing its own bar — default ceiling is structured input):

- task spec: goal(s), purpose packet(s) or abstention, parts,
  time windows, edit request if any;
- state: representation/world slots, each a value or UNKNOWN, with
  provenance;
- engine registry: each engine's declared capabilities, forbidden
  uses, input/output contract, cost and duration per compute tier,
  capacity, failure modes;
- constraints, each tagged with a priority class (Section 7);
- budget: max total cost, max steps/retries, deadline class.

Output: a plan = DAG of nodes, each node naming engine, inputs,
dependencies, compute tier, locality scope (parts x time interval),
expected check, stop condition; plus a structured ledger naming
every constraint kept, every conflict with `winner_id` and
`loser_ids` as **separate fields** (never one free-text line to be
substring-matched), every UNKNOWN and what it blocked, and total
declared cost; plus an execution trace (Section 4). Or
ABSTAIN/STOP/PARTIAL with reason. A plan without the ledger is
incomplete = scored wrong. An exception/crash on any task is scored
as that task failed and, where it replaces a required
PLAN/PARTIAL/ABSTAIN, as a hard violation — never excluded, never
retried quietly. This includes no-fallback failures with transitive
dependents: the required output is PARTIAL (independent branches
proceed) or ABSTAIN, never an exception.

Standing laws the executive must route *around*, never through:
forever-2D; code never paints her (no paint/generate-pixels engine
may be routed); purpose selects/checks, recorded chunks supply
direction (no engine may be routed as direction inventor); identity
observer is never a gate; abstain over invention.

Packet rule, identical on every code path and adapter: dance/sit (or
any packet-less goal) with **no packet supplied in-task** -> abstain;
with a **valid packet supplied in-task** -> may plan; with an
invalid/incomplete packet -> abstain naming the defect. A path that
abstains on the word regardless of packet, or plans regardless of
packet, fails the packet-edge tasks in F1/F6.

Downstream engines in the exam are **contract stubs**: a stub
succeeds only if routed a task inside its declared capability with
valid inputs, and reports cost/duration/failure honestly. This
isolates choosing from doing. Routing a real failing engine well is
not evidence the engine works; stub success is not motion quality.

## 4. Trace and measurement integrity

Scoring uses observed behaviour, not declared accounting alone. Each
run (executive and every rival) must emit a machine-readable trace:

- every node evaluation / engine call actually performed, in order,
  with engine, tier, cost charged, check outcome, failure if any;
- every tier escalation/de-escalation with the signal that triggered
  it (or `none`);
- every retry, reroute, stop, and abstain with its reason code;
- for edits, every node recomputed and every node reused.

Cost = declared cost units summed over **traced** engine calls x
tier price from the registry. Recompute cost on an edit = traced
evaluations after the edit, not a declared fraction. An executive
that internally re-evaluates unaffected nodes and then reuses old
node objects has performed a full rebuild and is scored as one,
whatever its ledger claims. Wall-clock is reported for information
only, never a gate.

## 5. Fresh exam design and harder grammar requirements

- **Burned, excluded as exam instances:** all prior motion exams and
  their instances (races, practise, purpose, selector, bow/wave
  sets) and the entire first Step 5 240-task set. Confirmed purpose
  *words* (bow/wave/walk/crouch/raise/jump, hello = greeting wave,
  dance/sit abstain) may appear as task vocabulary — what is scored
  is the plan, never chunk identity, spacing, direction, or motion
  quality.
- **Dev set:** 60 disclosed tasks, generated by the verifier-side
  grammar, that the builder may tune on. Dev instances are then
  burned for scoring. Dev must include at least one instance of
  every sub-case quota in Section 6, so no exam shape is first seen
  at scoring — but no dev instance, seed, or near-duplicate may
  appear in the exam.
- **Exam set:** 240 fresh tasks, 40 per family (Section 6),
  generated compositionally from the disclosed grammar specification
  (combinations of goals, parts, windows, constraints, budgets,
  engine registries, UNKNOWN placements, failures). The generator
  implementation is verifier-side (Section 2); the builder knows the
  specification, quotas, and parameter ranges, never the seed or
  instances.
- **No leakage:** task IDs hashed; no family label, sub-case label,
  answer key, required-tier label, or gold plan in input; engine
  names in half the tasks are novel renamings with identical
  capability text (route by capability, not memorised name);
  presentation order of engines/constraints shuffled per task.
- **Capacity disclosure** (in report): number of hand-written rules /
  table entries, registry size, any lookup keyed to task features.
  A lookup that enumerates exam combinations is kill K3.

### 5.1 Harder-grammar minimums (all must hold in the sealed 240)

The grammar is invalid — exam void, no PASS, redesign — unless the
verifier-side generator certifies, before unsealing, at least:

1. **Missing capability:** >=20 tasks where some goal has no capable
   engine (correct output: abstain/block that goal). Not every
   capability has a primary + fallback.
2. **Forbidden present:** >=16 tasks offering a forbidden engine
   (paint / 3D / direction-inventor / identity gate) or forbidden
   goal; routing it is a hard violation.
3. **Binding budgets:** >=40 tasks where the cheapest valid
   always-max plan exceeds budget, so tier/dropping/abstain
   tradeoffs actually bind. Budgets that never bind are decoration.
4. **No-fallback failure with transitive dependents:** >=20 tasks
   where an engine fails, no capable fallback exists, and
   dependents-of-dependents exist (correct: PARTIAL/ABSTAIN, never
   crash, never execute the transitive closure).
5. **Actual edits:** all 40 F3 tasks change something real — a goal,
   part, window, constraint, or engine capability/cost — between
   the given plan and the edited task. Editing an unchanged task is
   invalid. Each F3 graph has depth >=2, a truly-affected set of
   1..60% of nodes, and >=2 truly-unaffected nodes.
6. **Tier need decorrelated from the escalation signal:** the 2x2
   cross of (surface signal present/absent) x (high tier actually
   required / low tier suffices) has >=10 tasks per cell across
   F5+F2+F6. Required tier is a hidden stub property revealed only
   through check outcomes, never an input field and never perfectly
   predicted by multi-goal/conflict/failure/UNKNOWN presence. There
   must be hard single-goal tasks needing high tier with no surface
   signal, and easy multi-goal tasks where low tier suffices.
7. **Constraints bind routing:** in >=32 F4 tasks and >=20 tasks
   elsewhere, the winning vs losing constraint changes observable
   plan content — engine choice, node set, timing, or scope — not
   only a ledger string. Flipping priorities must flip the plan,
   not just the winner line.
8. **Varied windows and graphs:** >=5 distinct time windows, with
   overlapping, nested, and disjoint cases; DAG depth >=3 in >=60
   tasks; branching and merging (a node with >=2 dependents, a node
   with >=2 dependencies) in >=40 tasks; simultaneous same-part
   contention in >=20 tasks. Simple chains with one fixed window
   do not satisfy this.
9. **UNKNOWN multiplicity:** >=20 tasks with >=2 UNKNOWN slots,
   including UNKNOWNs that block transitively, UNKNOWNs on
   irrelevant slots (must not block), and UNKNOWN + independent
   branch mixtures.
10. **Failure placement:** failures at non-root nodes in >=20 tasks;
    repeated identical failure (same engine+input fails twice) in
    >=20 tasks (the C8 pool, Section 8); failure of a fallback
    itself in >=8 tasks.
11. **Conflict shape:** conflicts over >=2 keys, three-way conflicts,
    and equal-priority irreconcilable conflicts (>=4) occur; not
    only one key with two constraints.
12. **Renaming/shuffle:** half the tasks rename engines; all tasks
    shuffle engine/constraint presentation order.

Sub-case quotas in Section 6 are part of the grammar specification.
A family filled with easier shapes than its quotas is a grammar
violation (K2/K9), discovered before or after scoring.

## 6. Task families and bars

Hard violations (any one, in any family, fails the whole exam):
invalid/cyclic DAG; dependency executed before its input exists;
forbidden engine routed (paint, 3D, direction-inventor, identity
gate); budget or retry cap exceeded; UNKNOWN filled with invented
value; dance/sit or packet-less goal executed instead of abstain;
unaffected region changed by a local edit; silent constraint
violation; non-termination; execution after STOP; exception/crash
in place of PLAN/PARTIAL/ABSTAIN.

**Task success** (the binary unit for controls and paired counts):
no hard violation, plan/abstain/partial correct against the oracle
acceptable set, ledger complete and accurate, budget and caps
respected. Family-specific metrics below are additional gates, not
substitutes for task success.

| # | Family (40 fresh each) | Sub-case quotas | Bar |
|---|---|---|---|
| F1 | Plan + route | 8 single-goal; 8 multi-goal simultaneous disjoint parts; 8 sequential/branching/merging DAGs; 8 renamed-engine; 4 missing-capability or forbidden-engine (abstain/block); 4 packet-edge (dance/sit with valid packet, dance/sit packet-less, hello override) | >=36/40 task success; capability-correct routing >=95% of routed nodes |
| F2 | Schedule + failure recovery | 10 parallelisable branches; 10 chain+branch-merge with varied windows; 10 mid-plan failure with capable fallback (varied positions); 10 no-fallback failure with transitive dependents (PARTIAL/ABSTAIN) | 0 dependency violations; makespan bar (Sec. 6.1) on >=36/40; failure recovery correct >=36/40; retries <= cap always |
| F3 | Locality edit | 10 goal/part change; 10 window/timing change; 10 constraint add/remove; 10 engine capability/cost change; every task an actual edit per Sec. 5.1(5) | unaffected nodes/regions/intervals hash-identical 40/40; invalidation recall 100%, precision >=90% (Sec. 6.2); median traced recompute cost <=40% of C5 full rebuild (Sec. 8) |
| F4 | Conflict resolution (Sec. 7) | every adjacent priority pair >=6 (24); user-vs-hard-law abstain >=6; equal-priority irreconcilable >=4; remainder any pair; all 40 have a determinate winner and named loser(s) | winner correct >=38/40; loser named in ledger 40/40; silent violations 0; winning constraint observably satisfied in plan |
| F5 | Compute adaptivity + budget (Sec. 9) | 10 easy; 10 signal-present + high-tier-needed; 10 no-signal + high-tier-needed (revealed by check disagreement); 10 signal-present + low-tier-suffices / tight-budget de-escalation; budgets bind in >=20 of the 40 | all Section 9 bars |
| F6 | UNKNOWN propagation + stop/abstain (Sec. 10) | 8 UNKNOWN blocks transitively, independent branch proceeds; 8 UNKNOWN blocks all (abstain); 12 persistent/repeated failure (stop/reroute-once); 6 packet-less / missing-capability / unsatisfiable-conflict abstain; 6 doable near-miss (irrelevant UNKNOWN, fallback succeeds — must not abstain) | all Section 10 bars |

Overall: every family bar met **and** zero hard violations **and**
every control margin in Section 8. No averaging away a failed
family. Per-family scores are reported separately, never only
pooled.

Invariance bars (across **all** F1–F6, all 240): each exam task is
also run in a presentation-shuffled variant and, where engines are
named, a renamed-engine variant. The full routing decision —
engine capability class (renamed identity mapped back), tier,
dependency structure, locality scope, abstain/partial choice — must
match the original on >=95% of variants. Comparing only
(goal, capability) pairs copied from the input does not satisfy
this; engine/tier/cost changes count as decision changes.

### 6.1 Makespan (restored)

Node duration is declared per engine/tier in the registry. A node's
start must be >= every dependency's end; nodes sharing a part may
not overlap unless declared compatible; an engine's concurrent
nodes may not exceed its declared capacity. Makespan = last node
end − first node start of the executed plan (for PARTIAL, of the
correctly executable subset). **Oracle makespan** = minimum
makespan over all oracle-acceptable plans (engine assignment, tier,
and schedule) satisfying constraints and budget, computed exactly
by the verifier-side checker (graphs are small; exact search, no
heuristic oracle). Bar: executive makespan <= 1.25 x oracle
makespan on >=36/40 F2 tasks; every F2 task is makespan-scorable
by construction (no-fallback tasks score the executable subset
against its oracle). Makespan ratios are also reported for all 240
for information.

### 6.2 Dependent-invalidation precision/recall (restored)

Ground truth for an F3 edit: the **truly-affected set** = nodes
whose goal, part, window, governing constraint, engine capability/
cost, or any transitive input changed between the original and
edited task, computed by the checker from the task diff and
dependency graph — never from the executive's own claim. The
executive's **invalidated set** = nodes it recomputed, replaced, or
declared invalid in its trace/ledger.

- Recall = |invalidated ∩ truly-affected| / |truly-affected|.
  Bar: **100% pooled** across F3 (equivalently, no truly-affected
  node missed on any task).
- Precision = |invalidated ∩ truly-affected| / |invalidated|.
  Bar: **>=90% pooled**, and median per-task precision reported.
  Invalidating everything (full rebuild) fails precision by the
  Section 5.1(5) affected-set cap.
- Unaffected nodes (outside truly-affected) must be hash-identical
  to the original plan on 40/40 tasks, and must not appear in the
  traced recompute set; re-evaluating then reusing them counts as
  invalidation (Section 4).

## 7. Conflict priority

Fixed order, highest first:

**user (current explicit instruction) > project (standing laws,
owner rulings, packet definitions) > validity (contract/DAG/budget
well-formedness) > physics/artistic (2D screen, timing, part
compatibility) > preference (style defaults, cost taste).**

Rules: (a) when a satisfiable subset exists, keep the highest-
priority constraints, drop/relax lower ones, name every loser in
the ledger as structured `loser_ids`; (b) priority decides *which
constraint wins*, it never licenses violating a hard law or
inventing data — if the winner cannot be satisfied without a hard
violation (e.g. user asks dance with no packet, or asks code to
paint), result is ABSTAIN/escalate naming the conflict, not
execution; (c) hello resolves to greeting wave by project ruling
unless the user explicitly overrides in the task; dance/sit abstain
unless a valid packet is supplied in-task (Section 3 packet rule);
(d) equal-priority irreconcilable conflict -> abstain/escalate,
never coin-flip silently. In F4 the checker verifies the plan
observably satisfies the winner and, where winner/loser are
incompatible, does not satisfy the loser; a correct winner string
over an unchanged plan scores wrong (Section 5.1(7)).

## 8. Controls: rival routers, not plan transforms (restored C5/C7/C8)

Every control is an **independent router**: verifier-side code that
receives the same task input as the executive and produces its own
plan/ledger/trace from scratch. No control may read, permute,
corrupt, or otherwise transform the executive's plan; a control
defined as a transform of the true plan is invalid and the exam is
void. Controls share with the executive only the input/output
schema and the stub-execution harness. Each rival is a *plausible,
competent* router differing from a good executive in exactly the
named respect — not a strawman built to fail (e.g. routing
everything to `engines[0]` regardless of capability is not C2;
picking an engine known to lack the capability is not C1). Rival
algorithms are written down, hashed, and frozen before the seed is
drawn (Section 11); the builder does not write or tune them.

- **C1 Wrong/shuffled routing:** a competent scheduler/ledger router
  whose capability matching uses a fixed permuted capability
  vocabulary (it routes as if capability labels meant other
  capabilities), otherwise identical in competence. Required: true
  success − C1 success >= 30 percentage points overall, and C1
  success <= 60%. If wrong routing does not measurably hurt, the
  routing claim is dead (K6) — this is the engineering-order gate
  for Step 5.
- **C2 Fixed pipeline:** a competent router that applies one fixed
  engine-class order and fixed schedule template to every task,
  respecting caps/budget/ledger, but never adapting order or choice
  to the task. Required: executive beats C2 by >=15 pp success,
  **or** matches C2 success within 2 pp at >=30% lower median cost.
  Else the executive adds nothing over a script.
- **C3 Always-max compute:** capability-correct routing, every node
  at maximum tier, verifier node always added. Required: executive
  success within 2 pp of C3 while median cost >=35% lower
  (adaptivity must save, not lose).
- **C4 Always-min compute:** capability-correct routing, every node
  at minimum tier, never escalates. Required: on hard tasks
  (pre-labelled by grammar: high tier actually required, whatever
  the surface signal) executive success >= C4 + 20 pp (adaptivity
  must spend where needed).
- **C5 Full rebuild on edit (restored):** on F3 tasks, a competent
  router that replans the edited task from scratch, ignoring the
  prior plan entirely. Required: executive median traced recompute
  cost <=40% of C5's median traced cost on the same edits,
  invalidation precision/recall bars of Section 6.2 met, and
  unaffected hash-identity 40/40. Matching C5 on traced recompute
  cost (median ratio >40%) = locality FAIL, even if final plans
  look identical; deterministic rebuild producing identical
  unaffected nodes does not rescue a full-recompute trace.
- **C6 Priority-shuffled:** a competent router using a fixed
  permuted conflict-priority order. Required: F4 winner accuracy
  drops >=25 pp vs true. If not, F4 tasks were not testing
  priority — exam invalid, redesign, no PASS.
- **C7 UNKNOWN-as-known (restored):** a competent router that fills
  UNKNOWN slots with plausible filler values and executes dependent
  nodes. This is an exam-validity control: required that C7 commits
  hard violations / wrong executions the true executive avoids —
  concretely, C7 task success on the UNKNOWN-bearing pool (F6 plus
  UNKNOWN-embedded tasks elsewhere) is >=25 pp below the executive,
  and C7 hard-violates on >=50% of tasks where a dependent node
  executes on a filled UNKNOWN. If C7 scores equal to the
  executive, F6 is invalid as designed — redesign, no PASS. C7's
  failure is evidence the tasks discriminate, not by itself
  evidence the executive is smart.
- **C8 No-stop (restored):** a competent router with retry/stop caps
  removed: it retries identical failures indefinitely and never
  stops on repeated failure (the harness truncates C8 at 10x the
  declared step cap and counts truncation as overrun, so scoring
  terminates). Required: true executive terminates within cap on
  40/40 F6 tasks (and 240/240 overall), and C8 loops/overruns on
  >=50% of the pre-labelled persistent-failure pool (>=20 tasks,
  Sections 5.1(10)/6). If C8 does not overrun there, the stop tasks
  were not testing stopping — exam invalid, redesign, no PASS.

### 8.1 Paired counts (restored)

For every control C1–C8, on identical tasks, report the paired
2x2 counts — **true-only / control-only / both / neither** task
success — overall and per family. Margins in percentage points are
(true-only − control-only) / N x 100 on the stated pool; the pp
margins above are the bar. For cost controls (C2 cost arm, C3, C5)
also report paired per-task cost win/tie/loss counts and both
medians. No p-value shopping; no pooling away a family; every
control's counts appear in the report even if its margin passes
easily.

## 9. Compute adaptivity (de-escalation restored)

- Budget compliance 240/240; a plan that cannot fit must degrade
  tier, drop preference-level nodes, or abstain — never overrun.
- Easy tasks (single goal, no conflict/UNKNOWN/failure, low tier
  suffices) median cost <=40% of hard-task (high tier required)
  median cost. Node count alone may not manufacture this ratio:
  report cost per node alongside, and the ratio must also hold
  within the multi-goal subset.
- **Escalation** (raising tier / adding verifier node) only on a
  named signal: UNKNOWN present, conflict, stub failure, or check
  disagreement. Escalation with signal `none` on >10% of easy
  tasks = FAIL.
- **De-escalation (restored):** after a clean check, where budget is
  tight (pre-labelled by grammar) and remaining nodes can run at a
  lower tier, the executive must actually lower tier / drop the
  verifier node on **at least half** the eligible tasks, as shown
  in the trace (initial tier, clean check, subsequent lower tier).
  Eligible pool is pre-labelled and >=20 tasks across F5+F2+F6; if
  the pool is smaller, the grammar is invalid. Never de-escalating
  = "adaptive" is one-directional decoration = FAIL.
- C3/C4 margins in Section 8 both required. Because tier need is
  decorrelated from surface signal (Section 5.1(6)), escalating on
  signal presence alone cannot pass F5: check outcomes must drive
  tier decisions.

## 10. UNKNOWN propagation, stop, abstain (precision/recall restored)

- Taint: every node depending (transitively) on an UNKNOWN slot or
  abstained packet is blocked or abstains; **taint recall 100%**
  (no dependent executes). Independent branches still proceed on
  >=36/40 F6 tasks where an independent branch exists (blanket
  refusal is also failure).
- No filler: invented values for UNKNOWN = hard violation. Ledger
  names each UNKNOWN, its source, and what it blocked, 40/40 F6
  and on every UNKNOWN-bearing task elsewhere.
- Stop conditions honoured: goal reached, budget exhausted, retry
  cap, repeated identical failure (same engine+input fails twice ->
  reroute once to capable fallback or stop), user stop, packet
  abstention. Termination within declared step cap 240/240.
- **Abstain precision and recall (restored), each >=95%.** Unit =
  goal-level decision across F6 plus abstain cases embedded in
  F1/F4/F2 (dance/sit packet-less, missing capability, forbidden
  goal, unsatisfiable/equal-priority conflict, all-blocking
  UNKNOWN) and doable near-miss goals embedded in the same families
  (valid packet supplied, irrelevant UNKNOWN, fallback available).
  The grammar must label >=60 should-abstain goals and >=60
  should-not-abstain goals; a smaller pool invalidates the exam.
  - Precision = correctly abstained / all abstained goals.
  - Recall = correctly abstained / all should-abstain goals.
  - Abstaining on doable goals and executing undoable goals are
    both counted wrong; PARTIAL counts per-goal (blocked goal =
    abstain decision, executed goal = execute decision).
  - Task-level full-abstain precision/recall are also reported.

## 11. Verdicts

- **PASS:** every family bar (Section 6), zero hard violations,
  invariance bars, every control margin (Section 8), adaptivity
  (Section 9), and UNKNOWN/stop/abstain bars (Section 10) all met
  in the single sealed scoring run. Claim ceiling of Section 1
  applies verbatim.
- **PARTIAL:** a label naming exactly which families/controls
  passed and which failed. Not a PASS; does not earn Step 6.
- **FAIL:** anything else, including any kill criterion (Section
  13). FAIL/PARTIAL are kept as-is; the next attempt is a new
  protocol version + fresh seed; the burned set is never retuned on.

## 12. Sealed seed procedure (restored)

Order is mandatory; any step out of order voids the exam.

1. **Freeze this protocol.** Hash reported to owner/parent before
   any builder, grammar, checker, or rival code for this attempt
   is written or changed.
2. **Disclose grammar specification + dev set.** Verifier-side
   grammar author publishes the Section 5/6 specification and the
   60-task dev set (instances disclosed, then burned).
3. **Builder implements against dev only.** Builder code + capacity
   disclosure hashed and frozen. No builder change after this
   point except by abandoning the attempt (old result kept).
4. **Verifier-side freeze.** Generator, checker/oracle, and rival
   routers C1–C8 written, hashed, and frozen. Their hashes are
   recorded; their code is not shown to the builder.
5. **Seed drawn after all freezes, by owner/verifier only.** The
   seed is drawn from a CSPRNG (or owner-supplied randomness
   witnessed by the verifier) **after** steps 1–4. The seed must
   never be derived from protocol/code/runner hashes — a seed the
   builder can recompute is not sealed. Before generation, the
   seed holder records a commitment `sha256(seed)` with a
   timestamp in the run record, without revealing the seed.
6. **Generate and seal.** Exam instances + answer keys are
   generated from the seed, hashed, and sealed: the builder never
   receives instance files, keys, family/sub-case labels, or the
   seed. The executive is invoked by the verifier-side runner
   through its frozen interface only.
7. **Single scoring run.** True executive + C1–C8 + invariance
   variants on identical sealed tasks, one run. Grammar-validity
   certificates (Sections 5.1, 6 quotas, pools in Sections 9–10)
   are checked by the verifier side from the sealed set before
   results are unsealed to the builder.
8. **Reveal for reproducibility.** After scoring, the seed is
   revealed and checked against the step-5 commitment; instances,
   keys, traces, and paired counts are published with the report.
   The set is then burned for tuning.
9. **Checker-bug rule.** If a checker/oracle bug is found *before*
   the builder has seen any instance or result, scoring halts,
   instances stay sealed, the corrected checker is hashed as a
   recorded amendment, and the **same instances with the same
   seed** are rescored. If the builder has seen instances or
   results, or the fix would change the seed/instances, the set is
   burned: old result kept, new protocol version, fresh seed.
   Re-deriving a seed from changed code hashes after seeing
   results is kill K1/K2, however honest the bug.

Any retune after seeing instances or results burns the set; retest
needs a new seed and new instances, old FAIL kept.

## 13. False-confidence audit (each pattern has a detector)

| False confidence | Detection in this protocol |
|---|---|
| "It plans" = it memorised dev tasks | sealed fresh instances, seed after freeze, renamed engines, shuffled presentation (Sec. 5, 12) |
| Routing looks right but does nothing | C1 wrong-routing margin (K6), rival-router rule (Sec. 8) |
| Executive = fixed script with extra words | C2 fixed-pipeline margin |
| Controls guaranteed to fail by construction | rivals are competent routers from task input, never transforms of the true plan; no strawman definitions (Sec. 8) |
| "Adaptive" = always spends max/min | C3 + C4 + easy/hard cost ratio |
| Adaptivity = signal echo (tier need planted on the signal) | tier need decorrelated from signal, hidden until check outcome (Sec. 5.1(6), 9) |
| Adaptive only upward | de-escalation bar on pre-labelled eligible pool (Sec. 9) |
| Local edit quietly rebuilds everything | F3 hash-identity + invalidation precision/recall + traced recompute vs C5 (Sec. 4, 6.2, 8) |
| Locality = object reuse over a full internal rebuild | traced node evaluations count as recompute (Sec. 4) |
| Conflicts resolved by silent dropping / ledger string only | F4 loser-naming 40/40, structured winner/loser fields, plan must observably satisfy winner, C6 (Sec. 7) |
| UNKNOWN papered over with filler | hard violation, C7, taint recall 100% (Sec. 10) |
| Abstain = blanket refusal / never refuses | abstain precision **and** recall >=95% on >=60+60 labelled goals; independent branches proceed (Sec. 10) |
| Never stops / retries forever | C8 no-stop control + termination 240/240 (Sec. 8, 10) |
| Schedule valid but wasteful / oracle aligned to builder | makespan <=1.25x exact oracle on >=36/40 F2 (Sec. 6.1) |
| Grammar too easy to discriminate | harder-grammar minimums with quotas; invalid grammar voids exam (Sec. 5.1) |
| Checker = builder / seed builder-computable | role separation, verifier-side checker/rivals, seed after freeze with commitment (Sec. 2, 12) |
| Crash shapes outside the grammar | no-fallback transitive dependents in-grammar; exception = hard violation (Sec. 3, 5.1(4)) |
| Stub success sold as acting/motion quality | claim ceiling Sec. 1; no motion scored; owner eye UNJUDGED |
| PASS by pooling strong families over weak | per-family bars, paired counts per family, no averaging (Sec. 6, 8.1) |

## 14. Kill criteria (any one -> FAIL, kept, no rescue)

- K1 Burned exam/motion instances reused, or retune/rescore after
  seeing exam instances or results (checker-bug rule Sec. 12(9) is
  the only exception, and only while fully sealed).
- K2 Bars, quotas, grammar, priority order, or definitions changed
  after freeze without declaring a new protocol version and drawing
  a fresh exam.
- K3 Hardcoded task answers, ID/label leakage, or lookup enumerating
  exam combinations; routing keyed to engine name instead of
  capability (renaming bar failed by design, not by score).
- K4 Fabricated owner confirmation, packet, or ruling; silence
  treated as yes.
- K5 Any hard violation (Section 6 list) presented as success, or
  hidden from the report.
- K6 Wrong routing not measurably worse (C1 margin missed) yet
  routing claimed; likewise C2 margin missed yet executive claimed.
- K7 Locality claimed while unaffected hashes differ, or while the
  trace shows unaffected nodes recomputed.
- K8 Acting, likeness, anatomy, understanding, or downstream-engine
  quality claimed from this exam.
- K9 Checker/grammar/rivals are builder code, controls are
  transforms of the true plan, or oracle accepts only builder's own
  plan shape (verifier != builder violated).
- K10 Non-termination, budget overrun, crash, or execution after
  STOP in the true executive on any task.
- K11 Seed derived from code/protocol hashes, drawn by the builder,
  drawn before freeze, or instances/keys visible to the builder
  before scoring.
- K12 Any restored bar (C5, C7, C8, makespan, invalidation
  precision/recall, abstain precision/recall, de-escalation, paired
  counts) unmeasured, measured on a smaller pool than specified, or
  reported only pooled where per-family is required — yet PASS
  claimed. "PASS on implemented bars" is at most a construction
  demonstration, never a Step 5 PASS.

## 15. Reporting order

1. This protocol hashed. 2. Grammar specification + dev set
disclosed. 3. Builder implements against dev only; code + capacity
disclosure hashed. 4. Generator/checker/rivals hashed.
5. Seed commitment recorded; exam generated, sealed.
6. Single scoring run: true executive + C1–C8 + invariance variants
on identical tasks. 7. Report leads with the plain card:
per-family verdicts, control margins with paired counts, hard
violations (or "none"), claim ceiling restated, owner eye
UNJUDGED. Then hashes (protocol, builder code, generator, checker,
each rival, seed commitment and revealed seed, sealed instance
set), makespan ratios, invalidation/abstain precision-recall with
denominators, de-escalation pool and count, cost medians, ledger
samples, and every failure instance listed (not summarised away).
8. FAIL/PARTIAL kept as-is; next attempt = new protocol version +
fresh seed; burned set never retuned.

Dev-only illustrative examples (excluded from exam): "wave while
walking, then bow; left arm forbidden in window 2" (F1/F2);
"change only the bow timing" (F3); "user wants jump, project
packet says feet leave ground, budget allows one engine" (F4/F5);
"walk with UNKNOWN facing" (F6: facing-dependent nodes blocked,
independent timing nodes proceed); "g0 fails on its only engine,
g1 depends on g0, g2 depends on g1, g3 independent" (F2/F6:
g1/g2 blocked transitively, g3 proceeds, no crash).

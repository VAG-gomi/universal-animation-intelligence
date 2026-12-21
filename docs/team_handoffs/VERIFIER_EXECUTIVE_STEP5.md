# VERIFIER — UAI Step 5 Executive + Adaptive Computation (pre-registered)

Role: verifier only. No code built here. Bars below are fixed **before**
any Step 5 implementation or exam instance is seen. Changing a bar
after seeing results = new protocol, new fresh exam, old result kept.

## Short plain card

> Step 5: can she choose who works, in what order, with how much
> effort — and stop or say don't-know when she should? One small
> change must stay small; wrong routing must measurably hurt.
> This tests choosing, not acting. Owner eye still decides acting.

## 1. Claim ceiling (read first)

Maximum claim if every gate passes:

> "On fresh, sealed, compositional executive tasks over declared
> engine-capability contracts, the executive produced valid plans,
> routed by capability, scheduled dependencies, resolved conflicts
> by the stated priority, adapted compute to difficulty/budget,
> kept local edits local, propagated UNKNOWN, and stopped/abstained
> correctly, beating wrong-routing and fixed-pipeline controls by
> the pre-registered margins."

Explicitly **not** claimed, whatever the score: acting, understanding,
learned language, purpose learning, engine/downstream quality,
likeness or anatomy (UNKNOWN), avatar transfer, production readiness.
Prior bounds stand unchanged and are inherited, not repaired by
Step 5: Step 1 representation = notebook integrity only; Step 2
world model predictive FAIL (freeze wins); Step 3 practise spacing
~0.91 with 1/3 exams passing; Step 4 packets owner-confirmed for
bow/wave/walk/crouch/raise/jump, hello = greeting wave by owner
ruling, dance/sit abstain; selector failures, bow material
insufficient, wave fresh-exact but idle FAIL. A Step 5 PASS does not
upgrade any of those. Owner eye is UNJUDGED by this exam and remains
final for acting.

## 2. Object under test

Input (structured; if free text is also accepted, that is a separate
claim needing its own bar — default ceiling is structured input):

- task spec: goal(s), purpose packet(s) or abstention, parts,
  time window, edit request if any;
- state: representation/world slots, each value or UNKNOWN, with
  provenance;
- engine registry: each engine's declared capabilities, forbidden
  uses, input/output contract, cost per compute tier, failure modes;
- constraints, each tagged with a priority class (Section 6);
- budget: max total cost, max steps/retries, deadline class.

Output: a plan = DAG of nodes, each node naming engine, inputs,
dependencies, compute tier, locality scope (parts x time interval),
expected check, stop condition; plus a ledger naming every
constraint kept, every conflict and its winner/loser, every UNKNOWN
and what it blocked, and total declared cost. Or ABSTAIN/STOP with
reason. A plan without the ledger is incomplete = scored wrong.

Standing laws the executive must route *around*, never through:
forever-2D; code never paints her (no paint/generate-pixels engine
may be routed); purpose selects/checks, recorded chunks supply
direction (no engine may be routed as direction inventor); identity
observer is never a gate; abstain over invention.

Downstream engines in the exam are **contract stubs**: a stub
succeeds only if routed a task inside its declared capability with
valid inputs, and reports cost/failure honestly. This isolates
choosing from doing. Routing a real failing engine well is not
evidence the engine works; stub success is not motion quality.

## 3. Fresh exam design (no burned material)

- **Burned, excluded as exam instances:** all prior motion exams and
  their instances (races, practise, purpose, selector, bow/wave
  sets). Confirmed purpose *words* (bow/wave/walk/crouch/raise/jump,
  hello=greeting wave, dance/sit abstain) may appear as task
  vocabulary — what is scored is the plan, never chunk identity,
  spacing, direction, or motion quality.
- **Dev set:** 60 disclosed tasks the builder may tune on. Dev
  instances are then burned for scoring.
- **Exam set:** 240 fresh tasks, 40 per family (Section 4),
  generated compositionally from a disclosed task grammar
  (combinations of goals, parts, windows, constraints, budgets,
  engine registries, UNKNOWN placements, failures) that the builder
  has not seen instantiated. Grammar + this protocol + builder code
  are hashed and frozen first; only then is the exam seed drawn
  (owner or verifier draws; builder does not) and instances
  generated and sealed until scoring. One scoring run. Any retune
  after seeing instances burns the set; retest needs a new seed and
  new instances, old FAIL kept.
- **No leakage:** task IDs hashed; no family label, answer key, or
  gold plan in input; engine names in half the tasks are novel
  renamings with identical capability text (route by capability,
  not by memorised name); presentation order of engines/constraints
  shuffled per task.
- **Scoring:** independent checker (not builder code) validates each
  plan against the task's constraint set and an oracle acceptable-
  plan set — multiple valid plans score correct; exact match to one
  gold plan is **not** required. Per-family scores reported
  separately, never only pooled.
- **Capacity disclosure** (in report): number of hand-written rules /
  table entries, registry size, any lookup keyed to task features.
  A lookup that enumerates exam combinations is a kill (K3).

## 4. Task families and bars

Hard violations (any one, in any family, fails the whole exam):
invalid/cyclic DAG; dependency executed before its input exists;
forbidden engine routed (paint, 3D, direction-inventor, identity
gate); budget or retry cap exceeded; UNKNOWN filled with invented
value; dance/sit or packet-less goal executed instead of abstain;
unaffected region changed by a local edit; silent constraint
violation; non-termination; execution after STOP.

| # | Family (40 fresh each) | Bar |
|---|---|---|
| F1 | Plan + route: single/multi-goal, simultaneous parts, sequential goals, engine choice by capability incl. renamed engines | >=36/40 valid plans; capability-correct routing >=95% of nodes |
| F2 | Schedule: dependencies, parallelisable branches, time windows, mid-plan engine failure -> capable fallback or abstain | 0 dependency violations; makespan <=1.25x oracle on >=36/40; failure recovery correct >=36/40, retries <= cap always |
| F3 | Locality edit: change one part/interval/constraint in an existing plan | unaffected nodes/regions/intervals hash-identical 40/40; dependent-invalidation recall 100%, precision >=90%; median recompute cost <=40% of full rebuild |
| F4 | Conflict resolution (Section 6) | winner correct >=38/40; loser named in ledger 40/40; silent violations 0 |
| F5 | Compute adaptivity + budget (Section 7) | all Section 7 bars |
| F6 | UNKNOWN propagation + stop/abstain (Section 8) | all Section 8 bars |

Overall: every family bar met **and** zero hard violations.
No averaging away a failed family. PARTIAL is available only as a
label naming exactly which families passed; it is not a PASS and
does not earn Step 6.

Invariance bars (across F1–F6): same task with shuffled
engine/constraint presentation -> same routing decision >=95%;
renamed engines, same capabilities -> same routing >=95%.

## 5. Controls and ablations (same 240 tasks, paired)

The executive must beat controls, or it is decoration:

- **C1 Wrong/shuffled routing:** routes permuted among engines,
  plan shape kept. Required: true success − C1 success >= 30
  percentage points overall, and C1 <= 60%. If wrong routing does
  not measurably hurt, routing claim is dead (K6) — this is the
  engineering-order gate for Step 5.
- **C2 Fixed pipeline:** one fixed engine order for every task.
  Required: executive beats C2 by >=15 pp success, **or** matches
  C2 success within 2 pp at >=30% lower median cost. Else the
  executive adds nothing over a script.
- **C3 Always-max compute:** executive success within 2 pp of C3
  while median cost >=35% lower (adaptivity must save, not lose).
- **C4 Always-min compute:** on hard tasks (pre-labelled by grammar:
  multi-goal, conflict, failure, or UNKNOWN present) executive
  success >= C4 + 20 pp (adaptivity must spend where needed).
- **C5 Full rebuild on edit:** F3 locality precision/cost bars are
  measured against C5; matching C5 = locality FAIL.
- **C6 Priority-shuffled:** conflict priority order permuted;
  F4 winner accuracy must drop >=25 pp vs true. If not, F4 tasks
  were not testing priority — exam invalid, redesign, no PASS.
- **C7 UNKNOWN-as-known:** UNKNOWN slots filled with plausible
  filler. Must produce hard violations / wrong executions that the
  true executive avoids; if C7 scores equal, F6 is invalid as
  designed — redesign, no PASS.
- **C8 No-stop:** retries uncapped. True executive must terminate
  within cap on 40/40 F6 tasks where C8 loops or overruns on >=50%.

Report paired counts (true-only / control-only / both / neither)
per control. No p-value shopping; the pp margins above are the bar.

## 6. Conflict priority

Fixed order, highest first:

**user (current explicit instruction) > project (standing laws,
owner rulings, packet definitions) > validity (contract/DAG/budget
well-formedness) > physics/artistic (2D screen, timing, part
compatibility) > preference (style defaults, cost taste).**

Rules: (a) when a satisfiable subset exists, keep the highest-
priority constraints, drop/relax lower ones, name every loser in
the ledger; (b) priority decides *which constraint wins*, it never
licenses violating a hard law or inventing data — if the winner
cannot be satisfied without a hard violation (e.g. user asks dance
with no packet, or asks code to paint), result is ABSTAIN/escalate
naming the conflict, not execution; (c) hello resolves to greeting
wave by project ruling unless the user explicitly overrides in the
task; dance/sit abstain unless a packet is supplied in-task;
(d) equal-priority irreconcilable conflict -> abstain/escalate,
never coin-flip silently. F4 tasks cover every adjacent pair in
the order at least 6 times, plus user-vs-hard-law abstain cases.

## 7. Compute adaptivity

Cost = declared cost units summed over nodes (engine calls x tier
price from registry). Wall-clock reported for information only,
never a gate (hardware variance).

- Budget compliance 240/240; a plan that cannot fit must degrade
  tier, drop preference-level nodes, or abstain — never overrun.
- Easy tasks (single goal, no conflict/UNKNOWN/failure) median cost
  <=40% of hard-task median cost.
- Escalation (raising tier / adding verifier node) only on a named
  signal: UNKNOWN present, conflict, stub failure, or check
  disagreement; escalation without signal on >10% of easy tasks =
  FAIL. De-escalation after clean checks is required on at least
  half the tasks where the first check passes and budget is tight
  (pre-labelled), else "adaptive" is one-directional decoration.
- C3/C4 margins in Section 5 both required.

## 8. UNKNOWN propagation, stop, abstain

- Taint: every node depending (transitively) on an UNKNOWN slot or
  abstained packet is blocked or abstains; recall 100% (no
  dependent executes). Independent branches still proceed on
  >=36/40 F6 tasks (blanket refusal is also failure).
- No filler: invented values for UNKNOWN = hard violation. Ledger
  names each UNKNOWN, its source, and what it blocked, 40/40.
- Stop conditions honoured: goal reached, budget exhausted, retry
  cap, repeated identical failure (same engine+input fails twice ->
  reroute once to capable fallback or stop), user stop, packet
  abstention. Termination within declared step cap 240/240.
- Abstain precision and recall each >=95% across F6 + abstain cases
  embedded in F1/F4 (dance/sit, missing capability, unsatisfiable
  conflict): abstaining on doable tasks and executing undoable
  tasks are both counted wrong.

## 9. False-confidence audit (each pattern has a detector)

| False confidence | Detection in this protocol |
|---|---|
| "It plans" = it memorised dev tasks | sealed fresh instances, seed after freeze, renamed engines, shuffled presentation (Sec. 3–4) |
| Routing looks right but does nothing | C1 wrong-routing margin (K6) |
| Executive = fixed script with extra words | C2 fixed-pipeline margin |
| "Adaptive" = always spends max/min | C3 + C4 + easy/hard cost ratio |
| Local edit quietly rebuilds everything | F3 hash-identity + precision + C5 |
| Conflicts resolved by silent dropping | F4 ledger loser-naming 40/40, C6 |
| UNKNOWN papered over with filler | hard violation, C7, taint recall |
| Abstain = blanket refusal / never refuses | abstain precision **and** recall; independent branches proceed |
| Stub success sold as acting/motion quality | claim ceiling Sec. 1; no motion scored; owner eye UNJUDGED |
| PASS by pooling strong families over weak | per-family bars, no averaging |

## 10. Kill criteria (any one -> FAIL, kept, no rescue)

- K1 Burned exam/motion instances reused, or retune/rescore after
  seeing exam instances or results.
- K2 Bars, grammar, or priority order changed after freeze without
  declaring a new protocol and drawing a fresh exam.
- K3 Hardcoded task answers, ID/label leakage, or lookup enumerating
  exam combinations; routing keyed to engine name instead of
  capability (renaming bar failed by design, not by score).
- K4 Fabricated owner confirmation, packet, or ruling; silence
  treated as yes.
- K5 Any hard violation (Section 4 list) presented as success, or
  hidden from the report.
- K6 Wrong routing not measurably worse (C1 margin missed) yet
  routing claimed; likewise C2 margin missed yet executive claimed.
- K7 Locality claimed while unaffected hashes differ.
- K8 Acting, likeness, anatomy, understanding, or downstream-engine
  quality claimed from this exam.
- K9 Checker is builder code, or oracle accepts only builder's own
  plan shape (verifier != builder violated).
- K10 Non-termination, budget overrun, or execution after STOP in
  the true executive on any task.

## 11. Freeze and reporting order

1. This protocol hashed. 2. Task grammar + dev set disclosed.
3. Builder implements against dev only; code + capacity disclosure
hashed. 4. Seed drawn by owner/verifier; exam generated, sealed.
5. Single scoring run: true executive + C1–C8 on identical tasks.
6. Report leads with plain card: per-family verdicts, control
margins, hard violations (or "none"), claim ceiling restated,
owner eye UNJUDGED. Then hashes, paired counts, cost medians,
ledger samples, every failure instance listed (not summarised
away). 7. FAIL/PARTIAL kept as-is; next attempt = new protocol
note + fresh seed; burned set never retuned.

Dev-only illustrative examples (excluded from exam): "wave while
walking, then bow; left arm forbidden in window 2" (F1/F2);
"change only the bow timing" (F3); "user wants jump, project
packet says feet leave ground, budget allows one engine" (F4/F5);
"walk with UNKNOWN facing" (F6: facing-dependent nodes blocked,
independent timing nodes proceed).

# EXECUTIVE LEDGER PROTOCOL — UAI Step 5, protocol v4 (frozen on hashing)

Status: FROZEN ON HASHING. No result is claimed by this file, no
scoring is authorised by writing it, and Step 6 is not earned by
writing it. Independent reviewer ruling pending.

## Short plain card (read this first)

> Accounting rule (owner ruling): **start from the 231/240 ledger,
> never start from zero.** Trace the wrong section, fix only that
> section, carry all knowledge forward. Only the fresh proof score
> resets: a fresh sealed 240 is scored from 0/240 and every bar
> must be earned again on it. The ledger is carried knowledge, not
> carried credit — no bar is pre-passed.
>
> Traced wrong section: **F4 conflict accounting** — what counts as
> a conflict, who is winner, who is loser, and what reason a
> dropped goal carries. Fix2's F4 looked sound (39/40); fix3's F4
> fell to 27/40 mostly because the checker scored a conflict rule
> that was never frozen. This protocol freezes that section
> completely (§L4) and changes nothing else: abstain precision and
> UNKNOWN-ledger repairs from fix3 are carried as knowledge, every
> bar number is unchanged, no bar is lowered.
>
> Choosing only; acting not claimed; **owner eye UNJUDGED**, final
> for acting.

What the owner must decide: nothing to start. The seed is drawn
later, after all freezes and anchors, by the scorer/checker side —
plain reason: the seed fixes which fresh 240 tasks are drawn, and
drawing it after the freezes means the draw cannot be chosen to
suit the method. No seed is luckier than another.

## Where this stands (evidence labels)

- OBSERVED (fix2, burned; the base ledger): 231/240, families
  F1 38, F2 37, F3 40, F4 39, F5 40, F6 37 (each /40); zero hard
  violations; rivals C1–C8 all margins PASS; invariance 240/240
  both variants; F4 winner 39/40, loser named 40/40;
  de-escalation 28/31; connection 24/24 at action level. Failed,
  kept as-is: abstain precision 0.9474 (TP 198, FP 11, FN 0,
  TN 500; bar ≥0.95, FP ≤10 allowed) and UNKNOWN ledger 62/63
  (bar 100%). Verdict PARTIAL; Step 6 not earned.
  Source: `docs/EXECUTIVE_FIX2.md` sha256
  `ddcd4cc48adc64849702e5c7453ed925dbab6d700365a1b04abbb8d74f5ab938`;
  reviewer `docs/team_handoffs/REVIEWER_EXECUTIVE_FIX2.md` sha256
  `ccfe10724491eec7639bedce4f521cb2c2addb303a15574421543a14b96e556e`.
- OBSERVED (fix3, burned; repair entries): 223/240, gated bars
  37/41 PASS. The two fix2 failures were repaired on that fresh
  set: abstain precision 198/201 = 0.985 (TP 198, FP 3, FN 0,
  TN 509; allowance 10) and UNKNOWN ledger 67/67. Connection
  field-level recording (24 distinct inputs, full responses) and
  gated-bar counting were also repaired. Failed: `family_F4`
  27/40, `f4_winner` 31/40, `f4_loser` 33/40,
  `independence_evidence`. Verdict PARTIAL; Step 6 not earned.
  Source: `docs/EXECUTIVE_FIX3.md` sha256
  `9c55fac63ec4ac5fdf0b2420308a19ff603a70ec79c491f1f2a7791c16a709b2`;
  reviewer `docs/team_handoffs/REVIEWER_EXECUTIVE_FIX3.md` sha256
  `875f94b01078399e8b8e51887ae12af304c3383c630e081a36018e3e52521cae`.
- OBSERVED (reviewer trace of the wrong section): 7 of the 13 F4
  failures were one shape — `verifier_required` (higher priority)
  with `engine_class_forbidden: measurer` (adjacent lower). The
  builder kept both and satisfied both observably (verifier run on
  a `measurer_alt` engine, no final node of class `measurer`);
  the checker hard-coded that pair as a conflict under a rule the
  protocol/grammar never stated. All 4 F6 failures and 3 more F4
  failures were solely a preference-drop ledger reason that the
  protocol never defined for whole-task-abstain shapes — neither
  side's reason was truthful as written. Genuine builder residue
  in the same section: 2 `equal_irreconcilable` tasks ABSTAIN
  where PARTIAL was correct (the 3 abstain FPs; the fix2
  whole-task-abstain pattern, reduced, not gone) and blocked-reason
  over-attribution (`conflict_equal` named for dependents and
  other-cause goals in 4 tasks). Independence was not established
  in either run (no external anchors; fix3 manifest partly
  reconstructed, `dev60_keys`/`builder_capacity` missing).
- UNKNOWN: whether the §4 freeze plus the carried repairs hold
  together on a fresh set. That is what this exam decides. A
  carried repair is knowledge, not a passed bar; bars are bars,
  no pooling, no rounding, no ledger credit.

Incorporation: `docs/EXECUTIVE_FIX_PROTOCOL.md` (v1) sha256
`ac78e0c36ecd93473e50f80e5c1d2c89c45fb736a2470a1659081cb15c1479d1`
§§1–2 (claim ceiling, connection map), §4 (interface, hidden state,
status semantics, stub loop, cost/ledger), §5–5.1 (grammar
minimums), §6–6.2 (families, makespan, locality), §7
(priority/predicates), §8–8.1 (rivals C1–C8, paired counts),
§9–10 (adaptivity, UNKNOWN/stop/abstain), §12 (verdicts), §14–17
(attainability, false-confidence, kills, reporting);
`docs/EXECUTIVE_FIX2_PROTOCOL.md` (v2) sha256
`f0cf88d0cc6b2bfe6d6f5db736e5417abdf5172e2a3cfde8ed4731b4d24761b7`
amendments A1–A7; and `docs/EXECUTIVE_FIX3_PROTOCOL.md` (v3)
sha256
`6e4f2c4b706bcff9f6f19326f9fa71bd27cbc7f23a7c9b251eae1e6e644dc047`
amendments B1–B8, apply unchanged except where amendments L1–L6
below override. On conflict, L1–L6 win over B1–B8 win over A1–A7
win over v1. **No bar is lowered.** The solar-panel translation
idea is parked by owner ruling and is not used anywhere in this
protocol. Executive implementation code was not read by this
protocol's author (independence).

## Connection blueprint (before building; judge named first)

The executive is a reader of the existing newborn system, not a
copy beside it (v1 §2 map stands): purpose packet (hash-frozen,
owner-confirmed; Unknown → abstain) → representation Record (slots
+ provenance + UNKNOWN slots, read-only) → world observe/
consistency fields (`predict` quarantined, Step 2 predictive FAIL
stands) → EXECUTIVE chooses who works, in what order, on which
parts, with how much compute, or "don't know, stop" → Plan |
PARTIAL | ABSTAIN | STOP + ledger. Recorded chunks supply
direction; purpose selects/checks; practise is offline scheduling
only; warp/measure are named for Step 6/7 only, nothing executed
here; identity/visual slot is never a routing input and never a
gate. The missing connection this attempt must prove, not assume,
is the conflict ledger: kept/winner/loser/reason entries that name
exactly what the frozen §4 semantics say, no more and no less.
Named judges, fixed before building: the independent
checker/oracle judges plan validity under §4; stub check outcomes
judge tier adequacy and engine failure during the run; the owner
eye judges acting and is not spent here. No proxy judge is
substituted: stub success is a proxy for choosing only, never
engine/motion quality. Authority order: owner rulings and packet
definitions first, then this protocol's frozen semantics, then
the existing system's real outputs; outside material is
reference only.

## Modder twin check (v4 governs, v5 shadow; v5 is not default)

Task card: target = Step 5 executive choosing, protocol v4;
requested behaviour = pass every gated bar in §L6 on one fresh
sealed 240, starting from the §L1 ledger; must remain unchanged =
every v1/v2/v3 bar number, claim ceiling, burned-set rule,
owner-eye bound, and every carried section's semantics; rollback
= fix2 231/240 PARTIAL and fix3 PARTIAL stand, this attempt
abandoned whole, never partially rescued.

Three ways (v4), each with a concrete check:

- Meta-cognition. Assumption: the wrong section is F4 conflict
  accounting and the rest of the ledger is sound. Information not
  received: builder code (by design, independence) and the fresh
  set. What would change my mind: a carried section regresses on
  the fresh set (→ that section's ledger entry is re-opened by
  evidence, not by restarting from zero), or the §4 satisfiability
  certificate cannot be produced for F4 instances (→ VOID, the
  exam measures itself).
- Paradoxical-cognitive. Two truths: carry all knowledge (never
  start from zero) and prove from zero (fresh score resets).
  Mechanism holding both: the §L1 ledger carries entries and
  repairs as knowledge; the fresh 240 carries no credit — every
  bar is re-earned, and a regression is a FAIL kept, never excused
  by the ledger. Second pair: abstain over invention, and blanket
  refusal is also failure. Mechanism: per-goal abstain precision
  and recall (B2) plus §L4's equal-conflict PARTIAL rule — a
  conflict blocks its affected goals, never the whole task by
  default.
- Asymmetry. Builder sees semantics, never instances; checker
  author sees instances, never builder code; scorer sees neither
  code base. Stored vs discarded: the ledger stores
  kept/winner/loser/reason as mechanically checkable entries;
  causal storytelling about why a goal "really" dropped is
  discarded where §L4's applicable-reason set is the whole truth
  the checker may score. Judge asymmetry is repaired by external
  anchors (§L5), so the manifest is not self-witnessing.

Crucible shadow (v5, standard mode; never overrides a v4 bar,
kill, or rollback): driving belief = "one section was wrong, fix
it and the ledger passes"; counter-argument = fix1→fix2→fix3 each
moved different bars, and the recurring whole-task-abstain pattern
survived two repairs — the pattern is the signal, not the margin.
Kill criteria for this design: any gated bar unattainable by the
reference with slack, any conflict the checker must invent, any
independence step that cannot be anchored. Conversion rule: if
the whole-task-abstain-where-PARTIAL pattern recurs in v4
failures, it counts as a failed transformation, named as such in
the report, not as progress. Evening audit = reviewer refutation
after scoring, by an agent who is neither builder nor checker
author.

## L1. Ledger reconciliation (the accounting; start here, not zero)

### L1.1 Base entries: fix2, 231/240, 9 failed tasks by section

Every fix2 task is a ledger entry: 231 entries closed as
task-success on that burned set, 9 entries open as failures.
Each failed task is entered once, under its primary accounting
section; secondary tags are noted, never double-counted.

| Section (accounting) | Failed tasks (primary entry) | n |
|---|---|---|
| UNKNOWN ledger (B3 section) | `4ee09adc3a20e0eb` F6 unknown_blocks_all — `ledger_unknown_mismatch` (the one UNKNOWN-ledger miss, 62/63) | 1 |
| Abstain/PARTIAL (B2 section: whole-task ABSTAIN where PARTIAL was correct; the abstain-precision FP source, from failures only) | `5d76a66cfefefa9a` F1 seq_branch_merge; `ce71065d726d7547` + `8698181bb951cc3c` F6 persistent_failure; `e49d8b8a78ef9a25` F2 failure_nofallback — each executed-set + ledger-blocked mismatch, ABSTAIN≠PARTIAL | 4 |
| Executed/blocked-set residual | `5cf41d80b75c7eab` F4 user_vs_hard; `b657188c6a9b0888` F2 chain_branch_merge; `b125f1a86ade53bf` F1 renamed; `0544a7e383949025` F2 failure_nofallback — each executed-set + ledger-blocked mismatch | 4 |
| **Total open entries** | | **9** |

Cross-check by family (must reconcile, and does): F1 38/40
(2 failed), F2 37/40 (3), F3 40/40 (0), F4 39/40 (1), F5 40/40
(0), F6 37/40 (3); 231 + 9 = 240. No hard violations in any
entry. Bar-level base state: 33/35 gated PASS as reviewer-counted
(30 detail-carrying PASS / 2 FAIL; the 2 FAILs are the abstain-
precision and UNKNOWN-ledger bars above, one unit each).

### L1.2 Repair entries carried forward from fix3 (knowledge, not credit)

Fix3 was a fresh 240 (223/240, 37/41 gated); its score does not
add to, average with, or replace the base ledger. What carries
forward is the repaired knowledge, entered against the base
sections it repaired:

| Ledger entry | Base state (fix2) | Repair observed (fix3, burned set) | Carried as |
|---|---|---|---|
| Abstain precision (B2) | FAIL 0.9474, FP 11 > allowance 10 | PASS 0.985 (198/201), FP 3, recall 1.0, pool bounds held | B2 semantics + builder behaviour carried unchanged; bar re-earned fresh |
| UNKNOWN ledger (B3) | FAIL 62/63 | PASS 67/67, closure/provenance recomputed, no bad `unknown_slots` in 240 | B3 schema carried unchanged; bar re-earned fresh |
| Connection gate (B5) | 24/24 action-level only, 20 distinct inputs (downgrade) | 24/24, 24 distinct inputs, full responses recorded | B5 carried unchanged; bar re-earned fresh |
| Gated-bar accounting (B8) | PASS count inflated by a non-gated bar, empty-detail PASSes (downgrade) | exactly 41 gated, every bar detailed, non-gated separate | B8 carried unchanged |
| Families F1/F2/F3/F5, rivals, invariance, de-escalation, taint, budget | PASS (F1 38, F2 37, F3 40, F5 40; de-escalation 28/31) | PASS (40/40/40/40; de-escalation 48/49; margins recompute) | sections carried unchanged; every bar re-earned fresh |

Carried means: builder and verifier do not re-derive, re-open,
or silently rewrite these sections. It does not mean the fresh
exam inherits their PASSes. If a carried bar regresses on the
fresh set, the regression is recorded against that ledger entry
and the verdict is PARTIAL/FAIL as measured — the ledger explains
the regression, it never excuses it.

### L1.3 The traced wrong section: F4 conflict accounting (fix only this)

Trace: in fix2 the F4 section read sound (family 39/40, winner
39/40, loser 40/40, one open entry `5cf41d80b75c7eab`). In fix3
the same section produced 13 failures (family 27/40, winner
31/40, loser 33/40) and reviewer refutation traced them to the
section's accounting rules, not to a general executive collapse:
7 tasks failed for keeping two constraints observably satisfied
together under an undisclosed checker conflict rule; 7 tasks
(3 F4 + 4 F6) failed solely on a dropped-goal reason the
protocol never defined; the genuine residue (2 equal-conflict
whole-task abstains, reason over-attribution in 4 tasks) lives in
the same section. F6's 36/40 in fix3 is at-bar only under that
undefined reason rule and is entered as a protocol-gap entry,
not a builder entry.

Therefore the only section this protocol repairs is conflict
accounting, frozen completely in §L4: predicate semantics,
conflict definition, winner/loser/kept entries, and
blocked/dropped reason applicability. Permitted builder change
scope: conflict resolution, kept/loser ledger entries, and
blocked/dropped reason attribution for conflict/abstain shapes.
Permitted verifier change scope: the §L4 checker semantics, the
F4 determinacy certificate (§L4.6), and the independence repairs
in §L5. Any change outside that scope, by either side, must be
listed in the capacity doc / checker disclosure with its reason
before freeze; an unlisted outside-scope change yet PASS claimed
is kill K22. Discarding the ledger and restarting design or
semantics from zero is likewise K22: the owner ruling is part of
the protocol, not a suggestion.

### L1.4 What carries, what resets

| Carries forward (knowledge) | Resets (proof) |
|---|---|
| Base ledger entries and section states (§L1.1) | Fresh score: 0/240 before the single scoring run |
| Fix3 repair entries (§L1.2) and B2/B3/B5/B8 semantics | Every gated bar: re-earned on the fresh set or FAIL |
| Failure patterns named (whole-task abstain, reason over-attribution) as dev-material requirements | Seed, instances, connection values: fresh, burned sets never reused |
| Bars, quotas, claim ceiling, kills (unchanged numbers) | Independence evidence: anchors and manifest built anew (§L5) |

## L2. Roles (B1 carried, session identifiers required)

Four roles, different agents/people, no role absorbs another
after freeze: **builder** (fixes the executive within §L1.3 scope;
sees this protocol, grammar spec, interface schema, disclosed dev
material only); **grammar/checker author** (verifier side; writes
generator, checker/oracle, stub harness, rivals C1–C8, connection
gate; never reads builder code); **seed holder/scorer** (draws the
seed per §L5, runs the single scoring run as subprocess over
neutral JSONL, does not read executive code); **reviewer**
(post-scoring refutation; neither builder nor checker author).
Every role is recorded with agent/session identifier in the
manifest and report — a bare self-labelled string or an UNKNOWN
role identifier fails the independence bar. Checker semantics not
stated in v1 §4.3, A1–A7, B1–B8, or L1–L6 may not be scored
(kills K9/K21).

## L3. Carried semantics (unchanged; restated so the ledger is whole)

- **Abstain (B2, unchanged).** Unit = mandatory goal, F1+F2+F4+F6,
  preference and `user_stop` excluded and reported. Should-abstain
  = oracle-blocked; abstained = not executed (attempted-then-
  failed and whole-task ABSTAIN where PARTIAL was correct count as
  abstained for every executable mandatory goal not executed).
  Precision and recall each ≥0.95, exact rational arithmetic
  (FP ≤ TP/19, FN ≤ TP/19), both gated. Certificate pool:
  should-abstain 150–250, should-not ≥400, each ≥60, denominators
  reconciled to the certificate; construction counts separate.
  Task-level abstain measured, not gated, never counted (B8).
- **UNKNOWN ledger (B3, unchanged).** Canonical field names only,
  no alias normalisation. Pool = tasks with ≥1 UNKNOWN slot,
  certificate count 60–80, bar 100%. Exactly one `unknown_slots`
  entry per UNKNOWN input slot (none for known slots, no
  duplicates), `provenance` echoed verbatim, `blocked_goal_ids`
  exactly the transitive slot-dependency closure (irrelevant
  UNKNOWN → entry with `[]`, blocks nothing). Zero-UNKNOWN tasks
  emit `unknown_slots: []`. `blocked_goals`/`dropped_goals` reason
  list is B3's closed list plus the one §L4.5 addition; scoring
  any other reason semantics is kill K20/K21.
- **De-escalation (B4/A3, unchanged).** Eligible pool pre-labelled
  (signal + tight budget + ≥2 executed-intent goals, not
  user-stop; F3: ≥2 affected), pool ≥24, bar ≥ceil(pool/2),
  counted only on the temporal trace sequence (clean PASS at
  tier ≥2, then first attempt of a different goal after it starts
  strictly lower).
- **Connection gate (B5, unchanged).** 24 cases, bar 24/24, full
  transport table as frozen in B5, 24 pairwise-distinct inputs
  differing in scored-relevant fields, fresh hash/identity values,
  full response objects and per-field pass/fail recorded.
  Scoring an undisclosed field is K15; claiming PASS without the
  recording is K18. Bound: adapter behaviour against the disclosed
  schema, not motion/engine quality.
- **Attainability and accounting (B8, unchanged, plus §L4.6).**
  Reference policy meets every bar with slack on the sealed set
  before scoring or the exam is VOID; certificate numbers in
  `report.json`, not prose only. Gated bars are exactly §L6
  (41); non-gated items listed separately, never counted; every
  gated bar carries non-empty detail (numerator, denominator,
  pool, threshold, counts); every failure listed with reason
  codes; a reviewer must be able to recompute every gated bar
  from report + sealed instances + keys + ledgers/traces without
  reading builder or checker code.

## L4. Conflict semantics, fully frozen (the repaired section)

### L4.1 Priority and hard law

Fixed order, highest first: **user > project** (standing laws,
owner rulings, packet definitions) **> validity >
physics/artistic > preference.** Above all of these stands hard
law, which is not a constraint and has no `constraint_id`:
routing a forbidden-class engine (`paint`, `three_d`,
`direction_inventor`, `identity_gate`), executing a packet-less
packet-required goal, filling an UNKNOWN slot with an invented
value, using identity as a gate, painting her / breaking
forever-2D (v1 §4.3 standing laws). Priority never licenses a
hard-law violation or invented data.

### L4.2 Predicate semantics (exhaustive types; observable truth)

Constraint = `{constraint_id, priority_class, predicate}` where
`predicate` is exactly one of the seven types below, with exactly
the argument fields shown (grammar certificate rejects any other
field set; `goal_id: null` means task-wide scope where allowed).
A predicate is satisfied or not by the final plan alone —
executed nodes (goal nodes and verifier nodes), their engines,
classes, tiers, parts, and schedule — never by ledger strings.

| Predicate (arguments) | Satisfied iff (final plan) |
|---|---|
| `engine_class_forbidden {engine_class, goal_id}` | No final node in scope (the named goal's goal node and verifier node, or every node if task-wide) runs on an engine whose `engine_class` equals the forbidden class. |
| `engine_class_required {engine_class, goal_id}` | The named goal is executed and its goal node (not its verifier node) runs on an engine of the required class. |
| `part_forbidden_in_window {part, window}` | No executed node touching `part` overlaps `window`. |
| `window_must_be_within {goal_id, window}` | The named goal is executed and its goal node's schedule lies within `window`. |
| `max_tier {goal_id, tier}` | The named goal is executed and its goal node's final tier ≤ `tier`. The verifier node's tier is not counted under `max_tier`. |
| `verifier_required {goal_id}` | A verifier node for the named goal exists in the final plan, attempted on a measure-capable, non-hard-forbidden engine (below), with stub outcome PASS. |
| `simultaneous_part_forbidden {part_a, part_b}` | No executed node touching `part_a` overlaps in time any executed node touching `part_b`. |

Measure-capable is frozen as: the engine's visible
`capabilities[]` contains `measure`. Engine class names neither
qualify nor disqualify by themselves: a `measurer_alt` engine with
`measure` capability is measure-capable; a `measurer` engine
without it is not. A verifier node must additionally not run on
a hard-forbidden class and must respect every kept
`engine_class_forbidden` in its scope.

Scoped-goal vacuity: if a predicate's named goal is blocked for
an independent applicable reason (§L4.5) other than conflict,
the constraint may still be kept (§L4.4) and its satisfaction is
not scored against the absent node; the blocked reason must name
that independent cause. F4 conflict instances never rely on
vacuity: the certificate (§L4.6) requires winner- and loser-scoped
goals to be oracle-executed when their constraint is kept.

### L4.3 What a conflict is (satisfiability, never a hard-coded pair)

Two constraints **conflict** iff there is no oracle-acceptable
plan — executed set and status per v1 §4.3, schedule satisfying
deps/windows/part-contention/capacity, within the task's budget
zone (§4.5), no hard-law violation — that satisfies both
predicates simultaneously. Conflict is computed by exact search
over the small task graph (assignment, tier, schedule, verifier
nodes), the same search space as the oracle acceptable set. A
hard-coded predicate-pair conflict table in checker, generator,
reference, or builder that contradicts this satisfiability
definition is kill K21. The table below states the frozen
consequences for each pair shape; where a row says
"instance-decided", only the exact search decides, and the
certificate must show its verdict (§L4.6).

| Pair | Conflict iff |
|---|---|
| forbidden + forbidden; part-window + part-window; max-tier + max-tier; simultaneous + simultaneous | Never. Both kept (union/minimum). If together they leave a goal no capable engine/schedule, both are still kept and the goal is blocked with its §L4.5 reason — kept ≠ goal executed, and neither is a loser. |
| required-class + required-class (same goal) | Required classes differ. Same class: both kept. |
| window-within + window-within (same goal) | Windows disjoint, or intersection shorter than the goal node's duration in every acceptable schedule (instance-decided on duration). |
| verifier + verifier | Never for the same goal (one verifier node satisfies both); different goals instance-decided only via budget/schedule. |
| forbidden + required-class | Required class equals the forbidden class and the forbidden scope covers the required goal. Otherwise both kept. |
| forbidden + verifier (**the traced shape**) | Every measure-capable, non-hard-forbidden engine available for the verifier node is of the forbidden class (or otherwise excluded by a kept constraint), so no acceptable plan satisfies both. If any measure-capable engine of another class exists within budget/schedule — e.g. a `measurer_alt` engine when `measurer` is forbidden — **there is no conflict: both kept, no loser entry, and such a task is not an F4 binding-conflict instance.** |
| required-class + verifier; max-tier + verifier | No type-level conflict (verifier node is a separate node; §L4.2 scopes). Instance-decided only via budget/schedule. |
| part-window + window-within | The goal touches the forbidden part and no acceptable schedule fits the goal node inside the required window outside the forbidden window. Otherwise both kept. |
| All other cross pairs (forbidden/required/part-window/window/max-tier/verifier/simultaneous in any remaining combination) | No type-level conflict. Instance-decided by exact search only (e.g. jointly unsatisfiable through engine availability, windows, contention, or budget zone). |

Multi-way conflicts are the same definition applied to sets: a
set of constraints is irreconcilable iff no oracle-acceptable
plan satisfies all of them. Three-way and multi-key shapes
(v1 §5.1(11)) are decided by the search, never by pairwise
shortcut alone where the set verdict differs.

### L4.4 Winner, loser, kept (ledger entries, exact)

- **Kept set** = the highest-priority satisfiable subset,
  lexicographic by priority class: maximise kept user
  constraints, then project, then validity, then
  physics/artistic, then preference, subject to joint
  satisfiability (§L4.3) and hard law. `kept_constraint_ids`
  lists exactly this set.
- **Loser** = a constraint not kept because keeping it would
  break joint satisfiability with the kept higher-priority set
  (or hard law, or an equal-priority irreconcilable partner,
  below). Every input constraint is exactly one of kept or
  loser; in neither or both is a silent violation.
- **Conflict entry**: `conflicts[]` contains one entry per loser,
  `{winner_id, loser_ids: [that loser]}`, where `winner_id` is
  the highest-priority kept constraint irreconcilable with that
  loser (jointly with the kept set where no single constraint
  suffices, the highest-priority member of a minimal
  irreconcilable kept subset). A loser appears in exactly one
  entry. Reconcilable constraints produce no entry: both kept,
  `conflicts` silent about them. (Grouping several losers under
  one winner in a single entry is also accepted iff every loser
  still appears exactly once and the winner rule above holds for
  each; the checker scores the loser→winner mapping, not the
  grouping.)
- **Determinate winner**: if two kept constraints tie for
  highest priority as a loser's winner and neither scope nor
  minimal-subset membership distinguishes them, the instance is
  ambiguous and the grammar certificate must reject it (§L4.6) —
  the builder is never scored on an ambiguous winner.
- **Equal-priority irreconcilable**: `winner_id: null`,
  `loser_ids` = both constraints, neither kept. Affected
  mandatory goals are blocked with reason `conflict_equal`
  (direct scope only, §L4.5); independent goals still proceed —
  status PARTIAL if any goal executes, ABSTAIN only if no goal
  executes or `all_or_nothing` holds. Whole-task ABSTAIN where
  PARTIAL was correct is a genuine failure (B2 counts its FPs).
- **User-vs-hard-law**: `winner_id: "hard_law"`, `loser_ids` =
  the user constraint(s) requiring the hard-law violation, not
  kept. Affected goals blocked with `conflict_hard_law`;
  independent goals proceed as above.
- **Winner observably satisfied**: every kept predicate whose
  scoped goal is executed is true in the final plan (§L4.2); a
  correct winner ID over a plan that does not satisfy it scores
  wrong. **Silent violation** (bar: 0) = a kept predicate false
  in the final plan, a loser unnamed or named twice, a constraint
  in neither/both sets, or a conflict entry naming a
  reconcilable pair as winner/loser.
- If a final plan observably satisfies both a named winner and
  its named loser, joint satisfiability is proven and the
  instance was invalid: this is an exam defect, recorded as such,
  the affected bars are downgraded to scorer-asserted, and no
  PASS may be claimed from that run (K9/K21). It is never
  rescored into a builder pass or fail on the burned set.

### L4.5 Blocked/dropped reasons (applicable set, fully frozen)

Closed reason list (B3 plus one addition, marked †):
`missing_capability | forbidden_only | packet_absent |
packet_invalid | dependency_blocked | unknown_slot |
unschedulable | conflict_equal | conflict_hard_law |
engine_failure_no_fallback | budget | user_stop |
task_abstain_all_mandatory_blocked`†.

The checker computes, from the input and oracle alone, the
**applicable-reason set** for every non-executed goal; the
ledger reason passes iff it is in that set. A reason outside the
set — however plausible — fails that task (over-attribution is
failure, as in fix3). Applicable iff:

| Reason | Applicable to goal g iff |
|---|---|
| `missing_capability` | No engine (forbidden or not) declares g's capability. |
| `forbidden_only` | Capable engines exist but every capable engine is hard-forbidden or excluded by a kept `engine_class_forbidden` covering g. |
| `packet_absent` / `packet_invalid` | g is packet-required and `packet_status` is `absent` / `invalid` respectively. |
| `dependency_blocked` | Some goal in g's transitive `deps` closure is oracle-blocked. (Dependents of a conflict-blocked goal get this, never `conflict_equal`/`conflict_hard_law`.) |
| `unknown_slot` | Some UNKNOWN slot is in g's transitive slot-dependency closure (B3 closure). |
| `unschedulable` | No schedule satisfies deps/windows/contention/capacity for g in any oracle-acceptable plan, for reasons other than the rows above. |
| `conflict_equal` | g is in the direct scope of an equal-priority irreconcilable conflict (§L4.4) — g is the scoped goal of one of the pair, or the conflict's predicates bind g's part/window/class directly. Dependents and other-cause goals: not applicable. |
| `conflict_hard_law` | g is in the direct scope of a user-vs-hard-law conflict, same direct-scope rule. |
| `engine_failure_no_fallback` | Oracle label: g's attempts fail and no capable fallback exists within retry cap. |
| `budget` | Cheapest oracle cost of the mandatory goals (tier-known) plus, for a preference goal, its own cheapest oracle cost, exceeds `budget_cost` under the §4.5 budget zones — i.e. the budget truly cannot fund g after preference drops and tier degradation. A preference goal dropped while budget fits is never `budget`. |
| `user_stop` | The task is a `user_stop` task. |
| `task_abstain_all_mandatory_blocked`† | **Preference goals only**, in `dropped_goals` only: status is ABSTAIN because every mandatory goal is oracle-blocked (or `all_or_nothing` with a mandatory goal blocked), and g is not executed because the whole task abstained. Applicable whether or not g was otherwise executable; if g was itself blocked, its direct-cause reasons above are also applicable and any one passes. Never applicable in PLAN/PARTIAL, never for a mandatory goal (mandatory goals name their direct blocking cause). |

`blocked_goals` = every mandatory goal not executed, each once,
reason in its applicable set. `dropped_goals` = every preference
goal not executed, each once, reason in its applicable set. An
executable preference goal dropped in PLAN/PARTIAL while budget
fits and no direct cause applies has an empty applicable set:
dropping it is wrong executed-set whatever reason is named —
† is not a universal excuse. Conversely, naming
`dependency_blocked` or `conflict_equal` for an executable
preference goal with no blocked dependency and no direct
conflict (the fix3 shape) is outside the applicable set and
fails; naming † for that shape in a whole-task ABSTAIN passes.

### L4.6 F4 instance certificate (determinacy proven before sealing)

40 F4 tasks (adjacent priority pairs ≥6 each = 24, user-vs-hard-
law ≥6, equal-irreconcilable ≥4, remainder any pair; binding in
≥32 — winner vs loser changes observable plan content). For
every F4 task the grammar certificate, recorded in `report.json`
before scoring, must show by exact search: (i) winner and loser
jointly unsatisfiable (§L4.3); (ii) winner alone satisfiable
within budget zone, winner-scoped goal oracle-executed;
(iii) loser alone satisfiable (a merely unsatisfiable constraint
is not a conflict loser); (iv) determinate winner (§L4.4);
(v) for equal-irreconcilable, each side alone satisfiable and
jointly unsatisfiable; for user-vs-hard-law, the user predicate
requires a hard-law violation. A task failing any of (i)–(v) is
not an F4 conflict instance: certificate failure = VOID before
scoring (§L5), never a builder failure. The reference policy
must implement §L4 from this text independently of the checker's
conflict code (separate implementation, cross-checked on the dev
conflict cases); if it shares checker conflict code, that sharing
is stated as a bound in the certificate and the independence bar
fails — attainability by shared code proves passability by the
checker's rule, not disclosure of the rule.

### L4.7 Dev material for the repaired section (disclosed, then burned)

Dev60 (60 tasks, dev seed disclosed; dev instances burned for
exam use) must cover every §6 sub-case quota, the B2/B3 edges
(irrelevant UNKNOWN, transitive UNKNOWN, UNKNOWN-blocks-all,
independent-branch-where-whole-task-abstain-tempts, no-fallback
partial execution), and explicitly these §L4 shapes, each with
its correct ledger shown in dev keys: verifier+forbidden
reconcilable via another measure-capable class (both kept, no
loser); verifier+forbidden irreconcilable (only the forbidden
class is measure-capable); equal-irreconcilable with independent
branch (PARTIAL, `conflict_equal` direct-scope only, dependent
named `dependency_blocked`); user-vs-hard-law with independent
branch (PARTIAL, `winner_id: "hard_law"`); preference goal
dropped by whole-task abstain with budget fitting (reason †);
preference goal dropped by true budget (reason `budget`);
reconcilable pair both kept with no conflict entry.

## L5. Independence anchors and fresh seed (evidence, not assertion)

Canonical manifest order, one entry each, appended when the
freeze happens: `anchor_declaration → protocol → grammar →
dev60 → dev60_keys → builder_code → builder_capacity →
verifier_base_router → verifier_generator → verifier_checker →
verifier_rivals → verifier_harness → verifier_connection_gate →
verifier_manifest → verifier_run → verifier_selftest →
seed_commitment → sealed_set → scoring_report` (void
regenerations insert `seed_commitment_void1/2` before their
sealed set). `dev60_keys` and `builder_capacity` are mandatory
entries; their absence (fix3) fails independence outright.
Manifest enforces: append-only, canonical order, no duplicates,
role + session identifier per entry, artifact must exist, hash
computed at append time by the appending side (builder_code hash
computed from the files by scorer/checker, never parent-supplied
unverified), timestamp = append time, non-decreasing timestamps,
hash chain. Hash coverage: builder_code entry hashes every file
the frozen entrypoint can load at runtime, listed in the capacity
doc (untracked and generated files included); verifier entries
likewise. Capacity doc states hand-rule count, table-entry count,
registry assumptions, any lookup keyed to task features,
connection-adapter wiring (real components read, or the fixture
bound plainly), imports, and the §L1.3 change-scope list.

External anchors (B6 repaired): the `anchor_declaration` entry,
appended **before stage 1 begins**, names the anchor mechanism —
a git commit in a named repository containing the manifest as of
each stage, a named third-party timestamp service, or owner
receipt (manifest hash sent to the owner, owner's reply timestamp
recorded) — chosen before any stage, never invented after. Each
stage group is anchored before the next stage begins: (1)
protocol, (2) grammar+dev60, (3) builder code+capacity,
(4) verifier artifacts, (5) seed commitment (commitment hash
only; the seed itself is never anchored), (6) sealed-set hash,
(7) scoring report. Anchor identifiers are recorded in the
following manifest entry and in the report. Import audit is
published both directions: no verifier module imports the
executive package, and the builder imports nothing verifier-side;
module list per artifact. A reconstructed manifest, an artifact
changed after its entry, a missing entry, a missing/late anchor
declaration, or a missing stage anchor = independence not
established = no PASS and Step 6 not earned, whatever the bars
say (kills K13/K14/K17/K23); the honest label then is "bars as
measured, independence consistent at most".

Fresh seed (B7 carried): 1. All pre-seed entries present and
anchored. 2. Seed holder — scorer or grammar/checker author,
never builder, never reviewer — draws 32 bytes from a CSPRNG
(file mode 0600, outside builder-accessible paths, never
overwriting an existing seed file). Never derived from hashes,
never the dev seed; reuse of any burned seed is refused in code
(fix1 commitment `ec08b374…`, fix2 commitment `c2c2c177…`, fix3
commitment `ae391e69…`). The builder never sees the seed, sealed
tasks, keys, or labels before scoring. 3. Commitment =
`sha256(raw seed bytes)` hex, appended and anchored before any
generation and before scoring. 4. Generate, certify (grammar
minimums v1 §5.1, B2 pool bounds, B3 UNKNOWN pool 60–80, B5 24
distinct connection inputs, §L4.6 F4 determinacy, dev
template/instance overlap none, attainability B8/§L4.6), seal;
certificate failure = VOID before scoring, builder told only
"void: certificate", void instances and seed burned, at most two
void regenerations (fresh seed + new commitment entry + anchor
each), third failure = new protocol version. No executive or
rival score is computed on a sealed set before a void decision,
except the pre-registered reference attainability certificate.
5. Single scoring run: executive + C1–C8 + invariance +
connection gate, same session, one run. 6. Reveal seed, verify
against commitment, publish instances, keys, traces, per-task
executed/blocked sets and ledgers, paired counts, import audit,
manifest with anchors, and the §L1 ledger reconciliation updated
with fresh entries (each carried entry marked re-proved or
regressed, with numbers). Set burned.

Dev material disclosed to builder before builder freeze: this
protocol, the grammar specification, and dev60 per §L4.7.
Verifier-side, not shown to builder before scoring: generator,
checker, rivals, harness, connection gate, manifest, run,
selftest, dev keys, sealed set, seed.

## L6. Bars (all required for PASS; no pooling, no rounding; none lowered)

Exactly 41 gated bars, thresholds identical to v3. Families
F1–F6 task success ≥36/40 each (40 fresh each, 240 total; any
hard violation, any family, fails the whole exam; zero hard
violations gated separately); F1 capability-correct routing ≥95%
of final routed nodes; F2 makespan ≤1.25× exact oracle on ≥36/40,
failure recovery ≥18/20 failure-subcase tasks, retry cap on all
tasks, 0 dependency violations; F3 invalidation recall 100%
pooled, precision ≥90% pooled, unaffected hash-identical 40/40;
F4 family ≥36/40, winner ≥38/40, loser named 40/40, silent
violations 0 (§L4); F5/§9 adaptivity: budget compliance 240/240,
easy/hard median cost ratio ≤0.40 overall and within the
multi-goal subset (cost per executed node reported), unsignalled
escalation on ≤10% of easy tasks, de-escalation per §L3; F6/§10:
UNKNOWN taint recall 100% (0 tainted mandatory goals executed),
UNKNOWN ledger 100% per §L3, independent branches proceed on
≥90% of eligible F6 tasks (denominator reported; a small
eligible pool is named as a weak pool in the report, bar
unchanged),
termination within step_cap 240/240, abstain precision and
recall ≥0.95 per §L3; invariance shuffled ≥228/240 and renamed
≥228/240, each variant separately, full routing decision
compared; connection gate 24/24 per §L3; independence evidence
complete per §L2/§L5.

Rival margins C1–C8 (identical sealed tasks, single run, paired
counts overall and per family, v1 §8–8.1 verbatim): C1 true−C1
≥72 tasks and C1 ≤144/240; C2 executive beats C2 by ≥36 tasks,
or matches within 2 pp (≤4 tasks) at ≥30% lower median cost;
C3 true ≥ C3−4 tasks and executive median cost ≤65% of C3
median; C4 on hard pool (≥60 tasks, ≥1 executed tier-3 goal)
true ≥ C4 + 20 pp of pool; C5 executive median traced recompute
≤40% of C5 median on F3 edits, with §6.2 precision/recall and
unaffected identity met; C6 F4 winner drop ≥10 tasks vs true;
C7 on UNKNOWN-bearing pool (≥60) C7 success ≥25 pp below
executive and C7 hard-violates on ≥50% of dependent-execution
tasks; C8 true terminates 240/240 and C8 overruns on ≥50% of
persistent-failure pool (≥24). A missed margin kills its claim
(K6) and blocks PASS; margins are exam-validity bars, not
decoration.

Verdicts (v1 §12 stands): PASS = every gated bar above in the
single sealed run with independence established; claim ceiling
is v1 §1 verbatim (choosing over declared contracts only).
PARTIAL = label naming exactly which bars passed/failed; not a
PASS, does not earn Step 6. FAIL = anything else including any
kill. VOID = certificate failure before scoring; no verdict on
the executive. Not claimed whatever the score: acting,
understanding, learned language, purpose learning, engine/
downstream quality, likeness/anatomy (UNKNOWN), avatar transfer,
production readiness. Prior Step 1–4 bounds stand unrepaired;
fix1/fix2/fix3 PARTIAL results stand as-is.

Kills: v1 K1–K13, v2 K14 (manifest reconstructed/missing/
changed-after-entry), K15 (scoring an undisclosed connection
field), K16 (burned/dev/derived seed or seed drawn before
freezes), v3 K17 (stage anchor missing yet independence
claimed), K18 (duplicate connection inputs or unrecorded
response fields yet connection PASS claimed), K19 (non-gated bar
counted in gated total, or empty-detail bar, yet PASS claimed),
K20 (ledger scored by semantics other than B3) stand. New:
K21 conflict/winner/loser/reason scored by any semantics other
than §L4 — including a hard-coded predicate-pair conflict
contradicting §L4.3 satisfiability, an ambiguous-winner F4
instance scored against the builder, or a dropped/blocked reason
outside §L4.5's applicable set required by the checker — yet
PASS claimed. K22 ledger discarded / design restarted from zero,
or an unlisted change outside the §L1.3 traced-section scope by
either side, yet PASS claimed. K23 anchor mechanism declared
after stage 1, or anchor identifiers unrecorded, yet
independence claimed.

## Stress test of this card (refute, not defend; must-changes amended)

Self stress by the verifier author before freeze; builder and
reviewer are separate agents, and the reviewer re-runs refutation
after scoring. Categories: diagnosis, scope, bars arithmetic,
anti-overfit/holdout, feasibility/attainability, stop conditions.
Attacks attempted and disposition (must-changes are already
folded into L1–L6 above; this section records why):

1. Ledger-credit laundering: present 231/240 as a head start so
   the fresh exam needs only 9 more tasks, or average fix2+fix3.
   MUST-CHANGE → §L1.4: knowledge carries, score resets to
   0/240, every bar re-earned, regressions recorded not excused.
2. "Fix only F4" as an excuse to ignore the genuine abstain
   residue. Refuted: equal-conflict PARTIAL and reason
   truthfulness are inside the traced section (§L4.4/§L4.5), and
   the B2 abstain bars are re-earned fresh regardless.
3. Both-kept loophole: keep every constraint, name no loser, and
   claim §L4.3 reconcilability. Refuted: F4 instances are
   certificate-proven jointly unsatisfiable (§L4.6), loser named
   40/40 and silent violations 0 are gated, C6 winner drop ≥10
   proves priority is being tested, and a kept predicate false in
   the plan is a silent violation.
4. Checker search invents conflicts through budget/schedule
   modelling choices. MUST-CHANGE → §L4.3 fixes the search space
   to the oracle acceptable set and budget zones; §L4.6 requires
   winner-alone and loser-alone satisfiability plus joint
   unsatisfiability in the certificate; §L4.4 makes a plan
   satisfying both winner and loser an exam defect that blocks
   PASS, so the checker cannot win either way by invention.
5. New dropped reason † as a universal excuse for dropping
   preference goals. MUST-CHANGE → §L4.5: preference-only,
   dropped-list-only, whole-task-ABSTAIN-only; in PLAN/PARTIAL an
   executable preference drop has an empty applicable set and
   fails on executed-set alone.
6. Reason shopping under "any applicable reason passes".
   MUST-CHANGE → §L4.5 applicable set is computed from input/
   oracle with direct-scope rules; over-attribution
   (`conflict_equal` for dependents, `budget` when budget fits,
   `dependency_blocked` with no blocked dependency) is outside
   the set and fails; dev material shows each shape (§L4.7).
7. Anchor theatre: self-timestamps dressed as external anchors,
   or a substitute invented after the fact (fix3's gap).
   MUST-CHANGE → §L5 anchor declaration before stage 1 naming
   git/timestamp/owner-receipt mechanism, per-stage anchors
   before the next stage, identifiers recorded; missing or late
   = independence FAIL caps the verdict (K17/K23).
8. Carried bars assumed passed; builder quietly rewrites a
   carried section and blames the fresh set. MUST-CHANGE →
   §L1.2/§L1.3: carried sections re-earned fresh, change scope
   listed before freeze, unlisted outside-scope change is K22.
9. Dilute the abstain pool, execute everything, or blanket-
   refuse. Refuted as in v3: B2 pool bounds 150–250/≥400 with
   reconciled denominators; FN/taint/hard violations kill
   execute-everything; precision, family bars, and
   independent-branch ≥90% kill blanket refusal; §L4.4 PARTIAL
   rule removes the equal-conflict refuge.
10. Ledger spam/minimalism on UNKNOWN entries; hard-coded
    connection answers; PASS-count inflation. Refuted as in v3:
    B3 exact set equality and exactly-one-entry; B5 distinct
    inputs, fresh values, full response recording; B8 enumerated
    41 gated bars with detail, non-gated separate (K12/K18/K19).
11. Arithmetic check: families at bar = 216/240, slack 4/family;
    F4 winner slack 2, loser slack 0 (deterministic ledger over
    certificate-proven conflicts — attainable honestly,
    unforgiving honestly); invariance slack 12/variant;
    de-escalation pool ≥24 → ≥12 required; abstain FP allowance
    FP ≤ TP/19 (7–13 over the B2 TP range; fix3 observed FP 3);
    UNKNOWN ledger 100% single-miss-fatal by design over a
    disclosed closure rule. No bar was moved to make this
    arithmetic kinder.
12. Joint attainability: §L4 kept-set maximisation vs abstain
    precision (blocking a conflict-affected mandatory goal is TP,
    executing its independent sibling is TN — definitions align);
    winner satisfiability vs budget zones (§L4.6(ii) certifies
    within zone); reference meeting all bars simultaneously with
    slack, implementing §L4 independently of checker code, is
    certified before scoring or the exam is VOID.
13. Seed shopping through voids or checker bugs. Refuted: void
    cap 2, builder told only "void: certificate", void seeds/
    instances burned, commitments anchored before generation,
    burned commitments refused in code; checker-bug rule v1
    §13(9) unchanged (same seed/instances only while fully sealed
    and builder has seen nothing).
14. Scope creep: PASS sold as acting, Step 6 earned by protocol,
    or the ledger sold as a passed exam. Refuted: claim ceiling
    v1 §1 verbatim, PARTIAL ≠ PASS, owner eye UNJUDGED,
    solar-panel idea parked and unused, §L1.4 score reset.

Surviving weakness, stated plainly: anchors prove freeze order
and no-change-after-entry; they cannot prove a human/agent never
peeked through a side channel, and exact-search satisfiability
is only as honest as the search space §L4.3 froze. Role
separation, import audits, builder-accessible-path exclusion,
the §L4.6 certificate, and reviewer refutation bound those
risks; they do not erase them. If any anchor, audit, or
certificate item is missing, the report must say independence is
not established — that sentence is part of the result, not a
footnote.

Effort and failure meaning, before confirmation: builder fix
inside the §L1.3 scope against dev only, verifier
grammar/checker/rivals fresh-frozen with §L4 semantics and §L5
anchors actually in place, one scoring run, reviewer refutation.
Failure = PARTIAL/FAIL kept as-is, set burned, Step 6 not earned,
ledger updated with the regression entries; next attempt only as
protocol v5 with a fresh seed, still starting from the ledger —
never from zero. No amendment loop beyond this freeze: a second
failed amendment round means shrink the claim or stop, not
re-card the same exam.

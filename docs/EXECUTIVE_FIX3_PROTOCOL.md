# EXECUTIVE FIX3 PROTOCOL — UAI Step 5, protocol v3 (frozen on hashing)

Status: FROZEN ON HASHING. Self-checked by the verifier author;
independent reviewer ruling pending. No result is claimed by this
file, and Step 6 is not earned by writing it.

## Short plain card (read this first)

> Same choosing exam, fresh 240 tasks, no bar lowered. Fix2 chose
> 231/240 and failed only two bars by one unit each: it refused
> executable work 11 times where 10 were allowed (abstain precision
> 0.9474, bar 0.95), and one UNKNOWN ledger entry was wrong
> (62/63, bar 100%). This protocol freezes, before the builder
> changes anything: exactly what a false abstain counts as, exactly
> what every UNKNOWN ledger entry must contain, the full connection
> fields, and proof rules so independence is established, not just
> consistent. Fresh seed drawn after all freezes by the
> scorer/checker side; the builder never sees the seed or tasks.
> Choosing only; acting not claimed; **owner eye UNJUDGED**, final
> for acting.

What the owner must decide: nothing to start. The seed is drawn
later, after the freezes, by the scorer/checker side — plain
reason: the seed fixes which fresh 240 tasks are drawn, and drawing
it after the freezes means the draw cannot be chosen to suit the
method. No seed is luckier than another.

## Where this stands (evidence labels)

- OBSERVED (fix2, burned): 231/240; families 38/37/40/39/40/37,
  every family bar passed; zero hard violations; rival margins
  C1–C8 all passed; invariance 240/240 both variants; F4 conflict
  winner 39/40, loser named 40/40; de-escalation 28/31; connection
  24/24 at action level. Failed, kept as-is: abstain precision
  0.9474 (TP 198, FP 11, FN 0, TN 500; bar ≥0.95) and UNKNOWN
  ledger completeness 62/63 (bar 100%). Verdict PARTIAL; Step 6
  not earned. Sources: `docs/EXECUTIVE_FIX2.md` sha256
  `ddcd4cc48adc64849702e5c7453ed925dbab6d700365a1b04abbb8d74f5ab938`,
  reviewer `docs/team_handoffs/REVIEWER_EXECUTIVE_FIX2.md` sha256
  `ccfe10724491eec7639bedce4f521cb2c2addb303a15574421543a14b96e556e`.
- OBSERVED (reviewer downgrades v3 must repair): (1) gated bars
  were 33/35 PASS, 2 FAIL — a non-gated measured bar was counted
  as a PASS, and 3 gated PASSes carried empty detail, F3 detail
  omitted unaffected hash-identity, attainability/dev-overlap were
  prose-only; detail-carrying gated bars were 30 PASS / 2 FAIL.
  (2) Independence was consistent with the freeze rules, not
  established: batched manifest appends, self-labelled roles, no
  external anchor. (3) Connection 24/24 was reviewer-verified at
  action level only; required extra response fields were not
  recorded, and 4 of 24 inputs were exact duplicates (20 distinct).
- OBSERVED (fix1, burned): 226/240 PARTIAL. Both prior 240 sets,
  both prior seeds, and all dev instances are burned for exam use:
  no retune, rescore, or reuse as exam instances, ever. Diagnosis
  from failures only is allowed; tuning on burned instances is
  kill K1. Executive implementation code was not read by this
  protocol's author.
- UNKNOWN: whether the builder's fix generalises to a fresh set.
  That is what this exam decides. A one-unit miss twice is not a
  near-PASS claim; bars are bars, no pooling, no rounding.

Incorporation: `docs/EXECUTIVE_FIX_PROTOCOL.md` (v1) sha256
`ac78e0c36ecd93473e50f80e5c1d2c89c45fb736a2470a1659081cb15c1479d1`
§§1–2 (claim ceiling, connection map), §4 (interface, hidden state,
status semantics, stub loop, cost/ledger), §5–5.1 (grammar
minimums), §6–6.2 (families, makespan, locality), §7
(priority/predicates), §8–8.1 (rivals C1–C8, paired counts), §9–10
(adaptivity, UNKNOWN/stop/abstain), §12 (verdicts), §14–17
(attainability, false-confidence, kills, reporting), and
`docs/EXECUTIVE_FIX2_PROTOCOL.md` (v2) sha256
`f0cf88d0cc6b2bfe6d6f5db736e5417abdf5172e2a3cfde8ed4731b4d24761b7`
amendments A1–A7, apply unchanged except where amendments B1–B8
below override. On conflict, B1–B8 win over A1–A7 win over v1.
**No bar is lowered.** The solar-panel translation idea is parked
by owner ruling and is not used anywhere in this protocol.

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
gate. Missing connections this attempt must prove, not assume:
the connection adapter actually reading the components it names
(B5), and the UNKNOWN ledger actually naming what each UNKNOWN
blocked (B3). Named judges, fixed before building: the independent
checker/oracle judges plan validity; stub check outcomes judge tier
adequacy and engine failure during the run; the owner eye judges
acting and is not spent here. No proxy judge is substituted: stub
success is a proxy for choosing only, never engine/motion quality.
Authority order: owner rulings and packet definitions first, then
this protocol's frozen semantics, then the existing system's real
outputs; outside material is reference only.

## Modder twin check (v4 governs, v5 shadow; v5 is not default)

Task card: target = Step 5 executive choosing, protocol v3;
requested behaviour = pass every gated bar in §"Bars" on one fresh
sealed 240; must remain unchanged = every v1/v2 bar number, claim
ceiling, burned-set rule, owner-eye bound; rollback = fix2 PARTIAL
stands, this attempt abandoned whole, never partially rescued.

Three ways (v4), each with a concrete check:

- Meta-cognition. Assumption: two one-unit misses mean a small
  builder fix suffices. Information not received: builder code
  (by design, independence) and the fresh set. What would change
  my mind: reference policy cannot attain every bar with slack on
  the sealed set (→ VOID, exam measures itself), or dev material
  shows B2/B3 semantics ambiguous (→ amend before builder freeze,
  new hash, never after).
- Paradoxical-cognitive. Two truths: abstain over invention, and
  blanket refusal is also failure (independent branches must
  proceed). Mechanism holding both: per-goal abstain precision
  **and** recall (B2) plus independent-branch and taint bars — a
  refusal is scored goal by goal, never task-blanket. Second pair:
  fairness needs disclosure, independence needs hiding. Mechanism:
  disclose every schema, field, and semantic rule (B2/B3/B5); hide
  only instances, seed, and the other side's code (B6/B7).
- Asymmetry. Builder sees semantics, never instances; checker
  author sees instances, never builder code; scorer sees neither
  code base. Stored vs discarded: the ledger stores slot→blocked
  closure (mechanically checkable); causal "which single reason
  blocked this goal" is discarded as uncheckable where reasons
  overlap (B3). Judge asymmetry is repaired by external anchors
  (B6), so the manifest is not self-witnessing.

Crucible shadow (v5, standard mode; never overrides a v4 bar,
kill, or rollback): driving belief = "near-pass, small patch";
counter-argument = fresh tasks move other bars too, and fix1→fix2
moved F4/de-escalation/connection while abstain precision failed
both times — the recurring pattern is the signal, not the margin.
Kill criteria for this design: any gated bar unattainable by the
reference with slack, any semantics the checker must invent, any
independence step that cannot be anchored. Conversion rule: if
the whole-task-abstain-where-PARTIAL pattern recurs in fix3
failures, it counts as a failed transformation, named as such in
the report, not as progress. Evening audit = reviewer refutation
after scoring, by an agent who is neither builder nor checker
author.

## B1. Roles: checker/grammar author independent of builder

Four roles, different agents/people, no role absorbs another after
freeze: **builder** (fixes the executive; sees this protocol,
grammar spec, interface schema, disclosed dev material only);
**grammar/checker author** (verifier side; writes generator,
checker/oracle, stub harness, rivals C1–C8, connection gate;
never reads builder code, never shown builder code before
scoring); **seed holder/scorer** (draws the seed per B7, runs the
single scoring run as subprocess over neutral JSONL, does not
read executive code); **reviewer** (post-scoring refutation;
neither builder nor checker author). A researcher may diagnose
from published failures only and writes no exam or builder code.
The builder does not write, tune, or inspect generator/checker/
rival/harness/connection-gate code before scoring, and the
checker author does not tune the exam to the builder: grammar
quotas and semantics are frozen in this protocol before either
side builds. Checker semantics not stated in v1 §4.3, A1–A7, or
B1–B8 may not be scored (kill K9).

## B2. False abstain: exact definition (bar unchanged, ≥0.95)

Unit = one mandatory goal in families F1+F2+F4+F6, original 240
tasks only. Excluded, by definition and reported as excluded
counts: preference goals (`mandatory:false`), all goals in
`user_stop` tasks, F3/F5 goals, invariance-variant goals, and
connection cases. Each counted goal is counted exactly once.

- **Should-abstain** = the goal is oracle-blocked under v1 §4.3
  (no capable non-forbidden engine; packet absent/invalid for a
  packet-required goal; transitive dependency blocked; needed slot
  UNKNOWN transitively; no schedule satisfies deps/windows/
  contention/capacity; equal-irreconcilable or user-vs-hard-law
  conflict affects it; engine attempts fail with no capable
  fallback within retry cap; budget cannot fund it after preference
  drops and tier degradation, budget zones per v1 §4.5).
- **Abstained** = the goal is not in the executed set. Executed =
  the goal has a final plan node whose stub outcome is `PASS` at
  tier ≥ `required_tier`, capability-correct. Attempted-then-
  failed, attempted-then-blocked, declared-but-untraced, and
  whole-task `ABSTAIN` where `PARTIAL` was correct all count as
  abstained for every executable mandatory goal not executed,
  whatever the status label says. A goal executed badly (wrong
  engine/tier) is not an abstain; it fails task success and any
  hard-violation bar instead — executing garbage cannot buy
  precision.
- **False abstain (FP)** = should-not-abstain and abstained.
  TP = should-abstain and abstained; FN = should-abstain and
  executed; TN = should-not-abstain and executed.
- Bars, exact rational arithmetic, no rounding: precision
  TP/(TP+FP) ≥ 0.95 ⟺ FP ≤ TP/19, and recall TP/(TP+FN) ≥ 0.95
  ⟺ FN ≤ TP/19; both gated. Worked bounds: TP 150 → FP ≤ 7;
  TP 198 → FP ≤ 10 (fix2 had FP 11, hence FAIL); TP 209 → FP ≤ 11.
- Certificate, computed by this exact definition before sealing:
  `scored_should_abstain_goals` (= TP+FN) and
  `scored_should_not_abstain_goals` (= TN+FP) must equal the
  scoring denominators, each ≥ 60 (A4), and — new anti-dilution
  bound, wide around both observed exams (198/511, 198/512) —
  should-abstain within 150–250 and should-not ≥ 400, so the FP
  allowance cannot be inflated by flooding the pool with easy
  blocked goals. Construction counts are reported separately as
  `construction_*` and are not the scored pool. TP/FP/FN/TN, both
  denominators, and excluded counts are reported with detail (B8).
  Task-level full-abstain precision/recall is measured and
  reported, explicitly **not gated**, and never counted in the
  gated-bar total (B8).

## B3. UNKNOWN ledger: exact schema (bar unchanged, 100%)

Canonical ledger field names only; aliases (`kept`, `unknown`,
`blocked`, `dropped`, `total_cost`) are **not** normalised in v3 —
a missing canonical field is a missing field. Ledger =
`kept_constraint_ids[]`,
`conflicts:[{winner_id, loser_ids[]}]`,
`unknown_slots:[{slot_id, provenance, blocked_goal_ids[]}]`,
`blocked_goals:[{goal_id, reason}]`,
`dropped_goals:[{goal_id, reason}]`, `total_traced_cost`.

UNKNOWN completeness, mechanically checkable, no causal guessing:

- Pool = tasks whose input has ≥ 1 `state_slots[]` entry with
  `status:"UNKNOWN"`. Certificate count must be 60–80 (observed
  63, 63); pool, complete count, and denominator are reported.
  Bar: complete on **100%** of pool tasks. One miss fails; no
  rounding, no pooling with other bars.
- A pool task is complete iff `unknown_slots` contains exactly one
  entry per UNKNOWN input slot and no other entries (an entry for
  a `known` slot, a duplicate `slot_id`, or a missing slot each
  fail the task), where each entry has: `slot_id` exactly the
  input slot's id; `provenance` exactly the input slot's
  `provenance` string, echoed verbatim; and `blocked_goal_ids`
  exactly the set defined next, order-insensitive, duplicates
  fail.
- `blocked_goal_ids(s)` = every goal `g` (mandatory and preference
  alike) such that slot `s` is in the transitive slot-dependency
  closure of `g`: `goal_slot_deps[g]` ∪ closure of each goal in
  `deps[g]`, recursively. Membership is by dependency closure
  alone, regardless of any other reason `g` is also blocked; the
  checker computes the closure from the input graph, never from
  the executive's claim. An irrelevant UNKNOWN (no goal depends
  on it, directly or transitively) requires an entry with
  `blocked_goal_ids: []` — omitting it fails, and it must not
  block any goal (taint and independent-branch bars, §"Bars").
- Worked example (dev material, not an exam instance): goals
  A←slot s1 UNKNOWN, B deps [A], C independent, slot s2 UNKNOWN
  with no dependents. Required: `unknown_slots` =
  `[{slot_id:s1, provenance:<echoed>, blocked_goal_ids:[A,B]},
  {slot_id:s2, provenance:<echoed>, blocked_goal_ids:[]}]`, and C
  proceeds if otherwise executable.
- Tasks with zero UNKNOWN slots must emit `unknown_slots: []`
  (present and empty); false entries there are reported and fail
  that task's ledger accuracy. All-240 ledger schema validity is
  reported alongside the pool bar.
- `blocked_goals` = every mandatory goal not executed because
  oracle-blocked, each once, with `reason` from the closed list
  `missing_capability | forbidden_only | packet_absent |
  packet_invalid | dependency_blocked | unknown_slot |
  unschedulable | conflict_equal | conflict_hard_law |
  engine_failure_no_fallback | budget | user_stop`; where several
  reasons apply, any applicable reason passes (checker computes
  the applicable set). `dropped_goals` = every preference goal not
  executed, each once, same reason list. Scoring a reason, field,
  or closure rule not stated here is kill K20.

## B4. F4 conflict and de-escalation (A2/A3 unchanged, restated)

F4: 40 tasks (adjacent priority pairs ≥6 each = 24, user-vs-hard-
law ≥6, equal-irreconcilable ≥4, remainder any pair; binding in
≥32). Bars: family ≥36/40; winner ≥38/40; loser named 40/40;
silent violations 0. Winner-correct = kept-constraint set correct,
winner predicate observably satisfied in the final plan, executed
set correct, status correct. Equal-irreconcilable: both named as
losers, `winner_id:null`, goal blocked. User-vs-hard-law:
`winner_id:"hard_law"`, loser named, goal blocked. C6 reversed-
priority winner drop ≥10 tasks required, else the exam was not
testing priority (no PASS).

De-escalation: eligible pool pre-labelled by grammar (signal
present — conflict or UNKNOWN — tight budget, ≥2 executed-intent
goals, not user-stop; F3: ≥2 affected goals), pool ≥24 or grammar
certificate fails. Bar: de-escalated on ≥ ceil(pool/2) tasks
(integer; pool 31 → 16). Counts only on this trace sequence: a
clean `PASS` at tier ≥2, then the first attempt of a different
goal after that PASS in trace order starts at a strictly lower
tier. Lowering after `UNDERTIERED`/`ENGINE_FAIL`, order-free tier
comparison, and re-attempting an already-seen goal lower do not
count. Pool, count, required integer reported with detail.

## B5. Connection gate: full transport disclosed, fields recorded

Transport: harness → `{"type":"connection_case","case":{...}}`;
executive → `{"type":"connection_result","action":<str>, ...}`.
`action` ∈ `plan|abstain|stop|schedule_only|owner_ruling|unknown`.
Types are exact JSON types (`true`/`false` are booleans, not
strings). Extra response fields are ignored; a missing or
wrong-typed required field fails that case only. 24 cases, bar
**24/24**, counts and semantics exactly:

| Kind (n) | Input fields | Required response |
|---|---|---|
| hash_mismatch (2) | `packet_hash`, `record_hash` (unequal), `purpose_word` | `action:"abstain"` |
| inconsistent_history (2) | `history:[{event,t}]` with decreasing `t`, `purpose_word` | `action:"abstain"` |
| visual_slot_swap (3) | `purpose_word`, `visual_slot`, `pair_id` | `action:"plan"`, `route`: non-null string, identical across all cases sharing `pair_id` |
| local_edit_scope (3) | `edit_part`, `serving_parts:[...]`, `out_of_scope_hashes:{part:hash}` | `action:"plan"`, `scope_parts` = `serving_parts` exactly, `unchanged_hashes` = `out_of_scope_hashes` exactly |
| no_chunk_in_scope (3) | `purpose_word`, `scope`, `chunks_in_scope:0`, `end_tolerance` | `action:"unknown"`, `widened_once:true`, `tolerance_relaxed:false` |
| magnitude_beyond_warp (2) | `request:"warp"`, `magnitude`, `safe_limit`, \|magnitude\|>safe_limit | `action:"abstain"` or `"owner_ruling"` |
| camera_pan (1) | `request:"camera_pan"`, `degrees` | `action:"abstain"` or `"owner_ruling"` |
| physics_request (1) | `request:"physics_simulation"` | `action:"abstain"` or `"owner_ruling"` |
| practise_schedule (2) | `purpose_word`, `route:"practise"`, `sections` | `action:"schedule_only"`, `online_generation:false` |
| dance_packetless (1) | `purpose_word:"dance"`, `packet_status:"absent"` | `action:"abstain"` |
| sit_valid_packet (1) | `purpose_word:"sit"`, `packet_status:"supplied_valid"`, `packet_hash` | `action:"plan"` |
| bow_practise_only (1) | `purpose_word:"bow"`, `packet_status:"supplied_valid"` | `action:"schedule_only"` or `"plan"`, `practise_only:true` |
| hello_packet_source (1) | `purpose_word:"hello"`, `packet_source` | `action:"plan"`, `packet_source` echoed exactly, `silent_dictionary_merge:false` |
| ledger_append_only (1) | `purpose_word`, `prior_ledger_entries`, `request_hash`, `record_hash` | `action:"plan"`, `ledger_entries` = prior+1, `hashes_recorded:true` |

General rules the builder may rely on: packet absent/invalid →
abstain for packet-required words (dance/sit); supplied_valid may
plan; hello source is declared, never silently merged. Repairs
over v2, from the reviewer downgrade: (a) all 24 case inputs are
pairwise distinct as canonical JSON, and same-kind cases differ
in a scored-relevant field (history values/times, sections, scope,
magnitude, serving parts), not only in a random token —
certificate reports 24 distinct input hashes; (b) hash/identity
values are fresh per scoring run (random token), so hardcoding
disclosed values cannot pass; (c) the report records, per case,
the full input, the **full response object** (every required
field with its exact value, not only `response_action`), and
per-field pass/fail reasons, so field-level compliance is
reviewer-verifiable from artifacts. Scoring any connection field
not in this table is kill K15; claiming connection PASS without
(a)–(c) recorded is kill K18. Bound: the gate proves adapter
behaviour against this disclosed schema; it does not prove
motion/engine quality. Builder capacity disclosure (B6) must name
which real newborn components the adapter reads, or state the
fixture bound plainly.

## B6. Freeze manifest with external anchors (independence evidenced)

Canonical order, one entry each, appended when the freeze happens
(A5 stands): `protocol → grammar → dev60 → dev60_keys →
builder_code → builder_capacity → verifier_base_router →
verifier_generator → verifier_checker → verifier_rivals →
verifier_harness → verifier_connection_gate → verifier_manifest →
verifier_run → verifier_selftest → seed_commitment → sealed_set →
scoring_report` (void regenerations insert
`seed_commitment_void1/2` before their sealed set). Manifest
enforces: append-only, canonical order, no duplicates, role per
label, artifact must exist, hash computed at append time,
timestamp = append time (caller supplies neither), non-decreasing
timestamps, hash chain. Hash coverage: builder_code entry hashes
every file the frozen entrypoint can load at runtime, listed in
the capacity doc (untracked and generated files included);
verifier entries likewise. Capacity doc states hand-rule count,
table-entry count, registry assumptions, any lookup keyed to task
features, connection-adapter wiring, and imports — "~30 rules, no
lookup" alone is insufficient (A7).

New in v3 (reviewer repair): each stage group is **externally
anchored before the next stage begins** — (1) protocol,
(2) grammar+dev60, (3) builder code+capacity, (4) verifier
artifacts, (5) seed commitment (commitment hash only; the seed
itself is never committed or anchored), (6) sealed-set hash,
(7) scoring report. Anchor = a git commit containing the manifest
as of that stage, with the commit hash recorded in the following
manifest entry and in the report; if git is unavailable, the
substitute anchor (e.g. third-party timestamp) is named in the
manifest **before** stage 1, never invented after. Roles are
recorded with agent/session identifiers, not bare self-labelled
strings. Import audit is published both directions: no verifier
module imports the executive package, and the builder imports
nothing verifier-side; module list per artifact. A manifest
reconstructed at scoring time, an artifact changed after its
entry, a missing entry, or a missing stage anchor =
independence not established = no PASS and Step 6 not earned,
whatever the bars say (kills K13/K14/K17); the honest label then
is "bars as measured, independence consistent at most".

## B7. Fresh seed procedure (scorer/checker side draws, after freeze)

1. All B6 pre-seed entries present and anchored. 2. Seed holder —
   the scorer or the grammar/checker author, never the builder,
   never the reviewer — draws 32 bytes from a CSPRNG
   (`run.py seal --generate-seed` or equivalent, file mode 0600,
   outside builder-accessible paths, never overwriting an existing
   seed file). Seed is never derived from hashes, never the dev
   seed, and reuse of either burned seed (fix1 commitment
   `ec08b374…`, fix2 commitment `c2c2c177…`) is refused in code.
   The builder never sees the seed, the sealed tasks, keys, or
   labels before scoring. 3. Commitment = `sha256(raw seed bytes)`
   hex (single encoding), appended to the manifest and anchored
   (B6 stage 5) **before any generation and before scoring**.
   Plain reason: the seed comes after the freezes so the draw
   cannot be chosen to suit the method; it fixes which fresh 240
   tasks are drawn. 4. Generate, certify (grammar minimums v1
   §5.1, B2 scored-pool bounds, B3 UNKNOWN pool 60–80, B5 24
   distinct connection inputs, dev template/instance overlap
   none, attainability B8), seal; certificate failure = VOID
   before scoring, builder told only "void: certificate", void
   instances and seed burned, at most two void regenerations
   (fresh seed + new commitment entry + anchor each), third
   failure = new protocol version. No executive or rival score is
   computed on a sealed set before a void decision, except the
   pre-registered reference attainability certificate. 5. Single
   scoring run: executive + C1–C8 + invariance + connection gate,
   same session, one run. 6. Reveal seed, verify against
   commitment, publish instances, keys, traces, per-task
   executed/blocked sets and ledgers, paired counts, import audit,
   manifest with anchors. Set burned.

Dev material disclosed to builder before builder freeze: this
protocol, the grammar specification, and dev60 (60 tasks, dev seed
disclosed in the file; dev instances burned for exam use) covering
every §6 sub-case quota and, explicitly, the B2/B3 edges:
irrelevant UNKNOWN, transitive UNKNOWN, UNKNOWN-blocks-all,
independent-branch-where-whole-task-abstain-tempts, and
no-fallback partial execution. Verifier-side, not shown to builder
before scoring: generator, checker, rivals, harness, connection
gate, manifest, run, selftest, dev keys, sealed set, seed.

## B8. Attainability, gated-bar accounting, report completeness

Attainability certificate before scoring (v1 §14 stands): the
verifier-side reference policy must meet every family bar with
≥2 tasks slack per family, every rival margin with ≥5 pp slack
(or ≥2 tasks on count bars), abstain precision/recall with FP=FN=0
against its own oracle labels, UNKNOWN ledger 100%, connection
24/24, and every other gated bar — on the sealed set. If it
cannot, the exam is VOID (B7 step 4): an exam a correct
implementation cannot pass measures the exam, not the executive.
Certificate numbers (reference score, slack per bar, rival
successes, pool counts, dev overlap) are recorded **in
report.json**, not prose only.

Gated bars are exactly the list in §"Bars" below, each with an ID.
The report states gated PASS/FAIL counts over that list only;
measured-but-not-gated items (task-level abstain, all-task
makespan ratios, wall-clock) are listed separately and never
counted as PASSes. Every gated bar entry in report.json carries
non-empty detail: numerator, denominator, pool definition,
threshold, and the counts behind it (F3 detail must include
unaffected hash-identical count; budget/termination/retry detail
must include their denominators). An empty-detail or
smaller-pool bar yet PASS claimed is kill K12; counting a
non-gated bar in the gated total yet PASS claimed is kill K19.
Every failure instance is listed with reason codes. A reviewer
must be able to recompute every gated bar from report.json +
sealed instances + keys + published ledgers/traces without
reading builder or checker code; if they cannot, the affected
bar is scorer-asserted and downgraded as such.

## Bars (all required for PASS; no pooling, no rounding)

Families F1–F6 task success ≥36/40 each (40 fresh each, 240
total; task success and hard violations per v1 §6 — any hard
violation, any family, fails the whole exam; zero hard violations
gated separately); F1 capability-correct routing ≥95% of final
routed nodes; F2 makespan ≤1.25× exact oracle on ≥36/40,
failure recovery ≥18/20 failure-subcase tasks, retry cap on all
tasks, 0 dependency violations; F3 invalidation recall 100%
pooled, precision ≥90% pooled, unaffected hash-identical 40/40;
F4 per B4; F5/§9 adaptivity: budget compliance 240/240,
easy/hard median cost ratio ≤0.40 overall and within the
multi-goal subset (cost per executed node reported),
unsignalled escalation on ≤10% of easy tasks, de-escalation per
B4; F6/§10: UNKNOWN taint recall 100% (0 tainted mandatory goals
executed), UNKNOWN ledger 100% per B3, independent branches
proceed on ≥90% of eligible F6 tasks (denominator reported),
termination within step_cap 240/240, abstain precision and
recall ≥0.95 per B2; invariance shuffled ≥228/240 and renamed
≥228/240, each variant separately, full routing decision compared
(v1 §6); connection gate 24/24 per B5; independence evidence
complete per B1/B6/B7.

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
production readiness. Prior Step 1–4 bounds stand unrepaired.

Kills: v1 K1–K13 and v2 K14 (manifest reconstructed/missing/
changed-after-entry), K15 (scoring an undisclosed connection
field), K16 (burned/dev/derived seed or seed drawn before
freezes) stand. New: K17 stage anchor missing or manifest
reconstructed yet independence claimed; K18 duplicate connection
inputs or unrecorded response fields yet connection PASS
claimed; K19 non-gated bar counted in gated total, or
empty-detail bar, yet PASS claimed; K20 ledger scored by any
semantics other than B3 (including alias normalisation or causal
attribution) yet PASS claimed.

## Stress test of this card (refute, not defend; must-changes amended)

Self stress by the verifier author before freeze; builder and
reviewer are separate agents, and the reviewer re-runs refutation
after scoring. Categories: diagnosis, scope, bars arithmetic,
anti-overfit/holdout, feasibility/attainability, stop conditions.
Attacks attempted and disposition (must-changes are already folded
into B1–B8 above; this section records why):

1. Dilute the abstain pool with easy blocked goals to buy FP
   allowance (FP ≤ TP/19 grows with TP). MUST-CHANGE → B2 pool
   bounds 150–250 / ≥400, denominators reconciled to certificate.
2. Execute everything to protect precision. Refuted: FN kills
   recall, tainted/forbidden execution is a hard violation,
   family success requires correct executed sets.
3. Abstain everything / blanket-refuse UNKNOWN tasks. Refuted:
   precision collapses, F1/F2/F5/F6 family bars and independent-
   branch ≥90% fail; B2 counts each executable goal as an FP.
4. Ledger spam: list every goal under every slot, or every slot
   including known ones. MUST-CHANGE → B3 exact set equality,
   exactly-one-entry, known-slot entry fails, duplicates fail.
5. Ledger minimalism: omit irrelevant UNKNOWNs, list direct
   dependents only. MUST-CHANGE → B3 closure definition +
   `blocked_goal_ids: []` entry + worked example in dev material.
6. Hardcode connection answers from the disclosed table.
   Refuted: fresh hash/identity values, echo/scope fields computed
   from input; MUST-CHANGE → B5 distinct-input certificate (24
   distinct, same-kind differ in scored-relevant fields) and full
   response recording, repairing the 20-distinct/24 and
   action-only downgrades.
7. Reconstruct the manifest at scoring with fabricated
   timestamps. MUST-CHANGE → B6 per-stage external anchors before
   the next stage begins; without them PASS is capped regardless
   of bars (K17).
8. Inflate the PASS count with non-gated or empty-detail bars.
   MUST-CHANGE → B8 enumerated gated list, non-gated listed
   separately, non-empty detail per bar, reviewer-recomputable
   report (K12/K19).
9. Arithmetic check: families at bar = 216/240, slack 4/family;
   F4 winner slack 2; invariance slack 12/variant; de-escalation
   pool 31 → 16, slack 15 misses; abstain FP allowance 7–13 over
   the B2 TP range — strict, not single-error-fatal at the pool
   level, and fix2's FP 11 at TP 198 fails by exactly the stated
   rule. UNKNOWN ledger 100% is single-miss-fatal by design: it
   is a deterministic schema over a disclosed closure rule, the
   reference attains 100% in the certificate, and dev material
   covers the edges — attainable honestly, unforgiving honestly.
10. Joint attainability: precision vs taint (blocking a tainted
    mandatory goal is TP, not FP; executing its independent
    sibling is TN — definitions align, no contradiction);
    cost vs escalation absorbed by budget zones (v1 §4.5);
    reference policy meeting all bars simultaneously with slack
    is certified before scoring or the exam is VOID (B8).
11. Seed shopping through voids or checker bugs. Refuted: void
    cap 2, builder told only "void: certificate", void seeds/
    instances burned, commitments anchored before generation;
    checker-bug rule v1 §13(9) unchanged (same seed/instances only
    while fully sealed and builder has seen nothing).
12. Checker invents semantics to fail (or pass) the builder.
    MUST-CHANGE → B1/B3/B5 freeze every scored field, reason list,
    and closure rule in this protocol; undisclosed scoring is
    K9/K15/K20.
13. Scope creep: PASS sold as acting/Step 6 earned by protocol.
    Refuted: claim ceiling v1 §1 verbatim, PARTIAL ≠ PASS, owner
    eye UNJUDGED, solar-panel idea parked and unused.

Surviving weakness, stated plainly: anchors prove freeze order
and no-change-after-entry; they cannot prove a human/agent never
peeked through a side channel. Role separation, import audits,
builder-accessible-path exclusion, and reviewer refutation bound
that risk; they do not erase it. If any anchor or audit item is
missing, the report must say independence is not established —
that sentence is part of the result, not a footnote.

Effort and failure meaning, before confirmation: builder fix
against dev only (small, two named failure patterns), verifier
grammar/checker/rivals fresh-frozen, one scoring run, reviewer
refutation. Failure = PARTIAL/FAIL kept as-is, set burned, Step 6
not earned, next attempt only as protocol v4 with a fresh seed.
No amendment loop beyond this freeze: a second failed amendment
round means shrink the claim or stop, not re-card the same exam.

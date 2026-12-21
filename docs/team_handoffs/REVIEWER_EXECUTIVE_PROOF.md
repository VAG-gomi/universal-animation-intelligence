# REVIEWER — Executive Proof (independent audit)

## Verdict: DOWNGRADE

Short plain card:

> The 99/240 score is real under the checker's own semantics, and
> PASS=False stands: choosing is not proven, Step 6 is not earned,
> owner eye UNJUDGED. But this run is **not a protocol-valid Step 5
> adjudication** — neither a valid PASS nor a valid protocol FAIL.
> Downgrade it to a diagnostic / construction demonstration: it
> shows the executive does not implement the checker's semantics
> (above all exact `required_tier`), while the exam itself breaks
> the protocol it claims to restore (oracle-chassis rivals,
> strawman C1/C2, C5 never run in scoring, C7/C8 bars on wrong
> pools, no invariance, uncertified grammar). The set is burned;
> no retune, no rescore. Next attempt = new protocol version +
> fresh sealed seed, with the fixes in §7.

Reviewer method: read `docs/EXECUTIVE_PROOF_PROTOCOL.md`,
`examples/executive_proof/checker.py`, `run.py`, `results.json`,
and `docs/EXECUTIVE_PROOF.md`; verified file hashes and the seed
commitment arithmetically; **did not rerun the sealed scoring, did
not change code, did not tune anything**. Error-cause diagnosis in
§6 is inference from aggregates + checker code, because
`results.json` contains no per-task errors (itself a reporting
gap, protocol §15).

Hashes observed: protocol `2243a619…e6ee98` (matches the prefix in
EXECUTIVE_PROOF.md), checker `a1cbc292…cfdc`, run.py
`28df4e96…7790`, results `d57a85f6…b622`.

## 1. Independence — asserted, not evidenced

- Checker docstring and EXECUTIVE_PROOF.md assert the checker
  author read only the verifier/reviewer handoffs and public
  signatures, never `executive.py`. Nothing in the artifacts
  proves or refutes this; it rests on the author's word.
- Protocol §12 requires a recorded order: protocol hash reported
  before any code, 60-task dev set disclosed, builder code +
  capacity disclosure hashed/frozen, generator/checker/rivals
  hashed/frozen, then seed drawn. The artifacts contain **none**
  of: dev set, builder hash, capacity disclosure, checker/rival
  freeze hashes, or a timestamped seed commitment. File mtimes
  (protocol 07:18, checker 07:19, seed 07:19, run/results 07:21,
  all 2026-12-20) are consistent with the claimed order but span
  three minutes in one shared workspace; they do not establish
  role separation or that the builder never saw checker/seed.
- The checker imports the executive's dataclasses
  (`from uai.newborn.executive import Constraint, Engine, Goal,
  Task`). Sharing the input/output schema is allowed (§8); but it
  also means the grammar emits builder-side fields — including
  `required_tier`, `preference_only`, `failures`,
  `repeat_failures`, `hard_signal` — whose semantics the checker,
  not the protocol, defines (see §4).

Bound: independence is **plausible but unproven**. That alone
would not void a FAIL; combined with §§3–5 it prevents calling
this an independent proof.

## 2. Sealed seed — commitment reconciles, provenance unknown

- `sealed_seed.sha256` contains `2e77f58f…b63ab`;
  `results.json` reports `seed_sha256 ee3687c3…d0af4`. These look
  mismatched but reconcile exactly: the commitment file is
  `sha256sum` of the raw 65-byte seed file (64 hex chars +
  newline), while `run.py` hashes the stripped string. Reviewer
  verified both equalities without revealing the seed. So the
  scored seed is the committed seed file. Good — but the dual
  encoding should have been documented; as reported it reads as
  a commitment failure.
- Not evidenced: CSPRNG/owner draw, draw after all freezes
  (seed mtime is the same minute as checker.py), seed-holder
  identity, or that the seed is not derived from code/protocol
  hashes (K11). A 64-hex seed is indistinguishable from a hash
  output. The seed file also remained readable in the workspace
  next to the checker before the run; exclusion of the builder
  is asserted, not shown.
- `run.py` reads the seed and generates cases in the same process
  that imports the executive. That is a normal runner shape, but
  there is no sealed-instance hash, no grammar-validity
  certificate checked before unsealing (§12 step 7), and no
  published instances/keys/traces after scoring (§12 step 8).

Bound: **seed integrity vs commitment: verified. Seed sealing
procedure vs §12: not established.**

## 3. Restored C5 / C7 / C8 — present in code, not restored in scoring

- **C5 full rebuild:** `full_rebuild` exists in checker.py and is
  exercised only in the checker's dev self-test. `run.py` never
  runs C5 on the sealed set; `evaluate_bars` has no C5 entry.
  The F3 bar instead compares the executive's *declared*
  recompute cost (returned by `edit_plan`, not traced node
  evaluations as §4 requires) against the old plan's total cost,
  uses mean precision instead of pooled precision (§6.2), and
  never compares against C5's median traced cost (§8 C5).
  Locality numbers themselves are strong (median ratio 0.118,
  precision 1.0, recall 1.0, unaffected identical), so C5 would
  very likely have passed — but "would have" is not measured.
  K12 bars a PASS claim on unmeasured restored bars; PASS was
  not claimed, so this downgrades the exam, not the honesty of
  the report.
- **C7 UNKNOWN-as-known:** implemented as oracle + ignore UNKNOWN
  (and also force `packet_supplied=True` for dance/sit, conflating
  two distinct abstain causes). The bar in `evaluate_bars` is
  "C7 hard > true hard AND C7 overall rate < true rate" — not the
  protocol bar (≥25pp below executive on the UNKNOWN-bearing
  pool, hard-violating ≥50% of filled-UNKNOWN executions). On
  F6, C7 scores 16/40 vs true 22/40 (15pp, not 25) with 40
  taint executions: the tasks do discriminate UNKNOWN handling,
  but the restored bar as written was neither implemented nor
  met.
- **C8 no-stop:** implemented as oracle + synthetic
  `terminated=False` / retries = cap+5, only on tasks with
  `user_stop` or `repeat_failures`; no actual looping, no harness
  truncation at 10× cap. Bar in code is again overall-rate-based,
  not the protocol's persistent-failure pool (≥20 tasks, C8
  overruns ≥50%). By construction the pool here is ~16 tasks
  (F2 repeat-failure 8 + F6 stop/repeat 8), below the protocol
  minimum. Hard-violation counts (C8: 76) count per-node
  violations, inflating the apparent margin.
- Same pattern elsewhere: makespan is `max(level)+1` vs executed
  depth — no durations, windows, part contention, or capacity,
  and every router including C1/C2 scores 40/40 in every family
  (non-discriminating; §6.1 not restored in substance).
  De-escalation is "all tiers == required_tier" on 8 eligible
  F5 tasks (protocol pool ≥20, trace initial→clean→lower
  required). Abstain precision/recall are computed over all
  families with budget-abstain/equal-conflict counting every goal
  as should-abstain (inferred denominators: TP 131, FP 2, FN 46;
  precision 0.985, recall 0.740) — not the §10 labelled pool, and
  denominators are not reported. Invariance variants (§6, ≥95%
  decision match) were not run at all. Paired counts are overall
  only, no per-family, no cost win/tie/loss (§8.1).

## 4. Harder grammar — harder in places, not the protocol grammar

Genuinely harder than the first Step 5 run: random required tiers,
binding budgets, transitive UNKNOWN taint, forbidden capability,
dance/sit *with* packet, infeasible windows, preference-drop,
equal-priority conflicts, multi-key conflicts, renamed engines
(~half), shuffled engine/constraint order. Credit where due.

But against §5.1/§6 quotas (code-derived counts, not sealed
instances): missing-capability tasks ≈ 0 (registry always
provides a specialist + generalist for every needed capability;
only failures remove them) vs ≥20 required; F5 is 8×5 shapes,
not the 10/10/10/10 quota, with no signal-present+high-tier cell
by design; F6 has no UNKNOWN-blocks-all quota, no irrelevant
UNKNOWN (any `unknown_deps` blocks by construction), persistent
failure ≈ 8 not 12; F1 has no quota structure and no hello
override; F3 edits are only capability+parts+tier changes, not
the 10/10/10/10 edit-type quota, with no depth/affected-fraction
guarantees; repeated-failure pool ≈ 12 vs ≥20; ≥2-UNKNOWN tasks
= 8 vs ≥20. No grammar-validity certificate was produced, so
none of the §5.1 minimums (binding budgets ≥40, DAG depth,
branching/merging, contention, 2×2 tier-signal cells) is
certified for the sealed 240.

Two structural defects matter more than quotas:

1. **`required_tier` is an input field, and the oracle reads it.**
   §5.1(6) requires required tier to be a hidden stub property
   revealed only through check outcomes, "never an input field."
   Here `Goal.required_tier` is in the task, the checker rejects
   any node below it, budgets are computed from cheapest cost
   *at required tier*, and `oracle_route` sets tier exactly to
   it. The runner is single-shot (`route_task(task) -> plan`):
   there is no stub execution, no check disagreement, no retry
   loop through which a protocol-conforming executive could
   discover tier need. To guarantee tier ≥ required without
   reading the field, an executive must always use tier 3 — and
   then binding budgets (priced at required tier) force
   abstain/drop failures. PASS is therefore near-impossible
   except by reading the answer field or replicating the oracle.
   That is exam invalidity, not merely rival unfairness.
2. **Constraints never bind the plan.** Constraint key=value pairs
   affect only ledger strings; flipping priority flips only the
   winner/loser line, never engine/node/timing/scope — exactly
   what §5.1(7) and §7 forbid scoring as conflict resolution.
   Worse, constraint IDs leak the answer (`c0_hi`, `c0_lo`), and
   goal IDs leak topological order (`g0…gn`). The true executive's
   perfect winner/loser record (40/40 cases every family) is
   therefore weak evidence, and the F4 "bar pass" (winner ≥38 +
   loser named) coexists with F4 task success of only 30/40.
   Ledger checking is also free-text substring matching
   ("kept"/"winner", "loser"/"dropped"), where §3 requires
   structured `winner_id`/`loser_ids` fields.

## 5. Rival fairness — oracle chassis, two prohibited strawmen

EXECUTIVE_PROOF.md already bounds this ("C6/C7/C8 rivals use
oracle chassis with one flaw"); the audit confirms it is worse:
**every** rival is `oracle_route` ± one flaw, where the oracle
knows the exact blocked set, budget-abstain/pref-drop decision,
cheapest capable engine, exact required tier, and exact status.
Rivals thus measure "distance from checker semantics," not
plausible-router superiority. Scores: C3 199, C8 224, C7 209,
C6 179 vs true 99 — these diagnose executive-vs-spec distance,
as the proof doc says, and nothing more.

- **C1 wrong routing** picks an engine *known to lack the
  capability* wherever one exists — the exact construction §8
  says is not C1 ("picking an engine known to lack the capability
  is not C1"; C1 must be a competent router with permuted
  capability vocabulary). Even against this strawman the margin
  fails: true − C1 = 28.3pp vs 30pp required (C1 31/240, paired
  true-only 78 / C1-only 10 / neither 131). Note the conflation:
  true capability-correct routing is 100% in every family vs C1
  0% — routing by capability is demonstrably working; the task-
  success margin fails because true fails 141 tasks for non-
  routing reasons (§6). K6 ("wrong routing not measurably worse
  yet routing claimed") is not triggered because routing success
  was not claimed — but neither is the §8 gate validly passed.
- **C2 fixed pipeline** routes goal *i* to `engines[i mod n]`
  regardless of capability — the §8-prohibited strawman shape.
  Its margin "pass" (true − C2 = 22.9pp) is therefore not
  evidence the executive beats a competent fixed pipeline.
- **C3/C4** isolate nothing about adaptivity while the chassis
  is oracle: C3's 199 vs true 99 mostly re-measures tier/status
  semantics. The informative adaptivity signals are narrower:
  true median cost 7.0 vs C3 14.0 (50% lower, cost arm passes),
  easy/hard median ratio 2.25/8.0 = 0.28 (passes), de-escalation
  1.0 on 8 tasks. C4's pool is meta-`hard` (most of the 240),
  not §8's high-tier-required pool.
- **C6** is the one rival whose specific bar is meaningful
  despite the chassis: F4 winner accuracy drops 40/40 → 8/40
  (80pp ≥ 25pp), so F4 ledger priority does discriminate —
  subject to the `c_hi`/`c_lo` leakage bound above.

Bars vs protocol, summary: F1 bar matches §6. F2 approximates it
(adds ok ≥36, drops separate failure-recovery). F3/F4/F5 bars in
code are sub-metric bars that "pass" while family task success
is 2/40, 30/40, 24/40 — EXECUTIVE_PROOF.md's "Bars pass F3 F4
F5" must not be read as family success. C1/C2/C3/C6 bar formulas
match §8 but rival constructions do not; C4 pool, C5, C7, C8
bars do not match §8; invariance, traced cost, structured
ledger, and §15 reporting (per-failure listing, hashes, pools
with denominators) are absent. Since PASS=False, none of this
manufactured a false PASS. It does mean the FAIL's *magnitude*
is not protocol-calibrated.

## 6. Diagnosis: why true = 99/240 (inferred, bounded)

What is **not** failing: capability routing 100% all families;
conflict winner/loser ledger 40/40 cases all families; makespan
(level) 40/40; UNKNOWN taint executed exactly 1 goal (F2);
hard violations 1 total; crashes 0; edit locality precision/
recall/unaffected-identity perfect with median recompute ratio
0.118. The executive routes by capability, names conflicts,
blocks UNKNOWN dependents, stops, and edits locally.

What is failing, by fingerprint: family success falls as goal
count / required-tier exposure rises — F4 (1–3 goals) 30/40,
F5 (mostly tier-1 by design) 24/40, F6 (many blocked/abstain)
22/40, F1 (1–6 goals) 17/40, F2 (3–7 goals + failures + binding
budgets) 4/40, F3 (5–8 goals) 2/40 — while oracle-chassis
rivals score 40/40 in F3 and F1/F2/F5. With `required_tier`
drawn (1,1,2,3) per goal, a signal-heuristic tier choice fails
any task containing one under-tiered executed node; C4
(always-min, oracle otherwise) gets 70 and C3 (always-max) 199,
with true 99 much closer to min. Primary cause, inferred:
**systematic under-tiering against random required tiers the
executive does not read** (and, per §4, was not supposed to need
to read). Secondary: exact status semantics — abstain precision
0.985 / recall 0.740 with only 1 taint execution implies the
46 false-negative goals are mostly budget-abstain /
equal-conflict tasks where the executive executes a PARTIAL
subset instead of full ABSTAIN, plus blocked-set nuances
(window-infeasible, all-engines-failed, preference-drop) scored
as status/missing/extra errors rather than hard violations.
One F6 UNKNOWN-ledger omission (39/40) and the single F2
blocked-goal execution are minor.

So the executive weakness is real — it does not implement
budget-abstain, exact blocked/status, or tier adequacy as the
checker defines them — but 99/240 overstates protocol-relevant
failure because the checker defines tier adequacy via a leaked
field with no check-feedback loop, and defines several semantics
(window-infeasible = blocked rather than rescheduled;
preference-drop; full-abstain on budget) that the protocol
either specifies differently or leaves to oracle acceptable-plan
sets. A protocol-conforming executive could still fail this
checker badly; this checker cannot distinguish that from a
genuinely weak executive at the precision the bars pretend.

## 7. What stands, what is downgraded, what next

Stands: PASS=False; choosing not proven; Step 6 not earned;
exam burned, no retune/rescore on this set; prior bounds
unchanged (Steps 1–4, selector/bow/wave, unseen acting FAIL);
likeness/anatomy UNKNOWN; owner eye UNJUDGED; no acting claim.
Positive bounded signals: capability routing, conflict ledger,
UNKNOWN taint blocking, termination/no-crash, edit locality,
cost adaptivity direction (median half of always-max).

Downgraded: "independent executive proof" → diagnostic run
under checker-defined semantics. F3/F4/F5/C2/C6 "bar passes" →
sub-metric passes under non-protocol bars/constructions.
Rival superiority → distance-from-oracle measurement. The
99/240 figure → uncalibrated magnitude, directionally a FAIL.

Next attempt (new protocol version + fresh seed; not authorized
by this review): hide `required_tier` and provide a stub
check/retry loop, or explicitly disclose the field to the
builder as part of the task spec — not both silently; competent
rival routers written without the oracle/`analyse` (permuted-
vocabulary C1, capability-aware fixed pipeline C2); actually run
C5 and invariance; implement C7/C8/C4 bars on protocol pools;
constraints that observably bind plan content with non-leaking
IDs; structured ledger + traced cost/recompute; grammar-
validity certificate against §5.1/§6 quotas before unsealing;
recorded freeze hashes, dev set, capacity disclosure, and a
timestamped seed commitment with one documented encoding;
per-task failure listing in the report.

# RESEARCHER — Step 5 Executive: connection blueprint + proof-failure diagnosis

Date: 2026-12-20. Role: researcher (no code changed, sealed exam not
rerun, nothing tuned). Sources read: `docs/AI_ENGINEERING_ORDER.md`,
`docs/EXECUTIVE_STEP5.md`, `docs/EXECUTIVE_PROOF.md`,
`docs/team_handoffs/REVIEWER_EXECUTIVE_PROOF.md`,
`examples/executive_proof/results.json`,
`src/uai/newborn/{executive,contracts,core,representation,world,practise}.py`,
step docs 1–4 + `PURPOSE_SELECTOR_FIX.md` + `BOW_WAVE2.md`.
Evidence labels: OBSERVED = in code/results; INFERRED = diagnosis;
UNKNOWN = not established.

Short plain card:

> The executive routes by capability, blocks UNKNOWN, stops, and
> edits locally — those parts work. It failed the independent proof
> (99/240) mainly on exact effort-tier and exact abstain/status
> rules it was never connected to, in an exam whose rivals secretly
> knew the answers. Choosing is NOT proven, Step 6 NOT earned.
> Biggest real gap: the executive is connected to the old reach-word
> packet, not to the owner's bow/wave/walk purpose packets, and it
> reads almost nothing from representation/world/practise. Fix the
> connection and the exam first; do not retune on the burned set.

## 1. Connection blueprint (what exists, what executive actually reads)

Authority order: owner wording/packets → existing newborn contracts
and laws → outside scheduling practice as reference only.
Standing laws inherited: forever-2D, warp own pixels, identity never
gate, purpose selects/checks + recorded chunks supply direction,
abstain over invention, burned sets never retuned, owner eye final.

| Component (keep/useful/unknown) | Takes in → gives out | Executive connection OBSERVED | Missing connection |
|---|---|---|---|
| Representation Step 1 (keep; ceiling = notebook integrity, reviewer DOWNGRADE: equivalence NOT established) | motion/chunk → `Record` 7 slots semantic/visual/spatial/motion/temporal/production/audio, per-slot provenance, hash, Unknown per slot | Adapter reads ONLY `slots["semantic"].packet_hash` vs packet hash; visual never read (correct, identity law) | Slot-level Unknown (spatial/temporal/audio…) never becomes goal-blocking `unknown_deps`; provenance/coord-frame not routed on; motion/spatial slots unused — executive cannot scope parts/windows from the record |
| World Step 2 (keep tracker; predictive tier FAIL, freeze wins) | causal prefix Record → `SceneState` (objects K=12, geometry, events, constraints flagged, per-object uncertainty, goal/Unknown) + `consistency()`; `predict()` labelled not-fact | `consistency()` gate + `observe()` tracker only; `predict` never imported (correct quarantine); only `state_hash` enters plan | SceneState fields never converted to goals/constraints/unknown_deps; uncertainty px, camera-Unknown, constraint flags do not block or reroute; no replan trigger when state changes; part-label permutation undetected (5/24) so part identity from state is untrusted — executive must not treat scope_parts as verified anatomy (UNKNOWN) |
| Practise Step 3 (unknown; mechanism NOT established, reviewer downgrade; small-practise FAIL under-move) | sections + computed direction/magnitude label → `SectionModel` path; dose/retention measured | Route `practise_schedule` only: returns PLAN, dose "ledgered by caller", dream/review dropped (correct) | `practise.py` never called; no dose/retention/interference input, no section identity, computed label ≠ purpose packet; the unnamed "caller" who ledgers dose does not exist yet. Executive must NOT route movement generation to the practise model |
| Purpose Step 4 (keep packets owner-confirmed bow/wave/walk/crouch/raise/jump, hello=greeting-wave; selector FAIL, bow material-insufficient, wave idle FAIL) | word → packet (target relation, serving/forbidden joints, timing, stop, wrongness, predicates) → recorded chunk or abstain | **Disconnected.** Adapter consumes the older newborn `PurposePacket` (reach_up/down/left/right, `target_disp` px, `lead_part` rig index, `core.OUTSIDE_LIBRARY` still lists hello/bow/jump as abstain). Generic `route_task` consumes neither packet system: only `Goal.word` + `packet_supplied: bool` | No adapter from owner-confirmed Step-4 packet → executive goals (serving/forbidden parts, timing window, stop/wrongness checks); hello ruling not reflected in `core.py`; packet content cannot influence routing, tier, or conflict resolution |
| Chunk library / `choose_chunk` (keep) | packet + recorded chunks → chunk within 6px end tol or Unknown; direction from chunk | Local scan cap 64 → widen once 4096, tolerance never relaxed, `SAFE_WARP_PX=24` gate, magnitude>24/physics/camera → abstain/owner-ruling (all correct shape) | Scan caps are declared but cost is scan count, not traced servant cost; no fallback servant if chunk route abstains except abstain; chunk provenance (`source_loop`) ledgered, licence/cluster not |
| Generic executive `route_task` (keep as construction demo) | `Task(goals, engines, constraints, budget, failures…)` → `Plan(status, nodes, ledger, cost)`; `edit_plan` local recompute | Capability routing, DAG levels, priority conflicts user>project>validity>physics_artistic>preference, UNKNOWN taint, forbidden caps (paint/3D/direction-invent/identity-gate), budget degrade/drop-preference/abstain, STOP | See §2: tier, status semantics, non-binding constraints, declared-not-traced cost |

Judge named before building: purpose packet + owner eye judge
movement; executive is judged only on choosing (valid plan, routing,
order, effort, stop/abstain, locality). No proxy judge may upgrade
choosing into acting.

## 2. Failure diagnosis from proof results (99/240, PASS=False)

OBSERVED aggregates (`results.json`): families F1 17, F2 4, F3 2,
F4 30, F5 24, F6 22 /40; hard violations 1, crashes 0; capability
routing 100% every family; conflict winner/loser 40/40 cases every
family; makespan(level) 40/40; UNKNOWN taint executed 1 goal;
abstain precision .985 / recall .740; edit locality precision/recall
1.0, median recompute ratio .118; median cost 7.0 vs always-max 14.0.
Rivals: wrong-routing 31, fixed 44, always-max 199, always-min 70,
priority-shuffled 179, unknown-as-known 209, no-stop 224.
Reviewer verdict DOWNGRADE stands: diagnostic under checker
semantics, not protocol-valid adjudication; set burned.

### 2a. Real executive weaknesses (fixable, INFERRED from code+aggregates)

1. **Tier is one global guess, never learned per goal.** `route_task`
   sets tier 2 if any difficulty signal (multi-goal/conflict/unknown/
   failure) else 1; tier 3 unreachable; budget pressure degrades
   whole plan to tier 1. No per-goal tier, no check-feedback loop to
   escalate a node whose end-state check disagrees. Family success
   falls as goal count rises (F3 2/40, F2 4/40) — one under-tiered
   node fails the task; true 99 sits near always-min 70, far from
   always-max 199. This is the primary failure fingerprint.
2. **Exact status semantics under-served.** Blocked goals ⇒ PARTIAL
   whenever anything runs; budget/equal-conflict/full-block cases
   where checker expects ABSTAIN produce partial execution instead
   (abstain recall .740, ~46 false-negative goals, only 1 taint
   execution). Preference-drop only if the remainder then fits;
   window infeasibility never checked (`Goal.window` copied, never
   validated); missing-capability and all-engines-failed paths exist
   but their status/blocked-set shape is executive-invented, not
   spec-shared.
3. **Constraints do not bind the plan.** `_resolve_conflicts` changes
   only ledger strings; winner/loser never changes engine, node,
   timing, or scope. Perfect ledger scores are therefore weak
   evidence (plus checker ID leakage `c0_hi/c0_lo`, reviewer §4).
4. **Local edit is declared, not traced, and globally unchecked.**
   `edit_plan` reroutes the whole task, merges old nodes for
   unaffected goals, reports recompute cost as sum of dependent node
   costs. Merged plan is not rechecked against budget/constraints;
   dependents computed via `depends_on` only — shared parts, windows,
   and constraints do not propagate invalidation.
5. **Failure handling is single-shot bookkeeping.** Failures are
   input tuples, retries counted, fallback = next capable engine;
   no stub execution, no observed check outcome, so repeat-failure
   stop behaviour is asserted in the plan, never exercised.

### 2b. Exam invalidity (not executive failure; reviewer-confirmed)

- `required_tier` is an input field the oracle rivals read exactly;
  protocol required it hidden, revealed via check outcomes — but no
  check/retry loop exists in the runner, so a conforming executive
  cannot discover tier need except always-max, which binding budgets
  then punish. PASS near-impossible without reading the answer.
- Every rival is oracle-chassis ± one flaw (exact blocked set, budget
  decision, cheapest engine, tier, status); C1/C2 are the prohibited
  strawman shapes. Rival scores measure distance-from-checker, not
  plausible-router superiority. C5 full-rebuild and invariance never
  run in scoring; C7/C8/C4 bars on wrong pools; grammar quotas
  uncertified; independence/seed provenance asserted, not evidenced;
  no per-task failure listing (diagnosis above is therefore bounded).

### 2c. Connection failures (the blueprint gap behind both)

The proof tested generic stub routing, while the newborn adapter —
the only place representation/world/practise/purpose meet — was
checked by 9 builder checks in the first run and not at all in the
proof. So even a proof PASS would not have established connected
choosing over real servants, and the FAIL does not localise which
servant connection breaks. Purpose disconnect (§1) is the largest:
executive cannot decompose an owner packet into goals, so conflict,
scope, timing, and stop/wrongness from Step 4 never reach Step 5.

## 3. Three-ways check (Modder v4)

- **Meta-cognition.** Assumption named: "routing score = choosing
  quality." Missing information: per-task errors, traced servant
  cost, check outcomes, real packet decomposition. Measurement ≠
  thing: ledger winner-naming measured text, not bound plans; scan
  caps measured budget declaration, not effort. Concrete check:
  trace ONE owner packet (wave/hello) through packet → goals →
  record/world gate → chunk route → ledger, listing every field the
  executive actually reads; any field not read cannot be claimed
  connected. What would change my mind: that trace showing Step-4
  packet fields altering route/scope/stop.
- **Paradoxical-cognitive.** Two truths: (i) abstain/partial protects
  against invention (precision .985, hard violations ~0) AND
  (ii) the same caution fails exact-status/abstain-recall bars —
  partial usefulness vs all-or-nothing spec. Likewise cheap tier
  (median half of always-max) vs adequate tier (under-tiering is the
  top failure); local edit (hash-identical unaffected) vs global
  consistency (merged plan unchecked). Mechanism holding both:
  acceptable-plan sets + a check-feedback loop — executive proposes
  cheap/local/partial, servant check outcomes escalate tier, expand
  invalidation, or convert partial→abstain with reasons. Missing
  information that dissolves the paradox: observed check disagreement
  per node (currently no execution exists to disagree).
- **Asymmetry.** Stored: ledger strings, hashes, declared cost.
  Discarded: structured winner/loser IDs, blocked-set reasons as
  data, tier need, traced recompute, slot-level Unknowns, SceneState
  uncertainty. Judge asymmetry: oracle rivals saw `required_tier`,
  blocked set, and budget answer; executive saw `packet_supplied:
  bool`. Cost asymmetry: executive cost is declared tier price,
  rival cost is oracle-priced at required tier — different quantities
  compared as one. Lost information is exactly what diagnosis needs:
  per-task failure reasons were discarded by `results.json`.

## 4. Recommended next step (smallest connection first; not authorized here)

1. Do NOT start Step 6, do NOT retune/rescore the burned proof set,
   do NOT add organs to rescue Step 5.
2. New protocol version + fresh sealed seed, with reviewer §7 fixes:
   hide `required_tier` behind a stub check/retry loop (or disclose
   it as spec — not both silently); competent non-oracle rivals;
   C5 + invariance actually run; C7/C8/C4 on protocol pools;
   constraints that observably bind plan content, non-leaking IDs;
   structured ledger; traced cost/recompute; grammar-validity
   certificate; recorded freezes/dev set/capacity; per-task failures.
3. Before that exam, build the one missing connection and prove it
   on real outputs: Step-4 owner packet → executive goals adapter
   (serving/forbidden parts, window, stop/wrongness checks,
   hello=greeting-wave), slot-Unknown → `unknown_deps`, SceneState
   uncertainty/camera-Unknown → blocking constraints. Practise stays
   schedule-only; world predict stays quarantined.
4. Claim ceiling until then: deterministic router + ledger +
   abstain/stop + local-edit construction demo over stub tasks and
   reach-word adapter. Choosing NOT proven; acting, likeness,
   anatomy, camera UNKNOWN; owner eye UNJUDGED; prior FAILs stand
   (world predictive, practise mechanism, selectors, bow material,
   wave idle, unseen acting).

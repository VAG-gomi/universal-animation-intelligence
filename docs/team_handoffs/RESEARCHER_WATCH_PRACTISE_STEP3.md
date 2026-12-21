# RESEARCHER — Watch + Practise Step 3: connection map

Role: researcher/connection mapper only. No implementation, no
downloads. Evidence labels: OBSERVED = read in code/files below;
CONSTRUCTION = proposal for builder/verifier; UNKNOWN = not
established. Standing laws: forever-2D screen, PURPOSE is the one
core, purpose selects/checks and real recorded chunks supply
direction, abstain over invention, likeness/anatomy UNKNOWN,
step3 unseen-acting FAIL stands, owner eye final (UNJUDGED).

Sources read: `docs/AI_ENGINEERING_ORDER.md` step 3,
`docs/{REPRESENTATION_STEP1,WORLD_MODEL_STEP2,NEWBORN_UAI_DESIGN,
ONE_CONCEPT,PREUNSEEN_LEARNING_LAYER,FEEDBACK_LOOP,RACE47,
RACE49,RACE50}.md`, `src/uai/newborn/{contracts,core,run,
representation,world,run_world}.py`, `src/uai/race47/run.py`,
`src/uai/race50/run.py` (chunk/descriptor), prior handoff
`RESEARCHER_WORLD_MODEL_STEP2.md`.

## 0. The one design trap that decides step 3

CONSTRUCTION (load-bearing): if the "learner" is the existing
chunk library + `choose_chunk` retrieval, repetition is
decoration. Stored chunks are retained perfectly after one
exposure; a retention test would pass trivially and prove
storage, not practise. Step 3 therefore needs a **stateful,
capacity-limited learner whose state can decay/be interfered
with**, no section lookup at test time, and a replay audit
(parameter count vs practised data; min distance from output to
any practised path; whole-NN replay is a kill/ceiling arm, as in
race50). Conversely a closed-form ridge solve also has no
repetition effect. Repetition must act through sequential
updates (SGD epochs / EMA with decay) on shared parameters, so
interference and forgetting are physically possible in the
mechanism. If shuffled-label or single-exposure arms match the
repeated arm, practise is decoration and the claim dies
(NEWBORN_UAI_DESIGN curriculum kill criterion, same form).

## 1. Material that exists (OBSERVED, no downloads)

- 5 loops (`race21/learn.py:LOOPS`): `idle`,
  `making_something`, `milestone_level_up`, `waking`, `working`.
  Panels `examples/race26/cache_panels_<loop>.npy`, each
  `(120,480,480,3)` uint8. Flow `examples/race40/flow_cache.npz`:
  20 keys `<loop>_<anchor>`, anchors `[0,15,30,45]`, each
  `(63,15,15,2)` cumulative flow, 15x15 grid, 32px cells.
  Usable rig frames are anchor+3..anchor+62; panels past
  frame 107 and frames 0-2 have no scored rig state. Anchors are
  overlapping windows into ONE 120-frame timeline per loop, not
  4 independent recordings.
- Rig (race47 `rig_for_anchor`): K=12 unsupervised screen-cluster
  parts, k-means (seed 47) on position+colour of foreground cells
  (colour norm > 40), centres refit per LOCO fold on the 4 train
  loops, same centres for all loops/anchors within a fold.
  State `(63,48)` = 12 x `(pivot_dx,pivot_dy,angle,log_scale)`.
  Parts with <3 cells copy the global similarity (fallback =
  unknown part, carries no part-specific signal). Rig
  observability PASS bounded (residual 3.03px vs global 4.77,
  shuffled 4.34); race47 phase FAIL (shuffled bins equal) —
  phase is decoration, do not build curriculum timing on it.
- Newborn chunks (`newborn/run.py:chunks_from`): W=16 points
  (15 steps), stride 4, starts 3,7,...,47 = 12/segment,
  48/loop, 192/train-fold library. Path `(16,12,2)` pivot
  displacement relative to chunk start ONLY; angle/log-scale
  dropped. Adjacent chunks share 12/16 frames; anchors duplicate
  the same timeline offset by 15. **192 is pseudo-replication,
  not 192 independent sections.** Race50 chunks instead keep the
  full 48-dim delta at bounds 0/15/30/45 — a different unit;
  builder must pick one representation and never mix scores.
- Newborn reach-the-mark PASS bounded (true 0.85, shuffled-goal
  0.00, median err 5.09px, n=80): goal-conditioned retrieval +
  warp endpoint only. Step 1 Record PASS is synthetic-set
  notebook integrity (reviewer DOWNGRADE: same-array cross-format
  trap, vacuous decode parity). Step 2 world model predictive
  tier FAIL kept (real-arm prediction loses to freeze at h4/h8,
  direction cos h4 -0.15; several PASS sub-bars downgraded NOT
  ESTABLISHED). **Step 3 may use `world.observe` as state
  formatting only; it may not claim a predictive world-model
  foundation.**
- Prior rehearsal already failed in one form: preunseen
  DAgger-style own-rollout rehearsal moved spacing ratio
  0.152 -> 0.126 (worse), direction cos 0.0010, warp loses to
  copy. Feedback-loop gain correction overshot (spacing
  0.126 -> 2.82 -> 4.23 -> 1.35), direction stayed chance.
  Dream/review-repair must enter as capped ablation arms with
  controls, never as assumed improvements, and never as gain.

## 2. Smallest honest section unit (CONSTRUCTION)

Canonical section = one chunk path `(15,12,2)` + part
centroids `(12,2)` + provenance key `(loop,anchor,start_t)`,
encoded as a step-1 `Record` via `encode_chunk`. To keep
sections independent, use **non-overlapping sections from one
anchor per loop** for the scored set: anchor 0, starts
3,18,33,48 with W=15 points (14 steps) exactly partitions the
usable frames 3..62 = 4 sections/loop, 16 per LOCO train fold,
20 total. (Declared deviation from newborn W=16: four W=16
sections do not fit a 63-frame segment — start 48 would need
frame 63; `choose_chunk` timing_steps must then be set to 15.) That is
small and that is the truth of the material; report per fold
and per section, never pooled precision. Overlapping chunks /
other anchors may serve only as declared *views* (practise-time
variation of the same underlying interval), grouped by
`(loop, absolute frame interval)`; an interval and any
overlapping interval must never split across practise/test, and
view count must never be reported as section count. Stitching
anchors into one 108-frame timeline is UNKNOWN (different flow
references and seed centroids per anchor) — do not claim it.

Eligibility/selection bias must be reported, not hidden:
`choose_chunk`/`warp_servant` reject `max_disp > 24px`
(`SAFE_WARP_PX`), end tolerance 6px, start gate 64px. Builder
reports how many canonical sections are warp-eligible; excluded
sections are abstentions, not silent deletions. Timing is in
frames/steps: Record `dt=1/12` is declared, not measured
(race47 video is 24fps) — true dt UNKNOWN, never convert
retention "delay" to seconds.

## 3. Action labels without inventing semantics

Three tiers, kept separate in every record/ledger entry:

1. **Provenance (OBSERVED):** loop name, anchor, start_t, fold,
   record hash. Loop name is a clip identifier, NOT a verified
   per-section action label; a section inside `waking` is not
   thereby "waking". Never train/report it as semantics.
2. **Geometric descriptor (computed, deterministic):** derived
   from the section's own path by frozen formulas, named
   geometrically, e.g. `lead7_endNE_12px_returnLow`. Minimum
   fields: lead part = argmax over parts of max excursion
   (tie-break lowest index; note newborn `run.py` instead picks
   lead = largest foreground share — two different definitions,
   builder must pick one and declare it); end displacement of
   lead (dx,dy px) and its octant only if `||end||` clears a
   pre-registered floor, else `return/hold`; magnitude bin;
   return ratio `||end||/max_excursion` (race49: acting here is
   excursion-and-return, COM path ~9x straight distance, so
   end-only labels erase the movement); peak-excursion time;
   hold fraction and reversal count reusing world.py frozen
   event thresholds (speed <0.05px/step hold, peak >=3px,
   reversal speed >=0.3) as computed events, not meanings.
   Existing `Chunk.end_label` (`max_end_<px>`) is too crude and
   is dropped by `encode_chunk` anyway; Record semantic slot
   holds only `{word,packet_hash,lead_part}` — target_disp is
   not stored, so builder needs a hash->packet ledger or a
   declared slot extension with provenance.
3. **Purpose packet (authored geometric target):**
   `author_purpose` reach_up/down/left/right = lead part to a
   12px cardinal mark in 16 steps. This is a geometric task
   spec, not discovered semantics. Runners hardcode
   `confirmed_by_owner=True` — that is NOT an owner ruling and
   must be disclosed wherever packets are used. Words outside
   the library (dance/jump/hello/bow) abstain (`Unknown`);
   step 3 adds no new words. True semantic labels exist only
   from the owner, capped/small, in a later step; proxy judges
   cannot substitute (feedback-loop bound). Race50 Laban
   descriptor is a proxy computed from the whole held path —
   using it as a test section's label leaks the answer; usable
   only as a train-side descriptor with that bound named.

Label leakage bound: a geometric label derived from a section's
own end state gives away the endpoint by construction. Score
middle-path shape/spacing/direction as the retention claim;
endpoint error is reported separately and never alone.

## 4. Connection map (build inside, not beside)

```
panels + flow_cache
  -> race47 features/kmeans/assign/rig_for_anchor   (fold centres)
  -> newborn chunks_from / canonical sections      (path+cents)
  -> representation.encode_chunk -> Record         (7 slots, hash)
  -> world.observe(prefix Record) -> SceneState    (tracker only)
  -> NEW practise learner (servant, shared params) (see §5)
  -> core.warp_servant (own pixels) + measure_endpoint (M1)
  -> contracts.Ledger (append-only practise/dream/repair log)
```

- Cue problem (OBSERVED in the data shape): chunk path is
  relative to its own start, so every section starts at zero
  displacement; start state alone cannot identify which section
  to reproduce — an uncued learner can only average (freeze).
  The practise cue must therefore be **observed prefix
  (watch) + geometric purpose packet**: e.g. first 4 frames of
  path + lead/target/return descriptor -> reproduce remaining
  11 frames by rollout. Prefix frames are given, never scored.
- `choose_chunk` stays the retrieval ceiling/control and the
  purpose checker; it is not the practise learner (§0).
- Not connected: fear/CFHM/MAF/LHE organs, feedback gain,
  race47 phase, identity/visual slot as gate (observer only),
  `world.predict` as a foundation claim (FAIL kept).
- Ledger entries per exposure: section record hash, arm, order
  position, update count, dream/repair provenance. Without this
  the repetition schedule is unauditable.

## 5. Smallest feasible learner + curriculum (CONSTRUCTION)

Per-part shared autoregressive delta model, numpy SGD,
deterministic seeds, CPU-trivial (rig recompute dominates:
newborn run 58s, race47 36s; no GPU, no downloads):

- Input per part/step: current disp (2), velocity (2), centroid
  normalised (2), step phase t/14 (1), cue embedding (lead
  one-hot or descriptor features, small). Output: next delta
  (2). Shared across all 12 parts and all sections (that sharing
  is what makes interference/forgetting real). Small hidden
  layer or low-rank form; parameter count reported and kept
  well below practised data size (16 sections x 14 steps x
  12 parts = 2688 correlated pairs/fold — correlated, so claim
  capacity bound qualitatively, not as 2688 independent samples).
- Watch: teacher-forced one-step prediction on the section
  (observe prefix, predict next), repeated exposures.
  Practise: rollout reproduction from prefix+cue without teacher
  forcing. Dream: rollout own errors; correction pairs at
  visited states with target = recorded delta at the matched
  time index (alignment assumption declared); own generated
  path is never trained on as if true. Review/repair: localise
  error per part/time vs recorded section, retrain failed
  sections only. Each of dream/repair is an ablation arm vs
  equal-update controls (random-section retrain), per §1
  failures.
- Curriculum order easy->hard by measured quantities only:
  excursion magnitude, spacing, other-part motion, return
  ratio, warp eligibility. Falsifier required: shuffled order
  and direct (no curriculum) at equal exposures/updates; if
  ordered <= shuffled, curriculum is decoration and is dropped
  (design-doc kill criterion).

## 6. Retention test design (CONSTRUCTION, verifier freezes bars)

Structure per LOCO fold: practise sections come from the 4
train loops (seen-material claim only); the held loop is never
practised and serves only as transfer/abstain diagnostic, never
as the retention gate. All 5 loops are burned by races31-53 +
steps 1-2, so this is validation on seen loops, never pristine
unseen; hyperparameters inherited from prior runs are declared,
not retuned on scored sections. Validate mechanics first on
synthetic trajectories (`run_world.synth_traj` families) where
forgetting/retention ground truth is controllable; real arm
runs once under frozen protocol.

Arms, equal total updates unless the arm definition is the
variable: (A) single exposure then interference; (B) repeated
spaced (e.g. 4 exposures interleaved with other sections);
(C) massed repeat (4 consecutive) — separates spacing from
count; (D) diverse sections, equal exposures (different
sections, same descriptor bin) — separates repetition from more
data; (E) shuffled-label repeated; (F) shuffled-time sections
repeated; (G) no-practise, copy/freeze, mean-path, and
retrieval ceiling (`choose_chunk`/whole-NN) beside every number.
Delay = fixed count of interference updates on other
sections/labels with no target replay; test immediately and
after interference, retention = after/before error ratio per
section. Order counterbalanced across folds/seeds; multiple SGD
seeds; paired per-section differences, sign consistency across
folds — n=16/fold supports no pooled precision claim.

Metrics: continuation path RMSE (px), magnitude-weighted
direction cosine, spacing ratio, endpoint error (separate, §3),
worst-part error, abstain rate. Warp MAE diagnostic only beside
copy (freeze trap: copy wins MAE by not moving; preunseen/
race50 both show this). Proposed relative bars for verifier to
freeze: B beats A after interference by a pre-registered
margin, B retention decay < A, E/F worse than B, ordered
curriculum > shuffled order, output not a replay (min distance
to practised paths > 0 with spacing/direction still earned).
Absolute px bars must come from synthetic/train-only calibration
fixed before scoring, never from inspecting scored sections.

## 7. Pitfalls checklist for builder/verifier/reviewer

1. Retrieval-as-learner trivial retention (§0); closed-form
   solve with no repetition effect; per-label prototype tables
   with disjoint rows (no interference possible = rigged test).
2. Pseudo-replication: overlapping chunks/anchors counted as
   independent; overlapping intervals split practise/test.
3. Fold-relative part identity: part index/lead_part meanings
   change per fold; never pool part-level claims across folds
   as if anatomy. Fallback (<3-cell) parts copy global motion.
4. Representation mixing: newborn pivot-only path vs race50
   48-dim delta; angle/scale silently present/absent.
5. Cue leakage: label/descriptor computed from the scored
   continuation (endpoint, Laban-from-held-path, peak time of
   full section in cue); prefix frames scored as prediction.
6. Freeze/melt metric traps: MAE alone, spacing alone (race50
   shuffled graph had amount ratios closer to 1), endpoint
   alone. Direction + spacing + path error together, always
   beside copy/shuffled.
7. Dream self-confirmation: training on own rollout as truth;
   repair = secretly more updates than control; gain-style
   correction (feedback-loop overshoot) re-entering as repair.
8. Selection bias: warp-eligibility filter, descriptor-bin
   filtering, or lead-definition choice quietly dropping hard
   sections (milestone/waking folds were weakest in race50 —
   per-fold reporting, mean never rescues a fold).
9. `confirmed_by_owner=True` hardcoded in runners presented as
   owner confirmation; loop names presented as action semantics;
   reach words presented as language understanding.
10. Claim creep: retention of practised geometric sections on
    burned loops is the ceiling. Not acting, not purpose
    understanding, not newborn learning in general, not
    likeness/anatomy (UNKNOWN), step3 unseen FAIL stands,
    Q1-Q4 acting-data ruling still owner-pending (silence is
    not yes), owner eye UNJUDGED and not spent on internals.

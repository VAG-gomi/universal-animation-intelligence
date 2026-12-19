# VERIFIER — Pre-unseen learning layer: must-pass gates, kill criteria, leakage traps

Role: independent adversarial verifier (OPC-style team). Scope: inspection only of
race47/51/52/53 code+docs+results. **No layer implemented here.**
Owner constraints binding on builder: no acting-data downloads (Q1–Q4 unanswered,
silence is not yes); warp own seed pixels only, code never paints her; identity/
anatomy observer only, never a gate in loop; forever-2D (screen x/y only);
honest FAIL kept, no rescue/rescore; likeness UNKNOWN, owner eye final.

Evidence labels: OBSERVED = read in code/results below. INFERRED = verifier
conclusion from that code. UNKNOWN = not established.

---

## 0. Verdict in one paragraph

OBSERVED: rig state is observable (race47 B1–B4,B7 pass; phase B6 FAIL);
fear/clock correspondence is tiny-but-nonzero yet direction near chance
(race51 cos 0.0212, spacing corr 0.0393, MAE 29.05 > copy 23.21, FAIL);
weight-space structure beats shuffled weights but freeze/mean wins MAE
(race52 zero 0.641 < taskvec 0.767 < persistence 0.896, cos persistence
0.129 > all learned ≤0.044, FAIL); organs integration FAIL, kill triggered,
rollout spacing ratio 0.0909 (race53). INFERRED: a pre-unseen layer built on
this stack will most likely fail by (a) oracle/future leakage through rig
states, hazard series, edges, or psi, (b) fold-local part identity being
treated as global anatomy, (c) MAE selecting freeze/mean-delta, and
(d) single-permutation shuffled controls that are identical-by-construction
or strawmen. Gates below are designed to catch exactly those four.

**Burned-data warning (must be stated in any builder protocol):** all 5 loops
have been scored in LOCO repeatedly (races31–53) and design choices (K=12,
loss weights, alpha clamp 0.5, thresholds) were informed by those scores.
LOCO on these 5 loops is therefore **validation, not pristine unseen**, for
any new layer. A final unseen claim needs material/design frozen before
scoring and, ideally, a genuinely new loop or owner-chosen Exam B moment.
Do not relabel LOCO-after-tuning as "unseen acting". Step3 unseen FAIL stands
until a pre-registered exam passes all its bars.

---

## 1. Leakage / pitfall audit (what builder must avoid)

### 1.1 Oracle rig states — the master trap
- OBSERVED `race47/run.py:71-117 rig_for_anchor`: per-part similarity state at
  every t is Procrustes-fitted from that panel's own cumulative flow
  `F[t]-F[2]` (race40 flow cache). Race47 declares this oracle-state
  reconstruction. `states[2]≈0` by construction; seed delta uses t=1→2 only.
- Trap: any feature/target/goal/psi/hazard computed from `states[t>2]`,
  `cache[(held,a)]`, true spacing, or true events of the held segment is
  future information. Legitimate generation inputs are only: seed panels
  anchor..anchor+2 (pixels, fg, lab assignment, fear from states[:3] as in
  `race51/run.py:23-41`), training-loop statistics, and the model's own
  previous predictions.
- Trap: teacher-forced one-step scores (race52 `seg_xy`, race53 `dataset`)
  feed true previous delta every step. They cannot support a rollout/acting
  claim. Race53 one-step integrated MAE 0.692 coexists with rollout spacing
  0.0909 — shrinkage compounds. Always report autoregressive rollout beside
  one-step; bars for acting must be on rollout.

### 1.2 Race53 rollout hazard is oracle-contaminated (do not copy)
- OBSERVED `race53/run.py:164-171`: rollout computes
  `hz = hazard_series(seg, edges, Wc)` from the **true held segment** and
  feeds `hz[min(t,59)]` (scale + clock) while `prev` is predicted. True
  future event history thus modulates generation. Even so spacing froze.
- Required fix pattern: hazard/event history must be recomputed step-by-step
  from **predicted** deltas (seed history only at t≤2), identically in
  training-rollout and generation. Same rule for gate, phase, spacing,
  fragility updates, psi adaptation, any "clock" derived from motion.
- Related alignment check: `hazard_feats` (`race53/run.py:30-39`) puts
  history `<t` in `X[t]`; `cfhm_XY` predicts `e[1:]` from `H[:-1]`, i.e.
  without the latest event. Conservative, not leaking — but builder must
  prove alignment with a future-perturbation test (§3, G2), not by reading.

### 1.3 Fold-local part identity ≠ anatomy, ≠ global part j
- OBSERVED: centroids are k-means (seed 47, random init from training X) on
  training loops only (`race47/run.py:35-48,179-195`; same pattern 51/52/53).
  Within one fold, train+held share centroids, so part j is consistent
  **inside that fold**. Across folds, label permutation is arbitrary: part 3
  in fold-idle need not be part 3 in fold-waking. Anatomy naming UNKNOWN.
- Trap: pooling per-part priors/FiLM/fragility/psi/task-vectors across folds,
  averaging per-part metrics across folds as if j were one organ, or
  pre-training on all-5-loop centroids then running LOCO. Any of these either
  leaks held identity or scrambles correspondence.
- Trap: `lab,fg` are recomputed per anchor from seed panel `a+2`
  (`features`, colour-norm>40 fg). Part cell membership changes by anchor;
  pooling anchors assumes same part. Parts with <3 fg cells silently take
  global transform in rig state (`race47/run.py:96-104`, unknown 0–1/fold)
  yet `race48 state_to_flow` applies per-part state anyway. Builder must
  log unknown-part rate per fold/anchor and declare the fallback; a layer
  that "learns" an unknown part is learning the global transform.
- Required: either (i) keep everything fold-local and report per-fold, or
  (ii) align parts across folds using **training/seed geometry only**
  (e.g. Hungarian match on centroid position+colour), pre-registered, and
  prove label-permutation equivariance (§3, G3). Never align using held
  motion, held warp MAE, or visual anatomy guesses.

### 1.4 Normalization provenance
- OBSERVED good practice to keep: `dmu/dsd`, fear `fmu/fsd`, gate median
  spacing, phase mu/sd, CFHM q75+fragility are training-only in 47/51/52/53.
- Traps: (a) any mean/std/median/quantile/clip bound computed over all 5
  loops, over held anchors, or over generated+true pooled; (b) ad-hoc
  constants fitted by eye on held results (`fears/10.0` race53:102,
  hazard scale `clip(0.5+hz,0.5,1.5)`, ledger interval `sigma*[0.7,1.4]`
  race53:133-134, loss weights race51) reused as if principled — they are
  hyperparameters and must be chosen on inner validation only (§4);
  (c) per-dimension `dsd` mixes px, radians, log-scale into one normalized
  MAE and distorts direction cosine (pivot xy divided by different stds).
  Report raw-space pivot error (px) and angle/log-scale error separately
  beside normalized MAE, or the layer can win by fitting amplified
  low-variance dims.
- **Misnamed freeze (critical):** race52 "zero" (`race52/run.py:117-118`)
  and race53 "freeze" (`race53/run.py:131`) predict 0 in **normalized**
  space = raw mean delta `dmu`, not zero motion. True freeze/copy is
  seed-held (race51 copy MAE 23.2084). Builder must include **both**
  arms, correctly named: `copy_true_freeze` and `mean_delta`. Any claim
  "beats freeze" against normalized-zero alone is false labelling.

### 1.5 Freeze-rewarding MAE (rewarded laziness)
- OBSERVED three times: race51 mse_control spacing ratio 0.1297 wins MAE
  over main 0.5598 by near-freezing; race52/53 mean-delta MAE 0.641 beats
  every learned arm; copy beats main+mse on warp MAE. Persistence direction
  cos 0.129 (52/53) beats all learned arms — continuing last movement is
  the direction bar to beat, not 0.
- Rule: warp MAE / delta MAE is **never a sole or primary bar**. Every exam
  must jointly require: spacing ratio in pre-registered band (history uses
  [0.5,1.5]), spacing corr above bar (history 0.3, race51 got 0.039),
  direction cos > persistence **and** > shuffled distribution (not merely
  >0; race51 B6 passed at 0.0212 — that bar was too weak to mean acting),
  and MAE < copy. A model that moves correctly but loses MAE, or wins MAE
  by freezing, is FAIL for acting; report both facts, do not average away.
- Direction cos pitfalls: unweighted mean over part-steps lets near-zero
  true vectors (noise direction) dominate; eps choice matters. Pre-register
  magnitude-weighted cos (weight = |true pivot step|) beside unweighted,
  in raw px space, and state which is the bar.

### 1.6 Shuffled controls — validity failures already observed
- Race47 shuffled-part: label permutation destroys spatial contiguity —
  easy strawman; beating it proves only that contiguity matters. Phase
  shuffled bins: bin means ≈ global mean, shuffled 0.8297 ≈ phase 0.8299 —
  correctly exposed shrinkage. Lesson: control must preserve everything
  except the claimed correspondence, including smoothness/marginals.
- Race51 shuffled_pure: same permutation applied to fears **and** gate
  targets (fear↔gate pairing preserved); held fear permuted only across
  4 anchors of the **same held loop** (loop identity leaks into control;
  permutation may contain fixed points). Weakens B3/B6 evidence.
- Race52 shuffled_soup: weights permuted within matrix — same marginals,
  destroyed structure; valid falsifier for weight structure, but single
  seed (99+i). Race53 shuffled_psi: `psi_shuf = mean(train psi) ≈ 0`
  (`race53/run.py:113`) — identical to integrated by construction, B1
  unpassable; owned in RACE53.md. Shuffled_edges: hazard ridge **retrained**
  on shuffled edges and fragility/self-history left intact, so control
  relearns; AUROC 0.7152 vs 0.7183 shows edges carried ~nothing.
- Required control design (§3, G5): ≥20 permutations on validation, report
  distribution (mean, sd, 95th pct), main must beat the distribution not
  one draw; permutation must break exactly the claimed link (fear↔segment,
  edge↔part-pair, psi↔loop, phase↔time) while preserving marginals,
  autocorrelation where claimed irrelevant, and training procedure
  (declare retrain-vs-freeze; if retrained, say control can relearn and
  interpret accordingly). No fixed points where avoidable; permutation
  seeds pre-registered. If shuffled ≈ main, mechanism is decoration —
  kill, do not pick a friendlier shuffle.

### 1.7 Oracle arms and selection leakage
- OBSERVED: oracle_rig / oracle warp / melting-oracle are ceilings
  (race47 oracle MAE 18.64, race51 20.17). Race53 protocol lists
  `maf_full_oracle_psi` but code ARMS omit it — protocol↔code mismatch.
- Rule: oracle arms are diagnostics only: excluded from bars, model
  selection, early stopping, threshold/alpha choice, and video selection.
  Any use of held psi, held goal keyframe (Exam A), held spacing quantiles
  for gate hold/snap scoring *selection*, or EIG anchor chosen on held
  disagreement then scored on held Y (race53:146-163) must be labelled
  oracle/selection-on-held and cannot support unseen claims.
- Ledger/commitment trap: race53 ledger interval is computed from train
  sigma but **after** predictions P are built in code order, with arbitrary
  [0.7,1.4] factors. A commitment counts only if hash of protocol+config+
  interval is written before held data is loaded for scoring.

### 1.8 Seen vs unseen boundary / anchor overlap
- OBSERVED: anchors 0/15/30/45, segments 63 panels — segments overlap
  heavily within a loop (anchor0 t=3..62 covers anchor15/30 seeds and
  futures). LOCO by loop is clean; **split by anchor within a loop is not**:
  validation future frames appear in training segments.
- Rule: splits are by loop, or by non-overlapping time blocks with embargo
  ≥ segment length (60+ panels) between train and validation. Seed window
  (anchor..anchor+2) is the only held-loop information allowed at
  generation; anchor+2 seed of a later anchor is future relative to an
  earlier anchor — never use cross-anchor held information.
- Identity observer: fg/colour features and any identity/anatomy score may
  be reported, never used to gate, select, early-stop, or rerank outputs.
  Warp provenance: output pixels must be resampled seed pixels only
  (backward warp, border replicate declared); overlay/diagnostic drawing
  must never be presented as her acting. Forever-2D: no z/depth/3D lift
  anywhere in state, features, or loss.

---

## 2. Must-pass gates (all required before any unseen scoring)

Builder pre-registers each gate with numeric bar **before** validation
scoring. Suggested bars are grounded in race47–53 numbers; builder may
tighten, not loosen after seeing scores.

- **G0 Protocol freeze.** Protocol file hashed (sha256 in results, as
  47/51/52/53 do) before scoring; code+config+seeds+hyperparameters frozen
  with it. Any change after scoring = new exam, old FAIL kept.
- **G1 Split integrity.** Outer split by loop (or embargoed blocks, §1.8);
  inner tuning split nested inside training loops only (§4). Assert in code:
  no held loop name in any fit/normalization/centroid/threshold call.
- **G2 Causality / future-perturbation.** Perturb or replace all held
  panels/flow/states after anchor+2; generated rollout must be bitwise
  identical. Perturb held future spacing/events/psi likewise. This single
  test would have caught race53 hazard leakage. Must pass for every arm
  claimed non-oracle.
- **G3 Part-identity discipline.** Fold-local centroids from training only;
  unknown-part rate reported; label-permutation equivariance test
  (permute part labels consistently in train+seed → predictions permute
  identically, metrics unchanged) OR pre-registered seed-geometry alignment.
  No anatomy names; parts are screen clusters.
- **G4 Normalization provenance.** Every statistic listed with source set
  (training loops / seed window / constants pre-registered). Raw-space
  errors reported beside normalized. `copy_true_freeze` and `mean_delta`
  both present, correctly named.
- **G5 Controls.** Copy, mean-delta, persistence, global/K=1 or
  no-mechanism ablation, and ≥20-draw shuffled distribution per claimed
  mechanism (§1.6). Main must beat shuffled 95th percentile on the
  mechanism's own metric (direction for direction claims, AUROC for timing
  claims, gate corr for clock claims), not only on MAE.
- **G6 Anti-freeze joint bars (rollout, autoregressive).** All of:
  warp MAE < copy; spacing ratio in [0.5,1.5]; spacing corr > 0.3;
  magnitude-weighted direction cos > persistence and > shuffled 95th pct.
  One-step metrics reported but cannot pass the exam alone.
- **G7 Oracle hygiene.** Oracle arms labelled `oracle_*`, excluded from
  bars/selection/tuning/video choice; protocol↔code arm list identical.
- **G8 Owner-constraint compliance.** No downloads/external data in loop;
  warp-own-pixels provenance test (output pixel values ⊆ resampled seed,
  border mode declared); identity observer not in any gate/selection path
  (grep-able); state/features 2D only; likeness UNKNOWN, owner eye final,
  video actual|generated|copy shown, mid-frame included.
- **G9 Honest reporting.** Per-fold results (not mean only — race51 folds
  range MAE 17.9–47.5, means hide fold failure), bars table, FAIL kept,
  runtime, protocol sha, deviations listed. Mean-of-folds bars must also
  state worst fold; a pass driven by one fold is flagged, not hidden.

## 3. Kill criteria (stop, do not tune around)

- K1: G2 causality test fails for a non-oracle arm → exam invalid, fix is a
  new pre-registered exam; leaked scores are burned, not "approximately ok".
- K2: Main ≤ shuffled distribution (95th pct) on mechanism metric, or
  shuffled ≈ main within noise → mechanism is decoration at n=4 training
  loops (cf. race47 phase, race53 psi/edges). Drop or redefine before
  building on it; do not claim correspondence.
- K3: Rollout spacing ratio outside [0.5,1.5] or spacing corr ≤0.3 while
  MAE "wins" → freeze/shrinkage selected by MAE. Kill acting claim.
- K4: Direction cos ≤ persistence (0.129 benchmark) on validation →
  direction not learned; more loss tweaks on 5 loops are not the unlock.
  Next honest step is acting data under Q1–Q4 ruling or Exam B owner
  moment judged by eye — not another architecture claim.
- K5: Warp MAE ≥ copy on validation mean, or ≥ copy in ≥3/5 folds →
  generation harms pixels vs holding seed. FAIL kept.
- K6: Unknown-part rate or joint violations (|angle|>30°, scale outside
  [0.7,1.4], race47 B7) above pre-registered bound → rig state not sane
  enough to learn on in that fold; declare UNKNOWN, do not impute silently.
- K7: Any need for held-loop statistics, held psi/goal, identity gating,
  painted pixels, 3D lift, or external acting data to pass → outside owner
  constraints. Stop and surface to owner; silence on Q1–Q4 is not yes.

## 4. How to test on seen/validation ONLY (no tuning on held loop)

1. **Nested LOCO.** Outer fold = held loop, touched once at the end.
   Inner folds = leave-one-out over the 4 training loops (or embargoed
   blocks) for **all** choices: K, thresholds, loss weights, alpha, epochs,
   early stopping, clip bounds, control design. If a choice was informed by
   races47–53 outer scores, declare it inherited/burned in protocol.
2. **Freeze then single shot.** Hash protocol+code+config; run outer folds
   once; report per-fold + mean + worst fold. No reseeding, no "one more
   epoch", no threshold nudge after outer scores. Failure = FAIL kept;
   next idea = new protocol, and outer loops are then validation for it.
3. **Validation-first development.** Iterate freely on inner folds and on
   seen-loop replication (labelled replication, never unseen). Use
   synthetic/unit tests for G2/G3/G8 (future perturbation, label
   permutation, pixel provenance) — these need no held data at all.
4. **Controls on validation.** Shuffled distributions, persistence, copy,
   mean-delta computed on inner folds during development; outer controls
   use pre-registered seeds/draws only.
5. **Selection discipline.** Model/arm/video/anchor selection by inner
   validation or pre-registered rule only. EIG/ledger commitments hashed
   before outer scoring. Oracle arms never select.
6. **Owner eye last.** Only after numeric gates: video actual|generated|copy
   to owner, likeness UNKNOWN until owner verdict. Owner FAIL overrides
   numeric PASS for acting/likeness claims; numeric FAIL is not rescued
   by a good-looking frame.

## 5. Builder handoff checklist (attach to protocol)

- [ ] Burned-data statement (§0) + Q1–Q4/no-download statement
- [ ] Input whitelist per arm (seed window / training stats / own predictions)
- [ ] Statistic provenance table (G4) + part-identity plan (G3)
- [ ] G2 causality test code + result, before outer scoring
- [ ] Control list with ≥20-draw shuffled design (G5)
- [ ] Joint anti-freeze bars incl. persistence direction bar (G6)
- [ ] Oracle arm list = protocol arm list, excluded from selection (G7)
- [ ] Nested-split diagram: outer held untouched until single shot (§4)
- [ ] Kill criteria K1–K7 copied with numeric bars filled in
- [ ] Per-fold reporting template + owner-eye video plan (G8/G9)

UNKNOWN: whether any pre-unseen layer can beat persistence direction and
copy MAE simultaneously from 4 training loops — races47–53 give no example.
That is the exam. Honest FAIL is an acceptable, expected outcome.

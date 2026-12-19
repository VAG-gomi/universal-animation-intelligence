# PREUNSEEN protocol — Seen-Loop Rehearsal & Attachment Validation layer
Pre-registered BEFORE scoring (sha256 recorded in results.json and in
docs/PREUNSEEN_LEARNING_LAYER.md). Builder role, OPC-style team mechanism
only; no OPC code installed/run. Inputs: team_handoffs/
RESEARCHER_PREUNSEEN_LAYER.md + VERIFIER_PREUNSEEN_GATES.md (binding),
race47 rig, race48 state_to_flow/flow_spacing, race51 fear_vec,
race52/aigrim_learn DeltaMLP+taskvec, race53 organs (flaws fixed below).

## 0. Burned-data / boundary statement (verifier §0, K7)
All 5 loops (idle, making_something, milestone_level_up, waking, working)
have been scored in LOCO repeatedly (races31-53); design choices (K=12,
anchors, ridge lambda, MLP size/epochs, alpha clamp, blend, decays) were
informed by those scores and are declared INHERITED/BURNED. This exam is
seen/validation ONLY: outer leave-one-loop-out is VALIDATION, never
pristine unseen, never an unseen-acting claim. Step3 unseen FAIL stands
regardless of this result (step3_unseen_pass=false always here).
No acting-data downloads, no capture burden, Q1-Q4 unanswered (silence is
not yes). Warp own seed pixels only (backward warp, border replicate);
code never paints her. Identity/anatomy observer only, never a gate,
selector, or early-stop. Parts are fold-local screen clusters, anatomy
UNKNOWN, no anatomy names. Forever-2D: state/features/loss screen x/y
(+angle/log-scale of 2D similarity) only. Likeness UNKNOWN, owner eye
final. No phi/golden-ratio mechanism. Jiggle/secondary physics: NOT in
this layer (absent, not acting). Fear = seed-motion proxy, not felt fear.

## 1. Splits: nested by loop; within-loop anchor split REJECTED (embargo)
Outer validation fold: 1 held loop, scored once after protocol freeze.
Inner nested folds: leave-one-out over the 4 outer-training loops, used
ONLY for LHE ledger interval calibration (no hyperparameter tuning
anywhere; every hyperparameter below is fixed/inherited pre-registered).
Within-loop anchor splits are not used: anchors 0/15/30/45 with 63-panel
segments overlap heavily, and an embargo >= segment length (63 panels)
inside a 120-panel loop cannot separate train/validation segments
(verifier §1.8). Split-by-loop is the embargo. Asserted in code: held
loop name appears in no fit/normalization/centroid/threshold call for
its fold; inner pipelines refit centroids+statistics on their 3 loops.
Pipelines/rigs are cached by exact training-loop set (outer sets of 4,
inner sets of 3); cache reuse never crosses a training-set boundary.

## 2. Input whitelist per arm (causality, verifier G2)
Generation (rollout) inputs ONLY: seed state (rig state at anchor+2),
seed delta (anchor+1 -> anchor+2), fear_vec from seed states t=0..2,
part edges/lab/fg from seed panel anchor+2 geometry, training-loop
statistics/models, and the model's OWN previous predicted deltas.
Hazard and gate/clock are recomputed step-by-step from PREDICTED deltas
(seed-delta event/spacing only at step 0). Race53's oracle rollout hazard
(hazard_series from true held segment) is explicitly NOT copied.
One-step organ tests may use true PREVIOUS delta/event history (causal
teacher forcing, labelled one-step; cannot support rollout claims).
Oracle arms (oracle_rig, oracle_psi) are ceilings/diagnostics only:
excluded from bars, selection, tuning, video choice (G7).
Future-perturbation test (must pass, K1): perturbing/replacing all
validation states/panels after anchor+2 leaves generated rollout
bitwise identical (generation function never receives them; tested in
run + unit tests). Hazard-at-t invariant to events >= t (unit test).

## 3. Layer architecture (connected, not beside)
Rig: race47 K=12 screen clusters, centroids k-means(seed47) on training
loops' seed panels only; rig_for_anchor states (63,48); segment =
states[2:63] (61 states, 60 deltas); seed delta = states[2]-states[1].
Unknown-part rate (parts <3 fg cells, global-transform fallback in
race47) and joint-violation rate reported per fold (K6 bound: unknown
mean >2.0 parts/anchor or violation frac >0.05 => fold declared
UNKNOWN for rig sanity; still reported, not imputed).
Per-step input (67): prev normalized delta (48) [proprioception/
efference-copy channel: own issued delta] + fear normalized (4, seed
only) + clock (3: sin/cos of target-step progress t/59, prev_gate) +
CFHM hazard per part (12). prev_gate = clip(prev_spacing /
train_median_spacing, 0, 2), prev_spacing = mean per-part pivot speed
(px) of prev delta (predicted in rollout). Target: next normalized
delta (48). Teacher pairs per segment (60): (seed delta -> delta0),
(delta0 -> delta1), ..., (delta58 -> delta59), hazard/gate from the
prev delta's event/spacing history (causal alignment: hazard predicts
NEXT event from history including prev event; race53 skipped one step).
- CFHM timing organ: part event = pivot speed > train q75 speed.
  Edges per segment from seed geometry: exp(-dist/150), diag 0,
  row-normalized. Hazard features per part (5): neighbour event-history
  taps decay 0.5/0.8/0.95 (edges @ history), fragility (train event
  rate per part), self-history decay 0.7. Hazard ridge lambda=1
  (inherited) -> next-event score, clipped [0,1] for Brier.
- Fear/camera-clock organ: fear_vec (race51, seed motion only:
  inward/downward/shrink/speed) + clock/gate above. No learned gate;
  gate is deterministic from predicted spacing (declared; gate-vs-true
  spacing corr is the test, gate-vs-predicted would be tautological).
- MAF separability organ: phi = rehearsed ridge (below); psi_loop =
  0.5 * mean residual of phi on that training loop's teacher pairs
  (inherited shrink). maf_mech masks psi (=0). Non-degenerate controls:
  psi_swapped = whole psi vector of a (drawn) different training loop
  added to phi; psi_signflip = -psi of a drawn training loop. Race53's
  mean-psi shuffle (~0, identical by construction) is NOT used.
  Degeneracy check: mean ||psi|| reported; <0.05 => MAF bar cannot pass.
- Aigrim consolidation organ: per-training-loop DeltaMLP specialists
  (din=48 prev delta only, hid=64, epochs=300, lr=0.01, seed=52;
  inherited race52) on that loop's teacher pairs; taskvec =
  safe_apply(base, mean task_vector, alpha=1.0) clamped by tiny-tier
  maxAlpha=0.5. Pooled MLP = same net trained on all training loops.
- REHEARSAL (new core): ridge lambda=10 (inherited) first fit on
  teacher pairs; then 3 rehearsal rounds: rollout the COMBINED system
  (0.5 ridge + 0.5 taskvec) on each training segment from its seed,
  feeding own predicted deltas (hazard/gate recomputed from predicted),
  collect (input_t -> true delta_t) pairs; refit ridge on teacher +
  all rehearsal-round pairs pooled, equal weight. Taskvec frozen during
  rehearsal (declared). This trains the layer on its own issued deltas
  (efference-copy distribution), targeting rollout shrinkage (race53
  spacing ratio 0.0909) before any unseen exam.
- Proprioception/efference-copy organ: rollout state tracker compares
  issued-delta state vs efference-predicted state; correction
  delta -= k*(state - efference_state), k=0.2 fixed, all 48 dims.
  In unperturbed generation the term is identically zero (declared,
  not hidden). Tested ONLY as synthetic perturbation recovery: at
  rollout step 30 add +4px raw x to every part's issued pivot delta;
  recovery = mean |state - clean_own_rollout_state| over steps 31..60,
  proprio vs open-loop. Proves correction loop only; no body-ownership,
  anatomy, or acting claim.
- LHE ledger/EIG organ: ledger commits, BEFORE outer validation
  scoring (hash of ledger written into results), a per-anchor one-step
  normalized-MAE interval for layer_combined = [min, max] of inner-fold
  per-anchor validation MAEs (16 values; nominal coverage for a new
  exchangeable anchor = 15/17 = 0.88; no arbitrary sigma factors).
  EIG diagnostic (labelled selection-on-validation, verifier §1.7):
  families = layer_combined / taskvec_only / persistence_onestep /
  mean_delta one-step predictions; disagreement per anchor = mean std
  across families; chosen anchor = max disagreement; gain =
  log(4) - entropy(SSE-softmax family weights) on that anchor; random
  baseline = mean gain over all 4 anchors (equal budget) + 20 seeded
  random-anchor draws. EIG cannot support any unseen claim.
Combined prediction: 0.5 * rehearsed_ridge(67-input) + 0.5 * taskvec
(prev delta). Blend inherited race53.

## 4. Arms (protocol list = code list, G7)
Rollout arms (60 steps, all 4 anchors/fold):
 layer_combined, layer_no_rehearsal (teacher-only ridge + taskvec),
 layer_no_cfhm (ridge retrained without hazard inputs, rehearsed,
   + taskvec), ridge_rehearsed_only, taskvec_only,
 persistence_rollout (repeat seed delta), mean_delta (normalized 0 =
   raw train mean delta dmu every step; NOT freeze),
 copy_true_freeze (raw zero delta; state = seed state; warp = seed
   pixels), oracle_rig (true states; ceiling only).
One-step arms (teacher-forced, labelled):
 layer_combined, maf_mech, maf_psi_swapped, maf_psi_signflip,
 oracle_psi (psi from validation residuals; oracle only), taskvec,
 pooled_mlp, shuffled_weights, persistence_onestep (prev true delta),
 mean_delta, copy_true_freeze_onestep (raw zero delta).
Correct naming (verifier §1.4): copy_true_freeze != mean_delta; race52
"zero"/race53 "freeze" were mean_delta. Both present everywhere relevant.

## 5. Controls: >=20 shuffled draws where feasible (G5)
Seeds pre-registered: base seed 20261219; draw i uses seed base+i.
- CFHM shuffled_edges AUROC: 20 part-label permutations of edges,
  hazard weights FROZEN (declared; control cannot relearn), scoring
  inputs recomputed with permuted edges. Plus fragility_only arm.
- Rollout shuffled_edges: 20 draws, combined rollout hazard recomputed
  with permuted edges (frozen weights).
- Rollout shuffled_fear: 20 draws, ridge retrained (teacher+rehearsal)
  with fear vectors permuted across training segments (derangement
  where possible, no fixed points enforced by rejection), validation
  fear also permuted across the fold's 4 anchors per draw; taskvec
  unchanged (fear does not enter it). Combined rollout scored.
- psi_swapped: 20 draws of donor training loop (uniform, seeded).
- shuffled_weights: 20 draws, weights permuted within each matrix of
  merged taskvec net (race52 falsifier, now a distribution).
- random EIG: 20 seeded anchor draws.
Report per control: mean, sd, 95th percentile (per fold, then mean
across folds). Main must beat the distribution on the mechanism's own
metric, not one draw and not MAE alone. If shuffled ~= main, mechanism
is decoration (K2): kill that organ claim, do not pick a friendlier
shuffle. Permutations break exactly the claimed link, preserve
marginals; training procedure per control declared above.

## 6. Metrics (decomposed, never MAE alone; G4/G6)
Rollout per arm/fold (mean over anchors; per-fold + mean + worst fold):
 warp MAE vs actual panels (arms: layer_combined, layer_no_rehearsal,
   copy_true_freeze, mean_delta, persistence_rollout; fast_warp cv2
   backward warp of own seed pixels, border replicate),
 spacing ratio (mean gen flow_spacing / mean true), spacing corr
   (per-anchor Pearson, 0 if gen spacing constant),
 direction cos magnitude-weighted (weight=|true pivot step|, raw px)
   and unweighted, both reported; bar uses magnitude-weighted,
 normalized delta MAE, raw pivot MAE (px), angle MAE (rad),
   log-scale MAE (separate; normalized MAE mixes units, declared).
One-step per arm/fold: normalized MAE, magnitude-weighted + unweighted
 direction cos (raw px pivot), raw pivot MAE px.
Organ metrics: CFHM AUROC + Brier (vs fragility_only, shuffled dist);
 gate-vs-true-spacing corr (rollout); ledger coverage per anchor +
 interval width; EIG gain vs random; psi norms; proprio recovery ratio;
 unknown-part rate; joint-violation frac.
Statistic provenance (G4): dmu/dsd (training segment deltas), fmu/fsd
(training fears), event q75 + fragility + median spacing (training
deltas), centroids (training seed panels), hazard/ridge/MLP/psi
(training pairs), ledger interval (inner folds only), edges/lab/fg/
fear/seed delta (validation seed window only). No statistic uses
validation future. Raw-space errors beside normalized everywhere.

## 7. Bars (all pre-registered; PASS = all; honest FAIL kept)
Organ bars:
 O1 CFHM: mean AUROC >= 0.70 AND > shuffled_edges 95th-pct mean AND
    > fragility_only mean AUROC.
 O2 LHE: ledger per-anchor coverage in [0.60, 1.00] (nominal 0.88)
    AND EIG gain mean > random-anchor mean gain.
 O3 MAF: maf_mech one-step MAE mean < psi_swapped mean MAE AND
    maf_mech mag-weighted cos > psi_swapped mean cos AND mean
    ||psi|| >= 0.05 (non-degenerate).
 O4 Aigrim: taskvec one-step MAE < pooled_mlp MAE AND < shuffled_
    weights mean MAE AND taskvec cos > shuffled_weights mean cos.
 O5 Fear/clock: layer_combined rollout spacing corr mean > 0.30 AND
    > shuffled_fear 95th-pct spacing corr AND gate corr mean > 0.20
    AND > shuffled_fear 95th-pct gate corr.
 O6 Proprioception: recovery ratio (proprio/open) mean < 0.80.
 O7 Rehearsal: |log spacing ratio| layer_combined < layer_no_
    rehearsal AND layer_combined mag-weighted cos >= no_rehearsal cos.
Joint anti-freeze bars (rollout, verifier G6):
 J1 warp MAE layer_combined < copy_true_freeze (mean AND >=3/5 folds).
 J2 spacing ratio mean in [0.5, 1.5].
 J3 spacing corr mean > 0.30.
 J4 mag-weighted direction cos > persistence_rollout cos AND >
    shuffled_fear 95th-pct cos (combined rollout).
 J5 rollout normalized delta MAE layer_combined < persistence_rollout.
Gates: G0 protocol hash before scoring; G1 split integrity asserted;
G2 causality/future-perturbation bitwise test pass; G3 part-permutation
equivariance of hazard organ (unit test) + unknown rate reported;
G4 provenance table + copy/mean_delta naming; G5 controls above;
G6 = J1-J5; G7 oracle hygiene; G8 owner constraints (no downloads,
warp-own-pixels zero-flow identity test, identity not in gate path,
2D only, video actual|layer|copy with mid-frame); G9 per-fold +
worst-fold reporting, runtime, deviations.
Kill criteria K1-K7 (verifier §3) copied: K1 causality fail => exam
invalid; K2 main <= shuffled 95th on mechanism metric => decoration,
drop claim; K3 spacing ratio outside [0.5,1.5] or spacing corr <=0.3
while MAE wins => freeze selected, kill acting claim; K4 direction
cos <= persistence => direction not learned, next step is acting data
under Q1-Q4 or Exam B, not architecture tweaks; K5 warp MAE >= copy
mean or >=3/5 folds => generation harms pixels, FAIL kept; K6 rig
sanity bound above; K7 any need for held statistics/psi/goal, identity
gating, painted pixels, 3D, external data => stop, surface to owner.

## 8. Outputs / deviation rule
Code: src/uai/preunseen/ (core.py organs+rollout+metrics, run.py
runner, NOTES.md). Results: examples/preunseen/results.json.
Video: examples/preunseen/actual_vs_layer_vs_copy_idle_validation.mp4
(idle validation fold anchor0, actual|layer_combined|copy_true_freeze,
60 frames) + mid.png. Report: docs/PREUNSEEN_LEARNING_LAYER.md.
Tests: tests/test_preunseen.py (synthetic organ/causality/equivariance/
provenance tests + results consistency).
Deviation rule: a crash/bugfix before results.json is written and
before any validation metric is inspected (runner prints progress
only, no metrics) is recorded as a deviation, not a new exam. Any
change after inspecting validation metrics = new pre-registered exam,
old FAIL kept. No reseeding, no threshold nudge after scoring.

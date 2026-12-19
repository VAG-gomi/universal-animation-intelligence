# Organ-vector feedback protocol (pre-registered before scoring)

Untried fix after ORGAN_FEEDBACK saturation collapse (uniform gain
x1.278, shuffled identity 4/5 folds): unsaturated per-section,
per-part v1 organ VECTOR feedback correcting direction, not scalar
gain. No downloads. All 5 loops burned; LOCO = validation only,
step3 unseen FAIL stands regardless. Owner eye final, likeness
UNKNOWN, anatomy UNKNOWN (fold-local screen clusters K=12).
Sections 6 x 10 steps, parts K=12, iterations cap 2, final only.

## Correction field
Field F[s,j] in R^2 (px/step) added to pivot delta of part j in
section s during rollout (preunseen generator, theta=0 otherwise).
No clipping/tanh/sigmoid on any organ signal; measurement floor
eps=1e-3 px only. Safety: none on field magnitude; CORA/efficiency
multipliers declared below; max |F| reported. Saturation audit:
clipped fraction must be 0 by construction and per-organ signal
std across (s,j) > 0 reported per fold.

Organ vectors (generated states + training-loop refs + seed geometry
only; held actual never in feedback):
- TRACE: (ref_speed_j - gen_speed_sj) * u_gen_sj, weight 0.30.
  ref_speed_j = median training part speed; u_gen = unit generated
  section mean direction (seed-delta direction if speed < eps).
- S_t coherence: (ref_coh_j - gen_coh_sj) * perp component of section
  COM unit direction wrt u_gen * ref_speed_j, weight 0.20.
  coh = mean cos of step deltas to section mean direction.
- JEPA: ridge latent predictor (training sections) mean-delta(s) ->
  mean-delta(s+1); error e_j = pred_j - gen_mean_{s+1,j} applied to
  section s+1, weight 0.30 * trust_s, trust = UNCLIPPED
  persistence_mse/jepa_decoded_mse at horizon mapped s->(1,4,8,15,15,15)
  from race29 JEPA refit on training S_t contracts (epochs=100).
  Declared: predictor is ridge on rig section means; JEPA supplies
  horizon trust only, not direction weights.
- Executive: fear*desire*inward_dir_j*ref_speed_j*
  (hold_frac_s - ref_hold), weight 0.10. Plan from executive_plan
  ("Miss Shy Lady idle shyly"); inward from seed geometry.
- Identity/anatomy observer: measured per section (boundary16 on
  warped idle diagnostic + unknown frac), applied vector ZERO.
  Owner never-gate law overrides: report-only, never shrink/freeze.
- CORA multiplier per section: exp(-0.1*max(log excursion_s -
  ref_log_excursion,0)) from verified melt rule; in (0,1], no clip.
- Efficiency multiplier per section: 1/(1+gen_spacing_s/ref_spacing)
  phone-budget proxy; declared, applied to field only.

F = cora_s * eff_s * (0.30 TRACE + 0.20 S_t + 0.30*trust JEPA
    + 0.10 executive + 0 identity)

## Arms
initial (field 0), vector, amount-matched (uniform magnitude =
mean |F| along generated direction per s,j), sign-flip (-F),
copy_true_freeze, shuffled organ vectors: 20 draws permuting F
across (s,j) jointly (derangement over 72 cells), delta metrics
only. Leakage: perturb held future, rerun, bitwise identical.

## Bars (all must pass; honest FAIL kept)
B0 saturation: clipped fraction 0 and every applied organ signal
   std>0 in >=4/5 folds; shuffled field differs from F in 5/5 folds
   (mean |F_shuf-F| > 0.1 mean |F|).
B1 warp vector < initial mean and >=4/5 folds, no fold >1.25x initial.
B2 warp vector < copy mean.
B3 spacing ratio in [0.5,1.5] >=4/5 folds and log-err < initial >=4/5.
B4 direction cos > initial, > shuffled p95, > amount-matched.
B5 spacing corr > initial and > shuffled p95.
B6 melt boundary excess <= initial + 0.05.
B7 transfer: field averaged from training-loop feedback applied to
   held, log spacing err < initial.
B8 leakage bitwise all folds.
Kill criterion: B4 fail or B0 fail => per-section organ direction
sense NOT established; do not retune weights on burned loops.

## Amendment 1 (verifier, before any scoring)
Verifier handoff docs/team_handoffs/VERIFIER_ORGAN_VECTOR.md: DO NOT
SCORE YET. Fixes incorporated before scoring:
- B0 measures downstream clip binding in rollout_field (fraction of
  part-steps where pre-clip |pivot|>8) and effective/applied field;
  B0 requires clip-binding <0.01, per-organ applied-term norm share
  reported, signal CV>0.05 for trace/jepa in >=4/5 folds. Hardcoded
  clipped_fraction removed.
- JEPA trusts mean-normalised (relative horizon weighting only) so
  trust cannot dominate field scale; raw trusts reported.
- Amount-matched control: per-cell |increment_sj| * u_gen_sj
  (generated direction), isolating direction allocation. B4 must
  beat it by margin 0.005; B5 corr margin 0.02 over shuffled p95.
- Controls transform field INCREMENTS each iteration, not accumulated
  field (sign-flip = -increment; shuffled = permuted increment).
- CORA multiplier per section from section excursion deviation.
- Executive modulation by section spacing deviation (not hold frac).
- Identity: applied zero; per-section identity measurement NOT
  claimed; boundary melt is scoring-only. seg.unknown report-only.
- Kill criterion also triggers if amount control not beaten (B4).

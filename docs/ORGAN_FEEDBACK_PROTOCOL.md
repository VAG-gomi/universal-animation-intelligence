# Organ-feedback loop protocol (pre-registered before scoring)

Owner correction 2026-12-19: prior feedback used an invented proxy
judge; owner label on its video: "third panel melted". Correct source
is the v1 full-stack organs judging right/wrong per section, connected
into correction. Team: builder + verifier (handoff incorporated below)
+ independent reviewer after scoring. No downloads; Q1-Q4 unanswered;
all 5 loops burned, LOCO = validation, never pristine unseen.

## Generator (unchanged, comparable to prior loop)
Pre-unseen pipeline LOCO (train 4 loops, held 1), 6 sections x 10
steps, warp own seed pixels, forever-2D. Correction knobs: per-section
log_gain (clip log[0.2,3.0] total, tighter than prior log 6 melt),
smoothing [0,0.8], spring [0,0.2], gate_sharp [0,2]. Inward knob
dropped (inert in prior loop). Cap 2 iterations, eta 0.35 damped
(prior eta 0.6 overshot: spacing 0.126->2.816->4.233->1.351).
Final iteration only scored; no best-iteration oracle.

## Organ feedback per section (causal; generated + training refs only)
Held actual panels/deltas NEVER enter feedback (proved by
actual-perturbation + future-perturbation bitwise tests, all held
segments). Reference statistics from training loops only.
- Executive (`fullstack.executive_plan`, hand-set law, declared):
  verb idle shyly, fear/expression_cap -> gain ceiling per section.
- TRACE/S_t: rig-flow spacing per section (S_t M.spacing), hold
  fraction (E.hold), seed unknown fraction; full `eye_trace_st` run
  once on idle initial vs organ-final panels as attachment diagnostic
  (14s/60f measured; too slow per segment, declared bound).
- Evaluator causal subset: generated section spacing vs training-loop
  actual section-spacing reference (median/IQR); spacing CV vs
  training reference. Evaluator vs held actual is scoring only.
- JEPA: LOCO trust scalar only. `race29.jepa` refit per fold on
  training-loop S_t contracts (first 80 train, rest test, epochs=100),
  held loop excluded; trust=clip(persistence_h15/jepa_h15,0,1) scales
  correction of late sections (horizon 15). No signed direction claim.
- Identity/anatomy observer: boundary16 on generated section-mid
  panels recorded; boundary excess vs actual is SCORING melt metric
  only, NOT in correction vector (never-gate/shrink law preserved;
  using it to damp would need explicit owner amendment, not assumed).
- CORA step6: verified-rule selector only. Owner-ruled entries incl.
  new verified label "feedback third panel melted: overshoot gain
  destroys identity" recorded; recall of melt/ghost rules activates
  pre-declared damping (eta halved). No organ verdict canonized.
- Efficiency step7: stage timing + iteration cap only; excluded from
  correction (speed feedback rewards freeze). Phone fps UNKNOWN.

Correction mapping (hand-designed layer, declared): section log-gain
delta = eta * clip(log(train_ref_spacing/gen_spacing),-0.7,0.7),
capped by executive expression_cap, scaled by JEPA trust on late
sections, CORA damping applied; smoothing += eta*0.3*clip(cv_excess)
if spacing CV above training ref; spring += eta*0.05*clip(excursion
excess); gate_sharp += eta*0.5*clip(hold_frac_excess). Each knob
tied to organ semantics; theta logged per fold/segment.

## Arms / controls (same magnitude/clipping, 20 draws where shuffled)
initial(off) / organ_feedback(direct causal, held) / transfer(theta
averaged from training-loop organ feedback, no held feedback) /
shuffled_section(organ verdicts permuted across sections, 20 draws) /
amount_matched(uniform gain, same mean |log_gain| as organ, no organ
info) / sign_flip / copy_true_freeze. Shuffled/amount/sign scored on
delta metrics; warp MAE for initial/organ/transfer/amount/sign/copy.

## Validity gate + bars (all must pass; FAIL kept, no rescue)
B0 organ discrimination: spacing-reference score separates training
  actual sections from freeze/overmove/shuffled bad sections,
  AUROC>=0.80 and > shuffled-score p95.
B1 warp: organ < initial mean AND >=4/5 folds; no fold warp >
  initial*1.25 (anti-melt blowup guard).
B2 warp organ < copy mean.
B3 spacing: ratio in [0.5,1.5] >=4/5 folds AND log-err down >=4/5.
B4 direction cos organ > initial AND > shuffled_section p95 AND
  > amount_matched.
B5 spacing corr organ > initial AND > shuffled_section p95.
B6 melt metric: boundary excess organ <= initial + 0.05 mean.
B7 transfer log-spacing-err < initial (else per-segment noise).
B8 leakage proofs: actual-perturbation and future-perturbation
  bitwise identical organ states, all held segments.
Kill: shuffled_section or amount_matched >= organ on B4/B5 => organ
sense not established. Amount-only pass = amount calibration claim
only, never acting. Organ score up is diagnostic, never evidence.
Expectation stated: v1 organs carry amount/timing/traceability,
almost no signed direction; step3 unseen FAIL / likeness UNKNOWN
stand unless B4+B5 pass against nulls. Owner eye final.

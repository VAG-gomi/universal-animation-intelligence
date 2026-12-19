# Aigrim learning category inside UAI — connection map + diagnosis
Date 2026-12-19. Owner order: look deeper, create another learning
category inside UAI by reading his Aigrim repo, fit it in (not
beside), continue similar/opposite diagnosis. Upstream pristine
(workspace/aigrim-fresh v0.4.0, never edited); fork untouched.

## What Aigrim actually contains (read, not claims)
Real mechanisms (src/aigrim.js 511 lines): deterministic xorshift
rng; MLP/DeepMLP/SoftmaxMLP/Regressor with analytic backprop;
TinyTransformer with analyticGrads (full backprop through causal
attention, softmax Jacobian) + trainAdam; WeightSpace
interpolate/taskVector/applyVector/merge/prune/quantize +
limits/safeApply safety tiers; sweep (parallel deterministic
merge by index); epochsToAccuracy.
Cosmetic/unproven (audit 2026-12-17, not ported): CNN features
sum-collapse, WebGPU disconnected shell, GPT-2/SLM multiplier
examples (missing hardcoded weights), dial claims unreproduced.
Python binding is only dataset+MLP (44 lines).

## Connection map (fitted inside, not beside)
Aigrim rng -> aigrim_learn.rng (deterministic init, same basin)
Aigrim analytic grads + Adam -> DeltaMLP.train (48-64-48)
Aigrim WeightSpace -> merge/task_vector/safe_apply on UAI weights
UAI race47 rig state (48-dim, anatomy UNKNOWN) -> DeltaMLP input
DeltaMLP delta -> race48 state_to_flow -> warp own seed pixels
Category name: CONSOLIDATION-BY-WEIGHT-SPACE. Living analog:
sleep/consolidation — listed MISSING in UAI_VS_LIVING_BEING.md.
Per-situation specialists learn separately (waking), then weights
merge offline (sleep) without new data. That is the new learning
category: UAI previously learned only by pooled training,
retrieval, or replication; now also by weight-space consolidation.

## Similar / opposite: Aigrim vs UAI vs living being
|  | Aigrim | UAI | Living |
|---|---|---|---|
| Determinism | same seed same result (strong) | falsifiers/audit (strong) | never identical (opposite) |
| Learning | gradient on tiny nets, weight edits | pooled/retrieval/replication | experience, play, sleep |
| Knowledge creation | limits() itself says tiny edits cannot create knowledge | 4 loops cannot teach direction | body+world generate data |
| Consolidation | merge/task-vector (now ported) | was missing, race52 first test | sleep consolidation |
| Body/psychology | none | fear/clock proxies, weak | drive/appraisal/proprioception |
| Failure shape | cosmetic claims beside real core | disconnected organs beside real eye | variable, alive |
INFERRED: Aigrim and UAI share the same disease — real core,
cosmetic/disconnected parts beside it. Fitting means porting only
the real core into UAI's causal chain and falsifying it there.

## Melting/warp audit (race52 measurement)
Oracle rig flow Jacobian determinant: p5~0.80-0.87, p95~1.12-1.17,
fold fraction 0.0, expansion(det>2) 0.0, compression(det<0.5)
0.04% mean. Yet oracle warp MAE 20.17. So melting is NOT mainly
folding/stretching of a correct flow. Causes, ranked:
1. Wrong predicted direction (race51 cos 0.021): pixels dragged
   to wrong places = smear the eye reads as melting.
2. Coarse 15x15 flow grid (32px cells) bilinear-upsampled to
   480: face/hands/fingers below cell size cannot move as units;
   boundaries blend = melt. Oracle MAE 20.17 despite healthy
   Jacobian proves representation coarseness alone costs this.
3. Occlusion: warp cannot create newly-visible pixels (hair
   behind shoulder, hand opening); border-replicate stretches
   edge pixels instead.
4. Repeated resampling in rollout compounds blur.
Fix direction: finer/local flow + occlusion-aware inpainting from
her own other panels (never paint new identity), direction first.

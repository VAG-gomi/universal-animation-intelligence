# Race41 audit — main issue, glitches/bugs vs undertrained
Owner: "what is the main issue find it or there are glitches and bugs".
Audit only, no rescoring, step3 FAIL stands unchanged.

## Verdict
Main issue is NOT a code bug in attention/gradients. It is target
formulation + undertraining: next-delta-flow is mostly noise, so
MSE-optimal prediction shrinks to near-zero and free rollout decays
to frozen. One proven bug found and fixed in the dimension probe
(below). Several design glitches compound.

## Evidence
- Gradcheck: tests/test_race41.py 4/4 OK (gradcheck, token shape,
  bias locality, dimension synthetic). Manual backprop correct.
- No data leakage in attention training: held loop excluded;
  context t-3..t-1 -> target dl[t]; rgb is anchor seed panel a+2;
  generation seed context panels 0-2 only. Oracle warp beats copy
  (19.24<22.13) so warp sign/construction is not broken.
- Scaling sane: input channel std 0.48-1.35, target std 0.44-0.57.
- Target noise (main): train zero-predictor MSE 0.196-0.324;
  persistence (repeat last delta) MSE ~1.9x WORSE than zero
  (idle 0.562 vs 0.298). Delta lag-1 correlation -0.39..+0.05.
  Per-cell ridge in-sample: MSE 0.2917 vs zero 0.2983 (R2 ~2%),
  predStd 0.081 vs targetStd 0.546. LOCO ridge worse than zero.
  So next delta is ~unpredictable per-cell from context; the model
  predicting small near-zero deltas (predStd 0.066-0.078, one-step
  MSE ~= zero baseline) is behaving MSE-rationally, not broken.
- Undertrained (compounding): 8 epochs x 15 batches = 120 Adam
  steps (protocol cut 40->8 epochs, stride 2, compute cap).
  Train loss 0.299->0.282 idle; zero baseline 0.298, so only ~5%
  below predicting nothing. Param mean |move| ~0.04 vs init sd
  0.25. Overfit diagnostic: 96 samples, 30 epochs, loss
  0.127->0.119 — optimization itself is slow (tiny head Wh*0.1
  makes trunk grads small: Wq/Wk grad norm 0.004 vs Wh 0.26;
  single layer d=16, no norm, 480 samples/fold).
- Rollout collapse mechanism: idle generated |step| mean
  0.188 (first10) -> 0.036 (last10) while actual grows
  0.356 -> 0.942. Shrunk deltas feed back as context, predicting
  even smaller deltas: fixed-point freeze. Teacher-forced training
  never sees its own shrunk context (distribution shift).
- Attention locality bias strong: entropy 5.10, effective keys
  ~165/675, max weight 0.028 — global coordination largely
  pre-blocked by fixed bias (-dist^2/18), learned Q/K barely
  trained. Design glitch, not bug.
- Loss diluted: mean over all 225 cells, mostly static background;
  no foreground weighting. Clip +-6px in generation vs unclipped
  training target (milestone 9.3% of deltas >6): minor mismatch.

## Proven bug fixed: dimension probe default-5
identify_dimension: when 5D probe R2 <= 0, the rule
r2[d] >= 0.95*r2[5] can never trigger (threshold above r2[5]
itself), so identified silently defaulted to 5. Waking
(R2_5=-0.0625) and working (-0.0129) "5D" verdicts were this
fallback, not evidence. Fixed: best<=0 returns identified=None
(UNKNOWN). Corrected reading of race41 folds: 5D in 2/5
(idle, making), UNKNOWN 2/5 (waking, working), 1D 1/5
(milestone). "Motion is 5D in 4/5 folds" is withdrawn.
Further probe bounds (not fixed, redesign needed): features are
mean/std pooled over all tokens, so spatial structure is pooled
away before probing — synthetic controls are global scalars and
pass trivially; random window split leaks overlapping windows
between probe train/test; feature count grows with D, confounding
R2 comparison. Also dimension_id.json has no generating code in
run.py (provenance gap; results not reproducible from repo code).

## What would actually fix it (next protocol, not tuned here)
1. Target: predict cumulative flow / smoothed velocity over k
   frames / phase, not raw next delta (noise). Or spacing-aware
   loss that penalises shrink-to-zero.
2. Training: far more steps (GPU), larger d, norm, head init not
   shrunk, foreground-weighted loss, rollout-aware training
   (scheduled sampling) so context includes own predictions.
3. Dimension probe redesign: per-cell features (no pooling),
   loop-blocked split, equal feature budget per D, UNKNOWN when
   probe explains nothing (now fixed).
More compute alone on the same delta-MSE target is expected to
shrink less but still chase noise; target change is the main fix.

# Race42 protocol — resolve race41 audit issues (pre-registered)
Owner: "Let resolve them". Written BEFORE any race42 scoring.
No tuning after scoring; failures kept; step3 FAIL stands unless
bars below pass. Identity/anatomy observers only (step1+2 law),
not in construction. No external intelligence in loop. Warp of
seed own pixels only (no additive ghost). LOCO: seed panels 0-2,
generate panels 3-62, held loop excluded from all training.

## Audit issues -> fixes (all implemented, none optional)
1. Target noise: predict CUMULATIVE flow increment over 4 frames
   (F[t+3]-F[t-1], residual-anchored at latest cum) = smoothed
   velocity x4, not raw next delta. Context delta channel is
   trailing-smoothed velocity (mean of dl[i-2..i]), matching
   generation context. Generation is chunkwise: predict +4 cum,
   interpolate 4 frames, repeat 15 chunks = 60 panels.
2. Anti-shrink spacing loss: lambda=0.05 * mean_b (log RMS_pred_vel
   - log RMS_tgt_vel)^2, vel = increment/4. Penalises shrink-to-
   zero directly. Gradchecked with the full loss.
3. Foreground weighting: per-cell w = 1 + 4*|v_tgt|/(|v_tgt|+0.25)
   (v px/frame), weighted MSE normalised by sum w. Static
   background no longer dilutes the loss.
4. Rollout-aware training: phase A teacher-forced 6 epochs;
   then rollout on train anchors with current model, collect
   chunk contexts from OWN predicted cums/deltas with corrective
   target (true F[s+3] - own cum[s-1]); phase B 3 epochs on
   teacher+rollout mix. Shuffled-time arm gets identical phases
   with time order shuffled in every context.
5. Larger + norm + optimisation: d_model 16->24, LayerNorm before
   head (manual backprop, gradchecked), head init NOT shrunk
   (race41 Wh*0.1 starved trunk grads), locality bias weakened
   (-dist^2/72 - 0.25*dt; race41 -dist^2/18 pre-blocked global
   attention), stride 1 (race41 stride 2), bs32, lr 3e-3 Adam.
   Target increment clipped +-24px in BOTH training and
   generation (race41 clip mismatch fixed).
6. Dimension probe redesign: per-cell rows (no mean/std pooling),
   loop-blocked CV (each loop test once, never random windows),
   equal feature budget: every D projected to exactly 16 features
   by fixed seeded Gaussian projection of its allowed per-cell
   channels+interactions; multi-output ridge R2 on smoothed
   velocity; UNKNOWN when best R2 <= 0 (audit bug fix kept);
   synthetic known-D controls at feature level; generating code
   in race42 run (provenance gap fixed).

## Arms
main (all fixes), shuffled_time (identical, time shuffled),
oracle_cum (true cumulative flow warp ceiling), copy.
Race41 reference: MAE 25.686, ratio 0.165, corr -0.092;
copy MAE 22.13.

## Bars (mean LOCO)
B1 main MAE < copy MAE
B2 spacing ratio in [0.3, 1.5]
B3 spacing corr > 0.3
B4 main MAE < shuffled_time MAE
B5 dimension synthetic controls recover 1-5 exactly (5/5);
   real-motion ID reported with UNKNOWN allowed, no default
B6 main spacing ratio > race41 0.165 (anti-shrink improvement)
Step3 pass = B1+B2+B3. Anything else: FAIL kept, no rescue,
no rescoring, likeness UNKNOWN owner eyes.

## Amendment (pre-scoring, compute only)
First run killed after ~18min with zero folds scored and zero
checkpoints (shared 1.5 CPU; numpy manual backprop ~50ms/sample,
~49min estimated). Implementation switched to PyTorch autograd
(imported library from existing trilogy venv, torch 2.13) with
identical architecture, loss, epochs, data, bars; weights
initialised from the same seeded numpy init; manual numpy
gradcheck retained in tests as reference. No fold was scored
before this amendment; dimension probe output unchanged.

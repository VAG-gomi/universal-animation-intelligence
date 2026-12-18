# Race31–33 code audit (owner: writing codes has some mistakes)

Independent audit 2026-12-17. Verdict: **no scaling/alignment bug found;
paused motion is design, not a code mistake. One diagnosis sentence in
RACE33.md was wrong (fixed), one minor stats bug fixed. All FAILs stand,
no numbers change.**

## Reproduced exactly
Race33 idle fold recomputed from caches: gate moved 0.1402, mean cos
0.561, gain 0.7333, global gain mean 0.0307; MAE copy 12.9212 /
ungated 14.2701 / global 12.9473 / confidence 13.1281 / shuffled
13.0832; spacing ratios and corrs identical to results.json.
Cache pose == recomputed pose_coef (maxdiff 0.0, all loops).

## Scaling / alignment checks (all correct)
- DCT/IDCT roundtrip maxerr 6e-5. Constant panel 37 -> DC coef 296
  (=8*37, orthonormal DCT) -> delta_panel back to exactly 37.
  Pooling (mean of 2x2 blocks) vs repeat in delta_panel: consistent,
  no factor-4 error. Gradient pose->panel MAE 0.84.
- Channel/freq ordering identical in pose_coef and delta_panel
  (shared FREQS, F-major D=45). Flatten/reshape order consistent
  PCModel <-> delta_coef. Seed alignment: seed panel 2, generate
  3..62, actual slice matches. seed_velocity offset invariance
  maxdiff 1.5e-5 (identity constant claim true).
- Spacing metric synthetic (+2 vs +1 per frame): ratio exactly 0.5.
  deep_numbers (race31/32) and race33 metrics agree in definition.
- Confidence gate synthetic: perfect pred moved 1.0 gain 1.0;
  opposite moved 0.0. Ridge 10 is negligible vs XTX diag ~1e8
  (not shrinkage cause). Uniform-pair refit of velocity W (removing
  origin/horizon duplication weighting, ||dW||/||W||=0.40) gives
  equal/worse spacing — duplication is not the root cause.

## Why she is paused — measured chain (spacing ratio vs actual)
1. Oracle full coef channel (true P_t-P_seed through delta_panel):
   ratio 0.45–0.65, corr 0.92–0.995. **Channel carries motion.**
   RACE33.md claim "channel does not carry / spacing lives outside
   channel" was wrong attribution — fixed in RACE33.md.
2. Oracle PC-K48 projection of true delta: ratio drops to
   0.12–0.23. K48 keeps 92% variance but variance is pose/identity
   magnitude; per-frame spacing is detail the PCs discard.
3. Teacher-forced velocity (true v each step): ratio 0.13–0.27,
   one-step direction cos median idle 0.33, train 0.44–0.79 —
   cross-loop direction mostly wrong.
4. Free rollout: W spectral radius 0.939, median |eig| 0.78;
   |v_t| idle 423 -> 147 (t9) -> 64 (t19) -> 3 (t59), while true
   |v| is preserved (ratio ~1.0, lag1 cos 0.74–0.93). Iterated
   shrinkage = paused. Ungated ratio 0.006–0.055.
5. Horizon gain (~0.03) / confidence gate multiply the *cumulative*
   delta, shrinking it back toward seed: ratio 0.006. MAE-optimal
   shrinkage, spacing-killing by construction.

Race31 identity destruction also design, measured: seed score norm
12164 (global-mean) vs 4737 (own-mean), offset 12101 — identity
offset larger than motion, rotated by A (specrad 0.986).

## Minor issues noted, not verdict-changing (not fixed / fixed)
- FIXED: confidence_gate shuffled stats computed mean_cos_moved on
  shuffled positions. Stats now computed before shuffle. Scored
  numbers unaffected (shuffled stats were discarded in run.py).
- Race32 JEPA arm: seed score 0 = mean-pose trajectory added to
  seed, not velocity identity-constant; label overstates.
- template_delta: delta measured vs template loop's phase score,
  not held seed score (control arm only).
- attention_correction cumulative sum starts at t=2, omits residual
  deltas 0–1 (ablation only).
- mean spacing_corr treats None as 0 (copy arm only).

## Conclusion
Owner suspicion partly right: diagnosis writing was wrong, minor
stats bug existed. Core code arithmetic is correct; FAILs are real
model/design limits: PC48 spacing loss + cross-loop direction error
+ rollout eigen-decay + MAE shrinkage. Next honest step unchanged:
confidence gate on phase/full-detail channel with real spacing,
bars re-registered before scoring.

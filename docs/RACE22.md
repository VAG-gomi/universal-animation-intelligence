# Race22 — fix construction + explicit attention (owner: fix that)

Owner saw race21 generation FAIL and ordered fix, then asked for an
attention algorithm. Machine-only throughout: no external
intelligence, no image model, no own-output training. Training
material is delta coefficients measured from race20 `.uai`
representations of the actual avatar loops (sha256 in results.json).

## What changed vs race21
- **Space**: block-motion + keyframe-delta DCT. 30x30 macroblocks
  (each pooling 2x2 DCT blocks), 15 low frequencies (u+v<=4) x 3
  channels = 45 delta-coefficient channels per macroblock.
  No region centroids anywhere.
- **Construction**: predicted delta coefficients are added to the
  seed panel via IDCT. DC/low-AC changes expression/area/colour;
  nothing is warped/translated. Oracle check (true macro delta):
  idle h15 MAE 11.94 vs persistence 16.40 — construction ceiling
  is real, unlike centroid warp whose oracle lost to copy.
- **Model**: AR(2) + keyframe-deviation mean reversion per channel
  (keyframe every 30 panels), 135 weights + gain.
- **Attention, honestly named**: explicit single-head local
  spatial-temporal Q/K/V attention. Query = current macroblock
  token; keys/values = 27 tokens (3x3 neighbourhood x t,t-1,t-2);
  weights = softmax(QK^T/sqrt(D)/tau - relative-position penalty).
  Projections are diagonal (whitening scales for Q/K, learned
  diagonal Wv fitted as AR-residual correction on train loops).
  This is genuine Q/K/V attention but NOT a transformer: no
  multi-head, no MLP, no full projection matrices.
  Doubt ranking in the thought loop is separate and is NOT
  called attention.
- **Params**: 226 learned total (AR 135 + whitening 45 + Wv 45 +
  gain 1), identical per LOCO fold.
- Thought loop in generation: doubt = per-macroblock predicted
  delta energy; direction = damp worst decile; mathematics = delta
  coefficients; verifier = generated spacing vs train spacing
  median chooses damping. No future panels accessed.

## LOCO panel MAE (starts 10..100 step 10) — attention / no-attention / persistence
| Held | h1 | h4 | h8 | h15 |
|---|---|---|---|---|
| idle | 3.973/3.961/3.804 | 8.646/8.652/8.635 | 12.142/12.137/12.123 | 16.409/16.401/16.396 |
| making | 3.056/3.054/2.989 | 7.413/7.424/7.438 | 10.487/10.492/10.501 | 13.531/13.528/13.533 |
| milestone | 10.637/10.567/10.286 | 20.634/20.410/20.192 | 25.549/25.339/25.107 | 29.290/29.103/28.920 |
| waking | 9.310/9.270/8.921 | 22.676/22.640/22.537 | 32.583/32.509/32.401 | 44.868/44.797/44.709 |
| working | 1.701/1.694/1.540 | 3.915/3.909/3.860 | 5.867/5.862/5.836 | 7.767/7.764/7.752 |

Linear baseline is far worse everywhere (e.g. idle h15 64.79).
Oracle macro-delta ceiling is far better at long horizon
(idle h15 11.94, waking h15 20.08) — the space can carry the
motion; the predictor cannot yet forecast it cross-loop.

## Attention ablation — honest negative
Attention does **not** help here. Learned Wv beta mean is about
-0.006 to -0.009 per fold (near zero, slightly negative): the
machine learned to mostly ignore the attention output. Attention
arm is equal-or-slightly-worse than no-attention in 17/20
loop-horizon cells (only making h4/h8 win by ~0.01). Earlier
prototype arms (fixed-alpha attention, cross-loop prototype
retrieval attention) were much worse and are not the shipped arm;
the learned-Wv gate is what keeps attention from harming.
Diagnosis: neighbour/past delta tokens carry little signal beyond
AR+mean-reversion at macroblock scale because panel-to-panel delta
is anti-correlated (expression oscillation), and cross-loop motion
does not transfer by local similarity.

## Generation — construction fixed, motion still dies (FAIL kept)
Held-out idle, seed panel 2, 60 panels, thought on:
- attention MAE **12.925**, no-attention 12.926, copy-seed 12.921,
  shuffled 12.926. Race21 warp was 28.42 — construction disaster
  fixed (2.2x better, no drift explosion), but generation still
  does not beat copy: predicted delta decays, spacing median
  0.005 vs actual 2.19, spacing corr -0.27. It freezes near seed
  instead of acting. No generation claim earned.
- Side-by-side `examples/race22/prediction_vs_actual_idle.mp4` +
  mid PNG; owner verdict form UNJUDGED.

Bound: codec-like DCT measurement space, not semantic
drawing/acting/understanding. Next honest step: predictor must
learn phase/oscillation (delta sign flips are the signal), e.g.
second-order oscillator state per macroblock or keyframe-to-
keyframe trajectory grammar, before attention can earn its keep.
Tests race17-22 in STATUS.

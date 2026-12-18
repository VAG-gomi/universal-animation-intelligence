# Race43 protocol — Aigrim-UAI fork + LOCO exam (pre-registered)
Owner tapped: "Build Aigrim-UAI fork + LOCO exam". Written BEFORE
any race43 scoring. No tuning after scoring; failures kept.
Upstream Aigrim v0.4.0 ef2e2bd pristine (aigrim-fresh, never
edited); fork at workspace/aigrim-uai-fork (MIT attribution kept).
Identity/anatomy observers only. No external intelligence in loop.
Warp seed own pixels only. LOCO seed 0-2, generate 3-62, held
loop excluded from training. Data/target/loss/epochs identical
to race42 (cumulative K4, anti-shrink lam .05, fg weighting,
rollout phase B, epochs 6+3, bs32, lr3e-3 Adam, clip +-24).

## Fork architecture (JS src/uai-transformer.js + Python twin)
Continuous per-(x,y,t) cell input projection (10ch, no vocab,
no 1D squeeze); learned x/y/t positional embeddings; relative
(dx,dy,dt) bias with learnable coefficients; mask causal in t
only, spatial bidirectional; 2 layers, 4 heads, pre-LayerNorm,
FFN (d->2d GELU->d), biases; continuous cumulative-flow head.
d_model 24 (same as race42 for comparability). JS fork ships
reverse-mode autodiff; gradcheck vs finite differences.
Python twin (torch autograd, declared) runs LOCO at scale;
identical architecture/loss/data/bars.

## Fork tests (must report pass/fail as-is)
T1 gradcheck analytic/autodiff vs finite-diff, all param blocks
T2 determinism same seed identical loss; checkpoint resume identical
T3 positional ablation shuffle x / y / t each hurts (synthetic
   position-dependent task, held-out)
T4 mask: future t cannot influence past; spatial permutation
   within t equivariant (no raster causality)
T5 upstream tests still pass in fork; upstream pristine diff

## Arms / bars (mean LOCO, same family race41/42)
main, shuffled_time, oracle_cum, copy.
B1 main MAE < copy (22.13 ref)
B2 spacing ratio in [0.3,1.5]
B3 spacing corr > 0.3
B4 main MAE < shuffled_time
B5 fork tests T1-T5 pass
B6 main MAE < race42 26.54 (fork improvement)
Step3 pass = B1+B2+B3. Else FAIL kept, no rescue, likeness
UNKNOWN. Kill criterion: shuffled >= main pattern => stop
architecture tweaks, data/target bottleneck.

## Amendment (pre-scoring, compute only)
Python twin batch 8 x grad-accum 4 = effective bs32 (full
675-token attention memory). No fold scored before amendment.
Amendment 2 (pre-scoring, compute): Python twin uses 5x5 spatial
window attention (keys dx,dy in -2..2, t2<=t; <=75 keys/query)
instead of full 675-key attention (measured ~66min/arm full on
shared CPU). JS fork keeps full attention at small scale.
Architecture otherwise identical. No fold scored before this.
Amendment 3 (pre-scoring, compute, replaces amendment 2):
Python twin axial attention per block: spatial SDPA within each
t (225 cells, bidirectional) + temporal SDPA per cell (3 t,
causal), relative bias on spatial scores. Window-gather measured
too slow on shared CPU. JS fork full attention small scale.
No fold scored before this amendment.
Amendment 4 (pre-scoring, compute): first twin run killed after
~12min with zero arms/folds scored (shared CPU). Twin epochs
3+2 (was 6+3) and spatial attention in layer 2 only (layer 1
temporal+FFN). Undertraining bound worsens, declared. Bars
unchanged. No fold scored before this amendment.

# Race44 protocol — forever-2D law, with vs without modified fork
Owner law (2026-12-17): "even if it doesn't works then forever
2D i will put becouse i think every videos are 2D that why eye
logic is build around 2D screen watching in straight we will
test as with or without modified fork".
Written BEFORE any race44 scoring. No tuning after scoring;
failures kept. Identity/anatomy observers only (step1+2), never
in loop. No external intelligence in loop. Warp seed own pixels.

## Forever-2D representation (the law, operationalised)
Every video is a 2D screen. Eye logic watches the screen
straight. Therefore representation axes = x, y ONLY:
- One token per screen cell (15x15 = 225), no t-axis tokens,
  no t positional embedding, no phase/identity/channel
  dimension, no dimension identification beyond 2.
- Successive panels enter only as 2D fields on the same screen
  grid (retinal persistence): cumulative flow field (2ch),
  latest smoothed delta field (2ch), seed panel RGB (3ch),
  screen x,y (2ch) = 9 channels per cell. Channels are screen
  quantities, not extra axes.
- Target: cumulative K4 flow increment field (2D vector per
  cell), clip +-24, /8 scale (same target/loss family race42:
  anti-shrink spacing lam .05, foreground weighting,
  rollout-aware phase B). Epochs 4+2 both arms (compute,
  undertraining bound declared, equal for ablation fairness).
  bs32, Adam lr3e-3, d24, seed 42.
- LOCO: held loop excluded from training; seed panels 0-2,
  generate 3-62 (60 panels), warp seed panel own pixels.

## Arms (identical data/target/loss/epochs; only engine differs)
A with_fork: modified-fork architecture (race43) restricted to
  2D: 2 blocks x 4 heads, pre-LN, FFN, learned x/y positional
  embeddings, learnable relative (dx,dy) bias, spatial
  bidirectional attention, continuous head.
B without_fork: race42 single-layer attention (full Q/K/V,
  fixed locality bias, residual+LN+head, no FFN/heads/pos-emb).
C shuffled_screen: arm A trained with screen cells permuted
  (fixed permutation; positional embeddings stay with sequence
  position, so screen layout is destroyed). Falsifier: if 2D
  layout is used, C must be worse than A.
D oracle_cum (true cumulative flow warp), E copy seed.
Param counts reported; arms not param-matched (architecture
ablation as-is, declared).

## Bars (mean LOCO)
B1 with_fork MAE < copy (22.13 ref)
B2 with_fork spacing ratio in [0.3,1.5]
B3 with_fork spacing corr > 0.3
B4 with_fork MAE < without_fork MAE (fork helps under 2D law)
B5 with_fork MAE < shuffled_screen MAE (2D layout actually used)
B6 without_fork MAE < copy (2D alone, no fork, beats copy)
Step3 pass = (B1+B2+B3) for with_fork OR (B6 + ratio/corr bars
for without_fork). Else FAIL kept, no rescue. Fork verdict =
B4+B5. Likeness UNKNOWN owner eyes. Video: actual | with_fork
| without_fork | copy, idle LOCO, 60f/24fps.

## Amendment (pre-scoring, compute only)
First run killed by service restart after 8/15 trainings, zero
folds scored. Per-arm checkpoints saved to examples/race44/ckpt_*
and resumed if present. Architecture/data/bars unchanged.

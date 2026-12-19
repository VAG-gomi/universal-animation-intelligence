# Race46 protocol — snapshot-trace (TinyTunes methods)
Owner order (2026-12-18): model may be reading in 1D space
with no time; light-novel motions were very fast; call frames
snapshots so many shots trace everything; introduce TinyTunes
work and methods. Owner tapped "Build snapshot-trace race46".
Written BEFORE any race46 scoring. No tuning after scoring;
failures kept. Forever-2D law kept: every snapshot is a 2D
screen (15x15 cells, x/y only); time enters as snapshot ORDER
(many shots), never as a squeezed axis token. Identity/anatomy
observers only, never in loop. No external intelligence in
loop. Warp seed own pixels. LOCO: held loop excluded from
training; seed panels 0-2, generate panels 3-62.

## Diagnosis being tested
Race44/45 input = ONE screen (cum + smoothed delta), output =
K=4 chunk increment, panels inside chunk linearly interpolated.
Time/spacing inside the chunk is collapsed; fast motion is
averaged (smoothing + chunk + MSE). Race46: dense snapshots,
one prediction per panel, raw (unsmoothed) displacement trace
dl[t] = F[t]-F[t-1] between consecutive snapshots.

## TinyTunes methods introduced (method transfer, declared)
From tinytunes-symbolic/DISPLACEMENT-DESIGN.md laws, applied
to UAI's own snapshot outputs (not copying TinyTunes code):
- Snapshots -> displacement: what moved between shots is the
  trace (mouse/desk -> picture frames -> displacement).
- Ministries: each channel declares jurisdiction (below).
- Missing = UNKNOWN, never zero: snapshot 0 / padded history
  carries valid-mask 0; appearance-change ministry is absent
  (declared UNKNOWN, not fabricated).
- Story layer: per-snapshot global story vector (spacing,
  hold/hit fractions, bed, coherence) broadcast as channels.
- Reconstruction gate (NPC consistency): auxiliary head must
  predict next snapshot's story from the trace; gate error
  reported at generation. Story must survive reconstruction.
- Surface/bed reported, not subtracted by invention: bed
  (median displacement) is a channel; bed_dev is additional,
  raw dl is never replaced.

## Representation
Window = last S=8 snapshots before target panel t.
Snapshot s = displacement INTO panel s on 225 cells.
Arm B channels per cell (27): dl/2 (2), accel/2 (2), cum/8 (2),
seed rgb (3), pos (2), speed/2 (1), holding exp(-|dl|/0.5) (1),
hitting |accel|/(|accel|+1) (1), peakiness speed/(neighbour
mean speed+0.25) clipped /4 (1), bed median dl/2 broadcast (2),
bed_dev (dl-bed)/2 (2), story broadcast (6: mean speed/2,
p90 speed/4, hold frac, hit frac accel>1, bed mag/2, direction
coherence), age positional (1), valid mask (1).
Arm C raw snapshots (11): dl/2, cum/8, seed rgb, pos, age,
valid. Same dense snapshots, no ministries/story channels.
Arm D shuffled_time: arm B channels, snapshot contents in
window permuted by fixed permutation (seed 46); age/valid stay
positional. Falsifier: snapshot order/time used.
Target: dl[t] clipped +-8, scaled /2. One panel per step;
generation rolls 60 steps feeding own snapshots (ministries
recomputed from generated trace; seed rgb static).

## Model / loss (identical across arms except input channels)
Per-cell temporal encoder: Conv1d(C,24,k3,pad1) GELU
Conv1d(24,24,k3,pad1) over snapshot order, last+mean pool ->
cell token; + learned x/y pos-emb; race44 fork spatial blocks
(2 x 4 heads, pre-LN, FFN, learnable relative dx/dy bias,
d24); head Linear(24,2) dl; story head Linear(24,6) on
mean-pooled tokens.
Loss: fg-weighted MSE on dl (w=1+4v/(v+0.25), v=|dl| px),
anti-shrink spacing lam=0.05, story-gate MSE weight 0.1.
Epochs 4 teacher + 2 rollout-aware (race44/45 budget), bs32,
Adam lr3e-3, seed 42. Teacher samples t=3..62, anchors
0/15/30/45, training loops only. Rollout phase: model rolls
from seed snapshots on training anchors, samples collected
with true dl[t] targets, trained with teacher data.
Checkpoints per fold/arm for resume (compute only).

## Arms / references
A references reused, not retrained (declared): race44
with_fork MAE 25.93, race45 WTA best_of_k 24.46, copy 22.13,
oracle 19.24.
B snapshot_trace (ministries+story+gate).
C snapshot_raw (dense snapshots only).
D snapshot_shuffled_time (falsifier).

## Bars (mean LOCO, arm B unless named)
B1 B MAE < copy 22.13
B2 B spacing ratio in [0.5,1.5]
B3 B spacing corr > 0.3
B4 B MAE < race45 WTA best 24.46
B5 B MAE < C MAE (ministries/story help)
B6 B MAE < D MAE (snapshot order/time used)
B7 C MAE < race44 control 25.93 (dense snapshots alone help)
Step3 pass = B1+B2+B3. Kill criterion: if B and C both
>= race44 control, dense snapshots are not the unlock and
acting data (owner Q1-Q4) remains the bottleneck; if B7
passes but B1 fails, snapshots help but do not solve unseen.
Gate story error reported per arm/fold, never substituted
for MAE. Likeness UNKNOWN owner eyes.
Video: actual | B idle | C idle | copy, 60f/24fps + mid.png.

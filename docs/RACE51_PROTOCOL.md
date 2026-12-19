# Race51 protocol — pre-registered before scoring
Owner observations (2026-12-19): fear mechanism exists but body
parts do not respond correctly; no acting time mechanism, think
modern camera clock (hold/snap/spacing); neuron components must
be attached to tools (no jiggle bypass); freeze rewarded by
average loss, direction+magnitude loss must punish freezing.
Question: does fear-to-body mapping + camera-clock gate +
direction/magnitude loss, neuron-attached to warp, beat controls
on UNSEEN loop (LOCO)? Replication of seen loops is NOT this exam
and must not be claimed as unseen acting.

Data: existing 5 avatar loops only. No downloads, no capture,
no external intelligence in loop. Rig: race47 K=12 screen parts
(anatomy UNKNOWN, centroids training-only), states (63,48),
anchors 0/15/30/45, seed snapshots anchor..anchor+2 only at
generation; generate t=3..62 (60 panels). Warp seed own pixels
only (backward bilinear warp of seed panel by predicted rig flow;
code never paints her).

Model (all arms same architecture/params/epochs/seed):
GRU sequence model. Per step input: previous rig delta (48,
standardised training-only), fear vector (4), clock features (3:
sin/cos progress, prev gate). Output: next rig delta (48) via
per-part head, and camera-clock gate g in (0,2) via sigmoid*2
multiplying the delta (hold g~0, snap g>1). Fear vector computed
ONLY from seed motion (states t=0..2) at generation, and from
each training segment's own seed motion in training: inward
contraction (mean part velocity toward body centroid), downward
drift, spacing shrink, speed. Fear-to-body mapping: fear vector
enters GRU and a per-part FiLM scale/shift on the output head,
so fear modulates each part differently (learned, training-only).
Clock supervision: gate target = clip(actual step spacing /
training median spacing, 0, 2), auxiliary loss.
Training: teacher forcing on training segments (16 seqs/fold),
Adam, fixed epochs declared in code before scoring, no tuning
after scoring. Generation: autoregressive from seed delta.

Arms:
- main: fear+clock, direction+magnitude loss
  L = MSE + 1.0*(1-cos(pred,true) per part pivot) +
      0.5*|log(|pred|+eps)-log(|true|+eps)| + 0.1*gate MSE.
- mse_control: fear/clock inputs zeroed, plain MSE loss
  (freeze-rewarded control).
- shuffled_pure: identical to main, but fear vector and clock
  gate targets permuted across training segments and fear vector
  permuted at generation across anchors (pure shuffled control:
  same marginals, broken correspondence). No other change.
- copy: seed held. oracle_rig: true rig states (ceiling).

Metrics mean LOCO over 5 folds x 4 anchors: warp MAE vs actual
panels; spacing ratio (pred/actual mean step spacing) and corr;
direction cosine of per-part pivot step vectors vs actual;
gate-spacing correlation (predicted gate vs actual spacing);
hold/snap separation (mean gate on actual bottom-quartile
spacing steps vs top-quartile).

Bars (all pre-registered):
B1 main warp MAE < copy
B2 main warp MAE < mse_control
B3 main warp MAE < shuffled_pure
B4 main spacing ratio in [0.5,1.5]
B5 main spacing corr > 0.3
B6 main direction cosine > 0 and > shuffled_pure
B7 main gate-spacing corr > 0.2 and > shuffled_pure
B8 hold/snap separation: top-quartile gate > bottom-quartile gate
PASS = B1..B8 all. Any fail: FAIL kept, no rescue/rescore.
Kill criterion: if B3 or B6 fails, fear/clock correspondence is
not established from 4 training loops; do not claim mechanism.
Likeness UNKNOWN, owner eye final. Step3 unseen FAIL stands
unless B1..B8 all pass, and even then only this bounded exam.

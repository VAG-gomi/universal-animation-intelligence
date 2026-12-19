# Race47 protocol — rig + phase observability (domain step 1)

Owner direction (2026-12-18): after race46, do the domain
sequence; step 1 = rig + phase/spacing state fitted from
snapshots, observability report BEFORE any generation claim
(DOMAIN_APPROACHES_EXPANDING_UNDERSTANDING.md sequence item 2).
Written BEFORE any race47 scoring. No tuning after scoring;
failures kept. Forever-2D: state lives on the 2D screen
(15x15 cells, x/y only). Code never paints her: reconstruction
warps seed own pixels only. Identity/anatomy observers only,
never a gate in loop. No external intelligence in loop: parts
are unsupervised screen clusters, NOT named anatomy — anatomical
naming would be invented and is declared UNKNOWN. This is an
observability exam, not unseen-acting generation: rig state at
panel t is FITTED from that panel's snapshot flow (oracle-state
reconstruction, declared). Passing earns only: rig+phase state
is recoverable/compressive/predictive enough to try DMP goal
conditioning next. It does not rescue step3 FAIL races31-46.

## Rig state definition
Cells: 225 screen cells, centres ((j+0.5)*32,(i+0.5)*32) px.
Foreground cell: seed-panel (anchor+2) cell mean colour norm
> 40 (dark background excluded; threshold fixed here).
Part assignment (LOCO): k-means K=12, deterministic seed 47,
100 iterations, fitted on TRAINING loops only over foreground
cells, features = [x/480*2, y/480*2, rgb/255] of seed cells
(anchors 0/15/30/45 pooled). Held loop cells assigned to
nearest centroid in same feature space (held motion never used
for assignment). Parts with <3 held foreground cells: state
UNKNOWN, flow = global transform (declared, counted).
Per snapshot t=3..62, per part: similarity transform
(translation of pivot + rotation angle + uniform log-scale,
4 numbers/part, 48 total vs 450 cell-flow numbers) fitted by
Procrustes from cell centres to centres + (F[t]-F[2]), F =
race40 cumulative flow cache (declared reuse). Rig flow field
= part transform applied per foreground cell; background = 0.
Controls: global similarity K=1 (same fitting); shuffled-part
assignment (fixed permutation seed 47 of held foreground cell
labels, sizes preserved); copy (zero flow); oracle (raw
cumulative flow F[t]-F[2] warp, ceiling).

## Phase state definition
Spacing s[t] = mean |dl[t]| over held foreground cells,
dl = F[t]-F[t-1]. Phase phi[t] = atan2(z', z) where
z = log(s[t]+0.05) centred by TRAINING-loop mean/std of
log-spacing, z' = z[t]-z[t-1] scaled by training std of z
differences. Phase is a screen-time timing state (hold/hit
cycle position), not a t-token and not loop identity.
Prediction test (LOCO): next rig-state delta (48-dim, t->t+1)
predicted by (a) phase-bin mean: 8 phase bins, bin means of
rig deltas from training loops/anchors; (b) persistence:
last rig delta; (c) shuffled-phase: bin means with bin labels
permuted (seed 47). Scored RMSE over held t=4..61, anchors
pooled. No held future used: phi[t] uses s up to t only;
training statistics exclude held loop.

## Metrics (mean over 5 LOCO folds, anchors pooled per fold)
- flow_resid_rmse_px: rig / global / shuffled vs actual
  cumulative displacement, foreground cells, t=3..62.
- warp_mae: rig-flow warp of seed panel vs actual panels
  anchor+3..anchor+62; copy and oracle warp same panels.
- phase_pred_rmse: phase-bin / persistence / shuffled-phase.
- joint_violations: fraction part-snapshots with |angle|>30deg
  or scale outside [0.7,1.4] (observer report).
- unknown_parts: mean parts per fold declared UNKNOWN.
- spacing corr of rig-warp video vs actual (idle fold video).

## Bars (mean LOCO)
B1 rig flow resid < 0.7 * global resid (parts compress motion)
B2 rig flow resid < shuffled-part resid (assignment is real)
B3 rig warp MAE < copy MAE (state reconstructs her, own pixels)
B4 rig warp MAE < 1.25 * oracle warp MAE (near flow ceiling)
B5 phase-bin pred RMSE < persistence RMSE (phase predicts)
B6 phase-bin pred RMSE < shuffled-phase RMSE (phase is real)
B7 joint violations < 0.05 (rig stays in sane limits)
Observability PASS = B1+B2+B3+B5+B6. Kill criterion: B1 or B2
fail => screen-cluster rig is not an observable state, do not
build DMP on it; B5/B6 fail => phase as defined is decoration,
redefine or drop before DMP. Likeness UNKNOWN owner eyes.
Video: idle actual | rig reconstruction | rig overlay
(parts/pivots/phase) | copy, 60f/24fps + mid.png. Overlay is
diagnostic drawing on dimmed seed, never claimed as her acting.

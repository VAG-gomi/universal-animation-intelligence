# Race48 protocol — DMP goal test in rig space (domain step 2)

Owner direction (2026-12-18): domain sequence after race46/47;
step 2 = Dynamic Movement Primitive goal conditioning in the
race47 rig state space. Written BEFORE any race48 scoring.
No tuning after scoring; failures kept. Forever-2D: state on
the 2D screen. Code never paints her: generation warps seed
own pixels only. Identity/anatomy observers only, never a
gate. No external intelligence in loop. Anatomy UNKNOWN
(screen-cluster parts, race47).

## Phase: dropped and redefined (race47 kill criterion)
Race47 phase (spacing atan2 timing state) FAILED B6:
shuffled phase equalled phase (0.8297 vs 0.8299). That phase
is DROPPED; it is not used anywhere in race48. The only
phase-like variable here is the DMP canonical progress
s(u) = exp(-3u), u = (t-2)/60 in [0,1]: a declared
progress-to-goal clock supplied by the goal specification,
NOT a learned timing state and NOT claimed as timing
knowledge. Timing/spacing grammar remains unproven and is a
later domain step.

## Exam definition (honest bound)
Exam A goal-conditioned prediction: given seed panels
anchor..anchor+2 AND the held loop's rig state at panel
anchor+62 as GOAL KEYFRAME (extra information races31-46
did not have, declared), generate panels anchor+3..anchor+62.
Passing does NOT rescue step3 free unseen acting and is not
claimed as such; it tests only whether goal structure in rig
space supplies the direction that regression hallucinated.
Exam B (owner-chosen unseen moment, no goal keyframe from a
recorded loop) is later and judged by owner eye.

## Rig state (race47, unchanged)
K=12 unsupervised screen parts, centroids k-means seed 47 on
TRAINING loops only (LOCO, anchors 0/15/30/45 pooled),
held cells assigned by seed-panel features only. Per part
similarity state (pivot dx, dy, angle, log-scale), 48-dim,
fitted by Procrustes from race40 cumulative flow cache
(declared reuse). Parts <3 fg cells: global transform state
(race47 rule). Goal/y0/true states use this fitted state;
goal keyframe is therefore oracle-fitted rig state, declared.

## DMP definition (fixed here)
Per dimension d of 48, in normalised time u:
  y'' = K (g - y) - D y' + (g - y0) f(s),  s = exp(-3u)
  K = 25, D = 10 (critically damped, 2 sqrt K).
  f(s) = sum_i w_i psi_i(s) s / sum_i psi_i(s),
  psi_i Gaussian, N=20 centres c_i = exp(-3 i/19),
  width h_i = 1/(2 (c_{i+1}-c_i)^2) (last repeats previous).
Forcing weights w (20 x 48) learned from TRAINING segments
only (4 loops x 4 anchors, t=2..62): target
  f* = (y'' - K(g-y) + D y') / (g-y0)
derivatives by finite differences in u (dt=1/60), weighted
ridge regression, sample weight (g-y0)^2 per segment-dim
(small-displacement dims cannot blow up), lambda = 0.1.
Generation: semi-implicit Euler dt=1/60, y(0)=held state at
t=2, y'(0) = (state[t=2]-state[t=1]) * 60 (seed snapshots
only), g = goal keyframe state at t=62. Output t=3..62.
State -> flow: per part similarity applied to its fg cells
(pivot centroid + displacement, rotation, scale); background
flow 0; warp seed panel (anchor+2) own pixels (race47
fast_warp).

## Arms (identical rig/goal protocol, LOCO)
- dmp_goal: true goal keyframe, learned forcing.
- dmp_shuffled_goal: goal = first training loop's (LOOPS
  order) rig state at same anchor t=62, learned forcing.
  Direction falsifier: wrong goal must hurt.
- dmp_no_forcing: true goal, f = 0 (pure spring attractor).
  Forcing ablation: learned shape must earn its place.
- linear_goal: straight interpolation y0 -> g in rig space.
  Strong goal-only baseline, no dynamics, no learning.
- copy: zero flow. oracle_rig: race47 fitted-state warp
  (ceiling, oracle state every panel, declared).

## Metrics (mean over 5 LOCO folds, anchors pooled)
- warp_mae per arm vs actual panels anchor+3..anchor+62
  (same panel set as race47: copy there was 23.2084,
  oracle rig 20.1572; NOT race44 copy 22.13 panel set).
- rig_state_rmse per arm vs true fitted rig state t=3..62.
- spacing ratio/corr: generated flow spacing (mean fg
  |flow[t]-flow[t-1]|, t=4..62) vs actual spacing; ratio of
  means, Pearson corr pooled per fold.
- joint_violations: fraction part-snapshots dmp_goal with
  |angle|>30deg or scale outside [0.7,1.4] (observer).
- goal_error: |y(62)-g| mean abs, dmp_goal (reaches goal?).

## Bars (mean LOCO)
B1 dmp_goal warp MAE < copy MAE (goal+dynamics beats still)
B2 dmp_goal warp MAE < dmp_shuffled_goal MAE (goal direction
   is real, not decoration)
B3 dmp_goal warp MAE < dmp_no_forcing MAE (learned forcing
   shape earns its place)
B4 dmp_goal warp MAE < linear_goal MAE (dynamics+forcing
   beats straight goal interpolation)
B5 dmp_goal spacing ratio in [0.5, 1.5] (movement amount)
B6 joint violations < 0.05 (rig stays in sane limits)
DMP PASS (goal-conditioned Exam A only) = B1+B2+B3+B5+B6.
Kill criterion: B1 or B2 fail => goal conditioning in rig
space does not supply usable direction; do not build MPC/
grammar on this DMP, move domain / acting data Q1-Q4.
B3/B4 fail alone => forcing/dynamics decoration, spring or
linear goal is the honest mechanism. Step3 free unseen
acting FAIL stands regardless; likeness UNKNOWN owner eyes.
Video: idle anchor0 actual | dmp_goal | dmp_shuffled_goal |
copy, 60f/24fps + mid.png.

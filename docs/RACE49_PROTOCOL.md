# Race49 protocol — biomechanics + Laban + spacing grammar
# on goal rig (domain step 3)

Owner direction (2026-12-18): domain approaches after work
runs end; next = biomechanics observer + Laban/intention
labels + spacing-grammar progress variable, on the race47
rig + race48 goal mechanism. Written BEFORE any race49
scoring. No tuning after scoring; failures kept. Forever-2D:
state on the 2D screen. Code never paints her: generation
warps seed own pixels only. Identity/anatomy/biomechanics
observers only, never a gate, never shrink/freeze motion.
No external intelligence in loop. Anatomy UNKNOWN
(screen-cluster parts, race47). Race47 phase stays DROPPED;
spacing grammar here is a retrieved progress curve, not
that phase. Race48 finding carried in: goal direction is
real (true goal 22.8077 < copy 23.2084 < shuffled goal
24.3077), DMP forcing is decoration, linear_goal (22.1973)
is the honest mechanism, spacing ratio 0.2791 / corr 0.0091
is the open wound: arrival without acting timing.

## Exam definition (honest bound)
Exam A goal-conditioned prediction, identical panel set to
race47/48 (anchors 0/15/30/45 pooled, LOCO): given seed
panels anchor..anchor+2 AND held rig state at anchor+62 as
GOAL KEYFRAME (declared extra information), generate panels
anchor+3..anchor+62. Passing does NOT rescue step3 free
unseen acting (races31-48 FAIL stands regardless) and is
not claimed as such. It tests only whether acting TIMING
(spacing grammar: anticipation/hold/hit shape) can be
retrieved by intention similarity instead of averaged or
linearised, given goal direction as structure. Exam B
(owner-chosen unseen moment, no recorded goal) is later,
judged by owner eye. Likeness UNKNOWN owner eyes.

## Rig + goal mechanism (race47/48, unchanged)
K=12 unsupervised screen parts, centroids k-means seed 47
on TRAINING loops only (LOCO), held cells assigned by
seed-panel features only. Per part similarity state (pivot
dx, dy, angle, log-scale), 48-dim, Procrustes from race40
cumulative flow cache (declared reuse). Base trajectory =
straight rig interpolation y0 -> g (race48 linear_goal,
honest mechanism). Only the PROGRESS variable u(t) in
[0,1], t=2..62, differs between arms:
  y(t) = y0 + u(t) * (g - y0),  u(2)=0, u(62)=1, monotone.

## Spacing grammar progress (fixed here)
Each TRAINING segment (4 loops x 4 anchors) contributes a
progress curve: cumulative rig-state movement fraction
  u_seg(t) = sum_{s<=t} mean_d |y_d(s)-y_d(s-1)|
             / sum_all mean_d |y_d(s)-y_d(s-1)|,  t=2..62
(61 points, monotone by construction; holds = flat parts,
hits = steep parts, anticipation = early counter-shape in
movement amount). This is the segment's spacing grammar,
kept whole — never averaged in the main arm.

## Laban intention features (fixed here, seed+goal only)
For every segment (training and held alike) features are
computed ONLY from seed snapshots t=0..2 and goal
displacement g-y0, so held features use no held future:
- Weight proxy: mean |part pivot accel| seed (t0..2 second
  difference), log1p.
- Time proxy: seed speed / (goal displacement + eps):
  already-moving vs starting-from-still (sudden/sustained).
- Space proxy: directness = |mean part displacement| /
  mean |part displacement| (direct vs indirect/flexible).
- Flow proxy: seed jerk proxy = |accel change| unavailable
  at 3 snapshots, so bound/free proxied by seed speed
  variance across parts, log1p. Declared proxy, not Laban
  certification.
- Goal magnitude mean |g-y0| per dim group (pivot/angle/
  log-scale separately), log1p.
- COM goal displacement (dx, dy) of mean pivot, /100.
Features standardised by TRAINING segment mean/std only.
Main arm retrieves the single nearest training segment
(1-NN, Euclidean) and uses ITS progress curve whole.
Retrieval, not averaging: race45/48 lesson is that mean
shape = MSE averaging in a new space.

## Biomechanics observer (fixed here, observer only)
Computed on generated and actual rig trajectories, reported,
never used to gate/shrink/select:
- COM path length + COM peak speed (mean pivot trajectory).
- Momentum-change proxy: sum |COM accel| (unit mass).
- Jerk cost: mean |third difference| of rig state
  (min-jerk smoothness observer; linear progress is the
  smooth extreme, grammar must not explode it).
- Joint violations: |angle|>30deg or scale outside
  [0.7,1.4] fraction (race47/48 observer).
- Secondary-lag proxy: correlation lag between mean pivot
  speed and mean |angle| speed, lags -5..5 (hair/cloth-like
  follow-through observer; parts unnamed, anatomy UNKNOWN).

## Arms (identical rig/goal protocol, LOCO)
- grammar_goal: 1-NN Laban-retrieved progress curve.
- linear_goal: u(t) linear (race48 honest mechanism).
- mean_grammar: u(t) = mean of all 16 training progress
  curves (averaging control; retrieval must beat it).
- shuffled_grammar: progress curve of the training segment
  whose Laban feature vector is FARTHEST from held
  (anti-retrieval falsifier; wrong intention timing must
  hurt, deterministic, no seed choice).
- copy: zero flow. oracle_rig: fitted-state warp ceiling
  (oracle state every panel, declared).

## Metrics (mean over 5 LOCO folds, anchors pooled)
- warp_mae per arm vs actual panels anchor+3..anchor+62
  (race47/48 panel set: copy 23.2084, oracle rig 20.1572,
  linear_goal 22.1973 declared refs; NOT race44 panel set).
- rig_state_rmse per arm vs true fitted rig state t=3..62.
- spacing ratio/corr per arm: generated flow spacing
  (mean fg |flow[t]-flow[t-1]|) vs actual; ratio of means,
  Pearson corr pooled per fold. Race48 linear spacing was
  not separately reported; dmp_goal ratio 0.2791 corr
  0.0091 declared ref.
- biomech observer table per arm + actual (COM path, peak
  speed, momentum-change, jerk cost, violations, lag).
- retrieval NN distance vs farthest distance (intention
  match is real or decoration), retrieved segment ids.
- goal_error grammar_goal |y(62)-g| (must be ~0 by u(62)=1).

## Bars (mean LOCO)
B1 grammar_goal warp MAE < linear_goal MAE (spacing
   grammar timing beats straight progress)
B2 grammar_goal warp MAE < shuffled_grammar MAE (intention
   retrieval is real, wrong timing hurts)
B3 grammar_goal warp MAE < mean_grammar MAE (retrieval
   beats averaging; anti-MSE-averaging bar)
B4 grammar_goal warp MAE < copy MAE (beats stillness)
B5 grammar_goal spacing ratio in [0.5, 1.5]
B6 grammar_goal spacing corr > linear_goal spacing corr
   (timing shape closer to actual than straight progress)
B7 joint violations < 0.05 and goal_error < 1e-6
   (rig sane, goal reached; biomech observer bound)
GRAMMAR PASS (Exam A only) = B1+B2+B4+B5+B6+B7.
Kill criterion: B1 and B2 both fail => retrieved spacing
grammar is decoration at this data scale; do not build
MPC/grammar stack on it, next is motion-graph Exam B
baseline and/or acting data Q1-Q4 (unanswered, silence is
not yes). B3 fail alone => averaging is the honest timing
mechanism, retrieval unearned. B5/B6 fail alone => timing
shape still not acting spacing, report and bound.
Step3 free unseen acting FAIL stands regardless.
Video: idle anchor0 actual | grammar_goal | linear_goal |
copy, 60f/24fps + mid.png.

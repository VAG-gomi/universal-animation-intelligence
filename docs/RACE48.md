# Race48 — DMP goal test in rig space: goal real, forcing decoration

Domain sequence step 2 after race47 (rig PASS, phase FAIL).
Protocol RACE48_PROTOCOL.md pre-registered sha256 58228e4b
before scoring. Exam A goal-conditioned only: held loop's
rig state at anchor+62 given as goal keyframe (declared
extra information). Step3 free unseen acting FAIL races31-47
stands unchanged regardless. Likeness UNKNOWN owner eyes.

## Phase disposition
Race47 phase DROPPED (B6 FAIL, shuffled = phase). Only
phase-like variable: DMP canonical progress s=exp(-3u), a
declared progress-to-goal clock, not learned timing
knowledge. Timing/spacing grammar still unproven, later step.

## What was built
DMP per dimension of race47 48-dim rig state (K=12 screen
parts, anatomy UNKNOWN, centroids training-only LOCO):
y'' = 25(g-y) - 10y' + (g-y0) f(s), f = 20-Gaussian-basis
forcing learned by weighted ridge (lambda 0.1, weight
(g-y0)^2) from training segments only. Rollout semi-implicit
Euler, seed velocity from snapshots t=1..2. State -> part
similarity flow -> warp seed own pixels only. Arms:
dmp_goal / dmp_shuffled_goal (wrong-loop goal falsifier) /
dmp_no_forcing (spring only) / linear_goal (straight rig
interpolation) / copy / oracle_rig (race47 ceiling).
Test test_race48 1 OK. Video idle actual | dmp_goal |
dmp_shuffled_goal | copy 60f/24fps verified (1920x480).
Runtime 64.3s.

## Results (mean LOCO, anchors 0/15/30/45 pooled)
Warp MAE (race47 panel set; copy 23.2084, oracle 20.1572):
- dmp_goal 22.8077, dmp_shuffled_goal 24.3077,
  dmp_no_forcing 22.3642, linear_goal 22.1973,
  copy 23.2084, oracle_rig 20.1748.
Rig-state RMSE: dmp_goal 3.7654, shuffled 4.6970,
no_forcing 3.4768, linear 2.5869.
Spacing ratio dmp_goal 0.2791, spacing corr 0.0091.
Joint violations 0.0. Goal error mean abs 0.2448.
Bars: B1 PASS (beats copy), B2 PASS (beats shuffled goal
by 1.50 MAE), B3 FAIL (forcing hurts vs spring),
B4 FAIL (linear goal beats DMP), B5 FAIL (spacing 0.28),
B6 PASS. DMP Exam A PASS = FALSE.

## Honest reading (no rescue)
Goal structure DOES supply direction: true goal beats copy
and wrong goal is much worse — first mechanism in the
programme where a shuffled-direction control cleanly loses
by a wide margin, because direction is given as structure
instead of hallucinated from 4 loops. But DMP dynamics as
configured are decoration: learned forcing (averaged over
training segments — MSE averaging again, now in shape space)
hurts vs plain spring, and straight linear interpolation in
rig space beats both. Spacing ratio 0.28 / corr 0.01: the
spring settles toward goal early then sits still — arrival
without acting timing, freeze in a new form. Kill criterion
(B1/B2) NOT triggered, so goal-in-rig-space earns the next
domain step; per protocol B3/B4 reading, linear goal is the
honest current mechanism and forcing must be re-earned
(e.g. per-primitive forcing with intention labels, or
timing/spacing grammar driving progress u(t) instead of
fixed clock) before MPC/grammar builds on DMP. This is
goal-given prediction, not free unseen acting: without a
goal keyframe the direction problem returns untouched.
Next per domain sequence: biomechanics observer + Laban/
intention labels on rig trajectories, and/or spacing-grammar
progress variable; acting data Q1-Q4 still unanswered,
silence is not yes.
Files: src/uai/race48/run.py, tests/test_race48.py,
examples/race48/{results.json,run.log,mid.png,
actual_vs_dmp_goal_vs_shuffled_goal_vs_copy_idle.mp4}.

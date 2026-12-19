# Race49 — biomechanics + Laban + spacing grammar on goal
# rig: timing retrieval real but tiny, spacing FAIL kept

Domain sequence step 3 after race47 (rig PASS, phase FAIL)
and race48 (goal direction real, DMP forcing decoration,
linear_goal honest mechanism, spacing ratio 0.2791).
Protocol RACE49_PROTOCOL.md pre-registered sha256 76c9c5cf
before scoring. Exam A goal-conditioned only: held rig
state at anchor+62 given as goal keyframe (declared extra
information). Step3 free unseen acting FAIL races31-48
stands unchanged regardless. Likeness UNKNOWN owner eyes.

## What was built
Base trajectory = race48 linear_goal straight rig
interpolation y0 -> g (K=12 screen parts, anatomy UNKNOWN,
centroids training-only LOCO); only progress u(t) differs.
Spacing grammar: each training segment's cumulative
rig-movement fraction curve (holds flat, hits steep), kept
whole. Laban intention features from seed snapshots t=0..2
+ goal displacement only (Weight/Time/Space/Flow proxies +
goal magnitudes + COM displacement, declared proxies, not
Laban certification), standardised on training segments;
main arm retrieves single nearest training segment (1-NN)
and uses its progress curve whole — retrieval, not
averaging. Biomechanics observer only (COM path/peak
speed, momentum-change, jerk cost, joint violations,
secondary-lag proxy), never gate/shrink/select. Arms:
grammar_goal / linear_goal / mean_grammar (averaged curve
control) / shuffled_grammar (farthest-intention curve
falsifier) / copy / oracle_rig. Warp seed own pixels only.
Test test_race49 1 OK (incl. seed+goal-only feature check:
changing held middle panels does not change features).
Video idle actual | grammar_goal | linear_goal | copy
60f/24fps verified (1920x480). Runtime 71.7s; deterministic
rerun after NaN-reporting fix reproduced identical scores.

## Results (mean LOCO, anchors 0/15/30/45 pooled)
Warp MAE (race47/48 panel set; copy 23.2084, oracle rig
20.1748):
- grammar_goal 22.1237, linear_goal 22.1973,
  mean_grammar 22.2174, shuffled_grammar 22.2260.
Rig-state RMSE: grammar 2.5718, linear 2.5869,
mean 2.5924, shuffled 2.5975.
Spacing ratio: grammar 0.0807 (identical all progress
arms), oracle 0.8614. Spacing corr: grammar 0.0457,
linear 0.1425, mean -0.1034, shuffled -0.0755.
Retrieval NN distance 2.9043 vs farthest 7.8210.
Goal error 0.0, joint violations 0.0.
Bars: B1 PASS, B2 PASS, B3 PASS, B4 PASS, B5 FAIL,
B6 FAIL, B7 PASS. GRAMMAR Exam A PASS = FALSE.
Kill criterion (B1+B2 fail) NOT triggered.

## Biomechanics observer reading (the real finding)
Actual COM path 37.8246, peak speed 2.6284, momentum-
change 46.4549, jerk cost 0.8628. Grammar generated: COM
path 4.2308, peak 0.1830, momentum-change 1.3889, jerk
0.0183 (linear: path 4.2308, jerk 0). Secondary lag 0 both
(corr actual 0.7137; grammar 1.0 by construction, single
progress clock drives all parts together — declared).
Acting in these loops is excursion-and-return: the body
travels ~9x farther than the seed->goal straight distance,
because goal endpoint sits near seed. No progress curve
u(t) on a straight rig path can create that movement
amount — spacing ratio is mathematically pinned near
total-displacement/actual-path for every progress arm
(all 0.0807), so B5 was unreachable by timing alone.
Protocol flaw owned: B5 as written tests path excursion,
not grammar; it is kept FAIL, not redefined after scoring.

## Honest reading (no rescue)
Intention-retrieved timing is real but tiny: grammar beats
linear by 0.0736 MAE, mean curve by 0.0937, farthest-
intention by 0.1023 — correct ordering on B1/B2/B3, so
retrieval > averaging > wrong intention, consistent with
race45/48 anti-averaging lesson. But margin is ~0.3% of
MAE, waking fold grammar loses to every arm (42.5285 vs
linear 42.4964 / shuffled 42.4512), and spacing corr is
worse than linear (B6 FAIL): retrieved shape does not
match held spacing rhythm better than straight progress.
Timing without excursion is not acting spacing. What the
biomechanics observer proves is the missing state: path
shape (excursion, return, secondary lag per part), not
progress shape. Next domain step per sequence: motion
graph over snapshots (Exam B baseline, synthesis = path
search over real excursions, zero hallucinated frames)
and/or per-part retrieved trajectories (whole rig path
retrieval by Laban intention, not just its progress
curve); acting data Q1-Q4 still unanswered, silence is
not yes. Do not build MPC on progress-only grammar.
Files: src/uai/race49/run.py, tests/test_race49.py,
examples/race49/{results.json,run.log,mid.png,
actual_vs_grammar_vs_linear_vs_copy_idle.mp4}.

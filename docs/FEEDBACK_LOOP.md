# Feedback reply loop — FAIL kept, transfer signal real

Owner order: generate movement sections, judge, correct, replicate
improved sections, iterate. Team: builder / verifier / reviewer
(separate contexts; handoffs in `docs/team_handoffs/`).
Protocol `docs/FEEDBACK_LOOP_PROTOCOL.md`, amended before scoring
(verifier cap 3, 20 shuffled draws, transfer arm, future-perturbation
test; quadratic band judge; overflow bugfix, results discarded/rerun).
Runtime 454.0s. Tests 4 OK.

**Judge = Muse proxy diagnostic, NOT owner eye.** True owner labels
sparse; judge trained GOOD=actual training sections (owner-approved
movement) vs BAD=owner-rejected failure modes (freeze, persistence,
shuffled/reversed time, 0.1x shrink, 2.5x overmove, jiggle).
Features from generated section + seed only; correction never sees
held future (future-perturbation bitwise PASS all folds).
Owner verdict UNJUDGED, likeness UNKNOWN, step3 unseen FAIL stands.
All loops burned; LOCO = validation. No downloads, Q1-Q4 unanswered.

## Results (mean 5 validation folds)
| Arm | warp MAE | spacing ratio | spacing corr | direction cos | delta MAE |
|---|---|---|---|---|---|
| initial | 24.490 | 0.126 | 0.050 | 0.0010 | 0.649 |
| feedback (3 iter) | 30.896 | 1.351 | 0.025 | 0.0023 | 0.908 |
| shuffled-judge feedback | 28.821 | 1.504 | 0.067 | 0.0055 | 0.999 |
| transfer theta (no held feedback) | 26.431 | 0.625 | 0.077 | 0.0077 | 0.724 |
| copy_true_freeze | 23.208 | 0.000 | 0.000 | 0.0000 | 0.643 |

Judge held AUROC 0.780 vs shuffled-judge p95 0.772.
Iteration judge scores: -0.224 -> 0.051 -> -0.052 -> -0.070.
Iteration spacing ratios: 0.126 -> 2.816 -> 4.233 -> 1.351.

## Bars
B1 judge AUROC>=0.80 FAIL (0.780, barely > shuffled p95 0.772)
B2 spacing in band + log-err down PASS (1.351, err 2.181->1.754)
B3 cos > initial and > shuffled FAIL (0.0023 > 0.0010 but < shuffled 0.0055)
B4 warp < initial and < copy FAIL (30.896 > 24.490 > 23.208)
B5 spacing corr up FAIL (0.050 -> 0.025)
B6 judge score up + > shuffled PASS (-0.224 -> -0.070 > shuffled -0.258)
B7 transfer spacing log-err down PASS (2.181 -> 1.421)
Overall pass=false. Kill pattern: spacing amount fixed/overshot,
direction/warp not — race51 brave-wrong-direction again.

## Diagnosis (OBSERVED -> INFERRED)
- Feedback loop is unstable per segment: gain correction overshoots
  (spacing 0.126 -> 2.82 -> 4.23 -> 1.35 mean; idle fold ends 3.99,
  warp 44.97). Judge score peaks at iteration 1 then declines —
  correction eta too large / knob mapping too coarse. Not retuned:
  burned loops, tuning after scoring forbidden.
- Transfer theta (averaged from training-loop feedback, applied with
  NO held feedback) beats direct feedback on every metric: spacing
  0.625 in band, corr 0.077, cos 0.0077, warp 26.431. Averaging =
  damping. INFERRED: judge sense carries a real general correction
  (mostly anti-freeze gain), but per-section feedback amplifies noise.
- Direction remains near chance in all arms (best cos 0.0077).
  Judge features contain no direction-vs-intention signal, so loop
  cannot create direction. Owner per-section judgments (direction
  right/wrong, fear amount, body part) are the missing label type;
  proxy judge cannot substitute.
- Shuffled judge also unfreezes (spacing 1.504) and beats feedback
  cos — much of the gain is generic anti-freeze, not judge sense.
  Judge discrimination margin over shuffled is thin (0.780 vs 0.772).

## Next honest step
Owner labels small capped set of sections (direction/timing/fear/
body-part), train judge on those; damped/averaged correction
(transfer-style) with smaller eta pre-registered on fresh material;
or acting data Q1-Q4. Do not tune eta on these burned loops and
claim improvement.

Files: `src/uai/feedback_loop/`, `tests/test_feedback_loop.py`,
`examples/feedback_loop/results.json`,
`examples/feedback_loop/actual_vs_initial_vs_feedback_vs_copy_idle.mp4`.

## Reviewer bounds (independent recomputation, PASS on honesty)
Summary/bars recompute exactly; pass=false correct. B2 mean spacing
1.351 masks fold ratios 3.99/0.197/0.106/0.583/1.881 (only waking in
band) — amount moved, not fixed. B6 circular (same proxy judge drives
and scores; Goodhart), score peaks iter1 then declines. Shuffled
control not pure null: correction is mostly distance-to-good-mean,
permuting weights preserves direction-to-good; shuffled arm is a
reweighted controller, so judge-weight sense not isolated. Inward
fear-body knob inert (0.0 all thetas). Allowed claim only: feedback/
transfer moved amount toward actual amount at warp cost; direction,
spacing corr, judge discrimination fail.

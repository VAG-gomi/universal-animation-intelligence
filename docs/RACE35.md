# Race35 identity narrative fix + no-ghost construction
Owner: "easy fix just need to fix the codes narratives for identity".
Protocol RACE35_PROTOCOL.md sha 24c278c5; v2 amendment sha 1f9cf8b7
(regression, test burned). Code: src/uai/race35/identity_gate.py
(narrative in docstring), construction.py (warp), run.py, run_v2.py.

## Narrative fixed in code
Identity = same girl LOCALLY (6x6 cells, pose, hands), not global
palette. Anatomy = pose/hand present, wrist moves when pixels
change, no block breaking; missing detection = finding, not
dropped component. Ghosting rejected with named reasons.
descriptor_v2/0.20 retired as gate (contrast only: rejects 0% of
synthetic ghost panels, dist mean 0.029-0.078).

## Calibration (idle genuine vs race34 broken, midpoint rule)
boundary16 thr 1.140 (genuine p95 1.097, broken p5 1.183, broken
median 1.623) and boundary8 separate; local_mean/local_max/
mae_vs_seed/changed_frac do NOT separate (genuine motion moves
them more) — excluded honestly, not forced. frozen_change does
not separate (fake pose wrist jitter in broken right panel).

## V1 test (held loops genuine vs synthetic additive ghost)
B1 FAIL genuine panel reject (milestone 36.7% natural boundary),
B2 FAIL ghost panel reject 0-6.7% (pixel ghost has no macroblock
boundary), B3 FAIL genuine waking hand 0.25 < 0.3 floor,
B4 PASS ghost sequences 4/4 rejected (pose rate ghost 0-0.25 vs
genuine 0.58-1.0), B5 PASS old gate contrast.
## V2 regression gate (burned test, labelled)
Reject sequence if pose rate <0.5 OR median boundary16 EXCESS
over seed > calibrated 0.021 (genuine p95 excess -0.022, broken
p5 +0.064) OR majority panels boundary-rejected. Hand = finding
only with pose collapse. Regression: genuine 4/4 + idle accepted,
synthetic ghost 4/4 rejected (pose/hand collapse named), race34
broken both rejected (excess +0.504/+0.510, panel frac 0.98+,
pose collapse on full), warp accepted. This is regression on
seen data, NOT held-out proof; fresh unseen ghost/genuine needed
to claim gate generally.

## Construction: warp, no additive ghost
Block-flow (cv2 template match, imported) from retrieved making
segment, smoothed, backward-warp idle seed's own pixels.
Boundary16 median warp 0.992 vs actual 1.079 vs additive 1.622
(B6 PASS), gate accepted (B7 PASS), pose 0.75/hand 1.0, wrist
range 0.20 (body moves). BUT MAE vs actual 25.20 vs copy 12.92,
spacing ratio 1.91 corr 0.13: wrong acting unseen, over-moving.
No-ghost is not correctness. Step3 FAIL stands, step4 not run.
Video actual|warp|additive idle 60f/24fps 1440x480 ffprobe
verified. Tests race34+35 7 OK. Owner verdict UNJUDGED,
likeness UNKNOWN.

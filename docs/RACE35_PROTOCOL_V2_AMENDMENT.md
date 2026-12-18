# Race35 v2 amendment — after v1 FAIL, regression only (test burned)
V1 result (results.json v1 run): B1 FAIL (genuine panel reject mean
>10%, milestone natural boundary16 p95 1.161 vs idle-calibrated
threshold 1.140), B2 FAIL (synthetic pixel-additive ghost has no
macroblock boundary, panel reject ~0-7%), B3 FAIL (genuine waking
hand detect 0.25 < fixed floor 0.3), B4 PASS (ghost sequences
4/4 rejected by pose/hand collapse), B5 PASS (old descriptor_v2
0.20 rejects 0% of ghost), B6/B7 PASS (warp boundary 0.992 <
additive 1.622, warp gate accepted), warp MAE 25.20 vs copy 12.92
(no-ghost != correct acting).
Lessons, stated before v2 scoring: (1) boundary must be EXCESS
over seed panel boundary (milestone seed itself 1.20), not absolute
idle threshold; (2) pixel ghosting is caught at SEQUENCE level by
pose anatomy collapse (genuine pose rate 0.58-1.0, ghost 0-0.25),
not per-panel; (3) hand detection alone overlaps genuine/ghost
(waking genuine 0.25, ghost up to 0.33) so hand is a finding, not
a hard floor, unless pose also collapses.
V2 gate (fixed here): sequence REJECT if pose_detect_rate < 0.5
OR median boundary16 excess over seed > calibrated threshold
(midpoint genuine-idle p95 excess vs broken-idle p5 excess, same
calibration data/rule as v1) OR panel boundary-reject fraction
> 0.5. Hand rate reported as finding in reasons only when pose
also collapses. Same test data reused = REGRESSION, not held-out
proof; bars B1'-B4' same targets on sequence verdicts + panel
fraction reported. Step3 still requires warp beats copy: it does
not, FAIL stands regardless of gate regression.

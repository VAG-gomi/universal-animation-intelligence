# Race35 protocol — identity narrative fix + no-ghost construction
Owner: "easy fix just need to fix the codes narratives for identity"
after race34 deep read (frozen seed + another video ghosting in broken
pixels; identity descriptor_v2 global, threshold 0.20, pose null,
anatomy absent, B4 PASS withdrawn).

## Narrative being fixed (code must state and enforce it)
Identity job = same Miss Shy Lady LOCALLY in every panel (face/hair/
cardigan/skirt cells, pose, hands), not same global palette.
Anatomy job = body present and moving as a body: pose/hand detected,
wrist/head actually displace when pixels change, no block breaking.
Ghosting = pixels change while pose stays frozen + macroblock
boundary breaking + another video's change superimposed. A panel/
sequence showing ghosting is REJECTED with named reasons, never
averaged away by global histograms. Missing pose/hand detection is
a finding (collapse = reject), not a dropped component.
Construction law: move her own pixels (warp by displacement field);
never add another video's delta on top of a frozen seed.

## Evaluator components (fixed before scoring)
Per panel vs seed panel: boundary16, boundary8, local 6x6 grid
descriptor distance (cell mean colour + edge density; mean and max
cell), MAE vs seed, frac pixels changed >10 vs seed.
Per sequence (sample every 5 panels, MediaPipe pose+hand imported,
params not claimed, accuracy UNKNOWN): pose detect rate, hand
detect rate, wrist displacement range (max pairwise, norm coords),
frozen_change = median late MAE-vs-seed / (wrist_range + 0.01).
Gate reject if any calibrated component exceeds threshold OR pose
detect rate < 0.5 OR hand detect rate < 0.3 (fixed floors).
Reasons named per rejection.

## Calibration (fixed rule, idle only)
Genuine calibration: actual idle panels 3..62.
Broken calibration: race34 mp4 middle (full) + right (no_trace)
gen panels 3..62 equivalent (60 panels).
Threshold per component = midpoint(genuine p95, broken p5) when
broken p5 > genuine p95 (separates); else component is reported
non-separating and excluded from gate (honest, not forced).
Sequence components calibrated same rule on the 3 sequences
(actual idle vs 2 broken); if rule cannot separate, fixed floors
above still apply and component reported.

## Test (held out from calibration)
- Genuine test: actual panels 3..62 of making/milestone/waking/
  working (sample every 2 for panel metrics; pose/hand every 5).
- Broken test: synthetic additive ghost per held loop = seed panel2
  + mean pixel delta of other 4 loops (panel t - panel2), t=3..62.
  Labelled synthetic ghost, same construction kind as race34.
- Bars: B1 genuine panel reject rate <= 10%; B2 broken panel reject
  rate >= 90%; B3 genuine sequences 4/4 accepted; B4 broken
  sequences 4/4 rejected; B5 old descriptor_v2 threshold 0.20
  shown non-rejecting on same broken test (contrast, expected).

## Construction no additive ghost (idle LOCO demo)
Warp construction: block-matching displacement field (16px blocks,
search +-24px) from retrieved drive segment seed panel to each
drive panel, smoothed; backward-warp idle seed panel by that field
(bilinear resample of her own pixels). No additive delta anywhere
(grep + unit test: output colours are resampled seed colours).
Compare vs race34 additive full (mp4 middle): MAE vs actual,
spacing ratio/corr, boundary16, gate verdict.
Bars: B6 warp boundary16 <= actual+0.05 and < additive;
B7 warp sequence not rejected for ghosting/boundary reasons
(pose/hand findings reported separately, may still reject);
B8 warp MAE reported honestly, no bar (acting unseen may be wrong;
no-ghost is not correctness). Step3 FAIL stands regardless unless
B1-B4 pass AND warp beats copy (not expected, not claimed).
Video actual|warp|additive idle 60f. Owner verdict UNJUDGED.

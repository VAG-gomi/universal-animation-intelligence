# Race34 deep read — owner correct: frozen seed + new video in broken pixels
Video actual|full(middle)|no_trace(right), idle LOCO, 60 panels.
Owner: identity/anatomy not identifying right video; frozen stays and a
new video appears in broken pixels. OBSERVED: exactly that, both gen panels.

## What is literally happening (construction)
gen panel = seed panel 2 pixels + delta_panel(drive delta) added.
delta_panel = 30x30 macroblocks (16px each), 15 low DCT freqs, IDCT.
It does not move/warp the body; it adds colour/area change on top of the
frozen seed pose. Middle drive = retrieved making_something segment
(start 59) cumulative delta. Right drive = mean cumulative delta of the
other 4 loops. So a different video's change literally appears as ghost
blocks over the frozen seed girl. Right-panel delta correlates with
waking delta 0.55, making/milestone 0.27 each.

## Frozen (measured)
- Hand wrist (MediaPipe, sampled every 5): actual y 0.405 -> 0.525
  (then hand lowers out of detection); middle y 0.406-0.416, right
  y 0.410-0.416 all 60 panels. Hand stays at chin; actual hand lowers.
- MAE vs seed panel: actual grows 3.3 -> 25.5 (first->last);
  middle 1.3 -> 10.3, right 1.7 -> 11.5, and that change is ghost
  overlay, not pose change. 53% of middle pixels stay within 2/255
  of seed.
- Spacing median: actual 2.02, middle 0.82, right 1.65 — right
  "moves" only because ghost blocks flicker/grow.

## Broken pixels (measured, mp4 panels)
| panel | MAE vs actual | %pix diff>10 | %pix diff>30 | boundary16 | boundary8 | laplacian |
|---|---:|---:|---:|---:|---:|---:|
| actual | 0 | 0 | 0 | 1.083 | 1.040 | 13.0 |
| full middle | 16.63 | 34.5 | 18.2 | 1.552 | 1.494 | 15.9 |
| no_trace right | 18.27 | 46.2 | 21.6 | 1.569 | 1.475 | 15.0 |
Boundary16 = gradient on 16px macroblock borders vs inside; actual
1.08, gen 1.55-1.57 = severe block breaking (race26 good replica was
1.074 vs actual 1.076). Ghost blocks visible on face, cardigan,
background from ~panel 15, growing to panel 59 (deep_read_contact.png).

## Identity descriptor per panel — why it missed
descriptor_v2 = masked palette histogram + spatial colour moments +
edge-orientation histogram + mask shape. Global histograms/moments:
local scrambling/ghosting barely moves them. pose_proportions = null
in race34 because no pose landmarks are ever passed.
- Dist to seed: actual mean/max 0.017/0.025; middle 0.020/0.033;
  right 0.026/0.047. Gate threshold 0.20 = 4-10x above broken-panel
  scores, so 0 interventions by construction.
- Dist to avatar reference: actual idle 0.137, middle 0.134, right
  0.131 — broken generated panels score BETTER than the real video.
  The descriptor cannot identify this failure; B4 "identity bounded
  PASS" was a non-test.
- Components vs seed (right): palette 0.059, edge-orient 0.026,
  mask-shape 0.015, colour-moments 0.006, pose null. Averaging 4
  weak global components dilutes the one that moves.

## Anatomy/hand — not connected in race34 at all
No hand, pose, anatomy, or boundary check exists in race34 code
(grep: only descriptor import). Race30 hand gate was synthetic-GT
landmarks only; MediaPipe hand detection was a separate race30 run,
never in the generation loop.
Measured now (MediaPipe imported, accuracy UNKNOWN, every 5th panel):
- Hand detected: actual 10/12, middle 7/12 (lost panels 25-45),
  right 12/12 but wrist frozen (above).
- Pose detected: actual 10/12, middle 2/12 (collapses after panel 5),
  right 12/12 but wrist jitter x 0.37-0.45 / y 0.42-0.53 vs actual
  smooth lowering y 0.46 -> 0.70. Ghost blocks create fake pose.

## Verdict
Owner eyes right, evaluator wrong. Identity job failed: descriptor
identifies palette/mask, not the girl/pose. Anatomy job absent.
Construction job wrong kind: additive macroblock delta on frozen seed
cannot animate pose; it superimposes another video. FAIL stands,
stronger than reported: B4 identity PASS is withdrawn as evidence.
Fix requirements before any new claim: (1) boundary/breaking gate
(<= actual+0.02 as race27/28), (2) pose/hand landmarks fed to
identity + anatomy gate in-loop with detection-collapse = fail,
(3) identity threshold calibrated vs broken-panel scores, not 0.20,
(4) construction that moves body/pose, not additive ghost delta.
Files: examples/race34/deep_read.json (per-panel identity),
deep_read_contact.png (panels 0/15/30/45/59).

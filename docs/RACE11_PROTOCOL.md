# Race-11 Protocol — EYE TOOL (pre-registered 2026-12-17)

Owner correction: software still 1D + jiggle physics. Animation =
animate motions; here, animate REALITY. UAI first as a TOOL — an eye
with a brain. Learning comes LATER, from watching ACTUAL animations,
never from training on our own tool's output that is merely close.

## Object
An analyzer that WATCHES actual animation and extracts its reality:
per-frame pose landmarks (MediaPipe where possible), optical-flow /
displacement field, timing & spacing chart, holds, arcs, secondary
(hair/skirt) motion lag, blush/expression change, camera/root motion,
key/breakdown detection, intention-beat segmentation. Output:
structured S_t timeline JSON + visual inspector (frame scrub, flow
vectors, spacing graph, key markers).

## Sources & provenance (law)
- ACTUAL: the 5 activated-avatar loops (idle, making_something,
  milestone_level_up, waking, working), 480x480, 120 frames, 24fps,
  owner-approved app animations. Label: `actual_animation`.
- SYNTHETIC control only: translating square with known displacement,
  label `synthetic_control`, used to verify the flow instrument.
- FORBIDDEN as input: race8/9/10 demo output or any own-generated
  animation. The eye must not learn from its own hand.
- Every output record carries `provenance`.

## Method (fixed before scoring)
Frames extracted with ffmpeg; analysis at 240x240.
Foreground mask: distance from white background.
Region centroids by colour classes: hair (dark), blush (pink, upper
half), cardigan (beige), skirt (dark blue/red plaid, lower half),
skin (light warm, upper half). Region trajectories = arcs.
Optical flow: block matching, 16px blocks on 240 grid, search +-8px,
foreground blocks only. Spacing = mean flow magnitude per frame pair.
Holds: spacing below 25% of clip median spacing.
Keys: local maxima of descriptor curvature (descriptor = region
centroids + fg area + bbox), min separation 8 frames, top <=20.
Breakdowns: max descriptor deviation from key-to-key line, per span.
Secondary lag: cross-correlation of hair-centroid velocity vs
face(blush+skin)-centroid velocity; skirt vs cardigan. Lag claim
only if |r| >= 0.3, else UNKNOWN.
Camera/root: fg bbox-centroid motion vs internal flow; background
corner-block flow (expect ~0).
Beats: change points where spacing crosses median with direction
change of descriptor velocity; reported, not forced.
MediaPipe pose on every 6th frame; detection rate reported, no bar
(anime weakness already established races 2-3).

## Bars (fixed)
- B1 provenance: 5 actual clips x 120 frames; 0 own-demo frames.
- B2 eye understands motion: held-out middle frame predicted by
  flow-warp from previous frame beats copy-previous MAE (fg region)
  in >= 4/5 clips.
- B3 negative control: shuffled frame order spacing mean >= 3x
  ordered spacing mean in 5/5 clips (shuffled must look broken).
- B4 instrument truth: synthetic known translation (3,1)px at 240
  scale recovered with error <= 1.5px.
- B5 keys per clip between 2 and 20; holds reported as measured.
- B6 MediaPipe detection rate reported honestly, no pass claim.
- B7 S_t JSON schema-valid for all clips; inspector demo scrubs
  frames with flow vectors, spacing graph, key markers.
- B8 lag values reported with r; no lag claim where |r| < 0.3.

No tuning after scoring. Failures kept. No learning/training in this
race — eye first, learning later from actual animation only.

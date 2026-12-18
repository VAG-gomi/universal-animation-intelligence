# Race-11 — EYE TOOL: watch actual animation (2026-12-17)

Owner correction: race10 still 1D + jiggle physics. Animation =
animate motions; here animate REALITY. UAI first as a TOOL, an eye
with a brain. Learning later, from watching ACTUAL animations — never
from our own tool output that is merely close to his.

Protocol docs/RACE11_PROTOCOL.md sha256 7d1575d5…00fa, pre-registered
before scoring. Two disclosed instrument refinements before the full
run (idle probe only): synthetic square textured (uniform fill =
aperture problem, any shift matches), warp = bilinear displacement
field instead of block paste. Bars unchanged.

## Built
- src/uai/race11/eye.py + run.py: block-matching optical flow
  (16px blocks @240, search ±8, vectorized), colour-region centroids
  (hair/blush/cardigan/skirt/skin) as arcs, spacing chart, holds,
  descriptor-curvature keys + breakdowns, beat change points,
  root/camera motion, secondary-lag cross-correlation, blush-pixel
  expression series, MediaPipe pose sampling.
- Input ONLY actual_animation: 5 activated-avatar loops
  (idle/making_something/milestone_level_up/waking/working),
  480x480 120f 24fps, analysed @240. 0 own-demo frames.
  Synthetic control labelled synthetic_control.
- Output: examples/race11/S_t_<clip>.json (structured timeline,
  provenance per frame), results.json, inspector demo.html
  (frame scrub/play, flow arrows, spacing graph, key/breakdown/
  hold/beat markers, measured description). Frames gitignored.

## Results — what the eye saw in reality
| clip | median spacing px/f | warp MAE vs copy | shuffled ratio | holds | keys |
|---|---|---|---|---|---|
| idle | 0.53 | 3.56 vs 6.39 | 8.51x | 24/119 | 11 |
| making_something | 0.40 | 4.73 vs 7.47 | 8.31x | 0 | 12 |
| milestone_level_up | 2.42 | 7.40 vs 18.96 | 3.08x | 25 | 12 |
| waking | 1.55 | 4.74 vs 10.81 | 5.57x | 24 | 12 |
| working | 0.23 | 1.53 vs 1.71 | 8.34x | 1 | 12 |

Bars B1–B6, B8 all PASS: provenance 5x120 actual; flow-warp predicts
held-out frames better than copy in 5/5 (eye captures real motion,
not noise); shuffled order spacing 3.1–8.5x ordered (negative
control looks broken, as it must); synthetic translation recovered
exactly (error 0.0px); keys 11–12/clip; lag claims gated by |r|>=0.3.

Reality findings: working is near-still (0.23px/f, calm loop as
designed); milestone is the big-motion act (2.42px/f, cape/star);
idle/waking/milestone use real holds (~20% frame-pairs); blush pixel
count roughly doubles within clips (expression is animated, not
fixed); root motion small (0.04–0.81px/f — camera locked, body moves).
Secondary lag: claimed only where |r|>=0.3 (making hair +7f r=.35,
skirt 0f r=.42; milestone hair −1f r=.49; waking skirt +7f r=.33);
elsewhere UNKNOWN, not invented.
MediaPipe pose: detected 20/20 sampled frames in all 5 clips.
Landmark ACCURACY on anime remains UNKNOWN (detection ≠ correctness).
Runtime note: VM lost libEGL/libGLESv2; CPU delegate ran with local
stub libs (/tmp/egl, GPU symbols never called).

## Honest bounds
- Colour-region centroids are proxies, not semantic parts; "skirt"
  class catches cape/plaid/dark-red areas (dominant path in all
  clips is partly class bleed). Arcs are region arcs, not joint arcs.
- Keys are descriptor-curvature keys, not animator-confirmed keys.
- Beats are spacing change points, not intention labels; intention
  segmentation needs owner/animator ground truth.
- Flow is block matching @240, ±8px; fast cape motion may exceed it.
- No learning/training performed. This race is the eye only.
  Next lawful step: learning FROM these actual-animation S_t records
  (and more actual animation), never from race8/9/10 output.

Tests: tests/test_race11.py 4 OK.

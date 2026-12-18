# Race14 arms B+C — simulator v3 world + evaluator vs actual grammar (2026-12-17)

Protocol RACE14_PROTOCOL.md pre-registered sha256 64bd8c19… (verified).
Arm A is separate; this doc covers B+C only. Owner law held: learn only
from ACTUAL animation/motion; own tool/demo output (race8/9/10) never
used as grammar/training data. Render = state diagnostic SVG only, not
art. No likeness/pro/general claim. Phone fps UNKNOWN.

## B. Simulator v3 (`src/uai/race14/simulator3.py`, runner `run_bc.py`)
870 frames @60fps, 3D state (metres, ground y=0): world objects door
(hinge/width/height, closed), table (center/size/top), cup (pos/state);
pinhole camera pos (0.05,1.45,4.35) look (0,0.85,0) fov 42° 960×720,
per-joint + per-entity projection and depth-sorted occlusion
back-to-front every frame. Intention capacitor (desire/fear/charge/
cap/leak/release) drives acts hears (door-knock stimulus f30, charge
builds, head turns to door, startle back, shoulder leak) → wave
(release f150, raised-arm oscillation with extreme holds) → bow
(anticipation −4°, pitch max 42° overshoot, hold, return) → walk
(yaw turn, 6 discrete steps, swing arc, planted feet, root translation
0.850 m) → reach (two-bone IK, anticipation pull-back, grasp contact
f793 at wrist–cup 0.038 m < 0.04 threshold, cup then lifted with wrist).
15 joints, arm bone lengths exact by construction, hair/skirt secondary
springs. Prior cited from race13 results.json (hold_frac 0.04,
vel_scale 0.5, actual-motion derived there); capacitor/springs/ease
profiles are labelled construction.

Invariants B7 **PASS** (all, recomputed from states): planted slide
max exactly 0.0; ground contact ok (planted y=0, nothing below ground);
COM in support (≤0.09 m foot-radius expansion) or stepping, every frame
(max support distance 0.160 m occurs only while stepping); joint
limits ok; arm bone-length err ≤0.00012 m; cup exactly static before
grasp, door/table never change state (never contacted — knock is
stimulus, not contact); grasp only on contact; camera projection
finite, in-frame fraction 1.00; occlusion order depth-monotonic every
frame; secondary lag 5 frames (r=−0.129, weak — reported as-is).
Disclosed mechanical fixes during implementation (before final run,
not score tuning): walk endpoint moved within arm reach of cup (first
geometry made grasp physically unreachable, IK clamped); gait start
delayed so first step does not leapfrog COM out of double support.

## C. Evaluator (`src/uai/race14/evaluator.py`)
Grammar statistics from actual data only, 3 s windows: CMU BVH mocap
FK (`src/uai/real_motion/bvh.py`, stride 2 → 60 fps, hips/head/feet
primary, hands distal-secondary, hip-height normalised) = 16 windows
from 6 of 10 clips (4 clips shorter than one window contribute 0,
named in manifest); avatar `examples/race11/S_t_*.json` region
centroids (fg/cardigan/skin primary, hair secondary, bbox-height
normalised; bound: region centroids, NOT joints) = 5 windows; race13
prior cited, not rescored. Pooled n=21 windows. Features: spacing CV
(median 0.689), hold frac (0.022), log jerk ratio (−0.544), speed
autocorr1 (0.788), anticipation ratio (0.000), overshoot ratio (0.015),
secondary lag s (0.125). Score = −mean clipped robust |z| to pooled
median/IQR. Controls per act: 20 shuffled (frame permutation),
time-reversed, constant-spacing resample, additive noise.

Bar B8 **PASS**: mean true score −1.424 > mean shuffled −1.933.
Per act true vs shuffled-mean: hears −0.919/−2.157, wave −1.809/−1.736
(**below** shuffled), bow −3.022/−1.899 (**below**), walk −0.504/−2.033,
reach −0.864/−1.841. Kept, not tuned away. Diagnosis: bow/wave are
return-to-start gestures, so whole-act peak-vs-final overshoot
(0.92/0.81, |z|≈8/7.5) and bow anticipation (0.122, |z|=8) are far
outside unlabelled actual-window distributions — a feature-definition
mismatch for cyclic gestures, not proof the motion is wrong; equally,
B8 mean pass is not proof it is right. Reversed and noisy controls
often score above true (grammar features are direction-blind and noise
moves features toward the pooled median): evaluator discriminates
ordered-vs-shuffled on mean, it does not yet certify gesture quality.

## Outputs / tests
`examples/race14/results_bc.json` (bars, invariants, grammar stats,
per-act scores+controls, manifests), `simulator_state.json` (full
per-frame state), `state_diagnostic.svg` (5 act panels, projected
joints/objects, depth order labelled — diagnostic only).
`tests/test_race14.py`: 6 tests pass (`python3 -m unittest
tests.test_race14`, ~5 s; pytest not installed in this env).

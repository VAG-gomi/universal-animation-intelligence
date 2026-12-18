# Race-3 — horizons, frozen filter, labelling prep, generative/camera/light/style, integrated (2026-12-17)

Protocol `RACE3_PROTOCOL.md` sha256
`ef203d0c13f188d8bdbb22e1c5de647f26aa1d9856bd4a5c4952d5bc87772f80`,
written/hashed before scoring; no tuning after. Code `src/uai/race3/`,
results `examples/race3/results.json` sha256
`4e0e1e5d1eeeb74a6198ef50af6c1b804a0b8bd0d4a408bf1b29935e427a41c0`.
Tests 93 total OK (85 prior + 8 race3). No general/pro/likeness claim.

## Multi-step horizon predictor (CMU 02/08/16/35, 30fps, chronological 60/40)
Mean MSE by horizon h (sampled frames; h15 = 500 ms):
- h1: ridge_small_recursive 0.00840 best; linear 0.00899;
  ridge_direct_h 0.00842; kalman_cv 0.287 (mis-scaled, kept).
- h2: ridge_small 0.0398; direct 0.0419; linear 0.0519.
- h4: ridge_small 0.251; direct 0.267; linear 0.394.
- h8: ridge_large_recursive 0.623; ridge_small 1.405; direct 1.410;
  persistence 2.501; linear 2.788.
- h15: ridge_large 2.409; direct 3.320; persistence 4.700;
  ridge_small 4.827; linear 17.646; kalman 24.473.
Wins vs linear: ridge_small and ridge_direct 4/4 at h8 and h15
(linear extrapolation diverges at long horizon; persistence also
beats linear 4/4 at h15). Ridge_large wins only 3/4 at h8/h15 —
16_01 catastrophic (h15 MSE 9.378 vs persistence 0.232), kept.
Degradation h15/h1: ridge_large 25.5x (smallest), direct 394x,
persistence 87x, linear 1962x. Parameters exact: ridge_small 2/clip,
ridge_direct 2/horizon/clip, ridge_large 7098. Bound: trial01 per
subject, action identity unverified, hips-relative file units.

## Filter selection frozen on synthetic GT, then real video
Grid of 33 candidates (EMA/OneEuro/Kalman) selected on synthetic
seeds 11-13 only. Winner: kalman q=1e-4, r=1e-4, selection mean
RMSE 0.00830 vs raw 0.01003 (per-family: ema_a0.8 0.00877,
one_euro_mc4.0_b0.1 0.01365). Frozen before validation/real.
Validation seed 14 (untouched): frozen RMSE 0.00816, jitter 0.0114,
lag 0 — beats raw 0.00973 and all race-2 fixed settings
(ema 0.0146, one_euro 0.0400, kalman 0.0195). First filter here to
beat raw RMSE on held-out synthetic GT.
Real idle video (120/120 detected): wrist jitter raw 0.0497 ->
frozen 0.0319, mean jump 0.0842 -> 0.0639, std 0.100 -> 0.099
(amplitude preserved). No GT: jitter reduction is not accuracy.

## Photorealistic sample / owner-labelled preparation
Candidate check: BEDLAM (registration + licence acceptance,
redistribution not permitted, large), SURREAL (6.5M frames,
non-commercial copyright notice), COCO (image licence separate,
large, rejected earlier). No small clearly-licensed photorealistic
GT sample available without registration/large download — nothing
downloaded. Owner-labelled protocol prepared instead:
`examples/race3/owner_label_template.json` (8 existing images x
13 joints, all null), validator + scorer in `src/uai/race3/core.py`,
instructions `docs/OWNER_LABELLING.md`. Template validation:
104 incomplete, 0 fail. Scorer self-test on synthetic GT: perfect
MPJPE 0, +0.01 shift MPJPE 0.01 / MPJPE-torso 0.0385, inter-rater
self-distance 0. Burden: upper-body tier 56 points, full 104.
Owner labelling NOT performed/requested this round; owner-image
landmark accuracy remains UNKNOWN.

## Generative construction path (bounded procedural, 0 parameters)
N=200/action, seeds 1000-1199, preset perturbation sigma 12/4 deg,
clamped, 8-check evaluator. Acceptance: wave 1.00, bow 0.96,
reach 1.00, idle 1.00, shy_hide 1.00. Bow failures are floating
epsilon joint-limit violations (-20.000000000000004 vs limit -20)
from interpolation — recorded, not fixed after scoring.
Negative control (uniform random angles in limits): wave 0.355,
bow 0.380, reach 1.00, idle 1.00, shy_hide 0.910 — evaluator
acceptance does NOT discriminate random from authored for
sparse-keyframe actions (reach/idle); continuity threshold is too
weak there. Diversity (mean pairwise keyframe-angle distance):
generated 44-75 deg vs control 612-767 deg. First accepted scene
per action exported editable JSON, reload equal.
Bound: variation around authored presets only; not neural
generation, no new-action/likeness/quality claim.

## Camera / light descriptors
Camera presets on wave/shy_hide: wide/medium/brave_wide clip 0
joint-frames, bbox area fraction 0.15-0.31; close_shy area
0.61/0.78 but clips 0.330/0.277 of joint-frames (legs/arms leave
viewport by design) and centre offset 0.82. Inverse transform
max error ~1e-16. Artifact `camera_close_shy_warm.svg`.
Light on anime stand render: warm_safe luminance 227.1 with
29% clipped pixels, glow_making 241.5 with 88% clipped (bright
background saturates), cool_fear 172.1 / 0% clipped, neutral
225.4 / 0%. Presentation descriptors only; no acting/identity
claim, and light presets as defined clip bright backgrounds.

## Style-transfer descriptor (histogram matching, 0 parameters)
Descriptor distance (4x4x4 histogram L1 + mean-colour L1) barely
moves: anime->owner reference 2.580 -> 2.491, capsule->model
sheet 1.465 -> 1.445, anime wave->avatar 1.423 -> 1.366.
Saturation moves AWAY from target (e.g. 0.069 -> 0.053 vs target
0.222). Flat-colour sources cannot reproduce the target joint
histogram by per-channel matching — negative result kept.
Gradient correlation before/after 0.76-0.96 (structure mostly
preserved). Shuffled-target control gives identical distance
after, as predicted: descriptor is structure-blind.
Not neural style transfer, not likeness/identity.

## Integrated end-to-end unseen instructions
6 fixed instructions through compound parse -> capacitor plan ->
camera/light rule -> sampling -> 8-check evaluation -> editable
export/reload -> local edit. All 6 evaluation 8/8, reload equal,
local-edit outside keyframes bit-identical. Camera close_shy
chosen when shy_hide present (2/6). Novel verbs "dance then jump":
unknown words recorded, default idle both segments — limitation,
not a pass. Parallel segments parsed but sequential segment
drives keyframes (stage-3 bound, unchanged).

## Next feasible (not done, no tuning of the above)
Owner labelling (56-point upper-body tier) for real landmark
accuracy; predictor direct-horizon on more CMU clips/actions;
evaluator continuity fps-normalisation + stricter generative
acceptance (new protocol); camera close preset with subject-aware
centre/clipping budget.

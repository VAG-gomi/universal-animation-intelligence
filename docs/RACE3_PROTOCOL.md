# Race-3 protocol — pre-registered before scoring (2026-12-17)

Written and hashed BEFORE any race-3 scoring run. No parameter, threshold,
seed, instruction, method, or selection rule may be changed after seeing
results; failures and negative results are kept. Prior results (including
race-2) stand unrescored and untuned. No general-UAI, pro-animation,
likeness, identity, or painted-anatomy claim is licensed by this round.
Evidence labels per owner rulebook; imported models are not UAI models.

## 1. Multi-step horizon predictor (CMU 02/08/16/35 trial01, existing clips)

Series identical to race-2: hips-relative 14 joints x 3 coordinates,
sampled every 4th BVH frame (30 fps), chronological 60/40 split.
Horizons h in {1, 2, 4, 8, 15} sampled frames (~33/67/133/267/500 ms).
Origins t: split <= t, t + h < T, at least 3 history frames available.
Metric: MSE over all coordinates, per clip and mean over 4 clips;
win = strictly lower MSE than linear at that horizon/clip.
Methods fixed here:
- persistence: x_t.
- linear: x_t + h * v_t, v_t = x_t - x_{t-1}.
- accel_damped_recursive: iterate the race-2 one-step rule
  x' = x + v + 0.25 * a on the predicted history.
- ridge_small_recursive: pooled dx = a*v + b*a_prev, ridge lambda=1.0,
  fit on train windows only (2 trainable parameters/clip, exact),
  rolled out recursively.
- ridge_direct_h: per horizon, pooled (x_{t+h} - x_t) = a_h * (h * v_t)
  + b_h * a_prev, ridge lambda=1.0, fit on train origins only
  (2 trainable parameters per horizon per clip, exact).
- kalman_cv: per-coordinate constant-velocity Kalman q=1e-4, r=1e-2
  (race-2 settings, unchanged), filtered through origin t using
  observations up to t only, forecast x_filt + h * v_filt.
- ridge_large_recursive: existing window-4 full ridge (parameters
  reported exact from instantiated matrix), rolled out recursively.
Report MSE table horizon x method (mean), per-clip wins vs linear,
and degradation ratio MSE(h=15)/MSE(h=1) per method. Keep losses.

## 2. Filter selection on synthetic GT, frozen for real video

Synthetic selection set: seeds {11, 12, 13}; validation seed {14}
(never used for selection). Trajectory per seed s, T=240, fps=24,
phase = 0.7 * s:
  gt_x = 0.5 + 0.15*sin(2*pi*0.5*t + phase) + 0.05*sin(2*pi*1.3*t)
  gt_y = 0.5 + 0.10*cos(2*pi*0.4*t + phase)
plus Gaussian noise sigma=0.01 (rng seeded s).
Candidate grid fixed here:
- ema alpha in {0.2, 0.35, 0.5, 0.65, 0.8}
- one_euro mincutoff in {0.5, 1.0, 2.0, 4.0}, beta in {0, 0.02, 0.05, 0.1},
  dcutoff=1.0, fps=24
- kalman_cv q in {1e-7, 1e-6, 1e-5, 1e-4}, r in {1e-4, 1e-3, 1e-2}
Selection rule: lowest mean RMSE vs GT across selection seeds wins
overall; tie-break lower mean jitter (mean |second difference|).
Per-family winners also reported. The overall winner is then FROZEN.
Validation: seed 14 synthetic, raw vs frozen vs race-2 fixed settings
(ema_a0.5, one_euro 1.0/0.05, kalman 1e-6/1e-4): RMSE, jitter, lag.
Real: avatar idle mp4, MediaPipe VIDEO mode, every frame, wrist series
(landmarks 15/16 x/y), raw vs frozen winner only: detection rate,
jitter, mean jump, std. No ground truth: jitter reduction is NOT
accuracy; std reported to expose over-smoothing. No re-selection
after seeing validation or real results.

## 3. Photorealistic sample check / owner-labelled protocol preparation

Candidate check (primary sources, recorded in RACE3.md): BEDLAM
(registration + licence acceptance, redistribution not permitted,
large), SURREAL (6.5M frames, non-commercial copyright notice, large),
COCO (already rejected race-2/real-motion: image licence separate,
large). If no small, clearly licensed photorealistic sample with GT
landmarks is available without registration/large download, do NOT
download; instead prepare owner-labelled protocol:
- Template JSON for the 8 existing character images (owner reference,
  model sheet v1, activated avatar, 5 static frames), 13 joints
  (race-2 GT_NAMES), each {x, y, visibility} initially null;
  visibility 0=absent/out-of-frame, 1=occluded-estimated, 2=visible.
- Validator + scorer code: schema/coordinate/visibility validation;
  MPJPE, MPJPE/torso, PCK@0.2/0.5 torso over visibility=2 joints only
  (visibility 1 reported separately, 0 excluded); inter-rater mean
  joint distance when two label sets exist; incomplete labels are a
  structured finding, never silently scored.
- Scorer self-test on race-2 synthetic GT poses (known joints) only;
  this verifies arithmetic, not owner-image accuracy.
- Labelling instructions + burden tiers (upper-body 7 joints first,
  full 13 optional), adjudication rule, no labels invented by Muse.
Owner labelling itself is NOT requested/performed in this round.

## 4. Generative construction path (bounded, procedural)

Seeded procedural generator, NOT a neural/text-to-video model,
trainable parameters 0. For each action in {wave, bow, reach, idle,
shy_hide}, N=200 candidates, seeds 1000..1199 (same seed list per
action): perturb preset keyframe angles with Gaussian noise
sigma=12 degrees on joints the preset moves, sigma=4 degrees on all
other joints, first/last keyframes sigma halved; clamp to joint
limits; sample at 24 fps over preset duration; evaluate with existing
8-check evaluator. Acceptance = 8/8 pass. Metrics: acceptance rate,
mean pairwise keyframe-angle distance among accepted (diversity),
max joint delta distribution. Negative control: same N/seeds,
uniform random angles within joint limits at every keyframe
(no preset), same evaluator; acceptance/diversity reported.
Export one accepted generated scene per action (first accepted seed)
as editable project JSON; reload equality checked.
Bound: variation around authored presets only; no new-action,
likeness, or quality claim. Rejection is reported, not hidden.

## 5. Camera / light

Deterministic camera descriptor applied to sampled frames:
presets wide (zoom 0.8), medium (1.0), close_shy (1.6, centre shifted
to head/shoulders centroid of frame 0), brave_wide (0.9).
Transform: p_cam = zoom * (p - centre) + [0, 0.1]; viewport
x in [-1.05, 1.05], y in [-1.05, 1.25] (existing render window).
Metrics per preset on wave + shy_hide scenes: subject bbox area
fraction of viewport (mean), centre offset, clipped joint-frame
fraction (outside viewport), inverse-transform max error.
Light descriptor presets: warm_safe (rgb gain 1.08/1.0/0.88,
intensity 1.0), cool_fear (0.88/0.96/1.12, 0.8), glow_making
(1.05/1.02/0.95, 1.15), neutral (1/1/1, 1.0); applied as per-channel
gain to a fixed synthetic test image (race-2 anime stand render):
metrics mean luminance, luminance std (contrast), clipped-pixel
fraction. Camera/light are presentation descriptors; they must not
be used to claim acting/identity improvement. Render one SVG contact
sheet with close_shy camera + warm_safe background tint as artifact.

## 6. Style-transfer descriptor (deterministic, bounded)

Descriptor of an image: 4x4x4 RGB histogram (normalized), mean/std
per channel, mean saturation (HSV), edge density (mean gradient
magnitude of grayscale, normalized). Transfer: histogram matching
per channel from source to target descriptor's source image
(deterministic, no learned parameters). Fixed pairs:
- source race-2 anime stand render -> target owner reference image
- source race-2 capsule stand render -> target model sheet v1
- source race-2 anime wave render -> target activated avatar
Metrics: descriptor distance (histogram L1 + mean-colour L1) before
vs after; structure preservation = Pearson correlation of grayscale
gradient magnitude maps before vs after; GT joints unchanged by
construction (pixel recolour only, stated). Negative control:
histogram matching to a shuffled-pixel version of the target
(same histogram, destroyed structure) must give near-identical
descriptor distance, proving descriptor is structure-blind.
Bound: colour-statistics transfer only; not neural style transfer,
not likeness, not identity.

## 7. Integrated end-to-end unseen instructions

Fixed instruction list (not used in prior rounds):
1. "wave then bow while reaching"
2. "hide then wave then bow"
3. "reach then idle then hide"
4. "bow while waving then reach"
5. "dance then jump"            (novel verbs: expect unknown recorded)
6. "stand then reach while hiding"
Pipeline per instruction: compound parse (stage3 creative) ->
capacitor plan (miss_shy_lady, charge 4) -> camera preset by rule
(close_shy if any shy_hide segment else medium) + light warm_safe ->
sample frames 24 fps -> 8-check evaluation -> editable project JSON
export + reload equality -> local edit of segment 0 to idle with
outside-segment keyframes bit-identical check (where segments > 1).
Report per instruction: actions parsed, unknown words, frames,
evaluation passed/total, reload equal, local-edit preserved,
camera/light descriptors. Failures kept; novel-verb default-idle is
a limitation, not a pass.

## Bounds

Synthetic/descriptor results measure these exact assets/settings.
Imported MediaPipe model frozen; UAI trainable parameters only where
stated exact. No tuning after scoring; any follow-up needs a new
protocol. Owner eye remains final for identity/feeling.

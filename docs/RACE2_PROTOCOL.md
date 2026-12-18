# Race-2 protocol — pre-registered before scoring (2026-12-17)

Written and hashed BEFORE any race-2 scoring run. No parameter, threshold,
pose, style, or method may be changed after seeing results; failures are kept.
Prior results stand unrescored. No general/pro/likeness claim.

## 1. Ground-truth landmark accuracy (synthetic rendered skeletons)
- 4 fixed poses (stand, wave, walk_step, shy_clutch) with known 2D joints
  (nose + 12 core: shoulders/elbows/wrists/hips/knees/ankles), normalized coords.
- 3 fixed styles rendered from the SAME joints at 512x512:
  capsule (thick limbs/torso/head), anime (large head, hair mass, cardigan,
  skirt, thinner limbs), stick (thin lines, control).
- MediaPipe Pose Landmarker Lite, IMAGE mode, existing runner, confidence 0.5.
- Metrics per image: detected y/n; MPJPE over 13 GT joints in normalized units;
  MPJPE/torso_length (GT shoulder-mid to hip-mid); PCK@0.2 torso and PCK@0.5 torso;
  per-joint error. Non-detection counts as detection failure, excluded from
  MPJPE means but reported (no imputation).
- Negative controls: blank, noise (existing controls) must not detect.

## 2. Anime domain adaptation evaluation
Same 4 anime images, fixed preprocessing variants, GT unchanged (full-frame
transforms only): raw; upscale2x (1024, Lanczos); contrast (autocontrast);
sharpen (UnsharpMask r=2,p=150,t=3). Compare detection + MPJPE/torso vs raw.
No variant selection after scoring beyond reporting all four.

## 3. Predictor vs linear (CMU 02/08/16/35 trial01, existing clips)
Series: hips-relative 14 joints x3, sampled every 4th frame (30fps),
chronological 60/40 split, one-step-ahead, MSE over all coordinates.
Methods fixed here:
- persistence, linear (existing baselines)
- accel_damped: x + v + 0.5*0.5*a where v=x_t-x_{t-1}, a=v_t-v_{t-1}
- kalman_cv: per-coordinate constant-velocity Kalman, q=1e-4, r=1e-2
  (file units^2), init from first two train points, run through train+test,
  predict one step from filtered state; no refit on test.
- ridge_small: pooled scalar delta model dx = a*v + b*a_prev, ridge lambda=1.0,
  fit on train windows only. Trainable parameters = 2 exactly.
- ridge_large (existing window-4 full) for reference, params reported exact.
Win = strictly lower MSE than linear. Report per clip + mean; keep losses.

## 4. 3D construction path
CMU 35_01 BVH -> editable 3D project JSON (hierarchy, offsets, channels,
frames, fps) + capsule-proxy OBJ for frame 30 (8-sided prisms per bone).
Validation: bone-length constancy across all frames (FK), OBJ vertices finite,
face indices in range, project JSON reload equality.

## 5. Editable project roundtrip
2D: load examples/out/project.json, edit one keyframe angle, resample via
existing curves/planner FK, export, reload: scene equality except edited angle,
frames differ, evaluation reruns. 3D: project JSON -> BVH text export ->
re-parse -> frames max abs diff reported (float formatting bound stated).

## 6. Long-video stability filtering
(a) Synthetic GT: smooth 2D wrist-like trajectory (sum of sines, 240 frames,
seed 7) + Gaussian noise sigma=0.01; filters fixed: raw, ema_a0.5,
one_euro (mincutoff=1.0,beta=0.05,dcutoff=1.0,fps=24), kalman_cv q=1e-6,r=1e-4.
Metrics: RMSE vs GT, jitter = mean |second difference|, lag = argmax
cross-correlation shift in [-5,5] on x.
(b) Real: avatar idle mp4, VIDEO mode, every frame; wrist series filters as
above; metrics detection rate, jitter, mean jump. No GT: jitter reduction is
NOT accuracy; amplitude (std) reported to expose over-smoothing.

## Bounds
Synthetic GT measures this renderer, not real humans/anime generally.
Imported MediaPipe model, UAI trainable params only where stated.

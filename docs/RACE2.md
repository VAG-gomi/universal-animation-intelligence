# Race-2 — GT accuracy, predictor, 3D path, roundtrip, filtering (2026-12-17)

Protocol `RACE2_PROTOCOL.md` sha256
`1ffc0f4c609d1db6372f12174865a332464ab5b478e29c59c4c676f433a6d533`,
written/hashed before scoring; no tuning after. Code `src/uai/race2/`,
results `examples/race2/results.json` sha256
`8858051b86269644de7aa22a01a0490f2543cc8d89fdb300dbf6cdb14dc4d18e`.
Tests 85 total OK (81 prior + 4 race2). No general/pro/likeness claim.

## Ground-truth landmark accuracy (EXPERIMENTAL EVIDENCE, this renderer)
4 poses x 3 styles, known joints, MediaPipe Lite IMAGE mode.
Detection: capsule 1/4, anime 1/4, stick 0/4; controls blank/noise 0/2.
Only walk_step detected (capsule+anime). Its MPJPE/torso = 0.734 capsule /
0.741 anime, PCK@0.2 torso 0.077, PCK@0.5 torso 0.231 — detection there is
largely wrong-limb placement (nose err ~0.03, ankles ~0.30 normalized).
Flat synthetic figures are far outside MediaPipe's training domain; this
measures that gap, it does not estimate real-photo or painted-anime accuracy
(prior painted images detected 8/8, accuracy still UNKNOWN without GT).

## Anime domain adaptation (fixed preprocessing)
raw / upscale2x / contrast / sharpen: detection 1/4 each, MPJPE/torso
0.741 / 0.748 / 0.729 / 0.736. No variant rescues detection; differences are
within single-image noise. Negative result kept.

## Predictor vs linear (CMU 02/08/16/35, chronological 60/40, 30fps)
Mean MSE: persistence 0.0538, linear 0.00899, accel_damped 0.00865,
kalman_cv 0.289, ridge_small (2 params) 0.00828, ridge_large (7098) 0.0918.
Wins vs linear: accel_damped 3/4, ridge_small 3/4, kalman 0/4, ridge_large 0/4.
16_01: every method loses to persistence (0.00845); linear 0.00928 there.
**First predictors to beat linear on mean + majority: pooled 2-parameter
ridge and damped acceleration.** Kalman q/r as pre-registered are badly
scaled for file units — kept as negative, not retuned.

## 3D construction path (IMPLEMENTATION)
CMU 35_01 -> editable `project3d.json` (281,526 B, 31 joints, 359 frames,
reload equal) + capsule-proxy `capsule_frame30.obj` (320 verts/faces, finite,
indices in range, 20 bones; derived proxy, not final art).
Bone-length max deviation 4.9e-15 across all frames.

## Editable roundtrip
2D: edit shoulder_r +20deg in project.json, resample, export, reload scene
equal, 23/49 frames changed, evaluation 8/8.
3D: project JSON -> BVH text -> re-parse, max frame diff 0.0 at 6-decimal
formatting (source values already within that precision).

## Long-video stability filtering
Synthetic GT (seed 7, sigma 0.01): raw RMSE 0.00935 jitter 0.0184 lag 0;
EMA RMSE 0.0139 jitter 0.00726 lag -1; OneEuro RMSE 0.0390 jitter 0.00304
lag -3; Kalman RMSE 0.0188 jitter 0.00515 lag -1. **All filters trade
accuracy for smoothness at these fixed settings; none beats raw RMSE.**
Real idle video every frame: 120/120 detected; wrist jitter raw 0.0497 ->
EMA 0.0200, OneEuro 0.00765, Kalman 0.0134; std 0.100 -> 0.092/0.082/0.098.
Jitter reduction is not accuracy (no GT).

## Next feasible (not done, no tuning of the above)
Photorealistic synthetic GT (rendered 3D human) or owner-labelled landmarks
for real accuracy; predictor multi-step horizons; filter settings chosen on
synthetic GT then frozen for real video (new protocol).

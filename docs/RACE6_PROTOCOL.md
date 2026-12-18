# Race-6 protocol (pre-registered 2026-12-17, before scoring)
No tuning after scoring; failures kept; no general/pro/likeness claim.
Evidence labels per rulebook. Prior failures preserved unrescored.

## A. Blending clamp by construction
Race-5 additive_clamped failed epsilon joint-limit 6/9 eval (posthoc clamp
at keyframes, sampled interpolation/float exceeded). New arm
`additive_budget`: at PLAN time, per segment+shared joint, compute raw
additive keyframe sums; scale factor s = min(1, hi'/max_pos, lo'/min_neg)
with inner bounds lo'=lo+0.01deg, hi'=hi-0.01deg (margin fixed here);
planned keyframe = s*sum. Interpolation between in-bounds keyframes is
convex, so sampled frames in-bounds by construction; no posthoc clamp
function applied. Same 9 blend instructions as race-5. Bars: evaluation
8/8 count (primary), limit exceedance events at keyframes AND sampled
frames = 0, clamp_events_applied = 0 by construction, mean shared range
ratio + correlation reported vs race-5 arms (ownership/additive_clamped/
mean/max_abs) without promoting any post-hoc. Scale factors logged.
Control: unscaled additive (no clamp) exceedance count reported.

## B. Identity descriptor v2 + hand gate ground truth
Identity: race-5 whole-image palette failed (margin -0.137, other-avatar
AUROC 0.500). V2 features fixed here: foreground mask (non-background by
corner-colour distance), masked palette hist, spatial colour moments
(centroid/spread per channel on mask), edge-orientation hist on mask,
mask shape moments (area fraction, bbox aspect, Hu-like central moments),
pose proportions when detected. Same genuine 7 / decoy 9 set as race-5C,
same distance = mean of per-feature normalised distances (weights equal,
fixed here), margin + AUROC overall/other-avatar/anchor-breaking reported
vs race-5 numbers. No weight tuning after seeing distances.
Hand gate GT: synthetic hands with KNOWN landmarks: valid hand (stage-3
synthetic), planted defects: merged fingers (two fingertips coincident),
elongated finger (segment 2.5x), reversed joint (angle <5deg... use
hyperextension), extra-long phalanx ratio, missing finger (collapsed to
palm), mirrored handedness. Gate must pass valid, fail each defect class
(counted), controls blank/noise not_established. Also rendered synthetic
hand images -> MediaPipe detection rate reported (accuracy UNKNOWN if
undetected). Finger-count claim only from landmark geometry, not image.

## C. JEPA proper (masked latent, EMA target, anti-collapse)
Small MLP: context encoder E (42->64 tanh->16), predictor P ([z_ctx,
mask_token/horizon emb] ->64 tanh->16), target encoder E_ema (EMA 0.996,
stop-grad, no grads). Training: CMU clips, hips-relative 42-dim as
race-5; context = state at t with random joint-group masking (mask 30%
of joint groups, fixed seed), target = state at t+h, h in {1,4,8,15}
sampled per example; loss = MSE(P(E(masked x_t),h), sg(E_ema(x_{t+h})))
+ VICReg-style variance hinge (std>=1 per dim, coeff 1.0) + covariance
penalty (coeff 0.04) on z_ctx batch. Full-batch/minibatch Adam lr 0.003,
epochs fixed 800, batch 64, seed 7. NO decoder in training. Evaluation:
decoded MSE via ridge decoder fit on TRAIN split only (frozen encoder),
vs persistence/linear/ridge_direct_h/race-5 nonlinear latent numbers;
latent MSE vs shuffled control; effective rank + per-dim std of z
(anti-collapse check: rank>2 and mean std>0.1 required to claim
non-collapsed, fixed here); within-clip chronological split as race-5,
plus pooled cross-clip. Parameter counts exact (trainable context+
predictor; EMA target non-trainable; decoder ridge separate).
Ablations (fixed): no-EMA (target=context encoder, stop-grad), no
variance/covariance penalty, no masking. Each ablation same budget.
Claim only what beats baselines; negative kept.

## D. Demo integration
Update examples/race5/demo.html -> examples/race6/demo.html static local
app embedding race-6 results (blend budget, identity v2, hand GT, JEPA)
+ prior stage summary; no external requests; works file://. Space
publishing is parent action, not subagent.

## Tests
New tests per part; full suite must pass; counts reported.

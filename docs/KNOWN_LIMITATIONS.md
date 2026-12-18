# Known Limitations — UAI (2026-12-17)
- No perception: cannot see images/video; visual module unimplemented.
- Learned component is only the 18-parameter synthetic ridge predictor;
  no dataset/checkpoint/pretrained model; real-data training gated.
- Planner is keyword baseline, not language/creative intelligence.
- 2D stick/silhouette render: no likeness, no final art, no fingers/face/hair/
  costume construction — anatomy gate for painted art still unpassed.
- Toy physics only; no camera intelligence, audio/voice, 3D, mocap,
  generative path.
- Prediction evidence is synthetic trajectories only (incl. unseen
  chirp/damped wins, circular/piecewise losses); no JEPA, no real motion.
- Identity anchors are metadata; same-girl visual consistency unproven (6/6 bar unmet).
- Capacitor/SOUL translation visually unproven; paper tests failed/bound.
- CPU-only environment; phone fps unmeasured for this slice.
- Avatar/model-sheet assets: licence/provenance for training not established;
  invented legs/loafers/proportions in sheets are non-canon bounds.
- Generalisation tested only on unseen synthetic combinations (45/48;
  fps12 continuity failures kept); novel verbs not understood (keyword
  planner). Memory/adaptive compute: store/screening mechanics only.
- Evaluator continuity threshold (30deg/frame) is not fps-normalised.

## Real-motion bound (2026-12-17)
CMU 35_01 experiment is one walk clip, chronological split, hips-relative
one-step prediction; ridge (7,098 params, 50 training windows) loses to
linear extrapolation. BVH extraction is not image/video perception.
MediaPipe/MoveNet perception awaits owner-approved runtime install.

## Perception bound (2026-12-17)
MediaPipe Lite pose detection works on the 8 character images (8/8,
controls 0/2) but anatomy gate passes 0/8: waist-up crops hallucinate
legs, shoulders misplace, model-sheet insets confuse single-pose mode.
No ground truth, accuracy UNKNOWN; identity/likeness not established
by pose. Imported model, UAI trainable params 0, imported count not
claimed. Venv + libEGL system libs are setup steps on VM replacement.

## Race-2 bound (2026-12-17)
Flat synthetic GT detection 2/12 total; MediaPipe accuracy on painted
anime still UNKNOWN (no labelled GT). Kalman predictor/filter settings
as pre-registered are mis-scaled/laggy — negatives kept, retuning needs
a new protocol. Capsule OBJ is a proxy mesh, not character art.

## Race-3 bound (2026-12-17)
Long-horizon prediction still weak in absolute MSE; ridge_large
catastrophic on 16_01. Owner-image landmark accuracy UNKNOWN until
owner labelling (template prepared, not labelled). Generative path
is procedural preset perturbation; evaluator acceptance does not
discriminate random angles for sparse-keyframe actions. Camera
close_shy clips subject; light presets clip bright backgrounds.
Style descriptor transfer (histogram matching) barely reduces
descriptor distance and moves saturation away from target.
Keyword planner still defaults novel verbs to idle; parallel
segments parsed but do not drive keyframes.

## Race-4 bound (2026-12-17)
Direct-horizon ridge is robust on 10 CMU clips but absolute long-horizon
MSE remains large; action identity unverified. fps-normalised continuity
cannot detect one-frame snaps at fps 6/12 (velocity bound). Learned
novel verbs are synthetic-template prototypes and the scene schema
rejects novel actions (7/8). Parallel composition uses joint ownership;
shared joints lose the sequential signature. Linear JEPA-style latent
predictor loses to direct ridge except h15 mean; near-1D predicted
latent. Owner-image landmark accuracy still UNKNOWN.


## Race-5C bound (2026-12-17)
Whole-image palette+edge+pose-proportion identity descriptor does not
separate genuine character images from other-avatar decoys (AUROC
0.500, margin -0.137); scene/background palette dominates character
colour anchors. Likeness UNKNOWN; owner eye remains the gate.
Imported pose detection fails on flipped and colour-transformed
(hue/grayscale/swap/invert) copies of the reference. Hand gate:
6/8 genuine images not_established (<2 hands detected), 1 fail,
1 pass_bounded; painted finger count not directly verified because
the landmarker always emits 21 points per hand.

## Race-6 bound (2026-12-17)
Identity descriptor v2 (masked) separates worse than v1 (AUROC 0.524);
equal-weight feature averaging dilutes palette signal. JEPA proper
latent bottleneck loses short horizons ~100x vs ridge; representation
drift on 13_01/25_01. Rendered synthetic hands undetected by MediaPipe
(0/8) — hand accuracy on painted images UNKNOWN.

## Race-7 bound (2026-12-17)
JEPA residual hybrid does not beat ridge_direct_h at h1 within-clip
(blend +61%, residual +8%) and neither hybrid bar passes pooled;
pooled latent contribution not established h<=8. Blend weights
over-trust latent due split drift (train JEPA MSE ~0.04 vs test
0.98-1.53). Identity learned metric AUROC 0.905 is LOO on 16 pairs
only, margin still negative, likeness UNKNOWN. FreiHAND examples
are research-only, 8 images, no GT in sample, detection 5/8.
Scorecard: only 3/15 PASS_BOUNDED, UAI-015 NOT_ESTABLISHED.
Race-8: code-drawn 2D character likeness UNKNOWN (owner eye gate);
silhouette distinctness bar FAIL idle|walk 0.0262<0.03; turn is
facing-factor profile, not 3D; walk treadmill in-place; phone fps
UNKNOWN; JS mirrors Python formulas, not bit-identical.

Race9: painted-part rig bounds — head single unit (blink/gaze/blush
channels not visual), one-piece leg (no knee), turn facing-squash
not painted profile, back-hair painted windswept pose as unit,
mirrored L/R limbs, likeness owner-eye UNKNOWN.

# Race-5C — identity descriptor vs decoys + painted hand gate (2026-12-17)

Protocol `docs/RACE5_PROTOCOL_C.md` sha256
`3548a40482afd2cbf861db0370a250ab7177cd2c2b55d820b179c54666d5171f`
pre-registered before scoring; no tuning after. Code
`src/uai/race5/identity_hand.py`, tests `tests/test_race5c.py` (11 new;
130 total OK at run time), results `examples/race5/identity_hand.json`,
generated decoys/controls in `examples/race5/generated/`.
Runtime venv mediapipe 1.4.0; imported pose/hand models Apache-2.0,
trainable-by-UAI 0, imported parameter count not claimed.
**Likeness: UNKNOWN.** Owner eye remains the identity gate.

## Identity descriptor — does NOT separate (negative, kept)

Descriptor palette 0.5 + edge-orientation 0.3 + pose proportions 0.2,
reference owner_reference, 7 genuine queries vs 9 decoys
(4 other-avatar options + 5 anchor-breaking transforms of reference).

- Genuine distances 0.077–0.405; decoy 0.268–0.578;
  margin min(decoy) − max(genuine) = **−0.137** →
  `descriptor_does_not_separate_on_this_set`.
- AUROC genuine-vs-all-decoys **0.730**; vs other-avatar decoys
  **0.500 (chance)**; vs anchor-breaking transforms **0.914**.
- Why, from components: genuine palette distance reaches 0.57–0.60
  (frame_making/milestone — scene/background palette dominates the
  whole-image histogram, swamping hair/cardigan anchors); pose
  component is noisy (model_sheet 0.745, insets). Other-avatar decoys
  sit inside the genuine range (0.268–0.339). Colour sensitivity
  itself works directionally: hue90/hue180/swap/invert 0.51–0.58,
  but grayscale (0.327) falls inside the genuine range.
- Invariance controls behave: flip 0.082, brightness 0.039, blur
  0.065 — all nearer than every decoy. But pose detection failed on
  the flipped image and on **all 5 anchor-breaking transforms**
  (colour/structure-preserving transforms break the imported pose
  model; pose component missing → weights renormalised, recorded).
  Flip edge distance 0.217 (orientation bins mirror under flip).
- Controls blank/noise 0.515/0.506, no pose, as registered.

Reading: a whole-image palette+edge+pose descriptor measures scene
and background at least as much as character anchors. It does not
separate this character from other-avatar decoys (chance AUROC).
This neither proves nor disproves same-girl likeness — UNKNOWN.
A future round would need character-region masking/cropping or
anchor-specific colour sampling under a new protocol; no threshold
was fitted here.

## Painted-anatomy hand gate — 1 pass_bounded, 1 fail, 6 not_established

Stage-3 PHALANX/curl-derived criteria a–g on MediaPipe hand world/
image landmarks; expected 2 hands/image; undetected never counts.

- Genuine 8 images: **pass_bounded 1** (frame_milestone, both hands,
  opposite handedness, worst phalanx factor ≤1.62, min angle ≥103°),
  **fail 1** (frame_idle, 1 hand: min interior angle 3.4° degenerate,
  little/palm 0.392 < 0.4), **not_established 6** (<2 hands detected;
  5 hands total across 8 images, matching the continuation round).
- Controls blank/noise: 0 hands → not_established, never pass.
- Decoy avatar options (descriptive): option_3 also pass_bounded,
  option_1 fail (phalanx factor 3.93, min angle 40°), options 2/4
  not_established — the gate tests anatomy plausibility, not identity,
  as designed.
- Planted unit controls: PHALANX-built hand passes; coincident tips,
  ×4-stretched phalanx, degenerate angle, same-handedness pair, and
  20-landmark payload all fail; 0/1 hands → not_established.

Bounds: landmarker always emits 21 points/hand, so painted finger
count is not directly verified (a 6-finger painting could fit);
no ground-truth landmarks, accuracy UNKNOWN; anime domain shift
unmeasured. pass_bounded = extracted landmarks are anatomically
plausible under registered bounds, not proof painted fingers correct.

No general-UAI, pro-animation, likeness, or identity claim.

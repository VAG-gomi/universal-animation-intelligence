# Race30 protocol — roadmap step2 identity/anatomy (step1 passed)
Pre-registered before scoring. Anatomy first, expression locked.
Identity FAIL organ first; likeness owner-eye only, never claimed here.

## Identity
Descriptor = race6 descriptor_v2 (palette/spatial/edge/mask, 0 learned
params, no pose). Reference = owner avatar image.
Genuine: sampled frames 5 loops x12 (every 10th) + model sheet +
turnaround v1/v2. Decoy: owner panel different girl (full + 4 crops),
hue-rotated genuine frames x12 (synthetic decoy labelled), channel-
permuted genuine x12 (synthetic labelled).
Bars: B1 AUROC genuine-vs-decoy distance >=0.90; B2 margin
(min decoy dist - max genuine dist) reported, pass if >0;
B3 genuine median dist < decoy median dist.
Fail kept, no weight tuning after scoring.

## Anatomy
B4 hand gate GT: valid 2/2 pass, planted defects 6/6 fail
(race6 synthetic_gt_hands + evaluate_hand_v2, re-run).
B5 painted-frame hand detection: MediaPipe hand landmarker (imported,
Apache-2.0, params not claimed) on sampled genuine frames; detection
rate reported; accuracy UNKNOWN without GT, NOT_ESTABLISHED if <50%.
Video: genuine vs decoy contact sheet image + identity distances.

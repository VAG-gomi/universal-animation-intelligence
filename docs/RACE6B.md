# Race-6B — identity descriptor v2 + hand-gate ground truth

Protocol: `docs/RACE6_PROTOCOL.md` sha256
`56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c`,
pre-registered before scoring. No tuning after seeing distances;
failures kept. Evidence: EXPERIMENTAL EVIDENCE (these images /
synthetic hands only). No general/pro/likeness claim; likeness
UNKNOWN, owner eye remains the identity gate.

Code: `src/uai/race6/identity_hand.py`; results:
`examples/race6/identity_hand.json`; tests:
`tests/test_race6_identity_hand.py` (10 tests, pass).
Run: `PYTHONPATH=src ~/workspace/venvs/uai/bin/python -m
uai.race6.identity_hand`.

## Identity descriptor v2 — does NOT separate (worse than race-5)

Features (protocol-fixed, equal weights, distance = mean of available
per-feature normalised distances, 0 learned parameters):
foreground-masked palette hist (corner-median background mask, RGB
distance > 0.15 normalised), spatial colour moments (per-channel
intensity-weighted centroid/spread on mask), edge-orientation hist on
mask, mask shape moments (area fraction, bbox aspect, Hu-like central
moments), pose proportions when detected. Same set as race-5C:
7 genuine queries vs 9 decoys (4 other-avatar + 5 anchor-breaking),
reference `owner_reference`.

| metric | race-6 v2 | race-5 (published) |
|---|---|---|
| margin (min decoy − max genuine) | **−0.170** | −0.137 |
| AUROC vs all decoys | 0.524 | 0.730 |
| AUROC vs other-avatar | 0.321 | 0.500 |
| AUROC vs anchor-breaking | 0.686 | 0.914 |
| genuine distance range | 0.093–0.260 | 0.077–0.405 |
| decoy distance range | 0.090–0.236 | 0.268–0.578 |
| invariance range | 0.039–0.074 | 0.039–0.082 |
| control distances (blank/noise) | 0.313 / 0.412 | 0.515 / 0.506 |

Verdict: `descriptor_does_not_separate_on_this_set`. Mask area
fractions 0.36–0.68 on genuine/decoy images (blank = all-ones
fallback 1.0; noise mask 0.0009, near-empty — corner-median of noise
≈ grey, almost nothing passes threshold).

Diagnosis (descriptive, no reweighting — weights were protocol-fixed
equal): masked palette is the only component that strongly separates
anchor-breaking decoys (0.59–0.88), but equal-weight averaging dilutes
it with spatial/shape/edge components that are ≈0 for same-structure
decoys (e.g. hue180: palette 0.841, other components ≤0.005, combined
0.213). Pose proportions are large and noisy on genuine images
(0.105–0.745) and missing on all anchor-breaking decoys (renormalised
away), inflating genuine distances relative to decoys. Other-avatar
decoys (0.090–0.199) sit closer than most genuine queries — foreground
masking did not fix the race-5 other-avatar failure; it worsened it
(AUROC 0.321 < chance). Foreground-masked hand-crafted moments, at
equal weights, are not an identity descriptor on this set.

## Hand gate ground truth — valid pass, all planted defects fail

Synthetic hands with KNOWN landmarks (race-5 `make_synthetic_hand`,
stage-3 PHALANX proportions). Race-6 gate = race-5 criteria a–g plus
new chirality criterion h (signed cross z of index-MCP−wrist ×
little-MCP−wrist must match handedness label; synthetic convention
y-up/palm-facing — see bounds).

| case | verdict | failed criterion |
|---|---|---|
| valid_right | pass_bounded | — |
| valid_left (mirrored geometry, Left label) | pass_bounded | — |
| defect_merged_fingers (index tip = middle tip) | fail | g tip separation |
| defect_elongated_finger_2p5x (middle ×2.5) | fail | e middle/palm = 2.52 ∉ [0.4,1.8] |
| defect_reversed_joint_hyperextension (tip folded back) | fail | f min interior angle 0.0° < 60° |
| defect_extra_long_phalanx_ratio (index .082/.004/.004, total unchanged) | fail | d phalanx fraction factor 7.0 > 2.0 |
| defect_missing_finger_collapsed (little → MCP) | fail | c zero segment lengths |
| defect_mirrored_handedness (mirrored, labelled Right) | fail | h chirality (race-5 gate alone passes this) |

Counts: valid pass **2/2**, defect fail **6/6**, each defect failing
exactly its planted criterion. Controls: blank and noise images →
MediaPipe 0 hands → `not_established` / `not_established` (never
counted correct). Finger-count claim only from landmark geometry,
not image.

## Rendered synthetic hand images → MediaPipe detection 0/8

8 flat renders from known landmarks (Right/Left × rotation
−25°/0°/+25°, plus 0.7-scale pair; skin-tone palm polygon + thick
finger lines on near-white, `examples/race6/generated/render_*.png`):
**0/8 detected**, landmark accuracy UNKNOWN (undetected). Flat
synthetic renders are outside the hand landmarker’s effective domain
on this attempt; no render restyling after scoring (that would be
tuning). This bounds the render path only — it says nothing about
detection on painted avatar hands (race-5: 5 hands detected across
8 genuine images).

## Bounds

- Likeness UNKNOWN: separation/non-separation on 7 vs 9 in-family
  images is not same-girl identity proof.
- Corner-colour mask heuristic fails when subject touches corners,
  background is textured, or image is noise (mask 0.0009) / blank
  (fallback). Spatial/shape moments are crop- and pose-sensitive.
- Hand GT is synthetic planar geometry (z=0): counts validate gate
  criteria against planted defects, not painted-hand correctness.
- Chirality check validated on synthetic convention only; palm-vs-back
  ambiguity means it is not asserted for painted/MediaPipe hands.
- Imported Google MediaPipe models (Apache-2.0), 0 trainable-by-UAI
  parameters, imported parameter count not claimed.

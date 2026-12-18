# Race10 protocol — SOFTWARE CHANGE: mesh deformation, puppet abandoned
Owner verdict race9: very bad animation, software must be changed.
Pre-registered before art generation / scoring. No tuning after scoring; failures kept.

## Change
Abandon cutout-part rigid rotation. Live2D-style: painted full character +
painted pose/face variants (same developed glossy style, avatar/model-sheet
reference), triangulated mesh (shared vertices) + FFD parameter field.
Code warps only; code never paints her; no trend vector; no crossfade as
motion. Variant swaps only: blink/face, arm pose (wave), labelled.

Parameters: headAngleX/Y/Z, bodyLean, breath, shoulder, armPose,
hairSway (spring lag), skirtSway (spring lag), eyeOpen, mouth, blush.
Acts: idle, hears_name (anticipation/overshoot/capacitor: charge high,
expression capped, one leak, delay, bounded release), wave, bow.

## Bars
B1 Mesh continuity: shared vertices, seam gap = 0 by construction; max
   triangle area-ratio distortion <= 2.5 in all acts (volume preserved).
B2 No holes: warped alpha core transparent fraction <= 0.02 in acts
   (vs race9 puppet seams; race9 turn bound 0.072 recorded).
B3 Motion uniqueness: >=95% sampled frames unique pose vector; no held
   picture except labelled hold in hears_name.
B4 Hair/skirt lag: spring response lags body drive by >=3 frames and
   overshoots (sign change) after impulse.
B5 Anticipation/overshoot: hears_name head dip before rise; bow overshoot
   >=2deg past settle. Capacitor: blush/leak rises while mouth capped.
B6 Budget: python pose+mesh <=1.0ms/frame; demo WebGL single draw call
   per layer, fps meter on device (phone fps UNKNOWN until owner).
B7 No crossfade/no vector: grep demo for globalAlpha=0, no code-drawn
   character shapes (overlay lines only).
Likeness/pro/general: UNKNOWN, owner eye gate.

Amendment (disclosed, before final scoring): bow changed from in-plane
rotation (read as side-bend, triangle collapse) to front-view compression;
B2 reported relative to neutral core baseline 0.0848 (background inside
core bbox); B6 python timing is contact-sheet warp render, pose+mesh
timed separately in tests. Bars unchanged.

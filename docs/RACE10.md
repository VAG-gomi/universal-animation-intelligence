# Race10 — SOFTWARE CHANGE: Live2D-style mesh deformation
Owner verdict race9: "Very bad animation, software must be changed."
Cutout-part rigid-rotation puppet ABANDONED.

## Built
- Artist (image model, avatar + model-sheet-v1 reference, chroma magenta):
  painted full-body neutral, painted wave pose variant (right arm raised,
  left fist at chin), face expression sheet (open/closed/speaking/startled)
  in developed glossy cel style. Source: examples/race10/source/,
  keyed textures examples/race10/tex/{neutral,wave,face}.png.
- Engine src/uai/race10/engine.py: 20x30 grid, 651 shared vertices,
  1200 triangles, FFD parameter field: headX/Y/Z, bodyLean, breath,
  shoulder, bow (front compression), hairSway/skirtSway springs,
  eyeOpen (eye-band squash), mouth (band stretch), waveArm oscillation.
  Code warps only, never paints her. Variant swap only wave arm pose,
  labelled. No crossfade, no trend vector.
- Acts idle/hears_name/wave/bow @60fps. hears_name capacitor: dip
  anticipation, shoulder leak + blush rise while mouth capped, delayed
  soft release. Bow overshoot to 40 then settle.
- Demo examples/race10/demo.html (809KB): WebGL single drawElements per
  frame, act buttons, play/step/scrub, silhouette uniform, skeleton
  overlay, fps + pose/draw ms HUD, live parameter readout.

## Bars (protocol RACE10_PROTOCOL.md, sha 7aabc424…, 1 disclosed amendment)
- B1 PASS max triangle area ratio 2.47 (bar 2.5), seam gap 0 by shared
  vertices (race9 puppet had part seams + turn core bound 0.072).
- B2 FAIL kept: bow core transparent +0.0427 over neutral baseline
  (bar 0.02); other acts <=0.0081.
- B3 PASS uniqueness >=0.992.
- B4 PASS spring lag 8 frames, overshoot sign change.
- B5 PASS dip-then-rise, bow max 40, blush before mouth release.
- B6 PASS python pose+mesh 0.478ms/frame (numpy); phone fps UNKNOWN.
- B7 PASS grep globalAlpha=0, one drawElements.
Tests: race10 8 OK; full discover 206 ran with 2 pre-existing
mediapipe-venv import errors (test_continuation/test_perception).

## Honest bounds
Single-layer mesh: arms cannot articulate except wave variant swap;
bow is front compression (reads shrink/head-down, not true 3D bow);
face sheet painted but not yet composited (blink/mouth are mesh bands);
hair/skirt sway is field displacement, not strand simulation;
python contact sheet shows PIL paste grid seams — WebGL demo shared
mesh has none. Likeness/pro/general UNKNOWN, owner eye + phone fps gates.

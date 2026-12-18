# Race36 identity/anatomy removed, warp-only LOCO acting
Owner ruling 2026-12-17: "let remove identify/anatomy it is
making everything more worse". Protocol RACE36_PROTOCOL.md
sha a47e83ef, registered before scoring. Code
src/uai/race36/run.py; construction race35 warp kept.

## Removal recorded
Identity gate and anatomy gate are OUT of the construction loop:
not imported, not called, nothing rejects/shrinks/reshapes
output. Grep audit B5 PASS (identity_gate/descriptor/mediapipe/
pose/hand/anatomy hits = 0 in race36 code outside the banned
list itself). Identity/anatomy/likeness NOT evaluated in race36;
likeness UNKNOWN, owner eyes only. Race35 gate code remains on
disk as history, unused by race36.

## LOCO acting (5 folds, seed 0-2, generate 3-62, warp only)
Mean MAE / spacing ratio / spacing corr / boundary16:
- main retrieved-drive warp: 29.65 / 2.33 / 0.03 / 1.022
- mean-flow warp: 27.43 / 1.65 / 0.09 / 1.023
- own-velocity warp: 50.06 / 0.88 / -0.04 / 0.996
- copy: 22.13 / 0 / - / 1.099; actual boundary 1.061
Bars: B1 MAE<copy FAIL, B2 ratio in [0.5,1.5] FAIL (2.33,
over-moving), B3 corr>0.5 FAIL, B4 boundary PASS (no ghost
breaking: 1.022 <= actual 1.061+0.05), B5 removal audit PASS.
Step3 FAIL stands, step4 not run. No arm promoted after scoring.

## Honest reading
Removal worked mechanically and warp no-ghost holds (her own
pixels move, boundary at/below actual, no additive ghost). But
acting unseen is still wrong and now over-moving instead of
frozen: retrieved drive velocity cos only 0.03-0.12, idle and
working retrieved milestone segments (spacing ratio 3.9 / 5.1,
body leaning/hair flying in mid panel), milestone/waking
retrieved too-quiet drives. Removing the gates did not create
correct acting; it removed the thing that was rejecting/shrinking
wrong acting. The remaining failure is drive/acting generation
for unseen loops, same root as race31-35, now visible without
gate interference. Next honest step unchanged: drive that
matches unseen acting with spacing budget protected, re-register
bars. Owner verdict UNJUDGED.
Video actual|main warp|copy idle 60f/24fps 1440x480 ffprobe
verified. Tests race35+36 7 OK. Runtime 134s.

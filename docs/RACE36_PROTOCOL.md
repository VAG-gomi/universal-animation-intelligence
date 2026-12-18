# Race36 protocol — remove identity/anatomy, warp-only LOCO acting
Registered before scoring. Owner ruling 2026-12-17: "let remove
identify/anatomy it is making everything more worse".

## Removal (the change under test)
- No identity gate, no anatomy gate, no descriptor, no pose/hand
  detection anywhere in race36 code or loop (grep-audited, B5).
  Race35 identity_gate.py is not imported, not called, not
  consulted. Nothing rejects, shrinks, or reshapes construction
  for identity/anatomy reasons.
- Identity/anatomy are therefore NOT evaluated in race36 and no
  identity/anatomy/likeness claim is made. Likeness UNKNOWN,
  owner eyes only. Removal is recorded, not hidden: if acting
  improves, it is not because a gate rescued it; if it breaks,
  no gate will catch it — that trade is the owner's ruling.

## Construction kept: warp, no ghost
Generated panel = seed panel (panel 2) own pixels resampled by a
smoothed block-flow displacement field (race35 construction.py).
No additive delta of another video. No external intelligence.

## LOCO acting test
5 avatar loops, each held out once. Seed context panels 0-2,
generate panels 3-62 (HORIZON 60). Held loop panels beyond seed
used only for scoring.
Arms (all warp, all gate-free):
- main retrieved-drive: segment in other 4 loops whose first-step
  pixel-delta cosine best matches seed velocity
  ((P2-P1)+0.5*(P1-P0)); drive flow = flow(segment start ->
  segment panel t). Motion retrieval only, no identity.
- mean-flow ablation: mean of other 4 loops' flow fields
  (their panel 2 -> panel t), warp by mean field.
- own-velocity ablation: flow(P1->P2) continued with cumulative
  damping 0.95^k, k=0..t. No other loop used.
- copy baseline: seed panel repeated.
Metrics per fold/arm: MAE vs actual, spacing ratio (median
frame-diff vs actual), spacing corr. Boundary16 gradient ratio
reported as diagnostic only (breaking check), never a gate.

## Bars (main arm, mean over 5 folds)
B1 MAE < copy MAE. B2 spacing ratio in [0.5, 1.5].
B3 spacing corr > 0.5. B4 boundary16 <= actual + 0.05.
B5 removal audit: race36 code grep-clean of identity_gate,
descriptor, mediapipe, pose, hand, anatomy (imports/calls).
Step3 pass only if B1+B2+B3. Failures kept, no tuning after
scoring, no arm promoted after seeing results.
Video: idle actual | main warp | copy, 60f/24fps.

# Verifier handoff — Reel-Character Avatar (protocol frozen, no build/score)

**Frozen**: `docs/REEL_CHARACTER_PROTOCOL.md`, before builder.
This handoff builds nothing and scores nothing.

## Ledger (trace wrong section, never zero)
Carried: Step-5 executive PASS (choosing only), hello=greeting-
wave alias, abstain dance/sit, burned practise sections;
traditional-3D stands — XYZ volume (depth/H 0.226, side/front
0.558), joint rotation, hello/walk/bow directions recomputed.
Wrong sections only: (1) rigid mannequin, 0 skins, detachment,
240/240/234 interpenetration lint errors; (2) generic blank
likeness, no reference anchors; (3) procedural animation —
frozen walk arms, no bob/knees/anticipation/arcs/follow-through,
0.040 m loop drift. Prior FAILs stay; only proof score resets.

## Bars frozen (summary — protocol text governs)
- **Likeness anchors L1–L10** vs reference declared+hashed
  *before* modelling (no reference → NOT ESTABLISHED, no pass):
  proportions/hair/face/cardigan/skirt geometry within stated
  H-unit tolerances, colours ΔE00 ≤ 12, plaid periodicity if in
  reference, front silhouette IoU ≥ 0.80, palette match,
  front/back content difference, anti-front-shell depth bars.
  Anchor pass ≠ likeness. Non-reference surfaces labelled
  INVENTED, provenance < 100%.
- **Skin S1–S8**: skin + JOINTS_0/WEIGHTS_0 on all vertices,
  ≥15-bone hierarchy, weights normalised 1±1e-4, ≤4 influences,
  ≥25% blended vertices in each joint band (anti rigid-snap)
  with ≥0.9 dominant core (anti-dilution), smooth weight
  gradients, edge-stretch p95 ≤1.35×, detachment gap ≤0.01 H
  (hand/head/foot probed), interpenetration 0 outside pre-
  declared allowlist (depth ≤0.01 H), volume 0.85–1.15×,
  analytic FK+LBS recomputation ≤1e-4 H.
- **Animator T/A/F + semantics**, per word, never pooled:
  ease peak/mean ≥1.4, no pops, loop/settle ≤0.01 H; hand/head
  arc deviation ≥0.04× chord; anticipation counter-move
  ≥0.01 H/3° for 2–8 frames; follow-through secondary lag
  2–10 frames with decaying overshoot; hello wave ≥3 reversals
  with varied amplitude; walk knee ≥15°, arm counter-swing
  ≥10°, root bob ≥0.01 H at 2× cycle, foot-plant anti-skate;
  bow pitch ≥25°, hold ≥4 frames, recovery overshoot ≤5°.
  Hand-keyframed clips declared = no recorded-section credit.
- **Controls**: freeze / shuffle / wrong-word FAIL; linear-
  timing and straight-arc ablations must FAIL animator bars;
  rigid-snap + shuffled-weights + bone-disabled must FAIL
  S-bars; reference-swap + generic-mannequin must FAIL L-bars;
  flattened mesh FAILs depth; dance/sit/no-plan abstain;
  determinism hashes; measurer calibration 0.90–1.10.
- **Artifact**: GLB with skin+hierarchy+3 clips, manifest
  (reference hashes, invented surfaces, allowlist, frozen
  camera, fps/durations, licences), z-buffer perspective
  renders + turntable + per-word video, raw JSON. Independent
  non-builder recomputation; builder checker alone = demo.
- **Amendment named**: front-back silhouette IoU (old FAIL
  0.954 vs ≤0.90) now reported-only, replaced by L9 content
  difference — long-hair silhouettes legitimately match.
  Old FAIL stays on old ledger.

## Ceiling / caps
Max 2 build iterations, then stop with culprit named.
Best possible verdict: PASS-practise-reel-character.
**Owner eye UNJUDGED, likeness UNKNOWN, not acting, no
Step 7** — eye can cap/fail, never rescue. Forever-2D scoped
lift (internal 3D, 2D render) still awaits owner confirmation;
Sculta GPL external-tool only, spec-text licence flag stands.

## Builder obligations before starting
Declare+hash reference set, camera, fps/durations, contact
allowlist, joint bands, secondary follow-through elements,
keyframe provenance (recorded-traced vs hand/procedural).
Anything declared after seeing numbers = new protocol.

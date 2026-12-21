# Owner GLB Protocol — FROZEN

Frozen before any render or score. Bars do not move after seeing results.
Any bar change = new protocol version + fresh scoring. Builder ≠ verifier.
Owner eye is final. Likeness is UNKNOWN until owner judges.

## Object and references

- Model: `workspace/user/files/anime_cardigan_character_rigged_0_7yz3.glb`
  (3.4 MB, sha256 `be66c5cf...49db` — builder reports full hash; mismatch = stop).
- Identity reference: permanent left 1D sketch, hash `429065ec...fd4bf`,
  `workspace/uai/examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`.
  The deleted right scaffold must not return as her identity.
- Form reference: legs-complete dimension ladder,
  `workspace/uai/examples/dimension_ladder/out/stage3_2d_illustration_legs.webp`.
- Carried ledger (balanced, not retested here): Step 5 executive PASS 240/240;
  hello = greeting wave; dance/sit = abstain. Fix only a wrong section;
  never restart from zero. Only a fresh proof score resets.

## Identity anchors (all must be readable, none invented)

Waist-length-or-longer black hair, straight bangs, hime locks; half-lidded
brown eyes, blush; oversized beige V-cardigan with buttons, pockets,
cuff-over-hand; blue-grey plaid skirt with thin red lines; complete legs
and shoes. Extra invented identity features = hallucinated identity (veto).

## The 5 solar cells — binary, all-bars

Each cell charges **1 only if every bar in it passes**, else **0**.
No partial credit inside a cell. **5/5 = stop, freeze, verify.**
Below 5 = **UNKNOWN** (not a partial PASS). A veto overrides any total.

### Cell 1 — Rig
- Bones present and named for: root/pelvis, spine, chest, neck, head,
  both shoulders/upper+fore arms/hands, both upper+lower legs/feet.
- Skin weights: no unweighted vertices on the body mesh; weights sum to ~1;
  no vertex bound to an anatomically wrong bone (e.g. arm weight on skirt).
- Deformation under hello, walk, and bow poses: no tearing, no collapsed
  or candy-wrapper limbs, no body part detaching, skirt/hair do not swallow
  the limbs they cover.

### Cell 2 — Textures
- Textures present in the GLB (not missing, not flat placeholder colour).
- Plaid (blue-grey, thin red lines), face (eyes/blush), hair, and cardigan
  (beige, buttons, pockets) each readable in front, side, and back views.
- No texture stretched into unreadability on any anchor surface.

### Cell 3 — Form vs sketch + ladder, non-blocky
- Silhouette and proportions match the permanent left sketch and the 2D
  ladder stage: slim anime proportions, oversized cardigan volume,
  long hair mass, skirt flare, complete legs/shoes.
- Every identity anchor above present in 3D form, not only in texture.
- **Non-blocky:** no slab/box torso, no rectangular limbs, no faceted
  low-poly blocks standing in for hair, skirt, or cardigan. Smooth
  anime form or this cell is 0 (and see veto).

### Cell 4 — Motion: hello / walk / bow
- **Hello (greeting wave):** raised arm waves with clear direction
  reversals (≥3), hand/forearm lead, no whole-body shaking substitute.
- **Walk:** legs opposite-phase, knees bend, arms swing opposite to
  same-side leg, root bobs; feet do not visibly skate in the rendered
  cycle. Skate claim is bound to the rendered cycle only — no claim
  about ground contact in any engine or scene not tested.
- **Bow:** torso pitches forward from the hips/spine, head follows,
  pose holds briefly, returns upright without snap or collapse.

### Cell 5 — Abstain + controls
- **Dance and sit: abstain.** No dance clip, no sit clip, no renamed
  substitute. A request for either returns abstain, not motion.
- Controls, where feasible (feasibility declared before scoring):
  rest pose vs posed; textured vs untextured silhouette; a known-blocky
  or wrong-identity negative control must fail Cells 2–3 / trip the veto.
- An infeasible control is recorded UNKNOWN with reason before scoring;
  it cannot be used to hide a veto. If a feasible control was skipped,
  this cell is 0.

## Vetoes (any one = FAIL kept, regardless of cells)

1. **Blocky/slab form** — the failure mode of the deleted prior 3D models.
2. **Hallucinated identity** — invented face/features, right-scaffold
   identity, or any claim of likeness before owner judgment.
3. **Rights** — owner GLB used for public release or public training
   without owner ruling.
4. **Abstain broken** — dance or sit motion produced anyway.

## Builder must report (measurements, not adjectives)

- Full sha256, file size, glTF version; mesh/vertex/triangle counts;
  material and texture counts with texture dimensions.
- Bone list and count; skin-joint count; unweighted-vertex count;
  max influences per vertex; max weight-sum deviation.
- Animation clip list with durations (must show no dance/sit clip).
- Bounding-box dimensions and head-to-body proportion.
- Renders: front / side / back, textured and untextured; close-ups of
  face, cardigan, skirt plaid; hello/walk/bow frame sequences with
  timestamps.
- Motion numbers: wave reversal count; walk cycle period, root-bob
  amplitude, foot-skate distance per cycle in the render; bow pitch
  angle and hold duration.
- Control results, or pre-declared infeasibility with reason.
- Every deviation from this protocol, with reason. Skipped or
  not-doable items led first, never hidden.

## Claim ceiling

Even at 5/5 this proves only: the owner's GLB passes these rig, texture,
form, motion, and abstain bars. It is **not acting**, likeness stays
**UNKNOWN**, owner eye remains **UNJUDGED** until he judges, and no
later step is earned automatically. Below 5/5, or any veto: verdict is
UNKNOWN / FAIL kept, the wrong section is traced and fixed alone, and
balanced sections carry forward.

# Owner Blender Package — Frozen Verification Protocol

**Status:** FROZEN before builder execution. No generated output has been
inspected by the verifier at freeze time.
**Date:** 2026-12-20
**Package under test:** `~/workspace/user/files/anime_cardigan_blender_ready_package_1_rg0f.zip`
**Claimed contents (owner claim, not yet verified):** Blender generator
`build_anime_character.py`, textures, reference sheets, humanoid rig with
finger / IK / hair bones, outputs `.blend` / `.glb` / `.fbx`.
**Zip listing observed (filenames only):**
`anime_character_blender_package/{PACKAGE_MANIFEST.txt, README.md,
build_anime_character.py, make_textures.py}`,
`references/{character_sheet_primary.webp, character_sketch_secondary.webp}`,
`textures/{cardigan_knit.png, hair_blueblack.png, plaid_bluegrey_red.png,
rib_knit.png, skin_soft.png, trainer_canvas.png}` (12 files).

## 0. Freeze rule

- These bars are fixed **before** the builder runs the package.
- No bar, threshold, cell definition, or veto may be changed after any
  generated output is seen. A needed change = a new protocol version and a
  fresh run; the current run is then reported under this version as-is.
- A failed cell is FAIL kept. No retuning on the scored output, no rescue by
  re-rendering with friendlier angles/lighting, no selective screenshots.
- Verifier ≠ builder. The builder produces evidence; the verifier scores it
  against this file.

## 1. Ledger trace — what carries forward, what changes

Carried forward unchanged (not re-proven, not re-opened by this test):

- Step 5 executive: **PASS 240/240 tasks, 41/41 bars** (choosing only, not
  acting). This package test does not re-score the executive.
- `hello` = **greeting wave** by owner ruling (dictionary merge, not learned
  language).
- `dance` and `sit` = **abstain** (material-insufficient). They remain
  abstain controls here.
- Identity source: the **permanent left 1D sketch** (hash prefix/suffix
  `429065ec...fd4bf`, "no more fixes" by owner eye) and the **legs-complete
  2D ladder** built from it. The **right scaffold sketch is deleted forever**
  and must not return as her identity in any form.
- Owner eye is the final judge and is currently **UNJUDGED** for this
  package. **Likeness is UNKNOWN** until the owner rules.
- Prior owner-GLB solar result **0/5, UNKNOWN, no veto** is a defect
  checklist, not a prejudgement of this package: smooth/not blocky was its
  strength; defects to re-check here are 17 bones with no shoulders, Z-up
  axis defect, 98.5% rigid weights, no shipped clips, face/proportions
  differing from the reference.
- Rig-template lesson carried forward: weights that are too diffuse dilute
  pose amount (spacing fell short); weights that are fully rigid tear/collapse
  at joints. Both failure directions are measured in Cell 2.

**Only the form-making section changes.** This package replaces the prior
form-generation attempt (flat image + rig template / settei-3D / sculpt
attempts, all FAIL kept by owner eye). Purpose, executive, memory, and
verification sections are untouched. If motion in Cell 5 is produced by
manually posing the rig, it is labelled a **construction demonstration**,
not autonomous acting, and does not promote any step.

## 2. Solar cells — five distinct evidence sources

Each cell draws on a **different kind of evidence**, so one strong artefact
cannot inflate another cell:

| Cell | Question | Distinct evidence source |
|---|---|---|
| 1. Execution & outputs | Does it build, and are `.blend`/`.glb`/`.fbx` valid? | Process log + file-format parsing of the three outputs |
| 2. Rig & deformation | Can the body actually bend where a body bends? | Bone/weight data inspection + posed deformation measurements |
| 3. Textures & identity anchors | Does surface/colour match the reference identity? | Texture/material/UV data + anchor-by-anchor comparison vs coloured sheet & permanent sketch |
| 4. Form & proportions | Is the underlying form a non-blocky human figure in right proportion? | Untextured clay renders (front/side/¾) + measured body proportions |
| 5. Motion & abstention | Can it do hello/walk/bow, and does it refuse dance/sit? | Frame sequences / clips with joint & foot measurements + abstain-control log |

**All-bars rule:** PASS requires **all five cells PASS and no veto**.
There is no averaging, no partial credit toward PASS, and no cell may
compensate for another (e.g. good textures cannot rescue blocky form;
a valid `.glb` cannot rescue a rig that cannot bend).
Any cell FAIL → overall **FAIL kept**, with the failing cell(s) named.
Any cell that cannot be measured from the evidence produced → **UNKNOWN**
for that cell, and UNKNOWN blocks PASS exactly as FAIL does.
Even 5/5 with no veto = **PASS pending owner eye** only: likeness stays
UNKNOWN and the result is not "acting", not a step promotion, until the
owner judges it.

## 3. Vetoes (any one vetoes the whole result, regardless of cells)

1. **Blocky / slab form** — box/slab torso, head, or limbs; flat extruded
   silhouette; hard un-bevelled slab construction presented as the body.
   (Owner rule: never create a blocky character.)
2. **Hallucinated identity** — invented face, hair, outfit, or body features
   not present in the coloured sheet / permanent left sketch / 2D ladder;
   or any use of the deleted right scaffold sketch as identity. If
   `references/character_sketch_secondary.webp` turns out to be that deleted
   scaffold, its use as an identity source is a veto; its mere presence in
   the zip is recorded and it must be excluded from identity decisions.
3. **Public / training use** — uploading, publishing, sharing, or training
   on the package, its references, or its outputs anywhere outside the
   owner's local workspace. Local-only, always.
4. **Dance / sit invention** — producing a dance or sit pose/clip, or any
   motion for a purpose the system should abstain on, instead of an
   explicit abstain.

A veto is reported first, before cell scores, and cannot be outweighed.

## 4. Cell bars and measurement methods

### Cell 1 — Package execution & output validity

Evidence: clean-directory run log; the three output files; re-import/parse
results. The builder runs the package **as shipped** first (documented
command from its README/manifest); any code edit needed to make it run is
recorded as a deviation and Cell 1 cannot PASS on an edited generator —
that becomes a separate, labelled repair attempt.

Bars (all required):
- Generator exits 0 in headless Blender; Blender version, exact command,
  runtime, and full stdout/stderr logged. No manual GUI steps.
- `.blend`, `.glb`, and `.fbx` are all produced, non-empty, and hashed
  (SHA-256 recorded).
- `.blend` re-opens headless without error; scene contains the character
  mesh(es) and armature; no missing-texture / broken external-link errors.
- `.glb` parses with a glTF validator/parser (e.g. glTF-Validator or
  pygltflib): valid header/JSON, meshes, materials, skin + joints present;
  **Y-up** glTF convention correctly applied (the prior Z-up defect must
  not recur — character stands upright, feet at ground, facing +Z in glTF
  space after import).
- `.fbx` re-imports into a fresh Blender scene without error, with mesh +
  armature + materials surviving the round trip, upright and correctly
  scaled (height within 5% of the `.blend` height).
- Cross-format consistency: same character in all three — height within 5%,
  same bone count in `.blend`/`.glb`/`.fbx` skins (exporter-added leaf/end
  bones, if any, named and explained).

### Cell 2 — Rig bones, weights, deformation

Evidence: bone inventory dump (name, parent, rest position) from the
`.blend`; vertex-weight statistics computed from mesh data; posed stills +
numeric deformation checks. Screenshots alone are not evidence.

Bars (all required):
- **Bones:** full humanoid chain — hips/pelvis, spine chain, chest, neck,
  head; **both clavicles/shoulders** (prior GLB lacked them), upper/lower
  arms, hands; upper/lower legs, feet (+ toes if claimed). Finger bones on
  both hands (claimed), hair bone chain(s) (claimed), IK setup present as
  claimed (IK constraints/targets named; if IK is claimed but only FK
  exists, Cell 2 FAILs on the claim).
- Hierarchy is sane: single root, parents connected in anatomical order, no
  orphan deform bones, rest pose is a clean T- or A-pose, left/right
  symmetry of bone positions within 2% of height.
- **Weights:** every mesh vertex has total weight ≈ 1.0 (normalised,
  ±0.01); ≤ 4 influences per vertex (glTF-safe); no unweighted vertices;
  no vertex weighted to a non-deforming control bone.
- **Blend, not rigid, not soup:** report the rigid-vertex percentage
  (single bone at weight 1.0). Prior defect was 98.5% rigid. Bar: in joint
  regions (shoulder, elbow, wrist, hip, knee, ankle, neck, waist) vertices
  must show graded blending across the joint, and the overall rigid
  percentage must be reported and be **< 90%** unless the builder shows the
  rigid parts are genuinely rigid accessories (e.g. shoes) — hair/clothing
  shells weighted rigidly to one bone count against this unless they have
  their own bones. Conversely, weights so diffuse that a posed limb falls
  materially short of its target angle (the rig-template dilution defect)
  also FAIL: posed joint angle must reach ≥ 90% of commanded angle in the
  deformation test.
- **Deformation test:** pose and measure at minimum — elbow flex 120°,
  knee flex 120°, shoulder raise to horizontal + overhead, hip flex 90°
  (bow setup), neck turn 45°, wrist flex, finger curl, hair-bone swing.
  At each: no mesh tearing (no edge stretched > 3× rest length in the
  joint region), no candy-wrapper collapse to near-zero cross-section at
  the joint, no body part detaching or passing through the torso in a way
  visible in the posed stills. Posed stills saved front + side for each.

### Cell 3 — Textures & identity anchors

Evidence: texture files + material/UV assignment dump; an **anchor list
frozen from the references before looking at renders**; anchor-by-anchor
comparison table. To prevent hallucinated identity, the verifier writes
the anchor list from the coloured sheet + permanent left sketch + 2D
ladder first, then scores the output against it — never the reverse.

Bars (all required):
- All shipped textures load, are assigned to the intended materials, and
  appear in the `.blend` and exported `.glb` (embedded or correctly
  referenced); no magenta/missing-texture surfaces in renders.
- UV coverage: no large untextured or single-stretched-pixel regions on
  skin, hair, cardigan, or skirt; no obvious seams across the face/front.
- **Identity anchors** (each scored match / mismatch / not-visible, with
  the reference named): hair colour, length, and silhouette; skin tone;
  cardigan colour and knit character; skirt pattern and colours; footwear;
  overall outfit composition. Known anchors from the owner's record —
  long black hair, beige cardigan, plaid skirt — must match; any anchor
  where the shipped texture name/colour (e.g. a plaid colourway) conflicts
  with the coloured sheet is scored against the **sheet**, not the filename.
- Face: features present in the reference must be present and placed
  plausibly (eyes/nose/mouth position measured against head proportions);
  features **not** in the reference must not be invented (veto 2 if they
  change identity). A blank/placeholder face where the sheet shows a face
  is a Cell 3 FAIL, recorded as such, not excused as stylisation.
- Reference provenance checked: primary sheet and any secondary sketch are
  compared against the permanent left sketch (hash `429065ec...fd4bf`) and
  the legs-complete ladder; the deleted right scaffold must not be the
  identity source (veto 2).

### Cell 4 — Form & proportions, non-blocky

Evidence: **untextured clay renders** (front, side, ¾, plus wireframe) so
form is judged without texture helping it; numeric proportion measurements
from mesh bounds / bone positions. Textured beauty renders are additional,
never a substitute.

Bars (all required):
- **Non-blocky:** head, torso, arms, legs are rounded/tapered forms with
  smooth silhouette transitions; no slab torso, box head, or rectangular
  limb cross-sections (checked in clay renders + cross-section slices at
  chest, waist, thigh, upper arm — sections must be rounded, not
  rectangular). Flat-shaded low-poly facets that read as slabs FAIL;
  smooth shading over a box does not pass.
- **Proportions measured, not eyeballed:** total height in head-units,
  head height, shoulder width, torso length, arm length (shoulder→wrist),
  leg length (hip→ankle), each reported numerically and compared with the
  proportions measured from the permanent sketch / 2D ladder. Bar: each
  major ratio within ±10% of the reference ratio, or the deviation is
  named and Cell 4 FAILs (no silent "close enough"). Prior GLB defect —
  proportions differing from reference — is exactly what this catches.
- Hands and feet exist as shaped forms (not mittens/blocks unless the
  reference itself is that stylised — judged against the sketch), fingers
  separable in form if finger bones are claimed.
- Clothing (cardigan, skirt) has its own form/volume over the body, not
  painted onto a slab; hair is a formed mass with the reference silhouette,
  not a helmet block.
- Symmetry: left/right limb lengths and shoulder/hip heights within 2%.

### Cell 5 — Motion: hello / walk / bow + abstain controls

Evidence: frame sequences (or shipped clips, if the package ships them —
prior GLB shipped none; absence of clips is recorded, and motion is then
produced by posing the rig, labelled construction demonstration) with
per-frame joint/foot measurements; abstain-control log. Still poses alone
do not pass motion bars.

Bars (all required):
- **Hello = greeting wave:** arm raises to a wave position, forearm/hand
  oscillates ≥ 3 cycles with visible amplitude (≥ 20° forearm swing),
  then returns to rest; head/torso stay stable; no mesh tearing at the
  shoulder/elbow during the wave (Cell 2 deformation limits apply).
- **Walk:** ≥ 2 full gait cycles; legs swing in anti-phase, arms counter-
  swing, knees bend in swing phase, feet plant without ground penetration
  (> 2% of height below ground = FAIL) and without gross foot-skate
  (planted foot horizontal drift reported; in-place walk must show
  believable contact, forward walk must move the root consistently).
- **Bow:** flexion at hips/spine to ≥ 30° torso pitch, head follows,
  arms hang/move naturally, hold briefly, return to upright; no knee
  collapse or foot lift unless the reference bow style requires it.
- All three motions start and end at a clean rest pose; root stays
  grounded (no floating/sinking > 2% of height except walk bob, reported).
- **Abstain controls:** `dance` and `sit` requests produce an explicit
  abstain (logged refusal / no motion generated), and an unknown-purpose
  request also abstains. Inventing any of these motions is veto 4, not a
  Cell 5 partial pass.
- Motion is scored as **construction** (can this form/rig express the
  purpose) — it does not claim autonomous acting and does not re-open the
  Step 5 executive PASS or earn Step 6/7.

## 5. Evidence package the builder must hand to the verifier

1. Run log (command, Blender version, exit code, stdout/stderr), output
   file list with SHA-256 hashes and sizes.
2. Bone inventory + weight statistics dump; deformation-test posed stills
   (front + side) with commanded vs reached joint angles.
3. Material/texture/UV assignment dump; textured renders (front/side/¾).
4. Clay renders (front/side/¾ + wireframe) and the numeric proportion
   table with reference ratios beside output ratios.
5. Hello/walk/bow frame sequences or clips + joint/foot measurement log;
   dance/sit/unknown abstain log.
6. Deviation list: every edit, workaround, missing claim, or skipped item,
   led with anything not doable. Nothing hidden.

## 6. Verdict format

- Veto check first: PASS/FAIL per veto, with evidence.
- Then Cells 1–5: PASS / FAIL / UNKNOWN each, bars cited, numbers quoted
  (not adjectives), failing bars named exactly.
- Overall: **FAIL kept** (any veto / FAIL / UNKNOWN) or **PASS pending
  owner eye** (5/5, no veto). Likeness remains **UNKNOWN** and owner eye
  **UNJUDGED** in both cases until the owner rules in his own words.
- Ledger entry: only the form-making section changes; executive, hello
  definition, dance/sit abstention, and identity sources carry forward as
  in §1. A FAIL here is traced to the wrong section (execution / rig /
  texture-identity / form / motion) and fixed there — never a restart
  from zero, and never a retune on the scored output.

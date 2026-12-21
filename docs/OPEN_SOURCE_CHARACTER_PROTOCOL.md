# Open-Source Game-Ready Anime Character Protocol — FROZEN

Frozen by the verifier **before any builder result, render, download
inspection, or score is seen**. Bars do not move after seeing results.
Any bar change = new protocol version + fresh scoring of every cell.
Builder ≠ verifier. Owner eye is final and remains **UNJUDGED**.

Plain card: test whether one downloaded open-source anime character is
genuinely game-ready — licence clean, mesh optimised, rig and face
usable, deforming without collapse, able to carry authored
hello/walk/bow clips in realtime — or whether the listing claims
collapse under measurement. This builds no identity and claims no
acting.

## 1. Ledger carried forward (never from zero)

- **Step 5 executive PASS 240/240** (choosing only) is the balanced
  starting ledger. It is carried, not retested and not re-earned here.
- **hello = greeting wave** (owner ruling). **dance / sit = abstain.**
- Prior Step 6 / rig-template / full-avatar FAILs stay in the ledger.
  This test does not erase, rescue, or re-score them.
- `ledger_trace_fix`: on failure, trace the wrong section
  accounting-style, fix only that section starting from the best
  ledger, carry all knowledge and code forward, never restart from
  zero. Only a fresh proof score resets, because seen answers cannot
  prove again.
- **No pooling, anywhere:** no averaging across cells, words, joints,
  meshes, blendshapes, clips, controls, or fps runs to offset a
  failure. Every bar below is judged on its own unit. A strong walk
  cannot rescue a failed bow; a good face cannot rescue a bad rig.

## 2. Candidate and identity law

- Candidate as claimed (unverified until §4 Cell 1 passes):
  **Broadside2037, CC0, GLB, 67 bones, 17 expressions,
  9,000–14,000 triangles.** Every number in that sentence is a claim
  to be measured, not a fact this protocol asserts.
- The downloaded character is **generic and is NOT her**. The
  permanent left 1D sketch is the identity reference of record, but
  it is **not** a target for this character: no recolouring,
  reshaping, renaming, or presentation may imply this model is her,
  resembles her, or substitutes for her full avatar model.
- **Likeness: UNKNOWN / not claimed. Owner eye: UNJUDGED.** No
  likeness, identity, or acting claim may be made from this test,
  at any score.
- **Never-blocky veto stands** (owner ruling): slab/box torso,
  rectangular limbs, or faceted blocks standing in for hair, skirt,
  or clothing = veto, whatever the numbers say. The deleted right
  scaffold sketch must not return as identity in any form.
- Substituting a different asset, a different version/file of the
  asset, or a second character mid-test = new protocol. The exact
  file tested is fixed by sha256 (§3) before scoring.

## 3. Freeze, provenance, and reporting rules

- This protocol's sha256 is recorded in the verifier's report to the
  parent **before** builder results are accepted. Builder reports
  the protocol hash it worked to; mismatch = stop, do not score.
- Builder must report, before any verdict: source page URL (verbatim),
  author name as shown there, asset name/version as shown there,
  download date, archive and GLB file names, file sizes, and full
  sha256 of the archive (if any) and of the exact GLB tested.
- All measurements are scripted/reproducible where a script can
  measure them; the script, its version, and its raw output are
  delivered with the report. Adjectives ("smooth", "clean",
  "game-ready") earn nothing without the number beside them.
- Renders are evidence, not decoration: front / side / back at rest,
  textured and untextured; face close-up; each joint-bend pose;
  hello/walk/bow frame sequences with timestamps. A render that
  contradicts a passing number caps the verdict at UNKNOWN until
  reconciled — numbers do not overrule visible collapse, and a
  pretty render does not overrule a failed number.
- Skipped or not-doable items are led first, never hidden. Every
  deviation from this protocol is reported with its reason.
  An unreported deviation found by the verifier = FAIL kept.
- Feasibility of any control (§4 Cell 5) is declared **before**
  scoring. An infeasible control is recorded UNKNOWN with reason
  before scoring and cannot hide a veto; a feasible control skipped
  = Cell 5 is 0.

## 4. The 5 solar cells — binary, all-bars, threshold 5

Each cell charges **1 only if every bar in it passes**, else **0**.
No partial credit inside a cell. **5/5 = stop, freeze, verify.**
Below 5 = **UNKNOWN** (not a partial PASS, not "mostly game-ready").
A veto (§5) overrides any total.

### Cell 1 — Licence verified + optimised mesh / topology

Licence (all required):

- **CC0 (or equally permissive terms) verified in-file or on the
  source page itself** — licence text/file inside the download, GLB
  metadata, or the asset's own page captured with URL + capture hash.
  A search snippet, a third-party summary, or the builder's assertion
  is not verification.
- Verified terms must permit, without further permission: use in a
  game, modification (rig/clip authoring, re-export), and
  redistribution of the modified asset. Any NC, ND, "personal use
  only", ripped-asset, or contradictory term anywhere in the chain
  (page vs in-file vs metadata) = this cell 0 and §5 rights veto.
- Author attribution recorded exactly as shown (claimed:
  Broadside2037), even though CC0 does not require it.

Optimised mesh (all required, measured on the exact hashed GLB):

- **Total rendered triangles ≤ 20,000** across all meshes, with
  per-mesh triangle/vertex counts reported. The claimed
  9,000–14,000 range is also checked and reported as claim accuracy;
  a count outside the claim but ≤ 20,000 passes this bar and is
  recorded as a claim mismatch, not silently rounded into the claim.
- Draw-call proxy: mesh count and material count reported;
  **materials ≤ 16** and no material without a declared purpose.
- Textures: count, dimensions, and format reported; **no texture
  larger than 2048×2048**; no missing-texture placeholders; face,
  hair, and clothing textures readable in the rest renders.
- Topology integrity: **0 degenerate triangles, 0 isolated vertices,
  0 NaN/infinite coordinates, 0 invalid indices**; normals present
  and unit-length within tolerance; UVs present on every textured
  mesh; non-manifold edge count reported per mesh (hair/clothing
  shells may be non-manifold, but the count is never hidden and a
  non-manifold body/skin mesh = this cell 0).
- Bounding-box dimensions and head-to-body proportion reported;
  character stands upright on the ground plane at rest, facing a
  declared axis, at a declared scale (metres) — or the deviation is
  declared and corrected in a copy, with the original hashed file
  still the scored object for licence/topology.

### Cell 2 — Body rig + deformation

Rig inventory (all required):

- **Skin-joint count ≥ 50**, full bone list with names and hierarchy
  reported verbatim. Claimed 67 is checked as claim accuracy.
- Required bones, both sides where paired: root/pelvis, spine
  (≥ 2 segments), chest, neck, head; **clavicle L/R**;
  upper arm, forearm, hand L/R; thigh, shin, foot, toe L/R.
- **Fingers, both hands:** thumb, index, middle, ring, little —
  each present as its own bone chain, ≥ 2 joints for thumb and
  ≥ 3 joints for each long finger, or the exact shortfall named
  (a mitten hand with finger texture = this cell 0).
- Bone axes/hierarchy sane: no bone parented to an anatomically
  wrong bone (e.g. finger under forearm bypassing hand, leg under
  spine bypassing pelvis); rest pose declared (T/A/other) and shown.

Weights and deformation (all required):

- **0 unweighted vertices** on every skinned mesh; weight sums
  1 ± 1e-3 per vertex (max deviation reported); **≤ 4 influences
  per vertex** (game-engine limit); no vertex weighted to an
  anatomically wrong bone (spot-checked per body region, method
  declared).
- **Rigid-weight %** reported per mesh and overall, where rigid =
  max single-bone weight ≥ 0.99. Bars: **overall rigid ≤ 70%**, and
  **joint-zone rigid ≤ 60%** in each declared joint zone (shoulder,
  elbow, wrist, hip, knee, ankle, neck — zone definition declared
  before measuring). Hair/accessory meshes declared rigid-by-design
  before measuring are reported separately and excluded from the
  overall denominator only by that prior declaration, never after
  seeing the number.
- **Joint-bend test**, scripted poses on the rig (not clips):
  elbow flex ≥ 120°, knee flex ≥ 120°, shoulder raise to overhead,
  hip flex ≥ 90°, neck turn ≥ 60° each way, wrist flex ≥ 60°,
  ankle flex ≥ 40°, spine pitch ≥ 40°, plus forearm twist ≥ 90°
  (candy-wrapper check). At every pose: no tearing (edge-stretch
  p95 ≤ 2.5× rest length, max reported), no collapsed limb
  (joint-zone cross-section does not pinch to a line in renders),
  no body part detaching, clothing/hair do not swallow the limb
  they cover. Each joint judged alone — no pooling across joints.

### Cell 3 — Facial blendshapes

- **≥ 15 distinct named facial morph targets** present in the GLB,
  names listed verbatim. Claimed 17 checked as claim accuracy.
  Duplicate targets, empty targets, and whole-head transforms
  renamed as expressions do not count.
- Coverage, by name or unambiguous semantic equivalent declared
  before scoring: eyes (blink — L/R separate or combined declared),
  brows (raise and/or lower/frown), mouth (open, smile/happy, and
  at least one of sad/frown/angry/surprised). Missing a whole
  region (eyes / brows / mouth) = this cell 0.
- Each counted target is **measurable**: at weight 1.0 it moves
  ≥ 10 vertices with max displacement ≥ 0.1% of character height,
  and returns exactly to rest at weight 0. Per-target moved-vertex
  count and max displacement reported; a target that moves nothing
  is struck from the count before the ≥ 15 bar is judged.
- Face close-up renders: rest, blink, mouth-open, smile (or nearest
  declared equivalents), each at weight 1.0, showing the deformation
  is facial — no whole-face sliding, no eye/mouth geometry tearing
  through the head surface.

### Cell 4 — Authored clips: hello / walk / bow

Clips may ship in the GLB or be authored by the builder on this rig;
either way provenance per clip is declared (shipped vs authored,
author, tool, keyframe count, duration, loop or one-shot). A clip
retargeted from another character is declared as retargeted, with
its source and licence — an undeclared retarget = FAIL kept.
Each word judged alone; **no pooling across words**.

- **Hello (greeting wave):** one hand raised above shoulder height,
  **≥ 3 clear direction reversals** of the hand/forearm, hand leads
  (not whole-body shaking), elbow bend varies through the wave,
  returns toward rest without snap. Duration and reversal count
  measured from joint trajectories, not eyeballed.
- **Walk:** legs opposite-phase (phase offset 0.5 ± 0.1 of cycle),
  knees bend ≥ 30° in swing, arms swing opposite to same-side leg,
  root bobs vertically each cycle, cycle loops with seam
  discontinuity reported. Foot-skate measured per cycle in the
  rendered cycle and reported; skate claim is bound to that render
  only — no claim about ground contact in any untested engine/scene.
- **Bow:** torso pitches forward **≥ 30°** from hips/spine, head
  follows the torso (not counter-rotating to stay level), pose
  holds ≥ 0.4 s, returns upright without snap or collapse. Pitch
  angle and hold duration measured, not estimated.
- All three clips render as timestamped frame sequences on the
  hashed character; joint-trajectory numbers (angles, phase,
  reversals, bob amplitude) reported per clip. A clip that exists
  only as a name in a list, with no measurable motion, = that word
  failed = this cell 0.

### Cell 5 — Controls + abstain + realtime render

Controls (all required; same measurer as Cell 4):

- **Shuffled-time** version of each clip (frames permuted, same
  poses): must **joint-FAIL** that word's Cell 4 bars.
- **Wrong-word** control: each clip scored against another word's
  bars (e.g. walk measured as bow): must **joint-FAIL**.
- **Freeze** control: a single held pose for the clip duration:
  must **joint-FAIL** every word.
- **Rest-pose control:** rest pose scored as each word: must FAIL.
- If any control passes the bars it should fail, the measurer — not
  the character — is invalid: Cell 5 = 0, verdict UNKNOWN, and the
  wrong section traced is the measurer. Controls are never weakened
  to make the real clips look better.

Abstain (all required):

- **Dance and sit: abstain.** No dance clip, no sit clip, no renamed
  substitute (no "groove", "idle-dance", "chair-pose" equivalents),
  shipped or authored. A request for either returns abstain, not
  motion: **0 movement frames** produced for dance/sit.
- An unknown/unlisted word likewise abstains rather than mapping to
  the nearest clip.

Realtime render (all required):

- Renderer/engine, version, hardware (GPU/CPU as applicable),
  resolution, and settings declared **before** the run. Character
  full-frame, textured, animated (each of hello/walk/bow in turn),
  vsync state declared, ≥ 2 s warmup discarded, ≥ 10 s measured
  per clip.
- Bar per clip, never pooled: **median ≥ 60 fps** and
  **p95 frame time ≤ 20 ms** on the declared hardware. If the only
  available renderer is CPU software rendering, realtime is
  recorded **UNKNOWN with reason before scoring** and Cell 5 = 0 —
  a software-render number is never dressed as a game fps claim,
  and the triangle/draw-call bars in Cell 1 are not a substitute
  fps measurement.
- The fps claim is bound to the declared hardware/renderer/scene
  (one character, no environment) — no general "runs at 60 fps in
  games" claim.

## 5. Vetoes (any one = FAIL kept, regardless of cells)

1. **Blocky/slab form** — the never-blocky veto of §2, judged on
   the rest renders and joint-bend renders.
2. **Identity claim** — presenting the generic character as her,
   as resembling her, or as her avatar model; or any likeness claim
   before owner judgment.
3. **Rights** — licence not CC0/permissive as verified in §4 Cell 1,
   contradictory terms, or use/redistribution beyond verified terms.
4. **Abstain broken** — dance or sit motion produced anyway,
   under any name.
5. **Hidden substitution** — scored file differs from the hashed
   file, undeclared retargeted clip, or unreported protocol
   deviation.

## 6. Anti-gaming (stress-tested before freeze)

- **Quote the listing** (67 bones / 17 expressions / 9–14k tris /
  CC0) as results → every claim is re-measured on the hashed file;
  claim accuracy is reported separately from bar passage.
- **Pool to pass** (average joints, words, meshes, fps) → §1 no
  pooling; each unit carries its own bar.
- **Declare hair rigid after seeing rigid %** → rigid-by-design
  meshes declared before measuring (§4 Cell 2).
- **Pad blendshape count** with duplicates/empty/whole-head targets
  → measurability strike rule (§4 Cell 3).
- **Author clips on a different rig / retarget silently** →
  provenance declaration + hidden-substitution veto.
- **Weaken controls** so shuffled/freeze also "pass" → control pass
  invalidates the measurer, Cell 5 = 0.
- **Software-render fps as game fps** → UNKNOWN + Cell 5 = 0 rule.
- **Recolour toward her palette to imply identity** → identity veto.
- **Tune after seeing numbers** → bar change = new protocol +
  fresh scoring; earlier FAILs stay in the ledger.

## 7. Verdict and claim ceiling

- **5/5, no veto:** stop, freeze, verify. This proves only: this
  exact hashed generic character, under its verified licence, meets
  these mesh, rig, face, clip, control, abstain, and realtime bars
  on the declared hardware. It is **not acting**, likeness stays
  **UNKNOWN / not claimed**, owner eye remains **UNJUDGED**, she is
  not embodied by this model, and no later step (Step 7, full
  avatar, production use) is earned automatically.
- **Below 5/5, or any veto:** verdict **UNKNOWN / FAIL kept**. The
  wrong section is traced and fixed alone per `ledger_trace_fix`;
  balanced sections (Step 5 executive, hello ruling, abstain rule,
  and any cell that charged 1) carry forward. No partial-PASS
  language ("mostly game-ready", "4/5 so usable") in the report.
- Max 2 builder iterations on this candidate under this protocol;
  then stop and report the culprit section with a shrink/stop
  recommendation. No tuning-to-pass loop.
- Builder report order: skipped/not-doable first, then licence
  evidence, hashes, per-cell numbers, control results, renders,
  deviations. Verifier re-measures independently from the hashed
  file before any cell is accepted as charged.

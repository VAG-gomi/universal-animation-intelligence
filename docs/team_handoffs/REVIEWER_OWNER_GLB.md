# Reviewer — Owner GLB test (independent, refuting)

Protocol: `OWNER_GLB_PROTOCOL.md` (frozen). Builder: `OWNER_GLB.md` +
`examples/owner_glb/out/results.json`. I inspected all six renders myself
(model_sheet, head_form_sheet, comparison, hello/walk/bow strips, plus
enlarged crops of the strips) and recomputed from the GLB binary.
No rebuild, no re-render, no fix. Owner eye final **UNJUDGED**,
likeness **UNKNOWN**, not acting — unchanged by anything below.

## Numbers recomputed vs builder

| Item | Builder | Reviewer recomputed | Verdict |
|---|---|---|---|
| Size | 3,538,480 B | 3,538,480 B | match |
| sha256 | `be66c5cf…49db` | `be66c5cfcbf54eb3f1956f5c86e778c44bcfc3875054cb6b4093f7aaf75049db` | match, protocol prefix/suffix ok |
| glTF | 2.0, "Sketch-to-GLB procedural character build" | 2.0, same generator; 1 mesh, 7 primitives, 7 materials, 7 textures, 7 images, 18 nodes, 1 skin, **0 animations** | match |
| Verts/tris | 25,170 / 48,976 | 25,170 / 48,976 (index counts summed) | match |
| Textures | 7 embedded 512×512 PNG | 7 PNGs, each 512×512 from PNG headers in binary chunk (skin/hair/cardigan/plaid/shoe/eye/detail) | match |
| Bones | 17 listed | 17 skin joints, same names: hips, spine, chest, neck, head, upper/lower_arm+hand L/R, upper/lower_leg+foot L/R. **No shoulder/clavicle bone either side** | match, gloss refuted below |
| Weights | sum exactly 1.0, 0 unweighted, rigid 98.5% / 0.9847, multi 1.5%, median max 1.0 | sum 0.999999975–1.000000030 (float, not "exactly"), 0 unweighted, rigid >0.99: **24,786/25,170 = 98.474%**, multi >0.01: 384 = 1.526%, median max 1.0, max non-zero influences **2** (builder omitted) | match within rounding |
| BBox | x ±0.566, depth ±0.168, z 0.016–1.713, height 1.697 m | POSITION spans X 1.132, **Y 0.336**, **Z 1.697** (z 0.016–1.713) | match |
| Axis | Z-up stored in glTF, viewers lay her down, test rotated armature | **Confirmed from binary:** height is on Z, depth on Y; joint translations are Z-vertical (hips z=0.875, spine +0.12z, chest +0.245z, neck +0.205z, head +0.07z; legs −0.395z/−0.35z); scene roots Character_GEO + hips carry **no corrective rotation**. glTF is Y-up, so as shipped she lies down in a spec viewer. Builder workaround, not file correctness | confirmed defect |
| Dominant-bone map | "anatomically sane (hair/eyes→head, plaid→hips, cardigan→spine/chest/arms, shoes→feet)" | Mostly sane by position, gloss incomplete: Shoe-material verts are 2,712→feet but 324→head (z 1.527–1.537, front strip at eye height) and 210→spine (x≈0, z 1.003–1.237, front placket strip); Detail splits head 1,578 / spine 810 / feet 180; cardigan lower band 490→hips (z 0.738–0.972). No arm-weight-on-skirt class error found | correction, not a cell fail alone |
| Skirt hem | 0.735 m = 43% of height | Plaid z-min 0.735; 0.735/1.713 = 42.9% | match |

Builder-required items missing or incomplete (protocol "must report"):
head-to-body proportion number (only "head smaller share"), cardigan and
skirt-plaid close-ups (only head close-up delivered), **foot-skate distance
per cycle (absent)**, walk period not stated as a number (inferable
2 cycles/2.42 s), bow hold given as t-fraction not seconds, strip labels are
frame numbers not timestamps, max influences omitted, negative control not
run and not pre-declared infeasible.

## Per-cell verdicts (binary, all-bars; 1 only if every bar passes)

### Cell 1 — Rig: **0**
- Named-bone bar fails literally: protocol requires bones named for "both
  shoulders/upper+fore arms/hands"; the 17 joints contain **no shoulder
  bone** — upper_arm originates at the chest side. Builder listed the bones
  and still treated the set as complete; it is not, under the frozen text.
- Deformation is rigid-segment rotation (98.474% rigid, max 2 influences):
  in hello f24/f32 the raised sleeve is one straight cone pivoting at the
  shoulder with a flat cut edge overlapping/separating from the torso line,
  hand a small nub at the cone tip; in bow the hair mass and cardigan move
  as rigid segments; walk legs are rigid sticks hinging at the knee.
  Note honestly: "smooth weights" is **not** a written bar, so I reject the
  builder's conditional framing ("0 if smooth deformation required") — the
  0 rests on the missing named shoulder bones plus visible rigid-segment
  separation at the raised shoulder, not on an invented smoothness quota.
- Supporting: as shipped (Z-up, no root correction) the rig does not stand
  in a spec glTF viewer; every posed render needed the builder's armature
  rotation. The file, not the test harness, is the object under test.
- Credit kept: 0 unweighted, sums ≈1, no anatomically wrong dominant bone
  by position, no candy-wrapper collapse seen.

### Cell 2 — Textures: **0**
- Present and embedded: yes, 7×512², not placeholders. That sub-bar passes.
- Face anchor fails: head close-up shows brown eyes and small mouth but
  **no blush** and eyes open, **not half-lidded** — protocol anchor is
  "half-lidded brown eyes, blush" and Cell 2 requires face (eyes/blush)
  readable. Absent is not readable.
- Plaid reads pale blue-grey with dominant horizontal banding; the thin red
  line is a single faint vertical (visible in strips, weak in model sheet).
  Borderline alone; not needed given blush.
- Cardigan beige with 5 buttons readable front; pockets barely readable at
  render size; cuff-over-hand not present (small hands protrude past cuffs).
- Hair dark blue-black with strand texture, bangs with gaps, back hair to
  waist/hips: readable front/side/back.

### Cell 3 — Form vs sketch + ladder, non-blocky: **0** (builder "borderline" downgraded to firm 0)
- **Non-blocky sub-bar passes:** untextured control and all views show
  smooth rounded volumes, pleated skirt geometry, hair mass — no slab torso,
  no rectangular limbs, no faceted blocks. This is why veto 1 does not trip.
- Proportion bar fails against comparison.png: legs much longer/thinner
  than sketch and ladder (hem at 42.9% of height vs sketch ≈32%), sleeves
  are large cones with arms held out in A-pose vs ladder's hanging oversized
  cardigan, head share smaller, skirt paler and longer with less flare,
  shoes white rounded blobs vs ladder's dark shoes.
- "Every identity anchor in 3D form, not only texture" fails: blush and
  half-lidded eyes absent entirely, cuff-over-hand absent, hime locks merge
  into the general hair mass rather than reading as distinct locks.
- Anchors present as nouns (long dark hair, bangs, beige V-cardigan,
  buttons, plaid skirt, complete legs/shoes) do not satisfy all-bars.

### Cell 4 — Motion hello/walk/bow: **0** (builder "1 candidate" refuted)
- The GLB ships **0 animations** (recomputed); all motion is builder-authored
  test posing. That proves bones can be driven, not that the model carries
  the clips. (Protocol does not explicitly require shipped clips, so this
  alone is not the 0 — the bars below are.)
- **Walk skate bar fails / is unproven:** walk is in-place with no root
  translation and no ground reference in the strip; foot-y range 0.585 m per
  cycle against a stationary root is stance-foot slide in the rendered
  cycle, and the required foot-skate distance number was never reported.
  All-bars burden is not met. Visually legs splay wide (f24) then cross
  (f32), knees barely bend, feet are white blobs turned outward, and arms
  stay spread in rest A-pose — the claimed arm counter-swing is a correlation
  (−0.946) with **no amplitude reported** and no readable swing in frames.
- **Hello readability weak:** arm raises overhead as a rigid cone; f24/f32/f44
  are near-identical vertical poses in the delivered evidence, hand/forearm
  lead is not readable (tiny hand nub, no distinct forearm). The 9 hand-x
  reversals are a builder number I cannot verify from the strip; ≥3 clear
  reversals are not established by the evidence delivered.
- Bow alone is the strongest: head/hair pitch forward, hold, clean return,
  no snap — but visually shallow (torso barely pitches, arms out rigid),
  and one passing sub-bar cannot charge an all-bars cell.

### Cell 5 — Abstain + controls: **0**
- Abstain substance kept: 0 animations in file (recomputed), no dance/sit
  clip authored or renamed. But "a request returns abstain" was never
  demonstrated — only absence shown; there is no request interface in evidence.
- Controls: rest-vs-posed and textured-vs-untextured done. The
  known-blocky/wrong-identity negative control was **skipped without
  pre-declared infeasibility**; protocol: "If a feasible control was
  skipped, this cell is 0." Prior blocky models exist in this project, so
  feasibility was not established as absent. Builder's own strict reading
  already conceded 0; confirmed.

## Veto check
1. **Blocky/slab form — NOT tripped.** Smooth rounded anime form in textured
   and untextured views; this is not the deleted slab failure mode.
2. **Hallucinated identity — NOT tripped.** No likeness claimed, permanent
   left sketch used as reference, right scaffold not present. Missing
   blush/half-lidded eyes and white shoes are omissions/deviations scored in
   Cells 2–3, not invented identity or a likeness claim.
3. **Rights — NOT tripped** on evidence: no public release/training shown.
4. **Abstain broken — NOT tripped:** no dance/sit motion produced.
No veto overrides; the total still fails on cells.

## Downgrades kept whole
- Builder estimate **1–2/5 → reviewer 0/5**. No partial credit inside cells,
  no averaging, no cell rescued by another.
- Cell 4: builder 1-candidate → **0** (skate unmeasured/in-place, arm-swing
  amplitude absent, wave reversals unverifiable from evidence, 0 shipped clips).
- Cell 3: builder 0/1 borderline → **0 firm** (proportions + missing anchors;
  non-blocky pass kept and recorded, it does not charge the cell).
- Cell 1: builder conditional 0 → **0 firm on frozen-text grounds**
  (no shoulder bones, rigid-segment shoulder separation, Z-up as shipped);
  builder's "if smooth required" condition rejected as not in protocol.
- Cells 2 and 5: builder 0 → **0 confirmed**, reasons above.
- Balanced ledger carried, not retested: Step 5 executive PASS, hello =
  greeting wave, dance/sit abstain. Only the wrong sections are named for
  fixing; nothing restarts from zero.

## Final solar
**0/5 → UNKNOWN** (below 5 is UNKNOWN, not a partial PASS; no veto).
Not acting. Likeness UNKNOWN. Owner eye UNJUDGED — his judgment on the
renders is still the final word on form/identity and could reframe Cells
2–3 in a new protocol version, but it cannot retroactively charge these
frozen cells.

Wrong sections to trace (for parent/owner ruling, not fixed here):
exporter axis (Y-up), shoulder bones + skin-weight smoothing at joints,
face grammar (blush, half-lidded), proportions (leg length, sleeve cones,
head share, dark shoes, cuff-over-hand), shipped hello/walk/bow clips with
measured foot-skate, and the skipped negative control.

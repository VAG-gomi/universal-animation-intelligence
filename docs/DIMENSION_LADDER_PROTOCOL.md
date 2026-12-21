# Dimension Ladder Protocol — FROZEN before builder images (2026-12-20)

Verifier-frozen. Builder may not move bars, cells, or stage
definitions after seeing output. No builder image for any stage
below existed when this protocol was frozen. This protocol
authorises the ladder sequence only; it does not by itself claim
likeness, a 2D design proven, a 3D model, rig, or acting.

Sequence, strictly sequential — no stage may start until the
previous stage has passed §7 (5/5 cells, no veto, owner eye):

```
[done] 1D sketch (permanent) -> 1D illustration -> 2D sketch -> 2D illustration
```

## 1. Permanent input and hard prohibitions

- Permanent reference (owner eye VERIFIED 2026-12-20, "no more
  fixes"): `examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`,
  SHA-256 `429065ecac6df5941cbc0bd0249fe0620b3be822971c0d90188787b8341fd4bf`
  (see `docs/ONE_D_SKETCH.md`, `docs/ONE_D_SKETCH_PROTOCOL.md`).
  Front + side, line only: long hair, straight bangs, hime locks,
  oversized V cardigan with buttons and patch pockets, plaid
  skirt, legs/shoes UNKNOWN dashed.
- The permanent sketch is read-only input. No fix, warp, redraw,
  cleanup, recolour, or replacement of it, in any stage, ever.
  Every stage is a new sheet derived from it; the permanent file
  hash is re-checked at every stage verdict and must be unchanged.
- The right scaffold sketch was deleted forever by owner order.
  It must never be recreated, approximated as a "scaffold side",
  or used as a stage, control image presented as work, or fallback.
- **Never blocky, in every stage (veto):** no boxes, cylinders,
  slabs, cuboid limbs/torso/hair, mannequin/block-figure forms,
  or 3D-mesh/render look. A blocky form is a veto: stop, that
  stage FAIL kept, regardless of cell count (§7).
- Builder ≠ verifier. The verifier recomputes bars from the
  sheet, its measurement table, and overlays — not builder prose.
- Identity anchors carried through every stage: long black hair
  past waist, straight bangs with small gaps, hime side locks,
  brown half-lidded eyes, blush, oversized beige V cardigan
  (buttons, patch pockets, sleeves covering part of hands),
  blue-grey plaid skirt with thin red lines, ~6.5 heads soft
  anime. Headphones/laptop are props, not identity: absent.

## 2. Stage definitions — what each stage distinctly is

The ladder adds exactly one new kind of evidence per stage.
A sheet that adds a later stage's evidence early, or lacks its
own stage's evidence, is misclassified and cannot pull cells.

| Stage | New evidence added | Question it alone answers |
|---|---|---|
| 1D sketch (done, permanent) | Line, proportion, landmarks, construction | Where is everything, in head units? |
| **1D illustration** | Resolved, finished **line** | Does the decided line alone read as her, with no construction help? |
| **2D sketch** | Flat **area / shape masses** + base colour blocking | Do the areas and colour placement hold her shapes? |
| **2D illustration** | Finished flat **colour, cel shadow, detail** | Does the finished flat 2D picture read as her? |

Classification test (apply in order; first match is the stage):
(1) any filled colour/shadow area → not 1D; (2) filled areas
but only single flat base values, rough edges, detail unfinished
→ 2D sketch; (3) clean edges + cel shadow/highlight + finished
detail → 2D illustration; (4) line only with construction grid,
labels, searching/multiple lines → 1D sketch; (5) line only,
construction removed, single decided lines → 1D illustration.
Submitting a previous stage's sheet as the next stage must fail
this test (§6 controls).

### 2.1 Stage 1 — 1D illustration (finished line, still 1D)

- **Is:** the permanent sketch's proportions and landmarks
  redrawn as clean, final line art. Single decided line per
  contour (no searching/sketchy doubling), deliberate line-weight
  hierarchy (outer contour > interior structure > detail),
  closed contours where a later fill would need them, interior
  detail completed *as line*: hair strand lines, bangs gaps,
  hime lock edges, half-lidded eye lines, blush hatch ticks,
  cardigan fold lines, V/placket/buttons/pockets/cuff bands,
  plaid as a line grid with thin red lines as line only.
- **Is not:** the 1D sketch (no construction grid, head-unit
  labels, centre lines, or measurement annotations on the
  artwork; those live only on a separate overlay sheet), and
  not 2D anything (no fill).
- **Forbidden:** colour fill, grey tone, solid hair/body mass,
  cel shadow, gradients, hatching used as tone (filled/shaded
  area < 2% of figure bounding box, lines excluded, zero filled
  polygons — same purity bar as the 1D sketch), background scene,
  rendered volume, blocky forms (veto).
- **Deliverable:** one sheet, front + side, same scale and
  ground line, artwork clean; plus a separate registered overlay
  + measurement table (landmark, pixel coordinates, value in u,
  delta vs permanent, bar, pass/fail).

### 2.2 Stage 2 — 2D sketch (flat shape masses, colour blocking)

- **Is:** the first 2D evidence — area. Hair, face/skin,
  cardigan, skirt, and accent regions as flat filled shape
  masses in base colours only (black hair, skin, beige cardigan,
  blue-grey skirt, thin red accent; ≤ 6 base colours plus line).
  It proves silhouette area, shape language, negative space
  (e.g. the V opening, gap between hime lock and back hair),
  and where each colour sits. Edges may be rough/sketchy;
  construction/landmark notes may appear on a separate overlay.
- **Is not:** 1D illustration (areas are filled, not line only)
  and not 2D illustration (nothing is finished: no cel shadow,
  no highlight/shine shapes, no finished eyes/blush rendering,
  plaid shown as large colour blocks, not a finished pattern;
  buttons/pockets may be marked as simple shapes only).
- **Forbidden:** gradients, soft/airbrush shading, cel shadow
  or highlight, detailed rendering, photographic texture,
  background scene, 3D volume, blocky forms (veto). Each region
  is one flat value: ≥ 95% of a region's pixels within a small
  tolerance of its base colour (builder states method; verifier
  recomputes by colour clustering).
- **Deliverable:** front + side flat-shape sheet, same scale;
  region map (labelled flat regions) + measurement table with
  per-region pixel area, area as % of figure silhouette, and
  silhouette landmark coordinates in u.

### 2.3 Stage 3 — 2D illustration (finished flat 2D picture)

- **Is:** finished flat artwork built on the proven 2D sketch
  shapes: clean line integrated with flat colour, cel shadow
  shapes (1–2 flat levels per region, one consistent light
  direction), highlight/shine shapes in hair, finished brown
  half-lidded eyes and blush, finished plaid pattern (blue-grey
  checks with thin red lines following the skirt shape),
  buttons/patch pockets/cuff-over-hand detail, cardigan fold
  shadows. Plain white/transparent or one flat background colour.
- **Is not:** 2D sketch (edges clean, detail and shadow
  finished) and not 3D (flat cel shapes only).
- **Forbidden:** gradient-heavy or painterly rendering,
  photoreal shading, 3D-mesh/render look, volumetric modelling
  of face/body, background scene that competes with the figure,
  new costume/props, blocky forms (veto).
- **Deliverable:** front + side finished sheet, same scale;
  measurement table as Stage 2 plus shadow/highlight area per
  region and palette list. Front is the primary picture; side
  must be finished to the same standard (a pretty front hiding
  an unfinished side fails C4).

## 3. UNKNOWN legs/shoes — handling in every stage

Legs, shoes, and skirt hem length are UNKNOWN (cropped in the
reference). No stage may invent them, and no stage may present
invented detail as observed:

- 1D illustration: below the dashed skirt hem, dashed
  proportion-placeholder lines only, labelled UNKNOWN on the
  overlay; no shoe outline design, no leg-shape claim.
- 2D sketch: legs/shoes region left **unfilled** (paper/blank
  with dashed placeholder outline). No skin/stocking/shoe colour
  blocking below the hem — colour there would be a design claim.
- 2D illustration: legs/shoes remain dashed UNKNOWN placeholder
  outside the finished rendering, or the picture is cropped at
  the dashed hem with an UNKNOWN label on the overlay. It must
  not be presented as a finished full-body design.
- Any invented leg shape, stockings/socks, or shoe design
  presented as hers = veto for that stage (FAIL kept), same
  force as blocky. Resolving UNKNOWN needs new owner-supplied
  reference and an owner ruling; it is not a builder decision.

## 4. Common measurable bars (all stages)

Unit `u` = crown-to-chin height, front view, as in the 1D
sketch protocol. Heights downward from crown (0).

- **Registration:** crown, chin, bangs edge, eye line, shoulder,
  V point, cardigan hem, hair end, skirt hem (dashed) landmarks
  within ±0.05u of the permanent sketch values (front); side
  view same u within ±2%, shared landmark heights within
  ±0.05u of front. Total scaffold 6.5u ± 0.15u.
- **Identity landmark ranges:** as frozen in
  `ONE_D_SKETCH_PROTOCOL.md` §5 (B1–B7) — bangs edge
  0.30–0.45u with ≥ 2 gaps, eye line 0.55–0.70u, hime lock ends
  1.00–2.00u, hair end 3.00–4.20u past waist, cardigan hem width
  1.90–2.45u, V point 1.55–2.05u, ≥ 3 buttons, mirrored pockets
  ±0.05u, plaid ≥ 3 vertical + ≥ 2 horizontal lines/blocks.
  These ranges are inherited, not re-negotiated per stage.
- **Area baselines (Stages 2–3):** before the builder sheet is
  seen, the verifier records expected region-area envelopes
  derived from the permanent sketch contours (hair, cardigan,
  skirt, face as % of silhouette) in the stage ledger and hashes
  them. Builder region areas must fall inside those envelopes.
  Envelopes come from the permanent input, never from builder
  output, so they cannot be tuned to the sheet.
- Every bar must be measured and reported; an unmeasured bar
  does not pull its solar cell. No averaging, no weighted sum,
  no rescue between cells.

## 5. Solar miracle — 5 distinct cells per stage

Per stage: five distinct evidence cells, declared here before
any output exists. A cell pulls only if **all** its bars are
measured and pass; partial = no pull. No cell may reuse another
cell's measurement as its evidence (absolute landmark values,
cross-view deltas, areas, colour counts, and purity counts are
different evidence kinds and are assigned to exactly one cell
each). Threshold = 5 per stage, per decision: at 5, stop,
freeze the sheet, verify; a later stage is a new cycle with its
own 5. Changing the threshold = new configuration, new proof.

### Stage 1 — 1D illustration cells

- **S1-C1 Registration fidelity** — §4 landmark deltas vs the
  permanent sketch and 6.5u scaffold (absolute values only).
- **S1-C2 Line resolution** — single decided line per contour
  (no doubled/searching lines on sampled contour segments),
  closed contours at hair/cardigan/skirt boundaries, three
  distinguishable line weights in the frozen hierarchy, zero
  construction marks on the artwork.
- **S1-C3 Hair/face identity in line** — bangs gaps, hime locks
  separate from back hair, half-lidded eye lines, blush ticks,
  hair strand-point ends ≥ 3, hair past waist (B2+B3 ranges).
- **S1-C4 Garment detail in line** — oversized cardigan width,
  V + placket + ≥ 3 buttons, mirrored pockets, cuff-over-hand
  both sides, fold lines present, plaid line grid + thin red
  lines (B4+B5 ranges).
- **S1-C5 Purity, consistency, UNKNOWN** — filled area < 2%,
  zero filled polygons, front–side deltas and symmetry deltas
  ≤ 0.03–0.05u (deltas only, not S1-C1 absolutes), dashed
  UNKNOWN legs/hem, no invented shoes.

### Stage 2 — 2D sketch cells

- **S2-C1 Shape-area fidelity** — per-region areas inside the
  pre-registered envelopes (§4), silhouette landmarks within
  ±0.07u of permanent contours (area evidence, not line deltas).
- **S2-C2 Hair/skin shape masses** — hair mass falls past waist
  as one readable shape with strand-point ends, hime locks read
  as separate shapes with negative-space gap, face shape and
  bangs shape with gaps preserved as shape, not line only.
- **S2-C3 Cardigan shape mass** — oversized cardigan area wider
  than shoulder width, V opening as negative/skin shape at the
  frozen V point, sleeve masses covering part of hands, pocket
  shapes placed mirrored.
- **S2-C4 Skirt + colour blocking** — skirt flare shape, plaid
  as blue-grey blocks with thin red accent area small and
  present (accent < 5% of skirt area), ≤ 6 base colours, each
  colour only in its identity region (no colour swapping).
- **S2-C5 Flatness + UNKNOWN honesty** — each region ≥ 95%
  single flat value by clustering, zero cel-shadow/highlight/
  gradient regions, rough-but-readable edges, legs/shoes
  unfilled dashed UNKNOWN, no blocky silhouette.

### Stage 3 — 2D illustration cells

- **S3-C1 Finished identity** — finished eyes (brown,
  half-lidded), blush, bangs/hime shapes clean, hair shine
  shape present without breaking hair mass, face landmarks
  still inside §4 ranges.
- **S3-C2 Finished garment** — plaid pattern complete and
  following skirt shape (checks + thin red lines), buttons/
  pockets/cuffs finished, cardigan fold cel-shadows present,
  oversized silhouette preserved.
- **S3-C3 Cel colour system** — 1–2 flat shadow levels per
  region, shadow area 5–30% of hair and of cardigan regions,
  one consistent light direction across front (shadow side
  consistent in ≥ 4 of 5 sampled regions), palette clusters
  countable and flat (gradient pixels < 2% of figure area).
- **S3-C4 Line–colour integration + consistency** — clean
  edges (no sketch roughness, no colour bleeding outside
  contours on sampled boundaries), line-weight hierarchy kept,
  side view finished to front standard, front–side shared
  landmarks within ±0.05u, background plain/flat.
- **S3-C5 Flat 2D + UNKNOWN + anti-blocky** — no 3D/render/
  photoreal cues, no blocky forms, legs/shoes still dashed
  UNKNOWN or cropped-with-label, no invented costume/props,
  permanent hash unchanged.

## 6. Controls and ablation (sham must fail)

Run on every stage verdict, before any PASS is recorded. If a
control pulls 5/5, the cells are decoration: stop, protocol
FAIL kept, fix the wrong section (§8) — do not pass the sheet.

- **Previous-stage sham:** the previous stage's sheet submitted
  as this stage must fail the §2 classification test and pull
  < 5 (e.g. permanent 1D sketch as 1D illustration fails S1-C2;
  1D illustration as 2D sketch fails S2-C1/C4; 2D sketch as 2D
  illustration fails S3-C1/C3).
- **Generic-girl sham:** a generic anime girl sheet (different
  hair/cardigan/skirt anchors) must fail the identity/garment
  cells of the stage (S1-C3/C4, S2-C2/C3, S3-C1/C2).
- **Blocky sham:** a blocky/scaffold version must trigger the
  veto, not merely lose a cell. (Control only — never saved as
  work, never the deleted right scaffold recreated.)
- **Invented-legs sham:** a version with designed legs/shoes
  must trigger the UNKNOWN veto (§3).
- **Stage ablation:** remove the stage's new evidence and the
  sheet must fall back to the previous stage's classification —
  strip line-weight/detail resolution (→ sketch), strip fills
  (→ 1D illustration), strip cel shadow/finished detail
  (→ 2D sketch). If the ablated sheet still pulls 5, that
  stage's new-evidence cells are not measuring anything.
- **Colour-swap ablation (Stages 2–3):** swapping cardigan and
  skirt base colours must fail S2-C4 / S3-C2–C3. If it passes,
  colour-placement evidence is decoration.
- **Leave-one-cell-out:** verdicts are reported per cell; a
  stage claim may not rest on any single cell, and dropping any
  one cell must change the verdict from PASS to not-PASS
  (threshold is exactly 5, not "about 5").

## 7. Verdict rules

- **5/5 cells + no veto + controls behave = protocol PASS for
  that stage only.** It proves that stage's evidence (resolved
  line / shape areas / finished flat picture), not likeness.
- **Below 5 = UNKNOWN** (not pass, not likeness, next stage not
  authorised). **Veto (blocky, invented legs/shoes, permanent
  altered, later-stage evidence smuggled in) = FAIL kept** for
  that stage attempt, whatever the count. UNKNOWN and FAIL both
  block the next stage; the distinction is recorded, not blurred.
- **Owner eye is final and currently UNJUDGED** for every stage.
  Likeness stays UNKNOWN until Shariya judges the sheet itself;
  no metric, cell count, or protocol PASS upgrades it. One
  sheet, one judging sitting, small burden, his stop is final.
  The next stage starts only after 5/5 **and** owner acceptance
  of the current sheet in his own words.
- A sheet the owner has judged is burned for any pass claim; a
  fix is a new version needing new judging. Attempts are counted
  and recorded; bars are never retuned to output.

## 8. Ledger trace fix on failure

Failure = trace the wrong section, never start from zero
(owner rule 2026-12-20; `ledger_trace_fix` skill):

1. Start from the best ledger: permanent 1D sketch and every
   passed stage/cell are kept; do not rebuild them.
2. Balance accounts per cell: what pulled, what did not, exact
   wrong section (registration / line resolution / identity /
   garment / shape area / colour / purity-UNKNOWN / definition).
3. Name the culprit kind: sheet, measurement, checker/protocol,
   or stage definition. A definition culprit is fixed in this
   protocol by amendment **before** the next attempt, never
   silently mid-scoring.
4. Fix only the wrong section; carry all knowledge, sheets, and
   diagnosis forward. Re-check up/down: a fix in one cell must
   not break a previously pulling cell (re-measure all five).
5. Fresh proof: new sheet version, score resets (seen/judged
   sheets cannot prove again); knowledge never resets. Weak
   pulls mean fix the supplier (sheet/evidence), not the
   geometry (threshold stays 5).

## 9. Bounds

- This ladder ends at 2D illustration. 3D model, rig, volume,
  and acting are **not authorised** by completing it; each needs
  its own owner order and frozen protocol.
- Forever-2D identity law stands: a 2D illustration PASS is a
  flat picture proven, not a step that silently becomes 3D.
- Solar results transfer nothing between stages or domains:
  each stage's 5 cells are earned on that stage's sheet alone.

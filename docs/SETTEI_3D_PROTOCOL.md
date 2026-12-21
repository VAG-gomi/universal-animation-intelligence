# Settei → 3D Template Protocol — FROZEN before build

**Date frozen:** 2026-12-20. **Status:** frozen; no build, no score
in this document. Any bar changed after seeing builder numbers is a
new protocol version, and the old FAIL/PASS ledger stays.
**Owner ruling carried in:** the settei sketch design is approved
correctly; the question now is only whether that sketch can be
turned into a working 3D model template. Likeness of the *model*
remains owner-eye UNJUDGED until the owner sees renders; no metric
below substitutes for that eye, and the eye can cap/fail a metric
PASS but never rescue a metric FAIL.

Short plain card:
> Sketch approved. Now prove the sketch works as a 3D template:
> sculpted volumes (not flat slabs/planes), one connected-enough
> mesh, smooth skin weights, a real rig, hello/walk/bow played
> back from the GLB itself, z-buffer renders. Prior reel FAIL
> stays on the ledger; only the design→model section is fixed.

## 1. Ledger — trace the wrong section, never zero

Kept, not rebuilt, not re-proved here:

- Step-5 executive PASS 240/240 (choosing only), its packets,
  `hello = greeting wave`, abstain on dance/sit/no-plan.
- Rig/skinned-mesh knowledge from rig-template and reel rounds
  (joint rotation, LBS, GLB skin structure) as *knowledge*, not
  as a passed model.
- Approved settei design (`examples/design_sketch/settei_sketch.webp`,
  sha256 `b7243fcdf6030b709af011dad9326f84887f1cdd000cb578ef2d076c4e608bb3`
  at freeze time; builder re-hashes and declares before building).

Wrong section only — design→model translation. Prior reel FAIL,
carried whole, numbers as independently found (builder's own
summary claimed smoother results; independent numbers govern):

- 48 connected components (fragmented shells, not one template).
- 76.8% rigid vertices; adjacent-vertex weight step p95 = 0.667
  (rigid snap at joints, not smooth skinning).
- 3,228 intersecting triangle pairs (shells passing through
  each other, unmeasured/unbounded in the build).
- Likeness anchors unmeasured (no ΔE, no silhouette IoU) —
  "has her anchors" was asserted, not measured.
- Painter's-algorithm render, not z-buffer (occlusion unproven;
  side hair reading as a flat plane could not be caught).
- GLB playback not the reel: the video was not proven to be the
  GLB's own skin+clips playing in an independent loader.

Fixing anything outside design→model (executive, packets,
abstain, practise data) is out of scope and earns no credit here.
Prior FAILs are not erased by a PASS here; only the proof score
for this section resets, on fresh material/judging.

## 2. Approved design canon (the template's source of truth)

From the approved sketch. The builder models *this*, not a
generic anime girl and not the reel model.

| # | Anchor | Canon |
|---|--------|-------|
| D1 | Hair mass | Waist-length or longer straight black hair, blue sheen in shadow, soft volume (not slab), separated strand ends |
| D2 | Bangs | Straight bangs with small gaps (skin/forehead shows through gaps) |
| D3 | Hime locks | Side locks framing the face, with real thickness in side view (not planes) |
| D4 | Face | Brown half-lidded eyes, heavy pink blush on cheeks + nose bridge, small mouth, soft jaw |
| D5 | Cardigan | Oversized beige V-neck, bulky volume hiding torso, ribbed cuffs/hem/placket, dark buttons, patch pockets, sleeves covering part of the hands |
| D6 | Skirt | True blue-grey/white plaid with thin red lines — plaid in both directions, never diagonal stripes |
| D7 | Proportions | Soft anime ≈ 6–7 head-units, slender; not doll (≈5), not stick legs |
| D8 | Legs/shoes | **UNKNOWN in source, INVENTED in model.** Whatever is built below the skirt is labelled INVENTED in the manifest and on the model sheet; it earns no likeness credit and must not be presented as her design |
| D9 | Props | Headphones/laptop are working-animation props, **not** base design; absent from the template |

## 3. Builder declarations — before building, hashed

Declared after seeing numbers = new protocol. Before modelling,
builder writes `manifest.json` (draft, hashed into the report)
declaring: settei file + sha256; reference palette hexes sampled
from the sketch (hair, sheen, skin, eye brown, blush, cardigan,
rib, button, plaid base/light/red); camera (focal length,
position, framing in head-units) for all proof renders; clip
durations/fps; named-shell list (§5); intersection allowlist
(§5); declared weight-seam edges (§6); invented surfaces (D8,
back-of-head detail if unseen, shoe/leg design); tool chain and
licences (external tools only where licence permits; no GPL
code vendored into the repo). Anything not declared is measured
against the strict bar, not excused.

## 4. Sculpt volumes — the sketch must survive as volume

All lengths in head-units H (chin-to-crown of the model itself,
measured by verifier from the GLB rest pose). Bars are attainable
for a careful procedural/sculpted low-poly template; they are
deliberately looser than professional sculpt standards and
tighter than the reel FAIL by a wide margin.

- **V1 Proportions:** total height 6.0–7.0 H; head width
  0.70–0.95 H; shoulder width 1.1–1.6 H; hip width 0.9–1.4 H.
- **V2 Hair volume:** back hair reaches ≥ waist (lowest hair
  vertex at or below pelvis top, i.e. ≥ 3.2 H below crown);
  hair mass depth (front-back extent at shoulder height)
  ≥ 0.45 H; hair width at shoulders 1.0–1.5 H. A flat back
  panel fails V2 depth.
- **V3 Hime locks:** each side lock is a closed volume:
  thickness (side-view extent) ≥ 0.10 H and width (front view)
  0.12–0.30 H, length reaching at least chin, at most chest.
  Zero-thickness plane = FAIL (this is the side-hair-plane
  defect, named).
- **V4 Bangs with gaps:** ≥ 3 gaps in the bangs band where
  forehead/skin is visible in the front z-buffer render
  (verifier counts skin-coloured connected regions inside the
  bangs bounding band, each ≥ 0.2% of face-box area), and
  bangs cover ≥ 50% of forehead width. Solid fringe = FAIL;
  no fringe = FAIL.
- **V5 Cardigan bulk:** cardigan torso width ≥ 1.25× the body
  torso width beneath it (or ≥ 1.35 H absolute if torso is not
  modelled under it); hem at hip level ± 0.3 H; sleeve diameter
  at forearm ≥ 0.28 H; sleeve cuff extends past the wrist so
  ≤ 60% of hand length is exposed in rest pose (sleeves cover
  part of hands, D5). A fitted tube fails V5.
- **V6 Cardigan detail as geometry or texture, measured:**
  V-neck opening visible in front render (skin/inner triangle
  ≥ 1% of torso-box area); ≥ 3 dark buttons on the placket
  (dark connected regions on the placket band in front render,
  or named button shells in manifest); ≥ 2 patch pockets
  (named shells or outlined regions left+right of placket);
  ribbed cuff/hem/placket bands distinguishable by colour or
  normal/geometry band in render (ΔE00 ≥ 4 from cardigan body
  or a declared rib texture with periodicity, §7 P3 method).
- **V7 Skirt volume:** skirt is a flared volume: hem width
  ≥ 1.3× waist width, hem depth ≥ 0.55× hem width (not a flat
  cone shell seen edge-on), length declared (INVENTED if below
  source crop) and consistent front/side/back within 0.15 H.
- **V8 Face anchors:** eyes brown (ΔE00 ≤ 12 vs declared eye
  hex, sampled from front render eye regions), half-lidded
  (upper lid line covers ≥ 25% of eye height in front render —
  verifier measures eye-region height vs declared full-eye
  template, or builder declares lid geometry and verifier
  checks lid shell overlap); blush present on both cheeks
  (pink regions, ΔE00 ≤ 14 vs declared blush hex, each ≥ 0.5%
  of face-box area, left/right area ratio 0.5–2.0); small mouth
  (mouth width ≤ 0.35× inter-eye distance). Face features may
  be texture, geometry, or both — but must be *measured in the
  z-buffer render*, not asserted from the mesh.
- **V9 Palette:** each declared palette colour, sampled from
  the corresponding render region, ΔE00 ≤ 12 vs sketch-sampled
  hex (hair sheen ≤ 16, it is a shadow tint). Unmeasured anchor
  = FAIL, per the reel defect. Verifier recomputes ΔE00 from
  hexes and render pixels; builder numbers alone earn nothing.
- **V10 Silhouette vs settei:** front-view silhouette IoU
  ≥ 0.75 against the settei front figure mask (verifier builds
  the mask from the sketch, aligns by height, reports the
  alignment; 0.75 not 0.80 because sketch→3D rest pose differs
  from drawn pose — attainable, still catches doll/stick drift).
  Side silhouette: depth/height ratio 0.10–0.22 and side/front
  width ratio ≥ 0.45 (anti-front-shell). Back view must show
  hair mass covering ≥ 60% of torso width (long hair from
  behind), content differing from front (no mirrored face).

## 5. Topology & connected mesh

Measured by verifier directly from the GLB (positions + indices),
not from builder source.

- **M1 Components:** ≤ 14 connected components total (reel: 48),
  every component named in the manifest with its design purpose
  (e.g. body, hair, cardigan, skirt, eyes, buttons-as-one,
  pockets, shoes). No unnamed component; no component with
  < 20 triangles unless it is a declared button/eye detail;
  ≥ 90% of triangles in the 6 largest components. Fragment
  shells and floating debris = FAIL.
- **M2 Manifold-ish:** degenerate triangles (area < 1e-10 H²)
  = 0; non-manifold edges ≤ 1% of edges; boundary edges only
  on declared open shells (e.g. skirt hem underside, sleeve
  cuff opening) and ≤ 3% of edges; consistent winding within
  each component (signed volume per closed component > 0 and
  outward normals agree with winding on ≥ 98% of triangles).
- **M3 Intersections:** triangle–triangle intersection pairs
  (BVH, verifier-implemented) outside the pre-declared
  allowlist ≤ 50 pairs **and** ≤ 0.5% of triangles (reel:
  3,228). Allowlist may contain only named shell pairs where
  layering is the design (hair↔head, cardigan↔torso/arms,
  skirt↔hips/legs, pocket/button↔cardigan, sleeve↔hand) and
  allowlisted intersections must be shallow: penetration depth
  ≤ 0.05 H at sampled intersection points, and no allowlisted
  shell may pass *through* and exit the far side of the body
  (checked in side/front renders: no cardigan/hair geometry
  visible on the wrong side of the silhouette). Allowlist
  declared after measuring = FAIL.
- **M4 Resolution sanity:** 3,000–60,000 triangles total
  (template, not a hero sculpt; phone-frame budget from UAI
  posture). No single triangle with an edge > 0.6 H on curved
  regions (hair/face/cardigan) — giant facets there = slab.
- **M5 UVs/materials:** every vertex has UV or vertex colour;
  plaid and face detail must survive in the GLB as shipped
  (texture embedded or vertex colour), not only in builder
  source. External texture files not embedded = FAIL for
  playback (§9).

## 6. Skin weights

From GLB `JOINTS_0`/`WEIGHTS_0`, recomputed by verifier.

- **S1 Coverage:** skin present; every vertex has ≥ 1 influence,
  ≤ 4 influences, weights sum to 1 ± 1e-3, no negative/NaN.
- **S2 Not rigid:** rigid vertices (max weight ≥ 0.99) ≤ 45%
  of all vertices (reel: 76.8%); multi-bone vertices
  (≥ 2 influences ≥ 0.05) ≥ 35%. Head/face core and hair tips
  may legitimately be rigid — the bar leaves room for that.
- **S3 Smooth gradients:** adjacent-vertex (mesh edge) weight
  step, L1 distance between weight vectors: p95 ≤ 0.30
  (reel p95: 0.667), max ≤ 0.60 outside pre-declared seam
  edges (hair root, skirt waistband, cuff) which are ≤ 2% of
  edges. A visible crease/snap at elbow/shoulder/knee in pose
  renders corroborates FAIL even if percentiles pass.
- **S4 Joint bands blend:** in each declared joint band
  (shoulder, elbow, wrist, hip, knee, neck — vertices within
  0.15 H of the joint, on the relevant limb), ≥ 50% of band
  vertices are multi-bone (≥ 2 influences ≥ 0.10), and band
  core still has a dominant bone (median max-weight ≥ 0.6 —
  anti-dilution: blended, not soup).
- **S5 Deformation sanity:** under hello/walk/bow peak poses
  (§8), edge-length stretch p99 ≤ 1.45× rest, no edge > 2.0×;
  component volume change per named shell within 0.75–1.30×;
  detachment: hand/head/foot probe vertices stay within
  0.02 H of their bone-transformed rest offsets (no flying
  parts). Verifier recomputes LBS analytically from GLB skin
  + clip channels and matches loader playback positions
  within 1e-3 H at sampled frames.

## 7. Plaid (D6) — true plaid, measured

- **P1** In front render skirt region (and/or skirt UV texture
  directly): periodic structure in **both** horizontal and
  vertical directions (autocorrelation peak ≥ 0.3 at the
  declared period in each axis). One-direction stripes or
  diagonal-only pattern = FAIL.
- **P2** Colours present: blue-grey base, light bands, and thin
  red lines (red-line pixels ≥ 0.5% and ≤ 8% of skirt region,
  ΔE00 ≤ 14 vs declared plaid red). 
- **P3** Same periodicity method is reused for ribbed bands if
  ribbing is texture-claimed (V6).

## 8. Rig + hello / walk / bow

- **R1 Hierarchy:** ≥ 21 bones, single root, parent chain
  pelvis→spine→chest→neck→head; per side shoulder→upperArm→
  forearm→hand and thigh→shin→foot; ≥ 2 hair chains of ≥ 3
  bones (back hair + side locks or left/right back chains);
  skirt bones optional but if skirt is skinned to legs only,
  S5/S3 must still pass in walk. Joint rest positions lie
  inside their body volumes (verifier: joint within the named
  shell's bounding volume expanded 0.1 H).
- **R2 Clips in GLB:** animations named exactly `hello`,
  `walk`, `bow` (plus optional `idle`), each with channels for
  the bones it moves, duration 0.8–4.0 s, declared fps;
  `hello` is the executive's greeting wave — semantics come
  from the kept packets, not re-invented. Dance/sit remain
  abstain: no dance/sit clip may be presented as acting proof,
  and requesting one from the packet layer still abstains
  (checked at packet level, unchanged from executive PASS).
- **R3 Semantics, per word, never pooled** (from GLB playback
  joint trajectories, §9 loader):
  - *hello:* one hand rises above shoulder height, ≥ 3 wave
    direction reversals of the hand/forearm, other arm stays
    below shoulder; head pitch change ≤ 15° (it is a wave,
    not a bow).
  - *walk:* ≥ 1 full cycle, knee flexion ≥ 15° each leg
    (alternating phase), arm counter-swing ≥ 10° opposite the
    same-side leg, root vertical bob ≥ 0.01 H at 2× cycle
    frequency; treadmill (no root travel) is acceptable if
    declared — foot-skate then reported, not hidden.
  - *bow:* torso+head pitch ≥ 25° from rest, hold ≥ 4 frames
    at ≥ 90% of peak pitch, recovery overshoot ≤ 8°, feet
    planted (foot joint drift ≤ 0.03 H during bow).
- **R4 Timing quality (attainable animator bars):** ease
  present — peak/mean joint angular speed ≥ 1.3 in hello and
  bow (not linear robot motion); no pops — frame-to-frame
  joint angle step ≤ 25° at declared fps outside declared
  cuts; loop/settle — walk loop closure ≤ 0.02 H at hand/foot
  probes, hello/bow return to within 0.02 H / 5° of rest or
  declared end pose; follow-through — hair chain tip lags
  head/chest motion by 1–10 frames with decaying overshoot
  in bow or hello (cross-correlation, verifier-computed).
  Hand/procedural keyframing must be declared as such; it
  earns template credit only, never recorded-section credit.

## 9. Z-buffer renders + GLB playback (the reel defect, closed)

- **G1 Independent playback:** verifier loads the shipped GLB
  in a loader that is not builder code (e.g. a standard glTF
  viewer/library), plays `hello`/`walk`/`bow`, and captures
  frames. The reel/video, if any, must be frame-matched to
  this playback (same poses at sampled timestamps within
  render tolerance); a video that the GLB cannot reproduce =
  FAIL. GLB must be self-contained (embedded textures/buffers).
- **G2 Z-buffer proof:** proof renders use a perspective camera
  with depth buffer. Occlusion probes: in 3/4 and side views,
  far-side hime lock/arm is occluded by head/torso where
  geometry says it must be (verifier checks declared probe
  pixels/regions), and back view shows no face features.
  Painter's-algorithm renders may be included as extra art but
  earn zero proof credit.
- **G3 Render set:** turntable 8 azimuths (0–315°) at declared
  camera, front/side/back model sheet on head-unit grid,
  per-clip frame strips (start / anticipation / peak / settle)
  from G1 playback, wireframe or flat-shaded view showing
  topology, and weight-visualisation for ≥ 3 joints
  (shoulder, elbow, knee). All renders labelled with view,
  clip, frame; invented regions (D8) labelled on the sheet.
- **G4 Determinism:** rebuilding from builder source with the
  declared seed/inputs reproduces GLB hash or, if the tool
  chain is nondeterministic, reproduces all §4–§8 metrics
  within stated tolerances. Hashes of GLB + renders recorded.

## 10. Controls — must FAIL, or the bars mean nothing

Verifier runs each control through the same measurer; a control
that passes invalidates the corresponding bar (verdict capped
at PARTIAL with the broken bar named, not silently passed):

- **C1 Freeze:** rest pose held for clip duration → R3/R4 FAIL.
- **C2 Shuffle/wrong-word:** bow clip labelled hello (and one
  other permutation) → R3 semantics FAIL for that word.
- **C3 Rigid snap:** weights thresholded to argmax → S2/S3/S4 FAIL.
- **C4 Shuffled weights:** weight vectors permuted among
  vertices → S3/S5 FAIL.
- **C5 Flattened:** mesh scaled to 5% depth → V2/V3/V10 FAIL.
- **C6 Generic swap:** a generic mannequin/other character
  through §4/§7 measurer → D-anchor bars FAIL (proves anchors
  measure *her*, not any figure).
- **C7 Diagonal skirt:** plaid replaced by diagonal stripes →
  P1 FAIL.
- **C8 Fragmented:** mesh split into per-face-group shells
  (> 14 components) → M1 FAIL (calibrates the reel defect).
- **C9 Measurer calibration:** known-size test object through
  the H-unit/IoU/ΔE pipeline recovers size within 0.95–1.05×
  and ΔE00 within ±1.5 of reference computation.

## 11. Verdict, caps, ceiling

- **PASS-practise-settei-3d-template** requires: every bar in
  §4–§9 measured (unmeasured = FAIL, no waivers), all §10
  controls behaving, independent verifier recomputation from
  the GLB + renders (builder checker alone = construction
  demo, capped at PARTIAL), and manifest complete with
  invented surfaces labelled. Per-word clip results reported
  separately; one word failing caps at PARTIAL naming the word.
- **Ceiling:** this proves the approved sketch works as a 3D
  model *template* (volumes, topology, weights, rig, playback).
  It does **not** prove likeness (owner eye UNJUDGED), acting,
  unseen-motion ability, or Step 7. Internal 3D with 2D render
  output stays within the forever-2D posture as previously
  scoped; presenting this as a finished character or publishing
  it needs its own owner ruling.
- **Caps:** max 2 build iterations against this frozen
  protocol, then stop with the culprit section named (ledger
  trace: volumes vs topology vs weights vs rig vs playback).
  No retuning bars to fit iteration 2; a needed bar change is
  a new protocol version with the FAIL kept.
- **Report shape:** plain card first (what was built, per-bar
  verdicts, bottom line), then raw JSON metrics, GLB + render
  paths, hashes, control results, invented-surface list, and
  the exact frames the owner eye is asked to judge (front,
  3/4, side, hello peak, bow peak) — one small set, eye
  judging capped and explained, stop final.

## 12. What the builder may choose freely

Tool chain (procedural code, Blender-style sculpt/retopo,
parametric generation), exact topology layout, texture vs
vertex colour vs geometry for face/plaid detail, bone naming
beyond clip names, and invented leg/shoe design (labelled).
Freedom ends where measurement begins: every choice above must
still land inside §4–§10 as measured from the shipped GLB.

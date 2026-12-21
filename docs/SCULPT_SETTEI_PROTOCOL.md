# Sculpt-from-Settei Protocol — FROZEN before build

**Date frozen:** 2026-12-20. **Status:** frozen; no build, no score
in this document. Any bar changed after seeing builder numbers is a
new protocol version, and the old FAIL/PASS ledger stays.
**Owner ruling carried in:** the settei sketch is approved; the
thinking expression and the working avatar are the **same character**
as the sketch, so all three are identity sources for one girl, not
three designs. Likeness of the *model* remains owner-eye UNJUDGED
until the owner sees renders; no metric substitutes for that eye,
and the eye can cap/fail a metric PASS but never rescue a metric FAIL.
**Method ruling:** sculpt from the settei. **No reel procedural** —
the reel's parametric ring mesh, and any formula-generated
lathe/ring/SDF-surface-net mesh presented as the final topology, do
not satisfy this protocol (§4). Code-authored sculpt cages are
allowed if honestly labelled as such; they are not claimed to be
human hand-sculpting.

Short plain card:
> Same girl in sketch, thinking, and working. Sculpt her face and
> hair to the proportions those sources agree on — large low
> half-lidded eyes, bangs with gaps, tapered hime locks, long
> separated hair — not the squeezed face and straight hair columns
> of settei_3d. Then prove the sculpt works as a template:
> hello/walk/bow from the shipped GLB in an independent loader,
> z-buffer renders, controls that must fail. Owner eye UNJUDGED.

## 1. Ledger — start at settei_3d FAIL, trace the wrong section

Kept, not rebuilt, not re-proved here:

- Step-5 executive PASS 240/240 (choosing only), its packets,
  `hello = greeting wave`, abstain on dance/sit/no-plan.
- Rig/skinned-mesh knowledge from rig-template, reel, and settei_3d
  rounds as *knowledge*, not as a passed model.
- Approved settei design (`examples/design_sketch/settei_sketch.webp`,
  sha256 `b7243fcdf6030b709af011dad9326f84887f1cdd000cb578ef2d076c4e608bb3`
  at freeze; builder re-hashes and declares before building) and the
  working/idle avatar frames (`examples/design_sketch/frames/`,
  working_01–05, idle_01–05; builder hashes each file used).

Wrong section only — face/hair sculpt fidelity, face UV allocation,
weight seams, and unmeasured anchors. The settei_3d FAIL is carried
whole, independent reviewer numbers governing over builder summary:

- Face small/squeezed: one texture spanned the whole skin shell, so
  the face occupied a small band; eyes round not half-lidded, blush
  a pink stripe, no bangs gaps visible, V-neck a heart-shaped opening.
- Hair locks too straight/thick, reading as columns to the skirt,
  longer than the chin–chest canon; helmet/straight hair mass.
- Silhouette IoU 0.556 vs bar 0.75; side depth/height 0.238 vs
  ≤0.22; cardigan hem 0.69 H below hip vs hip ±0.3 H; hand exposed
  ≈65% vs ≤60%.
- Deformation: edge-stretch p99 hello 2.73 / walk 2.32 / bow 2.71
  (bar ≤1.45), max single edge 13–33× (bar ≤2.0), 807 edges with
  weight step >0.60 and seam edges never identified in the GLB —
  good p95 (0.222) and rigid 2.0% did not prevent seam tearing
  (hello sleeve-wing fin, bow sideways collapse).
- Plaid true in texture but reading chevron in render (UV wrap +
  pleats); red 9.6% of texture vs ≤8% cap. Texture evidence was
  passed off as render evidence.
- Unmeasured = FAIL items: ΔE/bangs-gap/blush/button render anchors,
  intersections, shoulder/hip widths (definition never declared),
  walk counter-swing/phase, bow hold/overshoot, several controls
  not run, argmax control number wrong (p95 0.000, not 1.0).
- Playback was the builder's own loader/rasterizer, not independent;
  no NORMAL attribute on any primitive; manifest named 4 shells
  against 8 GLB components (hands/legs unnamed).

Genuine settei_3d progress is also on the ledger and must not
regress: 8 components (reel 48), rigid vertices 2.0% (reel 76.8%),
weight-step p95 0.222 (reel 0.667), real hello/walk/bow clips in
the GLB. A PASS here does not erase the settei_3d FAIL; only the
proof score for this section resets, on fresh judging.

Fixing anything outside sculpt-from-settei (executive, packets,
abstain, practise data) is out of scope and earns no credit here.

## 2. Same-character canon — sketch + thinking + working

Sources: **S** = settei sketch (front/side/back/3-4, HEAD FRONT,
HEAD SIDE, expression row), **T** = thinking expression head in the
sketch (finger to mouth, gaze aside), **W** = working avatar frames
(headphones + laptop), **I** = idle avatar frames. The owner ruling
is that S/T/W/I are one character; the builder models the consensus,
never one frame's pose or expression as the design.

| # | Anchor | Canon | Sources |
|---|--------|-------|---------|
| D1 | Hair mass | Waist-length or longer straight black hair, blue sheen in shadow, soft volume, separated strand tips | S T W I |
| D2 | Bangs | Straight bangs with small gaps, uneven strand tips, forehead shows through gaps | S T W I |
| D3 | Hime locks | Side locks framing the face, tapered, real thickness in side view, ending chin–chest | S T W |
| D4 | Face | Large brown half-lidded eyes set low, heavy pink blush cheeks + nose bridge, small mouth, soft jaw, small chin | S T W I |
| D5 | Cardigan | Oversized beige V-neck, bulky volume, ribbed cuffs/hem/placket, dark buttons, patch pockets, sleeves covering part of hands | S W I |
| D6 | Skirt | True blue-grey/white plaid, thin red lines, plaid both directions, never diagonal/chevron in render | S I (W: fragment) |
| D7 | Proportions | Soft anime ≈6.5 head-units (sketch label 1/6.5), slender; not doll (≈5), not stick legs | S |
| D8 | Legs/shoes | **UNKNOWN in source, INVENTED in model**, labelled per component; no likeness credit | — |
| D9 | Props | Headphones/laptop (W), finger-to-mouth pose (T): working/thinking state, **not** base design; absent from template | W T |

Same-character verification (builder declares, verifier checks):

- **SC1 Source map:** manifest maps every D-anchor to its source(s)
  above; an anchor claimed from a single frame's pose/prop (D9) as
  base design = FAIL.
- **SC2 No cherry-picking:** face/hair proportion bars (§5) are bands
  spanning S HEAD FRONT, T, and W/I heads. Matching one source while
  falling outside the band the others imply = FAIL; the band is the
  consensus, pose foreshortening in W/I is why W/I corroborate
  anchors and palette but front ratios are measured against S/T.
- **SC3 Palette consensus:** hair near-black with blue sheen (S) —
  W/I render it warmer brown-black under light; declared hair base
  must sit in the §5 F9 range, not pure brown and not flat pure
  black. Cardigan beige, blush pink, eye brown likewise declared
  from ≥2 sources where available, hexes + sample points in manifest.

## 3. Builder declarations — before building, hashed

Declared after seeing numbers = new protocol. Before sculpting,
builder writes `manifest.json` (draft, hashed into the report)
declaring: settei + frame files with sha256; SC1 source map;
reference palette hexes with sample points (hair, sheen, skin, eye
brown, blush, cardigan, rib, button, plaid base/light/red); camera
(focal length, position, framing) for all proof renders; clip
durations/fps; named-component list (§6, one name per GLB connected
component, invented components flagged D8); intersection allowlist
(§6); declared weight-seam bands (§7, as named vertex-index sets or
reproducible band definitions — "seams exist" without identification
is the settei_3d defect and = FAIL); sculpt provenance (§4: cage/
sculpt source files, tool chain, licences; no GPL code vendored);
invented surfaces. Anything not declared is measured against the
strict bar, not excused. Manifest-before-build must be evidenced
(hash/timestamp in report), not merely asserted `true`.

## 4. Sculpt method — no reel procedural

- **SCULPT1 Authored form:** final mesh derives from an authored
  sculpt or control cage (hand-placed vertices/loops, subdivision,
  retopology) whose source file is shipped and hashed. Forbidden as
  final topology: reel parametric rings/lathes, SDF iso-surface /
  surface-nets output, flat slabs/planes for hair or cardigan.
  Procedural *assistance* (mirroring, subdivision, UV unwrap,
  weight smoothing) is allowed and declared.
- **SCULPT2 Topology signatures** (verifier checks source + GLB):
  source cage ≥70% quad faces before triangulation; continuous edge
  loops around each eye, mouth, neck, shoulder, elbow, wrist, hip,
  knee (named loop vertex sets in manifest); edge-length
  distribution sane for deformation — p95/p5 edge-length ratio
  ≤6 on face/hair/cardigan, no micro-edges <0.004 H outside declared
  detail (tiny surface-net edges caused settei_3d stretch blow-ups);
  no triangle edge >0.6 H on curved regions.
- **SCULPT3 Face UV allocation** (the squeezed-face root cause):
  dedicated face UV island; face region ≥25% of the head texture's
  used UV area and ≥512 px effective texture width across the face,
  or equivalent vertex-colour/geometry detail at that resolution.
  One texture stretched over the whole skin shell = FAIL by
  construction, however good the texture painting is.
- **SCULPT4 Honest label:** report states exactly what was authored
  how (e.g. "code-authored sculpt cage + subdivision"). Claiming
  hand-sculpted/retopologised craft that did not happen = FAIL.

## 5. Face & hair proportions — measured vs sketch + thinking

All lengths in head-units H. **H is defined once:** distance from
crown of the head skin shell (hair volume above skull excluded,
≤0.08 H of it allowed) to chin tip, rest pose, from named landmark
vertices declared in the manifest and recomputed by the verifier
from the GLB. H provenance unstated = FAIL (settei_3d defect).
Face/hair bars are measured in the front orthographic z-buffer
head close-up (§9) **and** from GLB landmarks; both must pass.
Unmeasured anchor = FAIL.

### Face (F)

- **F1 Head/body:** total height 6.0–6.9 H (sketch 6.5); head skin
  width at cheeks 0.62–0.82 H; jaw width 0.42–0.62 H, tapering to a
  small chin (chin width ≤0.30 H); shoulder silhouette width
  1.1–1.6 H and hip silhouette width 0.9–1.4 H — *silhouette* widths
  at declared height bands, definition frozen here, not joint
  separation (settei_3d ambiguity closed).
- **F2 Eye line low:** eye centres 0.50–0.62 H below crown; bangs
  bottom edge (median) 0.36–0.50 H below crown, leaving a
  bangs-to-eye gap of 0.04–0.16 H. Eyes at mid-head or higher, or
  bangs touching the lash line, = FAIL (doll/stare drift).
- **F3 Eyes large, half-lidded:** each visible eye width
  0.15–0.23 H, visible height 0.07–0.13 H, width/height 1.4–2.4
  (round googly ≈1.0 = FAIL); inner inter-eye gap 0.75–1.35× eye
  width; outer eye span 0.48–0.68 H and ≤0.90× cheek width; upper
  lid/lash line covers ≥25% of the declared full-eye height;
  left/right eye width ratio 0.85–1.18.
- **F4 Eye construction:** brown iris (ΔE00 ≤12 vs declared eye hex,
  sampled in render), darker pupil, ≥1 white highlight per eye,
  dark upper lash line distinguishable from iris (ΔE00 ≥10 or
  geometry), gaze not crossed/divergent in rest pose. Texture-only
  eyes are allowed only inside the SCULPT3 face island and must
  still pass F3 in render pixels (each eye ≥40 px wide in the
  1024-px head close-up).
- **F5 Nose/mouth small:** nose tip 0.68–0.80 H below crown, mouth
  centre 0.78–0.90 H, mouth width 0.07–0.15 H and ≤0.8× eye width.
  Large/open rest mouth = FAIL (thinking/surprised are expressions,
  not rest).
- **F6 Blush field:** pink regions on both cheeks **and** nose
  bridge in front render, ΔE00 ≤14 vs declared blush hex, each cheek
  ≥0.5% of face-box area, left/right ratio 0.5–2.0, blush centred
  below eye line. A single pink stripe across the face (settei_3d)
  fails the two-cheek + bridge structure.
- **F7 Side profile:** nose protrudes 0.03–0.10 H beyond the
  forehead–chin line; chin recessed behind nose tip; eye does not
  protrude as a sphere beyond the brow–cheek line; jaw tapers
  (side silhouette, §9). Flat mask face = FAIL.
- **F8 Bangs:** ≥3 gaps with forehead/skin visible inside the bangs
  band (each ≥0.2% of face-box area), bangs cover ≥50% of forehead
  width, ≥5 strand separations (grooves/notches), bottom-edge tip
  heights uneven (range 0.02–0.10 H — ruler-straight helmet edge
  = FAIL, ragged >0.10 H = FAIL).
- **F9 Palette in render:** each declared colour sampled from its
  render region, ΔE00 ≤12 vs manifest hex (hair sheen ≤16); hair
  base near-black (L* ≤25) with sheen/highlight pixels 3–25% of the
  hair region (solid black slab and brown hair both FAIL, SC3).
  Verifier recomputes ΔE00; builder numbers alone earn nothing.

### Hair (HA)

- **HA1 Mass:** back hair lowest tip ≥3.2 H below crown (waist+);
  hair depth at shoulder height ≥0.45 H; hair width at shoulders
  1.0–1.5 H; front hair outer width at cheek height 0.95–1.30 H.
  Flat back panel fails depth.
- **HA2 Hime locks tapered, not columns:** each lock root width
  (front) 0.14–0.28 H, mid width 0.10–0.22 H, tip width ≤0.55× root
  and ≤0.12 H; thickness (side extent) 0.08–0.20 H (plane = FAIL);
  tip ends between chin and chest (1.0–1.55 H below crown);
  ≥2 strand tips or a declared groove per lock. Constant-width
  lock (tip >0.55× root) is the settei_3d column defect = FAIL.
- **HA3 Strand separation:** back hair ≥5 separated tips with tip
  height range ≥0.15 H; back mass width at tip region ≤0.65× width
  at shoulders (tapered mass, not a curtain slab); front strands
  fall over the cardigan on both sides reaching ≥2.2 H below crown
  (S/W consensus), each front strand tapered like HA2.
- **HA4 Crown volume:** hair over skull follows head form with soft
  volume — crown hair thickness 0.03–0.12 H above skin crown, no
  helmet step at the bangs root (silhouette curvature continuous
  in side view; verifier checks no >30° silhouette kink at bangs
  root outside declared strand notches).

### Body/costume carry-over bars (B) — settei_3d definitions fixed

- **B1 Cardigan:** torso width (sleeves excluded, declared height
  band) ≥1.25× body torso beneath or ≥1.35 H absolute; hem at hip
  level ±0.3 H (hip = hip joint height, declared); sleeve diameter
  at forearm ≥0.28 H; cuff past wrist, ≤60% of hand length exposed.
  V-neck opening ≥1% of torso-box area in front render; ≥3 dark
  buttons, ≥2 patch pockets, ribbed cuff/hem/placket distinguishable
  (ΔE00 ≥4 or declared rib periodicity) — all measured in render.
- **B2 Skirt:** hem width ≥1.3× waist width, hem depth ≥0.55× hem
  width, length consistent front/side/back within 0.15 H.
- **B3 Plaid in render:** periodic structure both axes in the front
  **render** skirt region (autocorrelation peak ≥0.3 at declared
  period each axis; texture-only evidence = FAIL, settei_3d
  chevron defect); plaid lines median angle deviation from
  vertical/horizontal ≤15° in render; blue-grey base + light bands
  + thin red lines, red 0.5–8% of render skirt region.
- **B4 Silhouette vs settei:** front silhouette IoU ≥0.75 against
  the settei front figure over the **common visible region only**
  (crown to skirt hem; invented legs excluded — sketch is cropped,
  full-body IoU was ill-defined). Verifier builds the mask, aligns
  by crown/hem landmarks, publishes mask + alignment; per-region
  IoU head/hair, cardigan, skirt each ≥0.65 so a good torso cannot
  hide a wrong face/hair. Side depth/height 0.10–0.22, side/front
  width ≥0.45; back hair covers ≥60% of torso width, no mirrored
  face.

## 6. Topology & connected mesh

Measured by verifier directly from the GLB, not builder source.

- **M1 Components:** ≤14 connected components, **every** component
  named in the manifest with design purpose and invented flag where
  D8 applies (manifest count must equal GLB component count);
  ≥90% of triangles in the 6 largest; no component <20 triangles
  unless declared button/eye detail.
- **M2 Manifold-ish:** degenerate triangles 0; non-manifold edges
  ≤1%; boundary edges only on declared open shells, ≤3%; consistent
  winding; **NORMAL attribute present** on every primitive and
  agreeing with winding on ≥98% of triangles (absent normals =
  FAIL, settei_3d defect).
- **M3 Intersections:** BVH triangle–triangle pairs outside the
  pre-declared named-shell allowlist ≤50 pairs and ≤0.5% of
  triangles; allowlisted penetration ≤0.05 H, never through-and-out
  the far side. Unmeasured = FAIL; allowlist declared after
  measuring = FAIL.
- **M4 Resolution:** 3,000–60,000 triangles; UV or vertex colour on
  every vertex; plaid/face detail embedded in the GLB as shipped.

## 7. Skin weights & deformation

From GLB `JOINTS_0`/`WEIGHTS_0`, recomputed by verifier.

- **S1 Coverage:** ≤4 influences, weights sum 1 ±1e-3, no neg/NaN.
- **S2 Not rigid:** rigid vertices (max weight ≥0.99) ≤45%,
  multi-bone (≥2 influences ≥0.05) ≥35% (settei_3d 2.0%/92.9% must
  not regress past these bars).
- **S3 Smooth gradients:** adjacent-vertex weight step L1: p95
  ≤0.30, max ≤0.60 outside pre-declared seam bands (§3, identified
  vertex sets, ≤2% of edges). Unidentified seams = FAIL even if
  percentiles pass.
- **S4 Joint bands blend:** shoulder/elbow/wrist/hip/knee/neck bands
  (within 0.15 H of joint): ≥50% multi-bone (≥2 ≥0.10), median
  max-weight ≥0.6 (blended, not soup).
- **S5 Deformation:** under hello/walk/bow peak poses, edge stretch
  p99 ≤1.45× rest and **no edge >2.0×** (settei_3d max 13–33×);
  per-shell volume 0.75–1.30×; hand/head/foot probes within 0.02 H
  of bone-transformed offsets; no silhouette fin/spike (cardigan
  shell silhouette area in hello peak ≤1.35× rest-pose area at same
  camera — the sleeve-wing check). Analytic LBS from GLB matches
  independent-loader playback within 1e-3 H at sampled frames.

## 8. Rig + hello / walk / bow template

- **R1 Hierarchy:** ≥21 bones, single root, pelvis→spine→chest→
  neck→head; per side shoulder→upperArm→forearm→hand,
  thigh→shin→foot; ≥2 hair chains of ≥3 bones; joints inside their
  body volumes (bounding volume +0.1 H).
- **R2 Clips:** GLB animations named exactly `hello`, `walk`, `bow`
  (optional `idle`), 0.8–4.0 s, declared fps. `hello` is the kept
  executive greeting wave. Dance/sit remain abstain at packet level;
  no dance/sit clip presented as acting proof.
- **R3 Semantics per word, never pooled** (independent-loader joint
  trajectories, §9; definitions frozen here):
  - *hello:* one hand above shoulder, ≥3 wave reversals, other arm
    below shoulder, head pitch change ≤15°.
  - *walk:* ≥1 full cycle, knee flexion ≥15° each leg alternating
    phase, arm counter-swing ≥10° opposite same-side leg (measured,
    not asserted), root bob ≥0.01 H at 2× cycle frequency;
    treadmill acceptable if declared, foot-skate reported.
  - *bow:* torso pitch = angle of pelvis→chest vector from rest
    ≥25° (local spine rotations at differing phases do not count —
    settei_3d ambiguity closed), hold ≥4 frames at ≥90% peak,
    overshoot ≤8°, foot drift ≤0.03 H.
- **R4 Timing:** ease present (peak/mean joint angular speed ≥1.3
  in hello/bow); no pops (frame step ≤25° at declared fps outside
  declared cuts); walk loop closure ≤0.02 H at probes, hello/bow
  settle within 0.02 H / 5°; hair-tip follow-through lag 1–10
  frames with decaying overshoot in bow or hello. Keyframe
  provenance declared; template credit only, never recorded-section
  credit.

## 9. Z-buffer renders + independent GLB playback

- **G1 Independent playback:** verifier loads the shipped GLB in a
  standard loader that is not builder code (e.g. pygltflib/trimesh/
  Blender import) plus verifier's own parser, plays hello/walk/bow,
  captures frames. Builder `playback.py` output earns zero proof
  credit. Any video must frame-match independent playback at sampled
  timestamps or FAIL. GLB self-contained (embedded textures/buffers).
- **G2 Z-buffer proof:** perspective camera with depth buffer;
  occlusion probes in 3/4 and side views (far hime lock/arm occluded
  where geometry requires), back view shows no face. Painter's
  renders earn zero proof credit.
- **G3 Render set:** turntable 8 azimuths; front/side/back model
  sheet on head-unit grid; **head close-ups front + side + 3/4 at
  ≥1024 px** (face bars F1–F9 are judged there, not on full-body
  thumbnails); per-clip strips (start/anticipation/peak/settle)
  from G1; wireframe/flat topology view; weight visualisation for
  shoulder/elbow/knee in rest pose. All labelled view/clip/frame;
  invented regions labelled on the sheet.
- **G4 Determinism:** rebuild from declared source/seed reproduces
  GLB hash or all §5–§8 metrics within stated tolerances; hashes of
  GLB, cage source, renders recorded.

## 10. Controls — must FAIL, or the bars mean nothing

Verifier runs each control through the same measurer; a control that
passes invalidates the corresponding bar (verdict capped PARTIAL,
broken bar named):

- **C1 Freeze:** rest pose held → R3/R4 FAIL.
- **C2 Wrong-word:** bow clip labelled hello (+ one permutation) →
  R3 FAIL for that word.
- **C3 Rigid snap:** weights thresholded to argmax → S2 FAIL
  (rigid 100%). Note frozen expectation: argmax weight-step p95 can
  be 0.000 — claiming p95 ≈1.0 for this control is itself a
  measurer error (settei_3d defect); S3 is calibrated by C4.
- **C4 Shuffled weights:** weight vectors permuted → S3/S5 FAIL.
- **C5 Flattened:** mesh scaled to 5% depth → HA1/HA2/B4 FAIL.
- **C6 Generic swap:** generic mannequin/other character → F/HA/B
  anchor bars FAIL (anchors measure *her*, not any figure).
- **C7 Squeezed face:** face features/UV scaled to 0.7× (the
  settei_3d defect, reproduced deliberately) → F3/F4/F6 FAIL.
- **C8 Hair columns:** hime locks replaced by constant-width locks
  of equal length → HA2 FAIL; solid fringe → F8 FAIL.
- **C9 Diagonal/chevron skirt:** plaid replaced by diagonal stripes
  or render-distorted chevron → B3 FAIL.
- **C10 Fragmented:** mesh split into >14 components → M1 FAIL.
- **C11 Measurer calibration:** known-size test object through the
  H/IoU/ΔE/landmark pipeline recovers size 0.95–1.05×, ΔE00 within
  ±1.5, eye-ratio within ±5% of ground truth.

Controls are measured FAILs with numbers, not assertions; a control
not run = unmeasured = FAIL for its bar family.

## 11. Verdict, caps, ceiling

- **PASS-practise-sculpt-settei-template** requires: every bar in
  §2–§9 measured (unmeasured = FAIL, no waivers), all §10 controls
  behaving, independent verifier recomputation from GLB + renders
  (builder checker alone = construction demo, capped PARTIAL),
  manifest complete with invented surfaces labelled per component.
  Per-word clip results separate; one word failing caps at PARTIAL
  naming the word. Face/hair bars (F/HA) failing caps at PARTIAL
  naming the culprit even if template mechanics pass — that is the
  section this protocol exists to fix.
- **Ceiling:** proves the approved sketch, as the same character in
  thinking/working, can be sculpted into a working 3D model
  *template* (face/hair proportions, volumes, topology, weights,
  rig, playback). It does **not** prove likeness (owner eye
  UNJUDGED, can cap/fail, never rescue), acting, unseen-motion
  ability, or Step 7. Internal 3D with 2D render output stays within
  forever-2D posture as previously scoped; publishing or presenting
  as finished character needs its own owner ruling.
- **Caps:** max 2 build iterations against this frozen protocol,
  then stop with culprit section named (ledger trace: face sculpt
  vs hair sculpt vs UV vs topology vs weights vs rig vs playback).
  No retuning bars to fit iteration 2; a needed bar change is a new
  protocol version with the FAIL kept.
- **Report shape:** plain card first (what was sculpted, per-bar
  verdicts, bottom line), then raw JSON metrics, GLB/cage/render
  paths + hashes, control numbers, invented list, SC1 source map,
  and the exact small frame set the owner eye is asked to judge
  (head front close-up, 3/4, side, full front, hello peak, bow
  peak) — eye judging capped, explained, stop final.

## 12. What the builder may choose freely

Sculpt tool chain within §4 (cage authoring, subdivision, retopo,
texture painting), exact loop layout, texture vs vertex colour vs
geometry for face/plaid detail within SCULPT3, bone naming beyond
clip names, invented leg/shoe design (labelled). Freedom ends where
measurement begins: every choice must land inside §2–§10 as measured
from the shipped GLB and independent renders.

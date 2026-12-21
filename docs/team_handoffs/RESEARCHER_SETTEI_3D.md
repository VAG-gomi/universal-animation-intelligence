# Researcher — Connection Map: Settei → 3D

Role: researcher, connection map only. No model built, no proof claimed,
no Step 7 earned by this note.

Read/viewed directly: `docs/DESIGN_SKETCH.md`, `docs/REEL_CHARACTER.md`,
`examples/design_sketch/settei_sketch.webp`, `comparison.png`,
`frames/working_*.png` + `idle_*.png` (listed),
`examples/reel_character/build.py` (435 lines, read whole),
`RESEARCHER_DESIGN_SKETCH.md`, `REVIEWER_DESIGN_SKETCH.md`,
`VERIFIER_DESIGN_SKETCH.md`, reel `out/metrics.json`.

## 0. Correction first: there are no "approved anchors" yet

OBSERVED in the record: the settei is a **candidate** design.
`DESIGN_SKETCH.md`: "Likeness owner eye UNJUDGED… Next: Owner eye on
sketch: is this her design? Only then rebuild model from settei."
Reviewer: FAIL kept (protocol B1–B9 unmeasured, B10 owner acceptance
open), "near-sister face" drift risk. Verifier: no rebuild authorised
there. Therefore everything below maps **candidate anchors,
conditional on owner ruling**. Building the 3D model before that ruling
repeats the reel error one level up: modelling an unapproved design
very carefully. The map is still worth fixing now so that, if approved,
no stage re-invents the design; if rejected, only the anchor column
changes, the pipeline column survives.

Ledger trace (carried, not re-opened): Step 5 executive PASS 240/240,
packets, hello = greeting wave, abstain, reel FAIL kept, likeness
UNKNOWN, not acting. Wrong section only: design → geometry translation.
Fix that section; never zero, never patch the reel mesh cosmetically.

## 1. Connection map (whole chain)

```
reference (identity) + working/idle frames (style bridge, props)
        │
        ▼
SETTEI (candidate) ── owner eye ruling ──► anchors LOCKED or redrawn
        │  + invention list ruled (legs/side/back, §5)
        ▼
MEASUREMENT LOCK   landmarks in head-units from front/side/back/3-4;
                   palette hexes sampled; button count, hems, hair
                   endpoints resolved to ONE number each
        │
        ▼
BLOCKOUT VOLUMES   primary masses only (hair / head / cardigan /
                   skirt / limbs), silhouette-checked front+side+back
                   against settei overlay before any detail
        │
        ▼
SCULPT             secondary form: clumps, folds, pleats, face plane
        │
        ▼
RETOPO + UV        quad loops where she bends/expresses; UVs carry
                   plaid, blush, ribbing, eye — not vertex colour
        │
        ▼
MATERIAL           toon/cel: brown line (inverted hull or shader),
                   2-step shadow, hair gloss band + blue sheen
        │
        ▼
RIG + SKIN         skeleton re-proportioned to settei; joint-band
                   weights; hair/skirt secondary chains; face morphs
        │
        ▼
POSE/EXPRESSION TEST  hello / bow / shy / working extremes;
                   interpenetration, edge-stretch, silhouette IoU,
                   anchor ΔE measured (z-buffer render, not painter)
        │
        ▼
OWNER EYE          likeness vs settei, then vs reference. No metric
                   substitutes. Executive chooses purpose/pose on
                   top of this; it cannot fix a wrong body.
```

Rule of the map: each stage measures against the settei lock, not
against the reference directly and never against the reel model. The
reel model is a wrong-design control/baseline, not a starting mesh.

## 2. Anchor → sculpt volume / topology / skin / rig

Candidate anchors A1–A8 (verifier naming) + proportions, hands,
expressions, palette. "Volume" = primary mass to block out first;
detail never rescues a wrong primary mass (the reel lesson).

| Anchor (settei) | Sculpt volume | Topology / UV | Skin / rig |
|---|---|---|---|
| Proportions ~1/6.5 heads, soft, slender (claimed on sheet, **unverifiable**: turnaround cropped mid-thigh) | Lock total height, chin/shoulder/waist/hip/knee/ankle in head-units *after* legs ruled (§5). Head larger, legs shorter/softer than reel (reel bbox 1.68 m, head Øy 0.29 m ≈ 5.8 heads, hip→ankle 0.81 m ≈ 48% of height — doll/stick read) | One measurement table drives every mesh; no part modelled to its own scale | Skeleton joint positions re-derived from the same table; reel bone coordinates discarded, bone *names/hierarchy* kept (§3) |
| A8 Silhouette hair mass: huge volume > skull, three readable masses (hair / cardigan / skirt) | Hair is the largest dark mass; crown volume above skull, width past shoulders, back mass with real depth (side view is where reel collapsed to a line) | Separate hair meshes (cap, bangs, 2 side locks, back mass), each closed/thickened, never flat panels | Hair secondary chains (§ below); silhouette test black-fill front/side/back vs settei before detail |
| A1 Bangs: straight fringe, small gaps, uneven tips above eyes | Fringe as 5–7 clump volumes following forehead curve, tips at locked height above eye line | Gaps are real separations between clumps (or alpha cards with thickness read), not colour stripes; tip vertices individually placed | Rigid to head (no lag on bangs); clump roots welded into cap volume so head turns don't open seams |
| A2 Waist+ black hair, hime side locks, blue sheen in shadow, separated strand ends | Side locks: tapered volumes in front of shoulders to chest/hip, pointed ends; back mass to below cardigan hem, layered pointed endpoints; crown highlight band as form, sheen as material | Clump-level loops running root→tip (flow topology), density at tips; strand separation inside clumps via texture/normal, not geometry per strand | Multi-segment chains: ≥3 bones per side lock, back mass split L/C/R chains ≥3 each, spring/lag with limits + collision vs cardigan/skirt. Reel has 1 bone per lock/back — replace |
| Face shape: soft jaw, small chin, full cheeks, eyes low | Flat-ish anime face plane (not ellipsoid): cheek fullness, narrow jaw taper, tiny chin; nose near-absent (small shadow form only) | Concentric loops around eyes/mouth, radial flow over cheeks; enough density for lid/mouth morphs without pinching | Head/neck weights with jaw gradient; expression morphs (below), no facial bones needed at this scale |
| A3 Brown eyes: large, heavy upper lash, half-lidded shy gaze, highlight | Eye as shallow socket + lash ribbon geometry proud of face plane; iris disc slightly domed, **not** protruding eyeball spheres (reel googly failure) | Eye UV island: iris/pupil/highlight painted, lash shape in geometry+texture; lid loop follows lash line for blink/half-lid morph | Eye-aim (gaze aside/down = shy default), lid morphs: open / half (default) / closed / surprised; brow morphs thin/raised |
| A4 Blush: wide pink field across cheeks **and nose bridge**, heavy in shy state | No volume. Flat on skin | Face texture/decal with soft falloff; three locked states (none / soft field / hatched field) as texture swap or morph-blended decal opacity — never two geometry discs (reel) | Follows face morphs via UV; state driven by expression recipe, not by bone |
| Mouth: small, shy | Tiny lip form, mostly texture + slight geometry for open/surprise | Mouth loop ring, inner-mouth only if surprised/working states need it | Morphs: closed-small / small smile / open-o / thinking; coupled with brow+lid+blush recipes from expression row |
| Expressions (sheet: shy blush, small smile, surprised, thinking; missing neutral, working/focused) | Same head, no re-sculpt per expression | Morph target set on shared topology; every morph checked for lash/blush distortion | Expression = recipe (brow+lid+gaze+mouth+blush state), selectable by executive packet; shy is default, not neutral |
| A5 Cardigan: oversized beige V-neck, bulky volume hiding torso, dropped shoulder, sleeves cover part of hands | Garment shell offset from torso: shoulder point dropped below anatomical shoulder, chest volume soft/flat (no bust sculpting through knit), hem at hip, sleeve volume baggy tapering to cuff | Separate garment mesh; V opening is a real boundary loop with placket strip geometry; ribbed cuff/hem/placket as band geometry + rib texture/normal; buttons = small geometry discs, count locked (sheet front vs detail disagree — resolve at measurement lock, reference crop hides rest = UNKNOWN); patch pockets = geometry with thickness + ribbed top, not flat panels | Weights: torso bands pelvis→spine→chest, sleeves shoulder→elbow→wrist with armpit blend; hem/cuff slight lag bones optional; collision vs hair locks and skirt in bow/hello extremes |
| A6 Skirt: blue-grey/white true plaid, thin red lines, soft pleats | A-line volume from waistband, pleat depth soft, hem height locked relative to knee once legs ruled | Radial pleat topology (loop per pleat fold), waistband band; **UV plaid tile** repeat locked to skirt width, bands both directions, red = thin accent. Vertex-colour plaid (reel) shears into diagonal stripes across large triangles — replace with texture | Ring of 6–8 skirt bones (or cloth-lite spring ring) + hip weights; pleats must not collapse in walk/bow; reel single `skirt` bone — replace |
| Hands: slim, fingers read, sleeve covers part of hand (detail panel; turnaround hands vanish — inconsistency to lock) | Palm + finger volumes at settei scale (detail panel reads long/adult — lock against head size) | Finger loops, thumb present (reel: ellipsoid + 4 stub tubes, no thumb) | Finger bones (≥2 per finger + thumb) if hands act (shy hand-to-chin, hello wave, working keyboard); wrist weight gradient into cuff |
| Palette: black hair / beige cardigan / pink blush / plaid (swatches on sheet, no hex) | — | Sample hexes from reference at measurement lock; lit/shadow pairs per material; ΔE00 ≤ 6 bar (verifier B6) measured on render, not swatch eyeballing | Toon shader: 2-step cel shadow, warm brown outline, hair gloss band + blue-grey shadow underlayer; vertex colour + abs() shading (reel) cannot express any of this — replace |

Props (headphones, laptop): separate prop meshes on a working-state
layer, beige matched to cardigan, attach points head/hand/desk.
Never part of base silhouette, never skinned into the body mesh.

## 3. Reel `build.py` — reuse vs replace (ledger, exact)

OBSERVED in code: parametric primitives `tube()/ellipsoid()/lathe()/
panel()` append disconnected shells into one vertex list (no welding,
no UVs, no normals, vertex colour only); 4,925 verts / 8,880 tris;
21 bones FK; analytic weights by height/tube-index with smoothstep;
linear-blend `deform()`; painter renderer (`render()`, far→near
polygons, `abs()` shading, no z-buffer); GLB export with skin +
top-4 JOINTS/WEIGHTS + hello/walk/bow clips (31 samples, 42 channels);
metrics excursion + edge stretch.

**REUSE (knowledge/pipeline, carried forward):**
- Executive PASS, packets, hello = greeting-wave, abstain — untouched.
- Bone naming + hierarchy shape (pelvis→spine→chest→neck→head, arms,
  legs) as the *starting* skeleton, re-proportioned; add clavicles,
  fingers, eye-aim, hair/skirt chains.
- Pose-track timing craft in `pose()`: anticipation dip, ease
  smoothstep, hair/skirt lag after torso stops, counter-swing, root
  bob — re-keyed onto the new rig, values re-tuned, principle kept.
- GLB export path (skin, inverse bind, sampled clips) — extend with
  UVs, normals, materials/textures, morph targets.
- Metrics harness: excursion paths, edge-stretch percentiles,
  weight-sum/multi-bone fractions — extend with silhouette IoU vs
  settei, anchor ΔE, interpenetration depth, cross-view ±2%.
  Fix known metric bug: `hair_lowest_y = 0.0` (dark-colour threshold
  catches shoes/buttons); report max edge stretch too (bow max 1.32,
  walk max 1.22 — p99 ≤ 1.04 alone hid this).
- `tube/lathe` primitives as **blockout only** for primary masses
  before sculpt — their one legitimate remaining job.
- Smoothstep weight-blend idea as initial auto-weights seed, then
  hand-painted joint bands.

**REPLACE (wrong-design section, do not patch):**
- Every vertex position/proportion (5.8-head doll, stick legs).
- Hair: cap shell + flat bangs panel (`z=0.105−0.55x²`) + flat back
  panel + elliptical tubes = slabs; colour-stripe strand separations.
- Face: protruding ellipsoid eyes/iris/pupil/highlight/blush discs/
  nose dot; thick tube brows.
- Cardigan: lathe tube, V-neck and placket painted in `card_color()`,
  flat pocket panels, no ribbing geometry, no dropped shoulder.
- Skirt plaid: vertex-colour `plaid()` (diagonal-stripe failure);
  single skirt bone.
- Legs/shoes: uniform tubes + ellipsoid shoe blobs (also invented, §5).
- Hands: ellipsoid + 4 finger stubs, no thumb, detached read.
- Weights as final: 76.8% verts rigid (>0.99 single bone), only 22%
  multi-bone; analytic bands ignore armpit/hip/hair collision zones.
- Rig limits: FK only, no IK, no clavicle/twist, hair "chains" in
  `REEL_CHARACTER.md` are single bones in code (`hair_l/r/back`).
- Renderer: painter + faceted vertex colour cannot judge likeness;
  z-buffer toon render required for any future proof.
- One merged mesh: body/garment/hair/props must be separate meshes
  with own materials (still one skinned character in GLB).

## 4. Skin/rig targets the settei forces (summary)

- Joint bands with ≥3 loop rows at elbow/knee/shoulder/hip; shoulder
  blend chest+clavicle+upper-arm so dropped cardigan shoulder doesn't
  tear in hello raise; hip blend pelvis+thigh+skirt ring for walk/bow.
- Secondary motion is design, not garnish: hair locks, back mass,
  skirt ring, cardigan hem — spring/lag with angle limits and
  body/garment collision; deterministic (seeded/fixed-step) so proofs
  reproduce; freeze control (lag = 0) kept from reel metrics habit.
- Face rig = morph recipes + eye aim + blush state; executive selects
  expression by purpose (shy default, hello smile, bow eyes-down,
  working gaze-down) — connection point executive ↔ design.
- Pose-test extremes before any reel: hello raise, bow hold, shy
  hands-to-chin, working seated (props), walk only if legs ruled.

## 5. Invented / UNKNOWN — quarantined, never silent

The settei itself crops mid-thigh and labels back "no back detail";
reference and working frames crop/occlude the same regions. INVENTED
until owner rules or supplies; each item tagged `INVENTED_` in scene
naming/materials and excluded from any likeness claim:

- **Legs**: length (hence true head-unit count), knee/calf/ankle form,
  skin vs socks/tights, stance. Reel stick legs are invention, and
  the sheet's 1/6.5 claim cannot be verified without them.
- **Shoes/feet**: entirely unseen. Reel black blobs = invention.
- **Skirt length vs knee**: hem visible on sheet, knee not — ratio
  unknown; pleat count/depth at back unknown.
- **Side view**: hair depth/profile, face profile (nose/lip/chin
  projection), cardigan back drape, ear form/position (head-side
  panel shows an ear — invented), side-lock thickness.
- **Back view**: back hair mass width/endpoints/layering, cardigan
  back (seams, hem behaviour), skirt back pleats, whether hair covers
  cardigan back (sheet shows it does — invented, lock or change).
- **Under V-neck**: skin vs white inner top — reel painted pale
  triangle; reference ambiguous. Rule at measurement lock.
- **Button count**: sheet front vs cardigan detail disagree (reviewer:
  4 vs 3); reference shows 3 visible, rest crop-hidden UNKNOWN.
- **Expressions** beyond shy: smile/surprised/thinking are designed,
  not observed; neutral + working/focused missing from sheet.
- **Hands** at turnaround scale; finger length from detail panel.
- **Hair endpoints** differ by view on sheet (side longer than front,
  3/4 skirt flares) — cross-view lock needed (verifier B5 ±2%).

Options for owner (one recommendation): (a) rule the invention list
as declared design (fastest; likeness claim then covers only
observed anchors), (b) supply/rule legs+shoes+back specifics first,
(c) accept sheet as-is including its inventions as canon. Recommended:
(a) with (c) for side/back hair only if owner eye approves the sheet —
legs/shoes stay declared invention either way, because no source
shows them.

## 6. Gates before/during rebuild (bars fixed first)

1. Owner eye on settei (B10) + invention ruling (§5). No ruling → no
   sculpt. Cheapest place to fail is still the sheet.
2. Measurement lock table signed off in-file: head-units, landmarks,
   hexes, button count, hems, hair endpoints, plaid repeat.
3. Blockout silhouette IoU vs settei front/side/back + black-fill
   three-mass read; fail here = fix volumes, not details.
4. Retopo/UV check: loops at joints/face/pleats, plaid tile straight
   in render (no diagonal shear), blush field continuous over nose.
5. Rig pose extremes: interpenetration measured, edge-stretch p99
   **and** max reported, weights sum = 1, rigid-vert fraction down
   from reel 76.8% in bend zones.
6. Z-buffer toon render; anchor ΔE00, silhouette IoU vs reference
   where reference actually shows the anchor; invented regions
   masked out of scoring and labelled in every sheet.
7. Owner eye on model vs settei, then vs reference. Likeness stays
   UNKNOWN until then; FAIL kept whole if any bar unmeasured.

## 7. Bottom line

Settei → 3D is a translation with a lock at every joint: approved
anchors → measured landmarks → primary volumes → sculpt → loop
topology + UV-carried detail (plaid/blush/eye/ribbing) → toon
material → re-proportioned rig with hair/skirt secondary chains and
face-morph recipes → measured pose test → owner eye. From the reel,
keep the executive, pose-timing craft, GLB/metrics pipeline, and
bone names; replace every vertex, the vertex-colour detail system,
single-bone secondaries, and the painter renderer. Legs, shoes,
side/back specifics remain declared invention until ruled — the
model must show that label, not hide it.

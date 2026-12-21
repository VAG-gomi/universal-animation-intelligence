# Researcher — Anime 3D still form from front+side settei, without hallucination

Status: RESEARCH ONLY. No build, no mesh, no acting claim. Owner eye UNJUDGED.

## 0. Only allowed sources (hard constraint)

1. Permanent left 1D sketch (owner-eye verified, no more fixes):
   `examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`
   sha256 `429065ecac6df5941cbc0bd0249fe0620b3be822971c0d90188787b8341fd4bf`
   (see `docs/ONE_D_SKETCH.md`).
2. Legs-complete 2D ladder only: `stage1_1d_illustration_legs.webp`,
   `stage2_2d_sketch_legs.webp`, `stage3_2d_illustration_legs.webp`
   in `examples/dimension_ladder/out/` (hashes in
   `examples/three_d_left_fresh/README.md`).

Banned as form/topology/reference: every inherited/previous 3D mesh
(reel, settei-3D, sculpt, final, anime-toon/full, deleted ladder model),
the deleted right scaffold, procedural loft rings / slab hair / slab
cardigan, and any imposed proportion number (e.g. a 6.5-head bar).
The left sketch's own proportions are the authority. Web sources below
supply *method only* — never identity, proportions, or features.

## 1. Core fact: front+side underdetermines 3D

OBSERVED (geometry): front view fixes width×height (x,y); side fixes
depth×height (z,y); shared y-landmarks (crown, chin, shoulder, waist,
hem, knee, ankle, ground) must agree in both, or the views are not one
body. A model sheet / turnaround exists precisely to hold those
proportions identical across views with horizontal guidelines [1][2].

INFERRED limit: two silhouettes give only an outer bound (visual hull =
intersection of the two silhouette volumes), not the surface. Silhouettes
cannot show concavities that never change the outline, exact surface
depth inside the outline, or the back; many different 3D shapes share
the same two silhouettes [3][4]. Therefore "derived without
hallucination" cannot mean "uniquely recovered." It means:

- every visible contour/landmark traces to a named line in source 1 or 2;
- everything between/inside/behind is labelled UNKNOWN or declared
  interpolation (see §5), never presented as read from the sketch;
- no feature is added because anime characters "usually" have it.

Anti-hallucination test for any proposed element: *point to the exact
front line and the exact side line (or ladder colour area) it comes
from.* No pointer → it does not enter the still form.

## 2. Silhouette derivation (the still form's skeleton)

1. **Register first.** Scale/align front and side on shared y-landmarks
   measured from the left sketch itself; record the landmark table.
   If a landmark disagrees between views, that is a source conflict to
   report — do not silently warp the permanent sketch to fit.
2. **Contour inventory.** List each outer contour segment front and side
   (hair mass edge, cheek/jaw, shoulder slope, cardigan side/hem,
   skirt flare/pleat tips, leg taper, shoe). These two contour sets are
   hard constraints: an orthographic front render must reproduce the
   front contour, side render the side contour.
3. **Cross-sections are interpolation, declared.** At each landmark
   height, front gives width, side gives depth; the section shape
   between those four extents (round vs flattened face, cardigan
   drape) is NOT in the sources. Choose the simplest smooth section
   that hits both extents, mark it INTERPOLATED, and keep it revisable
   by owner eye. Flattened face plane + minimal nose is standard anime
   practice [5], but here it is a declared choice, not a reading.
4. **Symmetry is an assumption, flagged.** Front view suggests left/right
   symmetry; side view cannot confirm it. Mirror only where the front
   drawing is symmetric; keep drawn asymmetries (hair parting, blush,
   plaid) as drawn. Note the assumption in the handoff.
5. **Clothing as separate shells over body extents**, lowest layer up,
   only what is visible [5]: oversized beige V-cardigan (ribbing,
   buttons, pockets, cuff-over-hand from ladder stage 3), plaid skirt
   with pleats whose tips match both contours, complete legs/shoes from
   the legs-complete ladder. Shell thickness/drape depth between front
   and side extents = INTERPOLATED, same rule as §2.3.
6. **Face features are drawing, not anatomy.** Half-lidded eyes, blush
   field, mouth: place by front-view coordinates on the face surface
   (texture/decal or shallow geometry), sized from the sketch — do not
   carve realistic sockets/nose/lips the sketch does not show. Anime
   faces read from flat features on a flattened plane [5].

Blocky failure mode to reject on sight: straight vertical slab sides,
constant-width limbs, rectangular hair/cardigan masses, sections that
are boxes/cylinders with hard corners. If front contour matches but
side contour is a rectangle, it is inherited-blocky, not derived.

## 3. Hair clumps (where hallucination usually enters)

- **Inventory before volume:** count clumps, tips, and gaps exactly as
  drawn front (fringe points, side locks, long back mass edge) and side
  (fringe depth, back fall, tip heights). That count is the spec;
  adding/removing a clump is a design change needing owner ruling.
- **Each clump = one tapered volume** (wide root → pointed tip), built
  as its own mesh/strip so gaps between clumps stay open; anime hair is
  large separated clumps, not strands and not one fused slab [5][6].
  A fused helmet/slab is the banned failure, even if its outline matches.
- Root positions come from front x + side z at the same y; tip positions
  likewise. The clump's thickness/curvature between root and tip is
  INTERPOLATED — keep the centreline following the drawn fall line.
- Back-of-head clump arrangement is UNKNOWN (no back view in sources):
  continue the front/side clumps around with the minimum new geometry,
  label UNKNOWN, and show it to the owner as a question, not a result.
  Image-to-3D/reconstruction sources warn the same: flat anime fills
  remove the cues volume inference needs, so backs/interiors get guessed
  unless a turnaround supplies them [6] — guessing is what we refuse.
- Shine band: a flat colour band from ladder stage 3 (texture/toon
  band), not modelled strands.

## 4. Toon rendering (separate from geometry; must not fake form)

Toon is a shading decision layered on the derived form; it must never
be used to hide wrong silhouette. Order: silhouette passes in flat
grey first, then toon.

- **Cel bands:** 2 tones (lit/shade) with a hard boundary per material,
  shade colour tinted (never grey/black dirt), from ladder stage-3 flat
  colours. Standard routes: Diffuse/Toon BSDF → Shader-to-RGB →
  constant ColorRamp in Eevee [5], or MToon-style lit/shade colours with
  shading-shift (boundary position) and shading-toony (boundary
  sharpness, ~0.9–1.0 for anime) [7].
- **Face shadow control:** real face normals give blotchy anime shadows;
  transfer custom normals from a simple ellipsoid proxy, or shift the
  boundary so the face stays mostly lit [8]. Declared shading choice,
  not source data.
- **Outline:** inverted hull — solidify/extrude along normals, flipped
  normals, backface culling, dark material; width by vertex group
  (thicker at silhouette/hair, thinner/zero at face interior) [5][8].
  Known limits: hull misses inner crease lines and can gap at hard
  edges [8] — another reason geometry must not be blocky.
- **No realistic smooth shading, no PBR skin/cloth, no cast-shadow
  drama** in the still: the ladder is flat cel colour; match it.

## 5. UNKNOWN / interpolation ledger (must ship with any still)

| Item | Status |
|---|---|
| Front contour, side contour, y-landmarks, feature placement, colours | OBSERVED in sources 1–2 |
| Cross-section shape between width/depth extents | INTERPOLATED (declared, revisable) |
| Left/right symmetry where front is symmetric | ASSUMED (flagged) |
| Back view: hair arrangement, cardigan back, skirt back pleats | UNKNOWN — minimum continuation only |
| Three-quarter appearance | UNKNOWN until owner eye sees it; it is a *consequence* to check, not a source |
| Shoe/leg form | From legs-complete ladder (newly authored there, owner eye UNJUDGED) |
| Likeness / "is this her" | UNKNOWN — owner eye is the only gate |

## 6. Verification a builder must show (still only, before rig/motion)

1. Orthographic front + side renders overlaid on the permanent left
   sketch contours (same scale/landmarks), plus the landmark table.
2. Flat-grey silhouette sheet (front/side/three-quarter) beside the left
   sketch — toon off — so form is judged without shading help.
3. Hair clump count/tips/gaps checked against the §3 inventory.
4. Then toon sheet; outline must follow, not redraw, the silhouette.
5. Ledger (§5) attached; every INTERPOLATED/UNKNOWN item named.
   Fix only the wrong section (ledger trace-fix); never restart from
   an inherited mesh, never re-fix the permanent sketch.

## Sources (method only)

[1] Adobe, character design sheet / model sheet purpose and turnaround
guidelines: https://www.adobe.com/uk/products/firefly/discover/character-design-sheet.html
[2] Character model sheet, front/side/back, horizontal guidelines:
https://grasp.study/courses/0189e466-417e-4b44-bdcd-170c32c99764/modules/1aac9713-cb49-4d5b-95d0-eff5473d6558/lessons/797c87d8-a453-4920-8c29-7bcc1e0552fa
[3] Visual hull = largest form consistent with silhouettes; depth and
concavity not measured: https://3d-scan.online/knowledge/vision-scanning-voxel-carving/
[4] Silhouette ambiguity / concavity blind spot:
https://lacuna.tiptreesystems.com/direction/visual-hull-limitations/rdr_98c3513afc774055bcf84656a832c36b
[5] Anime character in Blender: front/side references, face landmarks,
hair clumps, toon shader, inverted-hull outline:
https://www.build-an-anime-character.wiki/blender/Build-An-Anime-Character-create-an-anime-character-in-blender
[6] Cel-shaded anime avatar: flat fills remove volume cues; turnaround
vs single-view guessing (back/hair interior):
https://threedium.io/create/3d-models/avatars/anime
[7] MToon: lit/shade colour, shading shift/toony, outline modes:
https://dwango.github.io/en/vrm/univrm/shaders/mtoon/
[8] Stylized NPR: 2-band toon, inverted hull limits, custom face normals
from ellipsoid proxy:
https://github.com/EL4CTEO/blender-skills/blob/ab601e27a247c18773924188eb580f81c561b249/skills/blender-stylized-npr/SKILL.md

Local sources: `docs/ONE_D_SKETCH.md`, `docs/DIMENSION_LADDER.md`,
`examples/three_d_left_fresh/README.md`.

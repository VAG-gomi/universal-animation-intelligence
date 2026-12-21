# Researcher — Full Anime 3D Model Creation Workflow (Blender)

Role: researcher only. **No building, no model edited, likeness UNKNOWN,
owner eye UNJUDGED.** This is the full creation workflow — proportions,
form, hair, clothing, plaid/pleats, UV, rig/weights/shape keys, toon —
not only shading. Shading detail already in `RESEARCHER_ANIME_TOON.md`
is summarized and integrated, not repeated in full.

Target (owner-approved sketch): anime girl, long black hair with bangs,
beige cardigan, plaid skirt. Prior `anime_toon` FAIL kept
(`REVIEWER_ANIME_TOON.md`): head ratio **5.36** vs 6.5 target, hair
slab + strand texture, bangs without gaps, ≥2 highlight bands, lash
detached, plaid tiny dotted check with no pleats, sleeves ending at
wrist, walk strip identical ×3, hello skirt tear, bow head collapse,
side/back/¾ inconsistency.

Evidence labels: **SOURCE** = web source below; **OBSERVED-FAIL** =
reviewer measurement on the prior render; **PROPOSAL** = starting
values for this character, to be locked against the sketch and judged
by owner eye — not source facts and not measured likeness.

## 0. Diagnosis first: each FAIL traces to one wrong section

Ledger rule: do not restart from zero, do not retune bars. Fix the
wrong section, keep what passed (flat beige cardigan, dark outline,
brown half-lidded eyes, blush, 4 buttons / 2 pockets, long blue-black
hair category).

| FAIL (OBSERVED) | Wrong section | Root cause | Fix section below |
|---|---|---|---|
| Ratio 5.36, broad square jaw | Proportion lock never enforced in 3D | Head enlarged / legs shortened for "anime" without a measured 6.5-head cage; chin not sculpted as form | §2, §3 |
| Hair slab, strand texture, no bang gaps, 2+ bands | Hair built as one extruded silhouette + texture detail | Detail put in texture instead of clump form; no separated bang clumps; highlight painted per-region | §4 |
| Plaid dotted, red = dots, 0 pleats | Skirt = flat trapezoid, pattern repeat far too high | No pleat geometry; UV/repeat not sized to garment; red line below texture resolution at render size | §6 |
| Sleeves at wrist, torso one box, pocket floats in ¾ | Clothing not constructed as garment | No ease/thickness/panel logic; attachments not seated on surface in 3D | §5 |
| Hello skirt tear | Skirt weighted to legs | Leg bones pull skirt panels apart in stride/raise | §7.3 |
| Bow head collapse, buttons float | Neck/spine/head weights + rigid parts not rigid | Head/hair/buttons blended into torso weights; no corrective for deep bow | §7.2, §7.4 |
| Walk strip identical | Evidence/action frames, not model | Strip frames sampled same pose; no frame-hash check | §9 |
| Side bangs jut like brim, back slab detached | Front-only correctness | No side/back silhouette gate during blockout | §1, §9 |

## 1. Pipeline order — gated, silhouette before detail

Standard character pipeline, in order, each stage gated before the
next: reference → blockout at real scale → sculpt/form → retopology
for deformation → UV → materials/toon → rig/weights → corrective
shape keys → pose/stress test → presentation [S1][S2][S3]. Anime
variant: reference, head, body blockout, retopology, materials,
shading, with inverted-hull outline and Rigify-style posing [S4].
Resist shading before forms are solid [S4].

Adapted gates for this character (PROPOSAL):

1. **Reference lock.** Front/side/back/¾ of sketch; measure landmarks
   in head-units (§2). Known gap: sketch legs cropped in prior
   research, so below-hip proportions are PROPOSAL until owner rules.
   Never use the sketch as a photo-plane/front texture (auto-FAIL in
   prior protocol; also smears on curvature — see toon handoff §4).
2. **Grey blockout.** Untextured, one grey material, ortho
   front/side/back/¾. Gate: 6.5-head ratio measured in 3D and in
   render pixels; hair mass, cardigan box, skirt A-line read as
   silhouette in **all four** views. No texture, no toon yet — toon
   hides form errors, which is how 5.36 shipped.
3. **Form pass.** Head/chin, hair clumps, garment panels, pleats as
   geometry (§3–§6). Gate: bang gaps, pleat folds, sleeve-over-hand,
   V opening exist in grey render.
4. **Topology/UV pass.** Deformation loops, seams, plaid UV (§6.3, §7.1).
5. **Toon pass.** Bands, outline, one hair band (§8). Gate on grey
   already passed, so shading cannot rescue proportion.
6. **Rig/weights/correctives.** Stress poses hello/walk/bow (§7, §9).
7. **Owner eye.** Likeness judged only here, against sketch.

## 2. Proportions: 6.5 heads as a measured cage

### 2.1 The system

Head height (crown→chin) is the unit; total height ÷ head height =
heads tall [S5][S6]. Typical teen/young-adult anime protagonists run
6–7.5 heads; 6–6.5 is a versatile high-school/young-adult standard
[S5]. Mainstream anime 6–7, moe/shojo 5.5–6.5 [S7]. At 5.36 the prior
model read younger/cuter than the 6.5 sketch — that is the whole
error, not a shading error. **Target locked: 6.5 ± 0.3 (prior bar
6.2–6.8), measured crown→chin, hair volume excluded from chin but
crown is skull crown under hair** (state the convention in the
measurements table; hair top ≈ skull crown + small offset, or ratio
drifts again).

Landmarks for 6.5 heads (SOURCE ranges disagree ±0.3 HU; sketch
measurement wins over any table):

- Head 1: head. Head 2: neck/chest to bottom of rib cage ≈ waist/
  elbow level. Head 3: abdomen/pelvis to crotch. Crotch ≈ 3–3.25 HU,
  the body midpoint; wrists align there with arms down. Knees ≈
  halfway down legs (≈4.5–4.95 HU depending on source). Feet at 6.5
  [S5][S6].
- Waist halfway chin→crotch; elbow ≈ waist; fist ≈ crotch [S6].
- Female anime: shoulders ≈1.5–1.8 head-widths, hips ≈1.8–2
  head-widths [S8] — but cardigan bulk sits **outside** body shoulder;
  measure body and garment separately or torso becomes the prior box.
- Eye height anime ≈ ¼–⅓ of face height vs ~1/10 realistic [S7];
  prior eye width 0.20–0.21× face already passed — keep, fix lash
  placement (§3), not eye size.

### 2.2 Enforcement (the part that was missing)

PROPOSAL cage: total height H = 1.56 m ⇒ 1 HU = 0.24 m. Landmark z
for h HU from crown: `z = H × (1 − h/6.5)`. Build guide empties/planes
at every 0.5 HU, model inside them, and **assert in script**: mesh
bbox height ÷ (crown z − chin z) ∈ [6.2, 6.8] before any render is
judged. Same table drives skeleton joint heights (one measurement
lock for mesh + rig). Verify on ortho front render by pixels as the
reviewer did (874 ÷ 163 = 5.36) — perspective beauty shots inflate
the head and must never be the proportion evidence. Long lens
(70–100 mm) or ortho for checks.

Fix direction from 5.36: shrink head height **and/or** lengthen legs/
torso to cage; do not only scale whole model (ratio unchanged) and do
not only shorten hair (crown→chin is skull, not hair tips).

## 3. Head and face form

- Build face from landmarks, not a sphere with texture: outline front
  + profile, eye/mouth loops as geometry landmarks, bridge the face,
  guide sphere/cylinder for skull back and neck [S4]. Orbital loops
  around eyes/mouth (2–3 concentric rings) and deformation-friendly
  quads in face/shoulder/elbow/knee/hip zones [S2].
- Chin: small, pointed, narrow jaw taper — sculpt/model the taper in
  form (prior broad rounded-square jaw FAIL). Check in grey side +
  front: cheek plane → taper → point, no vertical cheek walls.
- Eyes: iris as shallow domed disc with painted iris/pupil/highlight
  (painted highlight stays put, anime-correct); upper lash as a ribbon
  **on the lid line**, proud of face plane — prior lash floated above
  eye like a brow. Half-lid covers 20–45% of iris (prior PASS, keep).
  No protruding eyeball spheres. If blink shape keys are wanted, lids
  must be real geometry with loops that can close over the iris;
  large-eye blink folds skin to brow unless falloff is spread [S9].
- Painted in face albedo (authored in UV space to measured landmarks,
  projection only as placement guide): blush across cheeks + nose
  bridge, brows, small mouth, tiny nose mark, fringe shade mask.
  Face island frontal/symmetric, disproportionate texture share,
  seams behind ears/under hairline.
- Face shading: custom normals transferred from ellipsoid proxy so
  cel terminator sweeps in one arc; real normals give blotchy nose/
  socket wedges [S10][S11]. Data Transfer modifier can transfer
  custom normals, vertex groups, UVs between meshes [S12].

## 4. Hair: form first — clumps, not slab, not strands

### 4.1 Clumps vs cards vs strands (decision)

Anime hair is clumps treated as solid shapes with clear silhouettes —
modelled cards or planes, not a particle strand system; strand hair
never reads as anime [S10]. Hair cards = flat alpha-textured strips
representing clumps, cheap and game-standard [S13][S14]; solid-mesh
hair clusters are the stylized/toon choice, no alpha needed [S13].
Strands are for realistic close-ups [S14].

**Decision for this character (PROPOSAL): solid tapered clump volumes
as primary hair.** Reasons tied to FAILs: inverted-hull outline needs
closed volumes (hull outlines a card rectangle, not painted strands);
alpha cards sort badly in Eevee and break Freestyle; slab FAIL came
from one volume, fixed by many clumps, not by cards. Cards only as
optional flyaways/tip wisps, alpha-clipped, no outline. Strand
texture inside clumps: **remove** — prior strand lines everywhere
were the dominant texture and explicitly failed the toon bar. At most
faint vertical variation in albedo, invisible at full-body framing.

### 4.2 Clump construction

Layers, each clump a closed tapered volume with flow topology
root→tip, slight overlap into the layer beneath, tips pointed:

1. **Scalp cap** under everything (dark), so gaps never show skin/
   skull holes. Cards/clumps intersect scalp slightly; textured scalp
   hides gaps [S14].
2. **Bangs:** 5–7 separate clumps with **real gaps/notches ≥3**
   (prior bar), varied lengths, bottom edge following forehead curve
   in side view — prior side bangs jutting like a cap brim means
   bangs were extruded forward flat; they must wrap the forehead
   sphere. Rigid to head bone (§7).
3. **Side locks (hime):** frame face, to chest or below, in front of
   shoulders, separated from back mass by a visible notch.
4. **Back mass:** 3–5 large overlapping clumps, not one sheet; tips
   at/below cardigan hem, separated points over skirt (prior: two
   black tufts poking onto skirt = clump tips without form). Back
   view must still show cardigan sides — hair narrower than cardigan
   at hem or split so garment reads.
5. **Top/crown clumps** flowing from a part/crown point; silhouette
   width > face, ≈ shoulder width (hair is the silhouette breaker).

Technique: model one clump (tapered, bevelled edges, subdivision),
duplicate/mirror/rotate/scale per placement; or curve-guided ribbon
with thickness (Solidify) converted to volume. Keep edge loops
across clump width for bending weights (§7.3). Grey-render gate:
clump separation readable with **no texture** in all 4 views.

### 4.3 Hair shading: one band

The highlight "angel ring" is a shape, not specular: a clean band
following the skull, ignoring clumps [S10]. Real clump normals shatter
it; project custom normals from a sphere proxy so hair shades as one
smooth dome and the band stays continuous [S10][S11]. Three tones
only — base, hue-shifted shadow (toward blue for black hair),
highlight — hard ramp stops [S10]. Prior ≥2 bands = band painted per
region + strand striping; fix = single band driven by proxy normals
or one painted band at fixed V across all clumps, never both at full
strength. Alpha only at card tips if cards used [S10].

## 5. Body and cardigan: garment construction

Clothing workflow: start low-poly, complexity from cutting/seams/
wrinkles; cut mesh where real fabric is cut, overlap parts, Solidify
for thickness, bevel/shrink-fatten loops into seams [S15]. Game
clothing: fitted = extract body region + ease offset; loose = flat
patterns sewn by cloth sim; then retopo to clean quads with joint
loops, UV, copy body weights, hide covered body faces [S16]. Ease
PROPOSAL from source ranges: fitted cotton 5–10 mm, jackets 10–20 mm;
fabric thickness 2–4 mm [S16] — oversized cardigan wants the loose
end, but ease must vary (more at hem/sleeve, less at shoulder) or it
is the prior box.

Cardigan specifics (PROPOSAL, against prior FAILs):

- Panels: back, two fronts with **real V opening** over shirt/skin
  (prior pale appliqué triangle noted by reviewer), sleeves as tubes
  with shoulder cap seated on arm, ribbed hem/cuffs as separate bands
  with rib texture/geometry limited to bands only.
- Sleeves oversized, cuff covering part of hand (prior FAIL: cuffs at
  wrist, rectangular hands exposed). Hand form improved or mostly
  hidden by cuff — state which.
- Buttons (4) and patch pockets (2): rigid geometry seated **on** the
  front panel surface following its curvature, weighted rigid to chest
  (§7.2) — prior pocket floated outside torso silhouette in ¾ and
  buttons floated in bow because attachments were placed in front view
  only / blended weights.
- Seams where real cardigan seams are: shoulder, armhole, side, cuff,
  hem band join. UV seams at same lines (§6.3 logic).
- Hide/mask body faces under cardigan/skirt to stop poke-through,
  keep one ring of skin under cuffs/collar [S16]. Pose-aware
  poke-through check in stress poses, not only rest [S16].

## 6. Plaid pleated skirt: pleat geometry + plaid UV

### 6.1 Pleats are geometry

Pleat types: knife (folds one direction), box, accordion (alternating
ridges/valleys) [S17]. School skirt in sketch reads knife/box pleats
(PROPOSAL: confirm from sketch). Construction (PROPOSAL parametric,
scriptable and measurable):

- Waist ellipse at hip, hem ellipse flared (A-line), length to above
  knee (prior PASS placement, keep).
- Around circumference: N pleats (PROPOSAL 12–16). Each pleat =
  outer panel + fold-under panel. Cross-section is a zigzag: ridge
  loop, valley loop, with fold depth small at waist (stitched-down
  yoke region) growing toward hem. Vertical loops at every ridge/
  valley + 2–3 horizontal loops waist→hem for bending/skirt bones.
- Build as one pleated ring mesh (extrude zigzag profile waist→hem,
  scale flare per height), Solidify for hem thickness, inner surface
  darker plaid/shadow so hem underside is not hollow. Waistband as
  separate band over pleat tops.
- Simple alternative seen in tutorials — cylinder, select every other
  vertex, scale inward to form pleats, Solidify [S18] — acceptable
  blockout, but fold depth/overlap must then be evened by hand;
  parametric zigzag is more reproducible headless.
- Gate: pleat folds countable in grey front **and** back render
  (prior: 0). More folds ⇒ narrower pleats at hem [S17]; choose N so
  pleat width at hem ≈ plaid check width (§6.2) — pleat and pattern
  designed together.

### 6.2 Plaid scale: the dotted-check fix

Prior plaid read as tiny dotted check, red as dots: repeat count far
too high for garment size and render resolution. Plaid = vertical +
horizontal stripe systems overlapping [S19]; it must read as large
continuous lines both directions with thin red line (prior bar).

Sizing rule (PROPOSAL): front of skirt shows ≈3–4 full plaid checks
across. Therefore repeats around full circumference ≈ 6–8, integer,
so pattern matches at the back seam. Texture: one tile = one check
(blue-grey field, white bands, thin red line), drawn bold — red line
≥4 px in a 1024 tile so it survives minification; if red still dots,
tile is too small or repeat too high, not a filtering tweak. Test at
final render size, full-body framing, before judging.

### 6.3 UV: pattern follows fabric, not projection

- Unwrap method: seams + Unwrap (Angle Based / Minimum Stretch for
  organic) [S20]; apply scale first, checker texture to see stretch
  [S21]. Topology decides where seams can go; clothing UVs want
  minimized stretch, even texel density, pattern-aligned secondary
  UVs for clothing patterns [S22].
- Skirt UV (PROPOSAL): u = distance **along unfolded fabric**
  (through fold-under panels), v = waist→hem. Each pleat panel gets
  equal u width, so plaid checks stay square on the fabric and fold
  naturally — u by projected circumference would compress checks on
  fold-unders and shear at ridges. Seam at centre-back valley.
  u range = integer repeats (§6.2); v repeat 1–2 checks waist→hem,
  locked so checks stay square: check height in v = check width in u
  × (fabric width / skirt length) — compute, don't eyeball.
- Cardigan UV: panels as flat pattern pieces (fronts/back/sleeves),
  knit/rib texture only on hem/cuff bands; body of cardigan flat
  beige (toon), no photoreal knit.
- Hair UV: per clump V root→tip, U across (§4.3). Face UV §3.
- Alternative plaid route: procedural shader plaid (warp/weft masks,
  colour ramps) baked to UV emission map [S19] — acceptable if bake
  resolution keeps red line continuous; authored tile texture is
  simpler to control and inspect.

## 7. Rig, deformation, weights, shape keys

### 7.1 Topology and rig placement

Retopology = clean quad mesh over form so it deforms properly;
shrinkwrap/snap to sculpt [S3][S2]. Deformation loops: 3 loops at
elbows/knees/shoulders, hinge loops perpendicular to bend axis,
shoulder fan for arm raise, hip flow to glute fold [S2][S16].
Prepare mesh scale-applied, feet at Z=0, centred, A-pose 30–45°
deforms shoulders better than T-pose [S23]. Joints at pivot of
rotation inside volume, elbow/knee slight natural bend for IK;
bone rolls consistent or deformation twists [S23][S24]. Spine 3–5
bones, neck 1–2, twist bones forearm/upper-arm prevent candy-wrap
[S23]. Only DEF bones deform; never weight to control/MCH bones
[S23]. Armature modifier above Subdivision in stack [S25].

### 7.2 Weights: automatic is a starting point only

Parent with automatic (heat) weights, then hand-fix in Weight Paint:
red 1.0 full, blue 0 [S24][S25]. Rules: ≤4 influences/vertex,
normalized, weights <0.01 removed; smooth 50/50 falloff at joint line
over 1–2 loops; hard 1/0 cut creases, too wide = rubbery [S23].
Gradient tool for precise joint transitions [S24]. Clothing: copy/
transfer body weights (Data Transfer, nearest-face-interpolated) as
start, then smooth loose parts and add bones for them [S16][S26];
transfer works best when source/destination close, source without
armature modifier [S26].

Rigid parts (bow-collapse fix): head 100% head bone above jawline,
smooth neck blend only below; props/buttons/pockets 100% single bone
[S23]. Bangs/cap rigid to head; long back hair and side locks get
their own chains (§7.3), **not** blended into spine/chest — blending
is what folded hair into chest in bow. Cardigan body follows torso
weights, hem/sleeve cuffs smoothed toward loose; buttons rigid chest
so they cannot float off folded cardigan.

### 7.3 Skirt and hair secondary bones (hello-tear fix)

Weights copied from legs stretch a pleated skirt severely because
skirt follows each leg [S27]. Correct structure: skirt bone chains
around skirt waist→hem (e.g. 8 chains × 3 bones, mirrored, under a
Skirt_Root on hips); waistband stays on hips; each vertex blends two
nearest chains/bones, ≤4 influences; legs move skirt 0, hips carry it
[S27]. Same pattern for hair chains and ribbons: chains hang from
attachment (head/neck for hair) [S27]. Alternative primitive: duplicate
thigh bones as skirt bones, rename vertex groups, keyframe fixes
manually [S26]; multi-chain + rigidbody physics is the MMD/game route
[S26], physics add-ons can bake to bone keyframes for export [S28] —
but physics is optional polish; **chains + correct weights first**,
test sway/stride in Blender before any sim [S27]. Weight painting
alone does not make skirts swish; that needs animation/sim [S29] —
do not claim motion the weights don't produce.

### 7.4 Shape keys: expressions + correctives

Shape keys store vertex offsets from Basis, slider blends 0–1;
relative keys for expressions, drivers can link value to bone
rotation [S30][S31]. Topology first: loops around eyes/mouth or
smile/blink pinches [S30]. Minimum set (PROPOSAL): blink L/R, smile,
mouth open (vowels A/E/I/O/U if speech), brow up/down. Anime/VRM
preset shape: blink, look, five vowels, five emotions [S9].

Corrective shape keys fix what weights cannot: volume loss/collapse
at extreme pose (elbow >100°, shoulder raise, hip crease, neck in
bow) [S31][S23]. Workflow: pose to problem angle → add key → Edit in
Pose Space (Blender 3.4+) → sculpt fix → driver maps joint angle
range to key 0→1 [S31]. Blender Studio order: control rig + weights
finalized, then correctives as final polish [S32] — correctives
authored before weights settle must be redone. For this character:
bow neck/chin corrective, shoulder raise (hello), hip flex (walk/
sit-abstain boundary), elbow flex. Shape keys export as blendshapes
FBX/GLB [S31].

## 8. Toon shading and outline (summary; detail in toon handoff)

- Eevee, Standard view transform, one Sun key, near-zero World.
  Material: white Diffuse → ShaderToRGB → ColorRamp (Constant, or
  narrow-linear soft cel) → multiply albedo → Emission. White diffuse
  keeps one threshold valid across skin/hair/cloth. Shadow tint
  hue-shifted (cool violet skin/cloth, blue hair), never grey/black —
  grey shadows read dirty [S11]. Bands: 2 classic anime, 3 adds mid
  [S11]. Face own material, higher threshold, stays mostly lit.
- Custom normals: face ellipsoid proxy, hair sphere proxy (§3, §4.3)
  [S10][S11].
- Outline: inverted hull primary — Solidify outward, flipped normals,
  backface-culled warm-brown emission, shadow off, width 2–6 mm on
  human-scale character, vertex-group taper at tips/face [S11].
  Hull misses inner creases/intersections; Grease Pencil Line Art
  adds contour/crease/intersection from camera; Freestyle slowest,
  most options [S11]. Use hull alone first, Line Art/Freestyle crease
  only as A/B for pleat/cardigan interior lines, silhouette selection
  off to avoid double line. Hard edges split hull — merge by distance,
  smooth shading [S11].
- Rim/spec: subtle lit-side rim separates black hair from background;
  hard spec disc 0.2–0.4 hair/metal, 0 skin [S11] — but hair band is
  §4.3 shape, not spec; never both full strength.
- Eevee-only ShaderToRGB breaks Cycles/PBR passes; record Eevee lock
  in file. Headless: factory-startup, low TAA samples, pixel-check
  renders (exit 0 ≠ correct), pack textures (toon handoff §7).

## 9. Validation gates (evidence, not claims)

1. **Measurements table supplied with renders**: ratio, head width,
   landmark z vs cage, pleat count, plaid repeats, bang gap count.
   Prior FAIL included missing table/pose statement/changed-files —
   evidence completeness is a bar, not paperwork.
2. **Grey + toon, 4 views + head**, uncropped, same bg/light, ortho
   for proportion, stated rest pose (A-pose). Side/back gates equal
   front (prior consistency FAIL).
3. **Stress poses**: hello (arm raise), walk stride frames, bow deep.
   Check: no skirt tear (skirt chains), head/hair intact (rigid head,
   hair chains, bow corrective), buttons seated, no poke-through,
   pleats survive. Rotate joints to extremes ±90° in rig test [S24].
4. **Strip integrity**: start/mid/end frames must differ — hash/
   changed-pixel count per strip (prior walk 0 changed px). Video
   presence does not rescue identical strip.
5. **Dance/sit**: explicit ABSTAIN evidence or clips; silence ≠ pass.
6. **Owner eye** vs sketch for likeness; no metric substitutes.
   Acting claim stays hello/walk/bow only until separately proven.

## 10. Recommended build order for the fix (ledger sections)

1. Proportion cage + grey blockout (ratio/chin/sleeve/torso widths).
2. Hair clump form (bangs gaps, side locks, back clumps, one band).
3. Skirt pleat geometry + plaid UV scale (together, §6).
4. Cardigan panels/attachments seated in 3D.
5. Topology/UV cleanup, toon + outline A/B.
6. Weights redo: rigid head/buttons, skirt/hair chains, clothing
   transfer + smoothing; correctives for bow/hello/hip.
7. Stress strips with frame-hash check; measurements table; owner eye.

Each step grey-render gated before next. Skipped/not-doable led with
in builder handoff; failures kept, bars not retuned.

## Sources

- [S1] Character pipeline stages: https://www.roadmap-creator.com/blog/blender-character-modeling-roadmap
- [S2] Blockout/sculpt/retopo loops/UV/QC: https://github.com/dr3ladwyn/3d-agent-skills/blob/HEAD/skills/blender/blender-character-artist/SKILL.md
- [S3] Full Blender character workflow: https://www.strayspark.studio/blog/how-to-make-a-3d-character-in-blender-2026
- [S4] Anime character in Blender stages: https://www.build-an-anime-character.wiki/blender/Build-An-Anime-Character-make-an-anime-character-in-blender
- [S5] 6–6.5 head landmarks: https://grasp.study/courses/66c220da-89fe-4b9f-801c-33701aa32dc1/modules/b16ed660-4f0b-403c-9ee8-34a391459653/lessons/9528de87-e5eb-45b5-b474-8885d5547400
- [S6] Head-count, crotch/waist/elbow/fist: https://animeartacademy.com/p/how-to-draw-anime-body-proportions
- [S7] Anime ratios/eye scale/silhouette: https://threedium.io/create/3d-models/avatars/anime
- [S8] Shoulder/hip head-widths: https://rule34.ink/articles/how-to-draw-anime-body-proportions-guide.html
- [S9] Anime face shape keys/blink/visemes: https://superhivemarket.com/products/facekeys/docs
- [S10] Anime hair clumps, angel ring, custom normals: https://3dxdev.com/how-to-make-anime-hair-material-in-blender-the-right-order/
- [S11] Toon bands, outline methods, face/hair normals: https://github.com/EL4CTEO/blender-skills/blob/ab601e27a247c18773924188eb580f81c561b249/skills/blender-stylized-npr/SKILL.md
- [S12] Data Transfer modifier scope: https://docs.blender.org/api/4.0/bpy_types_enum_items/object_modifier_type_items.html
- [S13] Particle vs cards, solid-mesh toon hair: https://bitsoulhosting.com/marketplace/blog/game-ready-hair-blender-particle-systems-hair-cards-engine-export
- [S14] Hair cards workflow/layering: https://yelzkizi.org/blender-hair-tutorial-hair-cards/
- [S15] Clothing low-poly, seams, Solidify: https://80.lv/articles/making-an-unusual-looking-character-in-blender-substance-painter
- [S16] Game clothing ease/thickness/weights/hide body: https://www.skillopedia.ai/skills/blender-clothing
- [S17] Pleat types/count: https://cveld.net/tools/QuickCostume/docs/2.0.0/Quick_Costume_2.0_GPU_Guide_EN.html
- [S18] Pleated skirt vertex-scale method: https://www.instagram.com/reel/Df67HUSM2MC/
- [S19] Procedural plaid + bake: https://www.instagram.com/reel/DfXdUstMhN4/
- [S20] UV unwrap methods/seams: https://docs.blender.org/manual/uk/4.0/modeling/meshes/editing/uv.html
- [S21] UV checker/apply scale/seam placement: https://www.3dcoder.co.in/2026/12/how-to-uv-unwrap-in-blender-52-without.html
- [S22] Modeling/UV texel density, pattern-aligned UVs: https://studio.blender.org/tools/artist-guide/asset-creation/modeling
- [S23] Rigging/weight rules/correctives/stress: https://github.com/EL4CTEO/blender-skills/blob/main/skills/blender-character-rigging/SKILL.md
- [S24] Armature, automatic weights, weight paint fixes: https://github.com/brianhearn/expert-pack/blob/HEAD/packs/blender-3d/workflows/character-animation.md
- [S25] Weight painting, modifier order: https://studio.blender.org/training/blender-fundamentals-45-lts/blender_4-5_lts_rigging_weight-painting/
- [S26] Skirt weight transfer, skirt bones: https://blenderartists.org/t/how-do-you-rig-weight-paint-a-short-skirt-properly/1376331?page=2
- [S27] Skirt/hair bone chains vs leg weights: https://jinxxy.com/Meshwright/swayrig
- [S28] Hair/skirt rigid-body physics bake: https://superhivemarket.com/products/easy-rigid-body-onion365
- [S29] Clothing rigging vs swish: https://fableandfound.magick-caudron.workers.dev/blender-clothing-rigging-weight-painting
- [S30] Shape keys, topology, expression set: https://blenderdeluxe.com/en/3d-design/blender-52-shape-keys-and-facial-animation-step-by-step-1144
- [S31] Corrective shape keys + drivers: https://bitsoulhosting.com/marketplace/blog/corrective-shape-keys-blender-game-characters
- [S32] Rig/weights then correctives order: https://studio.blender.org/tools/pipeline-overview/asset-creation/rigging

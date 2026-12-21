# Researcher — Anime Toon in Blender 4.0.2 Eevee

Role: researcher only. **No model built, no likeness claimed, owner eye
UNJUDGED.** Practical recipes for the builder: ShaderToRGB constant ramp,
inverted-hull outline vs Freestyle, face/hair texture from settei, 6.5-head
proportions, headless pitfalls.

Evidence labels: OBSERVED = probed on this machine's Blender **4.0.2**
(`/usr/bin/blender`, headless API probes + one 64×64 Eevee render);
SOURCE = web/manual (URLs at end); PROPOSAL = starting values to tune
against the settei, not measured from it. Settei anchors carried from
`RESEARCHER_SETTEI_3D.md` / `RESEARCHER_DESIGN_SKETCH.md`: thin warm-brown
line (not black), soft cel, huge black hair mass with gloss band + blue
shadow, blush field across cheeks **and nose bridge**, ~6.5 heads
(claimed, unverifiable — turnaround cropped mid-thigh).

## 0. Recommended stack (one paragraph)

Eevee (`BLENDER_EEVEE` in 4.0 — not `BLENDER_EEVEE_NEXT`, that name is
4.2+), view transform **Standard**, one Sun key light, near-zero World.
Every material = white Diffuse → ShaderToRGB → ColorRamp **Constant**
(shadow-tint → white) → Multiply over albedo texture → Emission.
Outline = inverted hull (Solidify, flipped, backface-culled brown
Emission, shadow off) for silhouette; Freestyle **only** if interior
crease lines (cardigan folds, skirt pleats) are wanted, with silhouette
selection OFF so lines don't double. Face features (eyes/blush/brows/
mouth) live in an authored UV texture + lash/iris geometry, **not** in a
raw projection of the settei drawing; projection is only a placement
guide to paint over. Hair highlight = painted UV gradient + shader spec
band, hair/face shading cleaned by custom normals transferred from a
sphere/ellipsoid proxy.

## 1. Scene setup (4.0.2, headless-safe)

```python
import bpy
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'          # OBSERVED 4.0.2 identifier
sc.view_settings.view_transform = 'Standard' # OBSERVED assignable; default is AgX
sc.view_settings.look = 'None'
sc.render.film_transparent = True            # composite/inspect silhouette easily
ee = sc.eevee
ee.taa_render_samples = 16                   # default 64 = slow headless (see §7)
ee.use_soft_shadows = False                  # soft shadow edge fights cel terminator
ee.use_gtao = False                          # AO greys the flat bands
ee.use_ssr = False; ee.use_bloom = False     # bloom washes line/band edges
ee.shadow_cube_size = '1024'; ee.shadow_cascade_size = '1024'
# World: near-black, low strength. World light lifts the shadow band's
# Fac value and can erase the shadow band entirely (see §2 calibration).
w = sc.world; w.use_nodes = True
bg = w.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.05, 0.05, 0.07, 1)
bg.inputs[1].default_value = 0.15            # PROPOSAL 0.0–0.3
```

- **Standard, not AgX.** AgX is the 4.0 default and desaturates/compresses
  exactly the flat saturated colours cel shading needs; under Standard
  the albedo picked is (near) the pixel got (SOURCE). If the owner later
  wants AgX softness, every ramp/albedo value must be re-tuned — pick one
  transform for the whole project and record it.
- **One Sun** (`energy` 3–5 PROPOSAL, `angle` small ≈0.01–0.05 rad for a
  hard cast-shadow edge). A second fill light is the usual reason a toon
  band "doesn't work": it raises shadow-side Fac above the ramp threshold.
  Fill belongs in the ramp's shadow colour, not in another lamp.
- Camera for proportion checks: orthographic front/side/back. Beauty
  shots: long lens (≈70–100 mm) from far — a wide lens at close range
  inflates the head and silently breaks the 6.5-head read.

## 2. Toon shader: ShaderToRGB + Constant ramp

### 2.1 Node recipe (per material)

```
[Image Texture albedo] ──────────────────────────────┐
                                                      ▼ (Color2)
[Diffuse BSDF Color=WHITE] → [ShaderToRGB] → [ColorRamp CONSTANT] → [MixRGB Multiply Fac=1] → [Emission Strength=1] → [Material Output]
```

Why white diffuse + multiply, instead of coloured diffuse → ramp with
coloured stops (the common tutorial form): with albedo inside the
Diffuse, Fac is albedo×light, so dark hair and pale skin cross the same
threshold at different light angles — every material needs its own
threshold and the terminator wanders per colour. White diffuse makes
Fac pure lighting (0 shadow … ~1 lit), one threshold works for all
materials, and the ramp becomes a *tint multiplier*: shadow stop =
hue-shifted tint, lit stop = white (1,1,1). Albedo stays the settei
colour. (SOURCE pattern; threshold behaviour is arithmetic.)

Ramp stops (PROPOSAL starting points, tune on a test sphere + the model):

| Band | Stop position | Colour (multiplier) | Use |
|---|---|---|---|
| Shadow | 0.00 | skin/cloth `(0.72, 0.62, 0.78)` cool violet-grey; hair `(0.45, 0.50, 0.75)` blue shift | hue-shifted, never plain grey/black — grey shadow reads dirty |
| Mid (optional) | 0.35 | `(0.88, 0.84, 0.92)` | 3-band soft cel |
| Lit | 0.50 | `(1, 1, 1)` | albedo unchanged |

OBSERVED ramp semantics (probed `color_ramp.evaluate`): with Constant
interpolation a stop's colour holds from its position up to the next
stop; Fac < 0.50 → shadow colour, Fac ≥ 0.50 → lit. So the *lit* stop
sits at the threshold (0.5), **not** at 1.0 — a lit stop left at 1.0 is
the classic "model is all shadow colour" bug.

Soft-cel variant (matches settei better than hard 2-band): ramp
interpolation `LINEAR` with stops crowded at the threshold, e.g. shadow
at 0.46, lit at 0.54 — a narrow gradient terminator, flat elsewhere.
Start Constant for diagnosis (band placement is unambiguous), then soften.

```python
def toon_material(name, albedo_tex=None, shadow=(0.72,0.62,0.78), threshold=0.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out  = nt.nodes.new('ShaderNodeOutputMaterial')
    em   = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    mix  = nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type = 'MULTIPLY'
    mix.inputs['Fac'].default_value = 1.0
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0;       cr.elements[0].color = (*shadow, 1)
    cr.elements[1].position = threshold; cr.elements[1].color = (1, 1, 1, 1)
    s2r  = nt.nodes.new('ShaderNodeShaderToRGB')
    dif  = nt.nodes.new('ShaderNodeBsdfDiffuse')
    dif.inputs['Color'].default_value = (1, 1, 1, 1)   # white: Fac = lighting only
    if albedo_tex:
        tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = albedo_tex
        tex.image.colorspace_settings.name = 'sRGB'
        nt.links.new(tex.outputs['Color'], mix.inputs['Color2'])
    L = nt.links.new
    L(dif.outputs['BSDF'], s2r.inputs['Shader'])
    L(s2r.outputs['Color'], ramp.inputs['Fac'])   # colour→value = luminance
    L(ramp.outputs['Color'], mix.inputs['Color1'])
    L(mix.outputs['Color'], em.inputs['Color'])
    L(em.outputs['Emission'], out.inputs['Surface'])
    return m
```

All node type names above OBSERVED present in 4.0.2 (`ShaderNodeMixRGB`
still exists; `ShaderNodeGeometry` does **not** — the geometry node is
`ShaderNodeNewGeometry`, outputs incl. `Backfacing`).

### 2.2 Calibration + pitfalls

- **Threshold is meaningless without fixed light.** Fac scale depends on
  Sun energy + World strength. Lock §1 values first, then tune threshold
  so the terminator sits where the settei shadow shape sits (roughly:
  shadow covers the side away from key, fringe shadow on forehead).
  Changing Sun energy later moves every terminator in the scene.
- **ShaderToRGB is Eevee-only** and breaks the PBR pipeline: upstream
  BSDF is invisible to AO, contact/soft shadows, SSR refraction, and
  render passes (SOURCE, manual). Consequences: no Cycles fallback for
  the same material (Cycles returns a constant), don't plan pass-based
  compositing of the toon colour, and Emission output means the
  character casts no coloured bounce — fine for this style.
- **Cast shadows still work** (hair shadow on cardigan) because shadow
  mapping happens before ShaderToRGB — but the shadow edge resolution is
  the shadow map's; at 1024 a fringe shadow on the face is jagged.
  Prefer a *painted* fringe-shade mask in the face texture (§4) and let
  real shadows do only large shapes.
- **Face gets its own material**: threshold higher (≈0.65) + lighter,
  warmer shadow tint, so the face stays mostly lit like the drawing.
  Real face normals make blotchy terminators (nose wedge, socket
  shadows) — fix with custom normals (§4.3), not more ramp stops.
- Rim light (optional, separates black hair from dark bg): Fresnel /
  LayerWeight `Facing` → ramp Constant (dark→rim colour at ≈0.75) →
  MixRGB Add at low Fac over the toon colour. Keep subtle; a strong rim
  reads "3D render", not settei.
- Specular: skin/cloth none. Hair gloss §5. Buttons/eyes: tiny
  Glossy→ShaderToRGB→ramp white band, or just painted highlight.

## 3. Outline: inverted hull (primary) vs Freestyle (interior only)

### 3.1 Inverted hull recipe

Per mesh object: append outline material as an extra slot, add Solidify
**last in the modifier stack** (after Armature/Subdivision, so the hull
follows the pose):

```python
def add_outline(obj, width=0.0035, color=(0.16, 0.09, 0.07)):  # warm brown, PROPOSAL
    ink = bpy.data.materials.new(obj.name + '_ink'); ink.use_nodes = True
    nt = ink.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color, 1)
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    ink.use_backface_culling = True     # Eevee material setting (OBSERVED prop)
    ink.shadow_method = 'NONE'          # hull must not cast shadow on the model
    obj.data.materials.append(ink)
    mod = obj.modifiers.new('outline', 'SOLIDIFY')
    mod.thickness = width               # +width with offset +1 = shell OUTWARD
    mod.offset = 1.0
    mod.use_flip_normals = True
    mod.use_rim = False
    mod.use_even_offset = True
    mod.material_offset = len(obj.data.materials) - 1  # relative slot offset
    return mod
```

OBSERVED sign trap (evaluated-mesh bbox probe on unit cube): outward
shell = (`thickness=+w`, `offset=+1`) **or** (`thickness=-w`,
`offset=-1`). The mixed pair (`-w`, `+1`) found in some tutorials puts
the shell *inside* the mesh — outline invisible on closed geometry.
Sphere probe: `thickness=0.01, offset=1` → radius 0.50→0.51 exactly.
Width PROPOSAL: 0.0025–0.005 m for a ~1.55 m character (hair/skirt
slightly thicker, face/skin thinner or none — settei line disappears on
cheeks/jaw; use Solidify's vertex-group thickness factor to taper to 0
on the face front and hair tips).

Pitfalls:
- **World-space width**: line thins as camera pulls back. That's
  natural for 3D, wrong for a fixed 2D read — choose width at the
  intended framing (full-body vs bust) and accept the other framing
  differs, or drive `thickness` by a driver on camera distance.
- **Hard edges / split normals** open gaps in the hull (shell corners
  separate). Smooth shading + `use_even_offset`; merge-by-distance
  before adding. Sharp garment edges (cuff, hem) are where gaps show.
- **Thin parts** (fingers, hair tips, skirt hem, lash ribbons): hull
  self-intersects and blobs. Taper via vertex group, or exclude the
  part (lash already dark — no hull needed).
- **Open meshes / alpha cards**: hull outlines the card rectangle, not
  the painted strand. Hair must be closed clump volumes if it gets a
  hull (consistent with settei-3D map), or no hull on cards.
- **Shadow acne**: if `shadow_method` is left OPAQUE the invisible shell
  shadows the model — a dark band just inside the silhouette. `NONE`
  above is mandatory. (Newer-version tutorials use LightPath/Is-Shadow
  mixes; in 4.0 Eevee the material setting is the direct fix.)
- Backface culling is an Eevee material property; the same .blend in
  Cycles shows a solid brown shell. Another reason the project is
  Eevee-locked — record it in the file/scene name.

### 3.2 Freestyle recipe + when

```python
sc.render.use_freestyle = True
sc.render.line_thickness_mode = 'ABSOLUTE'   # px; 'RELATIVE' scales with resolution
sc.render.line_thickness = 1.0
vl = bpy.context.view_layer
vl.use_freestyle = True
fs = vl.freestyle_settings; fs.mode = 'EDITOR'
fs.crease_angle = 2.2                        # radians, PROPOSAL ~126°
ls = fs.linesets.new('ink') if not fs.linesets else fs.linesets[0]
ls.select_silhouette = False   # hull already draws silhouette — avoid double line
ls.select_crease = True        # cardigan folds, skirt pleats, hair clump seams
ls.select_border = True        # open-mesh borders (hems, V-neck edge)
ls.select_contour = False; ls.select_external_contour = False
ls.linestyle.color = (0.16, 0.09, 0.07)
ls.linestyle.thickness = 1.6   # px at render res (× line_thickness)
```

(OBSERVED: a fresh lineset defaults silhouette/crease/border ON,
linestyle thickness 3.0 — must be set explicitly; `crease_angle` default
2.346 rad.)

Pitfalls: Freestyle is a **post-render** pass — invisible in viewport,
adds seconds-to-minutes on dense meshes headless, line width is in
pixels (changes with resolution % — lock resolution before judging),
no lines from texture detail (eyes, blush, plaid get nothing), crease
detection on smooth sculpt = noise unless crease angle is high and
topology is clean, suggestive contours off (noisy on hair). Verdict:
hull alone first; add Freestyle crease/border only if interior lines
are missing in the owner-eye render, as a separate A/B.

## 4. Face texture from settei: author, don't project raw

### 4.1 Why raw projection fails

Projecting the settei front view onto the head (UV Project modifier /
project-from-view) bakes a *drawing* onto a *curved* surface: features
smear around the cheek curvature, the far side gets a mirrored ghost,
bangs occlude the forehead in the source, blush/shading in the drawing
becomes permanent albedo, and any head turn reveals the stretch. The
settei is a landmark chart, not a texture. Correct use: measure
landmarks from it (eye width/height/spacing, blush field extent, brow
height, mouth size — in head-units, §6), then **paint a clean texture
in UV space** to those measurements.

### 4.2 Recommended construction

- **UV**: face island frontal and symmetric, given a disproportionate
  share of a 2048² texture (face ≈ half the map); seams behind ears /
  under hairline, never across cheeks. Plaid, cardigan ribbing on
  separate islands/materials (plaid = tiling UV, repeat locked to skirt
  width — vertex-colour plaid shears, per settei map).
- **Painted in face albedo**: skin base, blush field (cheeks + nose
  bridge, soft falloff; hatch variant as alternate texture), brow
  strokes, mouth (closed/small-smile states), tiny nose shadow mark,
  fringe shade mask under bangs (multiply-darkened band), ear inner
  shadow. Blush state swap = texture swap or a second decal layer
  whose opacity the expression recipe drives.
- **Geometry, not texture**: upper lash line as a ribbon proud of the
  face plane (carries the silhouette of the eye), iris as a shallow
  domed disc with painted iris/pupil/highlight texture (highlight
  painted = always in the same place, anime-correct; a real specular
  highlight wanders). No protruding eyeball spheres (reel googly
  failure). Sclera mostly hidden by half-lid default.
- **Projection as guide only**: if a starting placement is wanted,
  compute front-projection UVs deterministically in script for
  front-facing faces only —
  `u=(x−xmin)/(xmax−xmin)`, `v=(z−zmin)/(zmax−zmin)` over the face
  bounding box, second UV layer `FaceProj` — render the settei through
  it, screenshot, then paint the real texture over that guide and
  delete the layer. (UV Project modifier does the same via a projector
  object's −Z; OBSERVED props `uv_layer`, `projectors`, `aspect_x/y`,
  `scale_x/y`. Manual UVs are more reproducible headless and can't be
  disturbed by moving a projector.) Mask/restrict to front faces or
  the back of the head wears a mirrored face.
- Colour space: albedo image `sRGB`; any mask/alpha data image
  `Non-Color`. Wrong space = washed-out or crushed texture that looks
  like a lighting bug.
- Texture filtering: sharp lash/blush-hatch edges can shimmer in
  animation; keep painted lines ≥3–4 px at final texture size, avoid
  1-px hatching (the settei hatch must be redrawn bolder or dropped to
  soft field at render scale — owner-eye call).

### 4.3 Face shading normals

Transfer custom normals from an ellipsoid proxy approximating the skull
onto a face vertex group, so the cel terminator sweeps in one clean arc
and the nose stops casting a wedge (SOURCE, standard anime practice):

```python
mod = head.modifiers.new('face_normals', 'DATA_TRANSFER')
mod.object = proxy_ellipsoid          # hidden from render, parented to head bone
mod.use_loop_data = True
mod.data_types_loops = {'CUSTOM_NORMAL'}
mod.loop_mapping = 'POLYINTERP_NEAREST'
mod.vertex_group = 'face'             # mask: face front only, feather at edges
```

4.0 notes: `use_auto_smooth` still exists on the mesh (OBSERVED; removed
in 4.1+ in favour of a modifier — don't copy 4.1+ instructions).
Modifier order: DataTransfer (normals) → Armature → Solidify outline.
Proxy must follow the head bone or normals swim during head turns.
Same trick, sphere proxy, for hair (§5).

## 5. Hair: clumps, gradient, gloss band

- Geometry: closed tapered clump volumes (cap, 5–7 bang clumps with
  real gaps, hime side locks, back mass), flow topology root→tip.
  Strand detail inside clumps = texture, not geometry.
- UV per clump: V along root→tip, U across. Albedo texture = vertical
  gradient (crown slightly warm brown-black → blue-grey shadow at tips/
  underside, per settei) + faint vertical strand stripes repeating in U.
  Painted gradient is stable in animation; it moves with the clump.
- Gloss band ("angel ring"): it is a *shape*, not a specular — a clean
  band following the skull, ignoring clumps (SOURCE). Two routes:
  1. **Painted**: bright band across V at fixed height in the texture.
     Simple, always on-model; swings with hair secondary motion.
  2. **Shader**: sphere-proxy custom normals (§4.3) + Glossy BSDF
     (roughness ≈0.35, Anisotropy ≈0.6, tangent along clump flow) →
     ShaderToRGB → Constant ramp (black → band colour at ≈0.55) →
     Add over toon colour. Band stays with light/head; needs the
     normal transfer or it shatters per-clump.
  Recommend painted first (deterministic, headless-friendly), shader
  band as A/B. Never both at full strength.
- Hair material shadow tint blue-shifted (§2 table); outline hull on
  hair slightly thicker, tapered at tips; bangs rigid to head.
- Alpha strand cards: avoid for main masses (hull + Freestyle both
  break on them, sorting artifacts in Eevee transparency). If used for
  flyaways: `blend_method='CLIP'`, no outline, no Freestyle.

## 6. Proportions: 6.5 heads, usable numbers

1 head-unit (HU) = crown→chin. Total height H = 6.5 HU. If H = 1.56 m,
HU = 0.24 m. Height of a landmark at `h` HU from crown:
`z = H × (1 − h/6.5)`. Landmarks PROPOSAL (sources disagree by ±0.3 HU,
e.g. knee 4.5 vs 5.0 — the locked settei measurement wins over any
table; settei legs are cropped, so below-hip values are invention until
ruled):

| Landmark | HU from crown | z (H=1.56 m) |
|---|---|---|
| Crown | 0.00 | 1.560 |
| Eye line (anime-low) | 0.55–0.62 | 1.42–1.41 |
| Mouth | ≈0.82 | 1.36 |
| Chin | 1.00 | 1.320 |
| Shoulder line (dropped, cardigan) | 1.35–1.50 | 1.24–1.20 |
| Chest | ≈1.90 | 1.10 |
| Waist / navel (cardigan hem ≈ hip) | 2.60–2.90 | 0.94–0.86 |
| Hip joint / crotch (≈ midpoint) | 3.25 | 0.78 |
| Wrist (arms hanging) / fingertip | 3.25 / ≈3.90 | 0.78 / 0.62 |
| Knee | 4.75–4.95 | 0.42–0.37 |
| Ankle | ≈6.25 | 0.06 |
| Sole | 6.50 | 0.00 |

Widths (PROPOSAL): head width ≈0.72–0.80 HU (face narrower than hair
mass — hair width > shoulder width is the silhouette); shoulders
1.5–1.8 head-widths (≈1.15–1.35 HU, cardigan adds bulk beyond the body
shoulder); hips ≈ shoulders or slightly wider under skirt A-line; neck
width ≈0.3 head-width, short. Elbow ≈ waist level. Check by rendering
ortho front with HU guide lines overlaid and measuring pixels — do not
judge proportions from a perspective beauty shot. Skeleton joint
positions derive from this same table (one measurement lock drives
mesh + rig; reel bone coordinates discarded).

## 7. Headless pitfalls (this machine, OBSERVED)

- `blender -b --factory-startup -noaudio --python build.py -- args…`
  (`--factory-startup` so user prefs/add-ons can't change the result;
  script args after `--`).
- Eevee headless works here via surfaceless EGL fallback
  (`EGL_NOT_INITIALIZED … fallback to surfaceless EGL rendering` in log
  is **not** a failure). OBSERVED cost: 64×64, default 64 TAA samples =
  17.6 s. Set `taa_render_samples=16` (8 for layout checks), lock
  `resolution_percentage=100`, and budget minutes, not seconds, for
  full-res frames on this VM. Freestyle adds its own pass on top.
- **Exit code 0 ≠ correct render.** A black/wrong frame writes happily.
  After every render, pixel-check in the driver script (extrema/mean,
  non-background pixel fraction) and assert scene invariants before
  rendering: engine, view transform, material slot count per outlined
  object, ramp interpolation, outline modifier present + last.
- Version drift: tutorials for 4.2+/5.x use `BLENDER_EEVEE_NEXT`,
  no auto-smooth, different compositor/glare APIs — all wrong or absent
  in 4.0.2. Check any copied snippet against §1–§3 identifiers.
- Paths: pack textures into the .blend or use absolute paths; relative
  image paths break when the driver CWD differs. Save the .blend from
  the same script that renders, so the judged file = the rendered file.
- Determinism: no `bpy.ops` that depend on viewport selection state
  without setting active object/selection explicitly; modifier-apply
  and UV ops are the usual headless context failures — prefer direct
  data API (as in snippets above).

## 8. Builder checklist (acceptance, in order)

1. Grey test: one material, Constant ramp, ortho front/side — terminator
   clean, shadow band present, no fill-light washout.
2. Albedo in: colours match settei swatches under Standard; shadow
   tints hue-shifted, not grey.
3. Outline A/B: hull only vs hull+Freestyle-crease; line brown, no
   double silhouette, no gaps at cuffs/hem, no shadow band inside line.
4. Face: landmarks vs settei measurements (eye/blush/brow/mouth in HU),
   terminator arc clean (normal transfer), blush crosses nose bridge.
5. Hair: mass > shoulders in silhouette, gloss band continuous across
   clumps, blue shadow underlayer, bang gaps real.
6. Proportions: ortho overlay vs §6 table; total = 6.5 HU ±0.05.
7. Headless: one command rebuilds + renders + pixel-checks; log shows
   EGL fallback only, no missing-image pink, no black frame.
8. Owner eye on the render vs settei — likeness stays UNJUDGED until
   then; no metric above substitutes.

## Sources

- ShaderToRGB + Constant ramp toon chain, Eevee-only, PBR-breakage:
  https://blenderlaunchpad.site/blog/blender-toon-shader/ ·
  https://blenderlaunchpad.site/blog/blender-anime-shader/ ·
  https://www.strayspark.studio/blog/how-to-get-anime-toon-look-blender
- Inverted hull Solidify/flip/backface-culling, shadow-mode fix:
  https://ktcg.art/creating-solid-outlines-in-blender ·
  https://surf-visualization.github.io/blender-course/examples/black_outline/ ·
  https://techetips.com/how-to-add-outlines-to-models-in-blender/
- Freestyle settings/API: https://docs.blender.org/api/4.3/bpy.types.FreestyleSettings.html
  (property names re-verified on local 4.0.2)
- UV Project modifier: https://docs.blender.org/manual/en/4.2/modeling/modifiers/modify/uv_project.html
- Hair gloss band + custom normals, face normal transfer:
  https://3dxdev.com/how-to-make-anime-hair-material-in-blender-the-right-order/ ·
  https://github.com/EL4CTEO/blender-skills/blob/ab601e27a247c18773924188eb580f81c561b249/skills/blender-stylized-npr/SKILL.md
- Standard vs AgX: https://fxrender.com/blog/blender-color-management-agx/
- 6.5-head landmarks: https://grasp.study/courses/66c220da-89fe-4b9f-801c-33701aa32dc1/modules/b16ed660-4f0b-403c-9ee8-34a391459653/lessons/9528de87-e5eb-45b5-b474-8885d5547400 ·
  https://rule34.ink/articles/how-to-draw-anime-body-proportions-guide.html
- Local probes (4.0.2): node/modifier/material property names, ramp
  Constant semantics, Solidify sign/offset bbox, lineset defaults,
  view-transform assignment, headless Eevee render + timing.

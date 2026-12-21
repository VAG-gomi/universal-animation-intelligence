# RESEARCHER — Dimension Ladder: 1D Line → Clean Line → 2D Value → 2D Cel Colour

**Role:** researcher only. No image generated, no stage authorised by this file.
**Anchor (permanent, owner-eye verified):**
`~/workspace/uai/examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`
— front (left) + side (right) on one sheet, same scale/ground, never blocky.
**Law carried through every stage:** never blocky; legs/shoes UNKNOWN;
identity and proportions are *traced forward*, never redrawn from memory
or from a text description alone.

Evidence labels: **OBSERVED** = on the anchor sheet / approved settei ·
**INDUSTRY** = standard manga/anime practice (sources §9) ·
**PROPOSAL** = this file's recommendation, owner may rule otherwise ·
**UNKNOWN** = not established; must stay visibly unknown, not be invented.

---

## 1. What "dimension" means in this ladder (local UAI definition)

The industry does not call these stages 1D/2D — that naming is UAI's.
The mapping below is the honest translation, so nobody mistakes a
local label for an industry term:

| UAI stage | What exists on the page | Industry equivalent |
|---|---|---|
| **0. Line sketch (1D) — DONE, anchor** | Lines only: contour, interior detail, landmark guides. No enclosed filled area. | Rough / *genga*-style key drawing; settei proportion sheet |
| **1. Clean line illustration (1D)** | The *same* lines, cleaned: single confident strokes, closed shapes, deliberate line weight. Still no fill. | Cleanup / *douga* final line; tracing (*toresu*); manga inking |
| **2. Flat shape / value sketch (2D)** | Enclosed shapes now carry flat grey values (area exists). No hue, no gradient. | Value plan / notan; manga screentone plan; colour-design value check |
| **3. Flat cel colour illustration (2D)** | The same shapes carry flat colour + one hard-edged shadow tone per material. | *Shiage* (finishing): flats + cel shadow from a colour chart (*iro-shitei*) |

**Stop line:** stage 3 is the top of this ladder. Soft/gradient shading,
painterly rendering, rim light, textured brushes, background scenes, and
any 3D/volume construction are *above* the ladder and not authorised by it.
2D here means flat shape on the page — it is not a step toward a 3D model
and must not borrow 3D habits (slabs, cylinders, turntable thinking).

**One change per stage.** Each stage changes exactly one thing:
stage 1 changes line quality only; stage 2 adds value only;
stage 3 adds hue only. If a stage also moves a proportion, a hem, or a
hair tip, it has failed even if it looks prettier — that is identity drift
wearing a nicer coat. Fix only the wrong section; carry everything else
forward unchanged.

## 2. The anchor: what is locked (OBSERVED)

Proportions **as drawn on the verified sheet** — these numbers, not a
generic canon. Do not "correct" her to 6.5 or 7–8 heads; generation
models will try to normalise her taller/adult, and that is a failure
mode, not an improvement (§8).

| Landmark | Height (u = crown→chin) |
|---|---:|
| Crown | 0.00u |
| Eye line | 0.60u |
| Chin | 1.00u |
| Shoulder | 1.33u |
| Cardigan hem | 3.40u |
| Skirt hem (length itself UNKNOWN — keep as drawn, provisional) | 4.13u |
| Knee (dashed placeholder only) | 5.27u |
| Ground | 5.93u |

Identity anchors — every stage, front **and** side:

- **Hair:** very long, straight, past the waist, tips reaching about
  cardigan-hem level and below at the back/side; straight bangs with
  small vertical gaps; face-framing side locks ending on the chest;
  hair mass wider than the shoulders, falling *behind* the arms;
  tapered strand points, never a blunt slab edge, never puffy volume.
- **Face:** large but half-lidded shy eyes on the 0.60u line, small
  mouth, blush marks on both cheeks; small pointed chin, no jaw angles.
- **Cardigan:** oversized, waist not shown; dropped narrow shoulders;
  deep V-neck; 4 buttons down the centre placket; two patch pockets;
  ribbed hem band; long loose sleeves, ribbed cuffs covering part of
  each hand, only partial fingers showing.
- **Skirt:** pleated, gentle A-line flare from under the cardigan hem;
  plaid = thin vertical + horizontal grid lines (never diagonal),
  sparse thin red line in the colour stage.
- **Silhouette:** narrow. Widest lines are hair and skirt hem, not
  shoulders. Long contours curve; no long straight vertical slab sides.
- **UNKNOWN zone:** legs below the skirt hem are a dashed placeholder;
  shoes/socks do not exist yet. No stage may fill, colour, shade, or
  "complete" them. The UNKNOWN label stays on the sheet, outside the
  silhouette, until the owner rules legs/shoes in his own words.

Colour identity (from the approved settei, OBSERVED as hues, exact
values PROPOSAL in §6): black hair, brown eyes, beige cardigan,
blue-grey/white plaid skirt with thin red lines, pale skin, pink blush.

## 3. Stage 1 — Clean line illustration (still 1D)

**Purpose:** turn pencil sketch lines into final line art that can hold
flat fills later — without moving anything. Industry: cleanup artists
turn rough keys into clean final lines; manga inking puts confident
single strokes on a new layer over a faded sketch, thicker on outer
contours/shadow side, thinner inside (INDUSTRY, §9).

**Changes allowed:** remove sketch doubling/ghost lines, construction
and landmark guide lines; close every shape that will later hold a fill
(hair mass, face, cardigan panels, pockets, sleeves, skirt pleats);
set line-weight hierarchy (silhouette heaviest, hair/cardigan/skirt
edges medium, plaid/ribbing/folds lightest, tapered hair tips).

**Changes forbidden:** any landmark, width, hem, hair length, face
feature, button/pocket count, pose, or front/side relationship;
adding fill, tone, colour, background, shoes, or leg detail;
"beautifying" (bigger eyes, slimmer cardigan, visible waist, longer legs).

**Deliverable (PROPOSAL):** same sheet layout as anchor (front left,
side right, same scale and ground line), clean black line on white,
UNKNOWN box retained, dashed legs retained dashed. Measurement labels
removed from the artwork; verification is done by overlaying the anchor
at low opacity, not by keeping guides in the picture.

**Generation prompt (image-edit, anchor as reference — never text-to-image):**

> Edit the attached sheet. Trace it exactly: same girl, same front view
> left and side view right, same proportions, same heights, same pose,
> same hair length and shape, same oversized V-neck cardigan with
> 4 buttons and 2 patch pockets, same pleated plaid skirt. Only clean
> the pencil sketch into final anime line art: single smooth confident
> black lines, thicker outer silhouette, thinner interior detail,
> closed shapes, white background, no fill, no shading, no colour.
> Keep the legs below the skirt as faint dashed placeholder lines only.
> No shoes, no socks, no feet detail.

**Negative constraints:** no colour, no grey tone, no gradient, no
sketchy/double lines, no vector-uniform line weight, no taller/adult
proportions, no waist, no shortened hair, no extra buttons/fingers/
pockets, no background, no text or watermark (annotations are added
afterwards by script, never generated — models garble text).

**Acceptance checks:** overlay vs anchor — crown/chin/shoulder/hems/
ground within ±0.05u (PROPOSAL tolerance); silhouette matches at
thumbnail size; every fill region closed (flood-fill test leaks nowhere);
front and side landmark heights still agree; dashed legs still dashed.
Owner eye is the final bar; a clean sheet that is a different girl fails.

**Failure modes:** identity drift (face becomes generic pretty anime);
proportion normalisation (legs lengthen, head shrinks); hair shortened
or given wavy volume; cardigan slimmed to show waist/figure; slab
straightening of hair/cardigan sides (blocky veto); sketch lines kept
as "style"; shapes left open so stage 2 fills leak; hands completed
with invented fingers; side view quietly becoming 3/4 view.

## 4. Stage 2 — Flat shape / value sketch (2D, greyscale)

**Purpose:** prove the shapes read as flat areas and the light/dark
design works *before* colour can hide mistakes. Industry: value/notan
planning and manga tone planning use 3–4 value steps (paper white,
midtone, shadow, deep black) with deliberate large dark shapes
(INDUSTRY, §9). This stage is also where the shadow *shapes* are
designed, so stage 3 only has to colour them.

**Changes allowed:** fill each closed shape from stage 1 with one flat
grey; add one flat shadow shape per material where form turns from a
single stated light direction (PROPOSAL: upper-left, soft, shy mood —
owner may rule otherwise); blush becomes a light flat shape.

**Value plan (PROPOSAL, 4 steps + line):**

| Shape | Value | Why |
|---|---|---|
| Hair | darkest (near-black, but lighter than line so strands survive) | largest dark mass; frames face |
| Skirt | mid-dark; plaid lines slightly darker, low contrast | second dark, below cardigan |
| Skin | lightest (near paper) | face/hands read first |
| Cardigan | light-mid | big light shape between two darks — the sandwich that makes her read |
| Shadow shapes | one step darker than their own base, hard edge | cel logic, designed here, coloured later |
| Legs/shoes | **no value at all** — dashed line only, paper white | UNKNOWN stays unknown |

**Changes forbidden:** hue; gradients/airbrush/soft edges; more than
one shadow step per material; moving any line from stage 1; filling
legs; background tone; plaid becoming high-contrast checkerboard
(value noise that fights the face).

**Generation prompt (image-edit, stage-1 sheet as reference):**

> Edit the attached clean line sheet. Do not redraw or move any line:
> same girl, same front and side views, same proportions and pose.
> Fill the enclosed shapes with flat greyscale values only: hair
> darkest grey, skirt mid-dark grey with subtle darker plaid lines,
> cardigan light grey, skin almost white. Add one flat hard-edged
> shadow shape per area, light from upper left: under bangs, under
> chin, inside sleeves, under cardigan hem, skirt pleat shadows.
> No colour, no gradients, no soft shading, white background.
> Legs below the skirt stay unfilled dashed lines only.

**Negative constraints:** no colour, no gradient/airbrush, no
photoreal shading, no rim light, no background, no filled legs/shoes,
no line movement, no extra shadow steps.

**Acceptance checks:** squint/thumbnail test — hair dark mass, light
cardigan, mid-dark skirt, pale face all separate at small size;
exactly the planned value steps, sampled by eyedropper (no hidden
gradients); shadow edges hard; front/side use the same value for the
same material; overlay vs stage 1 shows zero line movement.

**Failure modes:** gradient creep (model "renders" instead of filling);
value collapse (hair merges with line/skirt, cardigan blows to white
and merges with skin/background); plaid contrast stealing the focal
point; shadow shapes invented per-view inconsistently (front lit from
left, side lit from right); soft blush airbrush; legs quietly filled
skin-grey — an UNKNOWN violation, fail kept.

## 5. Stage 3 — Flat cel colour illustration (2D)

**Purpose:** the finished flat-colour sheet. Industry: *shiage*
finishing fills cleaned line art flat, without gradients, from a
codified colour chart specifying base, shadow, and highlight per
material, checked against the character's colour model (INDUSTRY, §9).
Colour here is *assigned to shapes that already exist* — stage 3
invents no shape, shadow, or proportion.

**Changes allowed:** replace each grey with its flat colour; replace
each shadow grey with that material's shadow colour (darker, slightly
more saturated, hue shifted cooler — never black/grey multiplied
blindly); eyes and blush coloured; thin red plaid lines added inside
the existing plaid grid; at most one small flat hair highlight shape
if the owner wants it (PROPOSAL: keep minimal or none — shy, soft).

**Palette (PROPOSAL starting values — sample/refine from the approved
settei and owner-eye before locking; not observed fact):**

| Material | Base | Shadow (one step) |
|---|---|---|
| Hair | near-black warm `#2A2320` | `#171210` |
| Skin | pale warm `#F6E3D3` | `#EBC3AC` |
| Blush | soft pink `#F2A7A0` | — (flat only) |
| Eyes | brown `#6B4226`, dark pupil, white highlight dot | — |
| Cardigan | beige `#D9C3A3` | `#B99F7C` |
| Buttons | dark brown `#4A3826` | — |
| Skirt | blue-grey `#7C8AA0` + white plaid lines `#E8ECF2` | `#5E6C82` |
| Plaid accent | thin red line `#B84A4A`, sparse | — |
| Line | warm near-black, unchanged from stage 1 | — |

**Changes forbidden:** soft/gradient shading, second shadow step
(unless owner rules), rim light, glow, background scene, colour
shifting identity (hair blue/purple sheen, cardigan yellow/brown,
skirt navy/black), plaid scale/angle change, filled/coloured legs,
shoes, socks, skin-tone legs "to finish the picture".

**Generation prompt (image-edit, stage-2 sheet as reference, stage-1
line sheet as second reference if the tool allows):**

> Edit the attached greyscale value sheet into flat cel colour. Do not
> redraw or move any line or shadow shape: same girl, front left, side
> right, same proportions, pose, and shadow placement. Colour flat
> only, hard edges, no gradients: long black hair, brown eyes, pale
> skin, pink blush, oversized beige V-neck cardigan with dark buttons,
> blue-grey and white plaid pleated skirt with sparse thin red lines.
> One flat shadow tone per material, slightly cooler and darker.
> White background. Legs below the skirt remain unfilled dashed lines,
> no shoes, no socks.

**Negative constraints:** no gradient/airbrush/painterly rendering, no
rim light/glow, no background, no saturated "poster" colours, no
hair shine bands unless ruled, no invented legs/shoes, no text.

**Acceptance checks:** convert result to greyscale — it must match the
stage-2 value plan (colour added nothing structural); eyedropper
sample each material front vs side (same colour both views); plaid
still vertical/horizontal grid, red lines thin and sparse; overlay
vs stage 1 zero line movement; UNKNOWN zone still empty dashed.
Owner eye final: same girl as the anchor, or it fails regardless of polish.

**Failure modes:** rendering creep (soft shading = above-ladder);
palette drift (beige→mustard, black hair→blue); shadow colour = grey/
black multiply (lifeless); plaid becoming tartan/checkerboard or
diagonal; eyes over-rendered (gradient iris, sparkles) pulling her
into a different character; background added "for presentation";
legs/shoes invented at the last step because colour makes the gap
feel unfinished — the gap is honest, keep it.

## 6. Cross-stage rules (the ladder's rails)

1. **Reference-locked editing only.** Every generation takes the
   previous stage's sheet as its image reference. Text-only generation
   at any stage = a new girl; reject without judging prettiness.
2. **Whole sheet, both views, every time.** Front and side travel
   together at the same scale/ground so they cannot drift apart.
   (If a tool forces single-figure edits, front first, then side using
   the finished front + anchor side as references, recompose, and
   re-verify shared landmark heights — PROPOSAL fallback, higher risk.)
3. **Annotations by script, not by model.** UNKNOWN box and any labels
   are composited after generation; generated text is a defect.
4. **Attempts counted, failures kept.** A failed stage is recorded as
   FAIL kept with its wrong section named; retry fixes only that
   section. No silent re-rolls until pretty, no merging best parts
   from different attempts into a fake pass.
5. **Owner eye gates each rung.** Stage N+1 does not start until the
   owner accepts stage N as the same girl. Machine checks (overlay,
   eyedropper, flood-fill) support his eye; they never replace it.
6. **UNKNOWN is a feature.** Dashed unfilled legs through all stages
   are correct delivery, not incompleteness. Legs/shoes enter only by
   owner ruling, as their own design step, then re-enter the ladder
   at stage 1 for that region.

## 7. Ladder at a glance

```
Stage 0  line sketch (1D)        DONE — anchor, owner-eye verified
   │     change: line quality only
Stage 1  clean line (1D)         closed shapes, line-weight hierarchy
   │     change: flat value only
Stage 2  shape/value sketch (2D) 4 value steps, shadow shapes designed
   │     change: hue only
Stage 3  flat cel colour (2D)    shiage flats + 1 shadow tone/material
   ✕     soft render / 3D / background / invented legs — above ladder
```

## 8. What this file does not authorise

No image generation, no stage start, no palette lock, no legs/shoes
design, no 3D/volume work. Next step, when the owner rules it, is
stage 1 alone (clean line from the anchor), judged by his eye against
the anchor before stage 2 is even discussed.

## 9. Sources

- Anchor sheet + landmarks: `~/workspace/uai/examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png` (OBSERVED); proportion research: `RESEARCHER_ONE_D_SKETCH.md` in this folder.
- Anime pipeline (settei → genga → douga cleanup → shiage colour from colour models): https://myanimeverse.com/blog/how-anime-is-made and https://www.otsulabs.com/blog/anime-pipeline-in-a-real-studio
- Cel finishing: flat paint without gradients, line on front / colour behind, colour chart (*iro-shitei*), checking: https://www.sakugaart.com/en/the-anime-cel-painting-on-acetate/ and https://animation-cel.com/glossary/finishing
- Manga/illustration workflow (rough → clean inks, line-weight rules → flats under inks → cel shadow, 3–4 value steps): https://paintingproguide.com/how-to-do-digital-comic-style-painting/ and https://www.styleframe.ai/blog/how-to-draw-manga-procreate
- Cel colour practice (base + one hard-edged shadow + optional highlight, shadow hue shift, consistent light direction): https://www.styleframe.ai/blog/how-to-color-anime-in-procreate and https://procreateartbrushes.com/en/blog/how-to-color-anime-in-procreate-cel-shading

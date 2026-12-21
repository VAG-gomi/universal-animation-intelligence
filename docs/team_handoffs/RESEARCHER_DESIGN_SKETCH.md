# Researcher — Manga/Anime Character Design (Settei) for Miss Shy Lady

Role: researcher, design only. No building, no retune, no new proof.
Images viewed directly:

- A. Reel model: `~/workspace/uai/examples/reel_character/out/model_sheet_turnaround.png`
  (1440×640; front/side/back, each figure 560 px tall, aligned) + `pose_sheet.png`
- B. Second-avatar animation frame: `~/workspace/uai/examples/design_sketch/frames/working_03.png`
  (480×480), checked against `idle_03.png` in the same folder
- C. Reference: `~/workspace/avatars/avatar-1797025422350540551-1.webp` (1600×1600)

## 0. Ledger trace — which section is wrong

Carried forward, not re-opened: executive PASS (240/240 tasks, 41/41 bars,
independence-anchored), purpose/hello=greeting-wave ruling, rig/construction
findings, reel FAIL kept, likeness UNKNOWN, owner eye UNJUDGED, not acting,
no Step 7 earned by this note.

Wrong section = **design translation, before modelling**. The reel kept the
attribute nouns — long black hair, beige cardigan, plaid skirt — and lost the
art-style grammar that makes those nouns *her*: line, eye construction, blush
grammar, hair-clump rhythm, soft volume, palette ratios. Choosing the right
action (executive) cannot rescue a wrong character; a correct turnaround of
the wrong design is still the wrong character. Fix only this section:
reference → settei (design sheet) → then model/rig/construction reuse what
already exists.

## 1. Art style first (the lesson manga/anime design teaches)

A character is not a checklist of items. In manga/anime the identity lives in
a repeatable drawing grammar, and a **settei** (設定, production model sheet)
exists so any animator/modeler redraws the *same* character on-model: height/
proportion chart with guide lines, turnaround, hair detail page, expression
chart, costume breakdown, flat colour swatches (lit/shadow/blush). Silhouette
first, then shape language, then detail; hair and eyes carry most of the
recognition, so they get their own construction rules, not loose copying.

Her style (from C, confirmed simplified in B): contemporary soft
light-novel / shōjo-moe illustration —

- **Line:** thin warm-brown line, not black outline; line disappears into
  hair shadow and skin. No hard contour around cheeks/jaw.
- **Rendering:** soft cel — one warm shadow shape + gentle gradient, glossy
  hair highlight band, luminous skin. Not flat vertex colour, not realistic.
- **Face grammar:** small pointed chin, narrow jaw, large brown eyes set low,
  heavy upper lash line, half-lidded shy gaze, thin raised brows, near-absent
  nose (tiny shadow), tiny mouth. Blush is a *sign*, not makeup: in C a wide
  pink field across nose and both cheeks with fine diagonal hatching + one
  sweat drop; in B the same field simplified to soft pink. That blush field
  is as identifying as the hair.
- **Shape language:** circles/ovals everywhere — round hair mass, baggy
  rounded sleeves, soft A-line skirt. Almost no sharp triangles except hair
  tips and skirt pleat points. Shy = inward curves, hands pulled to chin/ear,
  shoulders dropped, gaze averted/down.
- **Palette ratios:** black hair is the largest dark mass; beige cardigan the
  largest light mass; skirt is mostly grey/navy/white check with *thin* red
  lines as accent only; pink blush is the single saturated accent on skin.

B (`working_03`) is the proof this grammar survives simplification: crisper
line, flatter two-tone cel, fewer gradients — still unmistakably her. B is
therefore the **style bridge / rendering target**. But B is a single occluded
pose (desk, laptop, headphones hide skirt, legs, ears, back hair), so B
cannot be the geometry source. That missing geometry is exactly what a settei
must supply; neither B nor C (cropped, seated) shows full height, legs,
shoes, or back view — those are UNKNOWN/invented until declared.

## 2. Exact comparison A (reel) vs B (working frame) vs C (reference)

| Design element | C reference | B working_03 | A reel turnaround — exact difference |
|---|---|---|---|
| Overall read | Soft illustrated girl, shy, luminous | Same girl, cleaner animation cel, focused-shy at laptop | Low-poly faceted doll/mannequin; generic long-hair figure |
| Line / shading | Thin brown line, soft cel + gradient, hair gloss band | Clean dark-brown line, flat 2-tone cel | No line art at all; flat faceted vertex colour, no cel shadow shapes, no gloss |
| Proportions | Cropped seated; head large vs shoulders, narrow shoulders | Head large, shoulders narrow/sloped, torso soft | Head small and narrow on long thin legs (~5.5–6 head-units by pixels, legs dominate); shoulders boxy-wide; reads older/stiffer, not soft-moe |
| Face shape | Oval, small pointed chin, full cheeks | Oval, small chin, full cheeks | Narrow rectangle face, chin barely tapered, cheeks flat |
| Eyes | Large brown, heavy lash, half-lidded, gaze sideways-down, white highlight | Large brown, rounder, gaze down at screen, highlight | Small round googly eyes, white ring visible, stare straight out; protrude in side view. Expression flips shy→surprised doll |
| Brows | Thin, raised, slightly uneven (worried-shy) | Thin, soft, low | Thick dark arcs high on forehead |
| Blush | Wide pink field nose+cheeks, diagonal hatch, sweat drop | Soft pink field across cheeks/nose | Two separate round pink discs on cheeks only; no nose bridge field, no hatch |
| Nose/mouth | Tiny nose shadow, tiny closed mouth | Tiny nose, tiny mouth | Dot nose, dot mouth, centred like a doll face |
| Hair mass | Huge volume > skull, flows diagonally, blue-grey shadow underlayer, warm brown crown highlight | Large volume, falls behind back to waist/hip, blue-grey shadow, tapered strand ends | Black slab/helmet cap with squared sides; no volume over skull, no highlight, no blue shadow |
| Bangs | Full blunt fringe with vertical strand separations, uneven tips above eyes | Full fringe, strand separations | Solid straight fringe block, helmet edge, no separations |
| Side locks | Long framing locks in front of shoulders to chest/waist, tapered points | Framing locks to chest, tapered | Two straight rectangular panels hanging to waist, blunt/jagged ends |
| Back hair | Not shown (UNKNOWN) | Behind back, layered tapered ends | Solid black curtain to skirt hem, jagged points, covers whole cardigan back |
| Side hair | Layered depth, strands separate | Layered, headphone over it | Near-zero thickness: a thin black line/plane in profile — depth collapses |
| Cardigan shape | Oversized, dropped shoulder, baggy rounded sleeves, soft folds, V-neck opening | Oversized, dropped shoulder, baggy sleeve, V-neck | Boxy trapezoid tube, flat chest, straight tube sleeves wider than legs, no folds |
| Cardigan details | Ribbed cuffs/hem/placket/pocket tops, patch pockets low, 3 dark buttons visible (crop); B/idle show the placket run | Ribbed cuff, 2 buttons visible, V placket | No ribbing, no V (flat skin rectangle at neck), 2 buttons, pockets render as jagged triangles, jagged hem |
| Skirt | Large grey/navy/white plaid, thin red lines, soft pleats, length hidden by crop | Only a plaid hint at hem (occluded) | Short sharp A-line, red/blue *diagonal stripes* — no horizontal bands, so not plaid; red dominant instead of accent; hard pleat triangles |
| Arms/hands | Slim hands, fingers detailed, hands at chin/ear (shy acting) | Hand on keyboard + hand at headphone, fingers read | Tiny hands visibly detached from sleeve ends, finger stubs; arms straight tubes |
| Legs/shoes | Not shown (UNKNOWN) | Not shown (occluded) | Invented: long straight cylinders, no knee/calf/ankle taper; black blob shoes, huge oval in side view |
| Props | None | Beige over-ear headphones + laptop + desk (working state, not identity) | None — correctly absent, but working state therefore has no design source yet |
| Turnaround value | One 3/4 pose, identity authority | One 3/4 pose, style-simplification authority | Front/side/back aligned at same height — turnaround *form* correct, but it turns around the wrong design; side view exposes collapsed hair depth and protruding face parts |

One-line diagnosis: **A preserved the costume list and lost the drawing.**
Every identity-carrying element in C/B — half-lidded eyes, blush field,
hair volume/clumps/highlight, baggy rounded cardigan, grey plaid with red
accent — was replaced by a generic equivalent. That is why it reads as a
doll wearing her colours, not as her.

## 3. The settei she actually needs (design understanding, full)

Build the sheet before any model work. Five pages, all same scale, guide
lines at crown / eye line / chin / shoulder / waist / hip / knee / ankle.
Nothing blowing, no pose, no props on the measuring pages.

**Page 1 — Proportions + turnaround.** Front, 3/4 front, side, 3/4 back,
back, orthographic. Lock head-unit count first: her style sits in the
soft-moe band, so *propose* ≈6–6.5 heads with a larger head and shorter,
softer legs than A (owner eye rules; C/B are cropped so full height is not
measurable from them — mark legs/shoes/socks as declared invention, never
as reference). Mark waist and knee in head-units; shoulder width vs head
width; skirt hem height; hair endpoint height (front locks vs back mass
separately). Silhouette test: black-fill must still read hair-mass /
cardigan-volume / skirt-flare as three separate shapes.

**Page 2 — Face construction + expression sheet.** Head construction:
skull circle, jaw taper to small chin, eye line below mid-head, eye width
and one-eye gap, nose/mouth spacing, ear position. Eye construction drawn
large: lash shape, iris/pupil/highlight zones, half-lid default. Then
8 expressions at same scale, each as brow+lid+gaze+mouth+blush recipe:
neutral, shy (default: half-lid, gaze aside, blush field), embarrassed
(hatch blush + sweat drop, brows up), working/focused (B: gaze down, soft
blush), hello/smile, bow (eyes down/closed), surprised, sad. Blush has
three locked states: none / soft field / hatched field — never two discs.

**Page 3 — Hair construction.** Hair is drawn as 3–5 large clump masses
over a skull larger than the head, then strand separations inside clumps.
Lock: fringe shape and its strand separations/tip rhythm; side-lock width,
length, taper; back-mass width, length, endpoint points (hardest view —
draw it, do not infer from front); side profile depth (the exact thing A
collapsed); crown highlight band shape; blue-grey shadow underlayer where
it appears. Count the main clumps — that count is a rule, drift there is
where likeness dies first.

**Page 4 — Costume breakdown.** Layers inside-out: cardigan construction
(dropped shoulder point, sleeve volume and cuff ribbing, V-neck depth and
placket, button count/spacing — resolve C's 3-visible vs idle frame's
4-button placket and lock one number, patch-pocket position/ribbed top,
hem ribbing, where folds gather at elbow/waist); skirt (waistband, pleat
count/depth, hem length, plaid repeat drawn flat: grey/navy/white bands
both directions + thin red line, repeat size vs skirt width); legs/shoes
declared invented until owner supplies/rules. Headphones + laptop on a
separate prop page as *working-state* items, beige to match cardigan,
never part of identity silhouette.

**Page 5 — Colour + rendering rules.** Flat swatches with lit/shadow pairs:
hair base / blue-grey shadow / warm highlight; skin lit / shadow / blush
soft / blush hatch; cardigan lit / shadow / ribbing shadow; skirt plaid
colours in ratio; eye iris/pupil/highlight. Rendering rule from B: clean
brown line, two-tone cel shadow with soft edge on skin/hair, no faceting,
no realistic texture. If the final medium is 3D, this page becomes the
toon-shading spec (shadow ramp + outline), not vertex colour.

**Acting note (connects design to executive):** her characteristic poses
are design, not decoration — hands to chin/ear, shoulders in, gaze averted
(shy); one hand keyboard, one to headphone (working, B); greeting wave
(hello, ruled). Pose sheet draws these three so construction targets exist
before animation.

## 4. Connection map

```
C reference (identity authority: face/hair/costume grammar)
   + B working/idle frames (style bridge: grammar survives flat cel;
     working-state props; still occluded, not geometry)
        │
        ▼
SETTEI  ← the missing/wrong section, fix here only
  p1 proportions+turnaround   p2 face+expressions   p3 hair construction
  p4 costume breakdown        p5 colour/rendering   + pose sheet
        │  (every later stage measures against this, not against C directly)
        ▼
Model proportions/topology ──► Rig + weights ──► Construction renders
        ▲                            ▲                     │
        │                            │                     ▼
Executive PASS (carried:     hair/cardigan/skirt    Owner eye judges
chooses purpose/pose;        secondary motion       likeness vs settei,
cannot fix wrong design)     rules from p3/p4       then vs C
```

Rules of the map: C outranks B outranks A for identity; A is only a
geometry/rig scaffold whose proportions, face, hair and costume must be
re-derived from the settei, not patched cosmetically. Unknowns (back hair
in C, legs, shoes, full height, button count) stay labelled UNKNOWN/
invented on the sheet until owner rules — a settei that hides invention
repeats the reel failure in nicer drawing.

## 5. What "fixed" looks like (design bars, before modelling)

1. A stranger could redraw her from the settei alone and B/C would match:
   same fringe rhythm, blush field, eye shape, cardigan volume, plaid ratio.
2. Black-fill silhouette separates hair / cardigan / skirt; side view hair
   has real depth; back view is drawn, not extrapolated.
3. Expression sheet covers shy/embarrassed/working/hello/bow with
   brow-lid-gaze-mouth-blush recipes, not just mouth swaps.
4. Every invented surface is listed on the sheet as invented.
5. Owner eye judges the settei itself first — cheapest place to fail.
   Only then does the model get rebuilt to it; executive PASS and prior
   rig/construction knowledge carry forward unchanged.

Sources (settei/model-sheet practice): ezcharacter.com anime reference
sheets; charagacha.com character design sheet guide; theposterstars.com
anime female character sheet; build-an-anime-character.wiki design guide.
Prior handoffs: RESEARCHER_REEL_CHARACTER.md, REVIEWER_REEL_CHARACTER.md
(FAIL kept), REVIEWER_EXECUTIVE_ANCHOR.md (PASS carried).

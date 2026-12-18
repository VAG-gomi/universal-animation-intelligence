# Stage A — Pivot / Overlap Map (pro card v4, ARTIST role)

Status: attempt 1 of max 2 used. NO pass claim. Owner eye gate pending.
Code declaration: code did NOT paint her. Image model painted parts on
chroma-green sheets; code only chroma-keyed/cropped/alpha-processed those
paintings (plus declared neutralising of chroma spill in the shadow only)
and composited/scales them (`extract_and_composite.py`, `composite.py`).
Plain composite background canvas is the only code-made surface.

## Painting attempts
- Attempt 1: 3 sheets requested in parallel.
  - `source-sheets/sheet1-backhair-legs-skirt-shadow.webp` — painted OK.
  - Sheet 2 (torso/cardigan/arms) — BLOCKED by image tool safety check.
    Not retried/reworded (tool instruction). Consequence below.
  - `source-sheets/sheet3-head-face-fronthair-hands.webp` — painted OK.
- Attempt 2: NOT used; held for owner ruling.

## Layer order (back → front, as composited)
contact-shadow (under all) > back-hair > legs > skirt > torso >
cardigan > arm-right + arm-left > head > face-eyes-blush >
front-hair-strands > hand-right + hand-left

## Per-part: pivot, limits, underneath, truth label
Coordinates are fractions of each layer file (x,y from top-left).

| # | file | truly separate painted layer? | pivot joint | suggested limits | painted complete underneath |
|---|---|---|---|---|---|
| 13 | layers/13-contact-shadow.png | YES (sheet1) | centre (0.5,0.5), scale/opacity only | scale 0.8–1.15, opacity follows height | n/a |
| 01 | layers/01-back-hair.png | YES (sheet1) | crown (0.5,0.06) | sway ±6°, lag behind head | full hair mass incl. area behind body/head painted |
| 02 | layers/02-legs.png | YES (sheet1) | hips (0.5,0.04) | shift ±10px, knee-bend NOT possible (single piece) | thighs painted up under skirt line |
| 03 | layers/03-skirt.png | YES (sheet1) | waistband centre (0.5,0.05) | sway ±4°, hem lag | full waistband painted (hidden under cardigan in composite) |
| 04 | layers/04-torso-REGION.png | NO — cropped region of approved turnaround-v2 FRONT (neck/chest V only) | sternum (0.5,0.3) | follows cardigan | NOT complete: no torso under cardigan exists; moving cardigan reveals hole. Sheet-2 block bound. |
| 05 | layers/05-cardigan-REGION.png | NO — cropped region of turnaround-v2 FRONT, arms/hands/hair-strand/skirt-strip painted inside it | waist centre (0.5,0.85), breathe scale-y | breathe ±1.5% | NOT complete under arms: arms are inside this region, not painted beneath separate arms |
| 06 | layers/06-arm-right-REGION.png | NO — sleeve region crop, duplicates pixels inside cardigan region | shoulder (0.75,0.08) | rotate −8°..+10° about shoulder; edge artifacts beyond | cuff/hand area incomplete (hand painted inside region edge) |
| 07 | layers/07-arm-left-REGION.png | NO — sleeve region crop, duplicates pixels inside cardigan region | shoulder (0.25,0.55) | rotate −6°..+8°; edge artifacts beyond | as arm-right |
| 08 | layers/08-head.png | YES (sheet3) | neck base (0.55,0.88) | tilt ±7°, nod ±5° | full forehead/hairline, ears, neck painted; blank face (no features) by design |
| 09 | layers/09-face-eyes-blush.png | YES but bound: painted as skin patch carrying eyes/brows/hatch blush/mouth/sweat, NOT features-only transparent | face centre (0.5,0.5), moves locked to head | translate ±6px for gaze/blush intensity swaps only | patch edge visible if misregistered (see composite flaw) |
| 10 | layers/10-front-hair-strands.png | YES (sheet3) | crown (0.55,0.05) | sway ±5° lagging head; bangs stay over forehead | strands complete incl. chest strand; hollow face window |
| 11 | layers/11-hand-right.png | YES (sheet3), clutching fist | wrist (0.45,0.92) | locked to arm-right cuff, ±10° | wrist stub complete |
| 12 | layers/12-hand-left.png | YES (sheet3), hair-touching | wrist (0.5,0.95) | locked to arm-left cuff/ear, ±10° | wrist stub complete |

Exactly 2 hands in painted sheets and composite.

## Overlap / depth relations
- Back-hair behind everything except shadow; its tips must stay visible
  outside cardigan/skirt silhouette.
- Legs under skirt hem; skirt waistband under cardigan hem.
- Torso region only visible in cardigan V; cardigan over skirt top.
- Arms over cardigan front; hands over cuffs, chest and front-hair strand.
- Head over arm-left cuff top and cardigan shoulders; face patch over head;
  front-hair over face patch edges, forehead and chest; hand-left over
  front-hair at ear.

## Honest bounds / known flaws (attempt 1)
1. Torso, cardigan, both arms are REGION crops from approved turnaround
   art, not separate complete-underneath painted layers — sheet-2 painting
   was safety-blocked and not reworded/retried. This is the largest gap:
   cardigan-under-arm and torso-under-cardigan completeness NOT achieved.
2. Head/face/front-hair geometries were painted separately and do not
   register perfectly: composite shows forehead skin gap under bangs,
   face-patch edge, one eye partly covered by a front-hair shape, small
   green fringe at face edge. Parts themselves are complete; registration
   is the flaw.
3. Cardigan region carries a skirt strip at its hem and rectangular crop
   edges at shoulders; arm regions double-paint identical pixels.
4. Face layer is a skin patch, not transparent features-only.
5. Legs are one piece (no per-leg/knee pivot); back-hair one piece.
6. Composite is an assembly proof in resting shy pose, not a beauty pass
   and not animation. No Space edited.

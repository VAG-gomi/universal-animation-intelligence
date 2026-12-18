# Stage A attempt 2/2 (final) — Pivot / Overlap Map v2 (pro card v4, ARTIST)

Status: NO pass claim. Owner eye gate pending.
Code declaration: code did NOT paint her. Image model painted 4 new
chroma-green sheets (`source-sheets-v2/sheetA..D`); code only
chroma-keyed/cropped (`extract_v2.py`) and placed/scaled layers
(`composite_v2.py`; face layer additionally non-uniformly squashed
178x112 in composite to register mouth above chin). Plain background
canvas is the only code-made surface. No safety block this attempt:
costume-parts-only framing (flat garments, empty sleeves, no person/
skin/hands in sheets A/B) painted cleanly.

## What changed vs attempt 1
- Torso, cardigan, both arms: REGION crops REPLACED by true separate
  painted complete layers (below). No region crop remains in layers-v2.
- Face: skin patch REPLACED by features-only transparent layer
  (eyes/brows/moderate hatch blush/small mouth, gaze down-side).
- Front hair: repainted hollow bangs+side-locks, registers to head.
- Exactly 2 hands in stack: existing 11/12 only. New sleeves are empty
  (dark cuff interiors, no baked hand/fist anywhere).

## Layer order (back → front, as composited in composite-proof-v2.png)
13 shadow > 01 back-hair > 02 legs > 03 skirt > 04 torso-top >
05 cardigan-body > 06 arm-right + 07 arm-left > 08 head >
09 face-features > 10 front-hair > 11 hand-right + 12 hand-left

## Per-part truth labels (layers-v2/)
| file | size | truth |
|---|---|---|
| 01-back-hair.png | 760x800 | SALVAGE attempt1, separate painted, complete behind body |
| 02-legs.png | 324x714 | SALVAGE, separate painted, thighs complete under skirt; one piece, no knee pivot |
| 03-skirt.png | 459x391 | SALVAGE, separate painted, waistband complete under cardigan |
| 04-torso-top.png | 635x811 | NEW sheetA: complete cream blouse garment, neckline-to-hem closed silhouette, complete under cardigan |
| 05-cardigan-body.png | 609x799 | NEW sheetA: complete beige cardigan BODY, no arms/hands baked, buttons/pockets/ribbed hem, complete under both sleeves |
| 06-arm-right-sleeve.png | 770x849 | NEW sheetB viewer-left: complete bent empty sleeve, shoulder cap to ribbed cuff, no hand |
| 07-arm-left-sleeve.png | 552x880 | NEW sheetB viewer-right: complete raised empty sleeve, elbow to ribbed cuff, no hand; upper-arm/shoulder segment short (see bounds) |
| 08-head.png | 466x647 | SALVAGE, blank head/neck complete |
| 09-face-features.png | 795x572 | NEW sheetC: features ONLY, transparent between; moderate blush with headroom (not startle peak) |
| 10-front-hair.png | 845x1630 | NEW sheetD: bangs + side locks, hollow face window, long lock to chest |
| 11-hand-right.png | 253x339 | SALVAGE clutching fist (hand 1 of 2) |
| 12-hand-left.png | 192x366 | SALVAGE hair-touch hand (hand 2 of 2) |
| 13-contact-shadow.png | 611x242 | SALVAGE |

Pivots (fraction of layer): back-hair crown (0.5,0.06); legs hips
(0.5,0.04); skirt waist (0.5,0.05); torso sternum (0.5,0.25);
cardigan waist (0.5,0.9) breathe scale-y ±1.5%; arm-right shoulder
(0.18,0.10) rotate about shoulder, hand locked to cuff (0.82,0.42);
arm-left elbow (0.35,0.92), cuff (0.72,0.08), hand locked to cuff;
head neck base (0.55,0.88) tilt ±7°; face locked to head, ±6px gaze
shift; front-hair crown (0.5,0.04) sway lag; hands wrist (0.5,0.92).

## Honest bounds / flaws (attempt 2)
1. Cardigan V interior was painted as opaque tan lining, so the cream
   torso-top underneath is complete but occluded inside the V in the
   composite (visible only if cardigan moves/opens). Not code-erased.
2. Arm-left sleeve is mostly forearm; its shoulder connection is hidden
   behind cardigan/head — rotating it far will expose the short upper arm.
3. Face features painted with mouth far below blush; composite uses a
   declared vertical squash (178x112) to register. Iris colour shifted
   red-brown by chroma unmixing of translucent strokes over green
   (formula in extract_v2.py); blush recovered pink, moderate.
4. Viewer-left eye partly under front-hair lock edge; brows partly under
   bangs. Registration good, not perfect.
5. Back-hair shows as dark band between neck and cardigan V.
6. Cuff openings wider than wrists: small dark cuff interior remains
   visible beside each wrist (truthful empty-sleeve geometry).
7. Legs/back-hair remain single pieces (no per-leg/knee pivots).
8. Resting shy posture as composited: shoulders raised/inward via
   cardigan+sleeve placement, gaze down-side, moderate blush.
   Assembly proof only — not animation, no Space edited.

# RESEARCHER — 1D Full-Body Sketch: Miss Shy Lady Proportions & Lines

**Role:** researcher only. No image built, no model built.
**Owner law:** never blocky. First deliverable is a **1D full-body sketch** —
avatar proportions as *lines* (gesture / centerline / contour), not boxes,
cylinders, volumes, or a 3D form.
**Source:** approved settei `~/workspace/uai/examples/design_sketch/settei_sketch.webp`
(2048×1152), labelled on-sheet "1/6.5 head ratio, soft anime proportion",
"No.01 / SAME GIRL, long hair, cardigan".
**Character:** Miss Shy Lady — long black hair past waist, bangs with small
gaps, side locks, brown eyes, blush, oversized beige V-neck cardigan,
blue-grey/white/red-line plaid skirt, 6.5 heads.

Evidence labels: **OBSERVED** = measured on the settei · **INFERRED** =
derived from the 6.5-head canon where the settei is cropped/hidden ·
**UNKNOWN** = not in the settei, owner must rule or accept a proposal.

---

## 1. How the measurements were taken

Front, side, and back figures were cropped and enlarged; landmark points
(crown, chin, shoulder, elbow/sleeve bend, cuff, hems, hair tips) were
located on each crop and converted to head units:

```
1 HU (head unit) = crown → chin distance in that view
landmark HU      = (landmark y − crown y) / HU
```

Front view: crown y=54, chin y=269 (per-1000 crop coords) → 1 HU = 215.
All front numbers below come from that arithmetic, not eyeballing.

**Cross-view inconsistency (OBSERVED, do not silently average):** the side
figure is drawn with a longer torso than the front. In its own HU, side
skirt hem = 4.53 HU vs front 4.03 HU; side cardigan hem = 3.67 vs front
3.27; yet shoulders agree (side 1.23, front 1.27). Back view (no chin
visible; scaled by skirt hem) gives cardigan hem 3.35, close to front.
**Ruling for the sketch: the FRONT view is the proportion authority.**
Side view supplies *shape* (profile curves, hair fall behind the back),
rescaled onto the front HU chart — its raw HU values must not be copied.

## 2. Landmark table (head units from crown, front authority)

| Landmark | HU from crown | Evidence | Note |
|---|---:|---|---|
| Crown (top of hair/skull) | 0.00 | OBSERVED | chart origin |
| Eye line | 0.65 | OBSERVED | below head midpoint — soft anime face |
| Chin | 1.00 | OBSERVED | defines 1 HU |
| Shoulder line (cardigan shoulder top) | 1.25–1.30 | OBSERVED (1.27 front, 1.23 side) | dropped/oversized shoulder, not anatomical joint |
| V-neck bottom point | 1.66 | OBSERVED | first button just below, ~1.75 |
| Front side-lock tip (over chest) | 2.07 front / 2.22 side | OBSERVED | locks end mid-chest |
| Elbow (sleeve bend) | 2.60 | OBSERVED | aligns with waist level, per canon |
| Waist (anatomical) | 2.55–2.70 | INFERRED | hidden under oversized cardigan; elbow line is its proxy |
| Outer front hair-sheet tip | 2.75 | OBSERVED | visible front layer only |
| Hip / crotch line | 3.10–3.25 | INFERRED | hidden; canon: crotch ≈ halfway (3.25 of 6.5) |
| Back hair-sheet longest tip | 3.05–3.30 | OBSERVED (back 3.05, side 3.31 in own scale) | past waist, ends ~1.0–1.3 HU above skirt hem, near cardigan hem |
| Cardigan hem (ribbed) | 3.27 | OBSERVED (back 3.35) | covers hip line; skirt starts below it |
| Wrist / cuff bottom | 3.38 | OBSERVED | cuff covers part of hand; fingertips ≈3.55 INFERRED |
| Skirt hem | 4.03 | OBSERVED | above-knee skirt |
| Knee | 4.60–4.80 (use 4.70) | INFERRED | settei crops at mid-thigh; knee ≈ midpoint hip→ankle |
| Ankle | 6.30–6.35 | INFERRED | not drawn in settei |
| Sole / floor | 6.50 | OBSERVED as label | "1/6.5 head ratio" on sheet |

Widths (front, OBSERVED, in HU): face ≈0.55 wide · hair mass at shoulder
height ≈1.42 · cardigan shoulder span ≈1.26 · skirt hem ≈1.46. The
silhouette is therefore *narrow*: widest lines are hair and skirt hem,
not shoulders — a key anti-blocky fact. Do not widen her to a generic
2-head-wide shoulder template.

Sanity vs canon: a standard 6.5-head chart puts crotch at 3–3.25 HU,
wrists at crotch level, elbows at waist, knees near the leg midpoint,
feet at 6.5. The measured settei (elbow 2.60, cuff 3.38, skirt 4.03)
fits that canon, which licenses the INFERRED knee/ankle rows — but they
remain inference, not observation.

## 3. 1D construction method (lines only, never blocky)

Order matters: gesture first, measurement second, contour last. A chart
drawn before the gesture produces the stiff mannequin the owner rejected.

1. **Gesture line (1 line).** One flowing line crown → spine → supporting
   foot, with a gentle S-curve (head slightly forward/shy, weight even).
   This is the line of action; everything hangs from it.
2. **Centerline + HU chart.** On/near the gesture line, mark 0, 1 (chin),
   2, 3, 4, 5, 6, 6.5. Draw faint horizontal guides only at the landmark
   rows of §2. The chart *checks* the gesture; it does not replace it.
3. **Joint dots, not blocks.** Small dots at shoulder (1.27), elbow
   (2.60), wrist (3.38), hip (~3.2, hidden), knee (4.70), ankle (6.32).
   Connect with single tapered lines. No rectangles, no cylinders, no
   ribcage/pelvis boxes — those are the blocky failure mode.
4. **Shoulder & hip cross-lines.** Short, slightly sloped lines through
   the shoulder dots and (hidden, for leg origin) hip dots; their tilt
   carries balance/shyness. Shoulders slope *down* (oversized cardigan,
   shy posture), never a horizontal bar.
5. **Contour lines.** Outer silhouette as continuous curves (§4/§5 lists),
   hair and cardigan as long unbroken falls, skirt as a soft A-line flare.
6. **Interior lines last, lightest.** Bang gaps, eye/blush marks, V-neck,
   button line, pockets, ribbed hems, plaid grid.
7. **Verify against §2** before darkening: chin 1.00, cardigan hem 3.27,
   skirt hem 4.03, hair back tip ≈3.1, sole 6.50. If a landmark misses
   by >0.15 HU, move the line — do not stretch the head to fit.

Line-weight convention: thickest = outer silhouette & floor contact;
medium = hair-sheet edges, cardigan/skirt hems; thinnest = interior detail
(plaid, ribbing, folds); tapered ends = hair tips and fabric falls.

## 4. Front view — line list

1. Gesture/centerline (faint, erased or kept as construction).
2. Head: oval tapering to a small pointed chin at 1.00; cheeks widest
   ≈0.55 HU; no jaw angles.
3. Hair crown arc over the skull; bangs = straight fringe ending above
   eyes (~0.55 HU) with 2–3 small vertical gaps; two side locks framing
   the face, falling over the chest to 2.07.
4. Eyes on the 0.65 line, large, brown, upper lash thick; small mouth;
   blush = short diagonal hatch/shading patches on both cheeks.
5. Neck: two short near-vertical lines chin → shoulder line (1.27),
   partly hidden by hair.
6. Shoulder slope lines: from neck outward-down to shoulder points
   (span 1.26 HU), continuing into sleeve outer lines.
7. Outer hair sheets: from crown sides, widening to 1.42 HU at shoulder
   height, long straight falls with slight inward curve, tips at 2.75
   (front layer) — drawn *behind* the arms.
8. Cardigan body: two long side lines shoulder → hem (3.27), nearly
   straight with a soft outward bow (oversized, waist not shown);
   V-neck = two diagonal lines meeting at 1.66; center button line
   1.66 → 3.27 with 4 dark buttons; two patch pockets at ~2.6–3.1;
   ribbed hem band at 3.1–3.27.
9. Sleeves: outer line shoulder → elbow (2.60) → cuff (3.38), loose,
   slight balloon at forearm; inner line close to cardigan side;
   ribbed cuff band; small hand hint below cuff, fingers ≈3.55.
10. Skirt: waistband hidden under cardigan hem; side lines flare
    gently outward 3.27 → hem 4.03 (width 1.46 HU); hem line with
    small pleat ticks; plaid = vertical + horizontal thin lines,
    red line sparse.
11. Legs (INFERRED region): thigh lines from under skirt hem converging
    slightly to knees (4.70), calf curve out then in to ankles (6.32),
    feet/floor line at 6.50. Keep legs slender, knees close together
    (shy stance), feet small, toes slightly inward — *proposal*, see §6.

## 5. Side view — line list (shape from settei, heights rescaled to §2)

1. Gesture line with forward head/shy curve; profile centerline.
2. Face profile: forehead → small nose → lips → chin (1.00), one large
   eye, blush patch; bangs fringe with gaps; side lock in front of
   shoulder ending ~2.1–2.2.
3. Back hair sheet: crown arc → one long fall behind the back, slight
   S-curve, longest tip ≈3.1 (past waist, above skirt hem); a few
   strand lines inside, tips tapered/pointed.
4. Shoulder/back line: neck → shoulder point (1.27) → back line
   sloping gently out to cardigan hem (3.27); chest line soft, mostly
   hidden by side lock and V-neck edge.
5. Sleeve: shoulder seam curve, outer line down past elbow (2.60) to
   cuff (3.38), hanging slightly forward; pocket edge visible.
6. Skirt profile: front and back lines flaring to hem (4.03), back
   hem a touch longer; plaid lines wrap as curves, not straight grid.
7. Legs (INFERRED): thigh → knee (4.70) → calf → ankle (6.32) → foot
   line to 6.50, one leg slightly behind the other if stance requires.

Back view note: hair sheet covers the whole back to ≈3.05, no back
detail on cardigan (per settei annotation); skirt and hems as front.

## 6. UNKNOWN — not in the settei, needs owner ruling or accepted proposal

- **Legs below mid-thigh:** the settei crops every full figure just
  below the skirt hem (small thigh stub only). Knee (4.70) and ankle
  (6.32) above are canon inference. Leg thickness, knee shape, calf
  curve: UNKNOWN.
- **Shoes/feet:** not drawn anywhere. Type (loafers? sneakers? socks?
  bare?), height, and toe shape: UNKNOWN. Sole at 6.50 assumes flat
  footwear; a heel would break the 6.5 chart.
- **Socks/stockings:** UNKNOWN (none visible in the thigh stub).
- **Anatomical waist/hip width:** hidden by the oversized cardigan;
  only the cardigan silhouette (1.26 HU shoulders) is observed.
- **Hand detail in full-body view:** cuff covers part of the hand
  (settei HAND panel); fingertip level ≈3.55 is inferred.
- **Side-view true proportions:** side figure conflicts with front
  (§1); front was chosen as authority — owner may rule otherwise.

## 7. Sources

- Settei measurements: this session, from
  `~/workspace/uai/examples/design_sketch/settei_sketch.webp` (front /
  side / back crops, landmark coordinates in §1–§2).
- 6.5-head landmark canon (crotch 3–3.25, wrist at crotch, elbow at
  waist, knee at leg midpoint): https://grasp.study/courses/66c220da-89fe-4b9f-801c-33701aa32dc1/modules/b16ed660-4f0b-403c-9ee8-34a391459653/lessons/9528de87-e5eb-45b5-b474-8885d5547400
- Head-unit chart + gesture/centerline method:
  https://zumola.com/drawing-practice/anime-pose-drawing-practice/ and
  https://zumola.com/drawing-practice/draw-anime-figures/
- Gesture-first, joint-relationship checks:
  https://animatronicsstreet.com/character-proportion-basics-every-artist-should-know/

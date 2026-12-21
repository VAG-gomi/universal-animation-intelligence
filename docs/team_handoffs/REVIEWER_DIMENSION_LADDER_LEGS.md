# REVIEWER — Dimension Ladder legs adjustment (independent, refute-first)

**Verdict in one line:** The owner's complaint is visibly fixed in
the front view of all three stages — complete solid legs from
skirt hem to shoes, no longer dashed/incomplete — and identity
above the skirt is preserved, never blocky. But the legs/shoes
are newly authored design (they were UNKNOWN), the side view
does not show two distinct legs in stages 1 and 3, and stage 3's
shoes sit on the bottom image edge. Solar 5-cell verdict:
**UNKNOWN** (not 5/5) for every stage; likeness **owner-eye
UNJUDGED**. No PASS is claimed or upgraded by this adjustment.

## 0. What was viewed / measured (OBSERVED)

- Permanent left sketch
  `examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`
  SHA-256 recomputed by reviewer:
  `429065ecac6df5941cbc0bd0249fe0620b3be822971c0d90188787b8341fd4bf`
  — **identical to protocol §1 / `ONE_D_SKETCH.md`; permanent
  unchanged.** It was not edited to add legs.
- Sheets viewed full-size plus enlarged leg crops (skirt hem →
  shoes, front + side):
  - `stage1_1d_illustration_legs.webp` (2048×1120,
    sha256 `90066ad4…480399a`)
  - `stage2_2d_sketch_legs.webp` (2048×1120, sha256
    `4cb1a589f666edcce787cfb60b6639dab93311b1ad66477724fcaa656b19c9e7`)
  - `stage3_2d_illustration_legs.webp` (2048×1120, sha256
    `7ee761431df2020a1751d9296d172603ed6cdb6c49972c5a89f32b5a261320bd`)
  - `dimension_ladder_legs_sheet.png` (all three stacked)
- Reviewer pixel counts (threshold: any channel <245 = non-white;
  saturation = channel spread >30):
  - Non-white: stage 1 3.71% → **4.15%**, stage 2 10.90% →
    **11.23%**, stage 3 11.26% → **13.50%** (pre-legs → legs).
  - Saturated: **0.00% / 0.00% / 7.98%** — stage 1 stays pure
    line, stage 2 stays greyscale, stage 3 colour (skin legs,
    black loafers) is confined to stage 3. Stage distinctness
    (line → value → colour) is not broken by the legs.
  - Non-white bbox: x/top unchanged in all three
    (693, ~140)–(1545, …); bottom extends 1008 → **1111 /
    1097 / 1119**. The figure grew downward into the legs
    exactly as ordered; crown/side geometry did not move.
    **Refutation:** stage 3 bottom = 1119 of 1120 — the shoe
    soles touch the bottom image edge with essentially no
    ground margin. Stage 1 (1111) is also tight. Only stage 2
    (1097) keeps a small margin.
  - Above-skirt change vs pre-legs sheets (pixels differing
    >20 in any channel, y<650): 1.16% / 1.67% / 0.77%. The upper
    body was lightly redrawn by the edit, not pixel-carried,
    but geometry/landmarks did not move (bbox proof above).

## 1. Legs completeness — front + side, per stage

| Stage | Front | Side | Complete? |
|---|---|---|---|
| 1 (line) | Two solid legs, skirt hem → thigh → knee (small knee marks) → calf curve → ankle → two loafer-style shoes with strap/sole lines. No dashes, no gaps. | **One** complete profile leg + one shoe; far leg/shoe fully occluded, not distinguishable. | Front ✓; side = one leg only |
| 2 (greyscale) | Two solid legs, same landmarks, soft knee/under-skirt value, two grey loafers. | Near leg complete; far leg visible as rear edge line and **second shoe offset behind** — both feet readable. Most complete side of the three. | Front ✓; side ✓ (both feet) |
| 3 (colour) | Two solid skin legs, knee/calf/ankle shading, two black loafers. | Near leg complete; far leg only a thin skin strip behind it, **one shoe only** (far shoe absent/merged). Soles on bottom edge. | Front ✓; side = one shoe, edge-tight |

So "legs weren't there, lines incomplete" is fixed where it was
most visible (front, all stages; side profile leg, all stages).
The honest bound: a strict "two distinct legs + two shoes in
side view" bar passes only stage 2. In a true profile the far
leg is largely occluded, so stages 1/3 are readable profile
drawings — but they must not be described as showing both side
legs, because they do not.

Leg form itself: thighs taper to knees, calves curve out then
in to narrow ankles, shoes are rounded loafers. Proportions
read consistent with the ~5.9-head scaffold carried from the
permanent sketch; no measurement table was delivered, so no
±u registration claim is made for knee/ankle/ground landmarks.

## 2. Identity preserved / never blocky

- **Identity above skirt: preserved.** Long hair past waist,
  straight bangs with gaps, hime locks, oversized V cardigan,
  exactly 4 front buttons, 2 mirrored patch pockets (+1 side),
  cuff-over-hand, pleated plaid skirt — all present in all
  three legs sheets, same positions as pre-legs (bbox x/top
  identical). Stage 3 keeps beige cardigan, blue-grey plaid
  with thin red lines, brown eyes, blush.
- **Carried drift, not worsened, not fixed:** blush absent
  stages 1–2, pupils empty/grey stages 1–2, stage-3 eyes open
  rather than half-lidded, stage-3 blue shine band still reads
  almost as a headband (prior reviewer W5). The legs edit
  neither caused nor cured these.
- **Never blocky: ✓ all stages.** Legs are soft tapered curves,
  shoes rounded; no boxes, cylinders, slabs, mannequin limbs,
  or 3D-render look anywhere, including the new legs. No
  blocky veto.

## 3. Solar 5-cell verdict — UNKNOWN (not 5/5)

Legs-adjustment cells (threshold 5; partial = no pull; below 5
= UNKNOWN):

| Cell | Pull? | Evidence / refutation |
|---|---|---|
| L-C1 Complete front legs, all stages | **Yes** | §1 front column; solid lines, knees/calves/ankles/shoes, no dashes |
| L-C2 Complete side legs, all stages | **No** | Stage 1 one leg/shoe, stage 3 one shoe + far-leg strip; only stage 2 shows both feet. Partial = no pull |
| L-C3 Identity preserved + permanent unchanged | **Yes** | §2; hash recomputed identical; bbox x/top unmoved |
| L-C4 Never blocky | **Yes** | §2; soft curves throughout, new legs included |
| L-C5 Honest UNKNOWN resolution | **No** | Leg shape, bare legs (no socks/stockings), and loafer shoe design are **newly authored** — they were UNKNOWN in the permanent sketch and no owner ruling/reference on file specifies this leg/shoe design. Owner ordered legs to be there; that does not make this specific design observed identity. Stage-3 sole-on-edge also leaves ground placement unproven |

**3/5 → UNKNOWN.** This adjustment does not upgrade any stage
to a protocol PASS, and the prior formal scores stand
unimproved by legs: stage 1 1/5 UNKNOWN, stage 2 2/5 FAIL kept
(protocol-definition veto), stage 3 2/5 UNKNOWN
(`REVIEWER_DIMENSION_LADDER.md`).

**Protocol conflict, named not blurred:** frozen protocol §3/§6/§7
makes invented legs/shoes a veto (FAIL kept) and requires an
owner ruling + new reference to resolve UNKNOWN, with the
protocol amended *before* re-scoring. The owner's "legs weren't
there" order authorises drawing legs; it is not yet a recorded
ruling adopting this loafer/bare-leg design as hers, nor a
protocol amendment. Under the legs-adjustment framing the
verdict is UNKNOWN; under the unamended frozen protocol applied
literally, stages 1 and 3 would additionally carry the
invented-legs veto. Either way: **not 5/5, not PASS, likeness
UNJUDGED until the owner judges these sheets himself.**

## 4. Wrong-sections ledger (fix only these; keep the rest)

| # | Wrong section | Culprit | Fix only this |
|---|---|---|---|
| L1 | Side far leg/shoe missing stages 1, 3 | Sheet | If owner wants both side feet (as stage 2), add far-leg edge + offset far shoe to stages 1/3 side only |
| L2 | Stage 3 (and near stage 1) soles on bottom edge, no ground margin | Sheet/canvas | Re-export with ground margin / shift figure up; do not redraw identity |
| L3 | Shoe/leg design invented, UNKNOWN not formally resolved | Definition/ruling | Owner rules: adopt bare legs + loafers as design, change them, or return to UNKNOWN; amend protocol §3 before any re-score |
| L4 | Prior W1–W6 (6.5u vs 5.93u, stage-2 definition clash, stage-1 red, missing measurements, face drift, weak cel) | Protocol/measurement/sheet | Unchanged by legs; still owed before any PASS claim |

Kept (do not rebuild): permanent sketch (hash verified),
front legs as drawn, identity/garment/plaid, stage distinctness
by line/value/colour, never-blocky silhouette.

## 5. Bottom line for owner eye

Legs are now there — complete, solid, front and profile, in
line, greyscale, and colour, same girl above the skirt, nothing
blocky, permanent sketch untouched. What remains his to judge:
whether these legs and these loafers are *hers* (they were
invented to fill the UNKNOWN), whether one side leg is enough
in stages 1/3, and the stage-3 shoes touching the bottom edge.
Until he judges, verdict is **UNKNOWN**, one sheet at a time,
his stop final.

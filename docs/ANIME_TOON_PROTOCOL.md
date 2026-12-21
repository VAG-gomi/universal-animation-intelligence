# ANIME TOON PROTOCOL — FROZEN (verifier)

Status: bars frozen before build. No retune/rescore after seeing renders;
failure is kept and diagnosed ledger-style. Metrics alone ≠ PASS:
owner eye likeness is the final bar (`UNJUDGED` until owner rules).

## 0. Ledger scope (only section fixed)

- Reference (owner-approved): `examples/design_sketch/settei_sketch.webp`
  sha256 `b7243fcd…bb3`.
- Failed baseline: `examples/final_model/out/final_model.blend`
  sha256 `0e2d4695…3f3` — realistic/smooth, proportions wrong. FAIL kept.
- Fix ONLY: style / proportions / texture. Keep rig and behaviour:
  `hello`, `walk`, `bow` act; `dance`, `sit` ABSTAIN. No new action,
  no rig/abstain-logic change, no acting claim beyond those three.

## 1. Evidence builder must hand to verifier

Same neutral background, lighting, pose (T/A-pose stated), uncropped,
each ≥1024 px tall: front, side, back, 3/4, head-front close-up.
Plus: new `.blend`, hello/walk/bow clips or 3-frame strips (start/mid/end,
same camera), dance/sit ABSTAIN evidence, changed-files list, and a
measurements table for §2. Verifier reads no builder code; renders +
counts only. Sketch used as a photo-plane/front texture = auto-FAIL
(features must survive side/back/3/4).

## 2. Proportions (front orthographic, measured on render)

| Bar | PASS |
|---|---|
| Head ratio | total height ÷ head height (crown→chin) = 6.5 ± 0.3 |
| Head width | 0.62–0.78 × head height; small pointed chin, no realistic jaw |
| Hair length | back tips at/below cardigan hem (waist+), front side-locks to chest+ |
| Cardigan | oversized: hem at hip, torso width ≥1.25× waist width, sleeves cover part of hand |
| Skirt | visible below cardigan hem, hem above knee |

## 3. Identity features (counted, all must pass)

- Hair: black/blue-black, straight; bangs with ≥3 small gaps/notches
  (front + head close-up); side locks frame face; one flat highlight band.
- Eyes: brown iris, large anime eye (width ≥0.16× face width each),
  half-lidded (upper lid covers 20–45% of iris), thick upper lash line.
- Blush: pink, visible across both cheeks in front and 3/4.
- Face: flat pale skin; nose/mouth minimal marks — no realistic lips,
  nostrils, or modelled nose bridge dominating the close-up.
- Cardigan: beige, V-neck, ≥4 dark centre buttons, exactly 2 patch
  pockets, ribbed hem + cuffs visible front and 3/4.
- Skirt: blue-grey/white plaid with thin red line, lines in both
  directions, pleats visible front and back.
- No headphones/laptop (prop note: not base design).

## 4. Toon style (anti-realistic, measurable)

- Outline: dark contour on silhouette, hair, cardigan, skirt in all
  4 body views.
- Cel shading: ≤3 flat luminance bands per material region (skin, hair,
  cardigan; plaid/blush pattern excluded). Smooth gradient, photoreal
  specular skin/hair strands, or soft realistic shadowing = FAIL.
- Flat colour areas dominate: no pore/strand/knit photoreal texture;
  knit shown only by ribbing lines at hem/cuffs.
- Consistency: hair length, hem, skirt, buttons/pockets agree across
  front/side/back/3/4 (no front-only painted detail).

## 5. Rig regression (unchanged behaviour)

- hello/walk/bow: visible intended displacement start→mid→end, same
  direction as baseline, no mesh tear (visible gap/split) or limb
  collapse in any frame.
- dance/sit: explicit ABSTAIN output, no movement substituted.
- Changed-files list touches style/proportions/texture only; any
  rig/action/abstain change = FAIL regardless of looks.

## 6. Verdict

Per bar: PASS / FAIL / UNJUDGED with the measured number or count.
Overall PASS only if §§2–5 all pass AND owner approves likeness
against the settei. Any auto-FAIL above ⇒ overall FAIL, kept as-is;
next fix traces the wrong section only, from this ledger.

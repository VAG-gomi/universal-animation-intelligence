# REVIEWER — Final Model Attempt: FAIL (not PARTIAL)

Independent reviewer, refute-not-defend. Owner eye **UNJUDGED**;
likeness NOT claimed and NOT granted. Protocol:
`docs/FINAL_MODEL_PROTOCOL.md` (frozen). Canon settei sha256
verified `b7243fcd…` = §2. Evidence inspected visually:
`model_sheet.png`, `final_head.png`, `final_front.png`,
`baseline_head.png`, clip frames `hello_024`/`bow_024`; GLB
parsed independently (struct/JSON); `stroke_log.json` (146
entries) and builder scripts read in full.

## Verdict: FAIL — regression, not progress, on the centre bars

The one-sentence refutation: **the baseline already had bangs
and large brown eyes; the "sculpt" destroyed both.** Compare
`baseline_head.png` (≥5 bang clumps with gaps, big iris, lash)
with `final_head.png` (no bangs at all — bare triangular
forehead, hair parted into a ribbed dome; eyes shrunk to
half-closed slits sitting on a hard-edged pink blush stripe;
flat wide chin; cylinder neck). Whatever the strokes did, the
face moved *away* from the settei. "Head enlarged, eyes
visible" is technically true and substantively misleading:
eyes are visible the way a slit is visible.

## Downgrades (builder claim → reviewer finding)

1. **"Live GUI sculpt strokes" → smoothing pass over the
   inherited reel mesh, not form-making.** `sculpt_gui.py`
   opens `before_sculpt.blend` (the prior FAIL's
   `settei_template` mesh — GLB mesh is still named
   `settei_template`) and strokes over it. §3.3 forbids the
   ring-loft as *final topology*; sculpting on top of it does
   not cure it, it inherits it. No new form was authored:
   97/146 strokes are SMOOTH, median `maxdiff` 0.0035 (≈0.015 H),
   placed on a fixed grid at y=−0.10 regardless of surface.
   The largest moves are GRAB lengthening of locks
   (0.14) and shoulder INFLATE (0.084) — the latter produced
   the open hollow shoulder shells visible in every view.
   Head "enlargement" is a proportional vertex scale in code
   (`v.co.x*=1+0.14w`), logged with a hardcoded `maxdiff:0.02`
   — not a brush stroke, and §8 calls hardcoded control
   values FAIL.
2. **Stroke provenance incomplete (§3.2 FAIL).** Log has no
   timestamps, no target region, no before/after `.blend`
   hashes; no viewport screenshots with reference overlay;
   sculpt code loads **no reference planes** (`ref_front.png`
   exists but is never opened in `sculpt_gui.py`). Planned
   "against settei planes locked in-scene" is not evidenced.
3. **Face bars F2/F4/F5/F7/F8 FAIL by eye.** F2: 0 bang clumps,
   0 gaps (bar ≥5/≥4). F3 passes vacuously — nothing covers
   the eyes because there are no bangs; vacuous pass earns no
   credit when F2 fails. F4/F5: eye height/ratio far outside
   0.055–0.11 H / 1.4–2.6; iris barely distinguishable. F7:
   blush is exactly the forbidden hard stripe. F8: face small
   in a wide flat head. F9: side view is a flat slab, no nose
   protrusion. This is worse than the prior FAIL's face,
   which at least had bangs and eyes.
4. **Hair HA3/HA5 FAIL.** Back hair is a solid ribbed curtain
   slab to the skirt, no strand tips (bar ≥4 tips, fill
   ≤0.85); side depth is a thin slab. Hime locks are thick
   ribbed tubes ending at chest, untapered. Crown is a
   rectangular ribbed cap (HA1 dome taper/fill fail by eye).
5. **Body B1/B5 FAIL.** Cardigan is a cone with detached
   hollow shoulder/sleeve shells (open rims visible front,
   side, back, 3/4); width ≈0.71 m vs H≈0.24 m ≈ 3.0 H
   (bar 1.80–2.20 H). Sleeves swallow the arms; pockets are
   faint outlines at the hem; V-neck is a painted line on a
   cone. Silhouette IoU ≥0.75 vs settei is not credible and
   was not measured. Skirt ≈1.69 H wide (bar ≤1.60).
   Total height ≈1.66 m / H≈0.24 ≈ 7.0 H (bar 6.0–6.9).
6. **Topology §6 FAIL, multiple bars.** 149,400 triangles
   (bar 8k–60k, 2.5× over); 29 primitives; duplicate
   materials (`hair`…`hair.016`, `skin.001`–`.004`,
   `cardigan.001/.002`, `shoe.001` — bar 0 duplicates);
   components unmanifested. NORMALs present (survives).
7. **Weights §7 FAIL — unchanged soup.** Median max weight
   **0.431**, identical to the prior FAIL's 0.43 (bar ≥0.60).
   The wrong section was supposed to be form-making; the
   weight regression the ledger ordered restored was not
   touched.
8. **Clips: semantics present, artefacts disqualifying.**
   `hello_024`: huge skirt fin/tear triangle, hollow sleeve
   shell — §7 "0 fins" FAIL. `bow_024`: torso collapse, head
   buried into chest, cardigan crumpled — fin/tear/collapse
   FAIL; bow pitch unmeasured (prior 15.4° defect not shown
   fixed). Stretch/step/pops unmeasured — unmeasured = FAIL.
9. **Render evidence §5/§8 FAIL.** Workbench renders (not
   Eevee), 360×520 body / 520×520 head (bars ≥1024 px);
   model sheet has no head-unit grid, no INVENTED label;
   no wireframe, weight views, or turntable; no manifest,
   no builder checker output. Builder renders earn zero
   proof credit until reproduced — and at this resolution
   F4/F5/B4 cannot even be measured as specified.

## What survives (kept, do not rebuild to rescue)

- **Abstain untouched: PASS.** GLB animations exactly
  `bow`, `hello`, `walk`, each 2.0 s, 87 channels; 0 dance,
  0 sit. Ledger honoured here.
- Bones 29 (bar 20–40), named hierarchy present.
- Plaid now visible in render with red lines both axes
  (B4 direction correct; fraction unmeasured at 360 px).
- 4 buttons visible in front render; props absent;
  owner-eye UNJUDGED / no likeness claim — honest ceiling
  language, kept.
- Stroke log exists and is machine-readable (incomplete per
  §3.2, but the mechanism is real: `brush_stroke` in GUI
  session, per-stroke maxdiff measured, not fabricated —
  except the hardcoded head-scale entry).

## Culprit (ledger style)

Wrong section: **still form-making** — but now precisely:
smoothing/grabbing an inherited forbidden-topology mesh
cannot create bangs, eyes, strand tips, or closed shoulder
form; it can only melt what was there, and it melted the two
things the baseline had right. Not the wrong section:
executive, packets, abstain, clip list, design. Touching
those earns no credit.

This consumes iteration budget under the frozen protocol
(cap 2). A third attempt, route switch, or bar change needs
owner ruling + new protocol version, this FAIL kept. If a
further iteration is authorised, the honest fix is new form
authored against reference planes (or gated Route B), not
more SMOOTH strokes on `settei_template`; and the baseline
face (bangs + eyes) is the thing to preserve, not melt.

**Final: FAIL. Owner eye UNJUDGED. Not acting, not Step 7,
not likeness, not PARTIAL** — PARTIAL would imply the centre
bars moved forward; the face and hair moved backward.

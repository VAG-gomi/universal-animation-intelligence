# REVIEWER — ANIME TOON (independent, refutation pass)

Protocol: `docs/ANIME_TOON_PROTOCOL.md` (FROZEN). Reference: owner-approved
`examples/design_sketch/settei_sketch.webp` (sha256 `b7243fcd…bb3`).
Evidence read (renders/counts only, no builder code, model not edited):
`examples/anime_toon/out/{front,side,back,threeq,head,model_sheet,
hello_strip,walk_strip,bow_strip}.png`,
`anime_toon_hello_walk_bow.mp4` (320×512, 30 frames, 7.5 s),
`anime_toon.blend` (6,585,552 B, sha256 `1e7dc927…`).

## Overall verdict: FAIL (kept, ledger-style)

Likeness vs settei: **UNKNOWN — owner eye UNJUDGED** (protocol §6: overall
PASS impossible until owner rules, regardless of counts below). The counts
below independently fail §§1–5, so this is not a near-pass awaiting only
the owner: the wrong sections are §2 proportions/chin, §3 plaid/pleats and
hair detail, §4 strand texture/consistency, §5 walk/bow/hello deformation.
Next fix traces those sections only; do not retune the bars.

What genuinely improved over the realistic baseline and must not be
claimed away: flat beige cardigan, dark outline, brown half-lidded eyes,
blush, 4 buttons / 2 pockets, long blue-black hair in all views — the
silhouette *category* is now anime-toon. It is not yet *this girl*.

## §1 Evidence completeness — FAIL

| Bar | Verdict | Count / observation |
|---|---|---|
| front/side/back/3/4/head, ≥1024 px tall, same bg/lighting, uncropped | PASS (body) / FAIL (head) | All five 640×1024; body bbox y 79–952 in all 4 views, uncropped, same pale bg. Head close-up is cropped at both sides and bottom (hair/cardigan run off-frame, bbox x 0–639) |
| Pose (T/A) stated | FAIL | No builder handoff/statement supplied; arms hang at sides in renders, pose unnamed |
| `.blend` + hello/walk/bow clips or 3-frame strips | PASS (present) | `.blend` + combined mp4 + 3 strips present; strip quality judged in §5 |
| dance/sit ABSTAIN evidence | FAIL | None in evidence set (no file, no output text) |
| Changed-files list | FAIL | None supplied → §5 scope bar cannot pass |
| Measurements table for §2 | FAIL | None supplied; measurements below are reviewer's own |
| Sketch as photo-plane/front texture (auto-FAIL) | PASS (not done) | Features exist in side/back/3/4 as geometry/texture; no pasted settei plane |

## §2 Proportions (front, measured on render) — FAIL

Silhouette bbox 406×874 px (x 116–521, y 79–952). Crown y=79; face-skin
centre column runs to y≈244 with jaw taper y 215–240, gap before the
V-triangle at y 254 → chin y≈242.

| Bar | PASS range | Measured | Verdict |
|---|---|---|---|
| Head ratio (total ÷ crown→chin) | 6.5 ± 0.3 (6.2–6.8) | 874 ÷ (242−79=163) = **5.36** | **FAIL** — head too large / body too short for the settei's 6.5; not a borderline miss |
| Head width | 0.62–0.78 × head height | face skin 102 px (x 269–370) ÷ 163 = 0.63 | PASS numeric |
| Small pointed chin, no realistic jaw | — | Broad rounded-square jaw; head close-up chin is a wide flat curve, cheeks vertical | **FAIL** |
| Hair length: back tips ≥ cardigan hem; front side-locks to chest+ | — | Back hair slab ends below hem over skirt; front locks end ~y 320 (chest) | PASS |
| Cardigan oversized: hem at hip | — | Hem ~y 535 over skirt top, boxy torso | PASS |
| Torso width ≥1.25× waist width | ≥1.25 | No waist is modelled/visible to measure against; torso+sleeves merge into one box (beige span ~395 px incl. sleeves) | **UNJUDGED** — cannot be credited |
| Sleeves cover part of hand | — | Cuffs end at wrist; both hands fully exposed rectangles in front/3/4/back | **FAIL** |
| Skirt visible below hem, hem above knee | — | Skirt ~y 520–625, legs below to y 885 | PASS |

## §3 Identity features (all must pass) — FAIL

| Feature | Verdict | Count / observation |
|---|---|---|
| Hair black/blue-black, straight | PASS | Blue-black in all views |
| Bangs ≥3 small gaps/notches (front + head) | **FAIL** | Front bangs are one solid wavy slab; head close-up shows ≤2 pale forehead peaks, no 3 clear gaps as in settei |
| Side locks frame face | PASS | Two long locks, front + 3/4 |
| One flat highlight band | **FAIL** | ≥2 bands: crown band + side bands front; back shows upper **and** lower horizontal bands; head shows banding on bangs and both sides |
| Eyes brown, width ≥0.16× face width | PASS | Iris 20–21 px ÷ face 102 px = 0.20–0.21, brown, front |
| Half-lidded, lid covers 20–45% of iris | PASS | Iris top flat-truncated by lid line, front + head |
| Thick upper lash line | **FAIL** | Head close-up thick black arc floats *above* the eye (brow-like, detached); at the lid itself no thick lash. Front view lash negligible |
| Blush pink, both cheeks, front + 3/4 | PASS | Small pink patches both cheeks, both views (far weaker/smaller than settei's across-cheek blush — likeness question for owner) |
| Face flat pale; nose/mouth minimal | PASS | Pale flat skin, tiny nose tick + small mouth, no lips/nostrils/bridge |
| Cardigan beige, V-neck | PASS (shape) | Beige; V is a pale appliqué triangle, not an opening over skin/shirt as drawn — noted for owner likeness |
| ≥4 dark centre buttons | PASS | Exactly 4, front + 3/4 |
| Exactly 2 patch pockets | PASS | 2, front + 3/4 (but see §4: 3/4 left pocket floats off the torso silhouette) |
| Ribbed hem + cuffs, front + 3/4 | PASS | Rib lines visible both |
| Skirt blue-grey/white plaid, thin red line, both directions | **FAIL** | Pattern reads as tiny dotted check (small white/red specks on blue-grey), not the settei's large plaid with continuous lines; red is dots, not a line |
| Skirt pleats front + back | **FAIL** | 0 pleat folds; flat trapezoid front, side, back, 3/4 |
| No headphones/laptop | PASS | Absent |

## §4 Toon style — FAIL

| Bar | Verdict | Observation |
|---|---|---|
| Dark contour: silhouette/hair/cardigan/skirt, all 4 views | PASS | Thin dark outline present in all 4 |
| Cel shading ≤3 flat bands/region | PASS cardigan/skin, **FAIL hair** | Cardigan ~1 dominant luminance band, skin ~1 + blush; hair histogram has 3 dark bands **plus** highlight bands and per-strand striping |
| No smooth gradient / photoreal specular / soft realistic shadow | PASS | No photoreal shading; blush gradient is the only soft falloff |
| Flat colour dominates; no strand/knit photoreal texture | **FAIL** | Hair is covered in vertical strand lines everywhere — back view is a ribbed slab, head close-up bangs/sides are scratchy strand texture. This is the dominant texture of the model, exactly what the bar excludes (knit correctly limited to hem/cuff ribbing) |
| Consistency across front/side/back/3/4 | **FAIL** | Side: bangs jut forward like a cap brim, face nearly absent, buttons/pocket float detached from torso, sleeve is a flat board, back-hair sheet hangs detached. Back: rectangular hair slab hides whole cardigan back, two black tufts poke onto skirt. 3/4: left pocket outside torso edge. Front-only correctness does not survive rotation |

## §5 Rig regression — FAIL

Strip thirds compared pixel-wise (changed px, thresholded):

| Bar | Verdict | Count / observation |
|---|---|---|
| hello visible displacement, no tear/collapse | **FAIL** (displacement PASS, tear FAIL) | Start→mid 15,574 changed px, arm raises correctly; but mid frame skirt tears/flares into a triangular flap on the raised-arm side — visible mesh split/deformation |
| walk visible displacement start→mid→end | **FAIL** | **0 changed px** between all three strip frames — start/mid/end are identical images. No walk displacement is evidenced by the strip (video presence does not rescue the strip bar) |
| bow visible displacement, no tear/collapse | **FAIL** | Start→mid 23,785 changed px, torso folds — but head/face collapse into an inverted black hair mass at chest, V-triangle and buttons float on folded cardigan; reads as collapse, not a bow with head intact |
| dance/sit explicit ABSTAIN, no substitution | **UNJUDGED** | No ABSTAIN evidence supplied (§1) |
| Changed files touch style/proportions/texture only | **UNJUDGED** | No changed-files list supplied; rig/abstain untouched-ness not evidenced |

## §6 Verdict summary

- §1 Evidence: **FAIL** (missing ABSTAIN, changed-files, measurements, pose statement; head cropped)
- §2 Proportions: **FAIL** (head ratio 5.36 vs 6.2–6.8; chin; sleeves/hand; torso/waist UNJUDGED)
- §3 Identity: **FAIL** (bangs gaps, highlight bands, lash, plaid scale/red line, pleats)
- §4 Toon style: **FAIL** (hair strand texture; cross-view consistency)
- §5 Rig regression: **FAIL** (walk strip identical ×3; hello skirt tear; bow head collapse; dance/sit + scope UNJUDGED)
- Likeness vs settei: **UNKNOWN — owner UNJUDGED**
- **Overall: FAIL**, kept as-is. No auto-FAIL photo-plane trick was used;
  the failure is proportion + detail + deformation, traced above section
  by section for the next fix. Acting claim remains hello/walk/bow only,
  and on this evidence even walk is not yet demonstrated in strip form.

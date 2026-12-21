# REVIEWER — ANIME FULL (independent, refutation pass)

Protocol: `docs/ANIME_FULL_PROTOCOL.md` (FROZEN 2026-12-20). Evidence
read (renders/counts/hashes only, no builder code, model not edited):
`examples/anime_full/out/{front,side,back,threeq,head,model_sheet,
hello_strip,walk_strip,bow_strip}.png`, `frames/*.png`,
`metrics.json`, `solar_result.json`, `abstain.txt`,
`anime_full.blend` (sha256 `e4b7c347…d481`, matches `metrics.json`).

## Overall verdict: FAIL — charge 0/5, direction gate VETO, owner eye UNJUDGED

Likeness vs the settei: **UNKNOWN — owner eye `UNJUDGED`**. No likeness
or acting claim is made or credited. This is not a near-pass awaiting
only the owner: every cell has at least one measured FAIL below, and
the walk strip repeats the exact baseline failure the protocol was
frozen to catch.

### The solar number does not mean 4.15/5

`solar_result.json`: verdict `UNKNOWN` (`budget_end`), `crossed: []`,
final net 4.152221. Refutation: the ledger feeds the **same fractional
readings** (proportions 0.7, hair 0.35, plaid 0.55, deformation 0.65,
crossview 0.5) through 10 identical windows and accumulates them.
Protocol §2 forbids exactly this accounting: a cell charges exactly 1
only if **all** its bars PASS, "partial credit does not exist", and
"identical views do not double-charge". A net built from fractional,
repeated readings is not a cell charge, cannot be rounded to 4/5, and
its own verdict is UNKNOWN. Independent binary charge below: **0/5**.

## §1 Evidence completeness — FAIL / UNKNOWN in part

| Bar | Verdict | Count / observation |
|---|---|---|
| Views front/side/back/3/4/head, ≥1024 px tall, uncropped | FAIL | Body views 640×1024, bbox y 26–965, uncropped. Head close-up cropped both sides + bottom (bbox x 0–639, y 120–1023); strips 960×512 (512 px tall) |
| Pose stated, strip frame numbers stated | UNKNOWN | Neither supplied. Reviewer-derived by pixel match: hello = frames 000/024/048, bow = 000/024/**000**, walk = **000/000/000** |
| Changed-files list, builder measurements table | UNKNOWN | Neither supplied → builder/verifier agreement (§1) cannot be checked; any bar depending on builder landmarks is UNKNOWN, not PASS |
| Hashes | PASS (present) | `.blend` sha256 matches `metrics.json`; render hashes recomputed by reviewer (front `99269656…`, back `560f85cf…`, side `416f13d2…`, threeq `3b990b10…`, head `52707b0d…`, model_sheet `b85409f3…`) |
| dance/sit ABSTAIN | PASS | `abstain.txt`: both explicit ABSTAIN, no substitution |
| Sketch as photo-plane (auto-FAIL) | PASS (not done) | Geometry exists in all views; failure is wrong geometry (C5), not a pasted plane |

## C1 Proportions — charge 0 (FAIL)

Front landmarks (reviewer, pixels): face skin x 274–365 (92 px wide),
y 141–237; sole y 965; hair mass top y 26 (inverted trapezoid, see C2).

| Bar | PASS range | Measured | Verdict |
|---|---|---|---|
| Head ratio | 6.5 ± 0.3 | Skull crown is hidden under bangs + trapezoid hair artifact; crown ≈ y 105 gives (965−105)/(237−105) ≈ 6.5, hair-top landmark y 26 gives 940/211 ≈ 4.5 | **UNKNOWN** — landmark not observable on the render, no builder table to agree with; crediting 6.5 would require assuming the crown the bar exists to measure (rival-drain territory) |
| Head width | 0.62–0.78 × head height | 92 / ~132 ≈ 0.70 (if crown y 105) | PASS only under the same assumed crown |
| Chin | width at 90% head height ≤ 0.35 × max face width | At y ≈ 224 face width ≈ 50 px; 50/92 ≈ **0.54** | **FAIL** — broad rounded jaw, same wrong section as baseline |
| Eyes | width ≥ 0.16 × face width, brown, half-lidded | Brown, flat-truncated top, ~0.20 × face width | PASS |
| Cardigan oversized, sleeves cover part of hand | hem at hip, torso ≥ 1.25 × waist, sleeve over hand | Hem at hip, boxy; **cuffs end at wrist, both hands fully exposed** rectangles; no waist modelled to measure | **FAIL** (sleeves; torso/waist UNKNOWN) |
| Skirt below hem ≥ 0.4 head height, above knee | ≥ ~53 px | Visible skirt y ~555–643 ≈ 88 px, hem above knee | PASS |

## C2 Hair form — charge 0 (FAIL, slab kept + new crown artifact)

- **Not a slab: FAIL.** Back-view bottom hair edge is flat at
  y 641–648 across x 220–420 (span ≈ 7 px vs bar ≥ 0.25 × head
  height ≈ 33 px), with only 2 small tips poking below onto the
  skirt. Bar: ≥ 5 distinct separated tips in **both** front and back.
  Front has 2 long side-locks; back is a rectangular slab — the
  baseline wrong section, unrepaired.
- **Crown artifact: FAIL.** Above the bangs sits a wide inverted
  trapezoid (x 240–399 at y 30) with two background triangles cut
  through it, present in front/back/3/4 and as a spike in side view.
  This is not shaped hair, not bangs gaps, and it destroys the C1
  crown landmark.
- Cheek-level hair width ≈ 234 px (y 180, incl. back slab) vs face
  92 px = **2.54 ×** (bar 1.05–1.35): **FAIL**.
- Highlight: no flat highlight band per side is visible (bar:
  exactly one); hair is one flat dark mass with two darker triangles
  on the back slab: **FAIL**.
- Length PASS (back tips below cardigan hem; front locks to chest+);
  strand texture correctly absent — but flat colour over an unchanged
  slab is the rival drain's shape, minus the paint. C2 = 0 regardless.

## C3 Plaid + garment — charge 0 (FAIL; plaid scale genuinely fixed)

- Plaid scale PASS direction: ~4 white-block repeats across the front
  skirt, 2 over its height, blue-grey/white with continuous thin red
  lines both directions at full-body scale. The small-plaid wrong
  section is repaired; this must not be claimed away.
- **Pleats: FAIL.** Front shows at most a few faint vertical seams
  (< 6 countable fold lines); back pleats are hidden under the hair
  slab (bar ≥ 6 front **and** ≥ 6 back).
- **Back plaid bands: FAIL.** Hair covers the skirt top; only one red
  horizontal line is visible at the back (bar ≥ 2 horizontal bands
  front and back).
- Cardigan PASS: beige, V (pale appliqué triangle), exactly 4 dark
  buttons, exactly 2 patch pockets, ribbed hem + cuffs front/3/4.
  No headphones/laptop.

## C4 Deformation — charge 0 (FAIL, gate VETO)

Reviewer pixel diffs (thresholded) agree with `metrics.json`:

| Bar | Measured | Verdict |
|---|---|---|
| Walk displacement ≥ 2% height, changed ≥ 1% start→mid and mid→end | Strip thirds are **pixel-identical** (all three = `walk_000`); changed fraction **0.0 / 0.0** | **FAIL** — identical-frame failure repeated verbatim; duplicated frames decay the strip to no evidence (§2), and walk displacement ~0 triggers the **direction-gate veto** vs baseline |
| Bow: angle ≥ 25°, head area ≥ 65%, no pinch < 70% | Mid frame: head/face collapsed into a black hair blob at chest, hair tips flipped up as separate blobs, V-triangle/buttons floating on folded cardigan. Dark-pixel area ratio 6669/9398 ≈ 0.71 passes the area number while the head it counts no longer exists as a head | **FAIL** — collapse, not foreshortening; area metric alone would false-pass this |
| Hello: wrist ≥ 5% height, no tear | Changed 11.4% start→mid, arm raises; but raised hand is **cropped at frame top** (bbox y 0) and the skirt's right side flips/tears upward in mid frame | **FAIL** (tear/crop), displacement PASS |
| No mesh gaps/clipping in any frame | Hello skirt flip; bow blob; side-view neck gap (C5) | **FAIL** |
| dance/sit ABSTAIN | Explicit in `abstain.txt` | PASS |

Note, not credited: `frames/walk_006.png` etc. do show leg movement,
but the submitted strip — the §1 evidence — duplicates frame 000
three times. Evidence not in the strip charges nothing; resubmitting
a corrected strip inside this cycle to hunt for charge is barred by
§2. Next cycle's strip must be start/mid/end as stated.

## C5 Cross-view identity + toon — charge 0 (FAIL, rival drain)

- Side view: face essentially absent, visible **neck gap** between
  head and cardigan, buttons and pocket **floating detached** from
  the torso, sleeve a flat board, one pole leg, shoe detached below
  it, crown spike. Identity does not survive rotation.
- 3/4 view: left pocket floats outside the torso silhouette, a
  detached dark hair spike hangs right of the body, face distorted
  to one readable eye.
- Front identity (brown half-lidded eyes, pink blush, pale flat skin,
  minimal nose/mouth) is present front-only in usable form →
  **rival drain applies: C5 = 0** (identity absent/wrong in
  side/3/4). Outline present in all views and cel shading mostly
  flat PASS, but cannot rescue the cell.

## §4 Controls (verifier-side, run before scoring)

- **Sham A (anime_toon baseline):** under this protocol it totals
  < 5 — C1 ratio 5.36, C2 slab + strand texture, C3 small plaid /
  0 pleats, C4 walk strip identical (prior reviewer record). Control
  behaves; protocol is not the wrong section.
- **Sham B / ablation:** front-only evidence cannot charge C2
  (needs front+back tips) or C5 (needs 4 views); removing strips
  makes C4 UNKNOWN. By construction of §3, no cell charges without
  its evidence view. Controls behaved; scoring proceeded.

## §5 Verdict

| Cell | Charge | Rival drain | Gate direction vs baseline |
|---|---|---|---|
| C1 Proportions | 0 | crown landmark unobservable (UNKNOWN ratio) | chin/sleeves unchanged FAIL |
| C2 Hair | 0 | slab kept under flat colour | tips still < 5, slab edge flat; crown artifact new |
| C3 Plaid/garment | 0 | — | plaid scale improved (kept); pleats/back bands still FAIL |
| C4 Deformation | 0 | duplicated walk frames decay strip | **walk ~0 again → VETO**; bow collapse kept; hello tear kept |
| C5 Cross-view | 0 | identity front-only | side/3/4 still wrong |

- **Total charge: 0/5. Gate: VETO. Verdict: FAIL, kept as-is.**
- Solar UNKNOWN / net 4.152221 is an accumulation artifact, not
  4.15 cells; it neither passes nor nearly passes anything.
- Owner eye likeness: **`UNJUDGED`** — overall PASS impossible until
  the owner rules, and metrics do not reach the provisional stage.
- Ledger trace for the next cycle (fix wrong sections only, bars do
  not move): hair form (slab + crown trapezoid + highlight), chin,
  sleeves-over-hand, pleats + back plaid visibility, walk strip
  evidence + bow head integrity + hello skirt tear, side/3/4
  consistency (neck, floating buttons/pockets, detached spike).
  Kept: plaid scale, buttons/pockets, abstain logic, outline/toon
  flatness. Knowledge carries forward; proof score resets.

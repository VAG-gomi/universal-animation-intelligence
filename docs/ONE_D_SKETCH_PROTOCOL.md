# 1D Full-Body Sketch Protocol — FROZEN before drawing (2026-12-20)

Verifier-frozen. Builder may not move bars after seeing output.
Character: Miss Shy Lady. Approved settei:
`examples/design_sketch/settei_sketch.webp`; design doc:
`docs/DESIGN_SKETCH.md`. This protocol authorises the 1D sketch
only — no 2D fill, no volume, no 3D, no model, no acting claim.

## 1. Why (ledger trace — fix the wrong section, never zero)

Kept, do not rebuild: Step-5 executive PASS, purpose/packets,
hello = greeting wave, abstain, approved settei design.
Wrong section only: form-making jumped to blocky 3D before 1D
proportion lines existed. Owner rule: **never a blocky
character; first create the 1D full-body sketch.** Fix that
section only; knowledge carries forward, only the fresh proof
score resets.

## 2. What "1D" means here (definition, not a style word)

1D = **line, proportion, and landmark only.**

- Allowed: centre line, head-unit grid, horizontal landmark
  lines, single contour lines, internal landmark lines (bangs
  edge, eye line, V opening, placket, pocket outlines, cuff and
  hem bands as parallel lines, plaid as a line grid), short
  hatch ticks for blush, labels and measurements. Line colour
  may be used *as line only* (e.g. the thin red plaid lines).
- Forbidden: filled volumes, solid hair/body masses, colour
  fill, cel shading, gradients, rendered form, boxes /
  cylinders / slabs / blocky forms of any kind, 3D mesh or
  turnaround render. A stick figure is also not 1D here: the
  contour lines must carry her actual widths (hair, oversized
  cardigan, skirt) as lines, not a skeleton.
- Line hierarchy, labelled on the sheet: construction
  (light/dashed) < landmark (medium) < contour (dark).
- Measurable purity: filled/shaded area < 2% of the figure
  bounding box (lines excluded; builder states method), and
  zero filled polygons. Any filled volume or blocky form is a
  **veto**: stop, that section FAIL kept, regardless of score.

## 3. Identity anchors (from approved settei; all must read as lines)

Long black hair past waist, straight bangs with small gaps,
hime side locks, brown half-lidded eyes, blush, oversized beige
V cardigan (buttons, patch pockets, sleeves cover part of
hands), blue-grey plaid skirt with thin red lines, ~6.5 heads
soft anime. **Legs/shoes UNKNOWN** (cropped in reference) —
see §5 B9. Headphones/laptop are props, not identity: absent.

## 4. Deliverable the builder must produce

One sheet: **front + side**, same scale, shared ground line and
head-unit grid, every landmark labelled with its value in head
units (u). Plus a measurement table (landmark, pixel
coordinates, value in u, bar, pass/fail) so the verifier
recomputes from coordinates, not from builder prose.
Builder ≠ verifier. No other views required; 3/4 and back are
not authorised by this protocol (they add invention before the
front/side lines are proven).

## 5. Frozen measurable bars

Unit: **u = crown-to-chin height in the front view.**
Heights measured downward from crown (0). All bars must be
measured and reported; an unmeasured bar does not pull its
solar cell (§6).

### B1 — Head ratio / total proportion (scaffold)
- Total scaffold height crown→ground = **6.5u ± 0.15u**
  (6.35–6.65u). Not doll ~5, not fashion ~8.
- Head width 0.70–0.85u; shoulder line at 1.15–1.35u,
  shoulder width 1.35–1.80u; waist landmark 2.25–2.60u;
  hip landmark 2.85–3.20u; knee landmark (dashed, §B9)
  4.55–4.95u; ankle landmark (dashed) 6.00–6.30u.
- The scaffold below the skirt is a proportion placeholder,
  not observed leg length (legs UNKNOWN, B9).

### B2 — Face landmarks (front)
- Bangs lower edge 0.30–0.45u, straight: edge within ±3° of
  horizontal; **≥2 small gaps** (notches) in the bangs edge.
- Eye line 0.55–0.70u; each eye width 0.15–0.23u; gap between
  eyes 0.12–0.22u; half-lidded: upper lid line present with
  lowered lid line above iris centre (both lines drawn).
- Blush as hatch ticks only (no fill): both cheeks below the
  eye line + nose-bridge tick. Small mouth line, soft jaw
  contour to chin at 1.00u (by definition of u).

### B3 — Hair lines (front)
- Hime side locks: two distinct front locks framing the face,
  inner + outer line each, blunt ends between chin (1.00u)
  and chest (≤2.00u), visibly separate from back hair.
- Back-hair outer lines fall **past the waist landmark**;
  hair-end line at 3.00–4.20u, ends separated into ≥3 strand
  points (not one slab edge).
- Hair width at shoulder height 1.55–2.15u. No straight
  vertical hair-side segment longer than 0.80u (anti-slab).

### B4 — Cardigan lines (front)
- Oversized: outer cardigan width at hem 1.90–2.45u (wider
  than shoulder width B1 — torso hidden by the garment line).
- V opening: two diagonal lines meeting at a V point
  1.55–2.05u on the centre line.
- Placket line below V point with **≥3 button circles** on it.
- Two patch-pocket outline rectangles, tops at same height
  ±0.03u, mirrored about centre line ±0.05u.
- Hem band as ≥2 parallel lines at 2.85–3.35u; cuff bands as
  ≥2 parallel lines; sleeve outer line wider than the arm
  line inside it.
- Sleeves cover part of hands: cuff line crosses the hand so
  only partial finger lines emerge beyond the cuff, both sides.

### B5 — Skirt / plaid lines (front)
- Skirt side lines flare outward from waist/hip to hem line;
  width at hem line > width at hip line.
- Plaid as line grid only: ≥3 vertical + ≥2 horizontal lines
  across the skirt, plus thin red lines drawn as thin lines
  and annotated "thin red" (true plaid grid, never diagonal
  stripes).
- Skirt hem **length is UNKNOWN**: hem line dashed and
  labelled UNKNOWN — a scaffold position, not a design claim,
  and never scored as a correct length.

### B6 — Side view (same figure, profile lines)
- Same u within ±2% of front u; chin, shoulder, cardigan hem,
  and hair-end heights match front within ±0.05u.
- Profile lines present: bangs edge, small nose/chin profile,
  back-hair line falling past waist behind the body, cardigan
  front line with V depth, sleeve + cuff-over-hand line,
  skirt front and back lines.
- Side parts not visible in the reference are labelled
  INFERRED on the sheet; nothing in side view upgrades an
  UNKNOWN to observed.

### B7 — Symmetry and consistency (front)
- Left/right heights of eye line, shoulder, pocket tops, cuff
  lines differ ≤0.03u (hair strand ends and bangs gaps exempt).
- Front/side shared landmarks per B6; one scale, one ground
  line, grid labelled in u on both views.

### B8 — 1D purity / anti-blocky (veto bar)
- §2 holds: line only, filled area <2%, zero filled polygons,
  no shading/gradient/solid mass, no box/cylinder/slab forms.
- No straight vertical torso/hair contour segment >0.80u
  (centre line, grid, and placket exempt): contours curve.
- Violation = veto: stop, FAIL kept for the form section,
  no solar count can rescue it.

### B9 — UNKNOWN honesty (legs/shoes)
- Below the dashed skirt hem: legs drawn only as dashed
  proportion placeholder lines with dashed knee/ankle
  landmarks (B1), labelled UNKNOWN. **No shoe design, no leg
  shape claim, no stockings/socks invention.**
- UNKNOWN box on the sheet naming: legs, shoes, skirt hem
  length. Zero invented detail presented as observed.

## 6. Solar miracle — 5 cells, declared before scoring

Five distinct evidence cells, declared here before any output
exists. Each cell pulls only if **all** its bars are measured
and pass; partial = no pull. No cell may reuse another cell's
measurement as its evidence (distinctness rule below). Count
only — no weighted sum, no averaging, no rescue between cells.
**Threshold = 5. At 5: stop, freeze the sheet, verify.
Below 5: verdict UNKNOWN** (not pass, not likeness) — fix only
the wrong section, fresh sheet version, attempts counted,
knowledge carried forward.

- **C1 Proportion scaffold** — B1 only (absolute body landmark
  heights/widths, head ratio). Excludes hair/cardigan/skirt
  endpoints, which belong to C2–C4.
- **C2 Hair/face identity lines** — B2 + B3 (bangs gaps, hime
  locks, half-lidded eyes, blush ticks, hair past waist).
- **C3 Cardigan lines** — B4 (oversized width, V, buttons,
  pockets, cuff-over-hand).
- **C4 Skirt/plaid + UNKNOWN honesty** — B5 + B9 (plaid line
  grid, thin red annotation, dashed unknown hem/legs, no
  invented shoes).
- **C5 Front–side consistency + 1D purity** — B6 + B7 + B8
  (cross-view deltas only, symmetry deltas, line-only purity;
  absolute values already counted in C1–C4 do not re-pull here).

Veto (B8 blocky/filled form) overrides the count: FAIL kept
for that section even if other cells pull. A sheet the owner
has judged is burned for any pass claim; a fix is a new version
needing new judging. No retuning bars to the output.

## 7. Verdict rules and honest bounds

- **5/5 cells + no veto = protocol PASS only**: proportion and
  landmark lines proven. It does **not** prove likeness,
  volume, 2D design, 3D model, rig, or acting.
- **<5 cells = UNKNOWN.** Unmeasured bar = its cell does not
  pull. Builder ≠ verifier; verifier recomputes B1–B9 from the
  measurement table coordinates and the sheet itself.
- **Owner eye is final and currently UNJUDGED.** Likeness stays
  UNKNOWN until Shariya judges the sheet itself; no metric or
  cell count upgrades it. One sheet, one judging sitting, his
  stop is final.
- Next stage (2D fill / volume / model) is **not authorised**
  by 5/5 alone; it needs owner acceptance of this 1D sheet
  first, in his own words.
- Failure → ledger: name the wrong section (proportion / hair-
  face / cardigan / skirt-unknown / consistency-purity), fix
  only it, fresh version, score resets.

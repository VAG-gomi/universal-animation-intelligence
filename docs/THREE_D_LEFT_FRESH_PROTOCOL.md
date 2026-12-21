# Fresh 3D Still Silhouette Protocol — FROZEN before builder output (2026-12-20)

Verifier-frozen. Builder may not move bars, cells, vetoes, or the
source-only checklist after seeing output. This protocol was written
from the two named sources only; no builder 3D output was inspected
to set these bars.

Owner order, in plain words: **the left 1D sketch went to 2D; that
same figure now goes to 3D — fresh, still, silhouette first. Front,
side, and 3/4 stills to the owner's eye first. No motion.**

This authorises one static 3D still figure and three still views of
it. It does not authorise motion, animation, rigging for acting, a
turntable/video, a back-view design, or any likeness claim.

## 1. The only two sources (source hierarchy)

1. **Permanent left 1D sketch — controls proportion and identity.**
   `examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`
   SHA-256 `429065ecac6df5941cbc0bd0249fe0620b3be822971c0d90188787b8341fd4bf`
   (recomputed by verifier 2026-12-20, matches). Owner-eye verified,
   "no more fixes". Read-only: no fix, warp, redraw, or replacement,
   ever. Hash re-checked at verdict; changed hash = veto.
   Annotated landmarks (u = crown-to-chin, front, downward from
   crown): crown 0.00u, eye 0.60u, chin 1.00u, shoulder 1.33u,
   cardigan hem 3.40u, skirt hem 4.13u, ground 5.93u.
   **Use these actual values. The older 6.5u scaffold in earlier
   protocols is a known wrong section and must not be used here.**
   The dashed knee at 5.27u is a placeholder, not leg truth.
2. **Legs-complete 2D stage 3 — controls finished colour and the
   completed legs/shoes form only.**
   `examples/dimension_ladder/out/stage3_2d_illustration_legs.webp`
   SHA-256 `7ee761431df2020a1751d9296d172603ed6cdb6c49972c5a89f32b5a261320bd`
   (recomputed by verifier 2026-12-20). Hash re-checked at verdict.

Conflict rule: above the skirt hem, the permanent sketch wins.
Below the skirt hem, stage 3's completed legs/shoes are the form to
carry into 3D — but they are **newly authored in 2D, not permanent,
not observed identity, owner-eye UNJUDGED**, and must be labelled
exactly that way in the delivery note. Known stage-3 drift is not
source truth and must not be copied as design: the blue hair-shine
band is shine, **not a headband/accessory**; eyes stay brown and
half-lidded per the identity anchors; stage 3's side view showing
one shoe and soles on the image edge are defects, not design — the
3D figure has two legs and two shoes (front and 3/4 must show both;
side may occlude the far leg) and stands on a ground line with
margin below the soles.

**Fresh means fresh.** Geometry built from zero from the two sources
above. Forbidden inputs: any inherited/existing mesh, rig, texture,
blockout, base body, or earlier 3D attempt (including settei-3D /
traditional-3D / avatar work), any generic character base presented
as her, and the deleted right scaffold sketch — never recreated,
approximated, or used as a side, control-as-work, or fallback.
Builder declares every input file and tool used; verifier checks the
list. An undeclared or forbidden input = veto (§5).

## 2. Deliverable — one still figure, three still views

- **One** static figure in the source standing pose: upright, arms
  down at sides, sleeves covering part of the hands, feet together
  on the ground line. Same pose in every view; only the camera moves.
- Exactly three stills of that same figure: **front (0°), side
  profile (90°, same facing direction as the source side view),
  3/4 (45° ± 5°)**. Same scale, same ground line, same declared
  focal length, plain background, full body crown-to-soles in frame
  with margin.
- Same geometry in all three views, proven, not asserted: builder
  supplies the model/scene file hash (one hash for all three views)
  and camera angles; per-view sculpting, warping, or redrawing a
  view to look better = veto. A 3/4 view is a camera position on the
  same figure, never a third drawing.
- Silhouette evidence: each still supplied with its alpha silhouette
  mask derived from that still (not hand-drawn separately), plus a
  measurement table (view, landmark, pixel coordinates, value in u,
  source value, delta, bar, pass/fail) and the silhouette-overlap
  method. Builder ≠ verifier: the verifier recomputes from the
  stills, masks, and table, not from builder prose.
- No motion files of any kind: no animation, rig-acting, turntable,
  video, or pose sequence. Their presence = out of scope, not scored.

## 3. Source-only checklist — everything visible must trace to a source

Every visible feature must be on this list. Anything visible that is
not on this list is a hallucinated detail = veto (§5), however pretty.

**Hair/face (permanent + stage 3):** long black hair past the waist
with separated strand-point ends (≥ 3 points, never one slab edge);
straight bangs with ≥ 2 small gaps; hime side locks framing the face,
separate from back hair, blunt ends between chin and chest; brown
half-lidded eyes; blush; small mouth; soft jaw. Blue-grey is hair
shine only — no headband, clip, ribbon, or any hair accessory.

**Cardigan (permanent + stage 3):** oversized beige V cardigan, wider
than the shoulders, hem at 3.40u ± 0.08u; V opening to skin only (no
invented shirt underneath); exactly **4 buttons** down the placket in
front view; exactly **2 mirrored patch pockets** in front view (1
visible in side); ribbed hem and cuff bands; sleeves covering part
of the hands, only partial fingers showing. No extra buttons,
pockets, zips, logos, or trim.

**Skirt (permanent + stage 3):** blue-grey plaid pleated skirt, hem at
4.13u ± 0.08u, flare wider at hem than at hip, plaid checks with thin
red lines following the pleats (≥ 3 vertical + ≥ 2 horizontal checks
readable in front view). Pleats are soft folds, not a rigid cone.

**Legs/shoes (stage 3 only, authored, UNJUDGED):** two bare legs,
skirt hem → thigh → knee → calf curve → narrow ankle; two black
rounded loafers. No socks, stockings, laces, heels, straps, or shoe
detail beyond the stage-3 loafer. Leg/shoe form must not be described
as permanent or observed.

**Colour (stage 3 only):** black hair, brown eyes, beige cardigan,
blue-grey plaid with thin red lines, skin, black loafers. No new
palette, no colour swapping between garments.

**Absent — adding any of these is hallucination:** headphones, laptop,
jewellery, glasses, bag, props, background scene, extra clothing,
tattoos/markings, fully detailed hands/fingers, a designed back view
(the back is unseen in both sources = UNKNOWN; in 3/4, back hair and
cardigan are only the continuation of the side-profile masses, with
no new back detail invented or claimed).

**Depth rule (anti-hallucination for 3D):** front widths come from
the front source, depths come from the side source, and the 3/4 view
may only show the interpolation of those two. No depth, volume, or
feature may appear in 3/4 that cannot be traced to front or side.

## 4. Measurable bars

Unit u = crown-to-chin height, front view. Landmark heights in every
view within ±0.08u of §1 values (crown 0.00, eye 0.60, chin 1.00,
shoulder 1.33, cardigan hem 3.40, skirt hem 4.13, ground/soles 5.93);
total height 5.93u ± 0.12u. Every bar measured and reported; an
unmeasured bar does not pull its cell. No averaging, no weighted
sum, no rescue between cells.

- **Front silhouette overlap:** mask normalised crown-to-soles against
  the stage-3 front figure silhouette, IoU ≥ 0.85.
- **Side silhouette overlap:** same normalisation against the stage-3
  side figure silhouette, IoU ≥ 0.82 (side source is weaker: far-leg
  occlusion and edge-tight soles are known defects, §1).
- **3/4 consistency:** landmark heights within ±0.08u as above;
  figure width between the side width and the front width; both legs
  and both shoes visible; no feature failing the §3 depth rule.
- **Counts exact:** 4 front buttons, 2 front pockets, ≥ 2 bangs gaps,
  ≥ 3 hair strand-point ends, 2 legs, 2 shoes (front and 3/4).

## 5. Vetoes — FAIL kept regardless of cell count

Any one of these stops the attempt: that attempt is FAIL kept, the
count cannot rescue it, and the owner is shown the failure honestly,
not a rescued version.

- **Blocky:** any visible box, cylinder, slab, cuboid, faceted
  low-poly plane, mannequin/block-figure form, primitive limb/torso/
  hair/shoe, straight slab hair sides, rigid cone skirt, or a flat
  extruded 2D cutout with thickness pretending to be 3D. The
  silhouette must be smooth continuous curves with tapered limbs in
  all three views. Never blocky, no exceptions.
- **Hallucinated detail:** any visible feature, colour, accessory,
  garment, or back-view design not on the §3 checklist, or any 3/4
  feature failing the depth rule.
- **Not fresh:** inherited mesh/rig/texture/blockout/base body,
  earlier 3D work reused, right scaffold recreated or used, or an
  undeclared input.
- **Not one still figure:** different geometry per view, per-view
  sculpt/warp/redraw, pose change between views, or motion/animation
  delivered as part of the claim.
- **Source harmed or mislabelled:** permanent or stage-3 hash
  changed; legs/shoes presented as permanent/observed; likeness
  claimed before the owner's eye.

## 6. Solar miracle — 5 distinct cells, declared before scoring

Five distinct evidence cells. A cell pulls only if **all** its bars
are measured and pass; partial = no pull. No cell may reuse another
cell's measurement as its evidence. Threshold = 5 for this decision:
at 5, stop, freeze the stills, verify. Below 5 = UNKNOWN. Changing
the threshold = new configuration, new proof.

- **C1 Front silhouette registration** — front mask IoU ≥ 0.85 and
  front landmark heights within ±0.08u of §1 (front evidence only).
- **C2 Side silhouette and depth truth** — side mask IoU ≥ 0.82,
  side landmark heights within ±0.08u, profile reads as the source
  profile (bangs/nose/chin, back hair past waist behind the body,
  cardigan front line, skirt flare), depths taken from the side
  source only.
- **C3 3/4 same-model interpolation** — one model/scene hash across
  all three views, declared camera angles (0° / 90° / 45° ± 5°),
  3/4 landmark heights and width-between bar (§4) pass, both legs
  and shoes visible, zero features failing the §3 depth rule.
- **C4 Identity surface, source-only** — §3 checklist verified item
  by item on the stills: hair/bangs/hime/eyes/blush, cardigan counts
  exact (4 buttons, 2 pockets, cuff-over-hand), plaid with thin red
  lines, stage-3 legs/loafers, stage-3 palette, zero extra features.
- **C5 Fresh, anti-blocky, still honesty** — declared inputs are the
  two sources only (no inherited mesh, no right scaffold), no blocky
  or extruded-cutout form in any view, one static pose with no
  motion files, both source hashes unchanged, legs/shoes labelled
  authored/UNJUDGED, no likeness claim made.

## 7. Controls and ablation (sham must fail)

Run at verdict, before any PASS is recorded. If a control pulls 5/5,
the cells are decoration: stop, protocol FAIL kept, fix the wrong
section (§9) — do not pass the stills.

- **Generic-girl sham:** a generic anime figure (different hair/
  cardigan/skirt anchors) must fail C1/C2 overlap and C4.
- **Blocky sham:** a blocky/scaffold version must trigger the §5
  veto, not merely lose a cell. (Control only — never saved as work,
  never the deleted right scaffold recreated.)
- **Extruded-card sham:** the stage-3 sheet extruded as a flat cutout
  must trigger the blocky/not-3D veto and fail C2/C3.
- **Hallucination sham:** adding one accessory (e.g. headband or
  headphones) must trigger the §5 veto via C4's zero-extra rule.
- **Per-view sham:** three separately made views must fail C3's
  one-hash/camera proof.
- **2D-as-3D sham:** submitting the stage-3 sheet itself must fail
  C2/C3/C5 (no side depth, no 3/4, no model).
- **Leave-one-cell-out:** verdicts reported per cell; dropping any
  one cell must change PASS to not-PASS (threshold is exactly 5).

## 8. Verdict rules — owner eye first

- **5/5 cells + no veto + controls behave = protocol PASS for the
  still silhouette only.** It proves the three stills trace to the
  two sources without blockiness or hallucination. It does not prove
  likeness, a finished model, a rig, or acting.
- **Below 5 = UNKNOWN** (not pass, not likeness). **Veto = FAIL
  kept** for that attempt, whatever the count. Both block any next
  step; the distinction is recorded, not blurred.
- **Owner eye is first and final, currently UNJUDGED.** The front,
  side, and 3/4 stills themselves are shown to Shariya before any
  further work — one sitting, small burden, his stop is final.
  Likeness stays UNKNOWN until he judges the stills; no cell count
  upgrades it. A judged set is burned for any pass claim; a fix is a
  new version needing new judging. Attempts counted; bars never
  retuned to output.
- **No motion even on 5/5.** Motion, rigging, back view, or any next
  stage needs owner acceptance of these stills in his own words plus
  its own frozen protocol.

## 9. Ledger trace fix on failure

Failure = trace the wrong section, never start from zero (owner rule
2026-12-20): keep the permanent sketch, stage 3, and every pulling
cell; balance per cell what pulled and what did not; name the exact
wrong section (front registration / side depth / 3/4 interpolation /
identity surface / freshness-blocky-honesty / protocol definition)
and the culprit kind (figure, measurement, checker, definition);
fix only that section, carry all knowledge forward, re-measure all
five cells (a fix must not break a pulling cell); fresh stills, score
resets, knowledge never resets. Weak pulls mean fix the supplier
(figure/evidence), not the geometry — threshold stays 5. A definition
culprit is fixed by protocol amendment before the next attempt,
never silently mid-scoring.

## 10. Bounds

- Still silhouette only: no motion, no acting, no rig claim, no back
  design, no "full avatar model proven" claim from three stills.
- Solar results transfer nothing from the 1D/2D ladder: these 5 cells
  are earned on these stills alone. Ladder scores (including stage-3
  UNKNOWN) are neither upgraded nor used as evidence here.
- The permanent left sketch remains permanent and untouched whatever
  the verdict; the right scaffold remains deleted forever.

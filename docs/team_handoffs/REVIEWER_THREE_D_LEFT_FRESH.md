# REVIEWER — three_d_left_fresh (independent, refute-first)

Date: 2026-12-20. Reviewer ≠ builder. Owner eye UNJUDGED — nothing here
promotes likeness, acting, or a 3D claim.

## Verdict: FAIL kept — VETO (not 3D). Solar 3/5, threshold 5 not reached.

The candidate is a good, non-blocky **2D three-view illustration still**.
It is **not a 3D model, mesh, or 3D render**, and must not be shown to
the owner as "3D". Relabelled honestly as a 2D reference still for the
owner-eye gate, it is usable. As a 3D deliverable: veto.

## Evidence inspected (OBSERVED)

- Source: `examples/dimension_ladder/out/stage3_2d_illustration_legs.webp`
  (2048×1120, sha256 `7ee76143…20bd`) — front + side.
- Permanent left sketch:
  `examples/one_d_sketch/out/one_d_anime_line_sketch_annotated.png`
  (2408×1322, sha256 `429065ec…4bf`) — front + side line, legs dashed
  UNKNOWN in that sheet; legs authority is the legs-complete ladder.
- Candidate: `examples/three_d_left_fresh/out/still_3d_candidate.webp`
  (2320×1088, sha256 `ae882133…0145`) — front + side + three-quarter.
- Comparison: `examples/three_d_left_fresh/out/comparison_source_vs_3d_still.png`
  (2400×1250, sha256 `07745b09…06f`), labelled
  "CANDIDATE: fresh 3D still front/side/three-quarter - OWNER EYE GATE".
- Provenance in `out/`: two `image_gen` JSONs only. **No mesh/scene file
  exists** in `three_d_left_fresh/` (searched .glb/.gltf/.obj/.blend/
  .fbx/.stl/.ply — none). README itself says "PREPARED ONLY. No 3D
  model built yet." The candidate filename/label contradicts that.

## Solar 5 cells

| # | Cell | Charge | Refutation attempt → result |
|---|------|--------|------------------------------|
| 1 | Source identity | **1** | Tried to find a different girl: same long black hair + blue sheen band, blunt bangs, brown half-lidded eyes, oversized beige V-cardigan, blue-grey plaid pleated skirt, black loafers in all three views. Identity survives. Minor: face slightly softer/rounder than source; blush fainter. Not a different character. |
| 2 | Silhouette / proportions | **1** | Front/side silhouettes track source and left sketch: cardigan hem at hip, skirt above knee, long straight legs, hair to ~cardigan hem front / past hem side, cuff-over-hand. No chibi shortening, no slab widening. Three-quarter is consistent with front/side (same hem/skirt/hair lengths). |
| 3 | Anime 3D depth, not blocky/slab | **0 — VETO** | Not blocky: hair is tapered clumps with gaps and strand separation, cardigan has soft folds, skirt pleats flare in side/three-quarter, legs taper. **But depth is painted 2D shading, not 3D form**: flat cel/soft-gradient illustration, no mesh, no turntable, no consistent geometry provable across views, no render provenance. "Not blocky" ≠ "3D". Veto rule (blocky / hallucinated / **not 3D**) fires. |
| 4 | Details, no hallucination | **1** | Checked invented detail: 4 dark buttons, 2 patch pockets, ribbed hem/cuffs, plaid with red thin lines, loafers — all in source. No jewellery, ribbons, socks, logos, extra limbs/hands; hands mostly cuff-hidden as source. Drift only: blue hair-sheen band stronger/more uniform than source; side hair fuller; shoe shine added. No material hallucination. |
| 5 | Still-only owner-eye gate honesty (image still vs mesh) | **0** | As labelled ("still_3d_candidate", "fresh 3D still") it overclaims: an `image_gen` still presented in a 3D slot. Honest only if renamed e.g. `still_2d_three_view_reference` and shown as "2D reference — no mesh yet, owner eye decides if this form is worth building in 3D". Comparison sheet also shrinks both sides into mostly white space with tiny labels — weak evidence presentation; owner should see candidate full-size beside source. |

**Score: 3/5. Gate veto overrides score.**

## What this is / is not

- IS: a faithful, non-blocky 2D three-view reference derived from the
  permanent left design; useful as the still the owner judges before
  any mesh work (README build order step 1, in 2D form).
- IS NOT: a 3D model, sculpt, rig, template, or evidence that 3D form,
  topology, deformation, or acting works. Likeness still UNKNOWN until
  owner eye. No motion claim earned.

## Required fix (ledger: only the wrong section)

1. Rename/relabel candidate + comparison sheet: remove "3D" until a
   real mesh render exists. Keep the image — identity/silhouette cells
   are balanced, do not regenerate from zero.
2. Present to owner full-size: source front/side beside candidate
   front/side/three-quarter, labelled 2D reference, owner-eye gate.
3. Only after owner accepts the still form: build actual mesh
   (tapered hair clumps, not slab — the still now specifies the target)
   and re-review with mesh + multi-angle renders as evidence.
4. Do not let this still enter records as "3D PASS / 3D candidate
   accepted" — that would be the false-confidence failure this veto
   exists to stop.

---

## Round 2 — mesh candidate (independent, refute-first, 2026-12-20)

Protocol: `docs/THREE_D_LEFT_FRESH_PROTOCOL.md` (frozen; §6 cells C1–C5,
§5 vetoes). Candidate: `examples/three_d_left_fresh/out/mesh_sheet.png`
(sha256 `e502b212…d70e9a`), `mesh_front/side/three_quarter.png`,
`left_fresh_mesh.glb` (8,503,224 B, sha256 `0ae6a1c4…f395`, 171 meshes/
nodes, 0 animations, 0 skins — OBSERVED in GLB header), `.blend`,
builder `build_mesh.py`. Sources re-hashed at verdict: permanent left
`429065ec…4bf` ✓ unchanged, stage 3 `7ee76143…20bd` ✓ unchanged.
Owner eye UNJUDGED; no likeness claim.

### Verdict: FAIL kept — VETO (blocky + hallucinated detail). Solar 0/5.

Round 1's "not 3D" defect is fixed: a real same-mesh GLB now exists and
the three views are renders of it. That does not rescue the attempt —
the mesh itself triggers §5 vetoes, and no §6 cell pulls in full
(a cell pulls only if ALL its bars are measured and pass; partial = 0).

### Vetoes fired (any one = FAIL kept regardless of count)

- **Blocky (§5) — FIRES.** Visible primitive construction in all three
  views: straight slab hime/back hair with blunt flat ends, rectangular
  slab bangs, rigid trapezoid cone skirt with no soft pleat folds,
  straight cylinder legs with no thigh→knee→calf→ankle curve, cylinder
  sleeves, boxy slab cardigan torso, and black ellipsoid blob shoes
  visually detached from the ankles (front: two floating ovals; side:
  one flat puddle; 3/4: merged four-lobe blob). Builder code confirms
  the cause: `primitive_uv_sphere` ellipsoids + `primitive_cone`
  capsules + lathe profiles, smooth-shaded but not sculpted form.
  §5 names primitive limb/hair/shoe, slab hair sides, and rigid cone
  skirt explicitly. Smooth shading ≠ non-blocky.
- **Hallucinated detail (§5/§3) — FIRES.** The blue hair-shine is built
  as a raised tube `hair_shine_band` across the crown: front/3/4 it
  reads as a **headband**, side it protrudes as a blue bow-like tab at
  the forehead. §1/§3: shine is not a headband/accessory, no exceptions.
  Also: horizontal two-tone band across both legs (reads as stocking/
  sock line; §3 forbids socks/stockings), oversized oval blush discs
  unlike the source's soft blush.
- **Not fresh / inherited — does NOT fire (refutation attempted, failed).**
  `build_mesh.py` starts from `read_factory_settings(use_empty=True)`,
  imports no mesh/rig/texture/reference image, and constructs every
  object procedurally. No inherited mesh, no right scaffold, no
  undeclared input found in the script. Freshness sub-check passes;
  it is the form built fresh that fails. (The two `image_gen` webps in
  `out/` are the round-1 2D reference, not mesh inputs per the script.)
- **Not one still figure — does NOT fire.** One scene, ortho cameras at
  front (0,-4), side (4,0), 3/4 (2.8,-2.8) = 0°/90°/45°, same pose,
  GLB has 0 animations. Same-mesh claim is proven, not asserted.

### Solar 5 cells (§6, all-bars-or-no-pull)

| Cell | Pull | Refutation → result |
|------|------|---------------------|
| C1 Front silhouette | **0** | No alpha mask, no IoU, no measurement table supplied (§2/§4: unmeasured bar does not pull). Landmarks from builder geometry refute anyway: crown z≈1.70, chin z≈1.36 ⇒ u≈0.34; cardigan hem z 0.90 ⇒ ≈2.35u (bar 3.40±0.08), skirt hem z 0.695 ⇒ ≈2.96u (bar 4.13±0.08), soles ⇒ ≈4.97u (bar 5.93±0.12). Off by ~1u — head far too large / figure far too short in u. Front width 274px, height 869px (reviewer-measured). |
| C2 Side silhouette/depth | **0** | No mask/IoU/table. Profile does not read as source profile: no bangs/nose/chin profile (face hidden behind slab lock), blue bow tab at forehead, back hair one slab mass, skirt rigid cone, single straight cylinder leg, detached puddle shoe. Side width 201px. |
| C3 3/4 same-model | **0** | Sub-evidence passes: one GLB hash, declared-by-code 45° camera, 3/4 width 254px between side 201 and front 274, both legs/shoes visible. Cell still fails: 3/4 landmark heights inherit C1's ~1u error, and the headband/bow + slab hair fail the §3 depth rule. All-bars rule ⇒ no pull. |
| C4 Identity surface | **0** | Counts that pass: 4 buttons, 2 pockets, cuff-over-hand, beige/blue-grey/black palette. Refuting failures: plaid has horizontal stripes only — no readable ≥3 vertical + thin red checks in front; hair ends are blunt slabs, no ≥3 strand-point ends visible front; hime locks run to pocket level (source: blunt ends between chin and chest); eyes round, not half-lidded; loafers are detached blobs, not stage-3 loafers; headband/bow + leg band = extra features. Zero-extra rule fails. |
| C5 Fresh/anti-blocky/honesty | **0** | Fresh ✓, hashes ✓, still-only ✓, no likeness claim ✓. But anti-blocky fails (veto above), and honesty is incomplete: README still says "PREPARED ONLY. No 3D model built yet" beside a built GLB, and no delivery note labels legs/shoes as stage-3-authored/UNJUDGED as §1/§6-C5 require. |

**Score: 0/5, threshold 5 not approached. Veto overrides score.**
Controls (§7) were not supplied/run by builder; not needed to reach
FAIL — the candidate itself is the blocky + hallucination sham made real.
Leave-one-out is moot at 0/5.

### Ledger — wrong section, keep the balanced parts

Keep: fresh-from-zero pipeline, one-mesh three-camera proof, source
hashes intact, button/pocket counts, palette. Wrong sections, in order:
(1) **proportion definition in builder geometry** — figure built ~4.97u
against the frozen 5.93u landmarks; fix coordinates to §1 u-values
before any surface work; (2) **form construction** — primitives/lathes
must become tapered, curved, strand-separated form (hair points, leg
curve, soft pleats, loafer shape attached to ankle), or §5 fires again;
(3) **identity surface** — shine as surface shading not a raised band,
real plaid checks with red lines, half-lidded eyes, hime length;
(4) **evidence** — alpha masks, IoU vs stage-3 silhouettes, landmark
table, delivery note (legs authored/UNJUDGED), README status corrected.
A fix is a new attempt: fresh stills, score resets, bars do not move.
Do not show this sheet to the owner as the still form for judgement
except honestly labelled FAIL-kept; likeness remains UNKNOWN/UNJUDGED,
no motion/rig/next stage authorised.

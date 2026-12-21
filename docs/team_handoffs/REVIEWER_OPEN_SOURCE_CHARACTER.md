# Reviewer — Open-Source Character (Neve #1833) — REFUTATION

Independent reviewer, builder ≠ verifier. Protocol
`OPEN_SOURCE_CHARACTER_PROTOCOL.md` sha256 recomputed:
`59cc50c7e47e823b79aa248e8452b9c2902a4845ba8126bcf4b695a67044039b` ✓ matches.
Report under review: `docs/OPEN_SOURCE_CHARACTER.md` (builder verdict
solar 2/5 → UNKNOWN, FAIL kept, no veto). Recomputed from the hashed
binary with reviewer-written parsing, not builder scripts; renders
inspected (`model_sheet.png`, `face_sheet.png`, `motion_sheet.png`).
Clips not rebuilt.

## Verdict: DOWNGRADE — solar 1/5, not 2/5. UNKNOWN / FAIL kept stands. No veto.

Cell 4's charge is refuted (measurer does not implement the protocol
bars). Cell 3's charge survives with caveats. Cells 1/2/5 = 0 stand,
but Cell 2's stated failure reason (neck rigid 71.4%) is a
definition artifact, not a character defect. Owner eye UNJUDGED,
likeness UNKNOWN, generic character NOT her, not acting — all stand.

## Recomputed from binary (all match builder numbers)

- Zip `Neve-Broadside-1833.zip` 4,602,545 B sha256
  `bf6bb282…edd8a2` ✓; VRM 4,601,884 B sha256
  `e63696d8…7f306` ✓ = `out/metrics.json`. glTF 2.0 binary (VRM 0.x).
- 9,101 tris (prims 5,266 / 3,451 / 384), 5,915 verts, 1 mesh,
  3 materials, 4× 1024² PNG, height 1.7287 m, 0 animations,
  TEXCOORD_0 present on all prims (builder never checked UVs; passes).
- Topology: 5 degenerate (zero-area; 0 repeated-index), 0 isolated,
  2,609 non-manifold edges = 2,608 boundary + 1 over-shared.
- 69 skin joints, 54 humanoid bones. Hierarchy sane (reviewer-traced:
  fingers under hands, legs under Hips, clavicles under Spine2,
  eyes under Head). Fingers 4 joints/hand-digit incl. extra segment;
  count also includes 2 `Hand_Gun` + 3 `*_End` — claim "67" matches
  neither 69 nor 54. Claim mismatch correctly reported.
- Weights: rigid 37.97% overall, 0 unweighted, ≤4 influences ✓.
- Morphs: 17 groups, Neutral has no binds (empty, struck ✓), 16
  measurable, all displacement vectors distinct (hash-checked, no
  duplicates), moved >1 mm: 185–900 verts, max disp 0.010–0.036 m,
  0 body verts >1 mm below y=1.2 (facial, not whole-head) ✓.
  One unbound target (index 12, max 8e-05 m) exists and was not counted ✓.
- Licence: in-zip README CC0 1.0 "use it for anything" + VRM meta
  `licenseName: CC0`, Everyone/Allow, CC0 URL. No contradiction.
  Rights veto does not fire. Attribution as shown is
  Vector Meldrew / Matt Mason, not "Broadside2037" (claim mismatch,
  minor). Download date and source-page capture hash missing
  (protocol §3) — reporting gap, licence itself still verified in-file.

## Downgrade 1 — Cell 4 (clips) 1 → 0: bars not measured

`analyze.py` implements proxies, not the §4 Cell 4 bars:

- Hello: only hand height >1.45 (field mislabelled
  `above_shoulder_1.35`) + x-reversals ≥3. Elbow-bend variation,
  hand-leads, return-without-snap: unmeasured. Stored tracks
  (6 bones) contain no elbow/shoulder angles, so it cannot be
  verified post hoc from `analysis.json`/`build_metrics.json`.
- Walk: only foot correlation, foot range, bob. Phase offset
  0.5±0.1, knee ≥30° swing, arm-vs-leg opposition, loop seam,
  foot-skate: unmeasured (skate admitted). Worse, `root_z` in
  `build_metrics.json` is the authoring formula re-evaluated in
  `clips.py`, not a scene measurement — bob 0.019 m is input echoed
  as output. Motion sheet shows arms hanging with no visible swing.
- Bow: head-forward/drop/hold proxy; torso pitch ≥30° never
  measured (authored spine sum is 52°, but authored ≠ measured),
  head-follows and return-snap unmeasured.
- Clip provenance incomplete: keyframe count/tool declared only
  implicitly via scripts; frame sequences exist but sheets carry
  no timestamps/labels (§3).

The clips visibly move (motion sheet: wave, stride, bow readable,
not blocky), so this is "not proven under frozen bars", not
"clips fail". But a cell charges 1 only if *every* bar passes;
unmeasured bars cannot charge. **Cell 4 = 0.**

## Downgrade 2 — Cell 2 failure reason refuted (cell stays 0)

Builder zone = verts whose *dominant* bone ∈ {Neck, Head}: 1,745
verts, mostly head/hair/face rigid-by-nature. Reviewer recompute:
Neck-dominant alone = 25 verts, rigid 0.0%; any-Neck-weight verts
rigid 0.0%. The neck joint zone is in fact fully blended; 71.4%
measures "heads are rigid", which the protocol's joint-zone bar
was not aimed at, and the zone definition was not pre-declared
before measuring (§4 Cell 2 requires prior declaration; no evidence
of it). So "neck-zone rigid" must not be carried as a character
defect or a reason to reject the asset.

Cell 2 still = 0 on other grounds: zone definitions not
pre-declared, wrong-bone spot-check absent, bend angles asserted
by pose name not measured, neck turn one direction only
(protocol: ≥60° each way), hierarchy not reported verbatim in the
report. Bend edge-stretch p95 ≤1.009 vs bar 2.5 stands as measured;
max outliers (hip 6.98) correctly not hidden.

## Cell 1 = 0 stands; Cell 5 = 0 stands (worse than reported)

- Cell 1: 5 degenerate tris alone zero it under frozen bars;
  non-manifold body-shell separation unproven (single mesh).
  Licence/tris/materials/textures all pass. No rights veto.
- Cell 5: shuffled controls pass all three words (order-blind
  measurer) and fps UNKNOWN/no GPU — each independently zeroes it.
  Additionally unreported: **rest-pose control missing entirely**,
  wrong-word only 3 of 6 pairings, control feasibility not declared
  before scoring, abstain "0 frames" is a hardcoded constant in
  `clips.py`/`build.py`, not a tested request path. Builder's
  smoothness diagnostic (max frame jump) is correctly not charged
  retroactively.

## Cell 3 = 1 survives, with caveats

16 distinct measurable facial morphs ≥15 ✓, eyes/mouth coverage
clear (Blink/Blink_L/R, visemes a/e/i/o/u, Joy/Happy/Sorrow/Angry),
face sheet shows real deformation without tearing. Caveats: brow
coverage rests on Angry/Sorrow presets (semantic equivalents not
declared before scoring as §4 requires), 4 of the 16 are Look*
eye-direction targets, sheet's 4th panel is a wink not bilateral
blink (separate `face_blink.png` exists), return-to-rest exactness
untested (trivial for morph weights). None refutes the charge;
recorded so a future protocol declares equivalents up front.

## Deviation: VRM single vs GLB pack

Declared by builder, so not hidden substitution (no veto 5). But
protocol §2: "Substituting a different asset… = new protocol."
Strictly, all cell scores are therefore provisional under a
protocol written for a GLB candidate; the honest label is
**1/5 provisional, UNKNOWN**, pending a v2 protocol naming the
hashed VRM. This does not rescue any cell — it caps all of them.

## Corrected solar table

| Cell | Builder | Reviewer | Why |
|---|---|---|---|
| 1 Licence+mesh | 0 | 0 | Licence ✓; 5 degenerate, shell unproven |
| 2 Rig+deform | 0 | 0 | Neck reason refuted; pre-declaration/spot-check/bend-angle gaps |
| 3 Face | 1 | 1 | 16 distinct measurable morphs, coverage, renders |
| 4 Clips | 1 | **0** | Protocol bars unmeasured; bob is authored formula |
| 5 Controls+abstain+fps | 0 | 0 | Shuffled passes, fps UNKNOWN, rest control missing |

**Solar 1/5 provisional → UNKNOWN, FAIL kept. No veto** (not blocky
on renders — smooth hoodie/trousers/trainers volumes; no identity
claim; CC0 verified; abstain kept in fact if not in mechanism).
Wrong sections, ledger-traced: clip measurer (proxies vs bars),
control measurer order-blindness, zone/topology definitions vs
shell construction, realtime hardware. Character itself: licence,
mesh, rig, weights, face all recompute clean. Next step unchanged
in kind — owner eye on form/motion; any re-score needs protocol v2
(hashed VRM named, order-sensitive measurer, pre-declared zones,
GPU fps) with fresh scoring. Max-2-iterations already reached
under v1; no tuning-to-pass.

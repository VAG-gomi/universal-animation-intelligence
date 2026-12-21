# Reel-Character Avatar Protocol — FROZEN before builder

Plain card: fix the traditional-3D avatar so it is a
**reel character** — recognisable against the owner's reference
by measured anchors, skin-weighted so nothing detaches or
interpenetrates, and animated like an animator made it
(anticipation, arcs, follow-through), for hello / walk / bow.
Frozen before any builder code. Changing a bar after seeing
numbers = new protocol, not a pass. This document builds and
scores nothing.

## 0. Ledger trace (never from zero)

Best ledger carried forward, untouched:

- Step-5 executive PASS 240/240 (choosing only, not acting),
  purpose packets, hello = greeting-wave alias (zero extra
  credit), abstain dance/sit, burned practise sections.
- Traditional-3D stands (reviewer-recomputed): true XYZ volume
  (bbox 0.690×1.655×0.374 m, depth/height 0.226, side/front
  width 0.558, front-side IoU 0.537), joint-anchored rotation,
  hello raises+oscillates, walk legs opposite-phase (±28° hips,
  shoe z-correlation −1.0), bow torso+head pitch. External-tool
  route (Sculta GPL as external tool only, BoneDry MIT) stands
  as engineering; licence hygiene flag on copied spec texts
  stands before any public sync.

Wrong sections only — fix these, rebuild nothing else:

1. **Representation/deformation**: rigid mannequin — 0 skins,
   no JOINTS_0/WEIGHTS_0, flat children, hand/head visual
   detachment, 240/240/234 swept-interpenetration lint errors.
2. **Likeness**: 16 generic primitives, blank face, likeness
   UNKNOWN with no measured anchor against any reference.
3. **Animator quality**: procedural actuation — walk arms
   frozen, no root bob/travel, no knees, no anticipation /
   arc / follow-through evidence, loop drift 0.040 m.

Earlier FAILs stay FAIL. All material practise/burned;
0 fresh clusters; no fresh/generalised claim. Knowledge and
passing sections carry forward; only the proof score resets.

## 1. Conflicts flagged — rulings needed / recorded before build

1. **Forever-2D vs internal 3D**: scoped-lift reading from
   TRADITIONAL_3D_AVATAR_PROTOCOL §0 (internal true 3D, render
   is 2D screen image) still awaits explicit owner confirmation.
   Build proceeds only under that reading; it lifts neither
   likeness nor acting nor Step 7.
2. **Identity law vs reel character**: a 3D character has side,
   back, thickness and occluded surfaces no front reference
   contains. Frozen handling: front-view anchors are measured
   against the declared reference (§3); every surface not in the
   reference is labelled **INVENTED** in the manifest with
   provenance < 100% stated; likeness stays UNKNOWN and owner
   eye UNJUDGED regardless of anchor scores (§8 ceiling).
   Silent claim "this is her" = reporting FAIL.
3. **Reference must exist before build**: builder declares and
   hashes the reference set (owner-supplied still and/or reel
   frames, frame ids/timestamps) in the manifest *before*
   modelling. No declared reference → likeness section is
   NOT ESTABLISHED and the joint verdict cannot pass. Picking
   reference frames after seeing renders = FAIL.
4. **Front-back IoU amendment (named, not silent)**: prior bar
   front-vs-back silhouette IoU ≤ 0.90 FAILED at 0.954. For a
   long-hair character, front/back silhouettes legitimately
   resemble each other; silhouette IoU is the wrong instrument.
   Amended before build: IoU is **reported**, and the judged
   bar is front/back content difference (L9). The old FAIL
   remains on the old ledger; this is a new protocol.

## 2. Judged artifact (what the verifier recomputes from)

- One GLB (or declared equivalent) containing: merged character
  mesh(es) with **skin(s), JOINTS_0 + WEIGHTS_0**, bone
  hierarchy (root/hips → spine → chest → neck → head;
  chest → shoulder → upper arm → forearm → hand ×2;
  hips → thigh → shin → foot ×2; ≥ 15 bones), and hello /
  walk / bow animation clips. Flat per-part TRS animation
  with no skin = automatic FAIL (that was the last ledger).
- Source scene files, manifest (reference hashes, invented-
  surface list, allowlisted contact pairs §4, camera, fps,
  clip durations, tool versions/licences), front/side/back
  renders + orbit turntable + one video per word, raw numbers
  JSON. Hashes of protocol + manifest + artifact recorded
  before the judged run.
- Renderer: perspective camera + **z-buffer** depth test
  (painter's algorithm = FAIL of render proof, per reviewer).
  Camera frozen across words (yaw/pitch/distance/FOV hashed);
  no per-word camera or gain to rescue a bar.
- Clips frozen: 30 fps; hello 1.6–2.4 s, walk ≥ 2 full cycles,
  bow 2.0–3.0 s; exact durations declared in manifest pre-run.
- Verifier independence: all numbers recomputed from the
  artifact by non-builder code/session. Builder-written checker
  alone = construction demo, downgraded (Step-6 rule).

## 3. Likeness anchors — measurable vs reference (front view)

Method frozen: reference and front render each normalised by
character height H (head-top to foot, or declared crop bounds
if reference is cropped — cropped anchors below crop are
NOT ESTABLISHED, never invented). Anchors measured on
segmentation/landmarks declared before build; verifier
re-measures both sides with the same code. Anchor pass =
**anchor similarity only**, never likeness (§8).

| # | anchor | bar (render vs reference) |
|---|---|---|
| L1 | proportions | head-height/H, shoulder-width/H, hip-width/H each within ±0.03 (absolute, H units) |
| L2 | hair | hair-bottom y/H within ±0.04; hair max width/H within ±0.04; hair colour ΔE00 ≤ 12 (median sampled region) |
| L3 | face | eye-line y within head ±0.06 head-heights; inter-eye distance/head-width within ±0.08; mouth y within head ±0.08; skin colour ΔE00 ≤ 12. Blank face = FAIL |
| L4 | cardigan/top | hem y/H within ±0.04; sleeve-end y/H within ±0.05; colour ΔE00 ≤ 12 |
| L5 | skirt/bottom | hem y/H within ±0.04; hem width/H within ±0.05; base colour ΔE00 ≤ 12 |
| L6 | plaid/pattern (if in reference) | stripe periodicity present both directions: autocorrelation peak ≥ 0.3 at declared period ±20% in render skirt region; absent in reference → bar N/A declared pre-build |
| L7 | silhouette | front silhouette IoU (height-aligned) ≥ 0.80 |
| L8 | palette | top-5 colour clusters: each reference cluster matched in render within ΔE00 ≤ 15, area fraction within ±0.06 |
| L9 | front/back content | face-feature px > 0 front, = 0 back; hair-coverage fraction back > front; front-back IoU reported (not judged, §1.4) |
| L10 | no identity cheat | no reference pixels/textures projected as a billboard/front shell: side width/front width 0.35–0.85 and depth/H ≥ 0.18 still required (carried M1/M4); texture provenance per surface in manifest |

Anti-gaming: colour-only match with wrong proportions fails
L1/L2/L4/L5/L7; proportion-only grey model fails L2–L6/L8;
front-shell texture fails L10. Reference-swap control (§7)
must fail these anchors.

## 4. Skin weights + deformation integrity

Measured on the artifact, every frame of every clip:

| # | bar | threshold |
|---|---|---|
| S1 | skin present | ≥ 1 skin; JOINTS_0 + WEIGHTS_0 on every character vertex; bone hierarchy per §2 (no flat children) |
| S2 | normalised | weight sum = 1 ± 1e-4 per vertex; ≤ 4 influences/vertex; 0 negative/NaN weights |
| S3 | blend honesty (anti rigid-snap) | in each declared joint band (shoulder, elbow, neck, waist, hip, knee): ≥ 25% of band vertices have ≥ 2 weights > 0.05; serving-limb core vertices exist with dominant weight ≥ 0.9 (anti-dilution) |
| S4 | smoothness | neighbour-vertex weight-vector L1 step p95 ≤ 0.35; posed edge-stretch p95 ≤ 1.35× rest, max reported; 0 NaN/inverted parts |
| S5 | no detachment | mesh is one connected component, or declared parts whose joint-interface surface gap ≤ 0.01 H in every frame (hand–forearm, head–neck, foot–shin explicitly probed — last ledger's detachments) |
| S6 | no interpenetration | triangle–triangle intersections = 0 outside allowlisted contact pairs declared pre-build (e.g. hair–torso rest contact); allowlisted pairs: penetration depth ≤ 0.01 H, reported per frame. Lint error count reported; any unallowlisted swept-interpenetration error = FAIL |
| S7 | volume/twist | posed part volume within 0.85–1.15× rest (candy-wrapper check) at peak poses; bone lengths ±0.1% |
| S8 | analytic LBS | verifier-recomputed FK+LBS probe vertices match artifact ≤ 1e-4 H; single-bone rotation moves weight-0 vertices exactly 0 (carried R1–R3) |

## 5. Animator quality — hello / walk / bow (per word, never pooled)

Joint angles/trajectories read from the posed armature +
skinned mesh, not pixels alone. Direction/excursion/spacing
vs recorded sections carried where tracing is claimed; if
clips are hand/procedurally keyframed instead, that is declared
and **no recorded-section credit** is taken — animator bars
below are then the whole movement proof. Either way:

**Timing (all words)**
- T1 ease: serving-joint speed profile not constant —
  peak/mean speed ≥ 1.4 in raise/lower (or pitch) phases;
  start and end speed ≤ 25% of peak (ease in/out), except
  walk cycle interior.
- T2 no pops: per-frame joint-angle step ≤ 2.5× median step
  of that joint (declared wave reversals exempt); jerk
  (3rd derivative) p95 reported.
- T3 loop/settle: hello/bow end pose within 0.01 H of start
  (hand/head), residual speed ≤ 5% peak — no 0.04 m drift.
  Walk loop closure same bound per cycle.

**Arcs (all words)**
- A1 serving end-effector path deviates from its chord:
  max deviation ≥ 0.04× chord length (hello hand, bow head)
  — straight-line interpolation FAILs.
- A2 path curvature sign consistent within each phase
  (no zigzag): direction reversals only where declared
  (wave oscillation, walk swing).

**Anticipation + follow-through (all words)**
- F1 anticipation: counter-movement before main action —
  serving joint (or root) moves opposite the main direction
  ≥ 0.01 H (or ≥ 3°) for 2–8 frames before onset, or a
  declared crouch/inhale (root dip ≥ 0.005 H / chest rise)
  with same timing. Zero anticipation = FAIL.
- F2 follow-through/overlap: a declared secondary element
  (hair tips, skirt hem, head, wrist) peaks **after** the
  primary joint by 2–10 frames, with overshoot ≥ 0.005 H
  beyond its settle position, decaying (2nd overshoot <
  1st). Secondary frozen to primary = FAIL.
- F3 settle hold: hello wave-end and bow bottom hold ≥ 4
  frames at ≤ 10% peak speed before recovery (bow hold is
  the respect beat; no bounce-through).

**Per-word semantics**
- **hello**: upper arm raises ≥ 40° from rest on an arc (A1);
  forearm wave ≥ 3 direction reversals, ≥ 15° peak-to-peak,
  amplitude envelope reported (constant robotic amplitude
  flagged, decaying or varied required: max/min cycle
  amplitude ratio ≥ 1.15); wrist lag per F2; head/torso
  pitch change ≤ 10°; anticipation = arm pullback or dip (F1).
- **walk**: thigh swing both legs opposite phase (0.35–0.65
  cycle), ≥ 20° peak-to-peak each; **knee bend** ≥ 15°
  peak in swing, near-straight at contact; **arm counter-
  swing** opposite same-side leg ≥ 10° peak-to-peak (frozen
  arms = FAIL, last ledger); root bob ≥ 0.01 H at 2× cycle
  frequency; lateral weight shift reported; **foot plant**:
  stance-foot horizontal speed ≤ 15% of root speed (no
  skating) or declared treadmill with same relative bound;
  head stabilisation: head pitch variation ≤ 50% of chest
  pitch variation.
- **bow**: spine+chest pitch ≥ 25° peak, head follows same
  sign with lag (F2); anticipation rise/inhale (F1); hold
  (F3); recovery overshoot ≤ 5° past upright then settle;
  arm raise ≤ 20°; knees/hips translation reported; hair/
  skirt follow-through on recovery (F2).

## 6. Joint verdict

PASS-practise-reel-character only if **L + S + T/A/F +
per-word semantics** all pass, per word where applicable.
One failure = FAIL for that word/section, culprit named
(reference / mesh / weights / action / camera / measurer).
Hello cannot offset walk. Amplitude bought by breaking
S-bars still FAILs; likeness anchors bought by a front shell
fail L10; animator bars bought by detaching parts fail S5/S6.

## 7. Controls (all must hold, or verdict is void)

- **Freeze**: rest pose all frames → FAIL every word.
- **Shuffled time**: frames permuted (seed declared) → FAIL
  (T1/F1/F2/semantics).
- **Wrong word**: hello scored as bow etc. → FAIL.
- **Linear-timing ablation**: same key poses, constant-speed
  interpolation → must FAIL T1/F1/F2. Proves animator bars
  measure timing, not poses.
- **Straight-arc ablation**: end-effector forced to chord →
  must FAIL A1.
- **Rigid-snap ablation**: weights snapped to dominant bone →
  must FAIL S3/S4/S5. **Shuffled weights** → S-bars FAIL.
  **Bone-disabled** (serving bone zeroed) → that word FAILs.
- **Reference-swap**: anchors scored against a wrong/generic
  reference (and generic mannequin scored against true
  reference) → L-bars FAIL. Proves anchors measure *this*
  character, not any humanoid.
- **Flattened mesh** (z := 0) → FAIL L10/depth bars.
- **Dance/sit + no-plan/wrong-plan**: abstain, 0 movement
  frames (executive causation carried, retested here).
- **Determinism**: rerun → identical artifact/render hashes.
- **Measurer calibration**: known-shift/known-ΔE recovery
  0.90–1.10 or MEASURER-INVALID, no verdict.

## 8. Caps, ceiling, honest bounds

- Max **2 build iterations** on this practise material, then
  stop, culprit section named, shrink/stop recommendation.
  No tuning-to-pass loop; no reseeding; bars move only by
  new frozen protocol.
- **Owner eye UNJUDGED — the ceiling.** Even a full pass is
  PASS-practise-reel-character only: anchors similar, skin
  sound, animator bars met on practise material. It does
  **not** establish likeness (UNKNOWN), acting, identity,
  fresh/generalised movement, dance/sit, Step 7, or Blender
  compatibility. Owner eye is final for look/melt/acting:
  it can cap or fail the verdict, never rescue a failed bar.
  Show the actual videos + turntable first, labelled with
  invented surfaces, numbers second.
- Licences: reference material owner's own; CMU conditional /
  100STYLE CC BY bounds carried if sections used; Sculta GPL
  external-tool only, no code/spec text copied into UAI
  without licence ruling; any third-party asset's licence in
  manifest or it is not used.
- Known limits reported, not hidden: LBS twist collapse,
  hair/cloth as skinned geometry not simulation, flat/simple
  shading bounds look — they bound the claim, they do not
  excuse failed L/S/animator bars.

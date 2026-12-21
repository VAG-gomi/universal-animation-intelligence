# Rig Template Protocol — FROZEN before build (practise only)

Plain card: Step 6 direction was right but movement shrank on
screen (wave spacing 0.58×, bow 0.79×) and part boundaries tore
(tear p95 8.86 / 8.30 px, bar 8). Nobody knows yet which stage
lost the movement: keyframing, warp smoothing, or the pixel
measurer. This protocol adds one thing between executive and
construction — a Blender-style rig template (bones, constraints,
keyframes) — and measures every stage boundary on the same
burned practise sections, so the loss gets one named owner.
Bars below are frozen before builder code. Changing a bar after
seeing numbers = new protocol, not a pass.

## 1. Ledger carried forward (never from zero)

- Keep: Step-5 executive PASS (choosing only), owner packets,
  selector direction, warp endpoint, abstain for dance/sit,
  hello = greeting wave alias (zero extra credit).
- Wrong sections to fix, in order: (a) amplitude attenuation,
  (b) tear at part boundaries, (c) material/form bounds.
- Not the wrong section: executive, selector direction. Do not
  rebuild them to rescue amplitude.
- All material practise/burned, 0 fresh clusters; bow
  MATERIAL-INSUFFICIENT for any fresh claim. Seed panel is
  waist-up (no legs visible), seed hand down. Anatomy and
  likeness UNKNOWN. Eye UNJUDGED, final for acting/melt, can
  cap further, never rescue bars. Not acting proof, no Step 7.

## 2. Connection blueprint (where the rig sits)

```text
world state ──► rig template ──► construction (warp) ──► pixels
(seed frame,     ▲   │              (own pixels only)      │
 anchors,        │   └── keyframed bone poses + weights    ▼
 part regions)   │                                    measurer
executive plan ──┘   (packet hash + chunk hash pass through)
(word, packet, selected recorded section, abstain)
```

- World gives: seed frame id/hash, nominal screen anchors,
  part regions, visible bounds. Occlusion UNKNOWN — rig must
  not invent it. Rest pose comes from the seed only.
- Executive gives: word, packet hash, chunk hash, selected
  section, target serving parts, stop/abstain. Rig cannot
  change word, section, packet, or scale.
- Rig gives construction: per-frame bone poses + a smooth
  weight field (which bones move which cells, how much).
  Construction consumes it; it does not re-scale or re-decide.
- Rig invents no motion: every keyframe traces to one recorded
  section frame. No paint/generate/direction-invent/identity
  gate anywhere in the path (grep audit, as Step 6).

## 3. Rig template definition (Blender-style, 2D screen regions)

Bones are screen-region bones, not anatomy claims. Minimum
template, parent → child:

```text
root → torso → head_region
             → shoulder_L/R_region → elbow_L/R_region → wrist_L/R_region
             → lower_L/R_region        (sway/travel only; no leg claim)
```

Each bone: name, parent, head/tail in rest pose, length.
Each pose frame: translation + rotation only (scale fixed 1.0;
non-uniform scale is a melt source and is banned here).
Constraints, declared in the template, solved deterministically:

- **Rigid length**: child head stays at bone length from parent
  (Blender Limit Distance / connected bone behaviour).
- **Limit rotation / location**: per-bone limits in template;
  hitting a limit is reported, never silently clipped motion
  counted as recorded motion.
- **Smooth weights** (vertex-group style): every cell's bone
  weights sum to 1, fall off smoothly across region boundaries.
  Hard part boundaries are the named tear suspect — banned.
- **Keyframes**: serving bones keyframed every frame (T=30),
  linear interpolation between keys. Sparse keys or easing that
  eats peaks must show up in the stage-B bar (§5), not hide.

Template file (bones, limits, weights rule, anchors) is hashed
before the run; hash covers untracked/generated files too.

## 4. Causation separation (the point of this protocol)

Same sections as Step 6, paired comparison, frozen adapter
**48 px per height unit, cap 24 px, no per-chunk scaling** —
unchanged. Measure serving-part motion at four boundaries:

| stage | what is measured | loss it owns |
|---|---|---|
| A | recorded section displacement, in px at frozen scale | — (intended) |
| B | keyframed bone head/tail displacement | adapter + keyframe + constraint loss |
| C | warp-field displacement at serving cells, pre-render | weight smoothing + warp loss |
| D | pixel flow (Farneback) on rendered frames | measurer underestimation |

Ratios B/A, C/B, D/C are reported per word; they multiply to
D/A. Exactly one stage is blamed per failure (ledger rule):

- B/A fails → keyframe/adapter/constraints are the wrong
  section. Stop; do not tune warp or measurer to compensate.
- B/A passes, C/B fails → weights/warp smoothing. Fix weights
  or grid, not keyframes.
- C passes, D fails → check measurer calibration (§5) before
  touching the rig. A biased measurer is not a rig failure.
- Amplitude passes, tear fails → weight smoothness /
  constraint stiffness, traded against C/B in the open.

**Measurer calibration, frozen first**: warp the seed by known
translations (2, 4, 8, 16 px) in each serving region; Farneback
must recover 0.90–1.10 of known displacement. If not, pixel
amplitude verdict is MEASURER-INVALID (not PASS, not rig FAIL)
until the measurer is fixed under its own protocol. Raw D is
always reported; no post-hoc correction factor may be applied
to pass a bar.

## 5. Frozen bars (per word, never pooled, n=1 practise trial)

Step-6 D/S/M bars are kept unchanged — goalposts do not move:

| bar | threshold |
|---|---|
| step-cosine (direction) | ≥ 0.70 |
| excursion ratio D/A | 0.70–1.30 |
| spacing ratio D/A | 0.80–1.25 |
| spacing correlation | ≥ 0.70 |
| freeze fraction | ≤ 0.20 |
| foldover cells | = 0 |
| tear p95 (fg–fg neighbours) | ≤ 8 px |
| background flow median | ≤ 0.5 px |
| area distortion p95 | ≤ 0.25 |
| max displacement | ≤ 24 px (cap) |

New stage bars (causation, all per word):

| bar | threshold |
|---|---|
| B/A excursion and spacing ratio | 0.90–1.10 |
| C/B excursion and spacing ratio | ≥ 0.85 |
| C/A spacing ratio | 0.80–1.25 |
| measurer calibration recovery | 0.90–1.10 (else MEASURER-INVALID) |
| bone length change, any bone/frame | ≤ 2% |
| weight sum per cell | 1 ± 1e-6 |
| constraint limit violations unreported | 0 |
| keyframes on serving bones | 30/30 frames, each traced to a recorded frame |
| tear vs Step 6 paired baseline | wave/bow ≤ 8 px (was 8.86/8.30); walk ≤ 8 px (was 7.53, no regression past bar) |

Joint verdict per word: PASS-practise only if every D/S/M bar
and every stage bar passes. One failure = FAIL for that word,
culprit stage named. Hello shares wave's chunk: reported, zero
extra credit, cannot offset another word.

Controls, same as Step 6, all must hold: wrong-word, shuffled-
time, and freeze arms each FAIL the joint bar for every word
(walk wrong-word cosine caveat stands: joint bar decides, not
cosine alone); dance/sit abstain with 0 movement frames.
Determinism: rerun gives identical hashes and numbers.

## 6. Anti-gaming (stress-tested before freeze)

- **Scale up to fix amplitude** → scale/cap frozen; walk already
  at 1.276 spacing would fail harder. No per-word/per-chunk gain.
- **Pick an easier section** → same section ids/hashes as Step 6
  (wave/hello CMU 141_16 @0, walk 100STYLE Neutral_FW @15,
  bow CMU 113_02 @9); reselection = new protocol.
- **Smooth more to fix tear** → C/B and spacing bars fail.
  **Sharpen weights to fix amplitude** → tear bar fails. The
  trade is measured, not hidden.
- **Correct the measurer by a factor** → banned; calibration
  gate instead, raw numbers always shown.
- **Pool words / double-count hello** → per-word joint bars.
- **Freeze passes melt** → joint D+S+M; melt alone never passes.
- **Invent keyframes** → 30/30 trace to recorded frames + B/A.
- **Claim anatomy/legs/hand-up** → region bones only; waist-up
  and hand-down bounds restated in every report.

## 7. Stop rules and claim bounds

- Max 2 rig iterations on this practise material; then stop and
  report the culprit stage with a shrink/stop recommendation.
  No tuning-to-pass loop on burned sections.
- Any template/bar/section change after seeing numbers starts
  a new labelled iteration; earlier FAILs stay in the ledger.
- PASS here = PASS-practise only: rig connection + amplitude/
  tear causation on burned sections. It does not establish
  acting, likeness, fresh/generalised movement, or Step 7.
  Fresh claim needs fresh material under a new protocol
  (bow supply first), then owner's blind eye.
- Licences as Step 6: CMU conditional (derived video local/
  gitignored, never redistributed), 100STYLE CC BY 4.0,
  avatar panels owner's own.

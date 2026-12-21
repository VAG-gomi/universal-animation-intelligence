# RESEARCHER — Clean-sections practise training design

Role: researcher only. **No training run, no other edits, no acting
claim.** Material: `examples/clean_data/practise_material.npz`,
1,740 non-overlapping W=15 sections (train 935 / val 212 / test 593),
17 joints, root-relative, height-normalised, 15 fps (1 s/section),
`docs/CLEAN_DATA.md`. Evidence labels: OBSERVED = read in workspace;
CONSTRUCTION = proposal for builder/verifier; UNKNOWN = not established.

Standing bounds carried in: freeze = MSE conditional mean over
multimodal futures; WTA helped, did not beat copy; step-3 practise
overshot amount while direction improved (path MAE repeated
2.353–2.591 vs freeze 2.302, spacing 0.943), small practise opposite
FAIL (spacing 0.24, freeze wins); purpose SELECTS and CHECKS, real
chunks SUPPLY direction (`docs/ONE_CONCEPT.md`); step3 unseen-acting
FAIL stands; likeness/anatomy UNKNOWN; owner eye UNJUDGED. More
sections are a hypothesis about the overshoot, not an established cure.

Material shape that constrains everything (OBSERVED, sections.json):
train 935 sections but 873/935 (93%) from two people (ACCAD Female1
618, 100STYLE actor1 255), 96 clips, 88 raw labels, 59 sections label
`unknown` (burned CMU). Sections are pseudo-replication; effective N
is clips/subjects/families, never 935 independent examples. Any design
quoting 935 as independent N is already corrupt.

## 1. Connection map — inside newborn, not beside it (CONSTRUCTION)

Clean practise is one organ-slot in the existing architecture: the
**selector/calibrator** between PURPOSE and chunk execution. It does
not get its own representation, its own purpose notion, or its own
output path.

| Existing component | What clean practise reads | What it writes back |
|---|---|---|
| PURPOSE packet (executive authors, or abstains) | purpose family + serving/forbidden parts + stop/wrongness fields, frozen in plain English before generation | nothing — practise never edits purpose meanings |
| Representation Record (step 1, 7 slots) | semantic slot = purpose family; motion slot = section path `(15,17,3)`; temporal `dt=1/15`; visual/audio slots = `Unknown` abstention | a Record whose motion slot is the selected chunk continuation, provenance = source clip/section hash |
| Coord-frame adapter (new, declared) | mocap frame is NOT `screen_px_480_y_down` and 17 mocap joints are NOT the K=12 avatar screen clusters | `coord_frame="mocap_rootrel_height"`, source skeleton named, avatar `anatomy="UNKNOWN"` unchanged — silent pour-in forbidden (CLEAN_DATA bound) |
| World model S_t (step 2, predictive tier FAIL kept) | start pose + prefix velocity + root velocity + goal/purpose-or-Unknown | selected continuation labelled `PREDICTION_NOT_FACT`, uncertainty from retrieval distance / top-k disagreement; practise does not resurrect the failed predictive claim |
| Motion-graph chunk library | train sections as the chunk library, indexed by purpose family + start state | practise strengthens selection weights over this library; it adds no invented chunks |
| Warp own pixels | nothing in this run | servant only, later transfer exam (§5); never decides |
| Feedback | purpose-progress error per section (end relation reached? serving parts? spacing in band?) | owner labels later; in this run, mechanical error only — never gain alone |
| Owner eye | nothing yet | final judge of any later avatar transfer; UNJUDGED here |

One-sentence law: **purpose selects, recorded sections supply
direction, practise only learns to select and calibrate amount/timing
better with repetition.** If a proposed learner invents joint
trajectories from a label embedding, it is beside the architecture
(and repeats races 40–53: direction cos ≈ 0, freeze or melt).

## 2. Recommended smallest learner (CONSTRUCTION)

### Task definition (freeze before training)

Primary task, one only: given prefix frames 0–3 of a section +
purpose family cue, select ONE train-library chunk and output its
continuation frames 4–14 (displacement from prefix end), scaled by a
learned per-family gain and tempo. Prefix is given, never scored.
This matches small-practise prefix form and removes the step-3
endpoint-label leak by construction.

### Learner: purpose-filtered retrieval + diagonal metric + gain/tempo

1. **Purpose filter (fixed, not learned):** candidates restricted to
   train sections whose coarse purpose family equals the cue family.
   Purpose does the selecting; this is the ONE_CONCEPT connection.
2. **Compatibility ranking (learned diagonal metric):** fixed summary
   features per chunk/prefix — 6 joint groups (torso, head, L-arm,
   R-arm, L-leg, R-leg) × mean velocity xyz (18) + per-group excursion
   amplitude (6) + root velocity (3) + spacing (1) + return ratio (1)
   = 29 features, computed identically for prefix-query (extrapolated)
   and candidate chunk. Score = −Σ wᵢ(qᵢ−cᵢ)². Top-1 chunk wins
   (winner-takes-all: one mode, never average top-k continuations —
   averaging reintroduces the MSE conditional-mean freeze).
3. **Calibration (learned):** per-family gain g_f clipped [0, 1.3]
   and tempo τ_f clipped [0.8, 1.25] applied to the selected
   continuation. Clipping is the anti-overshoot/anti-melt guard;
   gain is calibration, not direction invention.

**Parameter count: 29 metric weights + 10 families × 2 calibration
= 49 trainable parameters << 935 train sections (~5%).** Contrast
step-3 practise 12,960 params vs 16 sections. Honest capacity note:
the chunk library itself is non-parametric memory (935 sections
stored); small parameter count must never be quoted as small
capacity. The claim available is *selection/calibration improves with
practise*, not *direction generalises from 49 numbers*.

Training signal for w (online, order-sensitive — required for §3):
per rehearsal section, candidates = same-family train chunks
excluding the section's own clip (leave-own-clip-out, kills
self-match); teacher-positive = candidate with lowest true
continuation error (future used as teacher only, never as cue);
pairwise hinge update ranks teacher-positive above sampled negatives.
Gain/tempo by online SGD on Huber continuation error, small fixed LR,
declared schedule. All in numpy; no new runtime.

### Coarse purpose families (mapping frozen before training)

Raw 88 train labels are unusable as cue (many <10 sections, naming
differs train/test, e.g. `A12_CrawlBackwards` vs `A12_CrawlBackward`).
Freeze a published mapping to ~10 families before any training:
idle/stand/sway/look/wait; walk-forward; walk-backward/side-step;
turn/change-direction; run; crouch/lie/crawl; jump/hop/skip/leap;
gesture/upper-body/conversation; object/box; transition
(stand↔walk etc.). Two-field cue: action family + style modifier
(neutral/arms-folded/march/…); style is never merged into action.
`unknown` sections: excluded from cued training; usable only in a
declared prefix-only arm. Mapping rules are string-normalisation +
family table, written from train labels and dataset documentation —
never adjusted after seeing test behaviour.

### Mandatory baselines beside every number

Freeze (prefix-end held); prefix-velocity extrapolation with per-group
gain (6 params, continuation baseline); **mean-label** (average
continuation within family — if the learner does not beat this on
direction, the label alone is doing the work; step-3 reviewer bound);
**uniform-metric retrieval** (wᵢ=1, no practise — practise must beat
this to claim repetition added anything); shuffled-label (same filter
sizes, wrong family); shuffled-time; oracle retrieval (ceiling).
Joint bars per exam, never MAE alone (freeze trap) and never spacing
alone (melt trap): beat freeze path error AND spacing ratio in
[0.5, 1.5] AND direction cos above shuffled by a predeclared margin
AND beat mean-label + uniform retrieval. Abstention (no candidate
within declared distance threshold, or Unknown purpose) is reported
as abstention, never scored as success.

### Inner dev split (required; val cannot do this job)

Val 212 = Elated/Waving style sections + unknown-label CMU; it cannot
checkpoint dose or gain for ACCAD families. Before training, carve a
dev set from train **by clip** (~15–20% of clips, stratified by
family), practise-train on the remainder (~750–800 sections, params
still << sections), select dose/checkpoint on dev, then score test
once with the frozen configuration. No retrain-on-dev after dose
selection in the same claim. Test exams reported separately, never
pooled: E1 unseen subject (ACCAD Male1, 379), E2 unseen style
(100STYLE Proud/Depressed/Old, 180), E3 CMU fresh unknown-label (34,
prefix-only arm only — no purpose cue exists).

## 3. Repeated dose: spaced/interleaved, as a tested factor

Prior evidence (OBSERVED): step-3 dose traded amount for path
accuracy (error grew with dose, direction/spacing improved);
small-practise massed arm was worst (MAE 2.3472 vs repeated 2.2747);
step-3 full-batch GD made order irrelevant (reviewer) — so dose
schedule is only testable with **online sequential updates**, one
section at a time. A full-batch implementation makes spaced-vs-massed
decoration; verifier should reject it on that ground alone.

Design (CONSTRUCTION), matched total exposures and updates per arm:

- **A single-pass:** each section once (dose 1).
- **B massed:** each section repeated R times consecutively.
- **C spaced-interleaved:** R rounds; within a round, sections
  shuffled with no same clip/family adjacent; expanding gap between
  repeats of the same section across rounds.
- **D spaced + retrieval-first:** as C, but each rehearsal first
  selects/predicts from prefix+purpose, *then* reveals the true
  continuation for the update (testing-effect structure; also exactly
  the newborn watch→practise loop).

R ladder predeclared (e.g. checkpoints at rounds 1/2/4/8 on dev);
the dose–response curve is the result, not a licence to pick the
best round on test. Hypothesis, labelled as such: spaced/interleaved
(C/D) retains direction/spacing gains at lower path-error cost than
massed (B), because interleaving forces purpose discrimination
between families instead of within-section memorisation — motor-
learning spacing/contextual-interference results motivate this, but
it is NOT established on this substrate; arms B vs C decide it.

Dose hygiene: repetition creates no new data — weight sections by
inverse clip length (sample clip, then section) so 60-section clips
(ArmsFolded/March/Neutral) cannot dominate 3-section actions; cap R;
early-stop rule frozen from dev curve shape before test; retention
probe: after interleaved training, re-score early families on dev to
measure interference/forgetting (step-3 retention signal, now with
enough families to mean something). Curriculum easy→hard was neutral
in step 3; do not add it as a factor in this run — one variable
(schedule) at a time.

## 4. Label use without leak

- Label = purpose cue the owner/executive would actually supply at
  use time (word → family). Legitimate only in that form, declared.
- **Never** computed-from-future descriptors as cue (endpoint sector,
  excursion, spacing, return ratio of the true continuation): scoring
  diagnostics only. This was the step-3 leak; mean-label beat full
  practise on direction there.
- Prefix frames 0–3 only; normalisation statistics, metric feature
  scaling, gain/tempo, thresholds fitted on practise-train (+dev for
  checkpoint selection) only. Retrieval library = train sections only.
- **Unseen-label honesty:** test styles Proud/Depressed/Old and val
  Waving/Elated have no train examples. A learned embedding for them
  cannot exist; the cued arm must abstain on style or fall back to
  action-family+prefix. E2 therefore tests prefix/action continuation
  under unseen style — it cannot test "she knows what proud means",
  and must not be reported as if it does. Same for any family absent
  from train.
- Clip containment: same clip never on both sides of any split;
  leave-own-clip-out inside training retrieval; mirrored augmentation
  (if ever) stays inside the source clip's split and flips L/R style
  names — mirroring across a style split is leakage.
- Shuffled-label control preserves family sizes; if shuffled ≈ true,
  purpose cue is decoration and the run FAILs that bar regardless of
  path error (the races 42–43 lesson).

## 5. Mocap → 2D avatar transfer bound

Clean practise can establish at most: purpose-conditioned selection +
amount/timing calibration **in skeleton space**. It establishes
nothing about the avatar, because every link in the chain is
unproven (UNKNOWN): 17 known mocap joints vs K=12 unsupervised screen
clusters with anatomy UNKNOWN — no joint→cluster correspondence
exists; 3D→2D projection loses depth and facing (declared camera
required, forever-2D is the avatar screen law, mocap truth stays 3D);
root-relative sections remove locomotion translation (root path is a
separate array — ignore it and walk becomes marching in place);
height normalisation ≠ anime proportions (head size, skirt, hair
secondary motion absent from mocap); warp of her pixels by skeleton
displacements can melt at large excursion; ground contact/foot skate
unchecked; 1 s sections may not contain a full purpose arc
(bow/hello excursion-and-return can exceed W=15).

Transfer is its own later exam: declared camera projection to 2D,
joint→part correspondence only via owner-confirmed mapping or TRACE
clusters with Unknown abstention, warp, blind owner-eye judgement
(true vs shuffled purpose). Until then: no likeness, no acting, no
"she learned to move" claim from skeleton numbers.

## 6. Risks / failure modes to pre-register against

1. **Pseudo-replication:** 93% of train from 2 people; per-exam,
   per-family reporting only; pooled headline = automatic downgrade.
2. **Axis/facing conventions:** `prepare.py` does no axis or facing
   canonicalisation across BVH sources (OBSERVED). Builder must audit
   per-dataset axes (e.g. head−hips dominant axis = up) and freeze a
   per-dataset adapter rotation from manifest/train evidence before
   training — silent axis mismatch would poison the metric while
   looking like a learning result.
3. **Section label ≠ section purpose:** label is clip-level; W=15
   sections can straddle action transitions. Transition family and
   abstention exist for this; do not relabel sections by inspecting
   test continuations.
4. **Subject confound:** E1 is Female1→Male1 (subject + sex + take
   confounded, one subject each side); E2 is one actor's styles.
   Both are thin exams; say so beside every number.
5. **Overshoot returns:** gain/tempo clips + dev dose curve + joint
   bars are the guards; spacing in band with path error worse than
   freeze is the step-3 FAIL shape, not a pass.
6. **Retrieval memorisation masquerading as practise:** uniform-
   retrieval and mean-label baselines (§2) are the refutation arms;
   without beating them, repetition taught nothing measurable.
7. **Burned/unknown CMU in train** (59 unknown sections): prefix-only
   or excluded, never cued, never in dev/test claims.
8. **Licence/attribution travel:** CC BY credits + CMU no-resale
   (CLEAN_DATA.md); derived material gitignored, never redistributed.
9. **Dose fishing:** checkpoint/round selection on dev only, test
   scored once; a second test look burns the exam.

## Claim ceiling

This handoff establishes only a design: a 49-parameter
purpose-filtered retrieval/calibration learner inside the newborn
architecture, a spaced-vs-massed dose experiment that is actually
testable (online updates, matched exposures), leak-free label use,
and the mocap→avatar bound. It does not establish that practise on
clean sections unfreezes without overshoot, that spacing beats
massing here, that selection transfers to her pixels, or any
acting/likeness/anatomy claim. Next: verifier bars + builder
protocol frozen before any training; owner eye not spent on
skeleton-space internals.

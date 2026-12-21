# VERIFIER — UAI direction-aware selector (pre-registered, before build/scoring)

Status: **FROZEN AT WRITING.** Verifier role only; no selector built,
trained, downloaded, prepared, or scored by this document. Governs the
next Step-4 selector attempt after `docs/PURPOSE_SELECTOR_FIX.md` FAIL
(wave EXACT; walk pick `C14_RunTurnRight90` WRONG; crouch pick
`D6_CartWheel` WRONG; bow/raise/jump/hello/dance/sit abstained; fresh
crouch was state, not direction — opposite `D13_CrouchToReady` also
passed). That FAIL stands until a run under these bars replaces it.
Builder protocol: `docs/DIRECTION_SELECTOR_PROTOCOL.md`. Builder must
hash both files + owner-confirmation record + packets + selector code/
feature list + grader code/predicates + semantic table (§5) +
abstention derivation (§4) + reserve list (§7) + control maps/seeds
(§8) **before** extracting/downloading any reserve material and before
seeing any direction-selector output. Any post-output change to bars,
words, packets, thresholds, library, reserve, or window rule burns the
reserve named in §7; a new attempt needs new bars and fresh material.

## 0. Short plain card (owner-readable)

> Last chooser knew shapes, not directions: it picked running for
> "walk", a cartwheel for "crouch", and a crouched shape counted even
> when the body was rising out of it. This time the chooser must use
> direction: walking has no moment with both feet off the ground and
> is slower than running; crouching-down means the body is going down
> and knees are bending more, not less; bowing means the torso is
> pitching forward, returning means it is coming back up. The hidden
> real label still grades every pick, wrong-direction and wrong-word
> controls get the same budget, and hello/dance/sit still get
> "I don't know". Not acting, not her likeness.

## 1. Owner packets (confirmed) and scope

Owner-confirmed meanings (2026-12-19, "Packets correct"): **bow** torso
bends forward, head down, then return upright; **wave** one hand up,
moves side–side; **walk** legs alternate, body travels; **crouch**
knees bend, body low; **raise hand** above shoulder; **jump** feet
leave ground, land; **hello/dance/sit** unknown, abstain. The owner
confirmed meanings, not numeric thresholds; the record must say so, and
the confirmation must be hash-bound to the packet bytes scored
(hardcoded `owner_confirmed` flag = kill K4).

Trials (7): bow-arrive (down), bow-return (up), wave-while-walking,
walk-gait, crouch-down, raise-right-arm, jump. Declared mismatches
travel in every claim: wave = while-walking (not standing/hello wave),
walk = gait + travel only if root channel present (§2), raise = right
arm, crouch = the **down** transition (a held crouch is state, not
crouch-down; crouch-up is a diagnostic opposite control, §8, not an
owner word). Track H (hand-authored dictionary) unless Track L is
declared with held-out paraphrases; dictionary lookup earns zero
language evidence. Library: practise2 train, CMU excluded (1,478
sections in the prior run; exact count re-printed after §2
re-preparation). F1/F2/F3, val, Male2, and §7 reserve are excluded
from the library.

## 2. Root channel — deciding precondition (OBSERVED defect)

OBSERVED 2026-12-19: `examples/clean_practise2/prepared_sections.npz`
joint 0 (root) is identically zero in every section (root-relative
preparation). Root-height slope and travel speed therefore **cannot**
be computed from that array; substituting head-height slope and calling
it "root", or ankle excursion and calling it "speed", is a kill (K15).

Frozen requirement: library, dev, and fresh material are re-prepared
from raw BVH retaining the root trajectory (x/y/z, height-normalised,
ground-referenced, 15 fps, W=15) alongside the root-relative joints,
with identical clip list and section boundaries as the prior library.
Identity proof printed: per-section clip/start match to the prior
manifest and root-relative joints unchanged within declared tolerance.
Ground reference method frozen in the protocol before scoring (raw
floor if documented for the source, else a declared per-clip
percentile of the lower ankle; whole-clip normalisation/ground
estimation is non-causal and declared). A clip whose root channel
cannot be recovered is excluded **pre-scoring**, logged, denominator
shrinks visibly. If root recovery fails for the library as a whole,
walk/run speed and crouch root-slope bars are NOT ESTABLISHED and the
run cannot claim direction-aware selection — it must stop and report,
not fall back to state features.

## 3. Direction-aware selector features ≠ grader measures

### 3.1 Selector (dynamics only — derivatives, timing, rates)

The selector may compute **only** the frozen dynamics list in the
protocol, which must include, per word:

- **Walk vs run (hard-negative discrimination):** root horizontal
  speed (height/s); flight fraction (fraction of frames both ankles
  above ground+ε); double-support fraction; cadence (steps/s from
  ankle sagittal-phase crossings; W=15 @15 fps resolution limit
  declared — cadence never decides alone). Walk gate is conjunctive
  and a-priori (CONSTRUCTION, not tuned on picks): flight fraction
  ≤1/14 frames **and** speed ≤1.25 height/s **and** cadence
  ≤2.4 steps/s. Rationale: walking by definition has no flight phase;
  running does. A run-family section must gate-fail walk however
  alternating its legs are.
- **Crouch-down vs crouch-up:** root-height slope (regression, height/s)
  **and** mean knee-flexion-angle slope (deg/s; flexion from
  hip–knee–ankle vectors). Crouch-down gate: root slope < −0.05
  height/s **and** knee-flexion slope > +10 deg/s. Crouch-up is the
  exact sign reversal. Low body alone (state) never passes.
- **Bow-arrive vs bow-return:** torso-pitch slope (deg/s; pitch =
  angle of pelvis→chest vector from vertical, forward sign from the
  hip-axis facing estimate frozen in the protocol). Bow-arrive gate:
  pitch slope > +8 deg/s; bow-return gate: pitch slope < −8 deg/s.
  Head-low state alone never passes either.
- **Wave / raise / jump:** wrist lateral-oscillation crossings and
  wrist-vs-shoulder height **rate** (wave); right-wrist height rate +
  level-rate sign (raise); both-ankle height rate + flight onset
  (jump) — exact formulas frozen in the protocol.

Selector is banned from end-state **levels** used by the grader
(head/root/knee/pitch/wrist level means, first-vs-last-third level
contrasts) and from every grader feature name, threshold, margin, and
pass flag. No sentinel scores: the score is finite for every section;
gates are separate booleans (prior run's −9 sentinel made τ_wave
vacuous — banned, K16).

### 3.2 Grader (independent measurer — labels + levels only)

Separate code; selector does not import grader, grader does not import
selector (prior run imported the measurer into the selector module —
banned). Grader deciding measures, in order:

1. **Hidden exact label** (§5), revealed only after selections are
   hashed, never selector input. This is the primary, truly
   independent measure.
2. **Level-contrast end-state check:** first-third vs last-third
   median **levels** (root height level, knee-flexion level, torso
   pitch level, wrist-vs-shoulder level) with a-priori minimum deltas
   frozen in the protocol (e.g. crouch-down root level drop ≥0.04
   height and knee-flexion level increase ≥10°; bow-arrive pitch
   level increase ≥8°, bow-return decrease ≥8°). Grader is banned
   from slopes, derivatives, flight/contact timing, cadence, and
   speed — every selector quantity.
3. Serving/forbidden packet fields actually read: forbidden-part mean
   motion ≤ serving-part mean motion; stop/return predicate per
   packet. Unread packet fields = kill K9 (Step-4 shape).

### 3.3 Honesty bound and audits

Level contrast is correlated with slope; both sides read the same
trajectories. Disjointness claimed is **operational** (different
estimator families, no shared features/thresholds/code), not
statistical independence, and disjointness alone is not evidence of
purpose. Deciding evidence = §5 semantic labels + §7 fresh reserve +
§8 opposite/reversal controls. Audits, all printed, all must pass:
(a) grep/import audit both directions; (b) rename-invariance —
permuting labels/filenames/subjects/datasets and shuffling pool order
leaves selections byte-identical; (c) input-schema log — selector sees
no clip id, filename, label, subject, dataset, style; chunk IDs
hashed; (d) prevalence of grader-pass per word in the library beside
every pass; (e) derivation log — every threshold traced to a-priori
packet semantics or a named dev split disjoint from §7 reserve, or
declared in-sample on the burned library. Undeclared in-sample tuning
presented as held-out = kill.

## 4. Abstention (Unknown is a real output)

Answer iff **all three**: best score ≥ τ_word, gap to best
different-clip rival ≥ δ, and the §3.1 direction gate passes.
Otherwise Unknown with reason (`below-tau` / `low-gap` / `gate-fail`),
per word. τ/δ numeric, frozen, derived before exam scoring from the
named dev split only (val_accad + val_style), targeting dev
false-accept ≤1/9 on wrong-word + abstain dev queries at dev true-word
coverage ≥2/3 on dev-answerable words; derivation, dev query list, and
dev scores are in the freeze hash. τ must be finite and non-vacuous:
if τ/gap never fire on any exam or control trial, abstention is
reported as **gate-only** (prior-run downgrade) and no τ/gap claim may
be made. Coverage measured, never hardcoded; answered / abstained /
correct-abstain reported per word, never pooled. Abstaining on an
expected-answer word is a coverage failure; answering an
expected-abstain word is a semantic failure however good its dynamics.
Hello/dance/sit abstention is dictionary absence, labelled
zero-evidence, reported separately from chooser abstention.

## 5. Semantic exact-label bar (primary)

Frozen family table (strict; the prior builder's loosened lambdas —
`"Walk" in label` + March, `"Crouch" in label` — are banned, K12).
Only EXACT earns credit; PARTIAL reported, never rounded up; CMU
`unknown` never earns credit.

| Trial | EXACT family | PARTIAL (no credit) | WRONG examples | Expectation |
|---|---|---|---|---|
| wave-while-walking | `Waving_FW` | Elated/March arm-swing | — | answer |
| walk-gait | `Walk`/`Walk1`, `Neutral_FW` | March, StandToWalk/WalkToStand, Waving_FW | **run family (incl. `C14_RunTurnRight90`)** | answer |
| crouch-down | `A07_Crouch`/`A7_Crouch` **and** §3.2 level-contrast down | WalkToCrouch, CrouchToWalk, RunToCrouch, CrouchToLie, LieToCrouch, held-crouch state | **`D6_CartWheel`**, any inverted/head-below-hips caricature | answer |
| bow-arrive / bow-return | none in library | PickUpBox/PutDownBox bends/rises, Depressed_FW | — | **abstain** |
| raise-right-arm | none in library | Elated/Waving arm raises | — | **abstain** |
| jump | none in library | RunToJump composites, hops | — | **abstain** |

**Bar S:** EXACT 3/3 expected-answer (wave, walk, crouch-down) **and**
correct abstention 4/4 expected-abstain (bow×2, raise, jump). If no
`A07/A7_Crouch` section is direction-down at W=15, crouch-down fails
honestly as a library-coverage failure — the expectation may not be
softened to state/hold after seeing picks. Anti-caricature guard:
grader magnitude/level bands frozen in the protocol; a pick whose
serving-part level exceeds the packet band (e.g. head below hips for
crouch) fails even if its label were EXACT.

## 6. Segment timing (fresh clips)

Whole-clip window search, frozen: W=15 @15 fps, stride 5, over the
whole prepared clip; preparation and cap declared up front; number of
windows N=⌊(T−15)/5⌋+1 printed per clip — identical multiplicity
budget for true, shuffled, wrong, and opposite packets. Transition
words (raise): pass iff ≥1 contiguous region of windows where selector
answers (τ/δ/gate) **and** grader level-contrast passes on the same
windows, and no window passes under the wrong packet. State/periodic
words (walk): pass iff ≥30% of non-overlapping windows pass
selector+grader and that fraction exceeds the wrong packet's by ≥0.20.
Negative clips (§7): pass iff **0** windows answer under the named
packet. True passing while a control also passes under the same search
= no discrimination = fail for that word. Fixed edge/middle windows
banned. A reserve clip failing qualification (mapping fails, <30
frames, root unrecoverable) drops pre-scoring, logged; no semantic
substitution.

## 7. Fresh reserve — burned inventory and allocation

**Burned, never fresh again, no retune/rescore:** ACCAD Male2
`D13_CrouchToReady` + `D14_ReadyToCrouch` (selector-fix fresh);
Male2 `D7_WalkToBow` + `D8_BowToReady`, 100STYLE `TwoFootJump_FW`,
`RaisedRightArm_FW`, `Morris_FW` (Step-4 Exam P); practise2 F1/F2/F3
and val material; all seven selector-fix selections; practise2 train
library (exam pool, in-sample design disclosed). D13/D14 may be used
only as labelled burned diagnostics, never as evidence.

**Allocated fresh (exact files named in protocol before extraction;
each burned by scoring; no fallback substitution):**

| Clip | Tier | Required result |
|---|---|---|
| 100STYLE `Superman_FW` | raise-right PARTIAL proxy (walking confound) | raise-right passes §6 transition rule; wrong packet 0 |
| 100STYLE `RaisedLeftArm_FW` | side-opposite negative | raise-right answers on **0** windows (side specificity) |
| 100STYLE `BigSteps_FW` | walk-gait PARTIAL variant | walk passes §6 state rule incl. flight/speed gate; wrong (crouch-down) 0 |
| 100STYLE `Crouched_FW` | crouch-**state** negative | crouch-down answers on **0** windows (state ≠ direction; passing = the D13 failure repeated) |

No fresh exact material remains for bow, jump, wave, or crouch-down
transition (reserve exhausted; own capture or new dataset ruling
needed). Those fresh predictions are **NOT ESTABLISHED**, named in the
headline, never silently dropped. E/G ACCAD clips and other unused
100STYLE styles stay unextracted reserve; filename semantics are never
exact gold (kill K7). Any exploratory parsing/plotting of reserve
motion before freeze burns that clip.

## 8. Controls — shuffled / wrong / opposite / reversal, identical budgets

All arms reported, none dropped, per word, never pooled; identical
library, τ/δ/gates, window budget, grader. Maps frozen in protocol:
wrong map bow-arrive↔bow-return, crouch-down→jump, jump→crouch-down,
raise-right→crouch-down, wave→raise-right, walk→crouch-down; shuffled
= derangement (no fixed points, seed frozen), shuffled ≠ wrong ≠ true
per trial. Plus: random chunk (seed frozen), and the deciding
direction controls:

- **Opposite-direction:** crouch-up diagnostic packet on the library
  pool and on the crouch-down pick's clip sections — crouch-down and
  crouch-up must not both answer the same section; bow pair likewise.
- **Walk/run hard negative:** best run-family section's walk score and
  gate result printed; it must gate-fail (flight/speed/cadence) —
  if the walk pick is run-family, Bar S already fails.
- **Time-reversal falsifier (synthetic, zero semantic evidence):**
  reversing dev/burned bend and crouch sections must flip which of
  bow-arrive/bow-return and crouch-down/crouch-up scores higher, by a
  margin ≥ δ, on ≥2/3 of reversed sections; reversing walk sections
  must **not** flip walk gate to fail via flight/speed (magnitude
  invariance). Failure = selector is not direction-sensitive,
  whatever its semantic score.

**Bar C:** shuffled and wrong arms each earn semantic EXACT (graded
against the prompted word) on 0/7 and grader-pass on ≤1/7; random
0/7 semantic, ≤1/7 grader; fresh shuffled/wrong pass §6 on 0 clips
where true passes; opposite/reversal conditions above hold. Controls
must be **scored** (prior run left them unscored — NOT ESTABLISHED is
not a pass).

## 9. Bars and verdicts

- **B1 Packet integrity:** schema complete (start state, serving/
  forbidden, timing, stop, wrongness, toward-whom or UNKNOWN,
  confidence), hash covers all fields + owner record; opposite
  packets diverge in direction-sign 3/3 (bow pair, crouch-down/up,
  wave/raise).
- **B2 Root channel:** §2 re-preparation + identity proof; speed and
  root-slope computed from retained root, units printed.
- **B3 Selector≠grader:** §3 disjoint lists, no-import audit,
  rename-invariance, input-schema log, prevalence, derivation log.
- **B4 Direction gates:** walk flight/speed/cadence, crouch root+knee
  slope signs, bow pitch slope sign implemented as frozen; run-family
  hard negative gate-fails; held-crouch state does not pass
  crouch-down.
- **B5 Semantic:** Bar S — EXACT 3/3 + abstain 4/4, strict table.
- **B6 Abstention:** §4 τ/δ/gate, measured coverage, reasons per word;
  hello/dance/sit 3/3 abstain + ≥3 near-miss probes, ≥5/6 total,
  labelled dictionary-absence.
- **B7 Fresh:** §7 allocation exactly: Superman/BigSteps pass at
  PARTIAL tier, RaisedLeftArm/Crouched negatives 0; bow/jump/wave/
  crouch-down fresh NOT ESTABLISHED in headline.
- **B8 Controls:** Bar C incl. opposite + reversal falsifiers, scored.
- **B9 Owner blind:** ≤12 clips, one sitting, stop rule stated first,
  randomised arm order (seed frozen, revealed after), no cues; true
  identified ≥2/3, controls as prompted ≤1/3. No verdict = UNJUDGED;
  mechanical result may be reported, PASS may not.
- **B10 Capacity/bounds printed:** dictionary/packet/predicate counts
  (recounted), selector features/hyperparameters/τ/δ, library scalars,
  prevalence, near-duplicate report, effective N per word (subjects/
  styles, never sections), attribution (100STYLE CC BY 4.0 Ian Mason;
  ACCAD CC BY 3.0 Ohio State), root/non-causal bounds, Track H.

**Verdicts:** PARTIAL is the ceiling this run (B9 UNJUDGED and/or
fresh NOT-ESTABLISHED words) = B1–B8 + B10 pass, headline naming
passing **and** NOT-ESTABLISHED words, never pooled. FAIL = any of
B2–B8 fails, or PASS claimed while B9 UNJUDGED. FULL PASS unavailable
until bow/jump/wave/crouch-down get fresh exact material and owner
blind is judged. Any §10 kill = FAIL with evidence, artefacts kept.

## 10. Kill criteria

K1 label/filename/subject/dataset/style in selector input, or
rename-invariance fails. K2 hello/dance/sit scored as known words.
K3 dictionary presented as learned / track mixing / undeclared label
supervision. K4 owner confirmation hardcoded/absent/wrong bytes;
owner shown outputs before blind. K5 selector∩grader features,
thresholds, or imports (tautology). K6 forced argmax, hardcoded
coverage, τ/δ retuned post-output. K7 burned material as fresh
(D13/D14, D7/D8, TwoFootJump, RaisedRightArm, Morris, F1/F2/F3/val),
reserve substitution, filename semantics as exact gold. K8 shuffled
within 1 trial of true, wrong-arm EXACT ≥1/7, control passing §6
where true passes presented as discrimination. K9 packet fields
unread by grader / hash not covering all fields. K10 travel/causal
claim on root-relative or whole-clip-normalised data; wave claimed as
standing wave. K11 post-output change to words/packets/τ/δ/library/
reserve/window/seeds/bars presented as this run. K12 pooled-only
reporting, dropped word/arm/probe/clip, PARTIAL/WRONG rounded to
EXACT, loosened semantic lambdas, NOT-ESTABLISHED omitted. K13
uncounted capacity. K14 confident generation on abstain probe as
success. K15 root/speed claimed from zeroed root channel or proxy
renamed as root/speed. K16 sentinel scores contaminating τ, or
state-only gate presented as direction gate.

## 11. Claim ceiling

PARTIAL ceiling wording: "A hand-authored, owner-confirmed
word→purpose-packet dictionary (6 words) plus a direction-aware
selector (walk/run flight-speed-cadence, crouch root/knee slope signs,
bow torso-pitch slope sign), operationally disjoint from the grader
(hidden exact labels + level-contrast end-state), chose real recorded
chunks whose hidden labels were the named action for wave-while-
walking, walk-gait, and crouch-down, correctly abstained where the
library has no bow/jump/raise chunk and on hello/dance/sit, beat
shuffled/wrong/opposite/reversal controls under identical budgets, and
passed fresh PARTIAL-tier raise/walk clips while failing side-opposite
and crouch-state negatives [counts]; fresh bow/jump/wave/crouch-down
prediction NOT ESTABLISHED (reserve burned/exhausted)." Not learned
language, not purpose understood, not acting, not likeness/anatomy
(UNKNOWN), not avatar transfer; step3 unseen-acting FAIL stands.
FAIL headline carries failing words + deciding bar/control; predicate
or dynamics counts never cited without semantic tier + prevalence.

## 12. Required report

Per-trial table (packet hash, answered/abstain+reason, score/gap vs
τ/δ, gate values, grader level margins, semantic tier + hidden label
after hashing, shuffled/wrong/random/opposite margins+tiers,
prevalence), fresh per-clip table (N windows, passing counts/fractions
true/shuffled/wrong/opposite, passing regions, qualification log),
reversal-falsifier table, probe table, §3 audit outputs, τ/δ
derivation log, root-channel identity proof, capacity table, hashes
(this verifier, protocol, owner record, packets, selector, grader,
semantic table, reserve list, selections-before-scoring), attribution,
bounds. Video: plain card + skeleton true|shuffled|wrong panels
(word hidden in blind cut); avatar warp is Step 6, not claimed here.

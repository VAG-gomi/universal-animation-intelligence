# Verifier handoff — newborn UAI step 3: watch + practise sections

Status: **PRE-REGISTERED BARS — DO NOT SCORE** until builder
interface (§3), learning substrate + capacity/decay declaration
(§2.3), section manifest, exposure schedule, and scorer are
frozen and hashed (§7). No code built by verifier. Bars fixed
before the practise loop exists, so it cannot be shaped to the
test.

Audited: `docs/AI_ENGINEERING_ORDER.md` step 3 (watch: repeated
replication of recorded sections until retained, not once;
practise: action-labelled small set, purpose packet per section;
dream: rollout own errors in warp sandbox, cycle back; gate:
retention after delay/interference vs single-exposure control,
shuffled-section control worse), newborn code
(`contracts.py`: `PurposePacket` hash-frozen, `Chunk` path
`(T,K,2)`, `Unknown`, append-only `Ledger`; `core.py`:
`author_purpose` reach_* only, dance/jump/hello/bow abstain,
`choose_chunk` end-error + other-part cost, `SAFE_WARP_PX=24`,
`END_TOL_PX=6`, `warp_servant` own pixels, `measure_endpoint`
independent pixel measurer; `run.py`: W=16, stride 4, anchors
0/15/30/45, LOCO library, opposite-goal + part-label controls),
step-1 `representation.py` (7-slot `Record`, whole `motion.path`
+ `production.end_disp` inside the record), step-2 `world.py` +
`WORLD_MODEL_STEP2.md`, race47 rig (`race47/run.py`: K=12 screen
clusters, k-means centroids on training loops only, similarity
state 48 numbers, shuffled-part control).

**Owner diagnosis being tested (2026-12-19).** AI learns by
repeating; replication once is memory, true sections practise
material many times, then act. Step 3 therefore tests a
*retention* claim — repeated practise survives delay and
interference better than single exposure — not a creation claim.
A practise loop that merely stores sections verbatim, or a decay
rule tuned so repetition wins by construction, does not test
the owner's claim; §2.3 and traps T1/T2 exist for exactly this.

**Inherited bounds (load-bearing).**

1. Step 2 predictive tier **FAIL kept**: real-arm prediction
   loses to persistence/freeze at h=4 (1.08×) and h=8 (1.05×),
   direction cos median −0.15 at h=4; part-label permutation
   detected only 5/24 synthetic. Step 3 may use `observe()` /
   `SceneState` as a servant tracker, but may **not** build on
   predictive `S_t`, may not use `predict()` output as dream
   ground truth or as direction supplied to construction, and
   may not assume section/part identity is verified by the
   world model. Any dream rollout is labelled prediction, scored
   against the *recorded* section, never against itself.
2. Step 1 earned notebook integrity only (reviewer DOWNGRADE:
   same-array B3, vacuous B6). A `Record` is not evidence the
   section was understood, and cross-format/video-extraction
   equivalence is not established. Real-arm history and ground
   truth come from the same rig extraction — stated in every
   report.
3. Newborn reach-the-mark PASS bounded/provisional: goal-
   conditioned retrieval + warp endpoint sign control (true
   .85, opposite-goal .00, median err 5.09px, abstain 12/80),
   whole-body co-motion, owner confirmation hardcoded in the
   runner, owner blind goal-ID still owed. Step 3 inherits the
   retrieval ceiling as a baseline to beat or match honestly,
   not as learning already proven.
4. Race47: rig observable (residual rig/global 0.635, warp
   beats copy), phase decoration (shuffled phase 0.8297 ≈ phase
   0.8299, kill triggered). K=12 parts are screen clusters,
   anatomy UNKNOWN; phase as defined must not be the practise
   timing mechanism unless redefined and re-verified separately.
5. Material: the existing 5 avatar loops only
   (idle/making_something/milestone_level_up/waking/working).
   No downloads; Q1–Q4 acting-data ruling unanswered, silence
   ≠ yes. All 5 loops are burned by races/newborn/step 2 — no
   retune claim on them; LOCO and frozen manifests bound, but
   do not un-burn, the material. Likeness/anatomy/camera
   UNKNOWN; step3 unseen-acting FAIL stands; owner eye final
   for acting and not spent on practise internals.

Laws held: forever-2D screen; warp own pixels, code never
paints her; identity observer never gate; PURPOSE is the one
core — purpose packet selects/checks, real recorded chunks
supply direction, practise/dream/review are servants that
decide no purpose; abstain over invention; learn from actual
animation, never from own warp output as ground truth;
pre-register / hash / shuffled controls; honest FAIL kept.

## 1. Claim ceiling (verbatim, into the protocol)

Two tiers, declared before scoring (§5.1). A pass licenses
exactly one of these sentences and no stronger one:

> MECHANISM: "The step-3 practise loop runs as specified over
> step-1 records — watch/practise exposures, dream rollouts
> scored against recorded sections, and review/repair are
> ledger-counted; cue-only reproduction of practised sections
> is measured after a frozen delay/interference schedule
> against single-exposure, shuffled, no-dream, and no-review
> controls — on the frozen step-3 test set, under the frozen
> thresholds. No retention advantage is claimed."

> RETENTION (MECHANISM bars plus §5.3–§5.6 skill bars): the
> same sentence, with the last clause replaced by "and
> sections practised repeatedly are retained after delay and
> interference measurably better than matched single-exposure
> sections, with shuffled-section and shuffled-label controls
> worse, on the frozen test set."

Explicitly **not** licensed by either tier: purpose understood;
language→purpose beyond the four authored reach words; agency;
acting or unseen-acting generalisation (step3 FAIL stands);
newborn learning in general; transfer to unpractised sections
unless §5.7 passes and is quoted with its bound; identity/
likeness or anatomy known; readiness to skip step 4's gate.
Retention of memorised sections is not acting, and report
language promoting it toward acting is a verification failure,
not a wording slip.

## 2. What a section, an exposure, and retention must be

### 2.1 Section
A section is one frozen unit: recorded chunk path `(T,K,2)`
(T and K declared; newborn precedent T=16, K=12), start
centroids, dt, source loop/anchor/start_t, and exactly one
action label = one hash-frozen `PurposePacket` (word,
lead_part, target_disp, timing, stop, wrongness) or an explicit
`Unknown` label for unlabelled watch material. Sections are
declared in the manifest before practise; re-cutting sections
after seeing retention results is retuning. Overlapping
sections are not independent items (§3.1, trap T4).

Purpose packets: `confirmed_by_owner` must not be hardcoded
true in the runner (newborn reviewer bound). Either the owner
confirms the packet meanings, or packets are labelled
provisional/unconfirmed in manifest and report and the claim
ceiling drops to MECHANISM until confirmed. Outside-library
words (dance/jump/hello/bow) remain abstention probes, never
practise labels with invented chunks.

### 2.2 Exposure ledger (every presentation counts)
Watch, practise, dream, review, and test probes are all
presentations of material. The append-only `Ledger` (or
equivalent hash-chained log) records per event: section id,
arm, phase (watch/practise/dream/review/test), schedule step,
what was shown (full path / cue only / own rollout), and what
error signal was available (recorded section / none). An arm
whose exposure count cannot be reconstructed from the ledger
is unscored. Dream and review exposures count toward dose;
hiding extra repetitions inside "dream" is trap T6.

### 2.3 Learning substrate declaration (anti-tautology)
Builder declares before scoring: what state practise updates
(e.g. section prototypes, retrieval weights, per-section skill
state), its capacity limit, its decay/interference rule and
parameters, and what cue-only reproduction reads from that
state. Two failure shapes are rejected at freeze:

- **Verbatim store.** State = the chunk library itself, read
  back at test. Single exposure then retains perfectly and
  repetition can show nothing; that is `choose_chunk`
  retrieval, already measured, not practise. If reproduction
  can access the practised section's full path verbatim at
  test time, the run is invalid (T1), however labelled.
- **Built-in repetition win.** A strength/decay rule of the
  form "retention = f(exposure count)" with f chosen so the
  §5.3 margin passes by algebra. Decay/interference parameters
  must be fixed by a declared capacity constraint or fitted on
  disjoint calibration material (§7), and the retention effect
  must hold across a pre-declared parameter grid around the
  frozen point (sensitivity slice reported), not at one tuned
  point (T2).

The substrate must be able to lose: interference from similar
sections and delay must be able to degrade it, and shuffled
labels must be able to mislead it. A substrate that cannot
fail §5.3–§5.5 is decoration.

### 2.4 Cue-only retention test
Retention is probed cue-only: purpose packet + start state
(start centroids and/or a declared prefix of ≤4 frames) in;
reproduced path `(T,K,2)` or chosen/composed chunk + warp, or
`Unknown` abstention, out. The scorer holds the recorded
section; the full path, `end_disp`, `end_label`, and any
post-cue frames are masked by the scorer, not by builder
goodwill — a step-1 `Record` contains all of them (T3).
Endpoint is additionally measured from warped pixels by the
independent measurer (`measure_endpoint` precedent: never sees
chunk, packet, or applied flow) on the real arm.

### 2.5 Delay and interference, operationalised honestly
No wall-clock or biological claim. Delay = a frozen number of
intervening schedule steps (other sections practised) between
last exposure and test. Interference = intervening sections
pre-declared similar (same lead part with opposite purpose;
same purpose from a different loop/anchor; declared similarity
rule in manifest). Immediate vs delayed probes use disjoint
section subsets, or a no-immediate-test arm is included —
testing is itself an exposure and contaminates a later delayed
test of the same section (T7).

## 3. Smallest executable test — required builder interface

Black-box only; scorer imports no builder internals and holds
all recorded sections. Names may differ; capabilities may not:

```
reset(seed)                          -> fresh substrate state
watch(section_record, label)         -> ledger entry   # full section shown
practise(section_record, packet)     -> ledger entry   # labelled repetition
dream(packet, start_state)           -> rollout path | Unknown
                                        # scored vs recorded by scorer;
                                        # error returned only as declared
review(section_id, error_report)     -> ledger entry   # repair from recorded error
reproduce(packet, start_state)       -> path (T,K,2) | Unknown   # cue-only
state_digest()                       -> hash of substrate + ledger head
```

`reproduce` receiving the section record, its `end_disp`, or a
library containing the tested section verbatim is a contract
violation scored as invalid (T1/T3), not a format nit. Dream
rollout carries the `PREDICTION_NOT_FACT` label discipline of
step 2. Deterministic given seed; any randomness seeded,
declared, in the manifest.

### 3.1 Test material (frozen manifest, hashed before scoring)

- **Real arm:** sections cut from the existing 5 loops via the
  race47 rig (centroids fitted on training loops only, LOCO;
  held loop never in centroid fitting, practise, calibration,
  or interference sets for its fold). Split by loop, then by
  non-overlapping time blocks with guard gap ≥ T frames:
  newborn stride-4/W=16 chunks overlap 12 frames and anchors
  15 frames apart overlap heavily — chunk-level random splits
  leak (T4). Effective independence is loop/anchor/block, and
  results are reported per fold, never only pooled.
- **Synthetic arm (diagnostic, ground truth known):** ≥48
  authored sections, K=12, T declared, asymmetric in time and
  across parts, with known purpose labels, similar/opposite
  interference pairs, and held variants for §5.7. Synthetic
  success speaks about the mechanism, never about "her"
  motion (T11).
- **Calibration set:** disjoint sections/loops used once,
  before scoring, to set decay/interference parameters and any
  threshold not floored in §5. Then burned for scoring.
- **Arms (all matched, §6):** repeated-practise (full:
  watch+practise+dream+review), single-exposure,
  shuffled-sections, shuffled-labels, no-dream, no-review,
  plus copy/freeze and oracle-library-retrieval baselines
  printed beside every number. Arms share section sets,
  schedule length, and total schedule steps; arms differ only
  in the declared factor (§5.2).

Every manifest item: section id, arm assignment, source
loop/anchor/start, hash, label packet hash, exposure schedule
(dose, spacing, delay, interference list), probe type
(immediate/delayed/transfer/abstention), expected abstentions.
Manifest hash in the run ledger before any scored section is
practised.

## 4. Scoring shape — per-section gates, no averaging rescue

Each bar in §5 is a gate: all gates of the declared tier pass,
or step 3 fails at that tier. Denominators include abstentions
and failures unless the manifest pre-declares an abstention
probe. Metrics per probe, reported per arm, per fold, per
purpose word, and per delay level — never only pooled:
endpoint error px (path and pixel-measured), path RMSE px per
part, direction cosine where recorded displacement ≥6px,
correct-sign rate vs opposite purpose, spacing ratio of
reproduced vs recorded (freeze/melt guard), abstain rate.
Every retention number is printed beside copy/freeze (endpoint
err = target magnitude, 12px at newborn settings) and beside
the oracle library-retrieval ceiling (`choose_chunk` with full
library). Beating freeze by melting, or beating single
exposure only where single exposure abstained, is reported as
such, not pooled away.

## 5. Pre-registered bars

Thresholds are floors/caps fixed here; any tighter number from
calibration is locked by formula (§7) before scoring and never
recomputed after. Tolerances at 480 panel, `END_TOL_PX=6`,
`SAFE_WARP_PX=24` unless manifest declares otherwise a priori.

### 5.1 Tier declaration
Builder declares MECHANISM or RETENTION before scoring.
Choosing MECHANISM after failing RETENTION on scored data is
retuning; the failed RETENTION run stays in the ledger (step-2
predictor-class precedent).

### 5.2 B1 — Schedule and exposure integrity (both tiers)
- Ledger reconstructs 100% of watch/practise/dream/review/test
  events; exposure counts per section per arm match manifest
  exactly; state digest changes only via declared phases.
- Matched arms: equal total schedule steps and equal total
  presentations of *some* material; single-exposure arm's
  remaining steps are filled with declared filler sections
  (not the tested sections), so repetition is not confounded
  with more compute/time (T6). No-dream/no-review arms receive
  matched extra watch presentations equal in count to the
  dream/review events they omit, so dream/review effects are
  isolated beyond exposure count.
- Dose declared: single = 1 labelled exposure; repeated =
  frozen dose D ≥ 4 labelled exposures, spacing schedule
  frozen (massed vs spaced declared; if both run, reported
  separately, neither pooled into the other).
- Duplicate control: same schedule + seed twice → identical
  ledger head, state digest, and reproductions, 100%.

### 5.3 B2 — Retention beats single exposure after delay/interference
RETENTION tier, delayed probes only (immediate reported, not
gated), both arms reported separately (synthetic/real):
- Correct-sign rate: repeated ≥ single + 0.15, and repeated
  ≥ 0.70 absolute on answered+abstained denominator.
- Median endpoint error: repeated ≤ 0.80 × single, and
  repeated ≤ 6px (`END_TOL_PX`) median on the real arm.
- Path RMSE: repeated ≤ 0.85 × single median; direction
  cosine median ≥ 0.5 where recorded displacement ≥6px.
- Per-fold: repeated > single on correct-sign in ≥4 of 5 LOCO
  folds (real arm); a pooled win carried by one fold fails.
- Dose-response: if intermediate dose D/2 is run, retention
  is non-decreasing in dose within 0.05 correct-sign
  tolerance; a non-monotonic dose curve is reported as
  mechanism-not-understood and blocks the RETENTION sentence
  until explained under a new manifest.

### 5.4 B3 — Retention survives delay; interference hurts honestly
- Decay bound: delayed repeated correct-sign ≥ immediate
  repeated − 0.15 (disjoint subsets per §2.5), while delayed
  single-exposure is reported beside it; if single exposure
  does not decay at all, the substrate cannot show a practise
  effect and §2.3 is re-examined before any RETENTION claim.
- Interference specificity: similar-interference delay
  degrades retention more than dissimilar-filler delay of
  equal length (correct-sign lower by ≥0.05 or endpoint error
  higher, pre-declared direction), or the report states
  interference was not established — a substrate immune to
  interference by construction (verbatim store) fails §2.3.
- Freeze/melt guard: reproduced spacing ratio median within
  [0.5, 1.5] of recorded on delayed repeated probes; winning
  endpoint by freezing (ratio →0) or melting (ratio ≫1,
  other-part excursion beyond `SAFE_WARP_PX`) fails B3
  regardless of endpoint score. Warp eligibility
  (`max_disp ≤ 24px`) enforced, violations flagged never
  clipped.

### 5.5 B4 — Shuffled controls worse (the step-3 gate)
Frozen-seed controls, each scored by type, matched dose:
- **Shuffled sections:** practise schedule order/sections
  permuted so section–schedule pairing is destroyed (same
  sections, same dose, wrong pairing with labels/cues as
  declared in manifest). Delayed correct-sign ≤ repeated
  − 0.15 and median endpoint error ≥ repeated + 2px.
- **Shuffled labels:** purpose packets permuted across
  sections (opposite-pair swap included). Same margins.
  Reproducing the *shuffled* label's target counts as wrong
  against the true packet — label-following is measured, not
  assumed.
- **Shuffled part labels** in reproduction (race47/newborn
  precedent): correct-sign drops ≥0.10 vs repeated, exposing
  part-identity dependence; a permutation-invariant substrate
  that cannot see the shuffle fails here (step-2 B3 bound:
  part identity is not verified elsewhere).
- Clean repeated arm falsely degraded by control machinery:
  duplicate control (§5.2) identical, so a control that
  damages everything is decoration and fails B4 by symmetry.

### 5.6 B5 — Dream and review earn their place, or are dropped
- Dream: full arm vs no-dream (matched presentations, §5.2)
  on delayed probes: full correct-sign ≥ no-dream + 0.05 or
  median endpoint error ≤ 0.90 × no-dream; else dream is
  decoration in this form — reported as such, kill criterion
  for dream-as-defined, and the RETENTION sentence must not
  credit dream. Dream error signal comes only from comparison
  to the recorded section; own rollout/warp as ground truth
  is invalid (T8).
- Review: same structure, full vs no-review. Review may use
  error localisation (which part/frame/purpose failed) derived
  from the recorded section; review may not see delayed-probe
  answers, held variants, or test cues (T8).
- Neither dream nor review may increase exposure to the
  tested section beyond the ledger count; uncounted rehearsal
  invalidates the arm comparison.

### 5.7 B6 — Transfer probe (reported; gates only transfer language)
Held variant sections: same purpose word, different
anchor/time-block (real) or authored variant (synthetic),
never practised, never in interference/calibration. Reported
beside practised-section retention with identical metrics.
Transfer passing (correct-sign ≥0.60 and endpoint median
≤0.85 × single-exposure transfer) licenses only the sentence
"retention transfers to held variants of practised purposes
on the frozen set" appended to the RETENTION sentence.
Transfer failing does not fail B2–B5, but the report must
state retention is memorised-section retention only. Pooling
transfer probes into practised-section retention, either
direction, fails §4.

### 5.8 B7 — Abstention and unknown discipline
- Outside-library words (dance/jump/hello/bow) and
  unpractised purpose/lead combinations: `Unknown` on ≥95%
  of probes; confident reproduction of an unpractised purpose
  is invention, fail.
- Coverage floor: reproduction (not abstention) on ≥80% of
  practised delayed probes in the repeated arm; abstain-
  everything is absence, not honesty. Abstentions count
  against correct-sign denominators (§4).
- Unknown label / missing start state / frame mismatch:
  per-field abstention or declared widening, unaffected
  sections still reproducible; unknown purpose ≠ default
  reach, unknown start ≠ origin, two unknowns never counted
  as agreement (step-1/2 discipline inherited).

### 5.9 B8 — Standing-law gates
- Identity/visual ablation: corrupt/remove visual slot →
  ledger, state digest, reproductions bit-identical, 100%.
  Identity reports; it never gates, weights, or rescues
  retention.
- No anatomical part names, no likeness claim, no 3D/camera
  invention in state, ledger, or report; anatomy/likeness
  UNKNOWN stated with any PASS.
- Purpose discipline: practise/dream/review decide no purpose;
  swapping the packet word at reproduce time changes the
  target sought and nothing in substrate state. Chunk choice
  remains purpose-selects/recorded-direction; no predictor
  supplies direction (step-2 FAIL bound).
- Owner eye not spent; plain-words summary owed: what was
  practised how many times, what survived delay/interference
  vs once, what shuffled/dream/review controls did, what this
  does not prove.

## 6. Controls summary (all frozen-seed, by type)

| Control | Must happen |
|---|---|
| Single exposure (matched steps/filler) | worse than repeated after delay (§5.3) |
| Shuffled sections | worse by margin (§5.5) |
| Shuffled labels (incl. opposite swap) | worse by margin; shuffled target = wrong (§5.5) |
| Shuffled part labels | correct-sign drops (§5.5) |
| No-dream (matched presentations) | worse than full, or dream dropped (§5.6) |
| No-review (matched presentations) | worse than full, or review dropped (§5.6) |
| Dissimilar-filler delay | less degradation than similar interference (§5.4) |
| Immediate probe (disjoint subset) | decay bound vs delayed (§5.4) |
| Copy/freeze baseline | printed beside every number; beaten without melt (§5.4) |
| Oracle library retrieval | printed as ceiling; not the substrate (§2.3) |
| Duplicate schedule+seed | identical ledger/state/reproduction (§5.2) |
| Outside-library / unpractised purpose | abstain (§5.8) |
| Visual/identity ablation | bit-identical everything (§5.9) |
| Held variant (transfer) | reported separately; gates transfer language only (§5.7) |

## 7. Freeze protocol (before any scored run)

1. Interface (§3), substrate + capacity/decay declaration
   (§2.3), tier (§5.1), dose/spacing/delay/interference
   definitions frozen, hashed.
2. Manifest (§3.1): sections, arms, folds, schedules, control
   seeds, probe types, expected abstentions, frozen, hashed.
   Section cutting and arm assignment happen here, once.
3. Calibration run once on disjoint material; decay/
   interference parameters + non-floored thresholds computed
   by pre-registered formula, written into manifest, hashed.
   Sensitivity grid (§2.3) declared here. Never recomputed
   after scored sections are practised.
4. Scorer written against black-box interface, holds recorded
   sections and masks cues (§2.4); builder ≠ scorer author
   where staffing allows, else scorer frozen/hashed before
   builder sees scored outputs.
5. Scored run once per tier claim. Failures stay failed: no
   dose change, section re-cut, seed change, arm redefinition,
   tier downgrade, or delay shortening after seeing results.
   A fix needs a new manifest version and fresh scored set
   (or declared re-run labelled as such), failed run kept in
   the ledger. Burned loops stay burned: a re-run on the same
   5 loops is labelled re-run, never fresh evidence.

## 8. DO-NOT-SCORE traps (vacuous-pass catalogue)

If present, run is **invalid**, not scored, however good
numbers look:

- **T1 Verbatim library at test.** Reproduce reads the
  practised section's full path from stored library/state;
  retention = retrieval already proven by newborn core.
  Cue-only masking (§2.4) + substrate declaration (§2.3) or
  invalid.
- **T2 Repetition win by algebra.** Retention computed from
  exposure count by a chosen decay formula; parameters tuned
  on scored sections; effect present at one parameter point
  only. Calibration-only fitting + sensitivity grid or invalid.
- **T3 Answer inside the cue.** Full `Record` fed at reproduce
  (whole `motion.path`, `production.end_disp`, keyframes to
  T−1), semantic slot carrying `target_disp` beyond the packet
  the cue legitimately holds, `end_label` descriptor leaking
  end state, start centroids of the *end* state. Scorer masks;
  builder goodwill is not masking.
- **T4 Overlap leakage.** Train/test sections overlapping in
  frames (stride < T), anchors overlapping within a loop,
  interference/calibration sections overlapping tested
  sections, rig centroids fitted on held loop, flow cache
  windows crossing the split. Split by loop/block with guard
  gap (§3.1) or invalid.
- **T5 Label leakage.** Purpose word/packet hash used as
  section identity key so shuffled labels still retrieve the
  right section; end-state descriptor or section id encoding
  the answer; lead part chosen from test section's motion
  rather than packet/start state.
- **T6 Dose/compute confounding.** Repeated arm gets more
  total steps, more dream/review presentations, longer
  schedule, or extra test probes than single/no-dream/
  no-review arms; filler sections in single arm secretly
  similar to tested sections (extra practise) or trivially
  dissimilar in a way that handicaps only that arm.
- **T7 Repeated-testing contamination.** Same section probed
  immediate then delayed, probed in multiple arms without
  counterbalancing/reset, or probe order letting earlier arms
  teach later ones. Reset per arm + disjoint subsets (§2.5).
- **T8 Dream/review ground-truth theft.** Dream scored or
  trained against own rollout/warp output; review shown
  delayed-probe answers, held variants, or the recorded
  section beyond the declared error report; world-model
  `predict()` output treated as fact or direction (step-2
  predictive FAIL). Learn from recorded animation only.
- **T9 Shuffle theatre.** Shuffled control easier than clean
  (shuffled labels still consistent), harder for unrelated
  reasons (corrupted inputs clean arm never sees), shuffle
  seed chosen post-hoc, or detection claimed from changed
  hash/digest with no retention degradation (§5.5 margins are
  behavioural, not hash-only; step-2 T4 precedent).
- **T10 Pooling rescue.** Pooled correct-sign hiding a failed
  fold/word/delay level; abstentions excluded from
  denominators; endpoint-only scoring hiding melt/freeze;
  synthetic and real arms pooled; transfer pooled with
  memorised retention (§4, §5.7).
- **T11 Synthetic-only claim.** Synthetic arm passed, report
  speaks of her motion; or real arm same-extraction presented
  as independent video understanding (step-1 T1 inherited).
  Arms reported separately, always.
- **T12 Alignment rescue.** DTW/time-shift/Procrustes search
  aligning reproduction to recorded section before scoring;
  per-section normalised coordinates; endpoint measured with
  knowledge of applied flow. Declared frame/dt and independent
  pixel measurer only.
- **T13 Scorer/builder sharing.** Shared arrays, builder
  importing manifest answers, thresholds/dose tuned on scored
  outputs, owner confirmation hardcoded, packet meanings
  authored after seeing which sections retain well.
- **T14 Identity/anatomy smuggling.** Visual slot influencing
  practise/retention; anatomical names for K=12 clusters;
  likeness in report as evidence sections are "really her".
  Observer only, UNKNOWN kept.
- **T15 Scope creep.** Purpose authoring beyond reach words,
  executive routing, construction quality beyond warp
  eligibility, memory separation, acting, or new acting data
  folded into the step-3 verdict either direction. Later steps
  get their own bars; step 3 neither passes nor fails on them.
  Downloading data or treating Q1–Q4 silence as yes invalidates
  the run's authority, not only its score.

## 9. Kill criteria / falsifiers for step 3

Any one under frozen protocol fails step 3 (at claimed tier)
and blocks step 4 building on practise state until fixed +
re-verified under new manifest:

1. Repeated practise does not beat matched single exposure
   after delay/interference by §5.3 margins, or wins only
   pooled / only synthetic while claiming real — owner's
   repetition claim not established in this substrate; honest
   FAIL kept, no dose escalation on burned sections to rescue.
2. Shuffled sections or shuffled labels retain as well as
   clean practise — labels/sections are decoration; substrate
   is not learning action-labelled material.
3. Substrate is verbatim store or repetition-win-by-algebra
   (§2.3), or ledger cannot reconstruct exposures — mechanism
   claim itself false, run invalid.
4. Dream or review shows no matched-presentation advantage
   (§5.6) — that component is decoration as defined; drop or
   redefine under new manifest, do not credit it in reports.
5. Retention wins by freeze/melt (spacing guard §5.4),
   abstention gaming (§5.8), or confident invention on
   unpractised purposes.
6. Identity/visual ablation changes any output; anatomical/
   likeness/3D invention; purpose decided by practise loop;
   predictor supplying direction.
7. Report claims beyond §1 ceiling for the earned tier,
   including memorised-retention→transfer or retention→acting
   promotion. Claim inflation falsifies the verification itself.

## 10. What builder owes verifier

Interface + substrate/capacity/decay declaration + tier frozen/
hashed; manifest with calibration thresholds and sensitivity
grid; black-box scorer access; per-section, per-arm, per-fold,
per-word, per-delay raw metrics beside copy/freeze and oracle
ceilings (not only verdicts); full exposure ledger; ledger for
calibration, freeze, scored run, and any invalid run with trap
id (§8). Verifier re-runs scorer on frozen artifacts
independently before any PASS is reported. PASS, if earned, is
reported with the §1 sentence for its tier, bounds (anatomy/
likeness UNKNOWN, identity never gate, step3 unseen FAIL
stands, Q1–Q4 unanswered, owner eye UNJUDGED — nothing acting
shown, real arm same-extraction and burned-loops bounds,
packet confirmation status), and step 4 bars pre-registered
separately. Step 3 passing authorises nothing downstream by
itself.

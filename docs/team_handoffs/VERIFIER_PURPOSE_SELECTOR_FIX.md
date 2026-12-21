# VERIFIER — UAI Step 4 purpose selector fix (pre-registered, before build/scoring)

Status: **FROZEN AT WRITING.** Verifier role only; no selector built,
trained, downloaded, prepared, or scored by this document. This verifier
governs the *selector-fix* attempt after Step 4 FAIL. It does not erase
that FAIL: `docs/PURPOSE_STEP4.md` + `REVIEWER_PURPOSE_STEP4.md` stand
until a run under these bars replaces them. Builder protocol must hash
this file + its own protocol + owner-confirmation record + packets +
selector code/feature list + end-check code/predicates + semantic-family
table (§5) + abstention-threshold derivation (§4) + reserve file list
(§7) + control maps/seeds (§8) + window rule (§6) **before** extracting
or downloading any reserve material, and before seeing any selector-fix
output. Any change to bars/words/packets/thresholds/reserve after an
output exists burns the reserve named in §7; a new attempt needs new
bars first and fresh material again.

## 0. Short plain card (owner-readable)

> Step 4 fix: last time the chooser picked chunks by the same test that
> graded them, so 6/8 meant nothing and 0/8 picks were the named action.
> This time: chooser and grader must use different measures, the chooser
> must say "I don't know" when nothing in the library really is that
> action, the hidden real label of each pick is graded, and fresh clips
> are searched over the whole clip by a rule written before scoring —
> with wrong-word controls given the same search. Hello/dance/sit must
> still get "I don't know". Not acting, not her likeness.

## 1. Defects this fix must remove (OBSERVED, Step 4 run)

1. **Tautology:** `score()` maximised capped margins of the same packet
   predicates `margins()` then pass/fail-tested. Exam C 6/8 = "a chunk
   maximising these margins exists in 1,666 sections", not purpose.
   Prevalence on burned train: walk-gait predicates pass 41% of the
   library, stand-still 13.5%, wave 8.5%, jump 4.0%, crouch 27 chunks,
   bow-return 11, bow-arrive 9, raise-right-arm 1 — and the objective
   still missed existing passing chunks for crouch/raise. Shuffled/
   wrong 0/8 was near-guaranteed by construction, not evidence.
2. **Semantic mismatch 0/8:** true picks were PutDownBoxToWalk (×2),
   PickUpBox, RunToWalk, RunBackwardsStopRunForward, a still Crouch
   section, etc. Predicate-pass ≠ named action; margin-maximisation
   rewarded caricature (bow-arrive head below hips). The original
   verifier B2 guards (direction cos, magnitude ratio, forbidden ≤
   serving) were adapted away and must be restored (§3).
3. **Chooser never abstains:** argmax always returned, coverage was
   hardcoded `len(WORDS)`; a failing chunk was returned for crouch and
   raise instead of Unknown. Half the ONE_CONCEPT contract missing.
4. **Fixed-window timing miss:** Exam P 0/5 with predeclared edge/middle
   15-frame windows on transition/periodic clips (D7 last-15 already
   upright, head drop −0.002; D8 first-15 still dropping, −0.114;
   jump rise 0.078 < 0.10; Morris oscillation 1 < 2). Packet × window
   failure is inseparable: packet validity NOT ESTABLISHED either way.
   Those five clips (Male2 D7/D8, TwoFootJump_FW, RaisedRightArm_FW,
   Morris_FW) are **burned** — no window search on them may rescue
   anything; they are dev/diagnostic only, never fresh again.
5. **Dictionary artefacts:** paraphrase 8/8 and probes 6/6 were exact-
   string dictionary lookup, zero language evidence. They may be
   reported only labelled as such.
6. **Owner confirmation was absent** (verifier K4 kill + B6 UNJUDGED).
   Per parent handoff the owner has now confirmed packets for
   **bow / wave / walk / crouch / raise / jump** and abstention for
   **hello / dance / sit**. The builder protocol must attach that
   confirmation record (owner's words, date, packet hash it covers)
   verbatim; a hardcoded `owner_confirmed` flag, or confirmation
   covering different packet bytes than those scored, is a kill (§10).

## 2. Scope frozen by owner confirmation

- **Known words (6 packets, 7 trials):** bow-arrive, bow-return (bow =
  two halves scored separately; full bow-hold-return only if composition
  is predeclared and seam-checked, else abstain on the full phrase),
  wave-while-walking, walk-gait, crouch, raise-right-arm, jump.
  Wave = while-walking and walk = gait only (root-relative, no travel
  claim); raise = right arm. These mismatches travel in every claim.
- **Abstain words (3, owner-confirmed):** hello, dance, sit — must
  abstain 3/3, plus the §8 near-miss/contradictory probes. Scoring any
  of hello/dance/sit as an available known word is a kill.
- **stand-still is dropped** from known words (not in the confirmed
  list). It may appear only as a declared control packet; re-adding it
  as a scored word needs its own owner confirmation before freeze.
- Track is **H (hand-authored, owner-confirmed dictionary)** unless the
  protocol declares Track L with held-out paraphrases absent from any
  dictionary/training pair. Mixing tracks, or presenting dictionary
  lookup as learned language, is a kill. Paraphrases stored in the
  dictionary earn zero language evidence and are not a bar.
- Library for chunk choice: practise2 train 1,666 sections only.
  F1/F2/F3/val chunks, all Male2, and every §7 reserve clip are excluded
  from the library. CMU `unknown`-label sections (188, 11%) may stay
  only with the conditional-licence bound declared; a CMU-unknown pick
  can never earn semantic credit (§5).

## 3. Selector features ≠ end-check predicates (deciding bar)

The selector and the end-check must be different measures, auditable
from code, not merely renamed:

1. **Disjoint feature sets.** The protocol prints two lists: (a) every
   named feature/derived quantity the selector computes from a chunk,
   (b) every feature named in the end-check predicates. Their
   intersection must be **empty**. No end-check predicate, threshold,
   margin, pass flag, or monotone transform of one may appear in
   selector code, config, or hyperparameters. Selector may use e.g.
   raw serving-joint trajectories, generic motion descriptors, or
   dev-split prototypes — but whatever it uses is listed, and any
   label supervision used to build prototypes/templates is declared
   with its dev split and capacity (label-supervised retrieval is a
   different, weaker claim and must be worded as such).
2. **Independent measurer.** End-check is separate code (not imported
   by, and not importing, selector scoring code) implementing the
   restored B2 check per answered word: serving-part displacement
   direction cos ≥ 0.70 vs packet target vector; magnitude ratio in
   [0.5, 1.5] (anti-caricature guard); forbidden-part mean motion ≤
   serving-part mean motion; stop/return predicate true; composed
   chunks pass a predeclared seam bound. Serving/forbidden/timing/
   wrongness packet fields must actually be read by the measurer
   (Step 4: grep showed zero uses — that must not repeat). Packet
   schema must carry start state, toward-whom (or UNKNOWN), and
   confidence/Unknown fields, hash-bound over all fields.
3. **Honesty bound:** disjointness is at feature/threshold level, not
   data level — both sides ultimately read the same joint trajectories.
   Disjointness alone is therefore *not* evidence of purpose; the
   deciding evidence is §5 semantic labels + §6 fresh reserve + §8
   controls under identical budgets. A run claiming purpose from
   disjointness + predicate-pass alone fails this verifier.
4. **Audits, all must pass:** (a) grep/import audit of selector code
   for end-check feature names, thresholds, and measurer imports,
   printed in the report; (b) rename-invariance — permuting hidden
   labels/filenames/subjects/datasets and shuffling pool order leaves
   every selection byte-identical (Step 4's order-only audit was
   near-vacuous; labels must actually be permuted in the data the
   selector could see); (c) input-schema log: selector input contains
   no clip id, filename, label, subject, dataset, or style name, chunk
   IDs hashed; (d) prevalence report: fraction of library passing each
   word's end-check, printed beside every pass (a pass on a 41%-
   prevalence word is weak evidence and must be readable as such);
   (e) derivation log: every packet threshold and selector
   hyperparameter traced to a named dev split disjoint from the §7
   reserve, or declared in-sample on the train library. Undeclared
   in-sample tuning presented as held-out is a kill.

## 4. Chooser abstention threshold (Unknown is a real output)

1. The chooser returns **chunk or Unknown**, never a forced argmax.
   Answer requires **both**: best selector score ≥ τ (absolute gate)
   **and** best-minus-second-best score gap ≥ δ, where second-best is
   from a *different source clip* (near-duplicate sections of the same
   clip do not count as competition). Otherwise Unknown with reason
   (`below-tau` / `low-gap`), reported per word.
2. **τ and δ are numeric, frozen, and derived before exam scoring**
   from a named dev split only (val_accad + val_style sections, or a
   clip-split dev fold of train named by hash in the protocol — never
   from exam selections, never from §7 reserve). Derivation rule frozen
   in the protocol; the rule must target dev false-accept ≤ 1/9 on
   wrong-word + abstain-probe dev queries while keeping dev true-word
   coverage ≥ 2/3 on dev-answerable words. The printed τ/δ, dev query
   list, and dev scores are part of the freeze hash. Retuning τ/δ
   after seeing exam picks burns the exam.
3. **Coverage is measured, never hardcoded.** Answered / abstained /
   correct-abstain are three separate counts, per word, never pooled
   into one accuracy number. Abstaining on an expected-answer word
   (§5) is a coverage failure, not a pass; answering an expected-
   abstain word is a semantic failure (§5) however good its predicates.
4. Author-side abstention (hello/dance/sit + probes) and chooser-side
   abstention are reported separately; dictionary-absence abstention
   is labelled zero-evidence.

## 5. Semantic hidden-label bar (primary; predicates are secondary)

Hidden labels are revealed only after selections are hashed, never
selector input. Each true pick is graded against this frozen family
table (train-library labels, OBSERVED in split_manifest). Tiers:
**EXACT** = the named action; **PARTIAL** = composite/transition/style
variant containing or resembling it; **WRONG** = anything else,
including CMU `unknown`. Only EXACT earns semantic credit; PARTIAL is
reported, never rounded up.

| Trial | EXACT family in library | PARTIAL (no credit) | Expectation |
|---|---|---|---|
| wave-while-walking | `Waving_FW` | Elated/March arm-swing styles | answer |
| walk-gait | `Walk`/`Walk1` (B03/B3), `Neutral_FW` | StandToWalk/WalkToStand transitions, March, Waving_FW, run family | answer |
| crouch | `A07_Crouch`/`A7_Crouch` | WalkToCrouch, CrouchToWalk, RunToCrouch, CrouchToLie, LieToCrouch | answer |
| bow-arrive | — none in library | PickUpBox/PutDownBox bends, Depressed_FW | **abstain** |
| bow-return | — none in library | PickUpBox/PutDownBox rises | **abstain** |
| jump | — none in library | RunToJump/Run2Jump composites, hop/leap transitions | **abstain** |
| raise-right-arm | — none in library (ArmsAboveHead is F1, excluded) | Elated_FW, Waving_FW arm raises | **abstain** |

**Bar S (Exam C):** semantic EXACT on **3/3** expected-answer trials
(wave, walk, crouch) **and** correct chooser abstention on **4/4**
expected-abstain trials (bow-arrive, bow-return, jump, raise).
Any answered expected-abstain trial, or any PARTIAL/WRONG pick on an
expected-answer trial, fails Bar S regardless of predicate margins.
Rationale stated plainly: the library contains no bow, no isolated
jump, and no raise-right-arm chunk, so a chooser that "answers" those
words from this library is necessarily picking a wrong action — Step 4
did exactly that 8/8. Those four packets are instead tested fresh in
Exam P (§6/§7) where real material exists or is honestly absent.
If the builder believes a family row is wrong, the amendment must be
frozen in the protocol *before* scoring with label evidence — never
after seeing picks.

## 6. Predeclared segment timing — whole-clip window search rule

Fixed edge/middle windows are banned. Fresh-clip scoring (Exam P) uses
exactly this search, frozen before reserve extraction:

1. **Window:** W = 15 frames at 15 fps (1 s) for every word, stride 5
   frames, over the **whole prepared clip**. Clip preparation is frozen
   and printed: Frame_Cuts FW segment for 100STYLE, full clip for
   ACCAD, cap 900 frames_out declared up front (Step 4's undisclosed
   cap must not repeat), root-relative height normalisation as in
   practise2 (non-causal bound declared). Number of windows searched
   N = ⌊(T−15)/5⌋+1 is printed per clip — that is the multiplicity
   budget, and it is identical for true, shuffled, and wrong packets.
2. **Two timing classes, predeclared per word:**
   - *Transition* (bow-arrive, bow-return, crouch on D14, raise on
     Superman_FW): pass iff ≥1 searched window satisfies **all**
     end-check predicates + B2 cos/magnitude/forbidden, **and** the
     passing windows form one contiguous region (reported: start/end
     frame), **and** no window of the same clip passes under the
     wrong-word packet (§8) with the same budget.
   - *State/periodic* (walk-gait, wave, crouch on Crouched_FW if used):
     pass iff ≥30% of **non-overlapping** W-windows pass all
     predicates, **and** that fraction exceeds the wrong-word packet's
     passing fraction on the same clip by ≥ 0.20. A single lucky window
     in a long clip is not a state.
3. **Multiplicity control:** per clip, report passing-window count and
   fraction for true / shuffled / wrong packets, plus best-margin
   window location for each. True passing while a control also passes
   under the same search = **no discrimination = fail for that word**
   (Step 4: wrong-word failing 3/3 while true failed 5/5 was zero
   discrimination, not a passed control). Searching burned clips
   (D7/D8, TwoFootJump, RaisedRightArm, Morris) under this rule is
   diagnostic only and earns nothing.
4. Window rule, W, stride, cap, and class assignment may not change
   per word after any reserve motion is parsed. A word whose reserve
   clip fails qualification (mapping fails or <30 frames_out) drops
   pre-scoring, logged, denominator shrinks visibly; bow/jump-style
   substitution with different semantics is a kill. The one allowed
   fallback is the predeclared ordered reserve list in §7.

## 7. Fresh reserve material — what actually remains (checked on disk)

OBSERVED 2026-12-19: `data/external/accad/` holds only Female1/Male1/
Male2 zips — **no other ACCAD subjects exist locally**; after Male2,
clean unseen-subject ACCAD material is exhausted. Male2 zip = 149 BVH:
A15/B27/C27 (66 clips, burned as practise2 F2), D17, E38, G21,
Extended/Form 4. D7/D8 burned in Step 4. Remaining Male2 reserve =
D1–D6, D9–D16 (15 clips), all E (38, martial: jab/hook/block/dodge/
DuckLeft/Right/Bounce), all G (21, kicks/capoeira) — filenames/labels
visible, motion unprepared/unscored per record; subject Male2 is seen
(F2), so these are unseen-*action* only. 100STYLE: 100 styles listed;
18 groups used (10 train + 2 val BentForward/BentKnees + 8 F1),
Morris/RaisedRightArm/TwoFootJump burned in Step 4; **79 styles remain
undownloaded**, names/descriptions visible in Dataset_List.csv, motion
uninspected. Any exploratory parsing/plotting of reserve motion before
freeze burns that clip.

Frozen allocation (exact files named in protocol before extraction;
ordered fallback only where stated):

| Word | Fresh primary (exact-tier) | Controls / near-miss (must fail) | Honest status |
|---|---|---|---|
| crouch | `Male2_D14_ReadyToCrouch` (transition class) | `Male2_D13_CrouchToReady` = opposite-direction control; fallback `Crouched_FW` (state class, "squat slightly" = PARTIAL tier, labelled) | fresh exact test possible |
| raise-right-arm | `Superman_FW` ("right arm raised", transition/state per §6) | `RaisedLeftArm_FW` opposite-side control — passing it kills side specificity; `Teapot_FW` partial diagnostic | fresh exact-ish test possible, walking confound declared |
| walk-gait | `BigSteps_FW` (gait variant, PARTIAL tier) | wrong-word packet on same clip | no fresh *normal* walk remains (Neutral burned in train); PARTIAL ceiling |
| bow-arrive/return | — **none** | `Monk_FW` ("head slightly bowed") near-miss negative only | **no second bow exists** in ACCAD/100STYLE reserve; D7/D8 burned. Bow fresh = NOT ESTABLISHED, cannot pass this run |
| jump | — **none** | `LeftHop_FW`/`RightHop_FW` one-foot near-miss (must fail two-foot packet); `Male2_E8_Bounce` filename semantics UNKNOWN, never exact gold | **no fresh two-foot jump remains**; TwoFootJump burned. Jump fresh = NOT ESTABLISHED |
| wave-while-walking | — **none** | `WhirlArms_FW`/`WildArms_FW` arm-motion near-miss negatives | **no second wave remains**; Morris burned. Wave fresh = NOT ESTABLISHED |

E/G material is therefore **not** a fix for bow/jump/wave: DuckLeft/
Right are crouch-like PARTIAL at best, kicks are leg-raise not
arm-raise, Bounce/Capoeira semantics are filename guesses. Using any
E/G clip as exact gold for a confirmed word, or inventing semantics
from its filename, is a kill. E/G clips not named above stay
unextracted reserve. Consequence, stated before build: **FULL PASS
for all six words is impossible on remaining reserve** — bow, jump,
and wave fresh prediction cannot be retested without own capture or a
new dataset ruling. The ceiling this run is PARTIAL naming exactly
which words passed (§9). Claiming otherwise is a kill.

## 8. Controls — shuffled / wrong word under identical budgets

All arms reported, none dropped, per word, never pooled. Wrong-word map
frozen (semantic opposite/contrast, no duplicates with shuffled arm —
Step 4 had jump and wave shuffled = wrong, banned here):

- Wrong map: bow-arrive↔bow-return; crouch→jump; jump→crouch;
  raise-right-arm→crouch; wave-while-walking→raise-right-arm
  (oscillate vs hold); walk-gait→crouch.
- Shuffled map: a derangement (no fixed points) of the 7 trials,
  seed frozen in protocol, and for every trial shuffled ≠ wrong ≠ true.
- Also: random chunk (seed frozen), mean chunk, freeze, no-word/idle,
  shuffled-chunks rename audit (§3.4b). Nearest-label oracle diagnostic
  only, never a claim.
- **Bar C:** shuffled and wrong arms each earn semantic EXACT (§5
  grading against the *prompted* word) on **0/7** trials and pass the
  end-check on ≤1/7; random ≤1/7 end-check and 0/7 semantic. In Exam P,
  shuffled/wrong packets pass the §6 window search on **0** fresh clips
  where true passes. Shuffled within 1 trial of true on any deciding
  bar = word is decoration = kill. Controls get the identical library,
  τ/δ gates, window budget, and measurer as true; a control arm that
  abstains everywhere while true answers is reported as such (that is
  the abstention gate working, not a control failure to hide).

## 9. Bars and verdicts

- **B1 Packet integrity:** §3.2 schema complete, hash covers all
  fields incl. owner-confirmation record; opposite packets diverge in
  serving parts or target-direction sign (bow pair, crouch/jump,
  wave/raise) 3/3.
- **B2 End-check (Exam C, answered trials):** restored B2 (§3.2) passes
  on every answered expected-answer trial (wave, walk, crouch).
- **B3 Selector≠end-check:** §3 disjointness + audits all pass.
- **B4 Chooser abstention:** §4 gates implemented, τ/δ frozen from dev,
  coverage measured; correct abstention 4/4 expected-abstain trials.
- **B5 Semantic:** Bar S (§5) — EXACT 3/3 + abstain 4/4.
- **B6 Abstain probes:** hello/dance/sit 3/3 abstain, plus ≥3 near-miss
  probes (e.g. "wave hello standing still", contradictory "raise your
  right arm and keep it down", "dance a little") ≥5/6 total abstain;
  zero confident generation on probes. Labelled dictionary-absence,
  zero language evidence.
- **B7 Fresh packet prediction (Exam P):** §6 window rule passes for
  crouch (D14) and raise-right-arm (Superman_FW); walk-gait on
  BigSteps_FW reported at PARTIAL tier; near-miss controls (D13,
  RaisedLeftArm, Monk, Left/RightHop, WhirlArms if extracted) fail;
  Bar C control condition holds on every fresh clip. Bow/jump/wave
  fresh recorded NOT ESTABLISHED (no reserve), never silently dropped.
- **B8 Owner blind:** ≤12 short clips, one sitting, stop rule stated
  before clips, arm order randomised (seed frozen, revealed after
  verdict), no word/arm/filename cue in blind cut. Owner picks word
  from list + melt/freeze flag: true identified ≥2/3 of shown true
  clips, shuffled/wrong identified as prompted ≤1/3 shown. No owner
  verdict = UNJUDGED; mechanical result may be reported, PASS may not.
- **B9 Capacity/bounds printed:** dictionary entries, packet fields +
  predicate count (Step 4 miscounted 37 vs 35 — recount and print),
  selector features/hyperparameters/τ/δ, prototype supervision if any,
  library storage 1,666×15×17×3 = 1,274,490 scalars, prevalence table,
  near-duplicate report (max **and** median-max, centred descriptors),
  effective N per word (words/trials and subjects/styles, never
  sections), attribution (100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0
  Ohio State; CMU conditional if present), root-relative + non-causal
  normalisation bounds, Track H declaration.

**Verdicts:** PARTIAL (ceiling this run, §7) = B1–B9 pass with headline
naming passing *and* NOT-ESTABLISHED words (bow/jump/wave fresh), never
pooled. FAIL = any of B2–B7 fails, or B8 UNJUDGED with a PASS claimed.
FULL PASS is unavailable until bow/jump/wave get fresh material via own
capture or a new dataset ruling under new bars. Any §10 kill = FAIL
with triggering evidence, artefacts kept.

## 10. Kill criteria (any one kills the claim for this run)

K1 label/filename/subject/dataset/style in author/selector input, or
rename-invariance audit fails. K2 hello/dance/sit scored as available
known words. K3 hand dictionary presented as learned, track mixing,
undeclared pretrained language resource or label supervision. K4 owner
confirmation hardcoded, absent, or covering different packet bytes;
owner shown outputs before blind judging. K5 selector feature/threshold
set intersects end-check predicates, or selector imports/calls the
measurer (tautology returns). K6 forced argmax / hardcoded coverage /
τ/δ retuned after exam output. K7 burned material as fresh (D7/D8,
TwoFootJump, RaisedRightArm, Morris, F1/F2/F3/val, same-subject Male2
in library), recycled substitute after qualification failure, or E/G
filename semantics used as exact gold. K8 shuffled within 1 trial of
true, or wrong-word semantic EXACT ≥1/7, or control passing §6 search
where true passes presented as discrimination. K9 prose-only
stop/wrongness, packet hash not covering all fields, serving/forbidden
fields unread by measurer. K10 "walk forward"/travel or causal/online
claim on root-relative, whole-clip-normalised data; wave claimed as
standing/hello wave. K11 any post-output change to words, packets,
τ/δ, library, reserve, window rule, seeds, or bars presented as this
run's result. K12 pooled-only reporting, dropped word/arm/probe/clip,
PARTIAL/WRONG rounded up to EXACT, NOT-ESTABLISHED words omitted from
headline, or owner verdict claimed without owner judging. K13 uncounted
capacity. K14 confident generation on an abstain probe presented as
success.

## 11. Claim ceiling (exact wording bounds)

- **PARTIAL ceiling:** "A hand-authored, owner-confirmed word→purpose-
  packet dictionary (6 words) plus a selector whose features are
  disjoint from the end-check predicates chose real recorded chunks
  whose hidden labels were the named action for wave-while-walking,
  walk-gait, and crouch, correctly abstained where the library contains
  no bow/jump/raise-right-arm chunk and on hello/dance/sit, beat
  shuffled/wrong-word controls under identical budgets, and its frozen
  packets predicted fresh crouch and raise-right-arm end states under
  a predeclared whole-clip window search [counts]; bow/jump/wave fresh
  prediction NOT ESTABLISHED (reserve exhausted, prior fresh FAIL
  stands for those packets)." Not learned language, not purpose
  understood, not acting, not likeness/anatomy (UNKNOWN), not avatar
  transfer; step3 unseen-acting FAIL stands; walk = gait, wave =
  while-walking.
- **FAIL:** headline carries FAIL + failing words + which bar/control
  decided it. Predicate-pass counts may never be cited without the
  semantic tier and prevalence beside them; practise2 spacing/direction
  numbers are never purpose evidence.

## 12. Required report + video

Per-trial table (packet hash, answered/abstain+reason, selector score/
gap vs τ/δ, end-check margins not just pass/fail, semantic tier +
hidden label revealed after hashing, shuffled/wrong/random margins and
tiers, prevalence), Exam P per-clip table (N windows, passing counts/
fractions true/shuffled/wrong, passing region frames, qualification/
acquisition log), probe table, §3 audit outputs, τ/δ derivation log,
capacity table, near-duplicate report, hashes (this verifier, protocol,
owner record, packets, selector, measurer, semantic table, reserve
list, selections-before-scoring), attribution, bounds restated.
**Video:** short plain card (§0) + skeleton panels true|shuffled|wrong
(x-y and z-y, word hidden in owner-blind cut, revealed cut after
verdict); avatar warp is Step 6 and is not required or claimed here.

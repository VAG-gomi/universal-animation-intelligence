# VERIFIER — UAI Step 4 purpose/language (pre-registered, before build/scoring)

Status: **FROZEN AT WRITING.** Verifier role only; nothing built,
trained, downloaded, prepared, or scored by this document. Builder
protocol must hash this file + its own protocol + word list + gold
packets + control seeds **before** acquiring/preparing any fresh exam
material (§5) or seeing any Step-4 output. Any bar/word/packet/
threshold change after an exam output or metric exists burns the
exam material named in §5; a new attempt needs new bars first and
fresh material again. Governing docs: `docs/AI_ENGINEERING_ORDER.md`
Step 4 (word → PurposePacket or Unknown; opposite diverge,
paraphrase converge, outside-library abstain), `docs/ONE_CONCEPT.md`
(purpose selects/checks, real chunks supply direction; smallest
test: true vs shuffled vs wrong word, owner blind, mechanical end
check, abstain probes).

## 0. Short plain card (owner-readable, video card text)

> Step 4: can a word become a target body state?
> Word → purpose packet (where body must arrive, which parts
> serve, when to stop, what counts as wrong) or "I don't know".
> Then real practised chunks are chosen to serve it — never invented.
> Exam: true word vs shuffled word vs wrong word, owner blind.
> Hello has no recorded movement yet, so she must say don't-know.
> Passing is not acting, not her likeness. Owner eye decides.

## 1. Where we stand (OBSERVED, bounds carried)

- Newborn PURPOSE core: reach-the-mark PASS bounded/provisional
  (true .85, opposite-shuffled .00, abstain 12/80) = goal-conditioned
  retrieval + warp endpoint sign control only. Owner blind goal-ID
  still owed, eye UNJUDGED, packet owner-confirmation was hardcoded
  in the runner (reviewer downgrade) — that defect must not repeat.
- Clean practise2: **FAIL 1/3 fresh exams kept** (F1 PASS; F2 fail
  B6 per-clip; F3 fail B1 MAE/freeze .916 > .90). Spacing
  .906/.914/.909, direction cos .451/.405/.385: amount+direction
  learned, bounded. **F1–F3 are burned: no tuning, no rescore, no
  reuse as fresh exam.** The practise2 model has **no word input,
  no label input, root excluded** — it cannot be claimed to
  understand words, and feeding it a word makes a new model needing
  its own bars. Step3 unseen-acting FAIL stands; likeness/anatomy
  UNKNOWN.
- Current `PurposePacket` (contracts.py) carries only lead_part +
  2-D target_disp + timing_steps + stop/wrongness prose, and its
  hash omits owner_test/confirmed_by_owner. `author_purpose` is a
  hand dictionary (`REACH_WORDS`) with `OUTSIDE_LIBRARY =
  {dance, jump, hello, bow, …}` hardcoded. Repeating 2-D reach with
  new word names is **not Step-4 progress** (§3, K9).

## 2. Label reality check — what words actually exist (verified)

Inspected `examples/clean_data/{manifest,sections}.json` (174 clips,
1,740 sections, 133 labels) and `examples/clean_practise2/
split_manifest.json` (train 1,666 / val 151 / F1 120 / F2 277 /
F3 74; 253 clips) + acquisition log + 100STYLE `Dataset_List.csv`
(100 styles, 18 seen, 82 unseen; names/descriptions visible on
disk, motion of unseen styles uninspected).

| Word | Reality | Step-4 status |
|---|---|---|
| hello | **No label anywhere.** Nearest: `Waving_FW` (train, stochastic, waving *while walking forward*), `D3_ConversationGestures` (train Female1) | **Abstain probe.** Scoring hello as available = kill (K2). Only if owner redefines hello = wave-while-walking and confirms that packet in his words may it move to known-word, hand-track ceiling, mismatch declared in every claim |
| bow | No prepared clip. **Reserve exists:** ACCAD Male2 non-primary `D7_WalkToBow`, `D8_BowToReady` — filename-inventoried, unprepared/uninspected/unscored (acquisition log). Composite halves: arrive-bowed / return-from-bowed; neither alone is bow-hold-return | Fresh exam word (§5), packet = arrive-bowed (D7) and return (D8) scored separately; full bow-hold-return only if composition is predeclared and seam-checked, else abstain on the full phrase |
| wave | `Waving_FW` train/seen (locomotion style, not standing wave); unseen `Morris` = "swing hands side to side as if waving hankies, bouncy" (description visible) | Known word with declared mismatch (wave-while-walking); Morris = fresh target reference only, never library |
| walk | Abundant (58 train clips ACCAD walk family + 100STYLE FW styles) **but root-relative, root excluded**: forward travel is unmeasurable in current representation | Score as **walk-gait** (leg-swing cycle) and rename in every claim, or add a root channel under new bars. Claiming "walk forward" on root-relative data = kill (K10) |
| jump | Train only composites `RunToJumpToWalk`/`Run2JumpToWalk`; unseen style `TwoFootJump` ("feet together and jump") | Fresh exam word (§5); ankles-vs-hips rise + landing return is the measurable target (root-relative bound declared) |
| dance, sit, fly, sing | No labels (Morris/LawnMower are dance-*like*, not dance) | Abstain probes |
| crouch, stand/still, lie, sway, look-around, pick-up-box, lift-box | Train labels exist (ACCAD A-family, Female1/Male1) | Known words, library-servable |
| raise-right/left-arm, look-up, lean-left/right, tiptoe, kick, punch | Unseen 100STYLE styles (`RaisedRightArm`, `LookUp`, `LeanLeft/Right`, `Tiptoe`, `Kick`, `Punch`…); train library has partial servers (Waving/Elated arms, LookAround, Crouch) | Fresh target references + opposite pairs. **Trap:** `LeanLeft` description says "tilted right" and vice versa — gold packet must follow measured motion/owner meaning, never the filename (§4 L1) |
| CMU clips | Label `unknown` (one `walk`), conditional licence | **Never purpose exam material** — no label, no word. Library use only with conditional bound; derived data never redistributed |

Effective N is **words/trials and subjects/styles, never sections**.
Bow = 1 subject (Male2), jump/wave-style targets = 1 actor
(100STYLE). Pseudo-replication bound travels with every number.

## 3. What must be built (contract, not implementation)

1. **Packet schema v2**, frozen + hash-bound over *all* fields:
   word, start state, target relation/end state (3-D or joint-space,
   not only 2-D screen displacement), serving parts, forbidden
   parts, toward-whom (or UNKNOWN), timing shape, stop condition,
   wrongness — where stop/wrongness are **machine-checkable
   predicates** (thresholds on named joints), not prose only —
   confidence or Unknown-with-reason. Prose-only stop/wrongness =
   decoration (K9).
2. **Two consumers only** (ONE_CONCEPT): author (word → packet |
   Unknown), chooser (packet + chunk library → chunk(s) | Unknown).
   Purpose selects/checks; chunks supply direction/timing/excursion.
   No predictor/organ/gain decides purpose.
3. **Declared track, chosen before freeze, mixing = kill (K3):**
   - **Track H (hand-authored):** packets written by builder,
     **actually confirmed by owner in plain words before generation**
     (hardcoded `confirmed_by_owner=True` = kill, K4). Claim ceiling
     §9-H: executable word→packet→chunk interface. Dictionary
     correctness itself is zero evidence.
   - **Track L (learned):** mapping learned only from train
     word↔chunk pairs; exam words/paraphrases held out of training;
     any pretrained embedding/LLM/language resource declared with
     provenance + capacity, and the claim renamed to include it
     (imported language knowledge is not newborn learning).
     Filename-derived train labels are the supervision — declared.
4. **Library = practise2 train sections only (1,666)** for chunk
   choice. F1/F2/F3/val chunks excluded from the library (burned/
   dev); all Male2 excluded on bow trials (same-subject leak);
   exam-target clips (§5) never in library. Chunk length/composition
   rule (W=15 sections vs longer clip spans, seam rule) predeclared
   once, not per-word after seeing output. Start-state gate declared.
5. **Capacity accounting printed beside every claim:** dictionary
   entries / learned parameters, packet fields, selector features +
   thresholds, and library storage (1,666 sections × 15×17×3 ≈
   1.27M scalars — retrieval capacity, not comparable to the
   27-parameter practise2 model). Uncounted capacity = kill (K5).

## 4. Leakage traps (each needs a named countermeasure + audit)

- **L1 Label in filename:** selector/author inputs must contain no
  clip id, filename, label, subject, dataset, or style name. Chunk
  IDs replaced by random hashes, order shuffled (seed frozen).
  Audits, all must pass: (a) rename-invariance — permuting hidden
  labels/filenames leaves every selection byte-identical;
  (b) input-schema log printed; (c) gold packets written from word
  meaning + owner confirmation, never copied from a target clip's
  measured motion (that is answer-copying; fresh targets are scored
  *against* packets, never used to author them). Style
  names/descriptions were visible at selection — disclosed, and
  selection rule (§5) frozen before motion is inspected.
- **L2 Hand dictionary vs learned:** §3.3. Extending `REACH_WORDS`/
  `OUTSIDE_LIBRARY` with exam words after reading this handoff is
  Track H by definition; presenting it as learned = kill (K3).
  Paraphrase/abstain probes must not be in any dictionary, prompt,
  or training pair (list hashed at freeze; builder attests + grep
  audit over code/config/prompts).
- **L3 Chunk retrieval capacity:** nearest-chunk over 1,666 stored
  sections can memorise its way to any end state the library
  contains. Countermeasures: capacity printed (§3.5); near-duplicate
  report (max/median-max context cosine of each exam target vs
  library, as practise2); same-clip/same-subject exclusions (§3.4);
  random-chunk + mean-chunk controls (§6) so retrieval must beat
  chance selection, not just exist; spacing of an unmodified chunk
  is 1.0 by construction and earns nothing.
- **L4 Burned material:** F1 (8 styles), F2 (Male2 A/B/C), F3 (CMU
  01/17), val styles BentForward/BentKnees, val_accad carve, all
  practise2-scored material: dev/train-library only as §3.4 allows,
  never fresh exam, never threshold-tuned-then-examined. Thresholds
  tuned on train-internal clip-split dev or declared val only.
  Rejected/downloaded CMU subjects stay burned as fresh candidates.
- **L5 Paraphrase/abstain gaming:** paraphrases frozen now (§5),
  one per known word, wording absent from dictionary/training;
  abstain probes include near-misses that a keyword matcher would
  wrongly accept ("wave hello standing still", "bow and return"
  if composition undeclared, "dance a little", contradictory
  "raise your right arm and keep it down", nonsense/empty).
  Abstaining on everything fails coverage (B4); generating on
  probes fails B5/K6. Partial packet allowed only where §2
  predeclares the mismatch (wave-while-walking, walk-gait).
- **L6 Owner/video leakage:** blind video carries no word, arm name,
  filename, or ordering cue; arm order randomised (seed frozen,
  revealed after owner verdict); owner confirms packet *meanings*
  before generation but never sees outputs before blind judging.
  Owner burden cap: ≤12 short clips, one sitting, stop rule stated
  before clips; his stop is final, partial verdict reported as-is.
- **L7 Axis/root traps:** builder documents joint axis convention
  from prepare code before freeze; direction signs in packets use
  that convention; root-relative bound (§2 walk/jump) in every claim.
  Whole-clip height normalisation is non-causal (practise2 bound) —
  no online/causal claim.

## 5. Fresh exam design (only labels that actually exist)

Freeze order: (1) hash this verifier + builder protocol + word/
paraphrase/probe lists + gold packets + seeds; (2) owner confirms
packet meanings (Track H) / training-pair manifest frozen (Track L);
(3) only then acquire/prepare fresh targets; (4) predictions/
selections hashed before any scoring or owner viewing.

**Known words (8, each scored individually, no pooling):**
bow-arrive, bow-return, jump, wave-while-walking, walk-gait,
crouch, stand-still, raise-right-arm. (Lie/look-up/pick-up may be
dev words for threshold tuning, not exam, to keep owner burden low.)
**Paraphrase (1/word, frozen, e.g.):** "bend forward to greet"
(bow-arrive), "come back up from the bow", "both feet leave the
ground and land", "wave your hand while you walk", "walk forward"
→ walk-gait packet with mismatch declared, "squat down low",
"stand still and wait", "lift your right hand up".
**Opposite pairs:** crouch↔stand-still, bow-arrive↔bow-return,
raise-right↔raise-left (left is control-only packet), jump↔crouch.
**Abstain probes (≥6):** hello, dance, sit down, fly, "wave hello
standing still", contradictory probe (§4 L5).
**Fresh targets (gold end-state reference only, never library,
never packet source):** Male2 `D7_WalkToBow` + `D8_BowToReady`
(reserve, CC BY 3.0); 100STYLE unseen `TwoFootJump_FW`,
`RaisedRightArm_FW`, `Morris_FW` (CC BY 4.0) — selected by the
label rule in this section, names/descriptions disclosed as seen,
motion uninspected until after freeze. Qualification: mapping
succeeds + ≥30 frames_out, logged; **if bow or jump fails to
qualify, STOP and report blocked** — no substitute semantics, no
recycled F1/F2 material presented as fresh (K7). Other target
failure: word drops pre-scoring, logged, denominator shrinks
visibly. F1/F2/F3/val material is never a fresh target.

**Two scored exams, claims kept separate:**
- **Exam P (packet prediction):** frozen packet's predicted end
  state vs measured fresh-target end state (bow/jump/raise-right/
  Morris-wave), independent measurer code (not selector code).
- **Exam C (chunk choice):** packet → chosen train-library chunk(s)
  → mechanical end check (§7 B2) + owner blind video ID (§7 B6).
  Bow/jump may legitimately abstain in Exam C if no train chunk
  serves the packet — that is a coverage result, not a fudge:
  abstain counts against B4, and Exam P still scores the packet.

## 6. Arms and controls (all reported, none dropped)

True word · **shuffled word** (derangement of word→packet map, seed
frozen, no fixed points) · **wrong word** (semantic opposite packet,
§5 pairs) · shuffled chunks (packet fixed, chunk order/labels
permuted — must not change selection) · no-word/idle · random chunk
(seed frozen) · mean chunk · freeze. Diagnostic only, never claim:
nearest-label oracle (uses hidden label; upper bound showing what
filename leakage would buy). Shuffled/wrong arms use identical
library, thresholds, and measurer as true.

## 7. Pre-registered bars (all must hold for FULL PASS)

- **B1 Packet integrity:** schema §3.1 complete, hash covers all
  fields, packets frozen before fresh-target preparation; opposite
  packets diverge (serving-part or target-direction sign differs)
  4/4 pairs; paraphrase packets converge (same serving parts +
  direction signs + stop predicate as canonical) ≥7/8.
- **B2 Mechanical end check (Exam C, per answered word):** serving-
  part displacement direction cos ≥0.70 vs packet target vector;
  magnitude ratio in [0.5, 1.5]; forbidden-part mean motion ≤
  serving-part mean motion; stop/return predicate true; composed
  chunks pass seam check (predeclared discontinuity bound).
  True arm passes ≥6/8 words **including at least 2 of
  {bow-arrive, jump, wave}** (core words cannot all fail behind
  easy crouch/stand wins).
- **B3 Controls fail:** shuffled-word and wrong-word arms each fail
  B2's check on ≥75% of answered trials and pass ≤2/8; random-chunk
  passes ≤2/8; shuffled-chunk selection identical to true (L1 audit).
- **B4 Coverage:** true arm answers (packet + chunk, or packet-only
  where Exam C abstain is predeclared legitimate for bow/jump)
  ≥6/8 known words; every abstain named with reason. Coverage and
  accuracy reported separately — abstain is neither pass nor hidden.
- **B5 Abstention:** ≥5/6 probes abstain, **hello and dance must
  abstain** (unless §2 owner redefinition, declared); zero confident
  generation on probes (a packet emitted for a probe = fail here,
  kill if presented as success, K6).
- **B6 Owner blind (video):** ≤12 clips (true/shuffled/wrong subset
  predeclared), owner picks word from list + melt/freeze flag per
  clip: true identified ≥6/8 shown, shuffled/wrong identified as
  the prompted word ≤2/8 shown, no majority melt on true arm.
  **No owner verdict = UNJUDGED**: mechanical result may be reported,
  FULL PASS may not be claimed (owner eye final law).
- **B7 Packet prediction (Exam P):** for bow/jump/raise-right,
  packet target direction cos vs measured fresh-target serving-part
  displacement ≥0.70 and stop predicate true on the fresh target;
  wrong-word packet fails the same check on ≥2/3. Per-word table;
  Morris-wave reported as wave-like reference, bound declared.
- **B8 Capacity/bounds printed:** §3.5 numbers, near-duplicate
  report, effective N per word, licence attribution (100STYLE
  CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State; CMU conditional
  if any CMU chunk in library), root-relative + non-causal
  normalisation bounds, track declaration (H or L).

**Verdicts:** FULL PASS = B1–B8 all pass. PARTIAL = B1,B3,B5,B8
pass and B2/B6/B7 pass on a named subset — headline names the
passing *and* failing words, never pooled. FAIL otherwise.
Any §8 kill = FAIL with triggering evidence, artefacts kept.

## 8. Kill criteria (any one kills the claim for this run)

K1 label/filename/subject/dataset in author/selector input, or
rename-invariance audit fails. K2 hello/dance/sit scored as
available known words without §2 owner redefinition. K3 hand
dictionary presented as learned, track mixing, undeclared
pretrained language resource. K4 owner confirmation hardcoded/
absent on Track H, or owner shown outputs before blind judging.
K5 uncounted capacity (dictionary/params/library/thresholds).
K6 confident generation on abstain probe presented as success.
K7 burned F1–F3/val material, exam target, or same-subject Male2
chunk used as fresh/library in violation of §3.4/§5; recycled
substitute after qualification failure. K8 shuffled arm within
1 word of true on B2, or wrong-word passes B2 on ≥half its trials
(word is decoration). K9 prose-only stop/wrongness, 2-D-only packet
relabelled as Step 4, or packet hash not covering all fields.
K10 "walk forward"/travel or causal/online claim on root-relative,
whole-clip-normalised data. K11 any post-output change to words,
packets, thresholds, library, seeds, or bars presented as this
run's result. K12 pooled-only reporting, dropped word/arm/probe,
or owner verdict claimed without owner judging.

## 9. Claim ceiling (exact wording bounds)

- **Track H FULL PASS:** "A hand-authored, owner-confirmed
  word→purpose-packet dictionary (N entries) plus chunk retrieval
  over 1,666 practised sections selected real recorded chunks whose
  measured end states satisfied the frozen packets for [words],
  beat shuffled/wrong-word controls, abstained on hello/dance and
  other outside-library probes, and was identified blind by the
  owner [counts]." Not learned language, not purpose understood,
  not acting, not likeness/anatomy (UNKNOWN), not avatar transfer;
  step3 unseen-acting FAIL stands; walk = gait only; wave =
  while-walking only.
- **Track L FULL PASS:** as above, replacing first clause with
  "A mapping learned only from [N] train word↔chunk pairs
  ([declared resources]) generalised to held-out words/paraphrases
  [counts]…" — paraphrase success on 8 words is not language
  understanding and must not be worded as such.
- **PARTIAL/FAIL:** headline carries FAIL/PARTIAL + failing words +
  which control or bar decided it. A practise2 spacing/direction
  number may never be cited as purpose evidence.

## 10. Required report + video

Per-word table (packet hash, answered/abstain+reason, B2 margins not
just pass/fail, shuffled/wrong/random margins, Exam P cos where
applicable, owner pick), paraphrase + probe tables, L1 audit
results, capacity table, near-duplicate report, qualification/
acquisition log for fresh targets, hashes (this verifier, protocol,
word lists, packets, selections-before-scoring), attribution,
bounds restated. **Video:** short plain card (§0 text) + skeleton
panels true|shuffled|wrong (x-y and z-y projections, word hidden in
owner-blind cut, revealed cut after verdict); avatar warp is Step 6
construction and is not required or claimed here — if shown, melt
flag is owner-judged and identity observer is never a gate.

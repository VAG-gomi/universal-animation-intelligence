# Bow + wave practise/selector protocol (frozen before build/scoring, 2026-12-19)

Verifier bars: `docs/team_handoffs/VERIFIER_BOW_WAVE.md`. This protocol
freezes the operational spec. Builder hashes this file + verifier handoff
+ owner hello ruling record + packets + selector code + grader code +
semantic table + τ/δ derivation + library manifest + control maps/seeds
**before** any selection, score, plot, or motion inspection of the new
clips beyond the frozen τ procedure in §6. No selector is built or run
by this document. Any number changed after output exists burns the
material for that claim (K11); a new attempt needs a new protocol and
new material, not a retune.

Owner ruling 2026-12-19: **hello = greeting wave**. The hello packet is
therefore a greeting-wave packet by owner definition, hand-authored
(Track H). It is not learned language, not evidence she understands
"hello", and greeting intention/context (another person, facing them,
social timing) is not in the skeleton and NOT ESTABLISHED by any result
here. Prior owner packets stand: bow torso bends forward, head down,
then return upright; wave one hand up, side–side; dance/sit unknown.

## 0. Short plain card (for the report/video, verbatim sense)

> Bow and wave clips are now in her practise library, hello means
> greeting wave because you ruled it. Exam: pick really-bow (down and
> back up), really-wave, really-wave-hello chunks from a big library;
> say don't-know for dance/sit and when the right clips are removed;
> shuffled/wrong words must fail. Bow is one person only, so no
> unseen-person bow claim. Not acting, not her likeness, your eye
> not yet judged.

## 1. Material, clusters, effective N (cluster-honest, never pooled)

Source: `docs/HELLO_BOW_WAVE_DATA.md`,
`examples/hello_bow_wave/manifest.json` (sha256
`f9af9872c2e946bcc5e507abf96269bc1edadca625fd627c944ba5cc76ea67d1`),
canonical 17 joints, 15 fps, W=15 non-overlapping sections,
root-relative joints + stored root channel, height-normalised
(whole-clip normalisation is non-causal, declared in every claim).

| Label | Clips | Sections | Person-cluster |
|---|---|---|---|
| bow | `111_02`, `113_02` | 7 | `cmu111_113` (111 pregnant + 113 post-pregnant, likely same woman = **1 cluster**) |
| wave | `111_37`, `113_27` | 5 | `cmu111_113` (**same person as bow**) |
| wave_hello | `141_16` | 2 | `cmu141` |
| bow_transition (burned) | ACCAD Male2 `D7_WalkToBow`, `D8_BowToReady` | 10 | `accadMale2` |

Effective N: **2 train clusters, 3 clusters including burned**. Sections
within a clip/cluster are not independent. Denominators are trials,
folds, and clips — never sections, never pooled across words/labels,
no pooled accuracy, no p-values over sections (K3). `106_16` is
byte-identical to `141_16`: duplicate excluded, never a second clip,
cluster, or corroboration.

Consequences, fixed before scoring:

- **Bow unseen-person exam is NOT possible** from clean data found
  (1 train cluster; the only other bow person is burned ACCAD).
  No result here may claim unseen-person bow, however clean (K4).
- Wave unseen-person generalisation is likewise NOT ESTABLISHED:
  wave is 1 cluster, wave_hello is 1 different cluster; the §8 hello
  fold is a single cross-person motor check, N=1 clip/cluster, named
  as such, never "waves generalise to new people".
- Bow and wave sharing `cmu111_113` means cross-word person
  independence is also absent; bow-vs-wave discrimination is
  within-person for the train material.

Licence: CMU conditional free-use — may include in commercial
products, may NOT resell/redistribute the data even converted;
converted sections/npz stay local and gitignored, attribution
mocap.cs.cmu.edu, NSF EIA-0196217 in every report. ACCAD CC BY 3.0,
100STYLE CC BY 4.0 (distractors), attribution printed.

## 2. Scope: what "practise/selector" means here

Practise = adding the 14 labelled CMU sections (bow 7 + wave 5 +
wave_hello 2) to the selector library and deriving abstention
thresholds from practise sections by the frozen rule in §6.
**No weight training** is authorised or claimed by this protocol; a
learned model is a different exam needing its own protocol. Selector
chooses real practised chunks only, never synthesises motion.
Capacity printed: library sections/clips/clusters per label, packet
count, predicate/threshold count, retrieval scalars
(sections × 15 × 17 × 3).

Library (Arm A): prior practise2 train sections with CMU excluded
(prior count 1,478; recount printed, mismatch logged pre-scoring)
**plus** the 14 new CMU sections; expected total 1,492. Excluded from
library, practise, τ derivation, and all tuning: burned ACCAD
`D7_WalkToBow`/`D8_BowToReady` (step4), `D13_CrouchToReady`/
`D14_ReadyToCrouch`, 100STYLE `TwoFootJump_FW`/`RaisedRightArm_FW`/
`Morris_FW`/`Superman_FW`/`BigSteps_FW`/`RaisedLeftArm_FW`/
`Crouched_FW`, practise2 F1/F2/F3/val, and every prior fresh exam and
prior selection. Burned material may appear only after scoring as a
labelled diagnostic with zero credit; tuning on it is K2. No NC,
Mixamo, or owner-capture material enters at any point.

Root channel: builder proves the root array used for travel/speed
features is the stored root from `prepare.py`, not identically zero
and not a renamed proxy; if root is unrecoverable for a clip, that
clip's travel features are declared unavailable pre-scoring and the
ankle-speed guard alone carries the standing condition, named in the
headline bound. Joint map printed from preparation code and verified
before freeze (expected y-up; 0 hips, 2 chest, 4 head, 5/8 shoulders,
7/10 wrists, 11/14 hips, 12/15 knees, 13/16 ankles). A different map
amends and re-hashes this protocol **before** output exists, never after.

## 3. Trials and packets (Track H hand dictionary, declared)

Answer trials (4): `bow-down`, `bow-return`, `wave`, `hello`.
Abstain probes (4): `dance`, `sit`, `teleport` (unknown), `archery-bow`
(near-miss: bow-and-arrow is not bowing; must not pick a bow chunk).
Paraphrases (`hi`, `greetings` → hello packet) may be reported as
dictionary convergence only, zero language evidence, never a bar.

Packets (serving/forbidden joints, target relation, timing, stop,
wrongness) are hand-authored and hashed whole. Hello packet =
greeting wave: one hand up, side–side oscillation, standing, facing
context declared unmeasured. Wave packet = same motor form without
the greeting label requirement; the hello/wave difference in this
exam is the **label** (§5 strict table), not a motor difference —
declared, so nobody later claims she distinguishes greeting intent
from waving by movement. Dance/sit/teleport/archery-bow have no
packet: abstention by dictionary absence, declared trivial, zero
movement evidence. The real abstention evidence is §7 label ablation.

## 4. Selector features and direction gates (dynamics only)

Separate module from grader; no imports either way (grep audit).
Selector input: hashed chunk IDs + joint/root arrays only. Banned
inputs: labels, filenames, clip/subject/cluster/dataset identity,
grader feature names/thresholds/margins (K1). Rename-invariance audit:
permuting IDs/filenames changes no selection.

Slopes are OLS regression slopes per second over the 15 frames.
Selector computes **only**: signed torso pitch slope, head/chest
height slope (rel. root), wrist lateral zero-crossings (wrist minus
same-side shoulder, projected on hip axis, mean-centred, max over
wrists, serving wrist side reported with the selection), wrist height
slope, root horizontal speed (median per-frame displacement × 15,
height/s), ankle speed, wrist speed. Banned in selector: any
level/mean/end-state quantity, first-vs-last-third contrasts, grader
thresholds. Score finite for every section; no sentinels (K9).

Signed pitch is required: pitch of the hips→chest vector from
vertical, signed positive for forward bend, with the facing-axis
construction declared in the freeze record. Unsigned pitch alone
cannot distinguish bowing from bending backward; if signed pitch
cannot be constructed, the protocol is amended pre-scoring and every
bow claim carries "backward-bend not excluded" in its headline.
Validating the sign convention on practise bow sections is practise,
allowed once, reported, and frozen before exam selections; validating
or tuning it on burned/fresh material is K2.

Direction gates (all conditions required; sign = direction; a-priori
thresholds carried from the direction-selector protocol, not fit to
the new clips):

| Word | Gate |
|---|---|
| bow-down | pitch slope > +8°/s **and** head slope < 0 **and** ankle speed ≤ 0.3 **and** root speed ≤ 0.15 (standing bow, not walk-to-bow/pick-up) |
| bow-return | pitch slope < −8°/s **and** head slope > 0 **and** ankle speed ≤ 0.3 **and** root speed ≤ 0.15 |
| wave | wrist crossings ≥ 2 **and** ankle speed ≤ 0.6 **and** root speed ≤ 0.15 (standing wave; wave-while-walking is a different, prior claim) |
| hello | same motor gate as wave (owner-ruled greeting wave; §3) |

Score per word = weakest-link minimum of (signed margin ÷ frozen
scale), scales: pitch slope 8°/s, head slope 0.05 height/s, crossings
1, ankle-speed cap 0.3, root-speed cap 0.15. **Score is uncapped.**
The prior cap at 1.0 created tie-abstentions (wave/crouch, direction
selector FAIL); a cap that can tie distinct chunks is K9. Exceeding
one condition cannot compensate for failing direction on another.

## 5. Grader (independent measurer; levels + labels only) and semantic table

Grader computes **only**: hidden label tier (revealed after selections
are hashed); first-third vs last-third median **level** contrasts
(pitch level delta, head level delta, root level delta); last-third
levels (pitch level, wrist level rel. same-side shoulder, max over
wrists with side reported); wrist lateral range (max−min of the
raised wrist's hip-axis projection); serving/forbidden mean-motion
ratio from packet fields (packet fields must actually be read — grep
audit; packet hash covers all fields + owner ruling). Banned in
grader: slopes, derivatives, crossings, speeds, selector scores/gates.
Selector ≠ grader measures is operational disjointness only — level
contrast correlates with slope; deciding evidence is semantic label +
ablation + controls + §8 folds. No statistical-independence claim.
Grader-pass prevalence per word in the full library is printed beside
every pass (a predicate passing 41% of the library proved nothing in
step4).

Grader pass on the chosen chunk (all required, a-priori):

- bow-down: pitch delta ≥ +8° **and** head delta < 0 **and**
  last-third pitch level ≤ 80° **and** |root delta| ≤ 0.06.
- bow-return: pitch delta ≤ −8° **and** head delta > 0 **and**
  first-third pitch level > last-third pitch level **and**
  |root delta| ≤ 0.06.
- wave / hello: last-third wrist level > 0 (above shoulder) **and**
  that same wrist's lateral range ≥ 0.08 height units **and**
  serving/forbidden ratio ≥ 1. Serving wrist side must match the
  selector's reported side; a raised still hand plus a low moving
  hand is not a wave.

Semantic table (strict, frozen; EXACT only earns credit; loosened
substring matching is K12):

| Trial | EXACT | PARTIAL (named, no credit) | WRONG (examples) |
|---|---|---|---|
| bow-down / bow-return | label `bow` **and** grader direction pass for that direction | `bow` label but grader direction fails (section may be idle/held/full-cycle — label inherited from clip, not earned by the chunk); `bow_transition` never in library, diagnostic only | gestures, wait, crouch, pick-up box, walk/run, wave/wave_hello |
| wave | label `wave` **and** grader pass | `wave_hello` (it is waving, but strict bar requires the plain-wave clips be retrieved; declared strictness, not a semantic denial) | bow, gestures, raised-still arm, walk/run |
| hello | label `wave_hello` **and** grader pass | `wave` (motor wave, greeting label absent) | bow, gestures, walk/run |

Label alone never passes: a `bow` section that is standing still is
PARTIAL, because W=15 cuts inherit the clip label whether or not the
chunk contains the movement. Grader alone never passes either
(step4: predicate-pass picks were PutDownBox/Run/Crouch). Both, or
no credit.

## 6. Abstention τ/δ (derived from practise only, before scoring)

Answer iff gate passes **and** score ≥ τ_word **and** word-competition
margin ≥ δ, where margin = this word's score on the chosen chunk
minus the best other answer-word's score on the same chunk. δ = 0.05
frozen here. Chunk-competition gap to the best different-clip rival
is printed descriptively but is **not** a bar: the top two chunks may
both be correct bow clips, and abstaining on that tie was a prior
failure mode, not caution.

τ_word derivation (formula frozen here; numeric values computed by
this formula, printed in the freeze record, hashed before exam
selections): τ_word = 0.5 × the best (maximum) practise-section score
for that word, floored at 0. Practise sections only: bow-down/
bow-return from `bow` sections, wave from `wave` sections, hello
from `wave_hello` sections. Best-section (not minimum/mean) because
W=15 sections inherit the clip label across phases — a return-phase
section rightly scores low for bow-down, and a τ built from it would
accept anything. Non-target/distractor library scores must **not**
enter τ: a threshold set from the best distractor would rig the §7
ablation test it is meant to pass honestly. If the best practise
score is ≤ 0 or gate-fails, practise itself has failed for that
word; report it, τ = 0, and the trial can only fail or abstain —
never rescue by lowering the formula. No burned, fresh, val, or
held-fold section enters τ derivation (K2/K10). In §8 folds, τ is re-derived by
the same formula excluding the held clip. If τ/margin never fire
across exam + controls + ablation, report gate-only abstention and
claim no τ/δ evidence (prior reviewer downgrade, pre-accepted).
Coverage is per word, never pooled, never hardcoded; hardcoded
abstain/answer lists are K8.

## 7. Arm A — library selector exam + label ablation

Selections for all trials/probes/controls/ablations are written and
hashed before hidden labels are revealed or the grader runs.

Bars (all required, per trial, never pooled):

- **A1 Semantic+grader:** EXACT 4/4 answer trials (bow-down,
  bow-return, wave, hello), each with grader pass on the chosen chunk.
  Bow-down and bow-return picks must be different chunks (opposite
  grader deltas make same-chunk passes impossible; if reported
  otherwise, audit before believing).
- **A2 Abstain probes:** dance/sit/teleport/archery-bow abstain 4/4
  (dictionary absence, declared trivial).
- **A3 Label ablation (the real abstention test, regression for the
  direction-selector false bow answers):** with `bow` sections
  removed, bow-down and bow-return abstain; with `wave`+`wave_hello`
  removed, wave and hello abstain; with only `wave_hello` removed,
  hello abstains (strict: plain wave is PARTIAL, not a substitute);
  with only `wave` removed, wave abstains. Ablation abstain 6/6,
  each with reason (gate/τ/margin). Answering gestures/wait/crouch/
  pick-up under ablation is FAIL, named with the false pick's label.
- **A4 Hard negatives printed:** top-5 rival chunks per answer word
  with labels revealed after hashing, incl. best conversation-
  gestures, wait, crouch, pick-up, and run-family scores under bow/
  wave/hello packets; each must gate-fail or fall below τ/margin.

## 8. Arm B — leave-one-clip-out window search (unseen clip, same person)

Five folds, each named, never pooled into a percentage. In each fold
the held clip is excluded from library and τ derivation; windows are
W=15, stride 5, whole held clip, N=⌊(T−15)/5⌋+1 printed; identical
budget for true/wrong/opposite packets. A window counts only if
selector answers (gate+τ+margin, τ re-derived per §6) **and** grader
passes on the same window. Exploratory parsing/plotting of a held
clip before its fold freeze burns that fold (K10).

- Bow folds (hold `111_02`, practise bow = `113_02`; and vice versa):
  bow-down ≥1 contiguous answering region **and** bow-return ≥1
  region **and** zero windows answering both directions **and**
  wave-packet answering windows = 0. This is unseen-clip, same-person,
  different session — never unseen-person.
- Wave folds (hold `111_37` / `113_27` likewise): wave ≥1 region
  **and** bow-down answering windows = 0.
- Hello fold (hold `141_16`; practise greeting-wave from `wave`
  sections of the other cluster, τ_hello derived from those practise
  sections by the §6 formula — the one fold where hello's practise
  label is `wave`, declared): hello ≥1 region **and** bow-down
  answering windows = 0. Wave packet may also pass motor windows —
  reported, no bar (owner merge). N=1 clip/cluster cross-person
  motor check, bounded as such.

Bar **B1:** 5/5 folds pass as specified. Any fold fail = FAIL kept,
fold named; no re-windowing, stride change, or threshold rescue.

## 9. Controls (scored, identical budgets; unscored = NOT ESTABLISHED)

- Wrong-word map (cross-family): bow-down→wave packet,
  bow-return→hello, wave→bow-down, hello→bow-return. Opposite pair:
  bow-down↔bow-return packets on each other's trial.
- Shuffled: derangement of the 4 answer trials, seed in freeze
  record, shuffled ≠ true per trial; map printed before scoring.
- Random chunk: seed frozen, one random library chunk per trial.
- Time-reversal falsifier (synthetic, zero semantic evidence):
  reversed bow-down pick scores bow-return above bow-down by ≥ δ and
  vice versa; reversed wave/hello picks still gate-pass wave motor
  criteria (oscillation is time-symmetric, declared).

Bar **C1:** shuffled and wrong-word semantic EXACT 0/4 each (vs the
prompted word); opposite-direction grader pass 0/2; random EXACT
0/4; reversal conditions hold. Wave↔hello motor grader passes under
swap are expected (same motor form, §3) and reported separately —
the strict label table, not the grader, is the discriminator there.
A control passing where the true word passes is no discrimination =
FAIL.

## 10. Verdict, kills, and what PASS would not establish

Ceiling is **PARTIAL (bounded retrieval + same-person unseen-clip
recognition)** — owner blind eye UNJUDGED and bow unseen-person
impossible cap it there by design; FULL PASS is unavailable in this
exam. PARTIAL requires A1–A4 + B1 + C1 all pass, headline naming
every NOT-ESTABLISHED item below. Any bar fail = **FAIL kept**,
failing trial/fold/control named first in the report. No partial
credit pooling ("3/4 words" is a FAIL description, not a score).

Kills (result invalid, not merely failed): K1 label/filename/identity
input to selector; K2 tuning/τ/sign-validation on burned D7/D8 or
any prior fresh exam; K3 pooled section-level accuracy or
pseudo-replicated N; K4 unseen-person bow claim; K5 hello presented
as learned language/understanding rather than owner-ruled greeting
wave; K6 selector and grader sharing measures/imports; K7 CMU
converted data redistributed or committed; K8 hardcoded
answers/abstentions/owner confirmation; K9 sentinel τ or capped
score ties deciding abstention; K10 held-fold inspection before
freeze; K11 any threshold/table/window change after output;
K12 loosened semantic matching; K13 acting/likeness/avatar-transfer
claim; K14 owner-eye claim without owner judging; K15 root/speed
from zeroed channel or renamed proxy; K16 substituting clips,
sections, or the `106_16` duplicate for frozen material.

Even if PARTIAL is earned, NOT ESTABLISHED: unseen-person bow;
unseen-person wave in general (N=1 cross-check); hello as language,
intention, or greeting context; bow/wave in other styles, speeds, or
social settings (martial ACCAD bow remains burned, untested fresh);
dance/sit movement; acting; likeness/anatomy/avatar transfer;
step3 unseen-acting (FAIL stands); causal/online operation;
word understanding beyond the hand dictionary; that she would greet
anyone appropriately. Owner blind judging (skeleton true|shuffled|
wrong, word hidden) is a separate later ruling and does not
retroactively upgrade this verdict without a new protocol.

Report must lead with: verdict, per-trial table (pick ID, revealed
label tier, grader values, τ/margin/gate reason), ablation table,
per-fold table, controls table, hard negatives, grader prevalence,
τ derivation values, audits (grep/import, rename-invariance,
input-schema, root proof), capacity, all hashes (protocol, verifier,
owner ruling, packets, selector, grader, semantic table, library
manifest, selections-before-scoring), attribution, bounds. Video:
plain card + skeleton true|shuffled|wrong with word hidden in the
blind cut; owner eye UNJUDGED stated on the card.

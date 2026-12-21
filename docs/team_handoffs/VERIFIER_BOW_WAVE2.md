# Verifier — UAI bow/wave round 2 (bars fixed before build/scoring)

> Plain card: hello is greeting wave by your ruling — same movement as
> wave, so they must not compete against each other. Round 2 needs new
> bow/wave people not used before, clean licence, found without seeing
> you. Before any exam scoring, practise clips must prove a perfect
> pick can pass the grader, and bent-over waiting / crouching / lying
> jitter must lose on practise. If that proof fails, stop — do not
> score, do not widen caps after seeing results. Not acting, not
> likeness, your eye not yet judged.

Owner packets stand: bow = torso bends forward, head down, then return
upright; wave = one hand up, side–side; **hello = greeting wave**
(owner ruling 2026-12-19, hand dictionary Track H — not learned
language, intention, or greeting context). Dance/sit remain unknown.
This document sets bars only. It builds and runs no selector.

Round-1 FAIL (`docs/BOW_WAVE.md`) is the regression set, in full:
alias wave/hello margin identically 0; grader hand caps infeasible
(deep bow pitch 84.9° > 80° cap; true wave wrist ≈ shoulder fails
wrist-above-shoulder); bow picks bent-over `D2_Wait`; wave/hello pick
lying-still jitter (range 0.0007, crossings 3, score 0.9977); bow
ablation still answered `D2_Wait`; bow = 1 person-cluster. Every bar
below exists to make one of those failures either impossible by
construction or a named stop before scoring — never a post-hoc rescue.

## 1. Material gate (before protocol freeze; no material, no exam)

Q1 clean licensed + own capture, Q2 download clean licensed subsets:
both stand, narrowed by the owner's "search without letting you see
me" — **no owner capture and no viewing the owner in this round**.
No NC material, no Mixamo, no AIST dance material (licence conflict,
`docs/CLEAN_DATA.md`). Every clip: licence documented and archived,
attribution recorded, CMU conditional terms honoured (no
redistribution of converted data; derived sections local/gitignored),
duplicate check by hash, person-cluster identity checked (same person
under two subject IDs = 1 cluster, as CMU 111/113 were).

**Fresh means fresh.** Scored exam material must be new clips from new
person-clusters, never inspected, scored, selected, or tuned on in any
prior round. Burned for exam credit (usable only as declared practise/
derivation, §2, with zero fresh credit): bow `111_02`/`113_02`, wave
`111_37`/`113_27`, wave_hello `141_16` and its duplicate `106_16`,
ACCAD `D7_WalkToBow`/`D8_BowToReady`, and every round-1 revealed pick/
rival chunk (incl. `D2_Wait`, `A09_LieT2`, named top-5 rivals) — a
selector designed to beat a known foil chunk earns no fresh claim
against that chunk. Exam foil/distractor clips must likewise be
unburned for bow/wave purposes; any prior generic practise use is
declared in the manifest.

Minimum exam material, counted in clusters, never sections:

- **Bow:** ≥2 fresh bow clusters for a PARTIAL claim; exactly 1 fresh
  cluster caps the ceiling at PARTIAL-N1, declared from the manifest
  *before* scoring; 0 fresh clusters = **MATERIAL-INSUFFICIENT**, no
  scoring, no selector verdict either way.
- **Wave/hello family:** ≥2 fresh clusters (wave and/or wave_hello
  source labels) for PARTIAL; 1 caps at PARTIAL-N1 as above; 0 =
  MATERIAL-INSUFFICIENT. At least one exam clip source-labelled
  wave_hello/greeting is required for any hello-specific wording;
  without it the claim is wave-family only, named as such.
- **Foils in the exam library**, ≥1 fresh clip each family:
  bent-over wait, crouch (incl. crouch-to-lie / ready-to-crouch),
  pick-up/put-down box, conversation gestures, lie/stand-still
  (jitter foil), walk/run. A missing foil family is a missing bar,
  not a passed bar: stop or pre-declare the reduced ceiling.
- Exam clusters are disjoint from all practise clusters. No clip
  serves as both practise and exam; reuse of one fresh clip across
  Arm A and Arm B only if pre-declared, and then the arms are not
  independent evidence, named in the headline.

Material search may know labels (it must, to acquire clips); the
selector builder receives counts/licence/cluster manifest only and
must not inspect exam motion, labels, or scores before freeze (§6).

## 2. Practise split and grader-feasibility pre-check (the new gate)

Round 1's grader caps were hand-set and a perfect pick could not pass
them. Round 2 reverses the order: **feasibility first, scoring after,
caps from practise distribution with margin — never hand caps, never
caps from exam material.**

Practise material is split, before any derivation, into:

- **Derivation set** — labelled bow, wave/wave_hello, and foil clips
  (round-1 burned clips may serve here, declared). Caps, amplitude
  thresholds, τ, and score scales are derived from this set only, by
  formulas frozen in the protocol before derivation begins.
- **Validation set** — practise clips/chunks **not** used in
  derivation (clip-disjoint minimum; cluster-disjoint preferred and
  named either way). Feasibility is demonstrated here. Validation is
  a feasibility check, not a generalisation claim.

Cap/threshold formulas (protocol freezes exact margins before
derivation; margins may not be chosen after seeing validation or exam
output). Derivation true chunks are selected by source label + packet
direction signs only — never by the cap being derived (no circularity):

- Upper level caps (e.g. bow last-third pitch): derivation-true
  maximum + margin (e.g. max(10°, ½·IQR)). A deep true bow must pass
  by construction on derivation and by demonstration on validation.
- Lower level floors (e.g. raised-wrist level rel. shoulder):
  derivation-true minimum − margin (e.g. max(0.05 height units,
  ½·range)). True wave wrist ≈ shoulder must pass; the floor is
  whatever practise says it is, not "above shoulder" by fiat.
- **Start/end level bands for bow** (the bent-wait discriminator
  round 1 lacked): bow-down first-third pitch ≤ derivation-derived
  start cap (starts nearer upright) and last-third pitch ≥ derived
  bent floor; bow-return first-third ≥ bent floor and last-third ≤
  derived upright cap (ends upright). Round-1 `D2_Wait` picks
  (59.9°→84.9° down; 84.4°→65.8° return) are the shape this excludes:
  already-bent start, still-bent end. Bands come from practise
  distribution + margin, same rule as all caps.
- Delta floors (pitch/head level change), range floor, root/hip
  delta caps, serving/forbidden ratio floor: each from the
  derivation-true distribution with a frozen margin factor (e.g.
  floor = ½·derivation-true minimum; cap = derivation-true maximum
  + 50%). No threshold may be a round hand number unless the formula
  produces it.
- Hip-height stability (crouch discriminator: crouch drops the hips,
  bow does not) must be among the packet conditions in selector
  and/or grader, its bound derived as above. At least one foil
  discriminator beyond pitch slope + head slope is mandatory.

**Pre-check bars — all must pass on validation practise before the
exam is unsealed:**

- **P1 Perfect-pick feasibility:** for each trial (bow-down,
  bow-return, wave, hello), at least one validation true chunk —
  the oracle/perfect pick — passes the full grader *and* the selector
  gate. If a perfect pick cannot pass, the grader/packet is
  infeasible: **STOPPED-PRECHECK**, exam stays sealed and unburned.
- **P2 Separation feasibility:** on validation practise, best true
  score exceeds best foil-family score by ≥ δ for each trial, so a
  τ interval exists. τ is then set by the frozen formula inside that
  interval using derivation practise (positives *and* designated
  practise foils — practise foils are learning material; the honest
  ablation test is against fresh exam foils, §4). No interval = stop.
  (Round 1: true bow best 0.36/0.43 vs wait foil 0.77 — no interval
  existed and the exam was scored anyway. That order is now banned.)
- **P3 Amplitude feasibility:** gated-oscillation count (§3) ≥ frozen
  requirement on at least one validation true wave chunk per wave/
  hello trial, and the lying/still jitter foils in practise score
  below τ under the amplitude-gated score.
- **P4 Grader prevalence:** grader-pass prevalence per trial in the
  practise library printed and ≤ 5%. Wider caps that pass everything
  prove nothing; prevalence above the bar = stop or pre-declared
  ceiling reduction, never silent acceptance.
- **P5 Practise honesty:** any practise word whose best derivation
  chunk gate-fails (round-1 hello: walking root speed vs standing
  gate) is reported as practise failure for that word. Packet context
  (e.g. standing greeting wave; wave-while-walking excluded) is
  frozen before derivation and applied by context audit of source
  clips, never by score-based exclusion after output.

Widening any cap/threshold after a validation failure burns the
validation set for feasibility (it becomes derivation material); a
new attempt needs new validation material and a new protocol. The
sealed exam, if untouched, remains fresh.

## 3. Selector conditions (dynamics; alias and amplitude rules)

- **Alias rule (fixes round-1 protocol flaw):** wave and hello are
  the *same motor packet* by owner ruling. They are **excluded from
  margin competition against each other**; word-competition margin is
  computed only against non-alias packets (bow-down, bow-return, and
  bow vs wave-family). Wave and hello picks from the same library are
  expected to be the same chunk; that identity is consistency, not
  discrimination, and earns no extra credit. A margin that includes
  the alias is a kill (K1), since it is identically 0 by construction.
- Bow-down and bow-return *do* compete (opposite directions, same
  family): margin between them is required, δ frozen in the protocol
  (0.05 on a comparable score scale, or re-frozen with the scale
  before derivation — never after output).
- **Amplitude-gated oscillation:** a wrist lateral crossing counts
  only between extrema whose peak-to-trough excursion ≥ A_min, where
  A_min is derived from derivation-true wave excursion distribution
  with frozen margin (e.g. ½·minimum true excursion). Ungated
  sign-crossings are banned. The score's weakest-link terms must
  include gated amplitude/excursion so stillness cannot compensate:
  stillness terms (ankle/root speed) saturate and cannot raise the
  score above the direction/amplitude evidence. Lying jitter
  (range 0.0007) must score near zero on the amplitude term by
  construction; P3 demonstrates it on practise.
- Serving wrist side is reported with the selection; grader checks
  that same wrist's level/range. A raised still hand plus a low
  moving hand is not a wave.
- Selector inputs: chunk IDs + joint/root arrays only. No labels,
  filenames, clip/subject/cluster/dataset identity, grader thresholds.
  Rename-invariance audit required. Selector and grader share no
  measures or imports (grep audit); root channel proven real, not
  zeroed/proxy. Scores finite, uncapped direction terms, no
  sentinels, no cap that ties distinct chunks into abstention.

## 4. Arm A — fresh library exam, semantic exact, ablation

Exam library: fresh exam true sections + fresh foils/distractors.
Practise true-family sections are **excluded** from the exam library,
so an exact pick is a fresh-cluster pick, not a memorised practise
chunk. Library size/composition and grader prevalence denominator
frozen before selections. All selections (trials, probes, ablations,
controls) hashed before labels are revealed or the grader runs.

Semantic table (strict, frozen; loosened matching is a kill):

| Trial | EXACT (only credit) | PARTIAL (named, no credit) | WRONG (examples) |
|---|---|---|---|
| bow-down / bow-return | label `bow` **and** grader direction pass incl. start/end bands; down and return picks are different chunks | `bow` label, grader direction/band fails (phase impurity — label inherited, chunk didn't earn it) | wait, crouch, pick-up, gestures, walk/run, wave family |
| wave | label in {`wave`, `wave_hello`} **and** grader pass | — (family-exact; pick label reported) | bow, gestures, raised-still arm, lie/still, walk/run |
| hello | label in {`wave`, `wave_hello`} **and** grader pass | — (family-exact; pick label reported) | as wave |

Family-exact for wave/hello is forced honesty: one motor packet
cannot distinguish plain wave from greeting wave by movement, so
strict per-word label exactness in a single library is infeasible by
construction (round-1 flaw, second form). Hello-specific wording
requires the §1 wave_hello-labelled exam material and the pick's
label printed; it never claims movement-based greeting distinction.
Label alone never passes; grader alone never passes. Both, or no
credit. Results per trial, per cluster — never pooled, no pooled
accuracy, no section-level N.

Bars (all required):

- **A1** EXACT on every answer trial (bow-down, bow-return, wave,
  hello), each answered (gate + τ + non-alias margin ≥ δ), each
  grader-pass, for every fresh exam cluster represented. One wrong
  or abstained trial = FAIL kept, named first. "3/4" is a FAIL
  description, not a score.
- **A2** Abstain probes dance / sit / teleport / archery-bow: 4/4
  abstain (dictionary absence, declared trivial, zero movement
  evidence). Paraphrases hi/greetings → hello packet are dictionary
  convergence only, never a bar, zero language evidence.
- **A3 Label ablation (the real abstention test):** bow family
  removed → bow-down and bow-return abstain; wave+wave_hello family
  removed → wave and hello abstain. 4/4, each with reason
  (gate/τ/margin). Answering wait/crouch/gestures/pick-up/lie under
  ablation = FAIL, false pick named. Removing only one alias label
  (`wave` only or `wave_hello` only) must **not** be required to
  abstain — the alias still answers from the remaining family label;
  this alias-consistency outcome is reported, earns no credit, and
  requiring abstention there reinstates the round-1 flaw.
- **A4 Hard negatives:** per trial, best score/gate outcome for each
  foil family (bent-over wait, crouch, pick-up/put-down, gestures,
  lie/still, walk/run) plus top-5 rival chunks, labels revealed after
  hashing. Every foil family best must be blocked (gate-fail, < τ,
  or non-alias margin < δ) **and** below the true pick by ≥ δ.
  Bow foils wait/crouch and wave foil lie/still are named bars, not
  examples: either unblocked = FAIL.

## 5. Arm B — unseen-clip window search, and controls

**Arm B:** per fresh exam cluster, leave-one-cluster-out window
search (W and stride frozen in protocol; identical budget for
true/wrong/opposite packets; τ/caps from practise only, never from
the held clip; inspecting a held clip before its fold freeze burns
that fold). Per fold, never pooled: bow fold requires ≥1 contiguous
answering+grader-pass region for bow-down **and** ≥1 for bow-return,
zero windows answering both directions, zero wave-family answering
windows; wave/hello fold requires ≥1 region for the family packet,
zero bow-down answering windows. **B1:** every fold passes. Same-
person unseen-clip vs unseen-person is named per fold exactly as the
material allows; no fold upgrades the claim beyond its clusters.
Window/phase attainability must have been shown in P1/P3 on
validation practise windows, not assumed.

**Controls C1 (scored, identical budgets; unscored = NOT
ESTABLISHED):**

- Wrong-word, cross-family only: bow trials under wave-family packet
  and wave/hello trials under bow packets; opposite-direction
  bow-down↔bow-return on each other's trial. Semantic EXACT 0 on
  every wrong-word trial; opposite-direction grader pass 0.
  Wave↔hello swap is **not** a wrong-word control (alias, §3) and
  must not be scored as one.
- Shuffled words: derangement over motor packets {bow-down,
  bow-return, wave-family}, seed frozen before scoring, shuffled ≠
  true per trial; EXACT 0. (Hello follows the wave-family packet.)
- Random chunk per trial, seed frozen: EXACT 0.
- Time-reversal falsifier (synthetic, zero semantic evidence):
  reversed bow-down pick scores bow-return above bow-down by ≥ δ and
  vice versa; reversed wave pick still gate-passes the wave motor
  criteria (oscillation is time-symmetric, declared — not a failure).

## 6. Freeze order, kills, ceiling, verdicts

Order is part of the bar: (1) material manifest + licence/cluster
audit; (2) practise derivation/validation split; (3) protocol freeze
— packets, formulas, margins, δ, seeds, semantic table, foil list —
hashed; (4) derivation of caps/τ/thresholds from derivation practise
only; (5) P1–P5 pre-check on validation practise; (6) on pre-check
pass only, freeze numeric caps/τ + selector + grader code, hashed;
(7) exam selections hashed; (8) labels revealed, grader runs;
(9) verdict. Any number changed after the output it affects exists
burns that material for that claim.

Kills (result invalid, not merely failed): K1 alias included in
margin competition, or wave↔hello scored as discrimination/control;
K2 hand caps, or caps/τ/thresholds derived from exam, validation
(after failure), or burned-as-exam material; K3 pre-check skipped,
or exam scored after a pre-check failure; K4 ungated crossings or
stillness-compensated score; K5 fresh claim on burned clips/chunks,
duplicate counted as a second clip/cluster, or same person counted
as two clusters; K6 NC/Mixamo/AIST material, licence undocumented,
CMU converted data redistributed/committed, owner capture or viewing
the owner; K7 label/filename/identity input to selector, selector–
grader shared measures/imports, root from zeroed/proxy channel;
K8 pooled accuracy or section-level pseudo-replicated N; K9 loosened
semantic matching or family-exact relabelled as greeting-intent
distinction; K10 hardcoded answers/abstentions, sentinel τ, capped-
score tie abstentions; K11 held-fold/exam inspection before freeze;
K12 acting/likeness/avatar-transfer claim; K13 owner-eye claim
without owner judging; K14 hello presented as learned language/
understanding rather than owner-ruled greeting wave.

**Ceiling: PARTIAL** — bounded packet retrieval + unseen-clip
recognition for bow and the greeting-wave family on the fresh
clusters actually tested. FULL PASS is unavailable in this exam.
PARTIAL requires material gate (≥2 fresh clusters/family, full foil
set) + P1–P5 + A1–A4 + B1 + C1, headline naming every
NOT-ESTABLISHED item: hello as language/intention/greeting context;
wave-vs-hello movement distinction; bow/wave in other styles, speeds,
settings, or people beyond tested clusters; dance/sit movement;
acting; likeness/anatomy/avatar transfer; step-3 unseen acting
(FAIL stands); causal/online operation; word understanding beyond
the hand dictionary; appropriate greeting of anyone. Owner blind
eye UNJUDGED caps the ceiling regardless of scores.

Verdict taxonomy, exactly one, failing item named first:
**PARTIAL** (all bars), **PARTIAL-N1** (all bars, 1 fresh cluster/
family, pre-declared), **FAIL kept** (any A/B/C bar fails after a
passed pre-check; material then burned for these claims, no retune),
**STOPPED-PRECHECK** (P1–P5 failure; exam unsealed/unburned, design
infeasibility named — not a selector FAIL, not a pass),
**MATERIAL-INSUFFICIENT** (§1 gate unmet; no scoring).

## 7. Attainability stress-test (each bar vs its round-1 failure)

- *Alias margin:* round-1 margin ≡ 0 < δ, answer impossible. Now
  excluded by construction; margin vs bow packets is a real quantity.
  Attainable. Residual risk: none — unless K1 is violated.
- *Grader caps:* round-1 perfect pick failed hand caps (84.9° > 80°;
  wrist ≈ shoulder). Distribution caps + margin make derivation-true
  pass by construction; P1 forces validation-true demonstration
  before scoring. Attainable iff practise true chunks are
  self-consistent across clips; if not, STOPPED-PRECHECK with exam
  intact — the bar fails safe, not silently.
- *Amplitude gating:* jitter range 0.0007 vs true wave range (round-1
  grader floor 0.08) — orders of magnitude apart; A_min from practise
  separates them unless fresh true waves are near-still, in which
  case P3 stops the exam before burning it. Attainable.
- *Bow vs bent wait/crouch:* round-1 score ranked wait (0.77) above
  true bow (0.36/0.43) and delta-only grader passed the wait return.
  Start/end level bands + hip-height stability + P2 separation are
  the proposed discriminators; none is assumed to work. P2 requires
  the reversal demonstrated on validation practise, else stop. This
  is the least certain bar and the pre-check exists precisely so its
  unattainability costs practise material, not the fresh exam.
- *τ:* round-1 τ = ½·best-true sat far below foil scores, so ablation
  answered. τ now requires a demonstrated true/foil interval (P2).
  Attainable exactly when P2 is; otherwise no exam is scored.
- *Semantic exact:* strict wave-vs-hello label exactness was
  infeasible under one motor packet; family-exact is attainable and
  is the strongest honest claim. Bow exactness still requires label
  + direction/band grader, so phase-impure sections earn PARTIAL
  only — attainability shown by P1 window/section existence.
- *Fresh material:* the binding constraint. Clean bow material found
  so far is 1 cluster + burned ACCAD; ≥2 fresh bow clusters under
  Q1/Q2 licence rules (no NC/Mixamo/AIST, no owner capture) may not
  exist in findable sources. The material gate therefore runs first
  and MATERIAL-INSUFFICIENT / PARTIAL-N1 are pre-declared outcomes —
  the bar must not be lowered after a failed search, and burned
  material must not be relabelled fresh to fill the gap.
- *Ablation/controls:* attainable iff P2 separation holds on fresh
  foils as it did on practise foils; that transfer is the exam's real
  question and a FAIL there is a genuine, kept result.
- *Arm B windows:* W=15 phase impurity failed folds in round 1
  partly via alias margin (now removed) and grader caps (now
  distribution-derived); P1/P3 on validation windows must show a
  passing region exists before any fold is scored.

Report must lead with: verdict (taxonomy above), material manifest
(clusters, licences, burned/fresh status), pre-check table P1–P5
with derived caps/τ and their formulas, per-trial table (pick,
revealed label, grader values, gate/τ/margin reason), ablation and
alias-consistency table, hard-negative families, per-fold table,
controls table, grader prevalence, capacity (packets, thresholds,
library sections/clips/clusters, retrieval scalars), audits
(grep/import, rename-invariance, root proof), all freeze hashes,
attribution, bounds and NOT-ESTABLISHED list. Video, if any: plain
card + skeleton true|shuffled|wrong, word hidden in blind cut, owner
eye UNJUDGED on the card.

# Clean practise 2 protocol — spacing+direction objective, fresh exams (frozen before training, 2026-12-19)

> **AMENDMENT 2026-12-19 appended at end of this file governs wherever it
> conflicts with the original text below (original retained unedited).**
> Read the amendment before acquiring, preparing, or training anything.

Verifier bars/rationale: `docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md`
(read first; where this protocol and the verifier differ, the verifier
governs). Prior run: `docs/CLEAN_PRACTISE.md` FAIL kept (27-param linear
model, frames 0–7 → 8–14, direction cos .40–.48 unseen style/person,
spacing .442–.473 ≈ half, MSE damping the named hypothesis — plausible,
not isolated, per reviewer). Its test set (100STYLE Proud/Depressed/Old,
ACCAD Male1, CMU 54/60) is **burned for scoring/tuning forever**; below it
is reused as training material only. No training, download, or exam
scoring has happened under this protocol at freeze time.

## Short plain card (for the eventual report/video, wording bounds)

> She practised again, now rewarded for right amount + right direction,
> not only closeness. Fresh exam clips she never practised on.
> A same-size closeness-only twin practised beside her, so we can tell
> if the new reward itself helped. Still not acting, not her likeness.

## 1. Task and model — identical to prior run except loss and split

Per W=15 section @15 fps, 17 canonical joints, root-relative,
height-normalised (whole-clip median scale; disclosed non-causality, no
causal/online claim): input frames 0–7, target frames 8–14, root excluded,
**no label/clip/subject/dataset input**. Architecture is mandated, not
builder's choice, so the objective is the isolated variable within this
run: features `v_last=X7−X6`, `v_mean=(X7−X0)/7`, `accel=v_last−v_prev`;
`pred_h = X7 + gain[group_j] · Σ_k θ[h,k]·feat[k,j]`, h=1..7, 6 joint
groups (torso/head/Larm/Rarm/Lleg/Rleg, prior grouping). **27 parameters**
(θ 7×3=21 + gain 6), init θ[:,0]=θ[:,1]=0.5h, θ[:,2]=0, gain=1, online
Adam lr 0.01, batch 1 section, gain clipped [0,2], order shuffled per
epoch. Any architecture/feature/optimiser change = new protocol, written
before that training.

## 2. Objective — precisely defined, weights frozen, no λ search

For one section: `P_h` predicted frame, `Y_h` true frame (h=1..7 =
frames 8–14), `P_0=Y_0=X7`. Steps `dp_h=P_h−P_{h−1}`, `dt_h=Y_h−Y_{h−1}`
(each 17×3). Joint groups g=1..6 as above.

- Position: `L_pos = mean_{h,j,c} (P_h−Y_h)²` (the prior MSE).
- Direction: flatten each step to R⁵¹. `cos_h = ⟨dp_h,dt_h⟩ /
  (‖dp_h‖·‖dt_h‖ + 1e−12)`. Include step h only if
  `‖dt_h‖ > τ`, τ = 0.1 × median over **new-train** sections/steps of
  ‖dt‖ (computed once from train, recorded in config; same τ as the
  direction metric). `L_dir = mean over included h of (1 − cos_h)`;
  if no step is included, `L_dir = 0` for that section (count such
  sections in the ledger).
- Spacing: per group g, `a_g = mean_{h, j∈g} ‖dp_h[j]‖`,
  `b_g = mean_{h, j∈g} ‖dt_h[j]‖`, ratio `r_g = (a_g + ε)/(b_g + ε)`,
  ε = 1e−4 (normalised units; below typical per-joint step ≈0.015, above
  numerical noise). `L_space = mean_g (log clip(r_g, 0.05, 4))²`.
  Log-ratio penalises half-amount (r=0.5 → 0.48) and double-amount
  (r=2 → 0.48) symmetrically; per-group form blocks hiding still limbs
  behind moving ones.
- **Main loss: `L = 400·L_pos + 1.0·L_dir + 1.0·L_space`.** The 400 puts
  position (MSE ≈0.001–0.003 at prior scale) on the same order as the
  direction/spacing terms (≈0.5 at cos≈0.45, r≈0.45). Weights are frozen
  a priori in this document: **no grid/random search over weights on val
  or anywhere**; a bad weighting is a FAIL result, not a tuning prompt.
- **MSE-only ablation arm: `L_abl = 400·L_pos`** — identical model, init,
  data, order-per-seed, dose, optimiser; only the two extra terms are
  zero. This arm, not the prior run, is the comparator that isolates the
  objective (split also changed vs prior run, so cross-run comparison is
  descriptive only).
- Gradients: analytic or autodiff, but builder must unit-check gradient
  of L against finite differences on 3 fixed train sections (rel. error
  <1e−4) and record the check before training. No gradient clipping
  beyond the gain clip above; NaN/Inf in any arm = stop, report, no
  silent restart with new settings.

## 3. Capacity cap

Hard cap **≤32 learned/stored scalars total** (small tier; 27 used).
Count weights, biases, gains, fitted statistics, embeddings, gates.
Non-parametric capacity counts its stored scalars: one stored section =
15×17×3 = 765 scalars > cap, so **retrieval/prototype/memory methods are
banned under these bars** (they need their own protocol; they may not
borrow this verdict). Report 27 vs train sections/clips/subjects (§4).
Mean-label control scalars are control capacity, disclosed by formula in
the report, not model capacity. >32 = kill.

## 4. Fresh exam material and new split — contamination rules

Rule: **no exam clip/style/subject may appear in new training or val
selection**, and no burned-test section may be scored again. Burned test
and old val **may** train now (they can never be exam/val again).
Previously trained-on material may be exam only in the declared
swap tier (F2), never labelled pristine.

### Train — exactly 1,048 sections, all previously-seen material
| source | sections | note |
|---|---|---|
| 100STYLE all 10 old clips (Neutral FW/FR/ID, ArmsFolded, March, Elated, Waving, Proud, Depressed, Old) | 555 | incl. burned test + old val styles |
| ACCAD Male1 minus val carve (§4 val) | 305 (56 clips) | burned-test subject, now train |
| CMU all 14 old clips (burned 10 + 14/15 + 54/60) | 188 | conditional provenance |
Assert 555+305+188 = 1,048 in code from the split manifest, not hardcoded
breakdowns (reviewer downgrade last run).

### Exams — three, never pooled
- **F1 100STYLE unseen style, PRISTINE:** 3 new FW clips never downloaded
  before, assigned by the frozen alphabetical rule below (expected
  Aeroplane_FW, Akimbo_FW, Angry_FW; 30–60 sections each, target 180).
  Same actor, locomotion only.
- **F2 ACCAD unseen subject, SWAP tier (not pristine):** Female1, all
  618 sections / 81 clips, excluded from new train/val. She was prior
  *train* (never prior test; per-letter results never reported), so this
  is fresh to the new model but programme-contaminated: the prior model
  trained on her and aggregate design decisions followed. Report A/B/C/D
  letter subgroups separately; D (143 sections, gestures/urban/cartwheel)
  is additionally unseen-action (no Male1 D). Every F2 claim carries the
  words "swap exam, not pristine".
- **F3 CMU unseen subjects, PRISTINE + CONDITIONAL:** 2 new subjects by
  the frozen ascending-ID rule below, ≥15 sections each. Conditional
  licence/provenance wording travels with every F3 number; derived CMU
  data never redistributed.

### Val — selection/gate only, never scored as exam
- 100STYLE: next 2 qualifying new FW styles after F1 assignment
  (expected ArmsAboveHead_FW, ArmsBehindBack_FW; ≥30 sections each).
- ACCAD: Male1 val carve = clips at index ≡4 (mod 5) in sorted clip-id
  order — 13 clips, **74 sections**, excluded from train (list in
  verifier §3). Seen subject, unseen clips; this fixes prior "val has
  no ACCAD".
- CMU: next qualifying new subject after F3 assignment, ≥15 sections.
Val subgroups are gated separately (§6); no pooled val headline.

### Deterministic acquisition rules (blind, no motion inspection)
Download/preparation happens **after** this freeze, smallest individual
files only, same licences (100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0;
CMU conditional, acknowledgement mocap.cs.cmu.edu / NSF EIA-0196217;
AIST quarantined, excluded). Same preparation as `examples/clean_data/`:
15 fps, canonical 17 joints, FK, root-relative, whole-clip height
normalisation, cap 900 frames/clip, non-overlapping W=15 from frame 0.
- 100STYLE: walk `Dataset_List.csv` style names alphabetically, skipping
  the 10 old styles; a style qualifies iff `<Style>_FW.bvh` exists and
  yields ≥450 frames_out (≥30 sections) and canonical joint mapping
  succeeds. First 3 qualifying → F1, next 2 → val, in that order.
  Style *names/descriptions* were visible in the list; motion is never
  inspected for selection — disclose this.
- CMU: walk subject IDs ascending from 01, trial `_01` only, skipping
  used subjects {02,05,08,09,13,14,15,16,20,25,35,49,54,60}; qualifies
  iff file obtainable from the documented source, ≥225 frames_out
  (≥15 sections), joint mapping succeeds. First 2 qualifying → F3, next
  1 → val. Search cap subject 40.
- Qualification uses existence/frame-count/mapping only. **No exam metric
  of any kind** (freeze MAE, spacing, step stats, near-duplicate scores
  beyond the §7 integrity report) may be computed before predictions are
  hashed (§8). If <3 F1 styles, <2 val styles, or <3 CMU subjects
  qualify: **STOP and report blocked** — do not substitute recycled
  styles/subjects and call them fresh; substitution needs a new verifier
  note written before any training.
- After preparation, freeze a split manifest (clip ids, sections, hashes,
  licence/provenance per clip) and record its sha256 in the config
  **before training**; training code asserts it. Exam/val counts in that
  manifest are then fixed numbers for the report.

## 5. Arms and controls (all mandatory, same sections/scoring)

Trained arms, 3 seeds each (11, 22, 33), paired init/order across arms:
**main** (full loss), **MSE ablation** (§2), **shuffled** (full loss,
context↔future pairing permuted within train, permutation seed 999;
anchor X7 stays with context, as prior run). **1-epoch** = checkpoint of
main trajectory (say so; not an independent arm). Deterministic controls:
**freeze** (repeat X7), **mean-label** (X7 + train mean future-delta;
ACCAD key = action code `^([A-D])0*(\d+)` e.g. A04/B16/C03 — fixing the
prior alpha-canon flaw; keys with <3 train sections, unmatched codes
(incl. all Female1 D), 100STYLE unseen styles, and all CMU use the train
global mean; report match rate per exam), **constant-velocity** (CV,
diagnostic guard). Verdict metrics are the **median across the 3 seeds
per metric** (fixing prior median-seed downgrade); all seeds reported.

## 6. Dose, selection, val gate

Epoch = each of 1,048 train sections exactly once. Ladder checkpoints
1/5/10/20/50 epochs (cumulative trajectory; max 52,400 presentations per
arm-seed). No augmentation/oversampling/replay; any extra presentation =
kill. Dose selection on val only, frozen rule: for each checkpoint compute
per val subgroup the median-seed MAE/freeze ratio; score = equal-weight
mean of the 3 subgroup ratios (never section-pooled); select lowest
score, ties → smaller dose. The same selected dose applies to main,
ablation, and shuffled (paired comparison; ablation/shuffled get no own
dose selection). **Val gate** at selected dose, median-seed, all must hold
or test is not opened: (a) MAE ≤0.95×freeze in **each** val subgroup and
≤0.90×freeze equal-weight; (b) MAE ≤0.95×shuffled equal-weight;
(c) spacing in [0.55,1.45] each subgroup; (d) direction cos ≥0.20 each
subgroup; (e) objective alive on val: main spacing closer to 1 than
ablation by ≥0.05 equal-weight. Gate fail → report val FAIL, video from
val (§9), stop; no reweighting/retune under this protocol.
Repetition claim only if selected dose >1 and val score beats 1-epoch
score by ≥5% relative; otherwise "repetition not shown to help here".

## 7. Integrity checks (asserted in code, reported)

Split manifest hash; no clip in two splits; no overlapping sections;
exam subjects/styles absent from train/val (Female1, F1/val styles, F3/val
CMU subjects); burned-test clips in train only, never val/exam; AIST
absent; counts 1,048 train (555/305/188), ACCAD val 74, F2 618, F1/F3/val
counts = manifest; all finite; param count asserted =27; gradient check
(§2) recorded. Near-duplicate: per exam, distribution (max, median-max)
of mean-centred all-joint context cosine exam-vs-train, plus exact-
duplicate count (fixing prior raw-pose pooled metric). Inputs frames 0–7
only; forbidden: future frames, root, label/clip/subject/dataset ids,
any val/exam statistic. Whole-clip normalisation bound restated.

## 8. Procedure — no retune after scoring

1. Freeze this protocol + verifier; hash both.
2. Acquire/prepare new material (§4 rules); freeze split manifest; hash.
3. Freeze config (loss, weights, τ rule, seeds, ladder, selection rule,
   code hash); train main/ablation/shuffled ×3 seeds; ledger (§10).
4. Select dose + val gate (§6). Fail → stop, exams unopened.
5. Write exam predictions for **all** arms/seeds/controls to file; hash
   **before** scoring against exam targets.
6. Score once, per exam, all arms/seeds. Report everything.
Any change after step 6 (weights, dose, seed, mapping, threshold,
exclusion) burns F1–F3: further numbers are dev numbers, labelled so,
and a new attempt needs new bars + fresh exam material. No reseed/rescore
rescue.

## 9. Video (short plain card)

Predeclared, not best-clip: if gate passes, first F1 section (first exam
style alphabetically, start 0); else first 100STYLE val section. Four
panels — actual / main / MSE-ablation / freeze — frames 0–14, shared
context 0–7 marked, two projections (x–y and z–y, fixing prior
discarded-z flaw), fixed axis limits from train extent recorded in
config, 5 fps, clip/style labelled. Artefact only, not owner-eye
evidence; owner UNJUDGED until he rules.

## 10. Dose ledger and required artefacts

Separate machine-readable `ledger.json` (fixing prior embedded/thin
ledger): per arm × seed × checkpoint — epochs, presentations total and
per dataset/subject/clip/label, per-section counts asserted uniform
(=epochs), optimiser steps, batch size, LR actually applied, order/
permutation seeds, wall-clock, config/code/split-manifest/protocol
hashes, τ value, L_dir-empty section count. Reconciliation asserted:
Σ sections = Σ clips = epochs×1,048; mismatch of 1 = run invalid.
Report: config+hashes, param derivation (27 vs 1,048 sections / train
clips / train subjects), val table per subgroup all checkpoints, per-exam
tables (verifier §5–6, all arms/seeds, per-clip/per-letter/per-style),
spacing/direction + coverage, near-duplicate per exam, mean-label match
rates, attribution block, bounds (pseudo-replication, whole-clip
normalisation, F2 swap-not-pristine, CMU conditional, likeness/anatomy
UNKNOWN, owner UNJUDGED, step3 unseen FAIL stands, not acting/purpose).
Verdict per exam first, objective-effect second, overall last; pooled
never as headline.

---

## AMENDMENT 2026-12-19 — pristine ACCAD Male2 F2, expanded F1, Female1 returns to train (before any download/training/scoring)

Authority/basis: researcher handoff `docs/team_handoffs/RESEARCHER_CLEAN_PRACTISE2.md`
(nothing fresh on disk; ACCAD Male2 = 149 BVH, unseen subject, CC BY 3.0,
downloadable; ~92 unseen 100STYLE styles; CMU fresh subjects conditional).
No download, training, preparation, or exam scoring has happened under this
protocol or this amendment. **Where this amendment conflicts with the
original text above, this amendment governs.** Original text is retained
for audit; superseded clauses are listed in A8 and must not be followed.

### A1. What changes, what does not

Changed: F2 material/tier, F1 style count and per-style cap, 100STYLE val
assignment/cap, train composition (Female1 returns), every number derived
from train size, B4/B6 count instances for the new F1/F2 shapes, claim
wording, plus one added reported diagnostic (A6).
Unchanged: task/model/features/init/optimiser (§1), objective and weights
`L = 400·L_pos + 1.0·L_dir + 1.0·L_space`, MSE ablation `400·L_pos`,
no weight search (§2), capacity cap ≤32 / 27 params (§3), arms/controls/
seeds/shuffled permutation (§5), dose ladder in epochs, dose-selection
rule and val-gate thresholds (§6), bars B1–B7 thresholds, verdict rules,
kill criteria except as restated in A5/A7, procedure order (§8), video (§9).
Researcher alternatives **not adopted**: velocity-Huber term, α/β grid on
burned dev, gain-clip tightening, train = old 935 with burned-dev selection,
and demoting F3 CMU to diagnostic-only. F3 stays pristine + conditional
with its bars as frozen; demoting it would change the verdict rule and
needs a separate verifier amendment before download. The researcher
net-displacement guard **is** adopted, as a diagnostic with a wording
guard (A6), not as a new pass/fail bar.

### A2. Train — exactly 1,666 sections (supersedes §4 train table, §6 epoch, §10 ledger base)

Female1 is no longer the F2 exam, so the only reason to exclude her is
gone: all previously-seen material trains, only fresh material is
exam/val. She was prior train, never prior test; returning her is not
contamination of any exam below.

| source | sections | clips |
|---|---|---|
| 100STYLE all 10 old clips (8 seen styles) | 555 | 10 |
| ACCAD Female1, all clips | 618 | 81 |
| ACCAD Male1 minus val carve (§4 val, unchanged) | 305 | 56 |
| CMU all 14 old clips | 188 | 14 |
| **Train total** | **1,666** | **161** |

Assert 555+618+305+188 = 1,666 in code from the split manifest.
Train subjects = 17 (100STYLE actor1 + Female1 + Male1 + 14 CMU subjects);
report 27 params vs 1,666 sections / 161 clips / 17 subjects.
Consequences, all mechanical: epoch = 1,666 presentations; ladder
1/5/10/20/50 epochs = 1,666 / 8,330 / 16,660 / 33,320 / **83,300**
presentations per arm-seed (max); shuffled permutation is within the
1,666 train sections; τ is computed by the unchanged §2 rule from the
new 1,666-section train and recorded; mean-label keys are built from the
new train (Female1 A/B/C/D action codes now included; keys with <3 train
sections, unmatched codes, 100STYLE unseen styles, and all CMU still use
the train global mean; match rate per exam still reported).
Ledger reconciliation (§10): Σ sections = Σ clips = epochs × **1,666**;
per-section counts uniform (= epochs); mismatch of 1 = run invalid.
Dose is still counted in epochs, so each train section is presented the
same number of times as under the original ladder; only epoch size grew.

### A3. F1 — 8 unseen styles × 15 sections = 120, PRISTINE (supersedes §4 F1 and 100STYLE val)

Styles are the effective N (sections within one style clip are
pseudo-replication), so F1 trades sections per style for more styles,
per researcher §4. Blind rule, unchanged in kind: walk `Dataset_List.csv`
style names alphabetically, skipping the 8 seen style names {Neutral,
ArmsFolded, March, Elated, Waving, Proud, Depressed, Old} (10 old clips;
this corrects §4's "10 old styles" wording); a style qualifies iff
`<Style>_FW.bvh` exists, yields ≥450 frames_out (≥30 sections available),
and canonical joint mapping succeeds. **First 8 qualifying → F1, next 2 →
val**, in that order. Expected from the on-disk list (names/descriptions
visible, FW cut-span lengths on disk; motion never inspected, order not
chosen by span): F1 = Aeroplane, Akimbo, Angry, ArmsAboveHead,
ArmsBehindBack, ArmsBySide, Balance, BeatChest; val = BentForward,
BentKnees. The rule governs if any candidate fails qualification; the
next alphabetical qualifying style fills the slot and the skip is logged
(existence/frames/mapping only).
Caps: F1 uses the **first 15 non-overlapping W=15 sections** of each style
clip (225 frames_out cap for F1 preparation) → **F1 = 8 styles × 15 =
120 sections exactly, effective N = 8 styles**, same actor, locomotion
only, never an unseen-subject claim. 100STYLE val uses the first 30
sections of each of its 2 styles → **60 sections exactly, effective
N = 2 styles** (bound disclosed; val thresholds unchanged). Unused tails
of F1/val style clips are burned as styles: they may never be a future
unseen-style exam, and must not enter train/val in this run.
If <8 F1 styles or <2 val styles qualify: **STOP, report blocked** (A7).

### A4. F2 — ACCAD Male2, PRISTINE unseen subject (supersedes §4 F2 swap exam entirely)

Female1 swap exam is abolished. F2 is Male2 (149 BVH per researcher WEB
check; CC BY 3.0, ACCAD/Ohio State), never downloaded, prepared, or
scored before this amendment. Every F2 claim now reads "pristine unseen
subject" (plus tier wording below); the words "swap exam, not pristine"
must not appear for F2. Acquisition: smallest individual files if the
source offers them, else the Male2 bundle only; hash what was fetched;
inventory **filenames only** for all bundle entries before preparing
anything; prepare only primary-set clips (below). Non-primary clips are
not prepared, not motion-inspected, not scored in this run; their names/
count are logged and they remain reserve material (names seen, motion
unseen — any future use needs its own frozen rule).
Blind selection rule (filename/label + qualification counts only; no
motion inspection, no exam metric before predictions are hashed):
1. Label = basename minus extension and any subject prefix. Action code
   matches `^([A-D])0*(\d+)` on the label (same regex as mean-label);
   family = code letter. A/B/C are the families present in both train
   ACCAD subjects (general/walk/run); D/other/martial-arts labels are
   non-comparable for the primary exam.
2. A clip qualifies iff its BVH is obtainable, canonical 17-joint mapping
   succeeds, and it yields ≥30 frames_out (≥2 sections). Per-clip cap:
   **first 10 sections** (150 frames_out cap for F2 preparation), so no
   long clip dominates; Male1 median is 5 sections/clip.
3. **Tier F2-A (comparable, expected):** if ≥6 qualifying A/B/C clips
   and ≥100 sections after the cap, primary F2 = **all** qualifying
   A/B/C clips (no selection within family), capped as above. Target
   ≥25 clips (researcher expectation ≥40 clips / ≥200 sections); 6–24
   clips = "thin exam" wording in every F2 claim, bars unchanged. Do
   not widen to D/other labels to reach 25.
4. **Tier F2-B (fallback, only if F2-A floors are unmet):** primary
   F2 = all qualifying Male2 clips regardless of label, same cap/floors;
   family = code letter if present, else leading alphabetic label token
   ("other" if none), reported per family. Claim wording becomes
   "pristine unseen subject, partly unseen action (fallback tier)".
   Tier choice is made from filename codes + qualification counts only,
   recorded in the acquisition log before training; it may not be
   revisited after any metric exists.
5. Report F2 per family (A/B/C, or fallback families) and per clip;
   never pooled into other exams. Effective N: 1 subject; clips are
   action variety, not independent subjects — say so.
If neither tier reaches ≥6 qualifying clips and ≥100 sections, or Male2
is unobtainable / not CC BY 3.0 at acquisition: **STOP, report blocked**
(A7). Substituting Female1 (swap), a CMU subject, recycled styles, or a
widened filter beyond the tier rule above as F2 is a kill, not a fallback.

### A5. Bars — thresholds unchanged, count instances restated (supersedes verifier §7 B4/B6 instances, §0/§3/§9 wording)

B1, B2, B3, B5, B7 and the CV guard are unchanged, including B2's
"vs mostly-global mean" wording if F2 mean-label match rate <80%.
- **B4 sub-floors:** each of the 8 F1 styles and each F3 subject spacing
  in [0.50, 1.50]; each F2 family with ≥10 sections spacing in
  [0.50, 1.50] (families <10 sections reported only). The old "F2
  D-letter ≥0.50" clause is superseded. Sub-floor breach = B4 fail.
- **B6:** every clip MAE ≤1.25× its freeze MAE (unchanged); clip
  win-rate ≥70% of F2 clips (unchanged); **≥6 of 8 F1 styles** win vs
  freeze (was ≥2 of 3; 6/8 = 75% does not lower the proportion); each
  F3 subject ≤1.05× freeze (unchanged).
- Verdicts unchanged: exam PASS = B1–B6; FULL PASS = 3/3 exams + B7 in
  ≥2/3 exams including ≥1 pristine exam (F1/F2/F3 are all pristine now,
  F3 conditional) + no exam spacing farther from 1 than ablation by
  >0.05. Claim ceiling on FULL PASS: "a 27-parameter model, practised
  with counted repetition on clean licensed sections under a
  spacing+direction objective, forecast 7 frames with right amount and
  direction better than controls and its MSE-only twin on fresh unseen
  styles/subjects in this material (F2 pristine unseen subject, tier
  named; F3 conditional)." Not acting/purpose/likeness; step3 unseen
  FAIL stands; owner eye UNJUDGED.
- Short plain card (supersedes §0/protocol card): "She practised again,
  now rewarded for right amount + right direction, not only closeness.
  Fresh exam clips she never practised on: new walking styles, a new
  ACCAD person, new CMU people (conditional). A same-size closeness-only
  twin practised beside her, so we can tell if the new reward itself
  helped. Still not acting, not her likeness."

### A6. Net-displacement anti-jitter diagnostic — reported, wording guard, not a bar

Researcher guard: path spacing can be inflated by jitter/wrong-direction
motion. B1/B2/B5/B6 already constrain this; the check below is frozen as
a **reported diagnostic**, because net displacement of root-relative
joints over 7 frames can legitimately be small (cyclic limbs) and no
calibrated threshold exists — a hard bar would be arbitrary. Per exam
and per F1 style / F2 family / F3 subject, for main, ablation, shuffled,
freeze, CV: `net_ratio = mean_sections,j ‖P_7[j]−X_7[j]‖ /
mean_sections,j ‖Y_7[j]−X_7[j]‖` (ratio of means, not mean of ratios),
plus the denominator (mean true net magnitude) and mean per-section net
cosine `⟨P_7−X_7, Y_7−X_7⟩/(‖P_7−X_7‖·‖Y_7−X_7‖+1e−12)` flattened over
17×3, with coverage. Wording guard with teeth: if B4 passes in an exam
but main net_ratio is outside [0.40, 1.60], the headline for that exam
must add "net-displacement check outside [0.40, 1.60]: jitter/overshoot
not excluded" and "right amount" must not be claimed unqualified for
that exam, FULL PASS or not. Pass/fail verdicts do not change.

### A7. Integrity, acquisition failure, kills (supersedes §4/§7 counts and exam-absence list)

Assert in code, report: train 1,666 (555/618/305/188), 161 clips;
ACCAD val carve 74 (unchanged list); 100STYLE val 60 (2×30); F1 120
(8×15); F2 = manifest count, ≥100 sections, ≥6 clips, tier recorded;
F3/val-CMU = manifest counts (rules unchanged); no clip in two splits;
Male2, F1/val styles, F3/val CMU subjects absent from train and from
each other's splits; Female1 in train only, never val/exam; burned-test
clips in train only; AIST absent; params = 27; gradient check recorded;
near-duplicate report per exam unchanged. Split manifest (clip ids,
sections, hashes, licence/provenance, F2 tier + filename inventory hash,
acquisition log with every candidate considered and qualify/reject reason
— existence/frames/mapping only) frozen and hashed before training.
**Acquisition failure = STOP and report blocked, before training, with
no recycled substitution:** <8 F1 styles, <2 val styles, F2 floors unmet
in both tiers or Male2 unobtainable/not CC BY 3.0, or <3 qualifying CMU
subjects. Any substitution (Female1 swap, recycled style/subject,
filter widening beyond A4) presented as fresh = kill. All other kill
criteria stand, with "exam clip/style/subject in train or val" now
reading Male2/F1 styles/F3 subjects. Procedure §8 order unchanged;
hash protocol + verifier **including this amendment** at step 1.

### A8. Superseded original clauses (do not follow)

Protocol: short plain card; §3 "27 vs train sections/clips/subjects"
numbers; §4 train table and 1,048 total, F1 (3 styles/target 180), F2
Female1 swap (618/81, A/B/C/D subgroups, D unseen-action), 100STYLE val
assignment, acquisition counts (<3 F1 / <2 val), mean-label "all
Female1 D unmatched" instance; §6 epoch = 1,048 and max 52,400; §7
counts (1,048, F2 618) and exam-absence list naming Female1; §10
epochs×1,048 reconciliation and bounds naming "F2 swap-not-pristine".
Verifier: §0 card, §2 split implications, §3 train/F1/F2/val summary,
§4 "27 vs 1,048 / 80 clips / 16 subjects", §6 epoch/max presentations,
§7 B4 D-letter and B6 2-of-3 instances and claim-ceiling "(F2 swap…)",
§8/§9 swap wording. Everything not listed here stands as frozen.

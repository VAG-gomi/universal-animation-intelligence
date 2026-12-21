# VERIFIER — clean practise 2: spacing+direction objective, fresh exams (frozen before training, 2026-12-19)

Status: **FROZEN BEFORE ANY TRAINING, DOWNLOAD, OR EXAM SCORING** under
this protocol. **AMENDMENT 2026-12-19 appended at end of this file
governs wherever it conflicts with the original text below (original
retained unedited).** Verifier role only; this document trains nothing. Builder
protocol: `docs/CLEAN_PRACTISE2_PROTOCOL.md` (this verifier governs on
conflict). Any change to a bar, metric, split rule, weight, dose, or
threshold after any exam number has been seen burns F1–F3 (§8).

## 0. Short plain card

> Same tiny model, new reward: right amount + right direction, not only
> closeness. Fresh exams: new walking styles, the other ACCAD person
> (swap, not pristine), new CMU people (conditional). A closeness-only
> twin with identical practise decides if the reward itself helped.
> Passing is still not acting, not her likeness, not purpose.

## 1. Why these bars — prior failure, refutation attempts

Prior run (FAIL 0/3 kept): spacing .473/.442/.444 vs band [0.60,1.40],
cos .478/.403/.172, MAE beat freeze ≥10% in E1/E2 only, E2 per-clip B6
failed (3 run clips >1.25× freeze). Reviewer downgrades carried into
this design: MSE-damping diagnosis plausible **not isolated** (hence the
paired MSE-ablation arm, §5/B7 — the only arm that can isolate the
objective); mean-label canon matched only 232/379 (hence action-code
key + match-rate reporting); ledger incomplete (hence separate
reconciled ledger); median-seed was val-median seed, best on 2 test
exams (hence median-of-seeds per metric); near-dup metric inflated
(hence mean-centred, per exam); video discarded z (hence two
projections). Bars below are **not lowered** from prior run: spacing
floor stays 0.60, direction floor stays 0.20, freeze margin stays 10%.
Refutation check: could the new loss game spacing (move right amount,
wrong place)? B1/B2 MAE + B5 direction + B6 per-clip must all hold
simultaneously; could it game direction (tiny correct steps)? B4 spacing
floor blocks it; could it overshoot (step3 failure)? B4 ceiling 1.40 +
B6 block it; could dose/seed shopping fake it? §6–§8 freeze both.

## 2. Material facts (verified from files at freeze)

Old material `examples/clean_data/` (npz sha256 `7e7c43f4…58258`):
174 clips, 1,740 sections W=15 @15 fps, 17 joints. Prior split train
935 / val 212 / test 593 (burned). Inventory: 100STYLE 10 clips/555
sections, one actor (train styles Neutral FW/FR/ID, ArmsFolded, March;
val Elated, Waving; burned-test Proud, Depressed, Old — 60 sections
each except Neutral_ID 15); ACCAD Female1 81 clips/618 sections
(A 171, B 219, C 85, D 143), Male1 69 clips/379 (A 109, B 198, C 72, no
D); CMU 14 clips/188 sections (10 burned-train subjects 62, val 14/15
92, burned-test 54/60 34), conditional provenance. `Dataset_List.csv`
on disk lists ~100 styles, 10 downloaded. Pseudo-replication bound
stands: sections from few people are not independent samples; no
iid-section statistics; clip-cluster bootstrap only where clips ≥10
(F2), per-clip numbers themselves elsewhere.

## 3. Split — fresh-exam definition and contamination tiers

Full rules in protocol §4; verifier summary (asserted in code):
- **Train 1,048** = 100STYLE old 555 + ACCAD Male1 305 + CMU old 188.
  Burned test/old val train now; they are never scored again.
- **F1 PRISTINE** 100STYLE: 3 never-downloaded FW styles by alphabetical
  qualification rule (expected Aeroplane/Akimbo/Angry), ≥30 sections
  each. **F3 PRISTINE+CONDITIONAL** CMU: 2 never-used subjects by
  ascending-ID rule, ≥15 sections each. Names/IDs chosen blind from
  lists; motion never inspected for selection (style descriptions were
  visible — disclosed, not hidden).
- **F2 SWAP, NOT PRISTINE** ACCAD Female1 618/81, excluded from new
  train/val. Fresh to the new model; programme-contaminated (prior
  model trained on her). The words "swap exam, not pristine" travel
  with every F2 claim. D-letter subgroup (143) reported separately as
  unseen-action + unseen-subject.
- **Val**: 2 next new 100STYLE styles + ACCAD Male1 carve 74 sections
  (sorted-clip index ≡4 mod 5: A14_StandToSkip, A4_LookAround,
  A9_LieDown, B14_WalkTurnRight135, B19_WalkToPickUpBox_Working,
  B23_SideStepRight, B2_WalkToStand, B7_WalkBackTurnForward, C03_Run,
  C08_RunBackToStand, C13_RunTurnLeft135, C18_RunTurnChangeDirection,
  C23_PutDownBoxToRun) + 1 next new CMU subject. Val gates per
  subgroup; val material never becomes exam.
- Acquisition failure (<3 F1 / <2 val styles / <3 CMU qualifying) =
  **STOP, report blocked**. Substituting recycled material as "fresh"
  is a kill (§8), not a fallback.
- Exam metrics of any kind are forbidden before predictions are hashed;
  preparation may record existence, frames, sections, hashes only.

## 4. Objective and capacity (frozen)

Loss exactly as protocol §2: `L = 400·L_pos + 1.0·L_dir + 1.0·L_space`
(per-step flattened direction cosine above train-τ mask; per-joint-group
log spacing ratio, ε=1e−4, clip [0.05,4]). No weight search anywhere.
Ablation `400·L_pos`, everything else paired-identical. Model mandated
identical to prior run (27 params, same features/init/Adam lr0.01/
batch1/gain clip). **Cap ≤32 scalars** incl. stored retrieval scalars
(one stored section = 765 > cap: retrieval banned here). Report 27 vs
1,048 sections, vs train clips (10+56+14=80), vs train subjects
(1 actor + Male1 + 14 CMU = 16). Gradient finite-difference check
recorded pre-training. Cross-run (vs prior FAIL) comparisons are
descriptive only — split changed too; B7 is the objective evidence.

## 5. Arms, controls, metrics

Arms (3 seeds 11/22/33, paired): main, MSE ablation, shuffled (full
loss, context↔future perm seed 999), 1-epoch checkpoint of main.
Controls: freeze, mean-label (action-code key `^([A-D])0*(\d+)`, <3
train sections/unmatched/100STYLE-unseen/CMU → global mean, match rate
reported per exam), constant-velocity guard. Metrics per exam,
median-of-3-seeds per metric, all seeds shown: MAE (frames 8–14 ×17×3,
mean over sections; median too), spacing ratio (mean predicted step
length ÷ mean true, steps 7→14), direction cos (flattened step cosine,
true-norm > τ mask, coverage %), per-clip MAE vs freeze, per-style (F1),
per-letter (F2), per-subject (F3) breakdowns. **Never pooled**: no
pooled exam headline; equal-weight subgroup means only where §6/B7 say
so, labelled as such.

## 6. Dose, selection, val gate

Epoch = 1,048 presentations; ladder 1/5/10/20/50 (max 52,400/arm-seed);
ledger separate + reconciled to the presentation (protocol §10).
Selection: lowest equal-weight mean of val-subgroup MAE/freeze ratios,
ties → smaller dose; same dose all trained arms. Val gate (all, at
selected dose, median-seed) else exams unopened: MAE ≤0.95×freeze each
subgroup and ≤0.90× equal-weight; ≤0.95×shuffled equal-weight; spacing
[0.55,1.45] each subgroup; cos ≥0.20 each subgroup; main spacing closer
to 1 than ablation by ≥0.05 equal-weight. Repetition claim needs
selected dose >1 and ≥5% val-score gain over 1-epoch.

## 7. Bars B1–B7 (per exam, median-of-seeds, unless stated)

- **B1 beats freeze:** MAE ≤ 0.90 × freeze MAE.
- **B2 beats mean-label:** MAE ≤ 0.95 × mean-label MAE (match rate
  printed beside it; if F2 match rate <80% of sections, B2 is labelled
  "vs mostly-global mean" — a wording bound, not a pass/fail change).
- **B3 beats shuffled:** MAE ≤ 0.95 × shuffled MAE, and shuffled must
  not pass B1.
- **B4 spacing:** ratio in **[0.60, 1.40]** and closer to 1 than
  shuffled. Sub-floors: each F1 style and each F3 subject spacing in
  [0.50, 1.50]; F2 D-letter spacing ≥ 0.50. Sub-floor breach = B4 fail.
- **B5 direction:** cos **≥ 0.20** and ≥ shuffled cos + 0.10.
- **B6 no catastrophic clip:** every clip MAE ≤ 1.25 × its freeze MAE;
  and clip win-rate (main < freeze) ≥ 70% of F2 clips, ≥ 2 of 3 F1
  styles, and each F3 subject MAE ≤ 1.05 × its freeze MAE.
- **B7 objective effect (vs MSE ablation, same exam):** main spacing
  closer to 1 than ablation by **≥ 0.10 absolute**, main cos ≥ ablation
  cos − 0.02, main MAE ≤ 1.05 × ablation MAE. (Amount bought by
  wrecking direction/MAE does not count.)
- CV guard: if main MAE > 1.05 × CV MAE in an exam, that exam's claim
  downgrades to "beats freeze/controls, not trivial extrapolation",
  even if B1–B6 pass.

Verdicts (frozen): exam PASS = B1–B6 all pass in that exam.
**FULL PASS** = 3/3 exams PASS **and** B7 passes in ≥2/3 exams including
≥1 pristine exam (F1/F3) **and** no exam's spacing is farther from 1
than ablation by >0.05. 3/3 exams but B7 rule unmet = "practise PASS,
objective effect NOT shown". 2/3 exams = partial, failed exam named in
headline, never dropped. ≤1/3 = FAIL. Claim ceiling on FULL PASS: "a
27-parameter model, practised with counted repetition on clean licensed
sections under a spacing+direction objective, forecast 7 frames with
right amount and direction better than controls and its MSE-only twin on
fresh unseen styles/subjects in this material (F2 swap, F3 conditional)."
Not acting, not purpose, not likeness/anatomy (UNKNOWN), not avatar
transfer; step3 unseen FAIL stands; owner eye UNJUDGED; own capture
(Q3) remains the likeness/words path.

## 8. Kill criteria (any one kills the claim for this run)

Params >32 or uncounted capacity; ledger irreconcilable / unlogged
presentations / dose >50; weight/architecture/optimiser deviation from
§4; label/future/subject leak; AIST in any input; burned-test section
scored; exam clip/style/subject in train or val; recycled material
substituted as fresh; exam metric computed before predictions hashed;
val gate failed but exams opened; shuffled within 2% of main MAE in
≥2 exams or shuffled passes B1 anywhere; freeze beats main (B1 fail)
in ≥2 exams; spacing outside [0.40, 1.60] in any exam; cos ≤ shuffled
in ≥2 exams; pooled-only reporting; dropped exam/seed/arm/subgroup;
any post-scoring retune/reseed/rescore presented as this run's result.
Kill = FAIL with triggering numbers, artefacts kept, no rerun under a
new name on F1–F3; a new attempt needs new bars before training and,
once scored, fresh exam material again.

## 9. Required report (builder → verifier/reviewer)

Per protocol §10, plus: this verifier + protocol hashes; split-manifest
hash and acquisition log (every candidate style/subject considered,
qualify/reject reason — existence/frames/mapping only); val gate table;
per-exam B1–B7 table with margins, not just pass/fail; ablation table
beside main everywhere spacing/cos/MAE is claimed; attribution (100STYLE
CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State; CMU acknowledgement +
conditional); bounds restated (pseudo-replication, whole-clip
normalisation, F2 swap-not-pristine, F3 conditional, style-name
visibility, likeness/anatomy UNKNOWN, owner UNJUDGED, step3 FAIL).
Video per protocol §9 (predeclared section, 4 panels, 2 projections).

---

## AMENDMENT 2026-12-19 — pristine ACCAD Male2 F2, expanded F1, Female1 returns to train (before any download/training/scoring)

Basis: `RESEARCHER_CLEAN_PRACTISE2.md` (nothing fresh on disk; ACCAD
Male2 = 149 BVH, unseen subject, CC BY 3.0, downloadable — strictly
better than the Female1 swap; ~92 unseen 100STYLE styles; CMU fresh
subjects conditional). No download/training/preparation/scoring has
happened under this verifier or this amendment. **This amendment governs
on conflict; original text above is retained for audit.** Operational
detail: protocol `docs/CLEAN_PRACTISE2_PROTOCOL.md` Amendment A2–A7;
numbers below are identical and asserted there.

### V-A1. Unchanged (bars not lowered, objective not retuned)

Model/features/init/Adam/gain clip (27 params, cap ≤32, retrieval
banned); loss `L = 400·L_pos + 1.0·L_dir + 1.0·L_space`, ablation
`400·L_pos`, no weight search; arms/seeds 11/22/33 paired, shuffled
perm seed 999, freeze/mean-label/CV controls, median-of-seeds per
metric; dose ladder 1/5/10/20/50 **epochs**, val-only selection rule,
val-gate thresholds; B1/B2/B3/B5/B7 thresholds, CV guard, verdict
structure (exam PASS = B1–B6; FULL PASS = 3/3 + B7 ≥2/3 incl. ≥1
pristine + no spacing regression >0.05 vs ablation); kill criteria
except restatements in V-A5; F3 CMU pristine + conditional **with bars**
(researcher diagnostic-only demotion not adopted — it would change the
verdict rule; separate amendment required before download if wanted).
Researcher velocity-Huber/α-β-grid/gain-tightening/burned-dev selection
also not adopted: the frozen objective is the isolated variable, and
the paired ablation, not a dev grid, is the evidence. Refutation
recheck: more ACCAD train weight (below) could shift the objective's
operating point, but main/ablation/shuffled share data/dose/order, so
B7 attribution is intact; cross-run comparison stays descriptive only.

### V-A2. Train 1,666; Female1 returns (supersedes §3 train, §4 counts, §6 epoch)

Female1 is no longer an exam, so excluding her has no purpose: all
seen material trains, only fresh material is exam/val.
Train = 100STYLE old 555 (10 clips) + ACCAD Female1 618 (81) + ACCAD
Male1 minus val carve 305 (56) + CMU old 188 (14) = **1,666 sections,
161 clips, 17 subjects** (actor1 + Female1 + Male1 + 14 CMU). Report
27 params vs 1,666/161/17. Epoch = 1,666 presentations; ladder maxima
1,666/8,330/16,660/33,320/**83,300** per arm-seed; ledger reconciles
to epochs × 1,666, mismatch of 1 = invalid. τ by the unchanged rule
from the new train; mean-label keys from the new train (Female1 codes
included; <3-section/unmatched/100STYLE-unseen/CMU → global mean,
match rate reported, B2 <80% wording stands). ACCAD val carve 74 and
its clip list are unchanged; val gate subgroups/thresholds unchanged.

### V-A3. F1 expanded: 8 styles × 15 = 120, effective N = 8 (supersedes §3 F1/val)

Blind alphabetical qualification rule unchanged in kind (skip 8 seen
style names — Neutral, ArmsFolded, March, Elated, Waving, Proud,
Depressed, Old; `<Style>_FW.bvh` exists, ≥450 frames_out, mapping
succeeds): **first 8 qualifying → F1, next 2 → val**. Expected F1:
Aeroplane, Akimbo, Angry, ArmsAboveHead, ArmsBehindBack, ArmsBySide,
Balance, BeatChest; expected val: BentForward, BentKnees (names/
descriptions and FW span lengths were visible on disk; motion never
inspected; rule governs over expectation, skips logged). F1 cap:
first 15 sections/style → **120 sections exactly, effective N = 8
styles** (styles, not sections, are the independent unit; same actor,
locomotion only). Val cap: first 30 sections/style → **60 sections,
effective N = 2 styles**, bound disclosed. F1/val tails are burned as
styles, never future unseen-style exam, never train/val here.
<8 F1 or <2 val qualifying = **STOP, blocked** (V-A5).

### V-A4. F2 pristine Male2 (supersedes §3 F2 swap, §7 D-letter instance, claim wording)

Female1 swap exam abolished; "swap exam, not pristine" must not be
used for F2. F2 = ACCAD Male2, pristine unseen subject, CC BY 3.0.
Blind rule (protocol A4, summarised): inventory bundle filenames only;
prepare primary clips only; non-primary clips unprepared/uninspected/
unscored reserve, names+count logged. Label action code
`^([A-D])0*(\d+)`; clip qualifies iff obtainable, mapping succeeds,
≥30 frames_out; per-clip cap first 10 sections. **Tier F2-A:** if ≥6
qualifying A/B/C clips (families in both train ACCAD subjects) and
≥100 capped sections, F2 = all qualifying A/B/C clips; target ≥25
clips (expected ≥40/≥200 sections), 6–24 clips = "thin exam" wording,
bars unchanged, no widening to D/other to reach target. **Tier F2-B**
only if F2-A floors unmet: all qualifying Male2 clips, same cap/floors,
per-family reporting, wording "pristine unseen subject, partly unseen
action (fallback tier)". Tier decided from filename codes +
qualification counts only, logged before training, never revisited
after a metric exists. Effective N: 1 subject; clips = action variety.
Per-family and per-clip reporting; never pooled.
Bar instances restated, thresholds unchanged: B4 sub-floors = each of
8 F1 styles and each F3 subject spacing in [0.50, 1.50], each F2
family with ≥10 sections in [0.50, 1.50] (<10 reported only); B6 =
every clip ≤1.25× freeze, F2 win-rate ≥70% of clips, **≥6 of 8 F1
styles** win (75%, not lower than 2/3), each F3 subject ≤1.05× freeze.
FULL PASS claim ceiling: "a 27-parameter model, practised with counted
repetition on clean licensed sections under a spacing+direction
objective, forecast 7 frames with right amount and direction better
than controls and its MSE-only twin on fresh unseen styles/subjects
in this material (F2 pristine unseen subject, tier named; F3
conditional)." Not acting/purpose/likeness/anatomy (UNKNOWN); step3
unseen FAIL stands; owner eye UNJUDGED; Q3 own capture remains the
likeness/words path. Short plain card: "Same tiny model, new reward:
right amount + right direction, not only closeness. Fresh exams: new
walking styles, a new ACCAD person, new CMU people (conditional). A
closeness-only twin with identical practise decides if the reward
itself helped. Passing is still not acting, not her likeness, not
purpose."

### V-A5. Net-displacement diagnostic; STOP/kills; report (supersedes §8/§9 instances)

Anti-jitter guard adopted as **reported diagnostic + wording guard,
not a bar** (net displacement of root-relative cyclic joints can
legitimately be small; no calibrated threshold exists): per exam and
subgroup, main/ablation/shuffled/freeze/CV,
`net_ratio = mean‖P_7−X_7‖ / mean‖Y_7−X_7‖` over sections×joints
(ratio of means), denominator and mean per-section flattened net
cosine with coverage reported (protocol A6). If B4 passes but main
net_ratio ∉ [0.40, 1.60], headline must add "net-displacement check
outside [0.40, 1.60]: jitter/overshoot not excluded" and "right
amount" is not claimed unqualified for that exam; verdict unchanged.
**Acquisition failure = STOP before training, report blocked, no
recycled substitution:** <8 F1 styles, <2 val styles, F2 floors unmet
in both tiers, Male2 unobtainable or not CC BY 3.0 at acquisition, or
<3 qualifying CMU subjects. Female1-swap/CMU/recycled-style substitution
or filter widening beyond V-A4 presented as fresh = kill. Other kills
stand, exam-absence now naming Male2/F1 styles/F3 subjects; Female1 in
val/exam = kill. Integrity asserts: train 1,666 (555/618/305/188),
ACCAD val 74, 100STYLE val 60, F1 120, F2 manifest ≥100 sections/≥6
clips with tier, F3/val-CMU manifest counts, no split overlap, params
27, gradient check, per-exam near-duplicate report. Report adds: F2
tier + filename-inventory hash + acquisition log (every candidate,
qualify/reject reason — existence/frames/mapping only), net-displacement
table, attribution incl. ACCAD Male2 CC BY 3.0, bounds (pseudo-
replication with effective N per exam, whole-clip normalisation, F2
tier/thin wording if applicable, F3 conditional, style-name visibility,
likeness UNKNOWN, owner UNJUDGED, step3 FAIL). Hash verifier + protocol
**including amendments** before acquisition (protocol §8 step 1).
Superseded: §0 card; §3 train/F1/F2/val; §4 1,048/80/16 counts; §6
epoch 1,048/max 52,400; §7 B4 D-letter, B6 2-of-3, "(F2 swap…)"
ceiling; §8/§9 swap instances. All else stands as frozen.

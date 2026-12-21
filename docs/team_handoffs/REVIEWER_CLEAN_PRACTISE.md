# REVIEWER — clean practise training (independent, 2026-12-19)

Read: `docs/CLEAN_PRACTISE.md`, `CLEAN_PRACTISE_PROTOCOL.md`,
`VERIFIER_CLEAN_PRACTISE.md`, `RESEARCHER_CLEAN_PRACTISE.md`,
`examples/clean_practise/train.py`, `results.json` (+ `results_val.json`,
prediction shapes/hash, label table, video probe — read-only).
**No retraining, no tuning, no test rescoring with new arms. Test burned.**
Method: recompute bars/ratios from `results.json`, inspect code paths,
check hashes, label canonicalisation collisions, near-dup metric, video.

## Verdict on the verdict: CONFIRM FAIL 0/3, no kill criterion

Every exam fails B4 spacing band [0.60,1.40] (E1 .473, E2 .442, E3 .444),
so 0/3 pass regardless of every other dispute below. Recomputed bars from
stored numbers match stored bars exactly: E1 B1B2B3B5B6 pass/B4 fail;
E2 B1B2B3B5 pass/B4+B6 fail; E3 B3B6 pass/B1B2B4B5 fail; CV guard passes
all three (main/CV MAE ratios .77/.63/.70). Kill check: spacing inside
[0.40,1.60] all exams; shuffled never within 2% (main/shuffled
.66/.79/.81) and never passes B1; direction cos > shuffled all exams;
B1 fails in 1 exam only (E3, main/freeze .983). "No kill, FAIL kept"
is correct. PASS required 3/3; partial required 2/3. Neither is near:
the spacing shortfall is ~0.13–0.16 below band in every exam, far
outside seed noise (per-seed MAE spread ≤2.5% relative per exam).

## Confirm / downgrade per claim

**Param count — CONFIRM.** theta 7×3=21 + gain 6 = 27, ≤32 small tier,
≤93 cap. No retrieval/prototypes/embeddings; features and joint groups
fixed; init hand-set, not fitted. Minor: gain×theta has one redundant
scale degree of freedom (effective ≈26) — helps, not hurts, the count.
Ratios 27/935, 27/96, 27/12 reported as required. Mean-label/global-mean
scalars are control capacity, not model capacity — correctly uncounted,
but see B2 downgrade below.

**Dose ledger — arithmetic CONFIRM, completeness DOWNGRADE.** Code asserts
per-section counts uniform and summing to epoch×935 for both arms, all
3 seeds, all ladder points; selected 50×935=46,750. But the saved ledger
does not meet verifier §4/§10 contents: no per-checkpoint breakdown by
dataset/subject/label/clip, no optimiser steps/batch/LR/seeds in the
ledger (inferable from protocol: batch1, Adam lr0.01), and
`breakdown_train` 618/255/62 is hardcoded in code, not computed/asserted
(I verified it against `sections.json`: true). Ledger is embedded in
`results.json`, not a separate machine-readable file. Arithmetic is
sound; the artefact is thinner than frozen requirements.

**Label/future leak — CONFIRM none in the model.** Features use frames
0–7 only (`v_last` 7−6, `v_mean` 7−0, `accel`); anchor is frame 7; no
label/clip/subject/dataset input; train targets only in training.
Whole-clip height normalisation non-causality disclosed in verifier,
protocol-adjacent doc, and report — no causal claim made. Split asserts:
counts 935/212/593, exam counts 180/379/34, clip in one split, AIST
substring absent, npz sha asserted by 8-char prefix only (full hash not
asserted in code). Burned-CMU-in-train-only and non-overlap are trusted
from material, not asserted here. Shuffled arm permutes futures while
keeping original frame-7 anchor — a valid context↔future shuffle per
verifier, though targets are anchor-inconsistent by construction.

**Val gate — CONFIRM PASS, correctly applied.** Main/freeze .826
(≤.90), main/shuffled .732 (≤.95), subgroups .790 (100STYLE) and .881
(CMU) vs freeze — both beat freeze by >10%, stronger than the
"not lose" subgroup bar. `results_val.json` matches the val subset of
`results.json` with exams/verdict null, consistent with gate-before-test
ordering in code; prediction npz sha256 in results matches the file on
disk, and code hashes predictions before scoring. Bound stands: val has
no ACCAD, and val was reused for dose selection, median-seed selection,
and the gate (all verifier-allowed).

**Median seed — DOWNGRADE the reading.** Reported test metrics are the
single seed that was median on val (seed 33), not median-of-seeds on
test. On test MAE seed 33 is median in E1 but best of three in E2
(.02043 vs median .02045) and E3 (.03301 vs median .03331) — mildly
optimistic, no bar flips (E3 B1 fails at any seed; B4 fails everywhere
by a wide margin). Per-seed spacing/cos/bars were not stored, so
median-seed B4/B5 cannot be verified from artefacts; 1-epoch and
shuffled arms likewise report seed 33 only. Protocol doc says "median
seed 33" honestly; verifier §4 "verdict on the median" is only
approximately honoured.

**Mean-label canonicalisation — DOWNGRADE B2 (verdict unaffected).**
The alpha-only canon was predeclared in the protocol, so this is a
design flaw, not post-hoc tuning — but it is a poor mapping:
only 232/379 E2 sections match a train mean; 147 fall back to global
mean because Female1/Male1 naming differs beyond alpha-stripping
(`A04_Look` vs `A4_LookAround`, `B16_WalkTurnChangeDirection` vs
`B16_WalkTrunChange`, `B19_..._Working`, `A15_..._Take_001`,
Back vs Backwards variants). Six canon keys collide distinct actions
(turn-left/right 45/90/135 merged, 22+24 train sections; run-turn
angles likewise). An undisclosed `len>=3` threshold forces 7 more
train keys to global. So E2 B2 (.02043 vs .95×.02483) shows beating a
blurred, 39%-global mean-label control, not a proper per-action mean.
E1/E3 mean-label is global-mean by design (unseen styles / conditional
CMU unknown) — B2 there is really "beats global mean". Margin is large
(main/mean .82 E2) and B4 fails regardless, so FAIL stands; do not
quote B2 as clean evidence against a well-built mean-label arm.

**Spacing/direction metrics — CONFIRM implementation.** Spacing =
ratio of mean step lengths over steps 7→14, as frozen; B4's
closer-to-1-than-shuffled sub-condition passes all exams — band alone
fails. Direction: flattened 17×3 step cosine, mask true norm >
train-median step norm ×0.1 (threshold 0.00746, hence coverage
1.0/0.865/0.996, reported). Freeze cos=0 by construction. E3 B5 fails
on the ≥0.20 floor (.172) while passing shuffled+0.10. Note CV
direction cos E3 .174 ≈ main .172 and E1 .241: direction is not beyond
trivial extrapolation everywhere, though MAE beats CV clearly.

**Repetition claim — CONFIRM narrowly, DOWNGRADE strength.** Frozen bar
met on val median: 50ep vs 1ep −5.70% (≥5%); mean-of-seeds −5.46%.
But per-seed gains are 5.19/3.16/7.90% (seed 22 fails the bar alone),
5 epochs already gives −5.08% median, and 50 vs 5 epochs is only
−0.65% — dose selection "by a hair" as the doc admits. Test (seed 33,
whose 1-epoch val was the worst seed): E1 +4.92%, E2 +4.54%,
E3 −10.69% (repetition hurt, conditional CMU). Allowed claim is exactly
the doc's bounded one: repetition helped on val under the frozen rule,
most gain by 5 epochs, not shown on E3, 50 repeats not shown necessary.
Any "50 repeats taught her" reading is refuted by the ladder itself.
Also: 1-epoch arm is a checkpoint of the same trajectory, not an
independent arm — matched-init, arguably stricter, but say so.

**Diagnosis ("MSE damping; more dose will not fix amount") — DOWNGRADE
to plausible, not established.** Spacing ~0.44–0.47 with cos .40–.48
(E1/E2) is consistent with conditional-mean damping, but the run does
not isolate it: linear damped-velocity model class, feature set,
horizon coefficients, Adam lr, and gain clip are unseparated
alternatives; theta/gain values were not saved for inspection.
Spacing-by-dose was not reported (1ep spacing ~0.20 → 50ep ~0.45, so
dose did roughly double amount); flat MAE 5→50 does not by itself prove
spacing plateaued. "Objective/substrate must change" is a reasonable
next hypothesis under new bars/fresh material, not a finding.

**Near-duplicate — DOWNGRADE evidence, no exact dup found.** Reported
max cos .996 / median-max .981 uses raw uncentred context positions on
every second joint (subsample undisclosed in report), pooled over test
with no per-exam split or distance distribution — verifier asked for
more. Raw-pose cosine is inflated by the shared upright skeleton.
My read-only check: zero exact context duplicates test-vs-train;
mean-centred all-joint context max .993, median-max .885; frame-diff
context max .953, median-max .710 (E3 conditional CMU lowest:
.759/.445). High similarity is same-actor/same-action-family structure
under clip/style/subject splits, not demonstrated duplication; but
"near-dup checked" overstates what the reported metric can show.
Direction of bias matters: any residual similarity would inflate
scores, and the run still failed — FAIL is conservative here.

**Video validity — file CONFIRM, informativeness DOWNGRADE.**
`ffprobe`: h264, 900×340, 15 frames, 5 fps, 3.0 s, decodes clean.
Predeclared first E2 section (`accad__Male1_A10_LieToCrouch`, start 0);
panels actual/model/freeze share frames 0–7 then diverge; stored
`main` equals seed-33 slice of `main_all_seeds`. But it is a lying
clip projected x–y while its extent is mostly in z (−0.66..0.59,
discarded) and y spans only −0.07..0.05 inside ylim [−0.1,1.15] —
the skeleton is a thin band in mostly empty axes; amount/direction
cannot be judged from it. It is a valid artefact, not owner-eye
evidence. Owner remains UNJUDGED; do not spend his verdict on this clip.

**Researcher connection — deviation honestly declared.** Retrieval/
purpose-selection learner was rejected under the verifier capacity cap;
what ran is a purpose-free velocity calibrator (frames 0–7, no label,
no spaced-vs-massed factor, uniform-per-section not inverse-clip
weighting, no dev split). That is verifier-legal and doc-declared, but
nothing here tests purpose selection, spaced practise, or the newborn
selector slot. Claim ceiling is skeleton-space forecast vs controls.

**Missing artefacts for full §10 compliance:** config/train.py hash in
results (protocol sha256 `0b0009e7…` verified against file; current
train.py sha256 `32bec5c1…` unrecorded), theta/gain, per-seed
spacing/cos, full ledger fields, per-exam near-dup distribution,
mean-label match rate. None plausibly flips FAIL 0/3; all limit reuse.

## Bottom line

CONFIRM: FAIL 0/3 kept, no kill, 27 params, dose arithmetic, no
label/future leak in model, val gate PASS, spacing/direction metric
implementation, B6 exactly 3 E2 run clips >1.25× freeze
(C03_Run 1.311, C14_RunTurnRight90 1.273, C18_RunTurnChangeDirection
1.278; 24/69 E2 clips main>freeze at all), bounds restated
(93% two people, whole-clip normalisation, val no ACCAD, CMU
conditional, likeness/anatomy UNKNOWN, owner UNJUDGED, step3 FAIL
stands, attribution present).
DOWNGRADE: B2 mean-label control quality, ledger completeness,
median-seed strictness, repetition strength/50-dose necessity,
MSE-damping diagnosis certainty, near-dup evidence, video as visual
evidence. Test is burned; any spacing-aware-loss or chunk-selection
successor needs new bars before training and fresh exam material.

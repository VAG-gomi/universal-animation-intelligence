# Clean practise training — FAIL kept (2026-12-19)
Protocol CLEAN_PRACTISE_PROTOCOL.md (sha256 0b0009e7…), bars
team_handoffs/VERIFIER_CLEAN_PRACTISE.md, researcher connection map
team_handoffs/RESEARCHER_CLEAN_PRACTISE.md. Deviation: retrieval
library rejected under verifier capacity cap; 27-param calibrator
(coeff 7x3 + 6 joint-group gains), frames0-7->8-14, no label input.
Attribution: 100STYLE Ian Mason CC BY 4.0; ACCAD/OSU CC BY 3.0;
CMU mocap.cs.cmu.edu NSF EIA-0196217, conditional provenance.

## Short plain card
> She practised clean real movement 50 repeats, counted exactly.
> She now moves right direction and beats staying still on unseen
> style + unseen person. But amount too small: about half spacing.
> Third exam (CMU) failed. FAIL kept. Not acting, not her likeness.

## Dose
Ladder val median MAE: 1ep .02637, 5 .02503, 10 .02501, 20 .02505,
50 .02487 selected (46,750 presentations, uniform per section,
ledger asserted). Repetition vs 1 epoch on val +5.7% (>=5% bar),
but ladder flat after 5 epochs: most gain by 5, 50 chosen by hair.
Val gate PASS: main .02487 vs freeze .03011, shuffled .03395;
subgroups 100STYLE .02558<.03238, CMU .02394<.02715. Val has no ACCAD.

## Per-group exams (never pooled), median seed 33
| exam | main | 1ep | shuffled | freeze | mean-label | CV | spacing | cos | bars |
|---|---|---|---|---|---|---|---|---|---|
| E1 100STYLE unseen style 180 | .01443 | .01517 | .02193 | .01765 | .01770 | .01877 | .473 | .478 | B1B2B3B5B6 pass, B4 FAIL |
| E2 ACCAD unseen subject 379 | .02043 | .02140 | .02584 | .02338 | .02483 | .03256 | .442 | .403 | B1B2B3B5 pass, B4+B6 FAIL |
| E3 CMU unseen subjects conditional 34 | .03301 | .02982 | .04067 | .03357 | .03356 | .04729 | .444 | .172 | B3B6 pass, B1B2B4B5 FAIL |
Verdict FAIL 0/3 exams pass all bars. No kill criterion triggered
(spacing >0.40, shuffled far, freeze beaten 2/3) but PASS requires
3/3. E2 B6: 3 run clips model >1.25x freeze. E3 repetition hurt:
1-epoch .02982 beat 50-epoch .03301 there.
Diagnosis: direction learned (cos .40-.48 E1/E2 vs shuffled
.08-.22), amount shrunk ~half — MSE damping again, opposite of
step3 overshoot. More dose will not fix amount; objective/substrate
must change (spacing-aware loss or purpose-selected chunks) under
new bars + fresh exam material, test now burned for tuning.
Bounds: 93% train 2 people pseudo-replication, whole-clip height
normalisation non-causal disclosed, near-dup max cos .996 median
.981 (same-actor/style similarity), likeness/anatomy UNKNOWN,
owner UNJUDGED, step3 unseen FAIL stands, mocap->avatar unproven.
Files examples/clean_practise/{train.py,results.json,results_val.json,
test_predictions.npz,skeleton_E2_actual_vs_model_vs_freeze.mp4}

## Reviewer downgrade (team_handoffs/REVIEWER_CLEAN_PRACTISE.md)
FAIL 0/3 confirmed, no kill, 27 params, dose arithmetic, no leak,
val gate correct. Downgrades: mean-label canon matched only 232/379
E2 (B2 weaker than claimed); saved ledger incomplete vs verifier
fields; median seed best on E2/E3 test (no bar flips); repetition
gain mostly by 5 epochs, 50-vs-5 only 0.65%, E3 hurt; MSE-damping
diagnosis plausible not isolated, "more dose will not fix" unsupported;
video lying clip x-y projection not owner-eye evidence.

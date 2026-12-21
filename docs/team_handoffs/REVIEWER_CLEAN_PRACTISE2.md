# REVIEWER — clean practise 2 (independent, 2026-12-19)

Read: amended protocol `docs/CLEAN_PRACTISE2_PROTOCOL.md`, amended
verifier `docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md`, researcher
handoff, `docs/CLEAN_PRACTISE2.md`, prior `docs/CLEAN_PRACTISE.md` +
its reviewer, `examples/clean_practise2/run.py`, and
`{results,ledger,split_manifest,acquisition_log,config}.json`.
**No retraining, no rescoring with new arms/settings, no tuning.**
Method: recomputed every exam metric/bar from the stored
`exam_predictions.npz` + `prepared_sections.npz` (hashes below),
recomputed val-ladder/gate arithmetic from `results.json` (val
predictions are not stored), verified ledger/split/acquisition
artefacts and code paths, probed + frame-extracted the video.
F1–F3 are now burned for tuning; any successor needs fresh material.

## Verdict on the verdict: CONFIRM FAIL 1/3, no kill

Recomputation from stored predictions reproduces every stored exam
MAE/spacing/cos/net value exactly (diff 0.0 at float precision) and
every bar: **F1 PASS B1–B6 (+B7, CV guard); F2 FAIL B6 only of
B1–B6 (B7 also fails); F3 FAIL B1 only of B1–B6 (B7 passes).**
≤1/3 = FAIL under the frozen verdict rule; the FULL-PASS B7 rule
(≥2/3 incl. pristine, no spacing regression >0.05) is in fact met
(B7 2/3, spacing gain +0.42…+0.44 everywhere) but cannot rescue
1/3 exams. Kill check refuted one by one: shuffled/main MAE
1.54/1.42/1.49 (never within 2%, never passes B1: shuffled/freeze
1.33/1.19/1.37); B1 fails in 1 exam only; spacing 0.906/0.914/0.909
inside [0.40,1.60]; cos ≫ shuffled (−0.022/−0.009/−0.023);
27 ≤ 32 params; ledger reconciles (below). "Kill criteria
triggered: none" is correct. Per-seed sensitivity (my recompute):
F1 passes B1/B6 at every seed; F2 has 6 clips >1.25×freeze at
every seed (median composite: 6, see downgrade 6); F3 B1 ratio
0.908/0.921/0.916 — fails at every seed, though narrowly (bar
0.90). No seed choice flips any exam; median-of-seeds-per-metric
(a composite, not one real model) is not load-bearing here.

## Claim-by-claim: confirm / downgrade

**"Spacing fixed" — CONFIRM bounded, with the cost stated.**
Main spacing 0.906/0.914/0.909 (band [0.60,1.40], all sub-floors
pass: F1 styles 0.846–0.943, F2 families A 1.004/B 0.856/C 0.954,
F3 subjects 0.959/0.888) vs paired MSE ablation 0.489/0.471/0.473
— the prior run's ~0.44–0.47 half-amount reproduced in the twin,
removed in main, on fresh material. This is the first isolated
objective evidence in the programme: identical 27-param model,
init, data, per-seed order (same RNG permutation sequence),
dose; only `L_dir+L_space` differs. Refutation attempts:
(i) jitter inflation — net_ratio 0.622/0.616/0.565, inside the
[0.40,1.60] guard and above ablation (0.432/0.462/0.395), so
path amount is not pure jitter; but net displacement is still
only ~0.6 of true while path spacing is ~0.91, and net cos is
*below* ablation in F1 (0.239 vs 0.328) and F3 (0.178 vs 0.243)
— "right amount" holds for step path length, not for net
displacement; do not quote it unqualified beyond the guard
wording. (ii) bought by wrecking MAE/cos — main MAE is slightly
*worse* than ablation in all exams (ratios 1.009/1.016/1.009,
inside B7's 1.05), cos better in F1/F3 (+0.042/+0.036) but
worse in F2 (−0.028, breaching B7's −0.02 by 0.008 — that, not
spacing, is why F2 B7 fails). (iii) L_dir vs L_space are bundled;
which term fixed spacing is NOT isolated. (iv) spacing is in the
loss, so the result is "the objective transfers to fresh
styles/subject", not a discovery that amount self-organises.
Allowed wording: spacing+direction objective moved fresh-exam
spacing from ~0.47 (twin) to ~0.91 at ~1% MAE cost, direction
mixed. Not "amount solved".

**Fresh exam / contamination — CONFIRM, with bounds.**
Hashes verify: protocol `ca0486a6…`, verifier `57d29d06…`,
split manifest `67b809c0…`, config `3b81a82f…`, predictions
`73f91725…` all match files on disk. Split recomputed from
manifest: train 1,666 (555/618/305/188), val 60/74/17, F1 120
(8×15), F2 277 (66 clips, tier F2-A), F3 74 (subjects 01:22,
17:52); no clip in two splits, no overlapping sections, Male2/
F1 styles/F3+val CMU subjects absent from train, Female1 train
only, AIST absent, 161 train clips / 17 subjects. Acquisition
log supports blind selection: F1/val are the first 10 qualifying
alphabetical FW styles exactly as amended (Aeroplane…BeatChest,
val BentForward/BentKnees; ArmsFolded skipped-seen); Male2
bundle inventoried by filename (149 BVH), A/B/C qualification by
mapping/frames only (66 qualify, 3 rejected <30 frames, 83
non-primary names logged unprepared); CMU ascending-ID with
12 frame-count rejects + 04 404 before 01/17 F3 and 24 val.
Code order hashes predictions before any exam scoring; τ
(recomputed 0.0079530424), mean-label keys, video axes are
train-only; no label/future/root input (features frames 0–7).
Bounds that must travel: style names/descriptions + frame spans
were visible (rule, not inspection, chose); rejected CMU
subjects were downloaded (burned as fresh candidates, unstated
in report); F1/val style tails and Male2 non-primary clips are
reserve/burned per amendment; near-duplicate mean-centred
context cosine is still high (max 0.995–0.998, median-max
0.965/0.978/0.967, exact duplicates 0 — recomputed identical):
same-actor/same-action-family similarity, not duplication, but
any residual similarity inflates scores and the run still
failed. One internal protocol inconsistency: §4/§7 say
burned-test clips are "train only, never val/exam", yet the
frozen val carve is 13 Male1 clips from the prior burned test
(verified old_split=test → val_accad). The specific amended
carve rule + verifier clip list govern and it was frozen before
training, so this is a wording contradiction in the protocol,
not exam contamination — but dose/gate selection did use
previously-scored material, declared by design.

**Objective/ablation isolation — CONFIRM.** Loss code matches
§2 exactly (400·L_pos + L_dir + L_space; τ mask; per-group log
ratio ε=1e−4 clip [0.05,4]); gradient finite-difference check
recorded, worst rel. error 1.565e-09 on 3 fixed train sections.
Ablation/shuffled share init/order/dose; shuffled permutes
futures (seed 999) keeping the X7 anchor, as frozen. Cross-run
comparison vs prior FAIL remains descriptive only (split +
train size changed) — report says so. Theta/gain values are not
saved; reuse/inspection limited, verdict unaffected.

**Dose, val gate, repetition — CONFIRM "not shown".**
Val ladder arithmetic recomputes exactly; selected dose 10
epochs (16,660 presentations/arm-seed) is the frozen-rule
minimum (score 0.8532 vs 0.8573 @1, 0.8613 @5, 0.8554 @20,
0.8607 @50 — a flat ladder, margins ≤0.008). Gate passes with
room: subgroup ratios 0.831/0.917/0.813 (≤0.95), equal-weight
0.853 (≤0.90), vs shuffled 0.657 (≤0.95), spacing
0.885/0.920/0.951, cos 0.489/0.409/0.498, spacing-closeness gain
vs ablation 0.452 (≥0.05). Repetition gain 10ep vs 1ep is
0.48% on val, far under the frozen 5% — "repetition not shown
to help here" is exactly right, and stronger descriptively:
seed-33 1-epoch exam spacing is 1.033/1.054/1.035 (closer to 1
than selected-dose main) with lower cos (0.330/0.304/0.299) and
better MAE in F1/F3, worse in F2. The objective acts within
one epoch; repetition to 10 mainly bought direction, slightly
un-bought amount. 1-epoch is a trajectory checkpoint, single
seed (33, median-by-val) — disclosed; do not quote it as an arm.
All arms were trained to 50 epochs before selection (ledger
max 83,300/arm-seed); selection used val only, as frozen.

**Ledger — CONFIRM (prior downgrade fixed).** Separate
`ledger.json`, 45 entries (3 arms × 3 seeds × 5 checkpoints);
every entry reconciles: presentations = optimiser steps =
epochs×1,666, per-dataset/subject/clip/label sums equal,
per-section uniform = epochs, 161 clips; batch/LR/order/
permutation seeds, wall-clock, τ, L_dir-empty 119 (recomputed),
gradient check, and protocol/verifier/manifest/config hashes
present. Breakdown asserted from manifest in code, not
hardcoded. One stale field: `code_sha256 783906c3…` no longer
matches `run.py` on disk (`abb9ae95…`) — see deviation 1.

**Controls — CONFIRM with B2 wording downgrade.** Freeze/CV/
shuffled behave as frozen; CV guard passes everywhere
(main/CV 0.76/0.57/0.73) though CV spacing ~1.04 shows amount
alone is trivially available by extrapolation — main's edge is
MAE+direction, not spacing vs CV. Mean-label action-code key
fixed the prior flaw where it matters: F2 match 273/277 =
0.986 (recomputed; 71 keys kept, 4 dropped <3 sections), so F2
B2 is a real per-action control. But F1/F3 match rate is 0.000
— B2 there is vs the global mean only, and the report's
"(vs mean-label)" wording overstates it; protocol only mandated
the "mostly-global" label for F2, so this is a wording
downgrade, not a bar change. Control scalars (71+1)×357 =
25,704 disclosed by formula, correctly not model capacity.

**Video — CONFIRM artefact, still not owner-eye evidence.**
h264, 1200×640, 15 frames, 5 fps, 3.0 s; frame-10 extract shows
predeclared first F1 section (`100style__Aeroplane_FW`, start 0),
actual/main/ablation/freeze, x–y and z–y panels, shared context
marked, plain card legible after re-render. Skeleton is small
in train-extent axes and root-relative (no translation), so
amount/direction judgement from it is weak; owner UNJUDGED
stands. Seed 33 by the config-frozen median-by-val rule.

## Deviations / downgrades (none flips FAIL 1/3)

1. **Code hash stale after post-scoring video re-render.**
   Report notes the re-render (text wrap) but not that
   `run.py` changed: config/ledger/results cite code
   `783906c3…`, disk is `abb9ae95…`, and the pre-edit code is
   not preserved, so "only the wrap changed" is asserted, not
   hash-provable. Predictions/results hashes still verify and
   recompute, so the verdict is safe; provenance wording is not.
2. **Burned-test val carve vs protocol §4/§7 wording** (above):
   specific frozen rule governs; general clause contradicted.
3. **Height normalisation over the capped prepared clip**
   (F1 225 / val 450 / F2 150 frames) rather than the full
   source clip — disclosed in report, arguably amendment-
   intended ("cap for preparation"), but scale estimates for
   exam clips use less, and only early, material. Non-causal
   bound stands; no causal claim made.
4. **Val ladder labelled "median-seed"** in report/protocol §6;
   implementation is median-of-3-seeds per metric (protocol §5).
   Numbers are the §5 quantity; label is wrong.
5. **B2 wording F1/F3** "vs mean-label" where match = 0 (global
   mean only). Quote as "vs global mean" for F1/F3.
6. **Report completeness nits:** worst-clips list shows top 5,
   hiding that 6 F2 clips breach 1.25× (6th:
   `accad__Male2_A4_LookAround` n=10 ratio 1.269 — the only
   breaching clip with n>3; others n=2–3, incl. worst
   `accad__Male2_C26_RunToCrouch` 1.690); per-seed lines omit
   seed ids; net-diagnostic denominator/coverage and subgroup
   net-cos are in `results.json` but not the report (A6 asked
   reporting, artefact satisfies it); prediction file contains
   mislabelled `ablation/shuffled_1epoch_seed33` keys that are
   byte-identical duplicates of the selected-dose seed-33
   predictions (unused in scoring — verified — but a trap for
   reuse).
7. **Pseudo-replication bounds are the real ceiling:** F1
   effective N = 8 styles, 1 actor, first 15 sections/style
   only; F2 N = 1 subject (66 clips = action variety, median
   ~4 sections/clip, B6 decided by small-n clips); F3 N = 2
   subjects with 52/74 sections from subject 17, conditional
   provenance, CMU licence page fetch failed again (logged).
   Train is 70% two ACCAD subjects + 100STYLE actor. No
   iid-section inference is licensed; none was claimed.
8. Attribution present (100STYLE CC BY 4.0 Ian Mason; ACCAD
   CC BY 3.0 Ohio State, Male2 bundle hash in log/SHA256SUMS;
   CMU conditional acknowledgement); AIST absent. Licence-page
   needle checks logged. Raw/derived CMU not redistributed.

## Bottom line

CONFIRM: FAIL 1/3 kept, no kill, fresh-exam integrity and blind
selection, paired-ablation isolation, spacing ~0.47→~0.91 on
fresh material at ~1% MAE cost (path amount, net ~0.6),
dose/val-gate arithmetic, reconciled ledger, repetition not
shown (0.48% val gain; 1-epoch spacing already ~1.04),
controls incl. repaired F2 mean-label, video artefact.
DOWNGRADE: "right amount" beyond path-length/net guard, B2
wording on F1/F3, code-hash provenance after video re-render,
protocol burned-test/val wording, capped-clip normalisation,
median-seed label, report completeness nits. F2 fails on
small-clip catastrophes (B6) despite passing B1–B5; F3 fails
B1 narrowly at every seed. Not acting, not purpose, likeness/
anatomy UNKNOWN, step3 unseen FAIL stands, owner eye UNJUDGED.
Next attempt needs new bars before training and fresh exam
material; F1–F3 are burned.

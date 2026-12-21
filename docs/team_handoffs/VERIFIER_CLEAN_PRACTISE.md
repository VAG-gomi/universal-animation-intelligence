# VERIFIER — clean-sections practise training: frozen acceptance bars

Status: **FROZEN BEFORE TRAINING** (2026-12-19). Verifier role only; no
training run by this document. Any change to a bar, metric, split use,
dose, or threshold after any test number has been seen voids the run's
test claim (the test set is then burned/dev, and must be reported so).
Owner rulings carried in: Q1 clean licensed + own capture, Q2 download
clean subsets. Material: `examples/clean_data/` (`practise_material.npz`
sha256 `7e7c43f4a6bc0380bb4efed96fe0cf8a7919988ccd2638cb21c58f0aebd58258`,
`sections.json`, `manifest.json`), doc `docs/CLEAN_DATA.md`.
AIST is quarantined and **excluded**; CMU is **conditional** (mirror
provenance, terms page unarchived) and must carry that word in every
report; derived CMU data is never redistributed.

## 0. Short plain card

> Practise on the clean sections only counts if a tiny model
> (≤93 learned numbers), after an exactly-counted number of repeats,
> beats freeze / mean-label / shuffled controls separately on
> unseen style, unseen ACCAD subject, and unseen CMU subjects —
> moving the right amount in the right direction, with no label
> leak and no test tuning. One pooled number is not allowed.
> Passing still is not acting, not her likeness, not purpose.

## 1. Material facts the bars are built on (verified from files)

- 174 clips, 1,740 non-overlapping W=15 sections @15 fps, 17 canonical
  joints, root-relative, height-normalised.
  Train 935 / val 212 / test 593. Splits by style/subject/clip.
- Train composition: ACCAD Female1 618 sections (81 clips) +
  100STYLE actor1 255 (5 clips) + burned CMU 62 (10 clips, train/dev
  only) = 935. **Pseudo-replication: 873/935 ≈ 93% of train sections
  come from 2 people**; train has 96 clips and 12 subjects total.
  Sections are not independent samples; no iid-section statistics.
- Val 212: 100STYLE Elated_FW 60 + Waving_FW 60 (unseen styles, same
  actor) + CMU subjects 14 (46) and 15 (46). **Val contains no ACCAD**,
  so val-based tuning is unproven for the ACCAD exam — state this bound.
- Test 593 = three separate exams, never pooled (§5).
- CMU action labels unknown (except burned 35_01 walk); 100STYLE is one
  actor, locomotion only; ACCAD is 2 subjects.
- Known bound in the prepared material: height normalisation uses a
  per-clip median over the whole clip, i.e. test-clip future frames
  influenced the scale of test inputs. This is a mild, disclosed
  non-causality in the material itself. It forbids any "strictly
  causal / online" claim for this run; it does not license any further
  future-frame use (§7).

## 2. Frozen task definition (changing it needs a new verifier, pre-training)

Per section: input = frames 0–7 (8 frames) of root-relative joint
positions, plus optionally the section's label id (§7 rules). Target =
frames 8–14 (7 frames, ≈0.47 s) of the same section. Root trajectory
(`__root`) is **not** an input and **not** a target in this run.
No other horizon, no next-section target, no reconstruction target
under these bars. A different task = different bars, written before
that training starts.

## 3. Capacity bar — params ≪ sections (prior failure: 12,960 vs 16)

- **Hard cap: ≤93 trainable parameters total** (≤1 per 10 train
  sections; 10× under 935). Count everything that adapts to data:
  weights, biases, per-joint/per-label/per-coordinate scalars, label
  embeddings, fitted normalisation statistics, gates, temperatures.
- Non-parametric capacity counts too: stored prototypes, lookup-table
  entries, retrieved train sections, or memorised trajectories used at
  inference each count their stored scalars against the same cap.
  A retrieval/memory method that cannot fit the cap is a different
  method and needs its own bars; it may not borrow this PASS.
- Report params three ways: vs 935 sections, vs 96 train clips, vs 12
  train subjects. Tier note: ≤32 params = "small"; 33–93 = PASS-eligible
  but the report must state capacity is not negligible against
  96 clips / 12 subjects. >93 = **kill** (§9), no partial credit.
- Architecture, optimiser, and hyperparameters are the builder's, but
  the full config (including param count derivation) is written down
  and hashed before training; the count is asserted in code, not
  estimated in prose.

## 4. Dose ledger — exact repeated-practise accounting (prior failure: dose miscount)

- One **epoch** = each of the 935 train sections presented exactly
  once. Total presentations = epochs × 935, exactly. Augmentation,
  oversampling, replay buffers, curriculum repeats, and extra passes
  for any reason are additional presentations and must be logged as
  such; silent extra exposure = kill.
- Frozen dose ladder, evaluated on **val only**: checkpoints at
  1, 5, 10, 20, 50 epochs. 50 epochs = 46,750 presentations is the
  maximum dose. No dose beyond 50 under these bars.
- The ledger is a machine-readable file produced by the run, recording
  per checkpoint: epochs completed, presentations per section
  (asserted uniform, or exact per-section counts if weighted),
  presentations broken down by dataset/subject/label/clip, optimiser
  steps, batch size, gradient updates, LR schedule actually applied,
  seed, and wall-clock. Ledger totals must reconcile arithmetically
  (sum over sections = sum over clips = epochs × 935); a mismatch of
  even 1 presentation = run invalid until explained and rerun.
- Dose/checkpoint selection: by val only, by a rule declared before
  training (e.g. lowest val MAE; ties → smaller dose). The selected
  dose is then frozen for test. Early stopping on val is allowed only
  if the actual stopped dose is what the ledger and report claim.
- **Repetition claim bar:** "repeated practise helped" may be claimed
  only if the selected dose (>1 epoch) beats the 1-epoch arm of the
  identical model/init on val by ≥5% relative MAE, and the 1-epoch arm
  is also scored on test as a predeclared arm (§6). If 1 epoch is as
  good, the honest claim is "one pass sufficed; repetition not shown
  to help here" — the owner's repetition hypothesis is neither
  established nor refuted generally by either outcome on this substrate.
- Seeds: exactly 3 predeclared seeds for the main arm and each trained
  control; report all three, verdict on the median. No seed shopping,
  no dropping a bad seed, no extra seeds after seeing results.

## 5. Per-group exams — never pooled (pseudo-replication bound)

Test is three exams. Each gets its own verdict. **No pooled test
headline number may be reported as the result** (a pooled figure may
appear only as a clearly-labelled diagnostic under the per-exam table,
never in the summary claim).

| Exam | Material | Sections | What is unseen | Bound |
|---|---|---|---|---|
| E1 | 100STYLE Proud_FW / Depressed_FW / Old_FW | 60+60+60=180 | style | same actor as train; locomotion only; 3 clips |
| E2 | ACCAD Male1 | 379 (69 clips) | subject | actions largely seen (Female1); 1 test subject |
| E3 | CMU subjects 54 / 60 | 16+18=34 | subject | labels unknown; 2 clips; **conditional** licence/provenance |

- Report per exam, and inside E1 per style, inside E3 per subject:
  n sections, n clips, MAE (mean and median over sections), freeze /
  mean-label / shuffled MAE, spacing ratio, direction cosine (§6),
  and per-clip MAE range. Uncertainty, if quoted, is clip-cluster
  bootstrap (resample clips, not sections); for E1 (3 clips) and E3
  (2 clips) no CI claim — report the per-clip numbers themselves.
- Overall verdict rule (frozen): **PASS** requires all three exams to
  pass §6 bars. 2 of 3 = "partial: practise signal in [named exams],
  failed in [named exam]" — not a PASS, and the failed exam may not be
  dropped from the headline. ≤1 of 3 = FAIL.
- Claim ceiling even on PASS: "a ≤93-parameter model, practised with
  counted repetition on clean licensed sections, forecast 7 frames
  better than controls on unseen style/subjects in this material."
  Not acting, not purpose understood, not likeness/anatomy (UNKNOWN),
  not avatar transfer, step3 unseen-acting FAIL unchanged, owner eye
  verdict still owed. Own capture (Q3) remains the likeness/words path.

## 6. Metrics and numeric bars (per exam, median seed)

Primary metric: MAE in normalised units over predicted frames 8–14 ×
17 joints × 3 coords, averaged within section, then mean over sections
in the group. All arms/controls scored identically.

Controls, all mandatory, same sections, same scoring:
1. **Freeze**: repeat frame 7 for frames 8–14. (Prior small-practise
   failure: freeze won. Beating freeze is necessary, not sufficient.)
2. **Mean-label**: predict frame 7 + the train mean future-delta
   trajectory for the section's label (train sections only). Unseen
   100STYLE styles (E1) and CMU unknown labels (E3) use the train
   global mean delta — no test-derived mean, ever.
3. **Shuffled**: identical model, params, dose, seeds, but trained with
   the label↔section pairing permuted within train (fixed permutation
   seed, declared). If the model takes no label input, shuffle the
   context↔future pairing instead. This is the "did the pairing carry
   information" control.
4. Diagnostic guard (not a substitute control): **constant-velocity**
   extrapolation from frames 6–7. Reported alongside; see claim rule.

Bars, each exam separately:
- **B1 (beats freeze):** model MAE ≤ 0.90 × freeze MAE (≥10% better).
- **B2 (beats mean-label):** model MAE ≤ 0.95 × mean-label MAE.
- **B3 (beats shuffled):** model MAE ≤ 0.95 × shuffled MAE, and
  shuffled must not itself pass B1; if shuffled ≈ model (within 2%),
  the pairing carried nothing → kill (§9).
- **B4 (spacing, anti-overshoot/anti-freeze):** spacing ratio =
  mean predicted frame-to-frame joint step length ÷ mean true step
  length over frames 7→14. Must lie in **[0.60, 1.40]** and be closer
  to 1.0 than freeze (0) trivially and than the shuffled arm.
  Prior step3 overshoot and freeze-collapse both fail this bar.
- **B5 (direction):** mean cosine between predicted and true
  frame-to-frame displacement vectors (flattened 17×3 per step),
  over steps whose true displacement norm exceeds the train-median
  step norm × 0.1 (coverage % reported). Must be **≥0.20** and
  **≥ shuffled cosine + 0.10**.
- **B6 (no catastrophic clip):** no single test clip with model MAE
  > 1.25 × its freeze MAE in E2; in E1/E3 this is reported per clip
  and any breach caps that exam at "partial" regardless of B1–B5.
- Claim rule vs constant-velocity: if model MAE > 1.05 × CV MAE in an
  exam, that exam's claim is downgraded to "beats freeze/controls but
  not trivial extrapolation — learned dynamics beyond CV not shown",
  even if B1–B6 pass.

Val bars (gate before test is touched): selected checkpoint must beat
freeze by ≥10% and shuffled by ≥5% on val overall **and** not lose to
freeze on either val subgroup (100STYLE styles, CMU subjects). If val
gate fails, test is not opened; report val FAIL and stop.

## 7. Label-leak and split-integrity checks (asserted in code, reported)

- Inputs allowed: frames 0–7 positions + label id only. Forbidden as
  inputs or selection signals: frames 8–14, root future, clip id,
  subject id, dataset id, section start index, split name, any
  statistic computed from val/test (means, scales, vocabularies).
  The disclosed whole-clip normalisation bound (§1) is the only
  exception and must be restated in the report.
- Label vocabulary built from train labels only. E1 unseen styles map
  to a single UNK id; **no semantic/text embedding of label names**
  (that would import outside knowledge of "proud/depressed/old").
  ACCAD Male1→Female1 label canonicalisation mapping, if used, is
  written down from the manifest before training and applied blindly;
  it may not be revised after seeing E2 numbers. CMU label = unknown
  for all CMU sections (burned 35_01 "walk" must not become a special
  channel; treat as unknown or drop the label input for CMU — declare
  which, before training).
- Split integrity asserts before training: no clip in two splits; no
  overlapping sections; burned CMU clips in train only; AIST absent
  from all inputs; section counts exactly 935/212/593 and per-exam
  counts 180/379/34; npz sha256 matches §header. Any assert failure =
  stop, fix material, new verifier note — do not train around it.
- Near-duplicate check: report max context similarity between any test
  section and any train section (e.g. nearest-neighbour distance
  distribution); if exact/near duplicates across splits are found,
  those sections are named and the exam verdict is bounded, not
  silently cleaned after scoring.

## 8. No test tuning — procedure

1. Freeze config + param count + dose-selection rule + seeds; hash them.
2. Train main arm, 1-epoch arm, shuffled arm (3 seeds each); controls
   freeze/mean-label/CV computed from train only.
3. Select dose/checkpoint on val; check val gate (§6). Fail → stop,
   test untouched.
4. Write test predictions for all predeclared arms to a file; hash it
   **before** scoring against test targets.
5. Score test once, per exam, all arms, all seeds. Report everything,
   including arms that embarrass the claim.
Any test-informed change (hyperparameter, dose, seed, label mapping,
metric, threshold, section exclusion) after step 5 burns the test set:
further numbers are dev numbers, labelled so, and a fresh exam would
need fresh material (e.g. own capture or new clean subsets) — no
reseeding/rescoring rescue on this test set.

## 9. Kill criteria (any one kills the practise claim for this run)

- Params >93, or uncounted capacity (prototypes/retrieval/embeddings)
  found after the fact.
- Dose ledger irreconcilable, unlogged extra presentations, or dose
  >50 epochs.
- Label/future/subject leak, AIST material in any input, burned clip
  in val/test, or split-integrity assert failure trained around.
- Shuffled within 2% of model MAE in ≥2 exams (pairing carried
  nothing), or shuffled passes B1 in any exam.
- Freeze beats model (B1 fail) in ≥2 exams; or spacing outside
  [0.40, 1.60] in any exam (collapse/overshoot beyond repair by
  reporting); or direction cosine ≤ shuffled in ≥2 exams.
- Pooled-only reporting, dropped exam/seed/arm, or test tuning (§8).
- Val gate failed but test opened anyway.
Kill = report FAIL with the triggering numbers, keep the artefacts,
no retune-and-rerun on the same test set under a new name. A genuinely
new attempt needs new bars written before it and, if test was opened,
fresh exam material.

## 10. Required report contents (builder → verifier/reviewer)

Config + hash; param count derivation; dose ledger file + reconciliation;
split-integrity and leak-check assert output; val table (overall + both
subgroups, all checkpoints on the ladder); per-exam test table (§5/§6,
all arms incl. 1-epoch, shuffled, CV, all 3 seeds + median); spacing/
direction with coverage; per-clip ranges; near-duplicate summary;
attribution block from `docs/CLEAN_DATA.md` (100STYLE CC BY 4.0,
ACCAD CC BY 3.0, CMU acknowledgement + conditional note); bounds
restated (pseudo-replication 93%/2 people, whole-clip normalisation,
val has no ACCAD, likeness/anatomy UNKNOWN, owner UNJUDGED, step3 FAIL
stands). Verdict stated per exam first, overall second, pooled never
as headline.

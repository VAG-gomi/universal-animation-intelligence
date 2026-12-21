# Watch + Practise Step 3 — FAIL kept, repetition signal real

Engineering order step 3. Protocol
WATCH_PRACTISE_STEP3_PROTOCOL.md pre-registered, verifier +
researcher amendments folded before scoring. Team handoffs
VERIFIER/RESEARCHER/REVIEWER_WATCH_PRACTISE_STEP3.md.

## Short card (owner-readable)
> Step 3: she practised the same sections many times.
> Repetition taught direction: correct sign 100%, spacing
> near real, memory survived interference better.
> But movement amount overshot: path error worse than
> staying still. Dream/review added nothing.
> FAIL kept. Not acting. Your eye was not spent.

## Built
src/uai/newborn/practise.py: sequential GD linear learner
(shared parameters, no section lookup at test, can forget),
curriculum easy->hard, dream own-error augmentation,
review/repair worst-quartile upweight. Runner run_practise.py.
Material: non-overlapping W=15 sections, anchor0 only,
4/loop, LOCO 16 train / 4 held per fold. Action label =
computed direction+magnitude descriptor, given at test
(purpose proxy, declared; endpoint leak bounded, mid-path
MAE reported). Tests test_practise 3 OK.

## Results (examples/watch_practise_step3/results.json)
Path MAE: single 2.2868 < freeze 2.3020 < repeated10 2.3530
< repeated 2.5910 ~ curriculum 2.5895 < matched95 2.6457
< full 2.6816 < shuffled-label 2.8989.
Direction: full cos 0.7438, correct-sign 1.00, spacing
0.943; single cos 0.6376 spacing 0.076 (near-freeze);
shuffled cos -0.0195 sign 0.50. Label signal real.
Retention under interference: MAE increase full +0.0225
vs single +0.2967 — practised material retained better.
Endpoint: full 5.9047 loses freeze 5.6088.
Bars: B2/B4/B5/B6/B7/B9/B11 PASS; B1/B3/B8/B10 FAIL.
pass=false. Dream/review = decoration vs matched dose
(B8), dropped. Curriculum ~ neutral vs repeated.

## Diagnosis
Owner repetition idea partly confirmed in mechanism:
repetition unfreezes direction/spacing and improves
retention, exactly the missing section. But 16 sections
is too little material: repeated practise overfits amount,
path error grows with dose (B10 non-monotonic). Practise
needs more labelled sections (Q1-Q4) or stronger
regularisation chosen on fresh material — no retune on
burned loops. Step3 unseen FAIL stands, likeness/anatomy
UNKNOWN, Q1-Q4 unanswered, owner UNJUDGED.
Next: step 4 purpose/language only if owner rules;
practise claim ceiling = direction/retention mechanism
on burned loops, label given.

Reviewer downgrade (REVIEWER_WATCH_PRACTISE_STEP3.md):
practise mechanism NOT established; kill B3 triggered.
Dose miscounted (curriculum duplicates: full ~125 not 95
epoch-equivalents), full-batch GD means order irrelevant,
12,960 params vs 16 sections = overfitting; label cue
carries endpoint descriptor, mean_label zero-learning
beats full dir cos; B5 pooled hides fold violations;
B6 retention confounded. Survives only: dose trades
amount/direction for path accuracy; label is real signal.
Owner repetition claim neither established nor refuted;
this substrate weak. No step4 on this state, no retune.

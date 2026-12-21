# Watch + Practise Step 3 — Protocol (pre-registered)

Owner idea 2026-12-19: AI learns by repeating; true sections
practise material many times, then act. Creation was attempted
before watch/practise/dream/review-repair sections existed.
Step 2 world model FAIL: prediction loses to freeze.
This step tests the missing training section itself.
No downloads. Q1-Q4 unanswered. Existing 5 loops only,
burned material: claim ceiling is training-mechanism evidence
on seen loops, never unseen acting.

## Material / sections
LOCO: held loop never in training sections.
Section = recorded 16-step rig chunk (K=12 screen parts,
anatomy UNKNOWN), from newborn chunk extraction.
Action label = computed descriptor only: 8-way direction of
mean end displacement + magnitude (px). Label is given at
test as purpose descriptor (declared extra information,
like a goal); semantic action names are NOT claimed.
Input: start rig displacement (Kx2) + label direction/magnitude.
Target: section path (16,K,2) relative to start.

## Arms (same model class, same data)
Linear map features->path, gradient descent, ridge penalty.
- freeze: zero path (copy).
- mean_label: mean training section per direction label.
- single: 1 epoch random order (watch once).
- repeated: 60 epochs random order (practise).
- curriculum: 60 epochs easy->hard (magnitude ascending
  phases, then mixed).
- full: curriculum + dream (own-error rollout augmentation:
  inputs perturbed by own prediction error, target unchanged)
  + review/repair (worst-quartile sections upweighted,
  extra epochs; error localised per section).
- shuffled_label: full pipeline, labels permuted in training.
- no_dream_review = curriculum arm (ablation by construction).

## Metrics (held loop sections)
Path MAE px, endpoint error px (mean over parts),
direction cosine of mean end displacement,
spacing ratio (predicted mean step / actual mean step).
Retention probe: after training, interference phase
(20 epochs on opposite-direction sections only), then
re-test; retention = path MAE change vs before interference,
repeated vs single.

## Bars (fixed before scoring)
B1 full path MAE < single path MAE (repetition helps).
B2 full path MAE < shuffled_label (label is real signal).
B3 full endpoint err < freeze endpoint err.
B4 full direction cos > 0.20 and > shuffled_label cos.
B5 full spacing ratio in [0.4, 1.6] (not freeze, not melt-amount).
B6 retention: repeated/full degrade less under interference
   than single (smaller MAE increase).
B7 curriculum <= repeated path MAE (order helps or neutral;
   if worse, curriculum claim fails, recorded).
Pass = B1-B6 all. B7 reported separately.
Kill: shuffled >= full, or full loses freeze endpoint,
or spacing outside band -> practise mechanism not established,
stop, no organ added, no retune on burned loops.

## Bounds
Label given at test; direction descriptor computed from
actual end (purpose proxy, declared). Rig parts anonymous.
Linear model only. Owner eye UNJUDGED, likeness UNKNOWN,
step3 unseen-acting FAIL stands regardless.

## Verifier amendments (folded before scoring)
VERIFIER_WATCH_PRACTISE_STEP3.md. Substrate declaration:
linear GD map, finite capacity, no verbatim chunk store,
no decay formula; can lose to interference/shuffled labels.
Cue-only test: start state + label descriptor in; full path
only in scorer. Exposure ledger: epochs per arm declared
(single 1, repeated/curriculum 60, full 60+20 dream+15
review=95, curriculum_matched 95 epochs no dream/review =
matched-dose ablation). B8 full beats curriculum_matched
path MAE or dream/review = decoration, dropped.
B9 correct-sign rate full >=0.70 and >= shuffled+0.15.
B10 dose-response: MAE single >= repeated10 >= repeated60
(reported; non-monotonic recorded). B11 dance/jump/hello/
bow abstain contract. Owner confirmation not hardcoded:
labels are computed descriptors, provisional, claim ceiling
MECHANISM tier only.

Researcher amendment before scoring: non-overlapping W=15
sections starts 3/18/33/48 anchor0 only (4/loop, 16 train,
4 held per fold); overlapping chunks are pseudo-replication,
excluded. Endpoint-derived label leaks endpoint: mid-path
MAE reported, endpoint claim bounded. Learner is sequential
GD shared parameters, no lookup at test.

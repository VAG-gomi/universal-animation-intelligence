# Race-7 protocol (pre-registered 2026-12-17, before scoring)
No tuning after scoring; failures kept; no general/pro/likeness claim.
Evidence labels per rulebook. Prior failures preserved unrescored.
Owner context: JEPA race-6 short-horizon decoded MSE ~0.982 h1 vs
ridge_direct_h 0.0072 (within-clip mean) — latent bottleneck cannot
express near-identity motion; long horizons JEPA wins. Race-7 tests
whether a residual hybrid keeps direct short-horizon accuracy while
adding latent correction, without hiding that failure.

## A. JEPA short-horizon residual hybrid (direct + latent)
Same 10 CMU clips, hips-relative 42-dim, chronological 60/40 split,
horizons {1,4,8,15}, eval origins as race-5/6. JEPA architecture,
training budget, seed 7 exactly as race-6C (reuse code, retrain
deterministically; no new JEPA hyper-parameters).
Arms, all fit on TRAIN split only:
1. ridge_direct_h (race-4/5/6 baseline, per horizon).
2. jepa_decoded (race-6C ridge decoder on predicted latent).
3. hybrid_blend: direct + w_h*(jepa_decoded-direct), scalar w_h per
   horizon fit by least squares on train origins, clipped to [0,1].
   1 learned parameter per horizon.
4. hybrid_residual_ridge: direct + R_h([z_ctx, z_pred-z_ctx, 1]),
   ridge lambda=10.0 fixed here, fit to train residual
   (x_{t+h}-direct) per horizon. Input 33 dims -> 42 outputs:
   1386 learned parameters per horizon, reported exact.
5. Controls: persistence, linear; shuffled-latent residual control
   (z rows permuted on train fit AND test apply, seed 11) must be
   reported; if shuffled matches hybrid, latent contribution is
   not established.
Within-clip primary; pooled cross-clip (train 02/05/08/09/13, test
16/20/25/35/49) secondary, hybrid weights/residual fit on pooled
train clips only, direct per test clip as race-6 (labelled).
Bars (fixed): short-horizon claim requires hybrid mean MSE at h=1
AND h=4 <= ridge_direct_h mean (within-clip) with per-clip wins
reported; long-horizon retention requires h=8/h=15 mean <=
ridge_direct_h. Any arm failing is kept, no post-hoc arm promotion
beyond these bars. Parameter counts exact per arm.

## B. Identity learned metric (small)
Same genuine 7 / decoy 9 set and reference as race-5C/6B.
Features: race-6 v2 component distances (5) plus race-5 whole-image
palette distance (1) = 6-dim pair feature, computed identically.
Learned metric: logistic regression on pair features (genuine=1,
decoy=0), L2 lambda=1.0 fixed, features standardised on train fold.
Evaluation: leave-one-out CV over 16 pairs only (tiny set, bound
stated); report LOO AUROC, margin on LOO scores, accuracy at 0.5.
Baselines: race-5 margin -0.137 AUROC 0.730/0.500/0.914; race-6
-0.170, 0.524/0.321/0.686. Controls: shuffled labels LOO AUROC
(seed 3, 200 permutations, mean/95th pct reported).
Claim bar: LOO AUROC > race-5 0.730 AND > shuffled 95th pct to say
learned metric helps ON THIS SET; likeness still UNKNOWN, owner eye
gate, no biometric identification. 7 learned parameters (6+intercept).

## C. Hand photorealistic licensed sample research
Research only from primary sources: small photorealistic hand image
samples with landmarks or usable for detection, licence permitting
research use, size/storage/compute recorded. Candidates to check:
FreiHAND, HaGRID, InterHand2.6M, HO3D, RHD, NYU hand, MediaPipe
sample images. Download ONLY if licence clearly permits, sample
<=20MB, no registration/paid gate; otherwise record rejection
reason per candidate and download nothing. If downloaded: run hand
landmarker detection rate + gate, provenance/hash recorded, data
gitignored, not redistributed. No accuracy claim without GT.

## D. Publish demo preparation
examples/race7/demo.html static, no external requests, file:// works,
embedding race-7 results + scorecard summary + honest bounds.
Publish checklist docs/RACE7_PUBLISH.md: what parent must do to
publish (Space), what must NOT be claimed, asset/licence inventory
(CMU no-resale, MediaPipe Apache-2.0 imported, owner images private
not embedded as downloadable assets). Subagent does not publish.

## E. Final integration benchmark scorecard UAI-001..015
docs/UAI_SCORECARD.md + examples/race7/scorecard.json mapping each
UAI-001..015 (spec v0.1 §10) to: bar as written, best evidence
(file/result), verdict one of PASS_BOUNDED / PARTIAL / FAIL /
NOT_ESTABLISHED / NOT_TESTED, bound. No verdict upgraded beyond
evidence; UAI-015 integrated > max individual only if measured
that way, else NOT_ESTABLISHED. Overall: general UAI NOT claimed
unless every bar passes, which is not expected.

## Tests
New tests per part; full suite must pass; counts reported.
STATUS/README/KNOWN_LIMITATIONS updated append-only.

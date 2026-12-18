# Race14 Arm A — Semantic pose features, cross-family transfer (2026-12-17)

Protocol `docs/RACE14_PROTOCOL.md` pre-registered sha256
`64bd8c19…`, bars B1–B6. Owner law: learn ONLY from
ACTUAL animation; own tool/demo output forbidden (0 frames race8/9/10).
Code `src/uai/race14/pose_features.py` + `run_a.py`; JEPA-delta reused by
import from `race13.run.train_jepa` (architecture unchanged). Results
`examples/race14/results_a.json`. No tuning after scoring; fixed
pre-scoring: PD segments 20–120 s @6 fps (Feline keeps race13
75–175 s), MediaPipe PoseLandmarker lite defaults, horizons 1/4/8/15,
missing detections linearly interpolated, clips <50% detection excluded
and named (B2).

## Data + detection (actual landmarks, not shape proxy)
Avatar loops 5×120 frames, alpha composited on white. PD: Feline
Follies (1919, race13 file) + NEW Krazy Kat Bugologist (1916,
10,614,941 B, Commons page: public
domain in the US, pre-1931) + Felix Gets Broadcasted (1923, 240p
transcode 8,318,076 B, Commons PD
tag, dated 15 June 1923; added soundtrack unused). New total
18,933,017 B — each ≤12 MB, total ≤24 MB; local copies
gitignored (`data/external/`), not redistributed. REJECTED: Humorous
Phases of Funny Faces (1906) — original 18.97 MB over cap, 240p
transcode not generated (404); nothing kept.

| clip | frames | detection | max gap | core landmarks out-of-frame | status |
|---|---|---|---|---|---|
| avatar_idle | 120 | 100.0% | 0 | 0.4781 | scored |
| avatar_making_something | 120 | 100.0% | 0 | 0.25 | scored |
| avatar_milestone_level_up | 120 | 100.0% | 0 | 0.4854 | scored |
| avatar_waking | 120 | 100.0% | 0 | 0.5396 | scored |
| avatar_working | 120 | 100.0% | 0 | 0.2719 | scored |
| pd_feline_follies_1919 | 600 | 6.3% | 176 | 0.0 | EXCLUDED <50% |
| pd_krazy_kat_bugologist_1916 | 600 | 13.3% | 167 | 0.0 | EXCLUDED <50% |
| pd_felix_gets_broadcasted_1923 | 600 | 7.5% | 174 | 0.0 | EXCLUDED <50% |

Excluded below 50%: ['pd_feline_follies_1919', 'pd_krazy_kat_bugologist_1916', 'pd_felix_gets_broadcasted_1923'].
Features 76d: 12 named joint angles/π (elbow/knee/
shoulder/hip/ankle L/R, torso lean, head tilt) + 13 torso-normalized
relative joints (x,y) + velocity of both blocks. JEPA params exact:
8336 trainable, 7724
EMA non-trainable, decoder ridge 988,
imported 0, din 228;
latent ranks min 12 / median
12.0 over 20 trainings.

## LOCO within avatar (delta MSE, mean)
| h | persistence | linear | ridge | JEPA | ridge shuffled |
|---|---|---|---|---|---|
| 1 | 3.51768 | 11.03328 | 6.61731 | 3.67335 | — |
| 4 | 3.36657 | 72.38519 | 8.66388 | 3.60528 | 11.58987 |
| 8 | 3.81315 | 246.67278 | 9.53119 | 4.10396 | 12.25451 |
| 15 | 4.43395 | 773.50507 | 9.47872 | 4.71083 | — |
## Cross-family
Not run: no PD clip reached 50% detection (see table); B3 FAIL kept, no rescue.
## B6 semantic vs shape (race13 cited, not rescored)
Race13 15d shape descriptor, LOCO over avatar+Feline mixed (not
cross-family): h8 JEPA 0.51047 vs persistence
0.44438; h15 JEPA 1.26519 vs persistence
0.80228 (FAIL there). Semantic-pose numbers above are
the comparison; protocols differ (mixed LOCO vs cross-family), so this
is reported, not a controlled A/B.

## Bars
- B1_provenance_0_own_output: **PASS**
- B2_detection_reported_excluded_named: **PASS**
- B3_primary_transfer_jepa_beats_persistence_h8_h15_one_direction: **FAIL**
- B4_shuffled_control_worse_h8_all_settings: **PASS**
- B5_latent_rank_ge6_min_over_trainings: **PASS**
- B6_semantic_vs_shape_reported: **PASS**
- B3 detail: {}

Diagnosis (kept, no rescue): MediaPipe Pose lite detects the avatar
in 100% of frames but extrapolates hips/ankles below the bust crop
(core landmarks out-of-frame, table above), so lower-body angles/
positions are model invention with large frame-to-frame jitter —
LOCO delta MSE is dominated by that jitter (idle/waking folds) and
JEPA does not beat persistence there either. On PD cartoons the same
model detects only 6–13% of frames, so no PD clip is scoreable and
cross-family transfer is NOT ESTABLISHED by this arm; B3 FAIL is a
detection failure, not evidence about semantic features per se.
Bounds: 2D landmarks from a human-pose model applied to anime/cartoon
figures — detection ≠ correct pose; interpolated gaps are stillness
the model did not see; avatar frame rate vs PD 6 fps sampling differ,
so horizons are in frames, not seconds. No likeness/pro/general
claim. Phone fps UNKNOWN.

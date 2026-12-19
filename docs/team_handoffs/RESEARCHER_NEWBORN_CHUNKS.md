# Researcher — newborn chunk library statistics (training side only)

Date: 2026-12-19. Scope: **library measurement only. No held loop was
scored, no generation was run, no bar is claimed passed.** Purpose:
inform honest reach-the-mark targets, bars, and the abstain threshold
for the one-core PURPOSE / first-lesson design
(`docs/NEWBORN_UAI_DESIGN.md`).

Servants measured, unchanged: race47 rig K=12 screen clusters
(`src/uai/race47/run.py`, anatomy UNKNOWN), race50 motion-graph chunk
layout (`src/uai/race50/run.py`: 15-step chunks at bounds 0/15/30/45),
panels `examples/race26/cache_panels_*.npy`, flow
`examples/race40/flow_cache.npz`
(sha256 `e6cd4627f46c9877bdedd89b463cdf58c640ff9384b194f911eb7ca200f0785a`),
python `~/workspace/venvs/uai/bin/python`.

## Bottom line

1. **A clean 8–16 px reach in 12 steps is rare for a fixed part.**
   Per (window, part): endpoint component ≥8 px in the named
   direction in only **2.9% (up), 3.1% (down), 4.1% (left),
   4.8% (right)** of windows; clean reach (component 8–16 px **and**
   perpendicular ≤4 px) in **1.0%, 1.2%, 1.9%, 2.2%**. Horizontal is
   roughly twice as supported as vertical.
2. **The library contains almost no isolated one-part moves.** When a
   part clean-reaches, the median other part still moves
   **5.3–7.2 px**, typically **6–8 of the other parts move ≥4 px**,
   and only **2–12%** of clean examples have median-other ≤2 px.
   A whole-chunk replay is a whole-body co-motion; a target-part-only
   transplant (others frozen) is a composition the library never
   shows, with a median target-vs-others differential of
   **8.1–8.9 px** across the seam. The lesson must say which of these
   two things it is testing — they are different claims.
3. **Support is concentrated, not broad.** Clean examples come
   overwhelmingly from `milestone_level_up` and `waking`;
   `working` and `making_something` almost never reach 8 px in
   12 steps (per-loop ≥8 rates 0.0–1.4% vs 5.3–9.4%). Excluding
   `milestone_level_up` from the training library collapses clean
   up-reach from ~1.0–1.3% to **0.37%**. Any bar that assumes uniform
   support across starts/loops is dishonest.
4. **8 px is already a large ask; 16 px is extrapolation territory.**
   Median 12-step endpoint displacement is **2.9 px** (p90 9.9,
   p95 12.8, p99 19.4). Scaling a typical right-direction chunk up
   to a 12 px mark needs a median gain of **~5–6×** — that is
   invention, not retrieval. Marks should live at **6–12 px**, with
   amplitude gain capped (proposed ≤1.5×, see Abstain).
5. **Best-supported first lesson (library evidence only): horizontal,
   part 5 or part 1** (clean left/right counts 42/52 and 34/34
   sliding windows, from 7–9 distinct segments each side). Vertical
   fallback: part 9 (17/21) or part 0 (21/15). Part indices are
   specific to this all-5-loop centroid build (see Method) and must
   be re-derived, not copied, if the library build changes.
6. **Safe warp range is NOT established by these statistics.** Only
   an observed training envelope can be stated (below). Identity /
   melt safety remains a stage-0 empirical + owner-eye question.

## Method and denominators (read before quoting any rate)

- **Library:** all 5 loops × anchors {0,15,30,45} = **20 segments**.
  K=12 centroids fitted on seed frames (`panel[anchor+2]`) of all
  5 loops with race47 `features`/`kmeans` (seed 47), parts assigned
  per segment seed, rig states from race47 `rig_for_anchor` on the
  cached cumulative flow. This is the newborn's full training
  library; a LOCO-fold sensitivity (train on 4 loops, pooled rates
  only, part indices fold-specific) is reported separately.
- **Window:** 12 steps = 13 rig states, start s ∈ 0..48 of the
  61-state delta path (states t=2+s … t=14+s). Sliding total:
  **980 windows**. Displacement = part pivot (state dx,dy)
  endpoint difference, in 480×480 panel pixels. Image coordinates:
  +x right, +y **down**; "up" = −dy.
- **Valid part:** ≥3 foreground cells at the segment seed. Below
  that, race47 substitutes the global similarity — that is not part
  motion, so those (window, part) pairs are **excluded**:
  10,731 valid of 11,760 (91.25%). Part 6 is tiny in 80% of
  segments, part 9 in 20%, part 8 in 5%; all other parts always
  valid. Never let the chooser pick a tiny part and call the global
  fallback a part move.
- **Overlap warning — counts are not independent trials.** Sliding
  starts share 11/12 steps; anchors 15 apart share 45 of 60 frames.
  980 sliding windows ≈ **100 non-overlapping windows**
  (starts 0/12/24/36/48) ≈ **80 race50 chunks** (20 segments × 4).
  Rates below are library densities for the chooser, **not success
  probabilities**: the chooser searches the whole library, so what
  matters for abstain is candidate existence + distinct-segment /
  distinct-loop support, not the raw percentage. Distinct-support
  counts are given wherever a count is quoted.
- **Clean reach** (my operationalisation, stated so it can be
  challenged): signed component along the named direction in
  [8,16] px and |perpendicular component| ≤4 px at the endpoint.
  Peak reach = signed component ≥8 px at any step inside the window
  (excursion, may return — race49 excursion-and-return law).

## 12-step per-part displacement distribution

Valid (window, part) pairs, sliding, n=10,731. Pixels.

| quantity | p5 | p25 | p50 | p75 | p90 | p95 | p99 | mean | max |
|---|---|---|---|---|---|---|---|---|---|
| endpoint magnitude | 0.42 | 1.41 | **2.92** | 5.88 | 9.90 | 12.84 | 19.41 | 4.31 | 37.93 |
| \|dx\| | 0.12 | 0.72 | 1.80 | 4.10 | 7.54 | 10.27 | 15.51 | 3.02 | 30.19 |
| \|dy\| | 0.09 | 0.49 | 1.37 | 3.14 | 6.09 | 8.68 | 14.47 | 2.44 | 31.39 |
| path length (12 steps) | 2.20 | 4.71 | 10.32 | 20.16 | 29.84 | 35.62 | 66.02 | 14.08 | 106.01 |
| max excursion from start | 0.79 | 1.97 | 3.83 | 7.42 | 12.03 | 15.03 | 22.50 | 5.43 | 38.03 |
| max single step | 0.43 | 1.01 | 2.12 | 3.73 | 5.61 | 7.25 | 12.24 | 2.79 | 21.12 |
| \|Δangle\| over window (deg) | 0.08 | 0.43 | 1.03 | 2.31 | 4.27 | 5.61 | 8.56 | 1.71 | 17.29 |
| scale ratio end/start | 0.927 | 0.980 | 0.999 | 1.016 | 1.043 | 1.069 | 1.127 | 0.998 | 1.408 |

Endpoint magnitude ≥ threshold: ≥2 px 64.0%, ≥4 38.0%, ≥6 24.2%,
**≥8 15.3%, ≥12 6.4%, ≥16 2.1%**, ≥24 0.3%. (Magnitude in any
direction; a named direction is far rarer — next table.)

Trajectory character: median path length 10.3 px vs median endpoint
2.9 px; median step 0.66 px (p95 3.84); **44.2% of consecutive steps
reverse direction** (cosine <0). The per-frame similarity fit
jitters. Endpoint displacement is the robust quantity; the raw
12-step pivot path replayed as warp will carry this jitter — a
timing/spacing cost the lesson design must price in, not smooth
away silently (smoothing would be a new, unmeasured servant).

## Direction reachability, 8–16 px, 12 steps

Per valid (window, part), sliding; "any-part" = fraction of the 980
windows where at least one valid part qualifies (only relevant if
the packet does not fix the part — quoting it for a fixed-part
lesson would inflate support ~8×).

| direction | component ≥8 | in [8,16] | >16 | **clean [8,16], perp ≤4** | clean count | distinct segments / loops (clean) | any-part window clean | peak ≥8 (any step) |
|---|---|---|---|---|---|---|---|---|
| up | 2.92% | 2.59% | 0.33% | **1.00%** | 107 | 10 / 3 (idle, milestone, waking) | 7.86% | 6.21% |
| down | 3.14% | 2.89% | 0.25% | **1.17%** | 126 | 13 / 4 | 9.59% | 6.05% |
| left | 4.09% | 3.60% | 0.49% | **1.85%** | 199 | 17 / 5 | 14.08% | 6.30% |
| right | 4.77% | 4.39% | 0.38% | **2.21%** | 237 | 16 / 4 | 16.63% | 7.51% |

Signed component percentiles (px): up p90 3.68 / p95 5.94 / p99
11.62; down p90 3.89 / p95 6.25 / p99 12.20; left p90 4.92 / p95
7.29 / p99 13.12; right p90 4.90 / p95 7.83 / p99 13.56. Median
component ≈ 0 in every direction — the library has no directional
drift to exploit; direction must come from selection (purpose),
exactly as the design claims, but selection is searching a thin
tail.

Sensitivity (same definitions, different window sets — rates move,
ordering does not):

| window set | n windows | up clean | down clean | left clean | right clean | endpoint p50 / p95 |
|---|---|---|---|---|---|---|
| sliding 0..48 | 980 | 1.00% | 1.17% | 1.85% | 2.21% | 2.92 / 12.84 |
| non-overlap 0/12/24/36/48 | 100 | 0.37% (4) | 1.37% (15) | 2.37% (26) | 2.37% (26) | 3.02 / 12.58 |
| race50 chunk starts, first 12 steps | 80 | 0.91% (8) | 1.14% (10) | 1.37% (12) | 2.40% (21) | 3.22 / 12.91 |
| LOCO train folds (4 loops), range over 5 folds | 784/fold | 0.37–1.27% | 0.64–1.44% | 1.52–2.27% | 1.89–2.78% | 2.63–3.70 / 11.06–14.31 |

The non-overlap up count (4 window-parts total) is the honest
effective-sample warning for vertical: sliding counts flatter it
27×. If the lesson's chunk unit is the race50 chunk, the entire
library holds **8 clean-up and 10 clean-down chunk-parts** (before
fixing a part). Horizontal chunk support (12 left / 21 right) is
thin but real.

Alternative bands (sliding, clean = in band, perp ≤4): [6,10] px:
up 1.45% / down 1.80% / left 2.77% / right 2.93%; [6,12]: 1.69 /
2.12 / 3.24 / 3.55%; [8,12]: 0.77 / 0.91 / 1.30 / 1.71%; [10,16]:
0.46 / 0.59 / 1.03 / 1.12%. A ±10 px mark with a [6,14]-style
accept band carries ~1.4–1.7× the support of [8,16] clean
([6,14], perp ≤3: 145/214/324/326 sliding window-parts) while
staying ≥2× the median displacement — distinguishable from copy,
not extrapolation.

Horizon sensitivity (clean [8,16] per window-part): 6 steps
0.79–0.94% all directions; 12 steps as above; 18 steps up 0.87 /
down 1.16 / left 3.20 / right 3.16%; 24 steps 0.74 / 1.20 / 3.41 /
3.07%; 30 steps 0.88 / 1.19 / 3.79 / 3.46%. **Longer horizons help
horizontal only; vertical clean reach never improves** (excursion
returns). Do not buy vertical support with a longer window.

## Where the support lives: loops and parts

Per-loop (sliding, component ≥8 px): idle up 0.28 / down 0.97 /
left 1.44 / right 5.33%, endpoint p50 2.46; making_something
0.00 / 0.92 / 0.15 / 0.71%, p50 2.35; milestone_level_up 8.53 /
6.91 / 9.42 / 8.44%, p50 5.68; waking 5.34 / 6.47 / 8.51 / 8.73%,
p50 4.45; working 0.00 / 0.00 / 0.28 / 0.00%, p50 1.56. Two loops
supply nearly all large motion. A start state resembling `working`
paired with a chunk harvested from `milestone_level_up` is a
start-compatibility question these statistics do **not** measure
(see Limitations) — prevalence in the library is not transfer.

Per part (all-5 centroid build; centre = median assigned-cell centre
in panel px, size = median foreground cells of 225; clean rates
sliding):

| part | centre (x,y) | size | endpoint p50 / p95 | up clean | down clean | left clean | right clean |
|---|---|---|---|---|---|---|---|
| 0 | (176, 258) | 9 | 4.22 / 16.07 | 2.14% (21) | 1.53% (15) | 1.12% (11) | 3.78% (37) |
| 1 | (336, 130) | 7 | 3.31 / 12.58 | 0.31% | 0.51% | **3.47% (34)** | **3.47% (34)** |
| 2 | (347, 265) | 15 | 3.36 / 16.58 | 1.43% | 1.12% | 1.43% | 1.84% |
| 3 | (201, 281) | 14 | 3.66 / 14.71 | 2.14% (21) | 1.33% | 2.65% (26) | 1.12% |
| 4 | (254, 408) | 16 | 1.68 / 6.37 | 0.61% | 0.10% | 0.20% | 0.00% |
| 5 | (225, 84) | 12 | 3.11 / 13.72 | 0.41% | 2.04% | **4.29% (42)** | **5.31% (52)** |
| 6 | (354, 51)† | 0† | 6.43 / 18.10† | 1.02%† | 2.55%† | 6.63%† | 4.59%† |
| 7 | (124, 426) | 13.5 | 1.98 / 7.70 | 0.51% | 0.10% | 1.12% | 0.61% |
| 8 | (359, 420) | 7 | 1.72 / 6.66 | 0.54% | 0.75% | 0.00% | 0.00% |
| 9 | (403, 341) | 11 | 3.38 / 12.67 | 2.17% (17) | 2.68% (21) | 3.06% (24) | 1.91% (15) |
| 10 | (78, 368) | 6.5 | 3.48 / 12.00 | 0.51% | 0.82% | 0.61% | 1.94% |
| 11 | (260, 149) | 10 | 3.53 / 12.50 | 0.41% | 1.94% | 1.63% | 3.67% (36) |

† Part 6 valid in only 4/20 segments (waking only); its rates are
one loop's motion wearing a part label. Exclude part 6 (and any
tiny part) from lesson packets. Parts 4/7/8 (bottom band, centres
y≈408–426) barely move — a mark placed there is an abstain probe,
not a lesson. Opposite-pair distinct-segment support (clean):
horizontal part 5 left 9 / right 8 segments, part 1 7 / 9;
vertical part 9 up 7 / down 6, part 0 8 / 5, part 3 5 / 5. These
four part-axis pairs are the only ones with ≥5 distinct segments
on **both** sides — the minimum for a goal-swap lesson that is not
replaying one harvested event.

## Other-part motion: the co-motion bound

Baseline (any window, median of other parts' endpoint magnitudes):
p50 **2.86 px**, p90 7.88. Per window, the largest part moves p50
7.91 px; centre-of-mass (mean valid part) endpoint p50 1.99 px,
p95 7.00.

Conditional on the target part clean-reaching [8,16] (sliding):

| direction | n | median-other p50 (p25–p75) | max-other p50 | others ≥4 px (median count) | median-other / target p50 | median-other ≤2 px | max-other ≤8 px |
|---|---|---|---|---|---|---|---|
| up | 107 | 6.91 (4.84–9.47) | 15.28 | 8 | 0.66 | 5.6% | 13.1% |
| down | 126 | 7.25 (4.87–9.72) | 14.87 | 8 | 0.69 | 11.9% | 11.9% |
| left | 199 | 6.07 (4.18–8.20) | 14.47 | 8 | 0.55 | 2.0% | 12.6% |
| right | 237 | 5.28 (3.78–7.64) | 13.07 | 6 | 0.49 | 2.1% | 9.3% |

Relative-to-COM displacement (target minus mean part motion):
magnitude p50 2.67 px; clean [8,16] relative reach only up 0.62 /
down 0.76 / left 1.31 / right 1.55% — roughly half the absolute
rate. Target-vs-median-other-vector differential at clean reach:
p50 8.12 (up) / 8.43 (down) / 8.82 (left) / 8.90 (right) px.

Consequence, stated plainly: **"move one part, others still" is not
in this library.** Whole-chunk application moves everything
(median other ≈ half to two-thirds of the target); the owner may
see a whole-body shift toward the mark, and the packet/owner test
must be worded for that. Target-only application creates an
~8–9 px median differential against neighbours that no recorded
frame pair exhibits as an isolated event — melt/seam risk is
unmeasured and must be stage-0 tested before it is the lesson.
Either is legitimate to test; conflating them is not.

## Warp envelope (observed, not proven safe)

Training rig states vs segment seed (valid parts, all t, n=13,359
part-frames): |angle| p50 1.18°, p95 5.56°, p99 8.07°, max 14.04°
(race47 violation line 30° never approached); scale p5 0.892,
p50 0.994, p95 1.054, p99 1.113 (0.7–1.4 band never approached);
pivot displacement from seed p50 4.12, p95 14.95, p99 19.51 px.
Cell flow magnitude vs seed p50 4.58, p95 17.86, p99 23.27 px.
Adjacent-cell (32 px grid) flow difference vs seed: within-part
p50 1.16 / p95 4.15 px; **cross-part p50 3.75 / p95 12.90 /
p99 17.89 px**; foreground–background boundary p50 5.03 / p95
18.21 px. 12-step cell endpoint displacement p50 3.34 / p95 15.03
px; adjacent-cell endpoint difference p50 1.46 / p95 9.22 px.

Reading: the recorded body already tolerates (in oracle-rig
reconstruction) cross-part differentials whose p95 is ~13 px per
32 px cell (~40% local shear/stretch before bilinear upsampling).
That bounds where melt *has not been observed to be forced*, not
where identity survives — identity/likeness is UNKNOWN, owner eye
final. Provisional caps for a first lesson, inside the observed
envelope and to be confirmed at stage 0, not asserted safe:
endpoint pivot ≤16 px (the asked band top; 97.9% of 12-step
magnitudes are below it), |Δangle| ≤6° (≈p95), scale ratio within
[0.93, 1.07] (≈p5–p95), single-step pivot ≤4 px (≈p95 of steps),
adjacent-cell flow difference ≤13 px (≈cross-part p95). Anything
beyond is outside recorded experience and should abstain or be a
separate stage-0 probe, never silently warped.

Amplitude scaling: to hit exactly 12 px from a clean [8,16] chunk
needs gain 0.75–1.50 (median ~1.16–1.24). From any
right-direction chunk (component >0.5 px) the median gain to 12 px
is up 5.5× / down 6.1× / left 5.1× / right 4.8×. **Gain >1.5× is
the line between retrieval and invention** in this library.

## Implications for bars and abstain (proposals, parent/owner decide)

- **Mark placement:** horizontal first, part 5 or 1, marks at
  **±10 px** (accept band ~[6,14], perp ≤4) rather than ±16.
  ±12 with [8,16] clean is supportable for those two parts only;
  vertical ±12 rests on 4 non-overlapping clean-up window-parts in
  the whole library — too thin for a first gate. A 75–80%
  correct-target bar is a claim about chooser + start-transfer,
  which these statistics cannot underwrite; what they underwrite
  is that candidates exist with multi-segment, multi-loop support
  for the named part-axis pairs and do not exist for e.g. part 4/8
  right, part 8 left, or any direction in `working`-like motion.
- **Endpoint-error bar arithmetic:** opposite marks ±10 px ⇒ copy
  error 10 px; "<50% of copy" ⇒ endpoint error <5 px. Note a
  [6,14]/perp≤4 accept band does **not** guarantee this (component
  6, perp 4 ⇒ error 5.7 px); a [8,12]/perp≤4 candidate does
  (worst case √20 ≈ 4.5 px; sliding counts up 83 / down 98 /
  left 139 / right 184). Cleanest formulation: chooser minimises
  predicted endpoint error to the mark and abstains if the best
  candidate's predicted error is ≥5 px. Whether the chosen chunk
  achieves it from an unseen start is the held question — do not
  pre-spend it.
- **Proposed abstain rule (all must hold, else UNKNOWN):**
  1. a candidate chunk exists for the packet's fixed part and
     direction with component in the accept band, perp ≤4 px, and
     predicted endpoint error to the mark <5 px (for a ±10 px mark);
  2. that part+direction has clean support from **≥3 distinct
     segments and ≥2 distinct loops** in the library (kills
     part-6-style single-loop support and one-event replay);
  3. required amplitude gain to the mark ≤**1.5×** (and ≥0.67×);
  4. warp caps above respected (angle/scale/step/cell-diff);
  5. target part valid (≥3 cells) at the start seed — no global
     fallback masquerading as a part;
  6. start-state match within a threshold **yet to be measured**
     (training nearest-neighbour rig-state distances) — until that
     number exists, abstain-on-unmatched-start cannot be
     calibrated and no held trial should be scored as if it were.
  Dance/jump-style packets abstain by (1): no target state in band
  ⇒ UNKNOWN, no generation.
- **Controls stay honest:** shuffled-goal near 50% is plausible
  only if both directions have comparable support (part 5: 42 vs
  52; part 1: 34 vs 34 — good; part 0 right 37 vs left 11 — a
  shuffled control there is biased by library asymmetry, not by
  purpose). Pick the symmetric pair or report the asymmetry as the
  control's expected offset.

## Limitations / UNKNOWN

- Effective sample is ~80–100 chunks, not 980 windows; all sliding
  counts overstate independence, vertical most of all.
- Part identity is a screen-cluster label under one centroid build;
  composition varies by anchor seed, indices do not transfer across
  builds/folds, anatomy UNKNOWN. Part 6 is effectively absent.
- Start-state compatibility, chunk transfer to unseen starts,
  identity/melt under warp, and owner perception are **not**
  measured here and cannot be inferred from library density.
- Flow/rig jitter (44% step reversals) inflates path quantities;
  endpoints are the trustworthy statistic. Oracle flow cache is
  taken as given; its own error is outside this measurement.
- All-5-loop library statistics describe the training material the
  newborn may use; they say nothing about held performance.
  Step-3 unseen-prediction FAIL, likeness UNKNOWN, Q1–Q4
  unanswered — unchanged by this report.

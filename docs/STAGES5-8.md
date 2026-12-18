# UAI Stages 5–8 — integration, evaluation, optimisation, generalisation (2026-12-17)

Evidence classes per owner rulebook. **UAI general animation intelligence is
NOT created, NOT verified, NOT claimed.** Pure Python stdlib, CPU only, no
downloads, no paid APIs, no external datasets/models. Results:
`examples/stages5_8/results.json` via
`PYTHONPATH=src python3 -m uai.stages5_8.run_experiments --out examples/stages5_8`.
Tests: **64 total OK** (45 prior + 19 Stages 5–8).

## Stage 5 — integration through contracts (`src/uai/stages5_8/`)
- `contracts.py`: declared input/output contracts for 10 modules (creative,
  identity, anatomy, temporal, physics, memory, executive, construction,
  evaluation, correction); payloads validated at every boundary — missing
  field, wrong type (bool is not int), unknown module are structured
  findings, never silent coercion.
- `integration.py`: executive route → creative compound + capacitor →
  identity gate → anatomy gate (expression claim blocked until 0 errors) →
  temporal chart → physics (hair/balance/stylised flag) → construction
  sampling → evaluation → bounded correction (correctable structural only) →
  controlled memory (verified record only on pass).
- Cross-module fault injection (EXPERIMENTAL EVIDENCE, synthetic): clean
  pipeline passes; **10/10 planted faults detected at their boundary** —
  identity drift, hidden hand, merged fingers, costume drift, joint limit,
  continuity snap, unbalanced physics, memory contradiction, malformed
  evaluation finding (contract break), capacitor overexpression. Identity/
  anatomy failures block the expression claim; no gate rescues another.
- Bound: descriptor/skeleton payloads, not images. Painted anatomy/likeness
  remain owner-eye, unproven.

## Stage 6 — evaluation + correction harness
- Planted-error suite: **18/18 detected, 0 false positives** on 5 clean
  action controls. Categories: identity 3/3, schema 1/1, anatomy 6/6,
  temporal 3/3, creative 1/1, physics 1/1, contract 2/2, memory 1/1
  (INFERRED blocked from canon).
- Correction v2 (`repair_scene`): joint-limit keyframe clamped → 8/8;
  one-frame continuity snap keyframe replaced by time-weighted neighbour
  interpolation → 8/8 (Stage-3 midpoint insertion measured 7/8 on the same
  case — a one-frame snap is invisible to midpoint insertion at the sampling
  grid); bone stretch regenerated from FK → pass; missing identity anchors
  **refused**, still failing 6/8 (honest: corrector must not invent identity).
- Bound: structural repair only; feeling/art/identity invention refused.

## Stage 7 — optimisation against measured baseline (quality first)
Workload: compound wave→bow, 97 frames @24fps. Quality equivalence checked
before speed: one-pass fast evaluator summary matches baseline `evaluate()`
failed-requirement set on clean **and** planted inputs; planted violation
detected by both. Observed medians this CPU (10 repeats, load-dependent):
baseline evaluate 4.07 ms, fast summary 2.75 ms (~1.5×), scene-cache hit
0.37 ms vs sample+evaluate 28.6 ms (identical frames/findings, read-only
shared-result contract). Negative result kept: frame-hash cache hit 16.1 ms —
hashing/deepcopying frames costs more than evaluating; scene-keyed cache is
the usable form. Screening stride-4 alone misses the planted single-frame
violation (Stage-3 law re-confirmed); screening + full verification
preserves quality. No general speedup or 700× claim; timings are local
medians only.

## Stage 8 — unseen synthetic generalisation
- Pipeline: **45/48 unseen combinations OK** (4 characters × 4 styles ×
  4 scene contexts shuffled seed 20261217, 8 held-out instruction
  templates/orders, fps 12/24/30, segment 1.5/2.0/2.5 s, charge 0–5).
  All 3 failures are `motion_continuity` at fps 12 + 1.5 s segments: the
  evaluator's 30°/frame threshold is not fps-normalised, so legitimate fast
  motion at low fps fails. Kept as a named limitation, not tuned away.
- Novel-verb probes (dances/jumps/spins/claps): planner records unknown
  words and defaults to idle — counted as limitation, not pass. Keyword
  planner does not understand new verbs.
- Motion: ridge predictor (trainable/total **18**, imported 0; trained
  sine/arc seeds 200–215 unchanged) on unseen families seeds 9000–9007:
  beats both baselines on chirp (9.4e-4 vs linear 2.5e-3) and damped
  (8.2e-5 vs 4.2e-4); **loses** on circular (1.3e-2 vs linear 4.9e-5) and
  piecewise_ramp (1.4e-2 vs persistence 4.8e-3). Losing families kept,
  not tuned on. Sparse-keyframe reconstruction MSE (budget 8) recorded
  per family in results JSON.
- Bound: combinations/families are new, components are the same synthetic
  ones. No real character/style/scene/format generalisation claimed.

## Not done / gated (owner permission required)
Visual perception/extraction, real motion datasets, pretrained models, large
downloads, paid APIs: licence/cost gate. Painted anatomy, identity likeness,
capacitor readability, pro animation, phone performance, language
understanding beyond keywords: NOT proven. Prior failures stand unrescored:
organ v1/v2, Stage A layers cap, R1 bound, R2 2/6, R2v2 1/9, visual v6 cap.

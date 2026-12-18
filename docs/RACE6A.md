# Race-6 Part A — blending clamp by construction (2026-12-17)

Protocol `RACE6_PROTOCOL.md` Part A, sha256
`56d434b6e343a69b668514984d082936c73ab4c018c59fe885de366e6cbe600c`,
pre-registered before scoring; no tuning after scoring. Code
`src/uai/race6/blend_budget.py`, results `examples/race6/blend.json`,
tests `tests/test_race6_blend.py` (15). Race-5 code/registry/metrics
reused unedited; same 9 blend instructions as race-5. Learned
parameters 0, imported 0. No general/pro/likeness claim.

## Method (OBSERVED construction)

Race-5 `additive_clamped` clamped keyframes posthoc to exactly the
limit; sampled smoothstep interpolation then exceeded it by float
epsilon (evaluation 8/8 on only 6/9). New arm `additive_budget`: at
plan time, per segment + shared joint, raw additive keyframe sums are
scaled by one factor `s = min(1, hi'/max_pos, lo'/min_neg)` with
inner bounds `lo' = lo + 0.01deg`, `hi' = hi - 0.01deg` (margin fixed
in protocol); planned keyframe = `s * sum`. Interpolation between
in-bounds keyframes is convex, so sampled frames are in-bounds by
construction. No posthoc clamp function is applied to any angle.
Non-shared joints and single-action segments keep solo values
unscaled, as in race-5. Control `additive_unscaled`: same additive
composition, `s = 1`, no clamp.

## Bars (all PASS as written)

- Evaluation 8/8 count (primary): **9/9** (race-5 additive_clamped 6/9).
- Limit exceedance events, strict no-epsilon count: **0 at keyframes,
  0 at sampled frames** (24 fps).
- `clamp_events_applied = 0` by construction.
- Scale factors logged per segment+shared joint in `blend.json`
  (`budget_log`): 6 joints scaled (`s < 1`), min `s = 0.6264`
  (dance while wave, shoulder_r raw max 271.38deg → 169.99deg);
  others: shoulder_r 0.8095 (hide/wave, raw 210deg), spine 0.9089
  (bow while reaching, raw 55deg), spine 0.9236 + neck 0.9530
  (spin while hide). Raw pre-scale exceedance events: 18 — the same
  18 race-5 clamped posthoc.

## Comparison (race-5 arms recomputed with race-5 code, same registry;
no arm promoted post-hoc)

| arm | eval 8/8 | kf exceed | sampled exceed | clamp applied | mean range ratio (9) | mean corr (9) |
|---|---|---|---|---|---|---|
| additive_budget | 9/9 | 0 | 0 | 0 | 2.701 | 0.509 |
| additive_unscaled (control) | 4/9 | 18 | 113 | 0 | 2.807 | 0.509 |
| ownership (race-5) | 9/9 | 0 | 0 | 0 | 1.379 | 0.477 |
| additive_clamped (race-5) | 6/9 | 0 | 3 | 18 | 2.702 | 0.505 |
| mean (race-5) | 9/9 | 0 | 0 | 0 | 1.404 | 0.509 |
| max_abs (race-5) | 9/9 | 0 | 0 | 0 | 2.716 | 0.482 |

Race-4-five subset: budget range ratio 3.071, correlation 0.414
(additive_clamped 3.071 / 0.413; ownership 1.586 / 0.396). Control
max exceedance 101.38deg (dance while wave shoulder_r); its sampled
exceedance count (113) shows the raw failure is not epsilon-only.
Budget range ratio is essentially the clamped arm's (2.701 vs 2.702)
with correlation preserved exactly vs control (per-joint constant
scale is linear; clamping distorted it to 0.505).

## Bound

Angle-signature preservation only, on the same 9 synthetic
instructions; scaling shrinks shared-joint range by construction
(measured above, not hidden). This fixes the epsilon joint-limit
failure mode by construction; it is not evidence about animation
quality, likeness, or general blending. Race-5 failure preserved
unrescored.

## Part D demo

`examples/race6/demo.html`: static local page, no external requests,
works from `file://`. Embeds Part A results table + scale-factor
chart, prior race-5 summary, and placeholders for
`identity_hand.json` / `jepa.json` until Parts B/C land; re-runnable
builder `python -m uai.race6.blend_budget --demo-only` embeds those
JSONs when present (Space publishing is parent action).

# Race-4 — more CMU/direct horizon, fps continuity, stricter acceptance,
# novel verbs, parallel keyframes, JEPA-style latent (2026-12-17)

Protocol `RACE4_PROTOCOL.md` sha256
`818fb71c725b1e08120de6f7ba07a54d4e649cd096b98247cbc2fe609c8c08ba`,
written/hashed before any race-4 download or scoring; no tuning after.
Code `src/uai/race4/`, results `examples/race4/results.json` sha256
`c4f266d65508327684c5d25d5ac88d459fd9c3185e9234362344aeb9aae8cc13`.
Tests 100 total OK (93 prior + 7 race4). No general/pro/likeness claim.

Deviations recorded (not hidden):
1. Candidates 14_01 (4,227,101 B) and 15_01 (4,166,707 B) exceeded the
   protocol 2,000,000-byte cap; size was only known after download.
   Both excluded and deleted, hashes recorded in results.json; no
   substitute clips chosen.
2. Short clips (08_01: 70 sampled frames, 09_01: 37) have no test
   origins at h30 (09_01 also h15): recorded null with per-horizon
   denominators, never substituted. Protocol had not specified this.
3. Novel-verb verification: scene schema enumerates known actions, so
   dance/jump/clap/spin scenes fail `scene_schema_valid` by
   construction. "Verified" therefore = other 7 motion checks pass,
   schema rejection reported separately. This is a system limitation
   discovered, not a pass: learned verbs cannot yet enter the schema.

## More CMU clips, direct-horizon prediction (10 clips)
New clips under same CMU terms: 05_01, 09_01, 13_01, 20_01, 25_01,
49_01 (plus existing 02/08/16/35; action identity unverified).
Mean MSE (denominators h1/h4/h8=10, h15=9, h30=8):
- ridge_direct_h best mean at h8/h15/h30 (1.278 / 2.449 / 1.728);
  ridge_small_recursive best/tied h1 (0.0072) and h4 (0.271).
- Wins vs linear: ridge_direct 9/10, 9/10, 10/10, 9/9, 8/8;
  ridge_small 9/10, 10/10, 10/10, 9/9, 8/8. Persistence beats linear
  8/8 at h30 (linear diverges: mean 30.05).
- ridge_large_recursive is bimodal: best on 5-6 clips at h4-h15 but
  catastrophic mean (h15 107.4; 25_01 h30 431.9, 13_01 h30 63.9) —
  kept. Direct-horizon (2 params) is the robust long-horizon method
  here; recursive large ridge is not.
Bound: chronological split per clip, hips-relative file units.

## fps-normalised continuity (new rule; old evaluator unchanged)
New rule max velocity <= 720 deg/s from actual dt.
- Authored actions x fps x duration (50 cases): old pass 43/50,
  new pass 50/50. All 7 disagreements are old-rule false failures at
  fps 6/12 (wave/shy_hide) — the stage-8 fps12 failure class is
  explained and removed by normalisation, not by tuning.
- Planted 40-deg one-frame snap: new rule flags fps 24/48/60
  (960/1920/2400 deg/s), passes fps 6/12 (433/480 deg/s incl. authored
  motion) — registered bound: at low fps a one-frame jump is
  velocity-indistinguishable from fast authored motion. Old rule
  flags all fps but also flags legitimate low-fps motion.
- Sine ground truth: 0.5 Hz measured max velocity 180-188 deg/s
  across fps 6-60 (analytic 188.5), passes all; 3 Hz control fails
  fps >= 12, aliased to 0 at fps 6 (reported bound).

## Stricter generative acceptance
Same race-3 candidates (N=200/action, generated + uniform control).
Generated acceptance unchanged: wave/reach/idle/shy_hide 1.00,
bow 0.96 (same epsilon joint-limit failures). Control acceptance
collapses to 0.00 for every action (was 0.355-1.00; reach/idle were
1.00). Signature MAD, non-moved restraint, and return-to-rest each
reject 200/200 controls. The race-3 evaluator discrimination failure
is closed by pre-registered signature criteria, not by retuning the
old evaluator (which is unchanged).

## Novel-verb learning from verified examples
Dance/jump/clap/spin: 20 training examples/verb, all 20 kept by
verified filter (7 motion checks; schema rejects novel action, see
deviation 3), prototype = mean keyframe vector, 320 stored values.
Held-out classification 20/20 per verb (80/80) vs known-action
prototypes included. Learned-prototype generation passes 7/7 motion
checks (7/8 with schema), distance to held-out examples 39-50 vs
idle-prototype distance 217-291. Unseen "swim": abstains 20/20 at
pre-registered distance >120 (nearest distances 143-159) instead of
silent idle. Bound: synthetic authored templates, sigma 8/3 noise;
example-acquisition mechanics only, not language understanding.
Schema must be extended (new protocol) before learned verbs are
first-class scenes.

## Parallel segment keyframes
Ownership rule (last parallel action owns joints it moves, conflicts
logged) implemented; all 5 instructions evaluate 8/8, export reload
equal, local-edit outside keyframes bit-identical.
- "hide while wave then bow": both signatures present (shoulder_r
  range 150 wave, shoulder_l 60 hide) vs old parallel-ignored
  (60/60, wave absent).
- Conflict cost is real: "wave while bow" shoulder_r range collapses
  150 -> 10 because bow owns shoulder_r/neck; "bow while reaching"
  spine 45 -> 10 because reach owns spine. Parallel merging works
  mechanically; joint-ownership conflicts destroy the sequential
  action's signature on shared joints — blending/additive composition
  is future work under a new protocol, not claimed here.

## JEPA-style linear latent predictor vs baselines
PCA encoder latent 8 (378 params) + ridge latent predictor/horizon
(136 params), total 514/horizon, imported 0. JEPA-style architecture
only (shared linear encoder, latent prediction, decoder for reporting).
- Within-clip mean decoded MSE: h1 0.405 (reconstruction bottleneck
  dominates; linear baseline 0.0097), h4 0.493, h8 0.823, h15 1.953,
  h30 2.832. Wins vs linear 1/10, 6/10, 8/10, 7/9, 7/8 — latent
  predictor only becomes competitive at long horizons; vs
  ridge_direct_h mean it wins only h15 (1.953 vs 2.449) and loses
  h1/h4/h8/h30 (h30: 2.832 vs 1.728).
- Cross-clip pooled (train 02/05/08/09/13, test 16/20/25/35/49):
  mean decoded MSE h1 0.918, h15 2.108, h30 3.801; wins vs linear
  0/5, 2/5, 4/5, 4/5, 5/5; loses to per-clip ridge_direct_h mean
  at h1/h4/h8/h30, roughly ties h15 (2.108 vs 2.142).
- No collapse: predicted-latent effective rank 1.04-2.58 at h15
  (low — latent prediction is near-1D, reported), latent MSE far
  below shuffled control on most clips (16_01 h15 latent 3.238 vs
  shuffled 3.221: no signal there, kept).
Verdict: small linear JEPA-style predictor does not beat direct
ridge; bottleneck cost at short horizon is decisive. Negative kept.

## Next feasible (not done, no tuning of the above)
Schema extension for learned verbs; additive/blended parallel
composition for shared joints; nonlinear latent predictor only if it
can beat ridge_direct_h under a new protocol; owner labelling for
landmark accuracy (still UNKNOWN).

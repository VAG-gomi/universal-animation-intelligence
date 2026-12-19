# Organ-feedback loop redo — FAIL kept, melt avoided, sense not established

Owner correction: feedback source is v1 full-stack organs judging
right/wrong per section, not invented proxy judge. Owner label on
prior loop video: "third panel melted". Protocol
`docs/ORGAN_FEEDBACK_PROTOCOL.md` sha256 b2131e178ad7... pre-registered
before scoring; verifier handoff `docs/team_handoffs/VERIFIER_ORGAN_FEEDBACK.md`
incorporated. Runtime 177.3s (fast vs prior 454s). Tests 4 OK.
All loops burned; LOCO = validation. No downloads, Q1-Q4 unanswered.
Owner verdict UNJUDGED, likeness UNKNOWN, step3 unseen FAIL stands.

## What was connected (causal organ feedback -> correction)
Executive plan (hand-set fear/expression cap -> gain ceiling);
TRACE/S_t section spacing/hold/unknown from generated rig flow, full
`eye_trace_st` diagnostic on idle panels; evaluator causal subset
(generated spacing/CV vs training-loop reference); JEPA LOCO trust
scalar (training S_t contracts only, held excluded); CORA verified
rules incl. owner melt label -> damping rule selector; identity/
anatomy boundary = scoring melt metric only (never-gate law kept);
efficiency = timing/cap only. Held actual never enters feedback:
actual+future perturbation bitwise PASS all held segments (B8).
Correction damped: eta 0.35 halved by CORA melt rule, cap 2, gain
clip log[0.2,3] with executive cap. Final iteration only.

## Results (mean 5 validation folds)
| Arm | warp MAE | spacing ratio | spacing corr | direction cos | boundary excess |
|---|---|---|---|---|---|
| initial (off) | 24.490 | 0.126 | 0.050 | 0.0010 | 0.0038 |
| organ feedback | 25.335 | 0.192 | 0.150 | 0.0025 | -0.0075 |
| transfer theta | 25.220 | 0.185 | 0.159 | 0.0033 | -0.0064 |
| amount-matched generic | 25.336 | 0.192 | 0.150 | 0.0026 | -0.0076 |
| sign-flip | 24.081 | 0.098 | 0.033 | -0.0009 | 0.0001 |
| copy_true_freeze | 23.208 | 0.000 | 0.000 | 0.0000 | 0.0124 |

Iteration spacing: 0.126 -> 0.149 -> 0.192 (no overshoot; prior proxy
loop 0.126 -> 2.816 -> 4.233 -> 1.351, warp 30.896, idle warp 44.97).
No fold warp blowup (worst organ/initial fold ratio ~1.11).
TRACE diagnostic idle: confidence initial 0.965 -> organ 0.954,
unknown frac 0.0020 -> 0.0106 (more movement, less traceable).

## Bars
B0 organ discrimination FAIL (AUROC 0.721 < 0.80, > shuffled p95 0.542)
B1 warp vs initial FAIL (25.335 > 24.490; anti-blowup part held)
B2 warp vs copy FAIL (25.335 > 23.208)
B3 spacing FAIL (0.192, no fold in [0.5,1.5]; log-err down held)
B4 direction cos FAIL (0.0025 < shuffled-section p95 0.00262 and
   < amount-matched 0.0026) — kill criterion: organ per-section
   sense NOT established; organ arm equals amount-matched generic.
B5 spacing corr PASS (0.150 > initial 0.050 and > shuffled p95 0.14995,
   margin razor-thin)
B6 melt boundary PASS (-0.0075 <= 0.0038+0.05)
B7 transfer PASS (log-err 1.842 < 2.181)
B8 leakage bitwise PASS
Overall pass=false.

## Diagnosis (OBSERVED -> INFERRED)
- Melt fixed by damping, amount under-corrected: CORA halving + cap 2
  + clipped log-ratio moved spacing only 0.126->0.192. Not retuned:
  burned loops, tuning after scoring forbidden.
- Per-section organ sense = generic anti-freeze gain: amount-matched
  arm matches organ arm on every metric; shuffled-section p95 beats
  organ cos. Organs judge amount/timing, not direction — verifier
  prediction confirmed. Direction cos near chance all arms.
- JEPA trust inert: 1.0 in all folds (persistence/jepa_h15 > 1
  clipped at epochs=100 LOCO refit); declared, not evidence.
- Sign-flip improves warp (24.081) by freezing more — MAE rewards
  laziness again; spacing/cos/corr all worsen under sign-flip.
- Allowed claim only: causal organ feedback loop runs fast, does not
  melt, improves spacing amount/corr slightly at warp cost; acting
  direction, unseen generalisation, likeness NOT established.

## Next honest step
Owner per-section labels (direction/timing/fear/body-part) or acting
data Q1-Q4; or owner amendment if identity melt-guard should enter
correction. Do not tune eta/cap on burned loops and claim improvement.

Files: `src/uai/organ_feedback/`, `tests/test_organ_feedback.py`,
`examples/organ_feedback/results.json`,
`examples/organ_feedback/actual_vs_initial_vs_organ_vs_copy_idle.mp4`
(actual | initial | organ | copy; third panel = organ, owner judges).

## Reviewer bounds (independent recomputation)
Summary/bars recomputed from folds exact match; protocol sha matches;
pass=false correct; kill criterion triggered in substance (organ
sense not established). Reviewer handoff preview recorded in run
record; allowed claim is amount/timing calibration without melt only.

## Reviewer bounds (independent recomputation, full)
Summary/bars exact match, pass=false. B5 nominal PASS degenerate:
corr 0.14998 vs shuffled p95 0.14995 margin 3e-5, one fold; report
as null-equal, not evidence. Root mechanism saturation: log-ratio
clipped 0.7 nearly every section, eta_eff 0.175, uniform gain x1.278;
shuffled-section identity in 4/5 folds, amount-matched bitwise
identical 4/5. Attachment downgrade: executive/JEPA/CORA attached
but inert constants (cap never binding, JEPA trust 1.0, CORA uniform
eta halving); TRACE/S_t and evaluator NOT judging sections in loop
(rig flow spacing relabel + hand-built training-reference subset,
eye_trace_st post-hoc diagnostic only, unknown frac x5 worse);
identity scoring-only honest; efficiency cap-only honest. Claim
ceiling: uniform gain spacing-amount response at warp cost, not
organ section judgement/direction/acting; B1/B2/B3 fail so not
successful calibration. Next iteration must fix saturation first
before controls can discriminate; no rescue on burned folds.

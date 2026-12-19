# Feedback reply loop protocol (pre-registered before scoring)

Owner order 2026-12-19: do the feedback loop. Generate movement
sections -> judge -> correct sections -> replicate improved sections ->
iterate capped. Team roles: builder / verifier / reviewer (separate
contexts, handoff files). No downloads. Q1-Q4 unanswered.

## Judge sense (Muse proxy diagnostic, NOT owner eye)
True owner labels are sparse (replication PASS, race28 Video2 won,
flat/jiggle/ghost/freeze FAILs, laws). Judge is therefore trained as a
proxy: GOOD sections = actual animation sections from training loops
(owner-approved actual movement); BAD sections = owner-rejected failure
modes synthesised from training actuals only: freeze, persistence,
shuffled-time, reversed-time, 0.1x shrink, 2.5x overmove, sinusoidal
jiggle. Judge features use generated section + seed/fear only, NEVER
held true future: spacing level/CV, hold frac, snap frac, jerk,
part coherence, excursion ratio, return distance, inward bias,
downward bias, participation entropy, max part speed.
Ridge judge on standardized features, label good=1/bad=0.
`owner_verdict=UNJUDGED`; likeness UNKNOWN; step3 unseen FAIL stands.
All 5 loops burned; outer LOCO = validation only.

## Loop
Generator = preunseen Pipeline rollout (race47 rig K=12, rehearsed
ridge + Aigrim taskvec blend, CFHM/fear/clock inputs), warp own seed
pixels only, forever-2D, identity observer never gate, anatomy UNKNOWN.
Sections = 6 sections x 10 steps of the 60-step rollout.
Correction knobs theta (per segment, updated between iterations from
judge weights x feature->knob signed mapping): per-section gain
schedule (6), smoothing, spring-to-seed (excursion-return), gate
sharpness (camera-clock hold/snap), inward bias (fear-body).
Cap = 5 correction iterations. Eta and knob bounds fixed in code
before scoring. Correction sees judge output only; true future used
only for final scoring metrics.

## Arms / controls
- initial (no feedback)
- feedback (judge-driven)
- shuffled_judge: judge feature weights permuted, 5 seeded draws/fold,
  same loop/bounds (pure control)
- copy_true_freeze (warp reference)
Judge discrimination scored on held loop actual vs bad transforms
(scoring only, never correction input).

## Bars (PASS = all; honest FAIL kept)
B1 judge AUROC held >=0.80 and > shuffled-judge AUROC p95
B2 final spacing ratio in [0.5,1.5] and log-spacing error < initial
B3 final direction cos > initial and > shuffled-judge mean final
B4 final warp MAE < initial and < copy_true_freeze
B5 final spacing corr > initial
B6 final judge score > initial and > shuffled-judge mean final
Kill: if shuffled judge matches/beats feedback on B3+B6, judge sense
is decoration; if spacing fixed but cos/warp fail, movement amount
without direction (race51 pattern) — do not claim acting.

## Amendment 1 (verifier, before any scoring)
Cap reduced 5 -> 3 correction iterations. Shuffled-judge draws 5 -> 20/fold.
Exam type declared: Exam-B sense mechanism on validation loops; warp/cos
are joint bars, no unseen/prediction claim beyond validation.
Future-perturbation bitwise test required on feedback path (judge +
corrections unchanged when held future perturbed).
Transfer arm: theta averaged from feedback on TRAINING loop sections,
applied to held loop with NO feedback; reported, bar B7 transfer spacing
log-error < initial. Same-section repair alone is not learning.
Judge sees no arm names/metrics/round/history. All candidates logged.

## Amendment 2 (builder, before scoring; train diagnostic only)
Linear judge cannot express spacing band (freeze low + overmove high both
bad; train AUROC 0.78, log-spacing weight wrong-signed). Judge becomes
quadratic band judge: ridge on squared deviation from good-section
feature mean/sd. Shuffled control permutes those weights. No held
metric inspected.

## Deviation/bugfix during run (results discarded, rerun)
Gain applied to angle/log-scale channels caused exp overflow in warp.
Fixed: pivot gain full, angle/scale damped 0.25x, per-step clips
pivot +-8px, angle/logscale +-0.05. No results were read.

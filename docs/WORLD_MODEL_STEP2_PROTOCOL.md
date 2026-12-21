# World Model Step 2 Protocol (pre-registered, before scoring)

Engineering order step 2. Verifier bars: team_handoffs/
VERIFIER_WORLD_MODEL_STEP2.md. Researcher map:
RESEARCHER_WORLD_MODEL_STEP2.md. Frozen before scored run;
protocol sha256 recorded in results. No retune after scoring;
FAIL kept. Inherited bound: step1 notebook integrity synthetic
only; real arm same rig extraction, NOT independent video
understanding. Anatomy/likeness/camera/events UNKNOWN unless
derived below. Identity observer never gate. Owner eye not spent.

## Declared tier and predictor class
PREDICTIVE tier attempt, predictor class (b). If skill bars
fail, step2 FAIL at predictive tier stays in ledger; no
post-hoc downgrade to tracker claim from same scored run.
Predictor (per object, local): blend of (i) damped constant
velocity, damping tau=4 frames: disp_h = disp_t +
v_t * tau*(1-exp(-h/tau)), v_t = mean backward velocity over
last 3 frames; (ii) per-part recorded-continuation ensemble:
top-8 library windows (calibration/train material only) matched
on that part's prefix displacement trajectory (RMSE), weighted
exp(-rmse^2/(2*2px^2)), predicted disp = weighted mean of their
recorded disp at t+h. Blend weight w_h per horizon chosen on
calibration material only by formula: w = argmin over
{0,.25,.5,.75,1} calibration mean error (w=ensemble share),
ties -> smaller w. Library windows never from scored loop/item.
Uncertainty: per-horizon 80% interval half-width = calibration
80th percentile of per-object radial error of blended predictor,
floored 0.5px, capped 24px; per-object scale factor
(0.75 + min(speed_px_frame,2)/2) declared. Level 0.80.
Prediction object labelled PREDICTION_NOT_FACT with horizon,
based_on_t, px interval. Never written into Record/state fact.

## Interface / causal prefix
observe(prefix_record) -> SceneState; predict(state, library,
calibration, h) -> prediction | Unknown; consistency(prefix)
-> verdict; serialize/deserialize state hash-bound.
Prefix record encoded by scorer from frames <= t only;
production.end_disp of prefix is disp at t (not future).
Future-swap: scorer changes withheld future only; state and
prediction must be bit-identical (builder never receives it).

## S_t fields (present-or-Unknown, provenance each)
objects K ids; geometry absolute positions centroid+disp_t
(Unknown if spatial Unknown) + relative offsets all pairs;
poses position + angle_scale iff in record else Unknown;
motion velocity px/frame + px/s at declared dt, speed;
camera declared panel screen_px_480_y_down 480x480 (assumption
labelled, no camera motion invented); events frozen vocab
{hold_start, hold_end, peak_excursion, direction_reversal,
arrival_at_goal, constraint_violation} derived from prefix;
constraints panel_bounds, safe_warp_24px, goal_distance iff
goal packet in semantic slot else Unknown; violations flagged
never clipped; uncertainty per object px (speed-scaled base
1px + jerk term, declared formula in code).
Dependency graph: single-object swap may touch only fields
naming that object, relative offsets naming it, its events/
constraints/uncertainty/prediction. Goal swap touches only
goal, goal_distance, arrival fields. Visual slot touches
nothing (ablation bit-identical).

## Material (manifest in runner, seeds frozen)
Synthetic arm: 24 scored + 24 calibration trajectories,
K=12, T=32, dt=1/12, asymmetric excursion-return / hold /
opposed families, distinct part amplitudes/phases; prefix
t=15 (16 frames), horizons h=1,4,8. Includes pure hold,
panel-violation and safe-warp-violation planted items in
state checks (separate probes, not prediction denominators).
Real arm: 5 avatar loops LOCO; rig K=12 recomputed per fold
(kmeans train loops, race47 method), segments anchors
0/15/30/45, path = pivot disp frames 3..62; prefix frames
3..18 (16), horizons 1,4,8 (future frames 19/22/26 withheld).
Calibration/library: train loops only; calibration residuals
by inner leave-one-train-loop-out. Part identity fold-relative,
anatomy UNKNOWN. dt=1/12 declared assumed, not measured.

## Bars (all gates, per arm reported separately)
B1 fidelity: fields present-or-Unknown 100%, 0 invented;
synthetic derived position/velocity/relative errors within
verifier tolerances; planted violations flagged 100%;
serialize roundtrip hash-identical, corrupt -> Unknown.
Events: peak/reversal/hold on synthetic within +-1 frame
>=90% of manifest-derivable events (scorer computes same
frozen definitions on full prefix ground truth).
B2 locality: single-object swap untouched fields bit-identical
and swapped registers; goal swap history bit-identical;
duplicate identical 100%.
B3 shuffle detection by type (frames, part labels, timestamps):
semantic = consistency inconsistent naming field OR uncertainty
rise on affected vs clean; synthetic 100%, real >=95% per type;
clean false-flag <=5%.
B4 reversal: velocity sign/event order/prediction direction
reverse on asymmetric items; 2x time-scale changes velocity.
B5 prediction skill h=4,8 both arms: mean per-object error
<=0.85x persistence AND <=0.90x constant-velocity; direction
cos median >=0.5 where actual disp>=6px (reported; if <10 such
objects, underpowered = bar not passed); coverage of
predictions >=80% non-probe items; label 100%.
Excursion-return slice = all items here (declared), reported.
B6 uncertainty: coverage in [0.65,0.95] per horizon per arm
(n>=40 else underpowered not passed); median half-width h4
<=24px and <= trivial persistence-interval width (calibration
80th pct persistence error, same scale factor); width strictly
increases h1<h4<h8 median; shuffled/unknown probes widen or
abstain 100%.
B7 unknown propagation: spatial/motion/semantic/visual absent
probes -> affected fields Unknown, unaffected tracked,
goal-distance without goal Unknown, 100%.
B8 causality: future-swap bit-identical 100%; shuffled-history
prediction error >= clean on >=90% items OR uncertainty rise.
B9 laws: visual ablation bit-identical; no anatomy/likeness/
3D/camera-motion invention; no purpose/chunk/pixel decision
in step2 code.

Kill: leakage, non-local swap, systematic missed control,
silent unknown fill, unlabelled/baseline-losing prediction,
identity gating, claim inflation. Claim ceiling = verifier
PREDICTIVE sentence on frozen set only if all bars pass;
else FAIL with per-bar results. Not purpose/agency/acting/
newborn learning; step3 unseen FAIL stands; Q1-Q4 unanswered.

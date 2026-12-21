# World Model Step 2 — FAIL kept (predictive tier)

Engineering order step 2. Protocol WORLD_MODEL_STEP2_PROTOCOL.md
frozen before scoring, sha in results. Team: verifier bars +
researcher connection map (team_handoffs/*_WORLD_MODEL_STEP2.md),
builder implementation, reviewer separate.

## Short card (owner-readable)
> Step 2: she keeps a scene notebook — what exists, where,
> how it moves, what is unknown. Swapping one part changes
> only that part. Shuffled time is caught.
> But guessing future movement still loses to staying still
> on her real loops. Freeze wins again. FAIL kept.
> Not acting. Your eye was not spent.

Built src/uai/newborn/world.py: observe(causal prefix Record)
-> SceneState S_t (objects K=12 screen clusters, geometry,
poses angle/scale Unknown unless in record, motion backward
velocity, camera declared fixed panel assumption, events
frozen vocab, constraints flagged never clipped, per-object
uncertainty px, goal or Unknown, provenance per field);
consistency(); predict() labelled PREDICTION_NOT_FACT,
damped-CV + per-part recorded-continuation ensemble, blend
weight + 80% half-width from calibration material only;
serialize hash-bound, corrupt -> Unknown. Visual slot never
read. Runner run_world.py, tests test_world 5 OK.

Material: synthetic 24 scored + 24 calibration trajectories;
real 5 avatar loops LOCO, rig K=12 recomputed per fold,
prefix 16 frames, horizons 1/4/8, calibration inner-LOCO
train loops only. Real arm same rig extraction — NOT
independent video understanding (step1 bound inherited).

Results examples/world_model_step2/results.json:
- PASS bars: B1 fidelity, B2 locality (single-object + goal
  swap, duplicate), B4 reversal/timescale, B6 uncertainty
  both arms (coverage synth .82/.77/.65, real .84/.85/.83;
  width grows with horizon), B7 unknown propagation,
  B8 causality (future-swap identical, shuffled history
  worse/uncertain 24/24), B9 visual ablation identical,
  B5 direction synthetic.
- FAIL bars: B3 shuffle detection synthetic — frames 24/24,
  timestamps 24/24, clean false-flag 0, but part-label
  permutation only 5/24 (permuted motion from fixed centroids
  is internally plausible; no identity reference in state —
  detection not established). B5 skill synthetic: beats
  persistence (h4 ratio .61, h8 .79) but loses to constant
  velocity at h4 (ratio 1.20; h8 .88). B5 skill real: loses
  to persistence/freeze at h4 (1.08) and h8 (1.05), beats CV
  (.76/.64). B5 direction real: h4 cos median -0.15 (n=24),
  h8 0.56 (n=62).
- pass=false. Predictive tier FAIL stays; no post-hoc tracker
  downgrade from this scored run, no retune on burned material.

Reviewer CONFIRM FAIL, not invalid (REVIEWER_WORLD_MODEL_STEP2):
no leakage found; several PASS sub-bars downgraded NOT
ESTABLISHED (runner checks weaker than protocol: B1 no
fidelity/event scoring, B2/B4/B7/B9 single-item probes,
B6-real flips FAIL under protocol width text, synthetic
direction cos vacuous fixed-direction parts, real B3 never
run). Every deviation inflates PASSes; correcting deepens
failure. Claim ceiling: failed predictive attempt only.

Diagnosis: state tracking/locality/causality/uncertainty
mechanisms work as servants; future-direction prediction
does not beat freeze on real loops — same direction bottleneck
as races21-53, now measured inside world model. Amount/
continuation ensemble does not supply purpose direction.
Next honest step: owner ruling — step3 watch+practise may
not build on predictive S_t claim; tracker-tier re-run needs
new manifest/fresh set if owner wants that claim, or acting
data Q1-Q4 / purpose-labelled sections first. Step3 unseen
FAIL stands, likeness/anatomy/camera UNKNOWN, Q1-Q4
unanswered, owner verdict UNJUDGED.

# Status — UAI (2026-12-17)
Evidence classes per rulebook. **UAI general intelligence: NOT created/claimed.**

## Stage 0 audit — complete (OBSERVATION)
`STAGE0-AUDIT.md`: existing spec/status/avatar/M0/S0/R0, failures preserved,
CPU-only environment, no dataset/checkpoint/licence register, parameters 0.

## Stage 1 — documentation complete (CONSTRUCTION)
README, PROJECT_CHARTER, RESEARCH_REGISTER (17 entries R-01–R-17, 28 URLs,
established vs proposal separated, licence gaps flagged), ARCHITECTURE,
SYSTEM_SPECIFICATION (contracts), DATA_MODEL, TRAINING_SPECIFICATION,
EXPERIMENT_PLAN, DECISION_LOG, KNOWN_LIMITATIONS, this STATUS.

## Stage 2 — minimal vertical slice IMPLEMENTATION + EXPERIMENTAL EVIDENCE (synthetic)
Pure Python 3.12 stdlib, zero learned parameters.
Pipeline verified by running:
`PYTHONPATH=src python3 -m uai.cli "Miss Shy Lady waves shyly" --out examples/out`
→ action wave, 49 frames @24fps/2.0s, evaluation 8/8 pass, artifacts
scene.json/project.json (editable)/contact_sheet.svg (33,209 B, stick/
silhouette not final art)/evaluation.json/prediction.json.
Tests: `PYTHONPATH=src python3 -m unittest discover -s tests -v`
→ **22 tests, OK** (validation rejection, FK bone constancy, planted joint-limit/
continuity/identity violations caught, interpolation, parsing, prediction,
render/export).
Prediction baseline (synthetic, seed 0): persistence MSE 0.00575955 vs linear
extrapolation 1.07e-31 on linear trajectories; curved-sine also recorded in
prediction.json. This is baseline arithmetic, not motion intelligence.

## What this proves / does not prove
Proves: contracts execute end-to-end, anatomy constraints countable, evaluator
catches planted violations, editable project export, reproducible tests.
Does NOT prove: perception, likeness/identity, painted anatomy (fingers),
expression/capacitor readability, physics, prediction on real motion, learning,
generalisation, pro animation, phone performance.

## Preserved failures (not rescored/tuned)
Organ v1/v2 FAIL; Stage A layers FAIL cap; R1 bound unscored; R2 2/6;
R2v2 1/9; visual v6 practice FAIL cap (anatomy). Ledger:
`workspace/your_files/STATUS.md`.

## Next (no owner interference needed; permission only for gated actions)
Stage 3 modules separately, smallest first: (1) anatomy construction sheet +
hand studies under countable gate; (2) motion representation experiment
(skeleton vs trajectory) on synthetic + licensed data only; (3) visual
extraction baseline if a licence-clean tool/dataset is approved — large
download/paid API/dataset licence = ask owner permission first.

## Stage 3 — modules separately IMPLEMENTATION + synthetic EXPERIMENTAL EVIDENCE (2026-12-17)
Nine modules in `src/uai/stage3/` (anatomy hand/construction gate, motion
representation + ridge predictor, temporal, physics/stylised, identity,
creative compound/capacitor, correction loop, controlled memory, executive/
adaptive compute); detail `docs/STAGE3.md`, results
`examples/stage3/stage3_results.json`. Tests 45 total OK (22+23).
Learned: ridge window-4, trainable/total 18, imported 0; beats persistence+
linear baselines only sine/arc held-out synthetic, loses linear/hold_step.
Representation: sparse keyframe won 4/4 synthetic families at budget 8.
Selective evaluation strides 2/4/8 miss planted single-frame violation —
screening only, full check before pass claim. No UAI/pro/likeness/painted-
anatomy claim. Gated next: visual extraction/real data/pretrained/paid =
owner permission (licence/cost). Feasible next: Stage 5 integration +
Stage 6 planted-error evaluation harness.

## Stages 5-8 — integration/evaluation/optimisation/generalisation (2026-12-17)
`src/uai/stages5_8/` + `docs/STAGES5-8.md` + `examples/stages5_8/results.json`.
Tests 64 total OK (45+19). Stage5: 10 module contracts validated at boundaries;
clean pipeline passes, 10/10 cross-module planted faults detected, identity/
anatomy failure blocks expression claim. Stage6: planted-error suite 18/18
detected, 0 false positives; correction v2 repairs joint-limit + one-frame
continuity snap (Stage-3 corrector 7/8 there), refuses identity invention.
Stage7: fast evaluator quality-identical clean+planted, median 2.75ms vs
baseline 4.07ms this CPU; scene-cache hit 0.37ms vs sample+evaluate 28.6ms;
frame-hash cache measured slower (negative result kept); screening alone
misses planted frame, full verification required. Stage8: 45/48 unseen
synthetic character/style/context/instruction combinations OK, 3 failures all
fps12+1.5s motion_continuity (threshold not fps-normalised, kept); novel verbs
unknown->idle limitation; ridge (18 params) beats baselines on unseen chirp/
damped, loses circular/piecewise_ramp. No general/pro/likeness/painted claim.
Gated: perception/real data/pretrained/paid/large download = owner permission.

## Real-motion extraction — CMU 35_01 (2026-12-17, owner-permitted)
Small licensed research: candidates checked from primary sources
(docs/REAL_MOTION.md). Chosen smallest: CMU mocap clip 35_01 walk BVH,
270,282 B, sha256 91d947f8…bc066, terms free research/commercial-product,
no direct resale; conversion no added restrictions. MediaPipe Lite /
MoveNet Lightning Apache-2.0 deferred (runtime not installed); COCO
rejected (large, image licence separate). BVH parser+FK in
src/uai/real_motion/, results examples/real_motion/results.json.
359 frames@120fps, 31 joints, T-pose frame excluded; bone-length max
deviation 4.4e-15. One-step prediction @30fps chronological split:
ridge learned MSE 0.0457 beats persistence 0.0501, LOSES linear
extrapolation 0.00586 — negative result kept, no post-score tuning.
Ridge params trainable/non-trainable/total 7098/0/7098, imported 0.
Sparse-keyframe representation MSE 0.0526 vs hold 0.7339.
Tests 70 total OK (64+6). Bound: one clip/subject/action, BVH is solved
mocap not perception; no general/pro/likeness claim.

## Perception — MediaPipe pose (2026-12-17, owner-permitted install)
Venv ~/workspace/venvs/uai, mediapipe 1.4.0 Apache-2.0 (623MB, mostly
opencv; system libegl1/libgles2 also installed, ephemeral). Model Lite
.task 5,777,746 B sha256 59929e1d…690d574a, Google BlazePose GHUM 3D,
Apache-2.0, imported frozen — UAI trainable params 0, imported count
not claimed. Code src/uai/perception/, contract registered (11 modules),
results examples/perception/results.json + overlays, docs/PERCEPTION.md.
Poses detected 8/8 character images, controls blank/noise 0/2.
Anatomy gate pass_bounded 0/8 (out-of-frame hallucinated legs on
waist-up crops, degenerate elbows, model-sheet insets, occlusion) —
bounds not tuned after scoring. Identity not established by pose.
Tests 76 total OK (70+6).

## Continuation — upper-body/hand/face/video/cross-subject/transfer (2026-12-17)
Protocol pre-registered docs/UPPER_BODY_PROTOCOL.md sha256 e99c6cf1…85f0b9
before scoring; no tuning after. Code src/uai/continuation/, results
examples/continuation/results.json, doc docs/CONTINUATION.md.
Upper-body (legs 23-32 excluded): pass_bounded 5/8, controls 0/2;
prior full-body 0/8 stands. Hand landmarker (7,819,105 B) + face
(3,758,596 B), Apache-2.0 same runtime: hands detected total 5 across
8 images, faces 2/8 — anime hand/face detection weak, kept.
Video VIDEO mode idle mp4: 60/60 sampled detected, wrist mean jump
0.142 / max 0.389 normalized — continuity poor, no ground truth.
Cross-subject CMU 02/08/16/35 trial01: ridge beats both baselines 0/4
(loses linear 4/4; 16_01 ridge catastrophic 0.280 vs persistence
0.0084) — negative kept. Motion transfer 0.8x skeleton: bone dev
3.6e-15, direction cosine ~1. Local edit LeftHand f20-35: outside +
other joints bit-identical. Long 10x loop: seam jump reported.
Tests 81 total OK (76+5). No general/pro/likeness claim.

## Race-2 — GT accuracy/predictor/3D/roundtrip/filtering (2026-12-17)
Protocol docs/RACE2_PROTOCOL.md sha256 1ffc0f4c…a6d533 pre-registered
before scoring, no tuning after. Code src/uai/race2/, results
examples/race2/results.json, doc docs/RACE2.md. Tests 85 total OK.
GT synthetic rendered skeletons: detection capsule 1/4, anime 1/4,
stick 0/4, controls 0/2; only walk_step detected, MPJPE/torso 0.734/
0.741, PCK@0.2 0.077 — flat figures outside MediaPipe domain, kept.
Anime preprocessing raw/upscale/contrast/sharpen all 1/4, no rescue.
Predictor CMU 4 clips: ridge_small 2 params mean MSE 0.00828 and
accel_damped 0.00865 beat linear 0.00899, wins 3/4 each — first to beat
linear; kalman_cv 0.289 and ridge_large 7098 params 0.0918 lose, kept.
3D: project3d.json reload equal, capsule OBJ 320v/320f finite, bone dev
4.9e-15. Roundtrip 2D edit 23/49 frames changed eval 8/8; 3D BVH
re-parse diff 0.0. Filtering synthetic GT: all fixed filters worse RMSE
than raw (lag), jitter down; real video 120/120, jitter 0.0497->0.0077
OneEuro, no GT so not accuracy. No general/pro/likeness claim.

## Race-3 — horizons/frozen filter/labelling prep/generative/camera/light/style/integrated (2026-12-17)
Protocol docs/RACE3_PROTOCOL.md sha256 ef203d0c…f80 pre-registered
before scoring, no tuning after. Code src/uai/race3/, results
examples/race3/results.json, doc docs/RACE3.md. Tests 93 total OK.
Horizons CMU 4 clips h1/2/4/8/15: ridge_small best mean h1-h4,
ridge_large best mean h8/h15 (0.623/2.409) but 16_01 catastrophic
kept; ridge_direct_h15 3.320; linear diverges h15 17.646,
persistence beats linear 4/4 at h15. Filter: 33-candidate grid
selected on synthetic seeds 11-13, winner kalman q=r=1e-4 frozen;
validation seed14 RMSE 0.00816 beats raw 0.00973 + race-2 fixed;
real video jitter 0.0497->0.0319 std preserved (no GT).
Photorealistic GT: BEDLAM/SURREAL/COCO checked, none small/clearly
licensed without registration/large download; owner-labelled
protocol prepared (template 8x13 null, validator/scorer,
docs/OWNER_LABELLING.md), labelling not performed, accuracy UNKNOWN.
Generative procedural (0 params): acceptance 0.96-1.00 vs uniform
control 0.355-1.00 — evaluator does not discriminate sparse actions
(reach/idle control 1.00), kept. Camera close_shy clips 28-33%
joint-frames; light glow/warm clip bright backgrounds. Style
histogram matching descriptor distance barely moves, saturation
away from target — negative kept, shuffled control identical.
Integrated 6 unseen instructions: all eval 8/8, reload equal,
local-edit bit-identical; novel verbs unknown->idle limitation.
No general/pro/likeness claim.

## Race-4 — more CMU/direct horizon, fps continuity, stricter acceptance,
## novel verbs, parallel keyframes, JEPA-style latent (2026-12-17)
Protocol docs/RACE4_PROTOCOL.md sha256 818fb71c…c08ba pre-registered
before download/scoring; code src/uai/race4/, results
examples/race4/results.json, doc docs/RACE4.md. Tests 100 total OK.
CMU now 10 clips (05/09/13/20/25/49 added; 14/15 excluded oversize
and deleted, no substitutes; short clips null at long horizons with
denominators). ridge_direct_h best mean h8/h15/h30, wins vs linear
8/8 at h30; ridge_large bimodal/catastrophic mean kept.
fps-normalised continuity (<=720 deg/s): authored 50/50 vs old 43/50,
7 disagreements all old false-failures at fps6/12; planted snap
flagged fps>=24, bound at low fps registered; sine velocity
fps-invariant vs analytic. Old evaluator unchanged.
Stricter generative acceptance: generated unchanged (0.96-1.00),
uniform control 0.00 every action (was up to 1.00) — discrimination
failure closed by signature criteria.
Novel verbs dance/jump/clap/spin learned from verified examples:
held-out classification 80/80, generation 7/7 motion checks, unseen
swim abstains 20/20; schema rejects novel actions (7/8) — limitation.
Parallel keyframes merged with logged joint ownership, 5/5 eval 8/8;
shared-joint conflicts collapse sequential signature (wave while bow
shoulder_r 150->10) — blending not claimed.
JEPA-style linear latent (514 params/horizon): within-clip wins vs
linear at long horizons only, loses mean to ridge_direct_h except
h15; cross-clip pooled similar; effective rank 1.04-2.58, no total
collapse; negative kept. No general/pro/likeness claim.

## Race-5C — identity descriptor vs decoys + painted hand gate (2026-12-17)
Protocol docs/RACE5_PROTOCOL_C.md sha256 3548a404…d5171f pre-registered
before scoring, no tuning after. Code src/uai/race5/identity_hand.py,
results examples/race5/identity_hand.json, doc docs/RACE5C.md.
Tests 11 new (130 total OK at run time).
Descriptor palette/edge/pose-proportions (0 learned params) vs
owner_reference: genuine 7 distances 0.077-0.405, decoys 9
(4 other-avatar + 5 anchor-breaking transforms) 0.268-0.578,
margin -0.137, AUROC 0.730 overall / 0.500 vs other-avatar (chance) /
0.914 vs anchor-breaking — descriptor_does_not_separate_on_this_set,
negative kept; whole-image palette measures scene/background.
Invariance flip/brightness/blur 0.039-0.082; pose detection failed on
flip + all 5 anchor transforms. Likeness UNKNOWN, owner eye gate.
Hand gate (stage-3 PHALANX/curl bounds on MediaPipe hand landmarks):
genuine pass_bounded 1/8 (frame_milestone), fail 1 (frame_idle
degenerate 3.4deg angle), not_established 6 (<2 hands; 5 hands total);
controls not_established; decoy option_3 also pass_bounded (anatomy,
not identity). Finger count not directly verified (21 points always
emitted). No general/pro/likeness claim.

## Race-5 (2026-12-17)
# Race-5 — schema/blending/latent/identity/hand/demo (2026-12-17)
Protocols pre-registered: RACE5_PROTOCOL.md, RACE5_PROTOCOL_B.md, RACE5_PROTOCOL_C.md. Tests 130 total OK. Demo examples/race5/demo.html (static local app; Space update not done by subagent, parent may publish).
- Schema 1.1 learned verbs 8/8, tamper 11/11, classification 80/80, swim abstain 20/20.
- Additive blending signature rescue real, primary bar FAILED epsilon 6/9; mean/max_abs not promoted post-hoc.
- Nonlinear latent 4122 params/horizon wins ridge only h15 within-clip, pooled loses all; negative kept.
- Identity descriptor margin -0.137 AUROC 0.730, other-avatar 0.500; likeness UNKNOWN.
- Painted hand gate 1/8 pass_bounded, 1 fail, 6 not_established; finger count not directly verified.
No general/pro/likeness claim.

## Race-6 — blend-by-construction/identity v2/hand GT/JEPA proper/demo (2026-12-17)
Protocol docs/RACE6_PROTOCOL.md sha256 56d434b6…600c pre-registered
before scoring, no tuning after. Code src/uai/race6/, results
examples/race6/{blend,identity_hand,jepa}.json, docs RACE6A/B/C.md,
demo examples/race6/demo.html (static, no external requests).
Tests 163 total OK.
A additive_budget plan-time scale (margin 0.01deg, no posthoc clamp):
eval 8/8 9/9 (race-5 clamped 6/9), exceedance 0 keyframe+sampled,
clamp events 0, range ratio 2.701 corr 0.509; unscaled control 4/9,
18 kf/113 sampled exceedances. Epsilon failure closed by construction.
B identity v2 masked features: margin -0.170, AUROC 0.524/0.321/0.686
— worse than race-5, negative kept, likeness UNKNOWN. Hand GT: valid
2/2, planted defects fail 6/6 each on its criterion (incl new chirality),
controls not_established; rendered synthetic hands MediaPipe 0/8.
C JEPA proper masked latent EMA+VICReg (6176 trainable, 3792 EMA
non-trainable, decoder 714 separate): within-clip decoded MSE
0.982/1.020/1.123/1.533 h1/4/8/15 vs ridge 0.007/0.273/1.278/2.449 —
wins long horizons, short-horizon failure stands; anti-collapse 10/10
within, pooled 4/5 (16_01 fails). Ablations: masking helps all h,
EMA helps pooled, var/cov buys rank not decoded MSE. Negative kept.
No general/pro/likeness claim.

## Race-7 — hybrid/identity metric/hand sample/demo/scorecard (2026-12-17)
Protocol docs/RACE7_PROTOCOL.md sha256 8641ec0c…e85 pre-registered
before scoring, no tuning after. Code src/uai/race7/, results
examples/race7/{hybrid,identity_metric,hand_research,scorecard}.json,
docs RACE7A.md/RACE7BC.md/UAI_SCORECARD.md/RACE7_PUBLISH.md,
demo examples/race7/demo.html (static, no external requests;
publishing is parent action, not done).
A hybrid within-clip mean MSE h1/h4/h8/h15: direct
0.0072/0.2729/1.2784/2.4485, blend 0.0116/0.2665/0.7581/1.4907,
residual 0.0078/0.2416/0.8746/1.4336, JEPA 0.9820/1.0199/1.1233/
1.5331. Short bar FAIL both arms (h1), long retention PASS both
within-clip, pooled neither bar, pooled latent not established
h<=8 (shuffled beats/matches residual). Params residual total
16,318, blend 10,778, imported 0. JEPA short failure not hidden:
hybrid inherits direct accuracy approx but does not beat it at h1.
B identity learned metric (7 params, LOO 16 pairs): AUROC 0.905
(other-avatar 0.786, anchor 1.000) vs race5 0.730, shuffled 95th
0.698 — helps on this set by fixed bar; margin -0.329, accuracy
0.750, likeness UNKNOWN.
C hand research: FreiHAND 8 example PNGs 712,821 B research-only
terms, gitignored not redistributed; detection 5/8, gate 5/5
pass_bounded per detected hand, chirality 4/5, accuracy UNKNOWN
no GT. Other candidates rejected licence/size/registration.
E scorecard UAI-001..015 final: PASS_BOUNDED 3 (004/010/012),
PARTIAL 9, FAIL 2 (005 identity, 013 long-duration),
NOT_ESTABLISHED 1 (015 integrated superiority never measured),
NOT_TESTED 0. General UAI NOT claimed.

## Race-8 — real 2D articulated animation (2026-12-17)
Owner verdict: demo still visual-novel, 1D not 2D. Protocol
docs/RACE8_PROTOCOL.md final sha256 1c6f11f7…d291c (pre-registered
17cd346d… + 3 disclosed amendments, failures kept). Code
src/uai/race8/, demo examples/race8/demo.html (self-contained canvas,
no crossfade/morph/image; silhouette + skeleton toggles, fps meter,
frame step, timing chart, contact-sheet/JSON export), results
examples/race8/{results,contact_sheet}.json + contact_sheet.png,
doc docs/RACE8.md. Tests 203 total OK.
Engine: FK skeleton + IK walk feet (treadmill ground), spring hair
7x4/skirt/cardigan hem, face channels, 6 acts idle/hears_name/
shy_wave/bow/walk/turn with anticipation/overshoot/arcs/weight
shift/labelled holds. Layered vector shapes on bones, anchors long
black hair/beige cardigan/plaid skirt.
Bars: 10/11 PASS (limits 0, foot residual ~0, hair lag 17f,
uniqueness 98.7% no identical frame, arcs, anticipation/overshoot,
blink/blush, IK, budget 0.067+0.098 ms/frame + 97 draw paths,
weight shift). Bar 4' silhouette distinctness FAIL kept: idle|walk
RMS 0.0262 vs 0.03. Phone fps UNKNOWN (demo meter, owner device).
Likeness UNKNOWN, owner eye gate; not pro, not general UAI.

## Race-9 — ART RESTORATION (2026-12-17)
Owner verdict race8 vector girl = trend shift, rejected as her.
Painted parts (image model, avatar+model-sheet reference, chroma
keyed) rigged on race8 FK/IK: back_hair/head/torso/skirt/leg/
upper_arm/forearm/hand_open/hand_fist, exactly 2 hands 1380/1380
frames, core holes 0.0 except turn squash 0.072, demo
examples/race9/demo.html drawImage-only, contact_sheet.png.
Tests 207 OK. Bounds: head one unit no blink, leg no knee, turn
squash, windswept back-hair unit. Likeness UNKNOWN owner eye.

## Race-10 — MESH DEFORMATION, PUPPET ABANDONED (2026-12-17)
Owner verdict race9 very bad animation, software changed: cutout
rotation puppet abandoned for Live2D-style triangulated mesh
(651 shared verts/1200 tris) + FFD parameters over painted
full-body neutral + wave variant + face sheet (developed glossy
style). Acts idle/hears_name(capacitor)/wave/bow, WebGL demo
examples/race10/demo.html, silhouette/skeleton/fps.
Bars: B1 area ratio 2.47 PASS seam 0, B2 bow core +0.0427 FAIL
kept, uniqueness .992, spring lag 8f, pose+mesh 0.478ms.
Likeness UNKNOWN owner eye; phone fps UNKNOWN.

## Race-11 — EYE TOOL, ACTUAL ANIMATION ONLY (2026-12-17)
Owner correction: race10 still 1D + jiggle; animation = animate
reality; UAI first as tool/eye-with-brain, learning later from
watching ACTUAL animations, never own tool output. Protocol
RACE11_PROTOCOL.md sha 7d1575d5. Analyzer src/uai/race11/ watches
5 activated-avatar loops 120f each (actual_animation, 0 own-demo):
optical flow, region arcs, spacing/holds, keys/breakdowns, beats,
root motion, secondary lag, blush series, MediaPipe pose 20/20
sampled all clips (accuracy UNKNOWN). Bars all PASS: warp beats
copy 5/5, shuffled 3.1-8.5x, synthetic flow error 0. S_t JSON per
clip + inspector demo examples/race11/demo.html. Bounds: colour
regions are proxies, keys unconfirmed by animator, beats not
intention labels, no learning yet. Tests race11 4 OK.

## Race-12 (2026-12-17)
Learned ONLY from actual avatar loops (600f, provenance audited, 0 own-demo).
Persistence beats JEPA/ridge cross-clip; JEPA-delta approaches it, wins
only within-clip h1. B2 FAIL kept, shuffled control PASS. Grammar/lag/
intention bounds in RACE12.md. Animate-reality state simulator invariants
pass. No general/pro/likeness claim.

## Race-13 — widen ACTUAL eye data + delta JEPA + animate-reality v2 (2026-12-17)
Protocol RACE13_PROTOCOL.md sha 34730b78 pre-registered. Data 5153f:
CMU 10 clips 3953f (terms research/commercial, no direct resale,
mocap.cs.cmu.edu NSF EIA-0196217), avatar 5x120 actual_animation,
NEW PD Feline Follies 1919 (Commons, 6.87MB<20MB cap, 600f segment,
gitignored); Gertie rejected cap/unverified segment, deleted.
Framing-invariant relative-pose+velocity delta JEPA (6512 trainable,
rank12, imported0) CMU LOCO beats persistence h8 .165<.170 and
h15 .455<.455 narrow B2 PASS (linear still best h1-h8); shuffled
control PASS; avatar+PD transfer B5 FAIL kept. Simulator v2
articulated 15 joints/contact/weight/occlusion/capacitor invariants
PASS, state diagnostic SVG only, not her picture. No general/pro/
likeness claim. Docs RACE13.md, results examples/race13/.

## Race-14 — semantic pose + world v3 + grammar evaluator (2026-12-17)
Protocol sha 64bd8c19. A: MediaPipe semantic 76d; avatar det100%
but 25-54% landmarks out-of-frame invented; new PD KrazyKat1916+
Felix1923 (18.9MB caps ok, gitignored) det 13.3/7.5%, Feline 6.3%
all excluded -> cross-family not run B3 FAIL kept (detection
failure). LOCO JEPA no persistence win. B: simulator v3 world/
objects/ground/camera, acts hears/wave/bow/walk/grasp, B7 PASS.
C: grammar evaluator actual-only, B8 PASS mean, wave/bow losses
kept. Tests race14 6 OK. Docs RACE14.md/RACE14A.md/RACE14BC.md.
No general/pro/likeness claim.

## Race-15 — visible JEPA/flow eye/grammar fix/sim v4 (2026-12-17)
Protocol sha 12e3caad. A visible-joint (nose/ears/shoulders only,
elbows/wrists dropped by >=95% rule) JEPA LOCO loses persistence
h8/h15 B3 FAIL, B4 FAIL, rank12. B PD flow/region coverage .98-.997,
warp beats copy + shuffled worse B7 PASS, region!=identity UNKNOWN.
C grammar local/window fix: wave fixed, bow still below shuffled
B9 FAIL, mean B8 PASS. D sim v4 870f invariants pass, painted
variant keys only (2 switches, no warp/rotation/crossfade),
integrated eye-brain-reality demo. Tests race15 5 OK.
No general/pro/likeness claim; owner eye + phone fps gates.

## Race-16 — REPLICATION GATE harness (2026-12-17)
Owner law: UAI as TinyTunes; owner video -> replicate -> owner actual
eyes pass -> then learning. Protocol sha c54ce98b. Harness gate.py
intake/eye/.uai (declared ref frame0 + flow + sparse residuals, audit
no other original frames)/NPC reconstruct refuses original/scorer/
verdict form/learn locked until all PASS. Placeholder idle only NOT
owner gate: MAE13.16 vs copy17.92 PSNR18.65 shuffled28.20, crude bound
kept. Owner gate NOT RUN awaiting owner video. Tests 3 OK.

## Race-17 — single-panel gate (2026-12-17)
Owner: 1 photo = 1 panel. Protocol sha 1ffa84f2. panel.py intake
photo/eye S_t regions+anchors+pose-proxy+composition+palette+lines/
.uai original NOT stored, declared quantized DCT detail/NPC refuse
original/audit clean/verdict identity/composition/colour/line/
detail/no_loss/learn locked until all PASS. Placeholder avatar frame
NOT owner gate: MAE2.7217 PSNR35.484 vs mean50.7291 shuffled65.7055.
DCT=measurement not understanding bound kept. Owner gate NOT RUN
awaiting owner photo+eyes. Tests 3 OK.

## Race18 self-thought correction (owner: fix them, same thought methods inside machine)
Thought organs in tool: eye measures once -> doubt ranks blocks by
stored residual energy x mismatch -> direction worst 10%/iter ->
mathematics residual coefficients -> verifier re-measures replica vs
stored measurements only; original never touched in loop, no external
intelligence. Owner photo: 9 iters, 90% blocks, verifier 0.907->0.083
stop <0.10; deep MAE 2.4554->0.1395, PSNR 36.183->55.898, exact
5.13%->73.53%, max diff 64->6. NPC v2 reconstruct match/refusal/audit
pass, tests race18 3 OK. Bound: only intake-measured detail used,
representation large (v2 1,364,665 B > uniform QDIV16 696,571 B);
codec-like, not semantic. Learning LOCKED owner-eye all-pass.
Docs RACE18.md, examples/race18/.

## Race19 video-panel gate (owner PASS panel, next video panels)
Owner PASS all single-panel fields (identity/composition/colour/
line/detail/no-loss) recorded examples/race18/verdict.json +
race19/owner_panel_verdict.json; learning unlocked PANEL ONLY.
Video=panels machine-only thought inside: intake panels, eye per
panel + displacement, .uai panel0+delta+residual bank+measurements,
thought doubt/direction/math/verifier panel+temporal, NPC refuse
original, no external intelligence. Placeholder avatar idle 120
panels 480x480 NOT owner gate: verifier 1.605->0.090 (7 iters),
MAE 5.7605->0.2924, PSNR 55.038, spacing corr 1.0, copy-first
16.7082 shuffled 18.8348, NPC/audit pass, v2 39.6MB large bound.
Codec-like measurement not semantic/acting. Video learning LOCKED
owner-eye identity/motion/timing/acting/secondary/world/no-loss.
Tests race19 3 OK. Docs RACE19.md, examples/race19/.

## Race20 all-5 loops + size optimisation (owner: why paused)
Race19 gate on all 5 actual avatar loops, machine thought inside,
no external intelligence. MAE after thought: idle 0.2924, making
0.2305, milestone 0.3539, waking 0.3187, working 0.2229; spacing
corr ~1.0 all; NPC/audit pass all. Compact v3 (drop verifier
targets, plane+LZMA, packed mask): lossless -17.6..-26.4% vs v2,
budget_drop1 -23.6..-35.5% at MAE 0.35-0.49; topk32 halves size
but MAE 2.06-3.96 REJECTED. Still large 17.8-39.5MB budget1;
redesign (keyframes+finer delta) next, size not solved. Owner
gate NOT RUN needs his video, verdicts UNJUDGED, panel learning
only, video LOCKED. Tests 17+18+19+20 11 OK. Docs RACE20.md.

## Race21 owner 100% PASS + first video learning (FAIL kept)
Owner "100% pass" 5 loops: PASS all fields recorded race21/
owner_verdicts.json + race20 verdict_*.json; video learning
UNLOCKED actual animation, codec bound kept. LOCO ridge grammar
from representation eye measurements only (no external, no
own-output training): loses persistence almost everywhere h1-15,
beats linear long horizon; spacing corr h8 -.10..80; secondary
hair/blush lag0 r.56-.78, skirt unclaimed. Generation idle 60
panels thought warp MAE 28.42 vs copy-seed 12.94 FAIL; oracle
true-centroid warp also loses copy — centroid motion is
expression/area, not translation. Tests 17-21 14 OK. RACE21.md.

## Race22 fix construction + attention (owner: fix that / attention algorithm)
Block-motion + keyframe-delta DCT space (30x30 macroblocks, 15 low
freqs x3=45ch), construction adds predicted delta coefficients
(expression/area change, no warp/centroids), machine-only, no
own-output training. Explicit single-head local spatial-temporal
Q/K/V attention (27 tokens/query, diagonal projections, learned Wv;
NOT transformer, doubt ranking is not attention), 226 learned
params. LOCO h1/4/8/15 near persistence, linear far worse, oracle
macro-delta ceiling far better long horizon (idle h15 11.94 vs
pers 16.40). Attention ablation honest negative: Wv beta ~-0.007,
attention equal/slightly worse 17/20 cells. Generation idle 60:
MAE 12.925 attn / 12.926 no-attn / copy 12.921 (race21 warp 28.42
fixed) but motion dies (spacing 0.005 vs 2.19) FAIL kept, no
generation claim. Tests race17-22 18 OK. Docs RACE22.md,
examples/race22/.

## Race23 eye traceability algorithm (owner: eye only traceability, single-frame mixed)
Organs separated: A codec/measurement race17-20 (rebuild pixels, NOT
understanding; owner 100% pass belongs there only) vs B eye
traceability race23 (what moved where when, confidence+provenance,
UNKNOWN first-class, no reconstruction/generation). TRACE: 12x12
token grid signature colour/fg/region-proxy fractions, min-cost
3x3 links cost=colour/60+0.45dist+region, conf=exp(-cost),
cost>1.2 UNKNOWN, chains=trace identities, panel sha256 provenance,
region centroid/area/displacement tracks, blush expression series,
secondary lag gated |r|>=0.3 else UNKNOWN, skirt UNKNOWN_PROXY
where centroid speed>3 (plaid bleed). Actual 5 loops x120:
confidence .82-.98, unknown links 0-1.9%. Falsifiers all pass:
shuffled cost 3.8-8.6x, reversed sign corr 1.0, splice spike
9.7-67.7x. Bars B1-B6 PASS. Bound: coarse 20px token cells,
region masks colour proxies, traceability != identity/acting/
generation; race21/22 learning FAIL kept. Docs RACE23.md,
examples/race23/ trace graphs+viz, tests race23 3 OK.

## Race24 TRACE limits removed (owner: again limitations)
Multi-scale 12/24/48 grid + context fusion, search radius 1/3/6,
rich signature (+texture std, edge, orientation, laplacian), adaptive
threshold clip(median+5*1.4826*MAD,.25,1.35), sub-cell fg-centroid
displacement, OCCLUDED/AMBIGUOUS/BIRTH/DEATH occlusion handling,
machine-only. Falsifiers: medium24+fine48 all bars PASS 5/5
(shuffled 2.03-7.42x, reversed .913-.995, splice 4.81-33.12x);
coarse12 reversed FAIL kept (waking .716, fixed by finer .913/.924).
Tradeoff honest: fine UNKNOWN+OCCLUDED 3.0-16.2%, runtime 9.4-13.8s
vs coarse 0.4-1.3s/clip, ratios shrink but pass. Mean displacement
milestone .33->1.76px coarse->fine (coarse hid sub-cell motion).
Docs RACE24.md, examples/race24/ viz+results, tests race24 4 OK.

## Race25 after-learning replication (owner: raw trace, need learned replica)
No raw trace overlay. Learned phase/oscillator per macroblock +
delta sign-flip (0.274) from TRACE actual loops; replica from
learned model + seed panel only, no external intelligence.
Seen-loop idle seed panel2, 60 panels: identified idle phase2,
phase replica MAE 11.936 vs copy 12.921, spacing corr .968,
spacing magnitude low (.659 vs 2.193, low-freq bound); oscillator
ablation 16.529 FAIL. Bound: memorized phase advance, not novel
acting. LOCO generalization FAIL all loops (25.0-59.1 vs copy
10.6-48.8, wrong loop identified). Docs RACE25.md,
examples/race25/ side-by-side mp4, tests race25 3 OK.

## Race26 learned pixels breaking fix (owner: animation breaking)
Diagnosis proven: race25 30x30 pooled macroblocks + 15/64 DCT freqs
+ PCA K80. Boundary-artifact ratio actual 1.076 vs race25 1.706.
Full-detail fix 60x60 no pooling, all 64 freqs (==pixel space),
phase PCA full-detail deviations, K sweep var-frac>=0.99 criterion
(480 amended after var@320=.9861 known, pre-K480-result). Same K80:
MAE 11.936->7.577, boundary 1.706->1.077=actual, breaking was the
limits. K480 main MAE 0.448 vs copy 12.921, spacing 2.241 vs actual
2.193, corr .9993. Bound: K480/600 heavily memorized seen-loop
subspace, not novel acting; K=full MAE0 memorization ceiling only;
LOCO FAIL stands. Docs RACE26.md, examples/race26/ video+results,
tests race26 3 OK.

## Race27 double network (owner: helper learns rebuild, helps main) — step0 finish
Checkpoint/resume no redo: exact K320 partial preserved (main
3.1055, helper 3.1033, shuffled 3.1022, 537 panels); resume 405s
cached panels/eig, helper train subsampled 60/537 declared pre-K480
result. Add-up exact: var-frac .9861/.9984, main MAE K320 3.1055
K480 0.4477 = race26, copy 12.9212, spacing corr .9956/.9993,
boundary16 ~actual, videos 60f/24fps verified, tests 26+27 5 OK.
Helper FAIL kept: resume K320 helper 3.1179 shuffled 3.1140, K480
helper 0.5025 shuffled 0.5004 vs main 0.4477; B2/B3 fail both K,
exact checkpoint B3 also fail. Block DC+gain helper cannot learn
phase-specific missing detail; shuffled perturbs equally. Main
learned replica stands seen-loop memorized bound, LOCO FAIL stands.
Owner verdict UNJUDGED. Docs RACE27.md, examples/race27/ videos.

## Race28 fix helper: phase-specific residual channels
Race27 DC+gain helper replaced. Diagnosis: residual orthogonal to
main (local features corr ~0.002), residual PC channels sign-flip
lag-1, future residual near-unpredictable (GP/main-velocity probes
worse than zero). Exact identity gen error = resid_future -
resid_seed. Helper NN per residual channel (phase Fourier +
channel features, learned AR skip), trained rebuild-error
transitions excl idle 3..62, rollout + horizon shrinkage gate
(v2 amendment after v1; v1 preserved). Ablation MAE K320 main
3.1054 helper 1.8228 shuffled 1.8208 recon 1.8204; K480 main
0.4463 helper 0.4020 shuffled 0.4029 recon 0.4024. B1/B2/B5/B6
pass both K; B3/B4 pass K480 fail K320 -> helper correction fixed
(helps main both K, race27 hurt), learned dynamics NOT
established per bars, gain mostly seed-residual removal, honest
decomposition kept. Videos 60f verified, tests 26+27+28 7 OK,
runtime 305s cached. Docs RACE28.md, examples/race28/.

## Race29 roadmap step1 TRACE->S_t contract + JEPA connect (owner agreed)
Protocol sha 81c7a63d. S_t_v1 {G,A,P,M,C,E,provenance,confidence,
unknown} 5x120 from race11 eye + race24 TRACE fine48, codec separate
zero pixel/dct/coeff keys, camera/pose/identity UNKNOWN honest.
B1-B4 PASS, shuffled ratios 3.10-6.31. JEPA B5 PASS narrow h15
decoded .471<persistence .490, rank 6.12; loses h1/h4/h8 kept.
Video actual|S_t 60f verified, tests race29 2 OK. Docs RACE29.md.

## Race30 roadmap step2 identity/anatomy
Protocol sha d583ffb3. Identity AUROC 1.0 genuine63 vs decoy29,
margin +.0036 thin, synthetic decoys labelled, likeness UNKNOWN.
Hand GT valid2/2 defects6/6. Painted hand detection .42-1.0/loop
imported MediaPipe accuracy UNKNOWN. Tests race30 2 OK. RACE30.md.

## Race31 roadmap step3 LOCO generalisation — FAIL kept
Protocol sha f53e5298. LOCO unseen, seed 0-2, gen 3..62, PC48 dynamics
main mean MAE 37.90 vs copy 22.13, template 29.89; attention 37.32,
JEPA 35.72 (both beat main, B4 pass), helper 48.03 fail, shuffled
50.41, unanchored 50.49. Spacing corr main -0.06. B1/B2/B3 FAIL,
step3 FAIL no rescue, step4 NOT RUN. Diagnosis: seed identity offset
rotated as motion; helper unanchoring removes identity unseen.
Next: seed-relative delta-state + identity channel separate.
Video idle LOCO verified, tests race31 2 OK, RACE31.md.

## Race32 step3 fix seed-relative delta dynamics — FAIL kept
Protocol sha b7563f59 pre-registered. Identity offset constant separate
channel (seed pixels, never projected; unit-tested invariance), motion
d=proj(P_t-P_seed) d_seed=0 velocity from seed context, inner-LOCO
horizon gains. Main mean MAE 24.04 vs copy 22.13, template 29.89,
race31 control 37.90 (B5 fix attribution PASS, B2 PASS); B1/B3 FAIL
spacing corr 0.08, step3 FAIL no rescue, step4 NOT RUN. 4/5 loops
within 0.05 of copy (identity preserved); milestone gain explosion
40.02 vs copy 30.59 kills B1, velocity-only 22.33 near copy, helper
31.99 harmful unseen, JEPA id-const 27.79. Video idle LOCO verified
60f/24fps, tests race32 2 OK, RACE32.md.

## Race33 confidence-gated velocity — FAIL kept
Protocol sha 9c8e9acc pre-registered. Owner give confidence: tau=0.3
inner-LOCO direction cos gate per bucket x element, MOVE gain[0,1] /
UNKNOWN hold 0, identity constant, velocity-only. Moved 13-15%,
UNKNOWN 85-87%, gain moved .73-.95 vs global .01-.06, spacing ratio
.006 vs global .0036 (1.7x movement), beats shuffled 22.57<22.66.
Mean MAE conf 22.57 vs copy 22.13, global-gain 22.22, ungated 25.65;
spacing corr -.029. B1-B4 FAIL, step3 FAIL no rescue. Diagnosis:
even ungated spacing ratio .027 — velocity channel carries almost
no per-frame spacing magnitude; confidence cannot create it. Next:
gate channel with real spacing (phase/full-detail residual).
Video idle LOCO 60f/24fps verified, tests race32+33 3 OK, RACE33.md.

## Race31-33 code audit (owner suspicion)
No scaling/alignment bug: DCT/DC/pooling exact, race33 idle fold
reproduced identical, caches fresh, spacing metric exact synthetic.
Paused = design chain: oracle channel spacing ratio .45-.65 ->
PC-K48 .12-.23 -> rollout eigen-decay ungated .027 -> gain/gate
shrinkage .006. RACE33 diagnosis sentence corrected (channel not
empty), minor shuffled-gate stats bug fixed, numbers/FAILs unchanged.
RACE31-33_AUDIT.md.

## Identity connection audit race31-33 (owner hypothesis)
Owner partly right: identity descriptor/TRACE/S_t/creative/physical
never connected in race31-33 (imports verified); race31 identity
offset (norm ~10387 vs seed velocity 1322) was accidental motor
destroying her, race32/33 disconnect exposed no drive connected.
Counterfactual LOCO: disconnected ratio .038 coef, identity-as-state
.724 but destroys, scaled identity-conditioned .066-.073 worse MAE,
wrong-id same, oracle seen-identity still frozen .044, template
phase drive .477 moves wrong. Disconnect contributed, not root
cause; missing drive + spacing channel. FAILs unchanged.
IDENTITY-CONNECTION-AUDIT.md, examples/race33/identity_connection_audit.json.

## Race34 connected drive (owner fix)
Identity anchor/evaluator constant + TRACE phase + S_t + capacitor +
physical secondary, full delta channel, LOCO, protocol 42bd44f1.
FAIL kept: full MAE 26.80 vs copy 22.13, spacing ratio 0.242 (race33
0.006, ~40x less frozen; idle corr 0.837), corr 0.112, identity dist
0.030 bounded PASS (evaluator never triggered). S_t/capacitor help
MAE/corr but shrink ratio; retrieval wrong acting (cos 0.01-0.23),
milestone worst. Connection necessary not sufficient. RACE34.md,
video actual|full|no_trace idle. Step3 FAIL, step4 not run.

## Race34 deep read (owner: right video broken pixels, new video appearing)
Owner correct. Right=no_trace, middle=full. Seed pose frozen (hand wrist
y~0.41 all 60 panels vs actual lowering 0.405->0.525+); ghost delta of
other loops superimposed in 16px macroblocks (boundary16 1.57/1.55 vs
actual 1.08; MAE vs actual 18.3/16.6, 46%/34% pixels diff>10).
Identity evaluator missed because descriptor_v2 global histograms/moments,
pose_proportions=null (no landmarks passed), threshold 0.20 vs seed while
broken panels score 0.020-0.047 max, and vs avatar ref broken gen scores
BETTER (0.131) than actual idle (0.137). No anatomy/hand/boundary check
in race34 loop at all. Detail docs/RACE34_DEEP_READ.md,
examples/race34/deep_read.json + deep_read_contact.png.

## Race35 identity narrative fix (owner: easy fix codes narratives)
Identity gate rewritten: local cells + boundary + pose/hand anatomy,
missing detection = finding, ghosting rejected with named reasons,
descriptor_v2/0.20 retired as gate (rejects 0% ghost). Calibration
idle genuine vs race34 broken: boundary16/8 separate (thr 1.140),
local/mae/changed/frozen_change do not, excluded. V1 held test
B1/B2/B3 FAIL (milestone natural boundary, pixel ghost no boundary,
waking hand floor), B4 PASS ghost seq 4/4 rejected pose collapse.
V2 regression (burned): pose<0.5 OR boundary excess>0.021 OR panel
majority; genuine 4/4+idle accept, ghost 4/4 + race34 both reject,
warp accept. Warp construction (own pixels moved, no additive):
boundary 0.992 vs additive 1.622 vs actual 1.079, but MAE 25.20 vs
copy 12.92 wrong acting. Step3 FAIL stands. RACE35.md, video
actual|warp|additive idle.

## Race36 identity/anatomy removed (owner ruling)
Identity+anatomy gates removed from construction loop entirely
(not imported/called; grep audit B5 PASS), warp no-ghost kept,
identity/anatomy/likeness not evaluated (UNKNOWN, owner eyes).
LOCO 5 folds: main retrieved warp MAE 29.65 vs copy 22.13,
spacing ratio 2.33 (over-moving, was frozen), corr 0.03,
boundary 1.022 vs actual 1.061 (no ghost breaking). B1/B2/B3
FAIL, B4/B5 PASS. Removal exposed wrong acting without gate
interference; drive/acting unseen remains root failure.
Step3 FAIL stands. RACE36.md, video actual|warp|copy idle.

## Restored main (2026-12-17 owner ruling)
Pre-identity race26+race28 K480 path restored as main; identity/anatomy races29-36 history only, not main. Verified moving: spacing ratio 0.957, corr 0.9997, decoded MAE 1.37 (pre-compression 0.402). See docs/RESTORED_MAIN.md, examples/restored_main/.

## Race37 step1+2 observers only (owner: added too)
Step1 TRACE->S_t+JEPA and step2 identity/anatomy added around
restored main as observers/evaluators only, no shrink/freeze/gate/
feedback. B1-B6 PASS: main pixel-identical pre-encode maxdiff 0,
spacing ratio 0.9573 unchanged corr 0.9997 (post-encode 0.9599),
S_t on main conf 0.932 unknown 0.048 shuffled 4.78, JEPA h15
0.471<0.490 losses kept, identity dist main 0.139=actual,
boundary16 1.086 vs 1.085, pose 1.00 hand 0.83, verdict accept
report-only never applied. Video actual|main|observers 60f/24fps.
Seen-loop bound, unseen FAIL stands, likeness UNKNOWN. RACE37.md.

## Race38 beautiful way + step6/7 observers (owner ruling)
Identity/anatomy NOT separate, inside step1+2 observers; step6
memory/CORA + step7 long/efficiency kept and added as observers on
restored main. Roadmap amended. B1-B7 PASS: main pixel-identical
maxdiff 0, spacing 0.9573 corr 0.9997 unchanged; CORA association
verified-corrections only, held-out recall ok, shuffled empty,
contradictions surfaced, anchor survives; long log 60 main + 600
actual panels, generated long NOT_ESTABLISHED >60; S_T ~10x,
S_C 0.75, R_Q spacing 0.9573/MAE 1.37, phone fps UNKNOWN.
Video actual|main|step6+7 dashboard 60f/24fps. RACE38.md.

## Race39 remaining roadmap (owner: use internet anything)
Step3 spacing-budget warp LOCO scaled MAE 24.08 vs copy 22.13,
ratio 0.945 PASS (was 2.33), corr 0.02 FAIL; step3 FAIL stands.
Step4 sim envelope 23.46/0.77, step5 plan+blind UNJUDGED,
step8 Q integrated -22.004 > max individual -22.169 narrow PASS,
no rescue. Licensed research: clean core CMU+100STYLE CCBY4+
ACCAD CCBY3+AIST++ annot CCBY4+MediaPipe Apache2 own capture;
NC acting sets quarantined, Mixamo training banned, no downloads.
Video actual|scaled|copy 60f verified. RACE39.md.

## Full-stack UAI v1 (owner: complete AI first as full stack)
Integrated app src/uai/fullstack/ (core/cli/server): executive/creative
capacitor+abstain -> eye TRACE->S_t -> JEPA -> construction declared
restored main seen-loop -> step1+2 identity/anatomy observer report-only
(hash unchanged) -> evaluator findings -> step6 CORA observer -> step7
efficiency observer -> UI/API/CLI/video. Protocol FULLSTACK_PROTOCOL
sha 151df313 pre-registered, B1-B9 PASS idle: MAE 1.3685 ratio 0.9573
corr 0.9997 boundary excess -0.0041, video 60f/24fps, API/UI/CLI live
verified, tests fullstack+37+38 8 OK. Bounds kept: unseen FAIL
races31-39, likeness UNKNOWN, long NOT_ESTABLISHED>60, phone UNKNOWN,
general UAI not claimed. FULLSTACK.md, examples/fullstack/.

## Race40 AIGRIM analytic-attention motion-token LOCO
Owner approved local Aigrim run: npm test ALL PASS, all 5 examples
exit0, analytic transformer loss 2.3063->0.00957. Original repo
unmodified/clean. Pre-registered motion-token LOCO (protocol sha
dcccad63): AIGRIM MAE 24.76 vs copy 22.13 vs shuffled 26.93 vs
oracle-token ceiling 24.19; spacing ratio 0.0 corr -0.014.
B1/B2/B3 FAIL, B4 PASS; step3 FAIL stands. Diagnosis: analytic
attention trains (loss 4.17->0.30 vs shuffled 1.41) but greedy
generation collapses to 1-2 unique tokens/fold (waking 7), frozen
warped pose; oracle token ceiling itself loses to copy, so
PCA8/kmeans64 flow-token channel too lossy. AIGRIM = training
engine candidate, not acting knowledge. Video idle actual|aigrim|
copy 60f/24fps. RACE40.md.

## Race41 true 2D attention + dimension ID 1-5D
Owner: 1D limitation was the problem; law 1D-5D enough, model must
identify dimensions. No squeeze: 675 (x,y,t) tokens/sample, full
Q/K/V gradchecked, continuous delta head. LOCO MAE 25.69 vs copy
22.13 vs shuffled 25.78 vs oracle-delta 19.24; ratio 0.165 (race40
0.0), corr -0.092; B1/B2/B3 FAIL B4 PASS, step3 FAIL stands. Channel
now carries acting (oracle beats copy, ratio 0.95 corr 0.77; race40
oracle lost) — model undertrained (loss 0.30->0.28, compute cap).
Dimension ID: synthetic 1-5 recovered 5/5; real motion 5D in 4/5
folds, probe weak bound kept. Tests 4 OK, video 60f verified.
RACE41.md, examples/race41/.

## Race41 audit (owner: main issue or glitches/bugs?)
Main issue target+undertraining, not attention bug: gradcheck 4/4,
no leakage, scaling sane, oracle warp OK. Next-delta target mostly
noise: persistence MSE 1.9x zero, lag1 corr -0.39..0.05, in-sample
ridge R2 ~2%, model predStd 0.07 vs target 0.55 = MSE-rational
shrink; rollout step decays 0.188->0.036 vs actual 0.356->0.942
(fixed-point freeze). Undertrained compounding: 120 Adam steps,
loss only ~5% below zero baseline. Proven bug FIXED: dimension
probe defaulted to 5 when 5D R2 negative — waking/working "5D"
was fallback; corrected 5D 2/5, UNKNOWN 2/5, 1D 1/5; "4/5 folds
5D" withdrawn. Probe pooled/leaky-split bounds + missing
generating code recorded. RACE41_AUDIT.md. Step3 FAIL unchanged.

## Race42 resolve audit issues (owner: let resolve them)
All fixes implemented: cumulative K4 target, anti-shrink spacing
loss, foreground weighting, rollout-aware phase B, d24+LayerNorm
+head unshrunk+bias weakened, dimension probe per-cell
loop-blocked equal-budget. Protocol sha cc20d859 incl pre-scoring
torch compute amendment (numpy killed, zero folds scored).
Result FAIL kept: main MAE 26.54 vs copy 22.13 vs shuffled 26.34
vs oracle 19.24; ratio 0.203 (race41 0.165, B6 PASS), corr -0.113;
B1-B4 FAIL, B5 dimension synthetic 5/5 PASS, step3 FAIL stands.
Real dimension R2 best 0.0052 (D1 by rule, weak/not meaningful).
Tests race42 4 OK, video 60f verified. RACE42.md.

## Aigrim v0.4.0 fresh run (owner approved locally)
npm test ALL PASS; self-contained examples exit 0 (analytic
2.3063->0.00957, slm PPL 22.22->2.89). gpt2-retrain +
weightspace examples FAIL from clone: hardcoded missing
~/workspace/slm weights — 2414x/dial claims not reproducible
from repo (model is d=2 TinyTransformer, random baseline,
overlapping tiny word set). trainAdam proven narrow:
gradcheck max err 6.5e-10, but single-sequence, overfits
held-out 2.41->10.18, already integrated race41/42 form.
WeightSpace = standard linear soup/task-vector, 2D-only
(1D bias crashes, shape mismatch silent NaN), prune
over-prunes, quantize returns dense floats (no compression),
limits/safeApply hard-coded constants, no data/tests.
NOT integrated (post-hoc alpha on burned LOCO = tuning after
scoring). AIGRIM_V040_AUDIT.md. Step3 FAIL stands.

## Race43 Aigrim-UAI fork + LOCO (2026-12-17)
Fork workspace/aigrim-uai-fork 0.1.0-uai, upstream ef2e2bd
pristine/unchanged. JS continuous x/y/t transformer tests ALL
PASS (gradcheck 4.81e-10, determinism/resume, pos ablation,
t-causal mask) + upstream npm test PASS. LOCO twin FAIL kept:
main MAE 27.11 vs copy 22.13 vs shuffled 24.96 vs oracle 19.24,
ratio 0.184 corr -0.111; B1-B4/B6 FAIL, B5 PASS. Kill criterion:
shuffled beats main again; data/target bottleneck. RACE43.md.

## Race44 forever-2D law, with vs without fork (2026-12-17)
Owner law: every video 2D, eye logic 2D screen straight.
Strict 2D representation (225 cells x 9ch, no t axis).
with_fork MAE 25.93 ratio .117 corr -.099; without_fork
26.56/.166/.029; shuffled_screen 28.62; oracle 19.24;
copy 22.13. B1-B3/B6 FAIL, B4/B5 PASS (fork helps, 2D layout
used; first shuffled control not beating main). Step3 FAIL
stands. Freeze-bias audit: no literal stay-still law; MSE
zero-motion optimum (~2.5x vs persistence) + race33 UNKNOWN
hold 0 (85-87% held) are the freeze; anti-shrink/spacing
bars/race39 budget are forcing-move counter-rules. RACE44.md.

## Race45 WTA K=6 + intention + augmentation (2026-12-18)
Internet MSE-freeze fix, protocol pre-registered 2aee6800.
wta best_of_k MAE 24.46 ratio .126 corr -.027 (beats race44
control 25.93, B4 PASS) but loses copy 22.13; top_head
27.47 selector fails; intention 24.80 < shuffled 24.94
narrow B5 PASS; aug best 24.88 B6 FAIL (top_head 26.43 best);
shuffled_screen 26.44 B7 PASS; dead heads 0.2/6. B1-B3/B6
FAIL, step3 FAIL stands, KILL criterion triggered: modes
not in 4-loop data, acting data Q1-Q4 unlock, stop
architecture tweaks. RACE45.md.

## Race46 snapshot-trace TinyTunes methods (2026-12-18)
Owner idea: frames as snapshots, many shots trace, introduce
TinyTunes methods. Dense 8-snapshot windows, per-panel raw
displacement (no K4 chunk/smoothing/interpolation), ministries
(holding/hitting/peakiness/bed), story broadcast, reconstruction
gate, missing=UNKNOWN mask; arms trace/raw/shuffled-time,
protocol 2f0ae099 pre-registered, LOCO. ALL bars B1-B7 FAIL,
step3 FAIL stands, kill triggered: trace MAE 26.84 ratio .252
corr +.216 gate .361; raw 26.09/.366/-.178; shuffled-time
26.29/.389/-.103; copy 22.13, race44 25.93, race45 WTA 24.46.
Timing/spacing rhythm improves (corr positive, shuffling
destroys it) but MAE worse, ministries hurt vs raw, direction
still hallucinated from 4 loops. Acting data Q1-Q4 remains
unlock. RACE46.md.

## Race47 rig + phase observability (2026-12-18)
Domain sequence step 1 after race46. Protocol e94c9bef
pre-registered. K=12 unsupervised screen parts (anatomy
UNKNOWN), similarity per part, phase from spacing, LOCO.
Rig PASS: flow resid 3.0277 vs global 4.7715/shuffled 4.3398,
warp MAE 20.1572 vs copy 23.2084/oracle 18.6444 (all anchors),
joint violations 0. Phase FAIL B6: phase-bin RMSE 0.8299 =
shuffled 0.8297 (beats persistence 1.1393 by shrinkage only).
Observability PASS false, step3 FAIL unchanged, oracle-state
reconstruction declared. Kill: redefine/drop phase before
DMP; rig state earns DMP test. RACE47.md.

## Race48 DMP goal test in rig space (2026-12-18)
Domain step 2. Protocol 58228e4b pre-registered. Race47
phase DROPPED (B6 FAIL); only DMP canonical progress
s=exp(-3u) declared goal clock. Exam A goal keyframe given.
Warp MAE: dmp_goal 22.8077 < copy 23.2084 < shuffled_goal
24.3077 (B1/B2 PASS, goal direction real), but no_forcing
22.3642 and linear_goal 22.1973 beat DMP (B3/B4 FAIL,
forcing decoration), spacing ratio 0.2791 corr 0.0091
(B5 FAIL, spring settles then still), violations 0 (B6
PASS). Exam A PASS false; kill B1/B2 not triggered, linear
goal honest mechanism; step3 free unseen FAIL unchanged,
likeness UNKNOWN. Video 60f verified. RACE48.md.

## Race49 biomechanics+Laban+spacing grammar goal rig (2026-12-18)
Domain step 3. Protocol 76c9c5cf pre-registered. Exam A goal
keyframe given; base linear_goal, only progress u(t) differs;
spacing-grammar curve retrieved whole by Laban intention 1-NN
(seed+goal features only), biomechanics observer only.
Warp MAE grammar 22.1237 < linear 22.1973 < mean_grammar
22.2174 < shuffled_grammar 22.2260 < copy 23.2084 (B1-B4
PASS, retrieval>averaging>wrong intention, margin ~0.3%),
but spacing ratio 0.0807 all progress arms (B5 FAIL) and
spacing corr 0.0457 < linear 0.1425 (B6 FAIL); violations 0,
goal error 0 (B7 PASS). Exam A PASS false, kill not triggered.
Biomech observer finding: actual COM path 37.8246 vs straight
goal path 4.2308, jerk 0.8628 vs 0.0183 — acting is excursion-
and-return, progress timing alone cannot create movement
amount; B5 unreachable by timing, kept FAIL not redefined.
Step3 free unseen FAIL unchanged, likeness UNKNOWN. Video
60f verified. Next: motion-graph Exam B / whole-path retrieval;
acting data Q1-Q4 unanswered. RACE49.md.

## Race50 motion graph whole-path Laban Exam B (2026-12-18)
Domain step 4. Protocol e78b5c43 pre-registered. Exam B:
seed + 10-number Laban intention descriptor only (held-path
director proxy declared), no goal/held future in generation;
motion graph composes 4 real rig excursion chunks, replay
forbidden, warp seed pixels. ALL bars B1-B7 PASS, Exam B
mechanism PASS, kill not triggered: spacing ratio graph
0.6754 (race49 0.0807), COM path ratio 0.7864, intention
dist 1.0233 < shuffled 1.9851 < mean_path 2.0100 (whole_nn
0.9356 better adherence but replay novelty 0), seam ratio
0.8836, distinct segs 3.35, violations 0, return 0.7722.
Bounds kept: warp MAE diagnostic 25.0271 loses copy 23.2084
(not a bar; amount/quality restored, held direction not
predicted), spacing corr -0.027, milestone fold weak
(ratio 0.3499, intention 1.872 — library sparsity), owner
Exam B verdict UNJUDGED, likeness UNKNOWN, step3 free
unseen FAIL unchanged. Video 60f verified. Next: owner-
chosen Exam B moment / MPC-grammar over graph primitives;
acting data Q1-Q4 unanswered. RACE50.md.

## Race51 fear-body + camera clock + anti-freeze loss (2026-12-19)
Owner hypothesis round: fear mechanism exists but body-part
response mapping wrong/missing; no acting-time mechanism
(camera clock hold/snap/spacing); golden ratio falsified in
5 loops (median spacing ratio 1.118, phi best 0/5, shuffling
closer to phi; GOLDEN_RATIO.md). Neuron audit: attachment
correct races44-46, absent races47-50 (classical), fullstack
disconnected/report-only (NEURON_ATTACHMENT_AUDIT_RACE44-50_
FULLSTACK.md). UAI vs living being listing:
UAI_VS_LIVING_BEING.md. Race51 protocol 70b5549e
pre-registered; fear vector -> per-part FiLM + camera-clock
gate + direction/magnitude anti-freeze loss, GRU attached to
warp, LOCO, pure shuffled control, 5 loops only. FAIL kept:
MAE main 29.05, MSE control 24.00, shuffled 29.61, copy
23.21, oracle 20.17; spacing ratio main 0.56 vs MSE 0.13
(loss unfreezes her; MSE wins MAE by near-freezing, rewarded-
laziness diagnosis confirmed); direction cosine main 0.021
vs shuffled 0.008, near chance — moves bravely, mostly wrong
direction. Bars B3/B4/B6/B8 PASS, B1/B2/B5/B7 FAIL, kill not
triggered. Step3 free unseen FAIL unchanged, likeness
UNKNOWN, owner eye verdict UNJUDGED. RACE51.md.

## Organ-feedback loop redo (2026-12-19)
Owner correction: feedback source is v1 full-stack organs, not
invented proxy judge (owner label prior loop: third panel melted).
Protocol ORGAN_FEEDBACK_PROTOCOL.md b2131e17 pre-registered, team
verifier + reviewer. Causal organ feedback (executive cap, TRACE/S_t
spacing, evaluator training-reference subset, JEPA LOCO trust, CORA
verified melt rule damping; identity boundary scoring-only,
efficiency cap-only) -> damped correction cap2. FAIL kept pass=false:
organ warp 25.335 vs initial 24.490 vs copy 23.208, spacing
0.126->0.192 no melt/overshoot, corr 0.150, cos 0.0025 <
shuffled-section p95 0.00262 and amount-matched 0.0026 (kill:
per-section organ sense not established, equals generic gain).
B5/B6/B7/B8 PASS, B0-B4 FAIL. JEPA trust inert 1.0 all folds.
Runtime 177.3s. Step3 unseen FAIL, likeness UNKNOWN, owner eye
UNJUDGED. ORGAN_FEEDBACK.md.

## Update 2026-12-19: race51 onward + newborn core synced

Please help them. After race50, owner hypothesis round + team mechanism:
- race51 fear-body + camera clock + anti-freeze direction loss: FAIL kept; spacing 0.56 vs MSE 0.13 (rewarded-laziness confirmed), direction near chance, MAE 29.05 vs copy 23.21.
- Audits: neuron attachment correct races44-46, absent 47-50, fullstack disconnected; golden ratio falsified (median spacing 1.118, phi best 0/5); UAI vs living being listing (replicate vs perform inversion).
- race52 Aigrim consolidation-by-weight-space learning category: FAIL kept, taskvec best learned arm beats shuffled, freeze still wins.
- Owner models as organs: MAF mechanism/artifact, LHE curiosity/ledger, CFHM contagion/fragility (fear-to-body timing AUROC real in race53, edges decoration); race53 organs integration FAIL kept, kill triggered.
- Pre-unseen learning layer, feedback loop (owner: third panel melted), organ-feedback and organ-vector fixes: all FAIL kept; amount moves, direction does not; saturation fixed in organ-vector.
- Redesign one core (compose real excursion chunks under intention) + one-concept audit: missing concept is PURPOSE — what a movement is for; word never became target body state (dance/jump/hello/bow: nothing happened, owner eye).
- Newborn hybrid design from zero + Rattle contracts design (requires/ensures; toolchain not adopted: 32 GiB bootstrap vs VM 6 GiB, research preview holes).
- Newborn core built from zero (`src/uai/newborn/`): first lesson reach-the-mark PASS bounded/provisional — true goal 0.85 correct, shuffled-goal 0.00, median err 5.09px; claim ceiling goal-conditioned retrieval+warp endpoint sign control only, not purpose understood/agency/acting; owner blind goal-ID + eye verdict UNJUDGED, likeness UNKNOWN, step3 unseen FAIL stands, Q1-Q4 unanswered, no licence chosen.
Excluded from this sync: sealed blind key, one-core runner (contains anonymisation seed) and its metrics, videos/png/checkpoints/caches/pycache.
Next help: owner blind goal-ID for newborn lesson, purpose packet confirmation in plain English, acting data under Q1-Q4, Exam B owner-chosen moment. Do not add organs before purpose passes.

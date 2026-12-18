# UAI scorecard — UAI-001..015 (race-7 Part E, final)

Protocol `docs/RACE7_PROTOCOL.md` sha256 `8641ec0c20a4ca5588241ed987e45a217a0e10b23dc18823364583b99e3b6e85`.
Bars as written in spec v0.1 section 10 (`~/workspace/your_files/uai-spec-v0.1.md`).
Race-7 A/B/C inserted and verdicts re-checked; none upgraded (see UAI-001/004/005 bounds). No verdict is
upgraded beyond its evidence. **General UAI is NOT claimed** — not every bar passes.

Verdict counts (final, unchanged): PASS_BOUNDED 3, PARTIAL 9, FAIL 2, NOT_ESTABLISHED 1, NOT_TESTED 0 (total 15).

| ID | Tests | Verdict |
|---|---|---|
| UAI-001 | Visual/object recognition | PARTIAL |
| UAI-002 | Motion extraction & reconstruction | PARTIAL |
| UAI-003 | Temporal understanding | PARTIAL |
| UAI-004 | Future pose/motion prediction | PASS_BOUNDED |
| UAI-005 | Character identity preservation | FAIL |
| UAI-006 | Physical motion & interaction | PARTIAL |
| UAI-007 | Stylised animation rules | PARTIAL |
| UAI-008 | Text-to-animation instruction following | PARTIAL |
| UAI-009 | Motion transfer between characters | PARTIAL |
| UAI-010 | Local animation editing | PASS_BOUNDED |
| UAI-011 | Editable project construction/export | PARTIAL |
| UAI-012 | Error detection & correction | PASS_BOUNDED |
| UAI-013 | Long-duration consistency | FAIL |
| UAI-014 | Adaptive computation efficiency | PARTIAL |
| UAI-015 | Integrated system | NOT_ESTABLISHED |

## UAI-001 — Visual/object recognition — PARTIAL

- Bar (as written): scene graph matches ground truth on fixed set; negative controls rejected
- Best evidence file(s): `docs/PERCEPTION.md`, `docs/CONTINUATION.md`, `docs/RACE2.md`, `examples/perception/results.json`, `examples/race2/results.json`
- Best evidence result: Imported MediaPipe pose detected 8/8 owner character images, controls 0/2; upper-body anatomy gate pass_bounded 5/8 (full-body 0/8 stands); hands 5 total/8 images, faces 2/8. Synthetic GT: detection capsule 1/4, anime 1/4, stick 0/4, MPJPE/torso 0.734/0.741 on the one detected pose.
- Bound: No scene-graph/object-recognition test; owner-image landmark accuracy UNKNOWN (no labelled GT, template unlabelled); flat synthetic figures largely undetected/wrong-limb. Race-7C: FreiHAND examples detection 5/8, no GT, accuracy UNKNOWN; UAI-001 PARTIAL stands.

## UAI-002 — Motion extraction & reconstruction — PARTIAL

- Bar (as written): reconstructed motion within stated joint/trajectory error vs source
- Best evidence file(s): `docs/REAL_MOTION.md`, `docs/RACE2.md`, `examples/real_motion/results.json`, `examples/race2/results.json`
- Best evidence result: CMU 35_01 BVH parsed+FK: 359 frames, 31 joints, bone-length max deviation 4.4e-15; sparse-keyframe reconstruction MSE 0.0526 vs hold 0.7339; 3D project reload equal, BVH re-parse max diff 0.0.
- Bound: Extraction proven only from solved mocap BVH, not from image/video perception (accuracy UNKNOWN); reconstruction error stated for one clip/representation, no pre-set error threshold met across sources.

## UAI-003 — Temporal understanding — PARTIAL

- Bar (as written): action order/duration/anticipation correctly reported and editable
- Best evidence file(s): `docs/STAGE3.md`, `docs/RACE3.md`, `docs/RACE4.md`, `examples/race3/results.json`
- Best evidence result: Temporal timing chart (anticipation/action/hold/settle), compound then/while sequencing, fps-normalised continuity 50/50 authored cases; race-3 integrated 6 instructions eval 8/8 with editable export.
- Bound: Construction/editing mechanics only: no ground-truth test that reported order/duration/anticipation match a source performance; video wrist continuity poor (mean jump 0.142, max 0.389 normalised, no GT).

## UAI-004 — Future pose/motion prediction — PASS_BOUNDED

- Bar (as written): prediction error beats persistence baseline at stated horizon
- Best evidence file(s): `docs/RACE4.md`, `docs/RACE6C.md`, `examples/race4/results.json`, `examples/race6/jepa.json`
- Best evidence result: 10 CMU clips, chronological 60/40, 30fps: ridge_direct_h mean MSE h1/h4/h8/h15 = 0.0072/0.2729/1.2784/2.4485 vs persistence 0.0586/0.7842/2.1044/3.3032. JEPA proper wins mean at h8/h15 (1.1233/1.5331) but loses h1 by ~100x (0.9820).
- Bound: Within-clip hips-relative file units, action identity unverified; pooled cross-clip direct ridge is per-test-clip fit (labelled asymmetry); absolute long-horizon MSE large; JEPA short-horizon failure stands. Race-7A hybrid short bar FAIL both arms (h1 blend 0.0116/residual 0.0078 vs direct 0.0072), long PASS within-clip, pooled neither; PASS_BOUNDED stands via direct ridge.

## UAI-005 — Character identity preservation — FAIL

- Bar (as written): markers/identity retained across poses/expressions/camera/lighting; owner recognizability
- Best evidence file(s): `docs/RACE5C.md`, `docs/RACE6B.md`, `examples/race5/identity_hand.json`, `examples/race6/identity_hand.json`
- Best evidence result: Identity descriptor v1: margin -0.137, AUROC 0.730 overall / 0.500 vs other-avatar / 0.914 vs anchor-breaking. Masked v2 worse: margin -0.170, AUROC 0.524/0.321/0.686. Painted hand gate 1/8 pass_bounded, 1 fail, 6 not_established.
- Bound: Descriptor does not separate genuine from other-avatar decoys on this 7-vs-9 set; likeness UNKNOWN, owner-eye recognizability gate not passed/run as this bar. Race-7B learned metric LOO AUROC 0.905 helps on this set (bar met) but margin -0.329, accuracy 0.750, likeness UNKNOWN; FAIL stands.

## UAI-006 — Physical motion & interaction — PARTIAL

- Bar (as written): contact/balance/collision plausible under named physical rules, 0 interpenetration
- Best evidence file(s): `docs/STAGE3.md`, `docs/STAGES5-8.md`, `docs/RACE6A.md`, `examples/stages5_8/results.json`, `examples/race6/blend.json`
- Best evidence result: Toy physics: projectile gravity/bounce/friction, verlet hair chain max segment error 1.37e-4, volume-preserving squash, balance check; planted unbalanced-physics fault detected; blend budget 9/9 eval 8/8 with 0 joint-limit exceedances.
- Bound: No contact/collision/interpenetration measurement (0-interpenetration never tested); toy/stylised physics only, not a simulation engine; no cloth/hair settle or torso-interpenetration test on rendered character.

## UAI-007 — Stylised animation rules — PARTIAL

- Bar (as written): artistic rules obeyed where chosen; realism not imposed
- Best evidence file(s): `docs/STAGE3.md`, `docs/RACE3.md`, `docs/RACE4.md`, `examples/race3/results.json`
- Best evidence result: Stylised gravity explicitly flagged mode=stylised; camera/light presets measured (close_shy clips 28-33% joint-frames; glow/warm clip bright backgrounds); stricter generative acceptance: generated 0.96-1.00, uniform control 0.00 every action.
- Bound: Preset/descriptor mechanics on synthetic scenes; style histogram matching barely moves descriptor distance and moves saturation away from target (negative kept); artistic quality/owner-eye style bar not passed.

## UAI-008 — Text-to-animation instruction following — PARTIAL

- Bar (as written): blind owner naming >= stated bar; preserve/modify/avoid obeyed
- Best evidence file(s): `docs/RACE3.md`, `docs/RACE4.md`, `docs/RACE5.md`, `examples/race4/results.json`, `examples/race5/schema_blend.json`
- Best evidence result: Keyword/compound planner: race-3 integrated 6 unseen instructions eval 8/8; learned novel verbs held-out classification 80/80, generation 7/7 motion checks, unseen swim abstains 20/20; schema 1.1 learned verbs 8/8, tamper 11/11.
- Bound: Blind owner naming test NOT run (no >=5/6 or equivalent verdict); planner is keyword/prototype mechanics on synthetic templates, not language understanding; preserve/modify/avoid not tested as a blind owner protocol.

## UAI-009 — Motion transfer between characters — PARTIAL

- Bar (as written): same motion, compatible bodies, channel isolation held
- Best evidence file(s): `docs/CONTINUATION.md`, `examples/continuation/results.json`
- Best evidence result: Transfer to 0.8x skeleton: 90 frames, 14 joints, max bone deviation 3.6e-15, min direction cosine ~1.0.
- Bound: One uniformly scaled skeleton only; different proportions/topologies, costume/identity channels, and channel isolation under transfer not measured.

## UAI-010 — Local animation editing — PASS_BOUNDED

- Bar (as written): only Modify components change beyond tolerance
- Best evidence file(s): `docs/CONTINUATION.md`, `docs/RACE3.md`, `docs/RACE4.md`, `examples/continuation/results.json`
- Best evidence result: Local edit LeftHand frames 20-35: outside frames and other joints bit-identical; race-3/race-4 integrated and parallel cases: local-edit outside keyframes bit-identical.
- Bound: Synthetic keyframe/project representations only; painted/rendered local edit and identity-preserving edit not established.

## UAI-011 — Editable project construction/export — PARTIAL

- Bar (as written): exported project reopens, timeline/rig editable, render matches
- Best evidence file(s): `docs/RACE2.md`, `docs/RACE3.md`, `examples/race2/results.json`, `examples/out/project.json`
- Best evidence result: 2D edit shoulder_r +20deg: resample/export/reload scene equal, 23/49 frames changed, eval 8/8; 3D project3d.json reload equal (31 joints, 359 frames), capsule OBJ 320v/320f; BVH roundtrip max diff 0.0; generated scenes reload equal.
- Bound: Reload/edit proven for JSON/BVH skeleton projects; pixel-identical render-match after reopen and rig/timeline editing in an external tool not measured; capsule OBJ is a proxy, not character art.

## UAI-012 — Error detection & correction — PASS_BOUNDED

- Bar (as written): planted errors detected with structured rejection; repair local
- Best evidence file(s): `docs/STAGES5-8.md`, `docs/RACE6B.md`, `examples/stages5_8/results.json`, `examples/race6/identity_hand.json`
- Best evidence result: Planted-error suite 18/18 detected, 0 false positives; cross-module faults 10/10 detected at boundary; correction v2 repairs joint-limit and one-frame snap to 8/8, refuses identity invention; hand gate valid 2/2, planted defects fail 6/6.
- Bound: Synthetic planted errors and synthetic hand geometry only; real painted-anatomy/identity errors largely not_established (hand detection 5 total/8 images, rendered hands 0/8).

## UAI-013 — Long-duration consistency — FAIL

- Bar (as written): identity/continuity bars held over stated duration, full log
- Best evidence file(s): `docs/CONTINUATION.md`, `examples/continuation/results.json`
- Best evidence result: 10x loop, 900 frames: seam_jump_norm_all_joints 252.52, reported as a real discontinuity not smoothed; idle video 60/60 sampled detected but wrist mean jump 0.142 / max 0.389 normalised.
- Bound: Loop seam discontinuity breaks continuity as measured; identity over duration not measured; no stated-duration run with identity+continuity bars and full log passing.

## UAI-014 — Adaptive computation efficiency — PARTIAL

- Bar (as written): S_T, S_C, R_Q reported separately vs baseline; no quality drop hidden
- Best evidence file(s): `docs/STAGE3.md`, `docs/STAGES5-8.md`, `examples/stages5_8/results.json`
- Best evidence result: Fast evaluator median 2.75ms vs baseline 4.07ms (~1.48x) with quality-equivalence on clean+planted; scene-cache hit 0.37ms vs sample+evaluate 28.6ms; screening stride-4 miss disclosed (screening alone misses planted frame, full verification required); frame-hash cache slower (negative kept).
- Bound: S_T measured locally for evaluator/cache only; S_C (compute reduction) and R_Q (relative quality) not reported as the named separate ratios vs one baseline; timings are this-CPU medians, phone fps unmeasured; no general speedup claim.

## UAI-015 — Integrated system — NOT_ESTABLISHED

- Bar (as written): Q_integrated > max(Q_individual engines) under chosen evaluation - research target, not assumed
- Best evidence file(s): `docs/STAGES5-8.md`, `docs/RACE3.md`, `examples/stages5_8/results.json`, `examples/race3/results.json`
- Best evidence result: Integrated pipelines run end-to-end (stage-5 contracts 10/10 faults detected; race-3 6 instructions eval 8/8, reload equal, local-edit bit-identical), but no evaluation ever measured Q_integrated against max(Q_individual engines) on a common Q.
- Bound: Integrated superiority never measured that way, so per protocol this cannot be upgraded. General UAI NOT claimed; every bar does not pass.

## Overall

General UAI NOT claimed. PASS_BOUNDED entries are bounded synthetic/CMU
results, not general animation intelligence, pro animation, or likeness.
UAI-015 is NOT_ESTABLISHED because Q_integrated > max(Q_individual engines)
was never measured under a common evaluation.

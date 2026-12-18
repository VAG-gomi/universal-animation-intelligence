# Architecture — UAI
Evidence class: CONSTRUCTION, except Stage-2 slice = IMPLEMENTATION.

## Principle
Modular but integrated hybrid: learned models only where an experiment beats a
deterministic baseline; deterministic geometry/constraints where truth is
countable (anatomy, joint limits, bone lengths); structured representation
shared only where tested to preserve task information.

## Modules (rulebook §4)
| Module | Responsibility | Stage-2 state |
|---|---|---|
| Visual/structural | scenes, objects, identity, spatial relations, structured repr | not implemented (no perception) |
| Motion | trajectories, poses, articulation, transitions | IMPLEMENTATION: 2D skeleton FK + keyframes |
| Temporal | duration, timing, rhythm, pauses, anticipation | partial: fps/duration/curves; rhythm HYPOTHESIS |
| Physical | gravity/contact/balance vs artistic exaggeration | not implemented; joint limits only |
| Character/identity | identity separate from pose; anatomy gate first | anchors metadata + skeleton; likeness NOT claimed |
| Creative/direction | instruction → structured plan; SOUL subset + capacitor behind | deterministic keyword planner (baseline, not intelligence) |
| Predictive | future state vs baselines; JEPA investigated, not mandatory | synthetic persistence-vs-linear baseline only |
| Construction | 2D/3D/keyframe/mocap/generative paths, editable project | SVG contact sheet + editable JSON; not final art |
| Evaluation | structured findings, independent checks | IMPLEMENTATION: rule evaluator |
| Memory/adaptive | scene/character/motion/production/corrections, controlled | M0 bible (docs); no learning implemented |
| Executive/adaptive compute | routing, budget, coarse-to-fine, early stop | not implemented; measure before optimising |

## Data flow (Stage 2)
instruction → planner.parse_instruction → scene JSON → model.validate_scene →
curves.sample_keyframes (smoothstep) + planner.forward_kinematics →
render.render_svg / export_project → evaluate.evaluate → structured findings.
Prediction experiment is separate and synthetic; it does not feed construction.

## Interfaces
See SYSTEM_SPECIFICATION.md (contracts) and DATA_MODEL.md (types/units/
conventions). Every module: purpose, inputs, outputs, formats, dependencies,
assumptions, update permissions, failure conditions, metrics, tests.

## Alternatives rejected / deferred
Single end-to-end neural net (unverifiable here, no data/GPU); opaque latent
only (loses countable anatomy); code-painting final art (owner FAIL v1/v2);
layered raster parts (FAIL at cap); paper-number owner tests (R2 2/6, R2v2
1/9 — medium failed, owner did not); crossfade as motion (beginner VN only).

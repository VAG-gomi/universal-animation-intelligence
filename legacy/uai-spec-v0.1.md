# Universal Animation Intelligence (UAI) — Architecture Specification v0.1

**Status:** DRAFT specification, reality-first. Nothing in this document is a
claim that UAI exists or works. Organs earn their names one by one, by bars
fixed before building, judged by evidence and the owner's eye.

**Blueprint credit:** The architecture below is built from the
**owner-provided blueprint** "Universal Animation Intelligence (UAI):
Architecture Proposal v0.1" (provided by Shariya Kabir, 2026-12-16), treated
as the north star. The blueprint is a proposal, not verified fact; this spec
turns it into examinable contracts and experiments. Where reality refutes a
part, the spec is amended in writing — never silently.

**Central principle (blueprint):** Animation is not a sequence of pictures.
It is a controlled evolution of a structured scene through time. Animation
generation creates frames; animation intelligence understands why those frames
change, how they relate over time, and how to control that change.

**Standing bounds (owner rulings, 2026-12-16):**

- Engineering methodology with reality first; **skill later** — a skill is
  written only after the methodology survives reality.
- **Likeness is NOT claimed** for the first prototype. It proves body/motion
  law, not that the drawing is Miss Shy Lady. Identity in v0.1 = markers
  checklist (long black hair, beige cardigan, plaid skirt) + owner
  recognizability verdict, labelled as the weaker proof it is.
- **No 700× assumption.** Speed, compute cost, and quality are reported
  separately, against a named baseline, at equivalent quality, or not at all.
- No video generation, no image-to-animation, no avatar replacement in v0.1.
- Owner eye is final. Numbers can pass; only the owner says she lives.

---

## 1. Scene state representation

A frame is a snapshot. Animation is a sequence of related states. The scene
at time `t` is:

```
S_t = { G_t, A_t, P_t, M_t, C_t, E_t }
```

| Variable | Meaning |
|---|---|
| `G_t` | Geometry: shapes, objects, meshes, spatial structure |
| `A_t` | Appearance: colour, texture, style, identity markers |
| `P_t` | Pose: joints, transformations, deformation, orientation |
| `M_t` | Motion: velocity, acceleration, trajectories, movement state |
| `C_t` | Camera: position, rotation, lens, viewpoint |
| `E_t` | Events/interactions: contact, collision, expression change, scene events |

Lighting, compositing, and audio synchronisation are scene-level production
state, carried alongside `S_t`, not inside a frame.

**Contract:** every engine reads and writes named fields of `S_t`. No engine
may smuggle state through pixels. A rendered frame is a *projection* of
`S_t`, never the source of truth. Representations may differ per medium
(vector+bones for 2D, mesh+skeleton for 3D, layers+masks for motion
graphics); UAI translates between compatible representations and never
pretends all animation is skeletal.

**Identity separation:** character identity `I_c = {G_c, A_c, R_c, D_c}`
(geometry, appearance, rig structure, permitted deformation range) is stored
separately from current pose `P_t`. A character changes pose without
changing identity; any change to `I_c` during a pose change is a defect.

## 2. Motion channel separation

Motion decomposes into channels (conceptual; not always literally additive):

```
M_t = M_camera + M_root + M_articulation + M_deformation + M_secondary
```

- **Camera** — viewpoint movement only.
- **Root** — whole character/object translation through the environment.
- **Articulation** — joint rotations (arms, legs, torso, head).
- **Deformation** — soft shape change (squash/stretch, cloth volume).
- **Secondary** — hair, skirt, cardigan follow-through; physics after intention.

**Contract (channel isolation bar):** an instruction targeting one channel
must not move the others beyond a stated tolerance. "Keep character and
camera still, wave one hand" changes articulation of one arm; root, camera,
and the other arm stay within tolerance, measured on `S_t`, not eyeballed.
Channel leakage is a structured rejection (§6), not a style choice.

## 3. Engines and contracts

Functional responsibilities, not necessarily separate neural networks. Whether
engines share parameters or stay independent is established experimentally,
never assumed.

| Engine | Input | Output | Must never |
|---|---|---|---|
| A. Visual/structural | frame/image/project | structured scene graph (objects, parts, layers, rig, spatial relations), not only an embedding | claim recognising an arm means knowing how it moves |
| B. Motion | pose/trajectory history + controls `U` | future motion states `X_{t+k}`, transitions, retargeting | bake appearance into motion; motion must transfer across compatible bodies |
| C. Temporal | action + timing properties | editable timing: start, duration, anticipation, holds, transition in/out | equate smooth with good; pauses and sudden stops can be intentional |
| D. Physical/behavioural | `S_t`, controls, world rules `W` | predicted `S_{t+1}`, contact/collision/balance | impose realism where artistic rules were chosen (see §3.1) |
| E. Character/identity | `I_c`, pose targets | pose within rig limits, expression AU weights, identity preserved | drift identity to satisfy a pose |
| F. Creative/direction | intention/instruction | executable plan: scene, action sequence, timing, camera, constraints | decide everything alone; director/owner can override any decision |
| Executive | plan + constraints | routing to engines, preserve/modify/avoid enforcement (§5), compute allocation | regenerate the whole scene for a local edit |
| Construction | plan + `S_t` | keyframes, curves, rig control, simulation, render, editable project where format supports it | output pixels only when an editable form was promised |
| Evaluation | intended vs produced `S_t` sequence | structured verdict (§6) | grade its own construction internals; reads rendered/observed state only |

First-organ prototype mapping (v0.1): director=F (intention parameters),
body=E+B (joint solving within limits), physics=D-secondary, timing=C,
face=E-AU, verifier=evaluation, renderer=construction-projection. Engines
A (visual perception of external animation) and full executive routing are
**not** in the first organ; they are later organs with their own bars.

### 3.1 Physical vs artistic plausibility

Two distinct judgements, never merged:

- **Physical plausibility:** motion makes sense under the chosen physical rules.
- **Artistic plausibility:** motion makes sense under the chosen creative rules
  (exaggerated jump, squash-and-stretch, magical transformation).

The chosen rule-set is named in the plan. The evaluator judges against the
named rules, not against realism by default.

## 4. Prediction before construction

Before constructing, UAI predicts the expected future state and checks it,
so failures are caught before expensive rendering:

```
z_t = E(S_t)
ẑ_{t+k} = P(z_{≤t}, U_{t:t+k})
L_prediction = D(ẑ_{t+k}, sg(E_target(S_{t+k})))
```

JEPA-style predictive representation is a **proposed** mechanism, inspired by
predictive learning research; it is not evidence JEPA solves animation.
First-organ form: the director/body predict joint targets and secondary
settle before the frame renders; the verifier compares predicted vs rendered
joint positions and logs divergence. Learned prediction is a later organ
(UAI-004) with its own bar.

## 5. Local editing: preserve / modify / avoid

Every edit instruction is compiled to three lists before execution:

```text
Preserve:  character identity, body position, background, art style
Modify:    camera distance, head rotation
Avoid:     unrequested body movement, unrequested scene reconstruction
```

**Contract:** editing is local by default. Only components named in Modify
(and their declared dependents, e.g. secondary physics following a moved
body part) may change beyond tolerance. A Preserve violation is a structured
rejection naming the component. Whole-scene regeneration requires explicit
instruction or a recorded finding that locality is impossible for this edit.

## 6. Evaluation and structured rejection

The evaluator examines independent dimensions; a single attractiveness score
is forbidden as the verdict.

| Test | Question |
|---|---|
| Identity | Does the character retain appearance/markers? |
| Geometry | Are shapes and body structure preserved (two hands, joint limits)? |
| Motion | Does movement follow the requested action/intention? |
| Time | Are duration, anticipation, holds, action order correct? |
| Continuity | Unwanted jumps, flicker, jitter, teleports? |
| Physical behaviour | Contacts/interactions plausible under the named rules? |
| Style | Visual treatment consistent? |
| Control | Were preserve/modify/avoid obeyed, channels isolated? |
| Production | Output editable and correctly exported where promised? |

**Verifier independence (stress-test must-change):** the verifier reads only
rendered/observed joint positions and its own limit table — never body-engine
internals. Violations are counted over the **full run log**, not sampled
frames. Contact sheets use a fixed sampling rule stated before build
(e.g. every 12th frame at 60 fps, timestamps printed); cherry-picking frames
is a protocol failure.

**Structured rejection format** (every failure, no exceptions):

```text
Result: REJECTED
Finding:            <what is wrong, measured>
Expected:           <bar or contract, with number>
Observed:           <measured value>
Affected component: <engine/channel/component>
Suggested revision: <smallest repair; reconstruct only affected part>
```

A candidate total objective
`L_UAI = λ_v L_visual + λ_m L_motion + λ_t L_temporal + λ_p L_physical +
λ_i L_identity + λ_c L_control + λ_s L_style + λ_e L_editability`
is a design-level bookkeeping device, **not** a validated training loss.
Some terms require human (owner) ratings. Weights are calibrated per task
and recorded; an unrecorded weight is an unmade decision.

## 7. Four memories

One undifferentiated memory is forbidden. Four separate stores, separate
update permissions:

| Memory | Retains | Update permission |
|---|---|---|
| Scene | objects, characters, environments, relationships | per project; versioned |
| Motion | learned movements, transitions, choreography | only from verified motion (bars passed) |
| Production | rigs, timelines, assets, layers, project structures | per project; exportable |
| Creative | approved styles, direction choices, correction patterns | only owner-approved corrections |

**Corrections as learning events:** a correction fixes the current animation,
is recorded in project context, and updates a reusable association only when
judged generalisable. A CORA-inspired association
`A_ij = (c_i, u_j, w_ij, q_ij)` (context, control, strength, confidence),
e.g. `w ← w + α·q·(1−w)`, may strengthen instruction→control associations
through repeated **verified** experience. It is not the whole learning
system: contradictory corrections, outdated instructions, context dependence,
forgetting, and generalisation must each be handled and tested. Answers
before learning: no association is trained on unresolved gaps.

**Parameter separation:** foundation parameters / character adapters /
project memory / owner-studio preferences / working state stay separate.
Learning one character's motion must not silently rewrite the foundation.

## 8. Adaptive computation

An Adaptive Computation Controller decides which engines run, which
components update, prediction horizon, construction path (interpolation /
synthesis / simulation / generative), regional resolution, and when quality
is sufficient. Mechanisms: coarse-to-fine, selective reconstruction,
temporal reuse of validated states, adaptive frame sampling, confidence-based
verification spend.

Efficiency is reported as three separate numbers against a named baseline:
time speed-up `S_T`, compute reduction `S_C`, relative quality `R_Q`.
Faster is not better if consistency or controllability silently drops.
**No 700× claim** without defined baseline, equivalent quality, reproducible
measurement.

## 9. Construction paths

2D (cel/vector/deformers/layers), 3D (rig/mesh/IK/camera), motion
(key poses/trajectories/mocap/retargeting/curves), generative (frame
synthesis/refinement) are connected paths, not forced into one
representation. Pipeline:

```text
Intent → Plan → Scene → Motion → Timeline → Render → Evaluate → Revise (local)
```

Where the format supports it, output includes the editable project
(timeline, rig, controls, assets), not only video.

## 10. Experiments UAI-001 … UAI-015

Each experiment: fixed input, expected output, evaluation method, baseline,
negative controls, reproducible results, bar fixed before running. A single
attractive output is never evidence. Scored holdout material is burned: no
reseeding, no tuning after scoring.

| ID | Tests | Bar (summary; full protocol per experiment card) |
|---|---|---|
| UAI-001 | Visual/object recognition | scene graph matches ground truth on fixed set; negative controls rejected |
| UAI-002 | Motion extraction & reconstruction | reconstructed motion within stated joint/trajectory error vs source |
| UAI-003 | Temporal understanding | action order/duration/anticipation correctly reported and editable |
| UAI-004 | Future pose/motion prediction | prediction error beats persistence baseline at stated horizon |
| UAI-005 | Character identity preservation | markers/identity retained across poses/expressions/camera/lighting; owner recognizability |
| UAI-006 | Physical motion & interaction | contact/balance/collision plausible under named physical rules, 0 interpenetration |
| UAI-007 | Stylised animation rules | artistic rules obeyed where chosen; realism not imposed |
| UAI-008 | Text-to-animation instruction following | blind owner naming ≥ stated bar; preserve/modify/avoid obeyed |
| UAI-009 | Motion transfer between characters | same motion, compatible bodies, channel isolation held |
| UAI-010 | Local animation editing | only Modify components change beyond tolerance |
| UAI-011 | Editable project construction/export | exported project reopens, timeline/rig editable, render matches |
| UAI-012 | Error detection & correction | planted errors detected with structured rejection; repair local |
| UAI-013 | Long-duration consistency | identity/continuity bars held over stated duration, full log |
| UAI-014 | Adaptive computation efficiency | S_T, S_C, R_Q reported separately vs baseline; no quality drop hidden |
| UAI-015 | Integrated system | Q_integrated > max(Q_individual engines) under chosen evaluation — research target, not assumed |

### First-organ bars (v0.1 prototype, from stress-tested task card 31/60, amended)

- Joint limits: **0 violations** in full independent verifier log over ≥60 s
  mixed run.
- Exactly two hands, readable as hands on fixed-rule contact sheet (owner eye).
- Continuity: stated max joint Δ and root Δ per frame at 60 fps; **0 frames above**.
- Idle anti-metronome: blink intervals non-repeating, gaze targets vary,
  breath amplitude varies.
- Physics: hair/skirt lag after body stops, settle within stated time,
  0 torso interpenetrations on contact sheet.
- **Blind owner test:** 6 situations shuffled, unlabelled; owner names
  **≥5/6**. Awaiting owner eye — not claimed until run.
- **Holdout:** one unseen combination (listening→shy→speaking) composed live,
  not looked up; owner verdict recorded.
- Performance: measured fps and frame-time p95 on device, not asserted.
- Director composes from intention parameters; button→canned-pose lookup
  table = failure.
- Speaking = mouth action-units on a stated dummy rhythm; **no lip-sync claim**.

If blind test <5/6 or holdout cannot compose, the methodology is
bounded/killed in writing. That record is a deliverable, not a failure to hide.

## 11. Evidence classification

**Research-supported components** (individual directions only): visual/motion
representation learning, motion generation and transfer, 3D-aware control,
physics-based character control, temporal consistency methods; classical
animation principles (anticipation, follow-through, timing, arcs);
FABRIK-style IK with joint constraints; position-based dynamics (XPBD) for
cloth/hair; FACS action units and viseme mapping for faces.

**Proposed construction** (this spec): universal scene-state representation,
engine contracts, prediction-before-construction, preserve/modify/avoid
executive, structured-rejection evaluator, four memories, adaptive
computation controller, channel-isolation contract.

**Unverified hypotheses:** engines integrate into one coherent intelligence;
generalisation across all animation media; reliable creative direction;
editability preserved across generation methods; superiority over specialised
systems; any large efficiency multiple.

**Not yet implemented:** complete UAI, visual perception engine, learned
prediction, training system, model weights, 3D/generative paths, benchmarks
UAI-001…015 as run experiments. First organ = 2D body/motion/temporal/face/
verifier subset only.

## 12. Roadmap and order of work

1. **This spec v0.1** — contracts, schema, bars. (Now.)
2. **First organ** — Miss Shy Lady 2D living body; blind test + holdout.
3. Visual foundation (Engine A) — understand existing animation.
4. Motion + temporal foundations; prediction organ (UAI-004).
5. Character system deepening (identity beyond markers).
6. Construction paths beyond 2D; editable export (UAI-011).
7. Executive, four memories, CORA-association corrections — only on verified answers.
8. Adaptive computation measurement (UAI-014).
9. Integration experiment UAI-015. Universal claim only if it passes.
10. **Skill written last**, packaging what survived reality.

Rollback: remove the prototype Space; this spec and STATUS are archived with
verdict (pass / bounded / killed), never deleted. Failure records are the
most valuable training data we own.

## Appendix: Evolution loop (added 2026-12-16, owner direction)
Avatar animation files are inspiration/learning reference only, never
copied frames as product, never style authority above owner avatar
reference + blueprint + agreed laws. Loop: observe avatar -> name
principle -> rebuild -> compare side by side -> owner verdict ->
record correction -> next iteration. Principles with evidence are
recorded in STATUS.md (amplitude hierarchy working<making<idle<
waking<milestone; head stable anchor, face micro-motion; long holds;
hair follow-through with blue-grey shadow reveal; object-led hands;
hide-reveal celebrating; shyness persists inside every situation;
continuous state, no loop seam).

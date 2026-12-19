# Domain approaches to expand understanding — UAI unseen acting

Date: 2026-12-18. Research only, no build authorised by this file.
Context: races31–45 unseen LOCO FAIL kept (copy MAE 22.13, race44
forever-2D with-fork 25.93, race45 WTA best-of-K 24.46); race46
snapshot-trace + TinyTunes methods ordered separately. Owner laws:
forever-2D screen, code never paints her (warp/reuse her own pixels),
identity/anatomy observers inside step1+2 never a freezing gate,
machine itself in the loop (no external intelligence), owner eye final,
failures kept, no seed-searching/rescue.

## Diagnosis in one line

We have been weaseling inside one representation — next-step pixel/flow
regression from 4 loops — where unseen direction is mathematically
unidentifiable and MSE averaging freezes. Expanding understanding means
changing the *state variables and causal structure* the machine reasons
with: body parts, goals, phase/timing, effort, dynamics, composition.
Other domains already solved pieces of this; each import below is a
prior that reduces what must be learned from 5 loops.

## First: fix the exam (measurement engineering)

Unseen acting is multimodal: many futures are correct acting, only one
is the recorded loop. Scoring a generator only by MAE to that one future
rewards stillness (copy) and punishes plausible acting. Two exams,
never mixed:

- **Exam A — prediction:** given intention/goal/keyframe/contact target,
  predict the held-out loop. MAE vs copy 22.13, spacing ratio/corr,
  shuffled controls. This is races31–45, kept.
- **Exam B — generation:** given an unseen intention (owner-chosen
  moment), produce new acting. Judged by owner eye + written laws
  (identity, anatomy, timing, no ghost, shyness), novelty vs loops.
  MAE to a loop is not the bar; plausibility under constraints is.

Most domains below help B first and A only when intention/goal is given.
Claiming A-progress from B-evidence (or reverse) is false confidence.

## Ranked approaches (cheap/testable first, forever-2D compatible)

### 1. 2D part-whole rig + FK/IK + constraints (animation production, puppetry)
State = named parts/joints on the 2D screen (head, torso, upper/forearm,
hand, hair masses, skirt), pivots, joint limits, draw order; motion =
joint trajectories; rendering = warp/rotate her own snapshot parts.
Modern 2D runtimes separate bones, mesh deform, IK constraints and
spring secondary motion; Live2D-style parameter keyforms interpolate
artist-sculpted states instead of predicting pixels
(https://www.haotianblog.com/en/modern-2d-skeletal-runtime-en/).
Cutout rigs rotate rigid parts pinned at joints, with unkeyed spring
leaf bones for hair/cloth follow-through
(https://github.com/haingt-dev/godot-pixel-cutout-rig/blob/HEAD/docs/WHY-CUTOUT-RIG.md).
- Why expands: direction lives in joint space (few DoF, arcs by
  construction), not 225 cells; unseen pose = new joint combination.
- Honest history: painted-parts puppet and mesh-warp attempts FAILED
  owner eye (trend art / 1D+jiggle). Difference required: rig fitted
  from her snapshots, her pixels only, identity observer, no trend art.
- Test: fit rig on 4 loops, LOCO joint-trajectory prediction + warp;
  bars MAE<copy, spacing ratio in [0.5,1.5], shuffled-joint control
  worse, owner-eye identity. Kill: rig fit itself breaks likeness.

### 2. Dynamic Movement Primitives + goal conditioning (robotics LfD)
A movement is a nonlinear differential equation (attractor to a goal
with learned forcing term); generalisation = change start/goal
parameters, perturbation auto-corrected by the dynamics; primitives
sequence into complex motion. Demonstrated from single demonstrations
(https://heikohoffmann.de/documents/peterdmp.pdf). Probabilistic
variants quantify confidence and ask for a demonstration when unsure
(https://www.ias.tu-darmstadt.de/uploads/Team/PubGJMaeda/maedaCoRL_20171014.pdf).
- Why expands: goal is an explicit variable; the same primitive reaches
  unseen targets — exactly the missing direction knowledge, supplied
  as structure not data.
- Test: DMP per rig part / per snapshot-region centroid, goal = held
  loop's keyframe (Exam A) and owner-chosen target (Exam B); ablate
  goal-shuffled. Kill: goal conditioning does not beat race45 top-head.

### 3. Explicit phase + timing/spacing grammar (animation craft, PFNN)
Separate *what pose* from *when*: phase variable drives cyclic motion
(Holden et al. PFNN: weights are a cyclic function of phase, trained
end-to-end, fast at runtime —
https://henriquetmaia.github.io/pdf/papers/holden2017.pdf); periodic
autoencoder phases sharpen motion in-betweening to a target pose
(https://arxiv.org/abs/2308.12751). Craft layer: timing (frame count)
vs spacing (distance per frame), anticipation, follow-through,
overlapping action, arcs, slow-in/out — measurable on snapshots
(https://university2u.com/arts/animation-film-craft/timing-spacing-and-the-first-moving-pictures/).
- Why expands: light-novel fast motion = spacing law, not more frames;
  holds/snaps are decisions, not noise. Phase was removed in race44
  strict-2D; reintroduce phase as *screen-time state*, not a t-token.
- Test: phase+spacing-chart predictor vs race44 control, same LOCO;
  falsifier phase-shuffled. Kill: spacing corr stays ≤0.1.

### 4. Simplified 2D biomechanics (COM, momentum, effort, secondary)
Centre of mass over support, linear/angular momentum balance, joint
limits, weight shift before limb move, spring-damper hair/cloth.
Physics-based animation controls pose only through forces/torques;
inverse dynamics computes torques a motion requires, standard in
biomechanics (http://graphics.cs.cmu.edu/nsp/course/15-869/2012/papers/PhysicsAnimation_EG11.pdf);
momentum control balances a character while tracking reference motion
(https://www.cs.ucr.edu/~cshelton/papers/docs/balance09.pdf).
- Why expands: physical plausibility as loss/observer, not learned;
  secondary motion derived from primary, never hallucinated.
- Test: add COM/momentum/joint-limit penalties + spring secondary to
  race46 snapshot-trace; ablation on/off. Kill: penalties only shrink
  motion (freeze returns) — then observer-only, like identity.

### 5. Motion graph / motion matching over snapshots (game animation)
Synthesis = path search: edges are real recorded motion, nodes are
transition points where pose+velocity match; new motion is a walk,
only blended seams are synthetic
(https://interactiveprimer.com/concepts/computer-science/computer-animation/mocap/motion-graphs).
- Why expands: zero hallucinated frames by construction; novelty is
  composition of real acting. Directly uses race46 snapshots.
- Test: Exam B only (cannot reproduce a held-out loop it never saw —
  claiming MAE there is cheating). Owner eye + seam/ghost checks +
  novelty. Kill: graph too sparse (5 loops) → transitions visible.

### 6. Optimal control / MPC with contact keyframes (robotics control)
Specify loose goals (ordered contact keyframes, flexible timing),
planner optimises controls under dynamics + costs (effort, jerk,
balance); partwise MPC exploits body-part independence and generalises
to new situations online
(https://www.cs.ubc.ca/~van/papers/2024-partwiseMPC/2024-partwiseMPC.pdf).
Minimum-jerk / effort costs give natural spacing for free.
- Why expands: intention → plan → motion, the animate-reality chain
  (cause → body → cloth/hair → world) as an optimiser, not a guess.
- Test: 2D rig + MPC to owner keyframes, cost ablations (jerk/effort/
  balance). Kill: planner motion reads robotic to owner eye.

### 7. System identification: SINDy / Kalman state-space / Lagrangian
Discover sparse equations of motion per part instead of black-box
regression; SINDy+Kalman treats parameters as states for online
identification (https://arxiv.org/pdf/2511.11178); Lagrangian models
embed energy structure for data-efficient generalisation.
- Why expands: equations are inspectable understanding; uncertainty is
  a covariance, honest UNKNOWN when unobservable.
- Test: fit sparse dynamics on snapshot centroids; LOCO rollout vs
  race44. Kill: discovered equations unstable/worse than persistence.

### 8. Laban Effort + acting psychology as intention variables
Body/Effort/Shape/Space; Effort factors Weight (strong/light), Time
(sudden/sustained), Space (direct/indirect), Flow (bound/free) — the
*how* carries meaning separate from the *what*
(https://www.backstage.com/magazine/article/laban-movement-analysis-guide-50428/).
Map desire/fear/shyness (capacitor) to Effort parameters, not pixels.
- Why expands: a small, human-verified vocabulary for intention that
  composes unseen (shy+glide, startled+flick) — TinyTunes grammar-first
  lesson applied to acting.
- Test: label 5 loops in Effort space, check separation + owner agrees
  labels; then condition DMP/MPC on Effort. Kill: labels don't separate
  loops or owner rejects them.

### 9. Compositional grammar / program induction over primitives
Sequence, parallel, loop, condition over movement primitives;
compositionality = unseen combinations of known parts, the core of
zero-shot generalisation (https://par.nsf.gov/servlets/purl/10477216).
- Why expands: unseen acting as new sentence in known grammar — matches
  owner grammar-first/bridge-as-sampling law from TinyTunes.
- Test: primitive library from 4 loops, compose held-out *combination*
  (Exam B + synthetic combination exam with known answer). Kill:
  primitives not reusable across loops.

### 10. Active inference / predictive coding hierarchy (neuroscience)
Perception infers hidden causes by minimising prediction error; action
fulfils proprioceptive predictions rather than issuing commands
(https://pmc.ncbi.nlm.nih.gov:443/articles/PMC3637647/). Precision =
confidence weighting between levels.
- Why expands: unifies eye (traceability) + brain + body in one loop;
  shyness as precision/prior, not a switch.
- Risk: vocabulary weaseling — only adopt if it yields a testable
  mechanism race46 doesn't already have (e.g. precision-gated update
  beating confidence-hold race33). Ranked low for testability.

### 11. Differentiable physics / RL in simulation (later)
Physics gradients generalise to unseen motions better than learned
world models, at high cost; hybrid physics-neural adjoints cut cost
(https://arxiv.org/html/2612.00517 — note: future-dated arXiv id in
search result, treat claim as unverified until read in full).
- Later only: needs rig+simulator+data (Q1–Q4), identity risk.

### 12. Bigger data / foundation / diffusion (last, owner Q1–Q4)
Proven at scale, but data/compute-hungry, licence-gated, and teaches
the machine other people's acting before it understands hers. Not an
understanding expansion; a knowledge import. Owner decision pending.

## Engineering methods that apply across all of the above

- **Observability first:** before modelling, prove the state (joint,
  phase, effort) is recoverable from snapshots; unobservable = UNKNOWN.
- **Causal intervention:** perturb seed/intention/goal and require the
  predicted change direction; correlation-only wins don't count.
- **Equivariance:** flip/translate/time-scale laws built in, not
  augmented hoping (race45 augmentation helped selector only).
- **Active learning:** machine asks for the demonstration it needs when
  confidence is low (DMP literature) — burden-aware, owner-eye gated.
- **Property verification:** joint limits, no-ghost, COM-in-support,
  spacing bounds as executable checks on every generated video.
- **Ablation every prior:** each domain import must beat its own
  shuffled/removed control, else it's decoration (Aigrim lesson).

## Recommended sequence (proposal, owner rules)

1. Race46 snapshot-trace (ordered) — measurement layer all else reads.
2. Rig + phase/spacing state fitted from snapshots (1+3), observability
   report before any generation claim.
3. DMP goal-conditioning on rig parts (2) — first Exam A/B test.
4. Biomechanics observer + spring secondary (4); Laban labels (8).
5. Motion graph (5) as Exam B baseline that cannot hallucinate.
6. MPC/grammar composition (6+9) once primitives exist.
Stop rule: any step failing its kill criterion is kept as FAIL and the
next domain is tried — no architecture tweaking inside a dead frame.

Bound: literature results are on mocap/robot/large datasets; transfer
to 5 anime loops under forever-2D is NOT established for any item.

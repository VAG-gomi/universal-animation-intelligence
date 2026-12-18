# UAI Stage 1 — Research Register

Status: research register only. This file does **not** claim that UAI
(Universal Animation Intelligence) exists, works, or has been validated.
It records external sources that may inform Stage 1 design, what each
source actually establishes, and what remains a proposal for UAI.

Date compiled: 2026-12-17 (from web search results obtained that day).
URLs below are copied verbatim from those search results. Where a
primary source was not returned directly, that bound is stated instead
of substituting a guessed URL.

## How to read this register

### Evidence classes

- **OBSERVATION** — directly reported in the cited source (e.g. a
  documented feature, a reported measurement, a defined format).
- **VERIFIED** — established within the source's own stated scope by
  its method (e.g. peer-reviewed result on its stated benchmark).
  "Verified" here never means verified for UAI, for a phone, for a
  specific character, or outside the source's scope.
- **INFERENCE** — a reasoned conclusion drawn from a source for UAI
  Stage 1; not stated or tested by the source itself.
- **HYPOTHESIS** — a testable UAI proposition that a source motivates
  but does not test.
- **CONSTRUCTION** — a design choice UAI would have to build itself;
  the source supplies a pattern or vocabulary, not a ready component
  that satisfies UAI requirements by itself.

### Established vs proposal — the dividing line

Established (within scope): the algorithms, formats, taxonomies, and
tool behaviours in entries R-01–R-05, R-07–R-16 exist as described and
have the reported properties in their stated settings.

Proposal (not established): LeCun's JEPA cognitive architecture as a
whole (R-06); any claim that JEPA/I-JEPA/V-JEPA, FACS, SMPL, pose
estimation, or motion prediction will give UAI character psychology,
identity-consistent animation, or phone-real-time performance. Every
"Relevance to UAI Stage 1" line below is INFERENCE, HYPOTHESIS, or
CONSTRUCTION unless explicitly marked otherwise, and must be tested
in UAI's own Stage 1 work before it can be promoted.

---

## 1. Inverse kinematics — FABRIK

### R-01 — FABRIK (2011)

- **Source:** Aristidou & Lasenby, "FABRIK: A fast, iterative solver
  for the Inverse Kinematics problem", *Graphical Models* 73(5):
  243–260. Author page / paper PDF:
  https://andreasaristidou.com/publications/papers/FABRIK.pdf
  and https://www.andreasaristidou.com/FABRIK.html
- **Date:** 2011 (available online 15 May 2011, per the paper).
- **Method:** Heuristic iterative IK. Joints are points, bones are
  fixed-length links; each iteration does a backward pass from the
  end effector to the root and a forward pass from root to end
  effector, locating each joint on a line. It avoids rotational
  angles/matrices in the core solve.
- **Scope:** Posing articulated chains / figures interactively;
  compared in the paper against popular IK methods on reliability,
  computational cost, and convergence criteria.
- **Limitations:** Heuristic — convergence and pose quality depend on
  initial configuration, reachability, and tolerance; the 2011 paper
  alone does not supply full joint-limit / model-constraint handling
  (that is the later extension, R-02). It solves geometry, not
  intent, weight, or acting. Reported timings/errors are from the
  paper's own tests and hardware, not a phone frame budget.
- **Relevance to UAI Stage 1:** Candidate solver for limb chains
  (arm/leg reaching a target) in a 2D rig. INFERENCE: its point/line
  formulation maps naturally onto 2D bone positions. HYPOTHESIS:
  it can meet a phone frame budget for one character — untested in
  UAI; must be measured, not assumed.
- **Evidence class:** OBSERVATION / VERIFIED (within the paper's
  tests) for the algorithm; INFERENCE + HYPOTHESIS for UAI use.

### R-02 — Extending FABRIK with model constraints (2016)

- **Source:** Aristidou, Chrysanthou & Lasenby, "Extending FABRIK
  with Model Constraints", *Computer Animation & Virtual Worlds*
  27(1): 35–57, 2016, as listed on the author's FABRIK page:
  https://www.andreasaristidou.com/FABRIK.html
- **Date:** 2016.
- **Method:** Extends FABRIK to support varied joint types /
  constraints; evaluated on a humanoid figure (per the author page
  abstract excerpt returned in search).
- **Scope:** Interactive manipulation/control of articulated-figure
  posture with constraints.
- **Limitations:** This register did not retrieve the full 2016 text;
  details beyond the author-page excerpt are NOT ESTABLISHED here.
  Constraint handling adds complexity and failure modes (e.g.
  unreachable or over-constrained targets) that a Stage 1 prototype
  must handle explicitly (fallback pose, clamp, or report).
- **Relevance to UAI Stage 1:** If UAI needs elbow/knee bend
  direction or joint limits, unconstrained FABRIK (R-01) is not
  sufficient by itself; either this extension or an equivalent
  construction is required. CONSTRUCTION for UAI.
- **Evidence class:** OBSERVATION (existence/scope from author page);
  INFERENCE for UAI need. Full-text claims: not made.

---

## 2. Position-based physics — PBD / XPBD / small steps

### R-03 — Position Based Dynamics, PBD (2007)

- **Source:** Müller, Heidelberger, Hennix & Ratcliff, "Position
  based dynamics", *Journal of Visual Communication and Image
  Representation* 18(2), 109–118, 2007 — as cited in:
  https://mmacklin.com/smallsteps.pdf
  and https://car-crash-simulation.vercel.app/sources.html
  (primary PDF was not returned directly in search; no URL for it
  is claimed here).
- **Date:** 2007.
- **Method:** Predict positions, then iteratively project geometric
  constraints (e.g. distance) at the position level (Gauss-Seidel
  style), then update velocities from the position change.
- **Scope:** Real-time simulation of deformable bodies in games /
  interactive applications (as characterised by later PBD/XPBD
  papers).
- **Limitations:** In classic PBD, effective stiffness depends on
  iteration count and time step — the material changes with the
  solver budget. That dependence is the problem XPBD (R-04) was
  introduced to address. PBD is a solver pattern, not a character,
  cloth, or hair design.
- **Relevance to UAI Stage 1:** Candidate pattern for secondary
  motion (hair, clothing, soft parts) as constrained points.
  INFERENCE only; whether it looks right for a specific drawn
  character is an art/eye judgement, not settled by the solver.
- **Evidence class:** OBSERVATION (method and limitation, via citing
  sources); INFERENCE for UAI use.

### R-04 — XPBD (2016)

- **Source:** Macklin, Müller & Chentanez, "XPBD: Position-Based
  Simulation of Compliant Constrained Dynamics", Motion in Games
  (MIG) 2016, pp. 49–54. Paper PDF: https://mmacklin.com/xpbd.pdf
- **Date:** 2016 (MIG '16, October 10–12, 2016).
- **Method:** Extends PBD with per-constraint compliance (inverse
  stiffness, corresponding to an elastic potential energy) and a
  total Lagrange multiplier, derived from implicit time
  discretisation. Aim: stiffness controllable independently of time
  step and iteration count; also yields constraint force estimates.
  Validated in the paper against a reference implicit scheme using
  a non-linear Newton solver.
- **Scope:** Compliant constrained dynamics — deformable bodies with
  mixed soft/near-rigid materials in real-time/interactive settings.
- **Limitations:** "Iteration/time-step independent" holds as the
  solve converges; with very few iterations on stiff, well-connected
  systems the result is still an approximation. Compliance values
  must be authored/tuned per material; the paper does not supply
  values for drawn hair/cloth or a phone performance guarantee.
- **Relevance to UAI Stage 1:** If UAI uses position-based secondary
  motion, XPBD's compliance is the principled way to keep stiffness
  stable when frame rate or iteration count changes. HYPOTHESIS:
  a small XPBD chain set fits the phone budget — to be measured.
- **Evidence class:** VERIFIED within the paper's validation scope;
  HYPOTHESIS for UAI performance/look.

### R-05 — Small steps in physics simulation (2019)

- **Source:** Macklin, Storey, Lu, Terdiman, Chentanez, Jeschke &
  Müller, "Small Steps in Physics Simulation", SCA '19, Article 39,
  7 pages. Paper PDF: https://mmacklin.com/smallsteps.pdf
- **Date:** 2019 (July 26–28, 2019).
- **Method:** Split each visual time step into n substeps of
  Δt/n and perform a single XPBD iteration per substep, instead of
  one large step with n iterations.
- **Scope:** Stiff position-based systems in real-time simulation;
  compared on convergence/energy behaviour and visible stretching
  at comparable cost in the paper's examples.
- **Limitations:** More substeps still cost compute; the trade-off
  point is scene- and device-dependent. The paper's timings are
  not a guarantee for any specific phone or character.
- **Relevance to UAI Stage 1:** Directly relevant scheduling rule
  if UAI adopts XPBD: prefer substeps over many iterations at
  fixed budget, then measure on target hardware. INFERENCE.
- **Evidence class:** VERIFIED within the paper's examples;
  INFERENCE for UAI scheduling.

---

## 3. Face — FACS

### R-06 — Facial Action Coding System (1978; revised 2002)

- **Source:** Ekman & Friesen, *Facial Action Coding System: A
  Technique for the Measurement of Facial Movement* (1978); Ekman,
  Friesen & Hager update (2002). Summaries retrieved:
  https://en.wikipedia.org/wiki/Facial_Action_Coding_System
  and https://local.psy.miami.edu/faculty/dmessinger/c_c/rsrcs/rdgs/emot/FACSChapter_SAGEEncyclopedia.pdf
- **Date:** 1978; significant update 2002. (Anatomical groundwork by
  Carl-Herman Hjortsjö predates FACS.)
- **Method:** Taxonomy of visible facial movement as Action Units
  (AUs) — contractions/relaxations of one or more muscles (e.g.
  AU1 inner brow raiser, AU4 brow lowerer, AU6 cheek raiser, AU12
  lip corner puller, AU26 jaw drop) — plus action descriptors,
  head/eye codes, and intensity grades A (trace) to E (maximum).
  Coding is descriptive: it records what moved, without by itself
  assigning an emotional meaning.
- **Scope:** Objective measurement/labelling of human facial
  movement for research; widely reused as a vocabulary in facial
  animation and automated facial-behaviour analysis.
- **Limitations:** FACS is an index of appearance change, not a
  biomechanical model: it does not by itself give muscle activation
  amounts, 3D geometry, or a rig. Emotion→AU combinations (e.g.
  happiness often listed as AU6+AU12) are interpretations layered
  on top of the descriptive codes, not the codes themselves.
  Counts of AUs differ by edition/summary (facial AUs vs head/eye
  and miscellaneous codes), so UAI must fix which edition/subset it
  uses rather than citing "FACS" loosely. The manual itself is a
  commercial/training product; this register did not retrieve it.
- **Relevance to UAI Stage 1:** Candidate *vocabulary* for face
  state (which units, at what intensity) separate from emotion
  labels — useful for keeping "what the face does" distinct from
  "what she feels". CONSTRUCTION: mapping AU intensities onto a
  specific drawn character's layers/deformers must be authored and
  eye-checked; FACS does not provide that mapping. HYPOTHESIS:
  an AU-based face state will read as intended emotion on the
  character — only owner eye judgement can settle that.
- **Evidence class:** OBSERVATION / VERIFIED as a taxonomy in its
  research scope; CONSTRUCTION + HYPOTHESIS for UAI.

---

## 4. Predictive representation learning — JEPA / I-JEPA / V-JEPA

### R-07 — JEPA proposal: LeCun (2022)

- **Source:** Yann LeCun, "A Path Towards Autonomous Machine
  Intelligence", version 0.9.2, 2022-06-27 (position paper):
  https://archive.org/download/a-path-towards-autonomous-machine-intelligence/Yann%20LeCun%20-%20A%20Path%20Towards%20Autonomous%20Machine%20Intelligence%20Version%200.9.2%2C%202022-06-27.pdf
- **Date:** 27 June 2022.
- **Method:** Proposes a cognitive architecture (configurator,
  perception, predictive world model, cost, actor, memory) whose
  centrepiece is the Joint Embedding Predictive Architecture
  (JEPA): encode context x and target y, predict the *representation*
  of y from x (optionally with latent/action variables), instead of
  generating y in signal/pixel space. Hierarchical JEPA (H-JEPA)
  stacks this at multiple abstraction/time scales. Training must
  avoid representation collapse (e.g. non-contrastive criteria).
- **Scope:** A research programme / blueprint for autonomous agents
  that learn world models largely by observation, reason and plan
  with gradient-based learning, at multiple time horizons.
- **Limitations:** The author states it is a position paper, not a
  traditional technical/scholarly paper. The full architecture
  (hierarchical planning under uncertainty, intrinsic motivation,
  etc.) is a proposal, not a demonstrated system. It does not
  establish that a JEPA gives character psychology, animation
  quality, or small-device feasibility.
- **Relevance to UAI Stage 1:** Conceptual motivation only:
  "predict in representation space, discard unpredictable detail"
  is a design idea UAI may borrow in miniature (e.g. predict next
  body/face state, not next pixels). HYPOTHESIS, not a component.
  Stage 1 must not claim "JEPA-based" intelligence on the strength
  of this paper.
- **Evidence class:** HYPOTHESIS (proposal) for the architecture;
  OBSERVATION that the proposal exists as stated.

### R-08 — I-JEPA (2023)

- **Source:** Assran et al., "Self-Supervised Learning from Images
  with a Joint-Embedding Predictive Architecture" (I-JEPA), CVPR
  2023 (arXiv:2301.08243), as summarised in search results:
  https://www.thecprogramminglanguage.com/jepa.html
  and https://rajatkb.github.io/notes/jepa_notes/03-jepa-flavors/
  (primary paper PDF was not returned directly; no URL for it is
  claimed here, and venue naming varies across summaries — CVPR vs
  ICCV — so this register does not assert the venue beyond the
  arXiv identifier reported in the summaries).
- **Date:** 2023.
- **Method:** From one context block of an image, a predictor
  (small ViT, with mask/positional tokens) predicts the target
  encoder's representations of several masked target blocks;
  target encoder is an exponential-moving-average teacher with
  stop-gradient. No hand-crafted image augmentations in the recipe
  as described; loss is on embeddings, with no pixel decoder.
- **Scope:** Self-supervised image representation learning;
  evaluated by downstream probes (e.g. ImageNet linear / low-shot)
  in the paper's setting, with large ViT encoders and substantial
  training compute as reported in summaries.
- **Limitations:** Produces an encoder/representation, not images,
  poses, or animation. Results are for image classification-style
  transfer at research scale; nothing in the source establishes
  suitability, size, or latency for on-phone character animation,
  nor temporal/body-state prediction.
- **Relevance to UAI Stage 1:** Reference point for what a concrete
  JEPA instantiation actually is (masked representation prediction
  + EMA teacher + anti-collapse asymmetry), so UAI does not use
  "JEPA" as a vague label. Any UAI use at Stage 1 would be a
  scaled-down CONSTRUCTION requiring its own training data,
  compute, and evaluation — not an off-the-shelf import.
- **Evidence class:** VERIFIED within the paper's image-benchmark
  scope (as reported); INFERENCE/CONSTRUCTION for any UAI use.

### R-09 — V-JEPA (2024)

- **Source:** Bardes et al., "Revisiting Feature Prediction for
  Learning Visual Representations from Video" (V-JEPA), 2024
  (arXiv:2404.08471), as summarised in search results:
  https://www.thecprogramminglanguage.com/jepa.html
  and https://agientry.com/en/articles/jepa-evolution-survey
  (primary paper PDF was not returned directly; no URL for it is
  claimed here).
- **Date:** 2024.
- **Method:** Extends I-JEPA's masked representation prediction to
  video: clips are tokenised into spatio-temporal tubes, regions
  are masked in space-time, and the predictor predicts masked
  region representations. As described in summaries: no pixel
  decoder, no text, no negatives, no pretrained encoder; trained
  on roughly two million unlabeled videos pooled from public
  datasets; evaluated with frozen encoder + attentive probes on
  action-recognition-style benchmarks.
- **Scope:** Self-supervised video representation learning at
  research scale.
- **Limitations:** Same class of limits as R-08, plus video scale:
  representation quality on action benchmarks does not establish
  fine-grained body/face state prediction, identity preservation,
  controllability for acting, or phone feasibility. Later V-JEPA 2
  / action-conditioned variants mentioned in summaries are separate
  works and are not evaluated in this register.
- **Relevance to UAI Stage 1:** Shows the JEPA recipe can be made
  temporal, which motivates — but does not validate — a UAI
  hypothesis of predicting future body-state representations.
  HYPOTHESIS only; Stage 1 should first prove deterministic /
  rule-based body-state transitions before any learned predictor
  is credited.
- **Evidence class:** VERIFIED within the paper's video-benchmark
  scope (as reported); HYPOTHESIS for UAI.

---

## 5. Pose estimation — MediaPipe / COCO

### R-10 — MediaPipe Pose Landmarker (33 landmarks)

- **Source:** Google AI Edge / MediaPipe documentation, "Pose
  landmark detection guide":
  https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/web_js?authuser=0&hl=fr
  and https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker/python?authuser=6&hl=bn
  Legacy overview: https://mediapipe.readthedocs.io/en/latest/solutions/pose.html
- **Date:** Documentation is living; the legacy page notes the
  solution was upgraded as of 10 May 2023. No single publication
  date is claimed for the current docs.
- **Method:** ML task that detects human body landmarks in an image
  or video. Outputs, per pose, 33 landmarks in image coordinates
  (x, y normalised to [0,1]; z depth relative to hip midpoint,
  roughly x scale) and 33 world landmarks in 3D metres with origin
  at the hip midpoint; each landmark carries visibility/presence
  likelihoods. The underlying research is BlazePose (per the legacy
  overview). Models are offered in lite/full/heavy variants in the
  wider documentation (per summaries retrieved).
- **Scope:** On-device-style pose landmark detection for images /
  video / live stream, configurable number of poses (default 1 in
  the guides retrieved).
- **Limitations:** Landmarks are estimates from RGB input: z/world
  coordinates from a single view are approximate, occluded points
  are inferred, and accuracy varies with pose, clothing, framing,
  and model variant. Output is points, not a rig, not rotations,
  not identity, and not acting intent. Documentation does not
  guarantee performance on drawn/anime characters — that domain
  shift must be tested, not assumed.
- **Relevance to UAI Stage 1:** Candidate *input* sensor if UAI ever
  reads pose from camera/video, and a concrete 33-point body
  topology to compare against UAI's own skeleton. INFERENCE.
  HYPOTHESIS (untested): it tracks the reference character's
  artwork usefully. Stage 1 animation generation does not depend
  on this entry unless pose input is explicitly in scope.
- **Evidence class:** OBSERVATION (documented API/output);
  HYPOTHESIS for drawn-character use.

### R-11 — COCO person keypoints (17 keypoints)

- **Source:** COCO (Common Objects in Context) keypoint format as
  described in retrieved references:
  https://www.technolynx.com/post/coco-pose-explained-keypoint-estimation-for-driver-facing-ar/
  and https://computervisiononline.com/explains/human-pose-estimation/
  (the official cocodataset.org pages were not returned directly
  in search; no URL for them is claimed here).
- **Date:** COCO keypoint challenge/format as used in COCO 2017-era
  benchmarks (per retrieved summaries); this register does not
  assert an original publication date beyond that.
- **Method:** Fixed 17-keypoint person schema — nose, eyes, ears,
  shoulders, elbows, wrists, hips, knees, ankles — each stored as
  (x, y, v) with v = 0 not labelled, 1 labelled but not visible,
  2 labelled and visible. Evaluation uses Object Keypoint
  Similarity (OKS), averaged over thresholds for AP.
- **Scope:** Benchmark/interchange format for 2D human pose
  estimation in photographs; widely read/written by pose libraries.
- **Limitations:** 17 points omit hands/fingers, feet detail, spine,
  and face expression; 2D only; visibility flag is annotation
  state, not a calibrated confidence. A COCO-format output is not
  a character rig and carries no rotation, depth, or identity
  guarantee.
- **Relevance to UAI Stage 1:** Minimal common denominator for
  comparing pose inputs/outputs and for sanity-checking a skeleton
  definition (which joints exist, left/right convention).
  CONSTRUCTION: UAI's internal skeleton will need more than 17
  points (e.g. spine, head orientation, hands, feet) and must
  define the mapping explicitly if COCO data is ever ingested.
- **Evidence class:** OBSERVATION (format definition);
  CONSTRUCTION for UAI skeleton mapping.

---

## 6. Parametric body model — SMPL

### R-12 — SMPL (2015)

- **Source:** Loper, Mahmood, Romero, Pons-Moll & Black, "SMPL: A
  Skinned Multi-Person Linear Model", *ACM Transactions on
  Graphics* (Proc. SIGGRAPH Asia) 34(6), Article 248, 2015.
  Project page: https://smpl.is.tue.mpg.de/
  Publication page: https://is.mpg.de/ps/publications/smpl-2015
- **Date:** 2015 (October 2015, per citation).
- **Method:** Learned parametric 3D human body model: skinned
  vertex-based mesh with rest-pose template, blend weights,
  pose-dependent blend shapes, identity/shape-dependent blend
  shapes, and a regressor from vertices to joint locations;
  parameters learned from thousands of 3D body scans. Compatible
  with standard graphics skinning pipelines (linear or
  dual-quaternion blend skinning evaluated in the paper).
- **Scope:** Representing a wide variety of (real human) body
  shapes in natural poses; basis for later extensions (hands,
  face, etc. — separate works, not evaluated here). Download/use
  is under the project's licence/registration terms (per project
  page); terms must be checked before any use.
- **Limitations:** A realistic adult-human 3D body model learned
  from scan data: it does not represent a specific drawn/anime
  character's proportions, clothing, hair, or 2D layer structure,
  and it does not supply acting, timing, or psychology. Fitting
  SMPL to images/video is a separate estimation problem with its
  own errors. Licence constraints may rule out direct use.
- **Relevance to UAI Stage 1:** Reference for how a parametric
  pose+shape separation can be structured (pose parameters vs
  identity/shape parameters vs skinning), by analogy for UAI's own
  character parameters. INFERENCE / CONSTRUCTION by analogy only;
  direct adoption for a 2D drawn character is NOT established and
  is not recommended on this evidence alone.
- **Evidence class:** VERIFIED within the paper's body-modelling
  scope; INFERENCE (analogy) for UAI.

---

## 7. 2D rigging tools — Spine / Live2D / Rive

### R-13 — Spine (Esoteric Software)

- **Source:** Vendor documentation/demos:
  https://esotericsoftware.com/spine-in-depth
  https://esotericsoftware.com/spine-demos
  IK constraints guide (regional mirror returned in search):
  https://hi.esotericsoftware.com/spine-ik-constraints
- **Date:** Living product documentation; no single date claimed.
- **Method:** 2D skeletal animation for games: bones, slots/
  attachments, skins, meshes with weights (skinning), free-form
  deformation of mesh vertices, IK constraints (one- or two-bone;
  three-or-more-bone IK is explicitly not supported — use multiple
  constraints or FK, per the guide), path constraints (composite
  Bézier), transform constraints, dopesheet/graph editor for
  timing/easing, documented JSON/binary export with runtimes.
  Runtime IK can react to environment (e.g. feet on terrain,
  aiming), per vendor demos.
- **Scope:** Production 2D game character animation; editor is
  commercial, runtimes cover many toolkits/languages (vendor
  claim, as documented).
- **Limitations:** Vendor documentation describes intended
  behaviour, not independent quality/performance evaluation.
  Feature availability depends on edition (e.g. IK not in Spine
  Essential, per the guide) and licence terms govern use of
  editor/runtimes. Spine supplies rigging/animation machinery,
  not autonomous acting or psychology; animations are still
  authored/keyed or procedurally driven by the developer.
- **Relevance to UAI Stage 1:** Strongest retrieved reference for
  what a mature 2D bone+mesh+constraint rig contains, and for
  constraint-ordering pitfalls (constraint order, bend direction,
  softness near full extension). CONSTRUCTION: UAI either builds
  equivalent machinery, exports to such a runtime, or consciously
  omits features — each with licence implications to check.
- **Evidence class:** OBSERVATION (documented features);
  CONSTRUCTION for UAI adoption/build decision.

### R-14 — Live2D Cubism (deformers & parameters)

- **Source:** Live2D manuals/tutorials:
  https://docs.live2d.com/en/cubism-editor-manual/deformer/
  https://docs.live2d.com/4.2/en/cubism-editor-manual/making-and-placement-of-warp-deformer/
  https://docs.live2d.com/en/cubism-editor-tutorials/deformer/
- **Date:** Living documentation; the warp-deformer page retrieved
  shows "Updated: 02/02/2023" and the deformer overview shows a
  later update stamp in search results. No single version date is
  claimed for Cubism as a whole here.
- **Method:** Layered illustration (ArtMeshes) deformed by
  parameters: warp deformers (Bézier-divided grids that deform
  contained meshes) and rotation deformers (rotate by specified
  angle), arranged in parent–child hierarchies; keyforms are set
  at parameter values and interpolated between. Manual warns that
  linear interpolation shrinks shapes under large rotation — use a
  rotation deformer when shape must be preserved.
- **Scope:** Expressive 2D (especially anime-style) characters that
  turn/tilt and emote from a flat drawing, commonly driven by
  face-tracking parameters or authored animation.
- **Limitations:** The rig is parameter/keyform authoring: quality
  depends entirely on layer separation and keyforms the artist
  made; unseen poses/expressions cannot be invented by the
  deformer system. Interpolation artefacts (shrinkage, protrusion
  beyond parent deformer) are documented failure modes. Editor/SDK
  use is under Live2D licence terms, which must be checked.
- **Relevance to UAI Stage 1:** Closest retrieved analogue to
  "flat drawn character, parameter-driven face/body" — directly
  relevant if UAI's character is a layered illustration rather
  than a bone-skinned sprite. CONSTRUCTION: UAI would need its own
  parameter set (cf. FACS, R-06), keyforms, and hierarchy rules,
  or adopt Cubism under its licence. HYPOTHESIS: parameter
  interpolation alone yields convincing acting — contradicted as
  a general claim by the manual's own interpolation warnings;
  timing/acting must be authored or generated on top.
- **Evidence class:** OBSERVATION (documented mechanism and
  warnings); CONSTRUCTION + HYPOTHESIS for UAI.

### R-15 — Rive (bones, meshes, state machines)

- **Source:** Vendor page retrieved in search:
  https://rive.app/use-cases/character-animation
  (official help/docs pages were referenced by secondary sources
  in search but not returned directly; no help.rive.app URL is
  claimed here).
- **Date:** Living product page; no single date claimed.
- **Method:** Editor for interactive animation: draw/import vector
  or raster art, rig with bones and meshes (with IK, auto-trace,
  auto-weights per vendor page), animate on timelines with a graph
  editor, and wire timelines into a State Machine that the host
  app drives at runtime (data binding). One .riv file holds art,
  rig, animations, and state machine; runtimes for web/mobile/
  game engines are described as open source under MIT with no
  royalties (vendor claim on the retrieved page).
- **Scope:** Interactive UI/character animation in apps, websites,
  and games, where runtime state decides which animation plays
  and how transitions blend.
- **Limitations:** Vendor page is a capability claim, not an
  independent evaluation of rig quality, performance, or licence
  scope for every component (editor vs runtimes differ). A state
  machine selects/blends authored timelines; it does not by itself
  generate acting, psychology, or novel motion.
- **Relevance to UAI Stage 1:** Reference for the *runtime control*
  layer UAI will need regardless of rig type: explicit states,
  transition conditions, blending, and host-driven inputs — as
  opposed to one linear timeline. CONSTRUCTION: UAI's state
  definitions (what states exist, what triggers them, blend
  rules) are UAI design work; Rive only shows one proven shape
  for that layer.
- **Evidence class:** OBSERVATION (vendor-documented features);
  CONSTRUCTION for UAI control layer.

---

## 8. Animation craft — principles

### R-16 — The twelve basic principles of animation (1981)

- **Source:** Frank Thomas & Ollie Johnston, *The Illusion of Life:
  Disney Animation* (1981), as summarised in:
  https://en.wikipedia.org/wiki/Twelve_basic_principles_of_animation
  (the book itself was not retrieved; claims here are limited to
  the principles list and standard glosses in the summary).
- **Date:** 1981 (based on Disney studio practice from the 1930s
  onward, per the summary).
- **Method:** Twelve craft principles: squash and stretch,
  anticipation, staging, straight-ahead action vs pose-to-pose,
  follow-through and overlapping action, slow in / slow out,
  arcs, secondary action, timing, exaggeration, solid drawing,
  appeal. Each names a way drawn movement gains weight, clarity,
  or believability (e.g. squash/stretch for weight/flexibility
  with volume preservation; anticipation prepares the audience;
  follow-through/overlap conveys inertia).
- **Scope:** Hand-drawn character animation originally; since
  applied across 3D, games, and other animated media as a working
  vocabulary.
- **Limitations:** Principles are guidelines distilled from
  practice, not physical laws or measurable guarantees; applying
  a named principle does not prove a given animation reads well,
  and several principles (staging, appeal, solid drawing) resist
  reduction to a numeric check. Amounts (how much squash, how long
  anticipation) are judgement calls per character/scene.
- **Relevance to UAI Stage 1:** Checklist/vocabulary for reviewing
  Stage 1 motion (does it anticipate? overlap? ease? follow arcs?)
  and for naming failures precisely instead of "looks wrong".
  INFERENCE for review use. HYPOTHESIS: encoding any principle as
  an automatic rule (e.g. fixed anticipation offset) improves the
  specific character — must be eye-tested per action; a rule that
  helps a jump may harm a shy glance.
- **Evidence class:** OBSERVATION (the principles as documented
  craft vocabulary); INFERENCE/HYPOTHESIS for UAI rules.

---

## 9. Motion prediction — baselines

### R-17 — Human motion prediction and the zero-velocity baseline (2017)

- **Source:** Martinez, Black & Romero, "On human motion prediction
  using recurrent neural networks" (arXiv:1705.02445, 6 May 2017),
  retrieved via:
  https://cleverbobo.github.io/file/hm.pdf
  with summary at https://peasant98.github.io/digest/1705.02445/
- **Date:** 2017.
- **Method:** Re-evaluates RNN motion predictors (ERD, LSTM-3LR,
  SRNN) on Human3.6M; shows a zero-velocity baseline (repeat the
  last observed pose) beats those models on short-term mean angle
  error for several actions because the models jump away from the
  conditioning pose. Then proposes a simpler residual seq2seq GRU:
  sampling-based loss (decoder consumes its own predictions in
  training, as at test time), residual connection (predict pose
  change/velocity, loss still in angle space), single-GRU
  architecture, multi-action training.
- **Scope:** Short-term (hundreds of ms) prediction of 3D human
  joint angles from motion-capture conditioning sequences;
  deterministic angle-error evaluation.
- **Limitations:** Deterministic short-horizon angle error is a
  narrow criterion: the authors themselves note best numbers do
  not give best long-term motion, aperiodic actions remain hard,
  and zero-velocity can still win there. Human3.6M mocap of real
  humans is not drawn-character acting; nothing here validates
  prediction for UAI's character, style, or phone.
- **Relevance to UAI Stage 1:** Methodological guardrail, not a
  component: any UAI motion predictor (learned or rule-based) must
  first beat trivial baselines — hold last pose (zero-velocity),
  constant-velocity extrapolation, and authored keyframe
  interpolation — on a pre-stated metric and horizon, with
  continuity at the first predicted frame checked explicitly.
  INFERENCE (evaluation discipline). HYPOTHESIS: a learned
  predictor beats those baselines for UAI's character — unproven
  until that comparison is run.
- **Evidence class:** VERIFIED within the paper's Human3.6M
  short-term evaluation; INFERENCE for UAI evaluation design.

---

## 10. Cross-cutting conclusions for Stage 1 (all INFERENCE unless noted)

1. **Rig machinery is established; acting is not.** Bones/meshes/
   constraints (R-13), deformers/parameters (R-14), and state
   machines (R-15) are proven *containers*. None of them supplies
   intention, psychology, or timing. Stage 1 credit must be split:
   container works ≠ character acts.
2. **Geometry solvers solve geometry.** FABRIK (R-01/R-02) and
   XPBD (R-04/R-05) can place joints and settle secondary motion;
   they do not decide where a hand *should* go or how hair *should*
   feel. Targets and compliance values are authored design.
3. **Vocabularies are not mappings.** FACS (R-06) names face
   movement; COCO/MediaPipe (R-10/R-11) name body points; SMPL
   (R-12) separates pose from shape. Each still requires a
   UAI-specific mapping onto the actual character artwork, proven
   by eye.
4. **JEPA is a programme, not a part.** R-07 is a proposal;
   R-08/R-09 are large-scale representation learners for image/
   video benchmarks. Borrowing the *idea* (predict state, not
   pixels) is a HYPOTHESIS; claiming JEPA capability at Stage 1
   would be a false claim on this evidence.
5. **Baselines before learning.** R-17 is the standing warning:
   beat hold-pose / constant-velocity / keyframe interpolation
   first, on a metric fixed in advance, or a "prediction" result
   means nothing.
6. **Craft review stays human.** R-16 gives names for what the eye
   judges; the owner's eye remains the Stage 1 judge for whether
   motion reads as the character. No entry in this register
   replaces that judgement.
7. **Licences are open checks, not assumptions.** Spine, Live2D,
   Rive, SMPL, and the FACS manual each carry their own terms
   (noted per entry). No entry here establishes a right to use
   any of them in UAI; that check is separate Stage 1 work.

## Source count

17 register entries (R-01–R-17), citing 28 distinct URLs, all copied
verbatim from web search results obtained 2026-12-17. Entries where
only secondary/summary sources were retrieved (R-03, R-08, R-09,
R-11, R-15, R-16) say so explicitly and make no primary-source URL
claim.

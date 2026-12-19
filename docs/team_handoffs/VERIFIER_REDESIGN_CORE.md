# Verifier redesign audit — melt / freeze / direction root causes
## What is proven, what is decoration, and the smallest falsifiable test for ONE core

Verifier role, independent of builder. Sources read: RACE44–53,
PREUNSEEN_LEARNING_LAYER, FEEDBACK_LOOP, ORGAN_FEEDBACK, ORGAN_VECTOR,
AIGRIM_LEARNING_CATEGORY (melting audit), IDENTITY-CONNECTION-AUDIT,
STATUS (race48–51 + organ-feedback), race48/49/50 results.json folds.
No downloads, no new run, no rescoring. All 5 loops are burned;
LOCO numbers below are validation, never pristine unseen.
Evidence labels: OBSERVED = measured in cited doc; INFERRED = verifier
conclusion; UNKNOWN = not established. Likeness UNKNOWN, owner eye
final and UNJUDGED throughout. Step3 free unseen acting FAIL stands.

Owner laws held in every recommendation below: forever-2D (screen
cells / rig parts on the 2D screen, no t/phase/identity dimension
smuggled back); warp seed own pixels only (never paint new identity);
identity/anatomy observer only, never a gate, selector, or dynamics
state; owner eye is the final verdict on acting/likeness; no downloads
(Q1–Q4 unanswered, silence is not yes).

---

## 1. Root causes — three separate failures, not one

### 1.1 Freeze — OBSERVED, mechanism proven three independent ways
- Loss optimum: on teacher targets, zero-motion MSE beats
  persistence-delta MSE ~2.5× every loop; optimal gain on last delta
  is negative (−0.04..−0.14, oscillation) (RACE44 freeze audit).
  Shrinking toward still is the MSE-rational move; anti-shrink
  λ=0.05 and fg weighting (32–41% of loss) cannot overcome it.
- Averaging: WTA K=6 best-of-k beats the MSE-mean control by
  1.47 MAE (24.46 vs 25.93) — conditional-mean averaging of
  multimodal futures was part of the freeze — yet best head is
  still shrunk (ratio 0.126) and loses to copy 22.13; kill
  criterion triggered (RACE45).
- Anti-freeze forcing unfreezes without direction: direction/
  magnitude loss ratio 0.56 vs MSE control 0.13, but direction
  cos 0.021 and MAE 29.05 vs copy 23.21 (RACE51); proxy-judge
  feedback spacing 0.126→2.82→4.23→1.35, warp 30.90
  (FEEDBACK_LOOP); organ scalar gain saturated to uniform ×1.278
  (ORGAN_FEEDBACK reviewer bounds); organ vector spacing
  0.126→0.400, cos −0.001 (ORGAN_VECTOR).
- INFERRED: freeze is not an owner law and not a missing
  "stay-still" rule (RACE44 audit; race33 hold gate froze by
  design at ratio 0.006 and is the closest written rule).
  Freeze = rewarded laziness of the objective on excursion-
  and-return data (see §1.3) + no connected drive. Any core
  whose training/selection signal is pixel/delta MAE alone will
  re-derive freeze. MAE must never be the sole bar.

### 1.2 Melt — OBSERVED, ranked causes; folding is refuted
- Oracle rig-flow Jacobian is healthy (det p5 ~0.80–0.87,
  p95 ~1.12–1.17, fold fraction 0.0) yet oracle warp MAE is
  20.17 (AIGRIM_LEARNING_CATEGORY melting audit). Melt is NOT
  mainly folding/stretching of a correct flow.
- Ranked causes (OBSERVED→INFERRED in source, verifier agrees):
  1. Wrong predicted direction drags own pixels to wrong places
     = smear the eye reads as melting (cos ≈ 0, §1.3).
  2. Coarse 15×15 flow grid, 32px cells bilinear-upsampled to
     480: face/hands below cell size cannot move as units;
     boundaries blend. Oracle MAE 20.17 despite healthy Jacobian
     proves representation coarseness alone costs this much.
  3. Occlusion: warp cannot create newly-visible pixels;
     border-replicate stretches edge pixels.
  4. Repeated resampling in rollout compounds blur.
- Amplifiers OBSERVED: feedback gain overshoot (owner label
  "third panel melted", spacing up to 4.23); identity-as-state
  conflation race31 (identity offset norm ~8× seed velocity;
  moves her, destroys her, panel MAE 37.90 —
  IDENTITY-CONNECTION-AUDIT). Damped organ feedback avoided
  melt (boundary excess −0.0075) only by under-correcting
  (spacing 0.192) — melt-avoidance by near-freeze is not a fix.
- INFERRED: melt and freeze are the two ends of one dial
  (amount of wrong-direction warp). Turning amount up without
  direction trades freeze for melt. This is why every
  amount-only fix (loss, gain, judge, organ vector) has failed
  the same way. A core must supply direction as structure, or
  it will oscillate between the two failures.

### 1.3 Direction — OBSERVED near chance for every learned predictor
Direction cos (magnitude-weighted where stated): race44 −0.099,
race45 best head −0.027, race46 trace spacing corr +0.216 but
MAE worse and shuffled-time beats trace on MAE, race51 0.021
vs shuffled 0.008, race52 learned arms 0.012–0.044 vs
persistence 0.129, race53 integrated 0.034 vs persistence
0.129, pre-unseen combined 0.0010 vs persistence rollout
0.0186 / one-step 0.0724, feedback best 0.0077, organ
feedback 0.0025 (≈ amount-matched generic 0.0026, below
shuffled p95), organ vector −0.0010 (shuffled p95 0.0374).
- OBSERVED: persistence (continue last delta) is repeatedly
  the best direction signal available, and it is weak
  (one-step cos 0.07–0.13). No learned arm beats it honestly
  in rollout. Selector failure compounds it: race45 top_head
  27.47 worse than race44 control — the model cannot tell
  which of its own futures is right unseen.
- OBSERVED excursion-and-return (RACE49 biomechanics):
  actual COM path 37.82 vs seed→goal straight path 4.23
  (~9×), because goal endpoint sits near seed. Acting amount
  lives in the excursion, not the displacement. This single
  observation explains freeze (endpoint ≈ seed ⇒ copy wins
  MAE), spacing-ratio pinning (0.0807 for every progress arm),
  and why direction must be a path, not a vector to a goal.
- INFERRED: direction knowledge is not recoverable by
  regression from 4 training loops (race45 kill criterion,
  confirmed by races46–53 + pre-unseen + three feedback
  rounds). This is a data/structure bound, not an architecture
  tweak queue. Claims otherwise are false confidence.

---

## 2. Candidate cores — challenged one by one

### 2.1 Chunk retrieval / motion graph (race50) — strongest, still not proven as acting
OBSERVED (RACE50, Exam B mechanism PASS B1–B7): composing 4 real
rig excursion chunks (beam search, position-continuous, replay
forbidden, distinct source segments 3.35/4) restores amount:
spacing ratio 0.6754 (race49 grammar 0.0807), COM path ratio
0.7864, intention distance 1.0233 vs shuffled 1.9851 vs
mean_path 2.0100, seam ratio 0.8836, joint violations 0.
Refutation attempts (verifier):
- The query descriptor was computed from the held whole rig
  path (declared director-intention proxy). Intention adherence
  therefore proves "retrieval matches a summary of the answer",
  NOT "owner words → correct acting". The mapping owner
  intention → descriptor space is untested. This is the largest
  unproven link, and it is exactly where decoration hides.
- whole_nn (single nearest whole path = replay) beats graph on
  intention distance (0.9356 vs 1.0233) and amount ratios.
  Graph buys novelty (min library RMSE 0.8856 vs 0.0) at
  adherence cost. Composition itself is not yet proven better
  than replay for acting quality — only more novel.
- Shuffled-intention graph amount ratios (spacing 0.8827,
  COM 1.0933) sit closer to 1 than true graph. Amount alone
  does not separate intention; only adherence does, under the
  leaked-proxy query above.
- Milestone fold weak (spacing 0.3499, COM 0.4168, intention
  1.872), waking spacing 0.4618 below bar individually: library
  sparsity at 5 loops is real. Warp MAE diagnostic 25.03 loses
  to copy 23.21; spacing corr −0.027. Held direction is NOT
  predicted; step3 FAIL intact. Owner eye UNJUDGED.
Verdict: PROVEN as amount-restoring, non-averaging composition
mechanism under proxy intention. NOT PROVEN as owner-directed
acting. It is the only candidate whose failure modes are
bounded and whose controls (shuffled / mean / replay) actually
separate. Candidate for the one test in §4.

### 2.2 Rig excursion-return (race47 rig + race49 finding) — proven observation, not a mechanism
OBSERVED: K=12 screen-part rig is observable — flow residual
RMSE 3.03 vs global 4.77 vs shuffled-part 4.34, reconstruction
warp 20.16 vs copy 23.21, ~8% above raw-flow oracle, in every
fold (RACE47 B1–B5, B7 PASS). Excursion-and-return OBSERVED
(RACE49, §1.3). Anatomy UNKNOWN — parts are screen regions.
Refutation: observability ≠ predictability. Rig moves the
problem from 225-cell flow to 48-dim joint space; predicting
rig trajectories unseen is the same open problem. Phase as
defined is decoration (phase-bin RMSE 0.8299 = shuffled-phase
0.8297; kill triggered, correctly dropped in race48).
Secondary lag: actual corr 0.71, single-clock arms 1.0 by
construction — per-part lag is unmodelled in every arm so far.
Verdict: rig state + excursion-return are PROVEN state/
structure to build on. They supply no direction by themselves.
Any core not expressed in excursion paths is refuted in
advance by race49's pinning argument.

### 2.3 Goal-conditioned (race48/49) — direction real, acting absent
OBSERVED: true goal beats copy (linear_goal 22.20, dmp_goal
22.81 vs copy 23.21) and wrong goal is much worse (shuffled
24.31) — first clean shuffled-direction separation, because
direction is given as structure (RACE48 B1/B2 PASS).
Refutation: DMP forcing is decoration (hurts vs spring
22.36; linear interpolation beats both — forcing averaged
over segments is MSE averaging again in shape space).
Spacing ratio 0.28 (DMP) / 0.0807 (all progress arms): spring
arrives early then sits still — freeze in a new form. Retrieved
timing grammar is real but tiny (grammar 22.124 < linear
22.197 < mean 22.217 < shuffled 22.226; ~0.3% of MAE; waking
fold loses to every arm; spacing corr worse than linear).
Goal keyframe is declared extra information: without it the
direction problem returns untouched, and an owner-supplied
goal keyframe is a heavy burden / not how acting is directed.
Verdict: PROVEN that supplied direction-as-structure works and
hallucinated direction does not. NOT a standalone core:
endpoint goals cannot create excursion amount (mathematically
pinned). Goal may serve as a constraint inside a path core,
never as the path.

### 2.4 Direction labels / data — the honest bottleneck, currently empty
OBSERVED: no owner direction labels exist in the record.
Laban features are declared proxies from seed+goal / held path,
not certification and not owner words. Fear vector is a
seed-motion proxy, not felt fear; its correspondence is tiny
in race51 (beats pure shuffled) and NOT established in
pre-unseen (shuffled-fear p95 beats main on spacing corr,
gate corr, cos). Intention channels race45: true beats
shuffled narrowly, both worse than plain WTA. Proxy judge
AUROC 0.780 vs shuffled p95 0.772 — thin, and its features
contain no direction-vs-intention signal (FEEDBACK_LOOP).
Organ discrimination AUROC 0.721 < 0.80 bar, and per-section
sense = amount-matched generic (kill, ORGAN_FEEDBACK);
unsaturated vector still cos ≈ 0 (ORGAN_VECTOR kill).
Refutation of "just add labels to the regressor": races44–53
show the regressor cannot use direction signal at n=4 loops
even when present (selector failure, persistence ceiling).
Labels poured into regression would be decoration. Labels are
only falsifiable where they select/compose real paths or
judge blind outputs — i.e. inside §2.1, judged by owner eye.
Verdict: acting data under Q1–Q4 remains the unlock for
unseen prediction; it is UNAVAILABLE without owner ruling and
must not be simulated by proxies. The only label source
available now, with no downloads, is the owner judging a
small capped set of generated sections (direction / timing /
fear / body-part), which every feedback round independently
named as the missing label type.

### 2.5 Decoration inventory (do not rebuild on these)
Phase bins (race47, shuffled = phase); DMP forcing (race48);
progress-only grammar as acting (race49, B5/B6 FAIL);
fear/clock correspondence as established (race51 tiny,
pre-unseen K2 kill); CFHM neighbour edges (AUROC 0.7658 =
shuffled-edges p95 0.7666; signal is self-history/fragility);
MAF psi separability (swapped psi changes nothing, oracle psi
gains 0.0026 MAE — permanent-bound candidate at n=4);
LHE ledger/EIG as calibration (coverage 0.70 vs nominal 0.88,
wide intervals, diagnostic only); JEPA trust (inert 1.0 /
report-only); executive inward vector (exactly zero, seed
pivots at origin — owned bug); organ per-section direction
sense (equals generic gain / shuffled, two kills); snapshot
ministries as MAE improvement (hurt vs raw; timing corr
+0.216 is the only real channel); Aigrim consolidation as
acting knowledge (weight-space structure real — taskvec beats
pooled and shuffled weights — direction still chance;
consolidation ≠ acting, its own stated limit); golden ratio
(falsified, median ratio 1.118, phi best 0/5).
Real but weak, keep only as observers: CFHM timing AUROC,
snapshot spacing-rhythm corr, WTA anti-averaging, retrieval >
averaging > wrong-intention ordering, rig observability,
2D-layout use (shuffled screen +2.69 MAE race44, again race45).

---

## 3. The ONE core worth testing

**Intention-conditioned composition of real excursion chunks in
rig space, directed by owner words mapped to descriptor space
BEFORE any output is seen, judged blind by owner eye.**
Rationale: it is the only core that (a) supplies direction as
structure instead of hallucinating it (§2.3 lesson), (b) carries
excursion amount in the path itself (§2.2/race49 pinning),
(c) avoids averaging (§1.1, race45/48/49 ordering), and
(d) has controls that separate (shuffled intention, mean path,
replay). Its unproven link is precisely owner-words → descriptor
→ acting quality (§2.1). The test below attacks only that link.
It does NOT test unseen prediction; Exam B generation only.
Step3 FAIL, likeness UNKNOWN until owner judges.

Explicitly not chosen: goal-conditioned alone (pinned, §2.3),
regression + labels (refuted §2.4), organ feedback round 4
(two kills), finer flow grid first (melt cause #2, but fixing
resolution while direction is wrong only melts in higher
fidelity; revisit after direction core passes or dies).

---

## 4. Smallest falsifiable test (pre-register before any generation)

### 4.1 Setup, burden-capped
- Library: existing 5 loops only, race47 rig K=12, race50 chunk
  library (4 chunks/segment, beam composition, replay forbidden
  for graph arm). No downloads, no new capture, forever-2D,
  warp seed own pixels only, identity observer-only reporting.
- Owner gives 4 short intention prompts in own words for moments
  he wants to see (e.g. of the kind: hears her name /
  startle-shy-settle — owner chooses actual words). 4 is the cap;
  one sitting; he may stop after any prompt (stop is final,
  partial result reported as partial, never completed by proxy).
- BEFORE generation, builder writes the word→descriptor mapping
  table (target descriptor ranges per prompt, derived only from
  library segment descriptors + prompt words, never from held
  future), hashes it, and shows owner the plain-English mapping
  ("for prompt X I will aim for: quick small shrink then settle"
  style) for confirm/amend. Mapping confirmed = frozen. Any
  later mapping change = new protocol, old result kept.
- Seed: one seed panel per prompt, chosen by owner or fixed
  pre-registered anchor; same seed for all arms of that prompt.

### 4.2 Arms per prompt (anonymised, order shuffled, blind)
A. graph_owner — motion graph composed to owner-mapped descriptor.
B. graph_shuffled — same graph, farthest-intention descriptor
   (wrong-direction falsifier; amount-matched by construction
   of real chunks).
C. whole_nn — single nearest whole path to owner descriptor
   (replay control: is composition better than replay?).
D. mean_path — averaged path to owner descriptor (averaging
   control; expected freeze/shrink).
Copy/freeze shown once as labelled reference only, not ranked.
16 short videos total (4 prompts × 4 arms), 60f, same format as
race50 video. Owner ranks A–D per prompt for "matches my prompt"
and separately flags melt / likeness break per video (yes/no).
Owner never sees arm names, descriptors, or metrics first.

### 4.3 Bars (all pre-registered; PASS = all of B1–B4)
- B1 Direction/intention (owner eye, primary): graph_owner
  ranked above graph_shuffled in ≥3/4 prompts AND ranked #1
  in ≥2/4. (Chance of ≥3/4 pairwise wins by coin flip = 31%;
  combined with #1-in-≥2/4 of 4 arms this is a small-sample
  screen, declared as such — PASS earns a larger owner-labelled
  round, not an acting claim.)
- B2 Composition > replay: graph_owner ranked ≥ whole_nn in
  ≥3/4 prompts. If whole_nn wins, composition is decoration
  and the honest core is retrieval/replay, with its novelty
  bound stated.
- B3 No melt/likeness break: owner melt flag on graph_owner
  in ≤1/4 prompts, and no likeness-break flag attributable to
  warp (identity observer metrics reported alongside, never
  used to select or override owner flags).
- B4 Quantitative sanity (reported, gate only against
  degenerate amount): graph_owner spacing ratio and COM path
  ratio each in [0.4, 1.6] on ≥3/4 prompts; seam ratio ≤1.2;
  distinct source segments ≥3 per composition; intention
  distance to owner-mapped target < graph_shuffled distance
  on ≥3/4. Warp MAE vs any held future is NOT a bar (Exam B);
  if computed, diagnostic only, never rescue.
- Leakage checks: future-perturbation bitwise (generation takes
  seed + frozen descriptor only); mapping hash timestamped
  before generation; arm anonymisation seed recorded, revealed
  only after owner rankings are recorded verbatim.

### 4.4 Kill criteria (any one kills the core as stated)
- K1 graph_shuffled ≥ graph_owner on B1 → owner-words→descriptor
  mapping carries no direction; intention conditioning is
  decoration at this library size. Stop; do not retune mapping
  on these prompts and re-claim (burned).
- K2 whole_nn beats graph_owner on B2 → composition adds
  nothing over replay; kill graph claim, keep retrieval bound.
- K3 melt/likeness flags fail B3 → chunk composition in coarse
  rig warp melts her at acting amount; direction core cannot
  be judged until warp resolution/occlusion is addressed as
  its own pre-registered step (own pixels only).
- K4 B4 amount/seam fails → library sparsity bound (cf.
  milestone fold) dominates; more acting data (Q1–Q4 ruling)
  is the only honest next step, not beam/cost tuning.
On kill: FAIL kept, no rescue, no prompt rewording rerun.
On PASS: claim ceiling is exactly "owner-directed Exam B
composition matched owner prompts blind, 4 prompts, existing
library" — earns owner-labelled direction dataset design
(small capped sections) and/or Q1–Q4 decision. Never unseen
acting, never likeness beyond owner's own flags, never final UAI.

### 4.5 What this test cannot prove (declared in advance)
Unseen prediction (no held future is predicted); generalisation
beyond 5-loop library (milestone/waking sparsity stands);
per-part secondary lag correctness (unmodelled, observer only);
fear as felt state (descriptor proxy only); identity/likeness
beyond owner flags on these 16 videos.

---

## 5. Verifier bottom line
Freeze is the objective's rational answer to excursion-return
data; melt is wrong-direction warp at amount, amplified by
32px cells; direction is near chance in every learned predictor
and persistence is the weak ceiling. Goal-as-structure and
whole-path composition are the only mechanisms whose shuffled
controls cleanly lose, and only composition carries excursion
amount. Everything else named in §2.5 is decoration or observer-
only and must stay out of integration claims. The single
unproven link that decides whether a redesign core exists at
all — owner words → descriptor → blind-judged acting — is
testable now, small, with no downloads, under owner laws.
Run §4 exactly as pre-registered, or do not run it; a tuned
rerun on burned prompts would be the false-confidence pattern
races44–53 were kept honest to avoid.

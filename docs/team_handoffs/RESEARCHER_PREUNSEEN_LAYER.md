# RESEARCHER handoff — NEW learning layer BEFORE unseen exam
# Seen/validation only. No acting-data downloads (Q1–Q4 unanswered).

Role: RESEARCHER (OPC-style team mechanism only: separate roles,
bounded contracts, handoff files, gates). No untrusted OPC code
installed or run. Date: 2026-12-19.
Sources read: docs/ORGANS_INTEGRATION_PLAN.md, RACE51.md, RACE52.md,
RACE53.md, AIGRIM_LEARNING_CATEGORY.md, MAF_LHE_ORGANS.md,
CFHM_ORGAN.md, UAI_VS_LIVING_BEING.md, GOLDEN_RATIO.md,
NEURON_ATTACHMENT_AUDIT_RACE44-50_FULLSTACK.md; local code/packages
inspected (not run as new claims): ~/workspace/aigrim-uai-fork
(src/aigrim.js, python/aigrim.py), trilogy venv packages cfhm 0.1.0 /
maf 1.1.1 / lhe 0.1.1 (module layout), src/uai/aigrim_learn/,
src/uai/race53/. Evidence labels: OBSERVED / INFERRED / UNKNOWN.

## 1. Diagnosis the layer must answer (OBSERVED)

- Race51: fear-FiLM + camera-clock gate + direction/magnitude loss
  unfreezes (spacing ratio 0.56 vs MSE 0.13) and beats pure shuffled,
  but direction cos 0.021 (near chance), spacing corr 0.039, warp
  MAE 29.05 loses to copy 23.21. Moving bravely, wrong direction.
- Race52: Aigrim taskvec 0.767 best learned arm, soup/taskvec beat
  shuffled weights, but freeze 0.641 wins MAE, direction cos 0.020
  vs persistence 0.129.
- Race53: organs integrated LOCO = FAIL kept, kill triggered.
  Integrated MAE 0.6920 = shuffled_edges 0.6918 = shuffled_psi
  0.6920; freeze 0.6407 wins; direction cos 0.0339 vs persistence
  0.1288; rollout spacing ratio 0.0909 (one-step ridge shrinks,
  rollout freezes). Real signals inside the FAIL: CFHM event
  AUROC 0.7183 > shuffled; LHE coverage 0.6, EIG gain 0.0273 >
  random 0.0191 (tiny). Design flaw owned: shuffled-psi control
  near-identical by construction (mean residual ~0).
- Owner models of the gap: fear exists but body-part response
  wrong; photo = identity/pose, video = direction/timing; jiggle
  disconnected from neurons; no acting-time/camera-clock
  hold-snap; golden ratio FALSIFIED (median spacing ratio 1.118,
  phi best 0/5, shuffling moves ratios *toward* phi — forcing phi
  would make motion jumpier); living being cannot replicate 100%
  but performs from inside, UAI replicates seen near-100% but
  performance weak (core inversion, UAI_VS_LIVING_BEING.md).
- Attachment audit: neurons drive warp in races44–46; races47–50
  have no neurons (rig/DMP/retrieval/graph); fullstack plan/JEPA/
  observers are report-only, pixels copied. Jiggle/spring sway is
  not neuron acting wherever it appears.

INFERRED root cause of races51–53 shape: each organ was attached
mechanically and sent straight to the LOCO unseen exam before it
had (a) learned its own single job on seen material, (b) passed a
non-degenerate shuffled/masked control for that job, and (c) been
checked in rollout (not only one-step). The unseen exam was asked
to do three jobs at once — teach, validate, and judge — with
4 training loops. It can only judge. That is the missing layer.

## 2. The NEW layer: Seen-Loop Rehearsal & Attachment Validation

Name (working): **REHEARSAL layer** — sits between TRACE/rig
measurement and any unseen exam. Living analog (INFERRED):
play + proprioceptive rehearsal + sleep consolidation before
performance; a being does not meet a novel situation with organs
that have never been exercised separately. UAI today has record
organs (eye, trace memory, replication) without rehearsal organs.

Hard boundary: REHEARSAL uses seen loops and within-loop
validation splits ONLY (temporal segments held out inside a seen
loop, leave-one-segment-out, perturbation recovery). It produces
no unseen claim, consumes no LOCO fold, downloads nothing.
Q1–Q4 remain unanswered; silence is not yes.

### Connection map

```
PHOTO channel (static, frozen)          VIDEO channel (dynamic)
identity/pose anchors, seed panel  ─┐   TRACE S_t, rig K=12 deltas
identity observer (report only)     │   spacing/holds/beats (empirical,
likeness UNKNOWN, never direction   │   NOT phi), part-event series
                                    │            │
                                    │   ┌────────▼─────────────────┐
                                    │   │ REHEARSAL layer (NEW)    │
                                    │   │ each organ: own seen-task│
                                    │   │ own target, own control, │
                                    │   │ own kill criterion       │
                                    │   │                          │
                                    │   │ CFHM  which/when parts   │
                                    │   │ LHE   commit/where-look  │
                                    │   │ MAF   law vs loop memory │
                                    │   │ Aigrim consolidate (sleep)│
                                    │   │ Fear/clock body+timing   │
                                    │   │ Proprioception/efference │
                                    │   │ Jiggle: labelled physics,│
                                    │   │   ablatable, never acting│
                                    │   └────────┬─────────────────┘
                                    │     gates G0–G5 (sec.4)
                                    │            │ pass only
                                    ▼            ▼
                         warp OWN seed pixels (identity preserved
                         by construction, melting audited)
                                    │
                         ONLY THEN: pre-registered LOCO unseen
                         exam / Exam B owner moment / owner eye
```

Channel law (owner photo/video distinction, made structural):
photo supplies identity/pose and the pixels to warp; it must
never supply direction or timing. Video supplies direction/
timing/event structure; it must never repaint identity. Any
organ mixing the channels (e.g. identity descriptor driving
delta, pose proxy claiming identity — `identity_gate =
not_established_by_pose`) fails gate G0.

## 3. What each repo organ contributes — and its rehearsal job

| Organ (local source) | Real core (OBSERVED) | Rehearsal job (seen only) | Must NOT be claimed |
|---|---|---|---|
| CFHM `cfhm 0.1.0` (model/worlds/metrics) | Typed-edge contagion hazard, fragility MLP, decay taps 0.5/0.8/0.95, self-history suppression, do-mask; shipped as negative-result artifact (transmission stayed near init at home) | Which/when: predict part-event onset per rig part from neighbours' event history. Race53 AUROC 0.718 is the one organ signal already above shuffled — rehearse it to calibration: fragility = per-part shy baseline, taps = part clocks (fast startle/slow blush/hair), suppression = refractory | Direction, magnitude, acting. Transmission learnability at n=5 until amplitudes move off init AND beat shuffled edges on validation |
| LHE `lhe 0.1.1` (engine/families/acquisition) | Ledger commitment before observation, BIC family weights, exact EIG, mixture sigma; metadata: inconclusive active-learning result, 1-D closed 4-family world | Commit/where-look: ledger-commit interval predictions for held *segments* of seen loops; EIG picks which segment/moment discriminates acting families (hold-snap / excursion-return / freeze / graph-chunk). Calibrate coverage to nominal before any LOCO use | Curiosity = drive; EIG tiny gain (0.0273 vs 0.0191) = proven selection; families = discovered laws |
| MAF `maf 1.1.1` (model/worlds/metrics) | phi·beta mechanism + phi·(U psi_env) rank-2 artifact, do-mask excludes artifact, psi-only adapt(); needs many envs + interventional data (20 envs at home) | Law vs memory: on seen loops, test separability — mechanism-only (psi masked) vs full vs psi-swapped-across-loops with a *non-degenerate* control (fix race53 flaw: swap whole psi vectors / sign-flip, never mean-residual shuffle). If beta channel is dead at n=5, record permanent bound, do not integrate | Acting law separated; psi = style understood; identifiability at 4–5 loops |
| Aigrim fork + `src/uai/aigrim_learn/` | Deterministic rng, analytic-grad MLP/DeltaMLP, WeightSpace taskVector/merge/safeApply tiers; CNN/WebGPU/GPT-2 claims cosmetic, not ported | Consolidation (sleep): per-situation specialists (fear/clock situations from race51 arms) trained on seen segments, taskvec-blended at safeApply half-strength (race52: best learned arm), validated on held segments of same loops. Soup vs shuffled-weights control retained | Knowledge creation (Aigrim limits() itself denies it); consolidation = generalisation to unseen |
| Fear/clock (race51 GRU+FiLM+gate) | Fear proxy from seed motion only (inward/downward/shrink/speed), gate g in (0,2) supervised by spacing/median; beats shuffled, direction near chance | Body+timing rehearsal: fear level -> per-part response agreement on seen segments; gate -> hold/snap spacing corr on seen segments. Decompose score: direction cos, spacing ratio, spacing corr reported separately, never MAE alone (freeze trap) | Felt fear; shy body understood; gate separation 0.957/0.977 = clock learned |
| Proprioception / efference copy (MISSING organ, UAI_VS_LIVING_BEING #3) | Not present; rig parts are screen clusters, anatomy UNKNOWN (race47) | NEW rehearsal-only organ: predict own next rig state from own issued delta, compare, correct under injected perturbation on seen loops. This is the closed loop a living body has and UAI lacks; rehearsal is where it can be built without unseen data | Body ownership, anatomy, feeling |
| Jiggle / secondary physics (races8–14, 34, 48 DMP) | Spring/sway follow-through; audit: not neuron acting, absent races44–47/49/50 | Labelled physics channel only: hair/cloth follow with own ablation switch; its contribution measured and subtracted before any neuron-acting score | Acting, intention, neuron attachment |
| Empirical timing (GOLDEN_RATIO.md) | Smooth successive spacing ratio ~1.08–1.22, centred breakdowns (0.50), situation-specific holds/beats; phi falsified | Timing prior for clock rehearsal: fit per-situation hold/beat/spacing distributions from seen loops | Any phi/golden-section mechanism, in either direction |

Similar/opposite, carried into the layer (INFERRED): living
rehearsal is felt (proprioception, drive, sleep); UAI rehearsal
is ledgered (LHE commits, MAF masks, Aigrim merges offline).
Same function — organs exercised before performance — opposite
source. The layer does not close the inversion; it stops the
unseen exam from being misused as the rehearsal room.

## 4. Gates — unseen exam is locked until all pass

- **G0 Attachment/channel audit** (verifier role): static trace
  neuron->delta->warp for every organ in the chain; no
  report-only organ in the causal path; photo/video channels
  unmixed; jiggle labelled + ablatable. Fail = organ is beside
  the system, not in it (the shared Aigrim/UAI/trilogy disease).
- **G1 Each organ beats its own control on seen-validation:**
  CFHM AUROC > shuffled-edges and > fragility-only; LHE EIG >
  random at equal budget AND coverage near nominal; MAF
  mechanism-only > psi-swapped (non-degenerate control); Aigrim
  taskvec > shuffled-weights and > pooled on held segments;
  fear/clock > shuffled-fear/gate on part-agreement + spacing
  corr. Any organ failing stays out of integration — recorded,
  not silently carried (race53 lesson).
- **G2 Combined beats the laziness baselines on the right
  metrics:** direction cos > persistence on held segments (not
  merely > 0 / > shuffled), spacing ratio in [0.5, 1.5],
  spacing corr > pre-registered floor. Warp MAE reported but
  never sufficient — freeze winning MAE is expected and is not
  a pass or a fail by itself.
- **G3 Rollout, not one-step:** multi-step rollout on seen
  loops must not collapse (spacing ratio floor pre-registered;
  race53's 0.0909 would fail here before any LOCO run).
  Melting audit attached: wrong-direction smear vs coarse
  15x15 flow vs occlusion vs resampling blur, per
  AIGRIM_LEARNING_CATEGORY.md ranking.
- **G4 Ledger honesty:** LHE commitments for validation
  segments made before scoring, coverage scored, misses kept.
  Uncertainty dishonest (coverage << nominal) = stop.
- **G5 Owner eye, Exam B form:** owner-chosen moment, fear/clock
  as director controls, judged by eye on seen material.
  Likeness remains UNKNOWN until owner rules; builder eye is
  not a verdict.

Only after G0–G5: a pre-registered LOCO unseen exam (protocol
hash before scoring, bars fixed first, scored set burned after)
or acting-data decision under Q1–Q4. Rehearsal success predicts
nothing about unseen by itself — it only earns the right to ask.

## 5. Falsifiable bars / controls (pre-register before building)

1. CFHM: validation event AUROC >= race53's 0.718 level and
   > shuffled-edges by pre-set margin; kill if transmission
   amplitudes stay at init (CFHM's own negative result).
2. LHE: coverage within pre-set band of nominal; EIG entropy
   reduction > random, same budget; kill if EIG = random.
3. MAF: mechanism-only direction cos > psi-swapped control;
   kill/bound if beta dead — declare law not separable at n=5.
4. Aigrim: taskvec held-segment MAE < pooled and < shuffled
   weights; kill if soup again loses to persistence on direction.
5. Fear/clock: spacing corr > 0.3 on validation (race51 LOCO
   was 0.039 — rehearsal must show the signal exists seen-side
   before unseen is asked); shuffled fear must degrade it.
6. Proprioception: perturbation recovery beats open loop;
   kill if correction = decoration.
7. Controls mandatory in every arm set: freeze, persistence,
   copy, oracle-rig ceiling, pure shuffled (structure destroyed,
   statistics kept), organ-masked. No control may be
   near-identical by construction — verifier checks control
   degeneracy before scoring (race53 psi flaw).

## 6. What must NOT be claimed (bounds, all standing)

- No unseen acting, Step3 FAIL unchanged; rehearsal is seen-only.
- No likeness/identity claim; owner eye final, anatomy UNKNOWN.
- No felt fear, drive, body ownership, social audience model.
- No golden-ratio mechanism. No jiggle-as-acting. No
  fullstack-generates-acting. No Aigrim/MAF/LHE/CFHM home-regime
  claim transferred (scalar/closed-world/negative-result bounds
  travel with each organ).
- No acting-data download, capture burden, or Q1–Q4 answer
  implied. No integration success from mechanical attachment.
- Freeze winning MAE never reported as acting quality, in
  either direction.

## 7. Team contracts (OPC mechanism only)

- RESEARCHER (this file): connection map, organ jobs, bars.
  Output = this handoff. No code, no scoring.
- VERIFIER: G0 attachment/channel audit + control-degeneracy
  check + pitfall audit against races51–53 flaws, before builder
  scores anything. Output = audit handoff file.
- BUILDER: smallest rehearsal implementation, seen/validation
  splits only, protocol hash pre-registered, deviations reported.
- COORDINATOR: gates G0–G5 in order; unseen exam stays locked
  until gates pass or owner rules otherwise in his own words.

Next honest step: verifier audit of this map, then builder
protocol for G1 organ-by-organ rehearsal — CFHM first (only
organ already above its shuffled control), fear/clock spacing
corr second (owner's camera-clock observation, cheapest falsifier).

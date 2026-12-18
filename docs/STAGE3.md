# UAI Stage 3 — modules separately (2026-12-17)

Evidence classes per owner rulebook. **UAI general animation intelligence is
NOT created, NOT verified, NOT claimed.** Stage 3 = nine separately tested
modules in `src/uai/stage3/`, pure Python stdlib, CPU deterministic except one
small learned component with exact parameter count. Results:
`examples/stage3/stage3_results.json` via
`PYTHONPATH=src python3 -m uai.stage3.run_experiments --out examples/stage3`.
Tests: 45 total (22 Stage 2 + 23 Stage 3), all OK.

| Module | Implementation | Evidence / bound |
|---|---|---|
| anatomy.py | Construction sheet (5 views, head-unit proportions, costume constancy, legs/loafers non-canon), 2 hands × 5 fingers × phalanges, 6 hand presets, countable gate: joint limits, bone lengths, finger count/curl/segment elongation/merged fingertips/thumb opposition, hidden hands fail, costume drift. Expression unlocked only at 0 errors. | IMPLEMENTATION. Structured-pose gate only; painted-image anatomy NOT verified. Gate caught its own preset merged-finger defects during development (fixed in representation, bar not lowered). |
| motion.py | Representation experiment + ridge predictor (below). | EXPERIMENTAL EVIDENCE, synthetic only. |
| temporal.py | Frame-locked timing chart (anticipation/action/hold/settle), spacing/hold/snap analysis, variable-fps resample, overlap scheduling, rhythm quantize. | IMPLEMENTATION/CONSTRUCTION. |
| physics.py | Projectile gravity/bounce/friction, verlet hair chain (max segment error 1.37e-4), volume-preserving squash (area=1), balance check. Stylised gravity explicitly flagged `mode=stylised`. | IMPLEMENTATION. Toy physics, not a simulation engine. |
| identity.py | Anchor descriptor profile separate from pose; proportion/costume drift; separation experiment: same identity/different pose PASS, different identity/same pose FAIL. | EXPERIMENTAL EVIDENCE (descriptor synthetic). Painted likeness = owner eye only. |
| creative.py | Compound sequencing (`then`/`while`), compound scene build, local edit preserving outside-segment keyframes exactly, capacitor plan (charge/capacity/delay/primary leak/expression cap; self changes delay+leak, not only volume; secondary cap respected). | IMPLEMENTATION + CONSTRUCTION (R0 variables). Keyword parsing, not language understanding. |
| correction.py | Evaluator→correction loop: clamp joint limits, midpoint insertion for continuity, re-evaluate, bounded iterations, refuses to invent identity anchors. Broken wave (elbow 999°) corrected to 8/8. | IMPLEMENTATION. Fixes structure, not identity/feeling/art. |
| memory.py | Controlled store: provenance labels, INFERRED never canon, unverified single instruction never permanent, anchors survive forgetting, contradiction surfaced not averaged, held-out-wording correction recall. | EXPERIMENTAL EVIDENCE (store mechanics). Human-like memory NOT claimed. |
| executive.py | Task routing, validated-result cache, coarse-to-fine screening (coarse pass never a claim), selective-evaluation experiment. | EXPERIMENTAL EVIDENCE (planted violation). |

## Motion representation experiment (synthetic, budget 8)
Sparse keyframe (8 points) vs Fourier (4 complex coeffs/dim) vs polynomial
(deg 3), 8 seeds/family. Sparse keyframe won all four families:
linear MSE 2.4e-32, sine 0.00569, arc 3.66e-5, hold_step 0.00661
(Fourier 0.171/0.0431/0.0383/0.0184 — non-periodic ramps disadvantage it;
polynomial 1.9e-16/0.0762/7.39e-5/0.0148). Negative control: shuffled sine
Fourier MSE 0.154 vs ordered 0.0397. Bound: synthetic trajectories only;
winner is budget/family dependent, no real-motion claim.

## Learned component (parameter integrity)
Ridge autoregression, window 4: **trainable 18, non-trainable 0, total 18,
imported 0** (exact from instantiated weights). Trained synthetic sine/arc
seeds 200–215; tested disjoint seeds 300–307 all families vs persistence and
linear extrapolation. Beats BOTH baselines only on sine (2.80e-7 vs 1.20e-4
linear) and arc (2.46e-7 vs 7.22e-7); loses on linear and hold_step.
Claim is exactly that bounded result — not motion intelligence, not JEPA.

## Adaptive computation (quality-adjusted)
Planted single-frame joint violation (frame 25/49): stride 1 detects
(49 frames), strides 2/4/8 all miss (25/13/7 frames). Law recorded:
selective evaluation is screening only; full check required before any
pass claim. Efficiency is never reported without its detection quality.

## Not done / gated (permission required)
Visual extraction, real motion datasets, pretrained models, large downloads,
paid APIs: licence/cost gate — owner permission first. Painted anatomy,
identity likeness, expression/capacitor readability, pro animation, phone
performance, generalisation: NOT proven. Prior failures stand unrescored:
organ v1/v2, Stage A layers cap, R1 bound, R2 2/6, R2v2 1/9, visual v6 cap.

## Next feasible (no permission needed)
Stage 5 integration of Stage 3 modules through documented contracts +
cross-module failure tests; Stage 6 independent evaluation harness with
planted-error suite; Stage 8 generalisation on unseen synthetic families/
instructions. Stage 7 optimisation only against these baselines.

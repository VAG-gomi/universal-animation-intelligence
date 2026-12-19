# PREUNSEEN learning layer — Seen-Loop Rehearsal & Attachment Validation

**Verdict: FAIL kept. Unseen exam remains LOCKED.**
Builder role (OPC-style team mechanism only; no OPC code installed/run).
Protocol `docs/PREUNSEEN_PROTOCOL.md` pre-registered and hashed BEFORE
scoring: sha256 `ec857c057b87ec39ead9e835c9547779c1b9a932104f82039cc610c4596d7843`.
Runtime 425.9s. Deviations: none. No metric was inspected before
`results.json` was written (runner prints progress only).

Evidence labels: OBSERVED = measured below; INFERRED = builder conclusion;
UNKNOWN = not established.

## 0. Boundary (standing, unchanged)
Seen/validation ONLY. Outer leave-one-loop-out is VALIDATION on burned
loops (all 5 scored races31–53; inherited hyperparameters declared in
protocol), never pristine unseen. `step3_unseen_pass=false` regardless.
No acting-data downloads, Q1–Q4 unanswered (silence is not yes). Warp own
seed pixels only (backward warp, border replicate). Identity/anatomy
observer only, never a gate. Parts = fold-local screen clusters, anatomy
UNKNOWN. Forever-2D. Likeness UNKNOWN, owner eye final (UNJUDGED).
Fear = seed-motion proxy, not felt fear. No phi mechanism. Jiggle absent.

## 1. What was built (connected inside existing organs)
`src/uai/preunseen/` (`core.py`, `run.py`, `NOTES.md`, `__init__.py`):
race47 rig K=12 → segment deltas → per-step input 67 = prev issued delta
48 (efference-copy channel) + fear 4 (race51 `fear_vec`, seed only) +
clock/gate 3 (gate recomputed from PREDICTED spacing) + CFHM hazard 12
(recomputed step-by-step from PREDICTED delta event history; race53's
oracle rollout hazard NOT copied) → rehearsed ridge (teacher pairs +
3 DAgger-style rehearsal rounds on own rollout inputs, pooled) blended
0.5/0.5 with Aigrim taskvec specialists (`aigrim_learn`, safe_apply
clamp 0.5) → delta → state → race48 `state_to_flow` → warp own pixels.
Organ tests: CFHM timing AUROC/Brier, MAF psi separability with
non-degenerate whole-vector psi-swap (race53 mean-psi flaw fixed), LHE
ledger (inner nested folds only, committed+hashed before outer scoring)
+ EIG diagnostic, fear/clock shuffled control, proprioception/efference
perturbation recovery (synthetic). Splits nested by loop; within-loop
anchor split rejected (63-panel segments overlap; embargo impossible in
120-panel loop, verifier §1.8). All normalization/centroids/thresholds
training-only; edges/fear/seed-delta from validation seed window only.
Controls: 20 seeded shuffled draws each (edges AUROC, edges rollout,
fear rollout retrained, psi-swap, shuffled weights, random EIG).
Correctly named `copy_true_freeze` (raw zero delta) vs `mean_delta`
(normalized zero = raw train mean delta; race52/53 "freeze" was this).

## 2. Bars (pre-registered; PASS = all)
| Bar | Result | Numbers (mean over 5 validation folds) |
|---|---|---|
| O1 CFHM AUROC ≥0.70, > shuffled p95, > fragility | **FAIL** | 0.7658 vs shuffled-edges p95 0.7666, fragility-only 0.5754 |
| O2 LHE ledger coverage ∈[0.60,1] + EIG > random | PASS | coverage 0.70 (nominal 0.88), EIG 0.0254 vs random 0.0201 |
| O3 MAF mech < psi-swapped MAE, cos >, ‖psi‖≥0.05 | **FAIL** | MAE 0.7474 vs swapped 0.7472; cos 0.0627 vs 0.0626; ‖psi‖ 0.1202 |
| O4 Aigrim taskvec < pooled, < shuffled weights | PASS | MAE 0.7641 vs pooled 0.9397, shuffled 0.7934; cos 0.0109 vs 0.0047 |
| O5 Fear/clock spacing corr >0.30, > shuffled p95; gate >0.20 | **FAIL** | spacing corr 0.0499 vs shuffled-fear p95 0.0738; gate corr 0.0506 vs p95 0.0701 |
| O6 Proprio recovery ratio <0.80 (synthetic) | PASS | 0.1307 |
| O7 Rehearsal spacing closer to 1, cos not worse | **FAIL** | spacing ratio 0.1261 vs no-rehearsal 0.1522; cos 0.0010 vs −0.0077 |
| J1 warp MAE < copy (mean + ≥3/5 folds) | **FAIL** | 24.490 vs copy_true_freeze 23.208; beats copy 2/5 folds |
| J2 spacing ratio ∈[0.5,1.5] | **FAIL** | 0.1261 |
| J3 spacing corr >0.30 | **FAIL** | 0.0499 |
| J4 direction cos > persistence + > shuffled p95 | **FAIL** | 0.0010 vs persistence_rollout 0.0186, shuffled-fear p95 0.0147 |
| J5 delta MAE < persistence | PASS | 0.6495 vs 1.0849 |
| G2 causality future-perturbation bitwise | PASS | all folds; rollout takes SeedContext only |

Overall `pass=false`. Kill criteria triggered: **K2** (CFHM edges, fear,
MAF psi ≤ shuffled distribution = decoration), **K3** (spacing ratio/
corr fail), **K4** (direction ≤ persistence), **K5** (warp ≥ copy).
K1 causality pass; K6 rig sanity pass (unknown parts mean 0.45/anchor,
joint violations 0.0000); K7 no violation.

## 3. Rollout arms (mean; decomposed, never MAE alone)
| Arm | warp MAE | spacing ratio | spacing corr | cos (mag-wtd) | delta MAE |
|---|---|---|---|---|---|
| layer_combined | 24.490 | 0.1261 | 0.0499 | 0.0010 | 0.6495 |
| layer_no_rehearsal | 24.847 | 0.1522 | 0.0556 | −0.0077 | 0.6520 |
| layer_no_cfhm | — | 0.1258 | 0.0480 | 0.0013 | 0.6495 |
| ridge_rehearsed_only | — | 0.1660 | 0.0141 | 0.0063 | 0.6543 |
| taskvec_only | — | 0.3696 | 0.1614 | −0.0009 | 0.6866 |
| persistence_rollout | 31.426 | 1.2977 | −0.3113 | 0.0186 | 1.0849 |
| mean_delta | 23.322 | 0.0364 | 0.0680 | −0.0000 | 0.6437 |
| copy_true_freeze | 23.208 | 0.0000 | 0.0000 | −0.0000 | 0.6428 |
| oracle_rig (ceiling only) | — | 1.0000 | 1.0000 | 1.0000 | 0.0000 |

Combined raw errors: pivot MAE 0.7463 px, angle MAE 0.00948 rad,
log-scale MAE 0.01053, cos unweighted −0.0014. Shuffled-edges rollout
≈ combined exactly (spacing ratio mean 0.1260, corr 0.0499): hazard
edges contribute nothing measurable in generation. Shuffled-fear
rollout: spacing ratio mean 0.1252, corr mean 0.0448, cos mean 0.0022 —
fear correspondence not established (INFERRED: decoration at n=4).

## 4. One-step arms (teacher-forced; cannot support rollout claims)
MAE / mag-weighted cos: layer_combined 0.7177/0.0533, maf_mech
0.7474/0.0627, maf_psi_swapped 0.7472/0.0626, maf_psi_signflip
0.7483/0.0616, oracle_psi 0.7448/0.0651 (oracle only), taskvec
0.7641/0.0109, pooled_mlp 0.9397/0.0247, shuffled_weights
0.7934/0.0047, persistence_onestep 0.8890/0.0724, mean_delta
0.6437/−0.0008, copy_true_freeze_onestep 0.6428/−0.0000.
Freeze trap visible again: copy/mean-delta win MAE by not moving.

## 5. Per-fold layer_combined (worst fold not hidden)
| Fold | warp (copy) | spacing ratio | spacing corr | cos | CFHM AUROC (shuf p95 / frag) | ledger cov | EIG/rand |
|---|---|---|---|---|---|---|---|
| idle | 18.906 (16.605) | 0.1561 | −0.1624 | 0.0034 | 0.8295 (0.8315/0.7406) | 1.00 | 0.0219/0.0181 |
| making_something | 14.770 (14.168) | 0.1035 | −0.0771 | −0.0020 | 0.8101 (0.8082/0.7018) | 1.00 | 0.0270/0.0231 |
| milestone_level_up | 31.332 (31.377) | 0.0779 | 0.3739 | 0.0257 | 0.8166 (0.8181/0.6199) | 0.25 | 0.0093/0.0107 |
| waking | 44.584 (44.634) | 0.0788 | 0.0934 | 0.0009 | 0.8171 (0.8126/0.6022) | 1.00 | 0.0108/0.0125 |
| working | 12.858 (9.257) | 0.2139 | 0.0218 | −0.0231 | 0.5557 (0.5628/0.2122) | 0.25 | 0.0579/0.0363 |

Worst fold: warp MAE max 44.584 (waking), spacing corr min −0.1624
(idle), cos min −0.0231 (working). Milestone fold drives mean spacing
corr/gate corr; other folds are near/below zero — mean does not rescue.

## 6. Diagnosis (OBSERVED → INFERRED)
- **Rehearsal as implemented did not fix shrinkage.** DAgger-style
  own-input pairs pooled with teacher pairs slightly improved warp
  (24.847→24.490), delta MAE and cos, but spacing ratio fell
  0.1522→0.1261. The combined system still freezes in rollout.
  Taskvec-only moves most (spacing ratio 0.3696, corr 0.1614) yet its
  direction is chance (−0.0009); blending with the ridge shrinks it.
- **CFHM timing signal is real, neighbour edges are not.** AUROC 0.7658
  ≫ fragility-only 0.5754 (Brier also better per fold), but shuffled
  edges match it (p95 0.7666). Signal = self-history/tap autocorrelation
  + fragility, not part-to-part contagion (K2: edges decoration).
- **Fear/clock correspondence not established** in this layer: shuffled
  fear matches/beats main on spacing corr, gate corr, and cos p95.
- **MAF law-vs-memory not separable at n=4:** psi is non-degenerate
  (‖psi‖ 0.1202) yet swapped/sign-flipped psi changes nothing; oracle
  psi gains only 0.7474→0.7448 MAE. Permanent bound candidate, not a
  tuning target on burned loops.
- **Aigrim consolidation passes its own control** (taskvec < pooled and
  < shuffled weights) — weight-space structure is real, direction is
  still chance. Consolidation ≠ acting knowledge (Aigrim's own limit).
- **LHE ledger pass is weak:** coverage 0.70 vs nominal 0.88 with very
  wide intervals (mean width ≈1.74 normalized MAE); EIG gain tiny and
  diagnostic-only (selection-on-validation). Not calibration proof.
- **Proprio pass is synthetic:** spring correction k=0.2 recovers from
  injected perturbation (ratio 0.1307) as mathematics predicts; proves
  the correction loop runs, nothing about body ownership or acting.
- Direction remains the wall: combined cos 0.0010, persistence rollout
  0.0186, persistence one-step 0.0724. Moving correctly is not learned.

## 7. What this earns / next honest step
The layer infrastructure is reusable and verifier-clean (causal
hazard/gate, 20-draw controls, nested ledger, correct baselines,
decomposed metrics), but organs failing their controls stay OUT of any
integration claim: CFHM edges, fear/clock correspondence, MAF psi,
rehearsal-as-implemented. Researcher gates G1/G2/G3 are NOT passed, so
no LOCO unseen exam is earned. Per verifier K4, the next honest step is
acting data under an owner Q1–Q4 ruling or an owner-chosen Exam B
moment judged by eye — not another architecture tweak or tuning round
on these 5 burned loops. Any future change = new pre-registered
protocol; this FAIL is kept, not rescored.

## 8. Files
- Protocol: `docs/PREUNSEEN_PROTOCOL.md` (sha256 above)
- Code: `src/uai/preunseen/{__init__,core,run}.py`, `NOTES.md`
- Results: `examples/preunseen/results.json`, `run.log`
- Video (seen-validation, idle anchor0, actual|layer|copy, 60 frames):
  `examples/preunseen/actual_vs_layer_vs_copy_idle_validation.mp4`
  + `mid.png` (frame 30; layer near-copy, consistent with spacing
  ratio 0.1561 on idle; builder eye is not a verdict)
- Tests: `tests/test_preunseen.py` — 8 tests OK (synthetic causality,
  hazard part-permutation equivariance, gate-from-predicted,
  copy≠mean-delta, warp zero-flow identity, results consistency),
  run with `~/workspace/venvs/uai/bin/python -m unittest
  tests.test_preunseen`
- Report: this file. Handoffs read: `docs/team_handoffs/
  RESEARCHER_PREUNSEEN_LAYER.md`, `VERIFIER_PREUNSEEN_GATES.md`;
  race51–53 code read before building.

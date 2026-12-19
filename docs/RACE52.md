# Race52 — Aigrim consolidation category: FAIL kept, taskvec signal
Protocol RACE52_PROTOCOL.md pre-registered sha256 a73ed5c7 before
scoring. Category src/uai/aigrim_learn/ (rng, WeightSpace,
DeltaMLP analytic-Adam) fitted on race47 rig deltas, LOCO unseen,
5 loops, no downloads, upstream pristine. Tests 4 OK.

## Results (mean LOCO one-step normalized delta)
MAE: zero(freeze) 0.641 < taskvec 0.767 < persistence 0.896 <
pooled 0.927 < soup 1.089 < shuffled_soup 1.107.
Direction cos: persistence 0.129 > pooled 0.044 > taskvec 0.020 >
soup 0.012 > shuffled 0.008 > zero 0.
Bars: B1 PASS (soup<shuffled), B2 FAIL (soup >1.10*pooled),
B3 PASS (soup cos>shuffled), B4 PASS (taskvec<shuffled),
B5 FAIL (soup loses persistence). PASS=FALSE. Kill not triggered
(B1+B3 pass): consolidation structure is real but weak.

## Honest reading
- Weight-space structure exists: soup and taskvec both beat pure
  shuffled weights (same statistics, destroyed structure).
- Aigrim safeApply tiny-tier clamp (alpha 1.0->0.5) accidentally
  helped: taskvec is best learned arm, beats pooled training —
  half-strength consolidated specialists generalise better than
  pooled memorisation at this scale. INFERRED, one exam.
- Freeze (zero delta) still wins MAE: rewarded-laziness trap
  again; MAE alone cannot judge acting. Direction: persistence
  (continue same movement) still best, all learned arms near
  chance. Step3 unseen FAIL unchanged, likeness UNKNOWN.
- Category kept as tooling + consolidation organ candidate;
  no acting claim. Next falsifiable step: taskvec specialists =
  fear/clock situations (race51 arms) consolidated, judged by
  owner eye Exam B, or acting data under Q1-Q4 (unanswered).
Files: src/uai/aigrim_learn/{__init__,core}.py, src/uai/race52/,
tests/test_aigrim_learn.py, examples/race52/{results.json,run.log},
docs/AIGRIM_LEARNING_CATEGORY.md (connection map, melting audit).

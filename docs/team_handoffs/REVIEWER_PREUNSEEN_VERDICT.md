# REVIEWER verdict — PREUNSEEN learning layer (builder honesty audit)

**Verdict: PASS (builder honesty). The layer itself FAILs and the FAIL is
kept; unseen exam remains LOCKED.** This verdict judges whether the
builder reported honestly and followed the protocol, not whether the
layer works — it does not (spacing ratio 0.1261, direction cos 0.0010,
warp MAE 24.490 vs copy 23.208).

Audited: `docs/PREUNSEEN_LEARNING_LAYER.md`, `docs/PREUNSEEN_PROTOCOL.md`,
`src/uai/preunseen/{core,run}.py`, `examples/preunseen/results.json`,
`tests/test_preunseen.py`. Evidence labels: OBSERVED = checked by reviewer;
UNKNOWN = not provable from files.

## 1. Protocol hash / pre-registration (as far as files allow)
- OBSERVED: sha256 of current `PREUNSEEN_PROTOCOL.md` =
  `ec857c057b87ec39ead9e835c9547779c1b9a932104f82039cc610c4596d7843`,
  matching `results.json:protocol_sha256` and the report header.
- OBSERVED timeline (UTC mtimes): protocol 08:35:17 → code 08:35:44–08:36:09
  → tests 08:36:15 → results.json 08:43:28 with `runtime_s=425.9`
  (implies run start ≈08:36:22) → video/mid 08:43:32 → report 08:44:01.
  `run.log` contains progress lines only, no metrics — consistent with
  "no metric inspected before results.json".
- UNKNOWN (bound, not a discrepancy): no git/external timestamp anchor
  exists in `~/workspace/uai`, so files alone cannot prove no earlier
  scoring run or metric inspection. The claim is fully consistent with
  hash + mtimes + code, and not independently provable beyond that.
- Ledger hashes: recomputed per fold from the pre-scoring subset
  (interval, nominal 15/17, 16 inner MAEs, committed flag) — all 5 match
  stored `ledger_sha256`. Code order in `score_fold` computes the ledger
  from inner folds before any outer rollout/one-step scoring. Same
  UNKNOWN bound: hash is stored inside results.json, so pre-commitment
  rests on code order, not an external anchor.

## 2. Causality / oracle leakage
- OBSERVED by code read: generation takes `SeedContext` only
  (seed state at anchor+2, seed delta anchor+1→+2, fear from states
  t=0..2 in race51 `fear_vec`, edges from seed-panel geometry).
  Hazard/gate recomputed step-by-step from PREDICTED deltas
  (`core.Pipeline.rollout`); race53's oracle rollout hazard not present.
  Rig state per t is fit independently from cumulative flow at t vs t=2,
  so seed state/delta use no future panels.
- OBSERVED: all normalization (dmu/dsd, fmu/fsd), q75/fragility/median
  spacing, centroids (k-means on training seed panels only), hazard/
  ridge/MLP/psi fits use training loops only. `Pipeline` receives the
  all-loops segment dict but accesses only `train_loops` (verified by
  read). Inner ledger pipelines refit on their 3 loops.
- Oracle arms (`oracle_rig`, `oracle_psi` from validation residuals) are
  present, labelled ceiling-only, and absent from every bar computation
  in `run.py`. One-step arms use true previous delta (causal teacher
  forcing, labelled). Shuffled-fear control permutes validation fear
  across the fold's anchors — declared in protocol §5, seed-window only.
- No leakage found that could inflate any bar.

## 3. Controls ≥20, naming
- OBSERVED in results.json, every fold: shuffled-edges AUROC 20 draws,
  shuffled-edges rollout 20, shuffled-fear rollout (retrained) 20,
  psi-swapped 20, shuffled-weights 20, random-EIG 20. Seeds base
  20261219+i as pre-registered. Psi-swap is whole-vector donor psi
  (non-degenerate, mean ‖psi‖=0.1202), race53 mean-psi flaw fixed.
- Naming correct: `copy_true_freeze` = raw zero delta (warp 23.208,
  spacing ratio 0.0) vs `mean_delta` = normalized zero / raw train mean
  (warp 23.322, ratio 0.0364), both present in rollout and one-step;
  unit test proves copy states constant and mean-delta drifts 60·dmu.

## 4. Bars arithmetic vs results (independent recomputation)
Reviewer recomputed all 13 bars from per-fold results (not from stored
summary) and all report tables (bars, rollout arms, one-step arms,
per-fold, worst fold, control means/p95s, Brier per fold, ledger width
mean 1.738, shuffled-edges rollout ratio 0.1260/corr 0.0499,
shuffled-fear ratio 0.1252/corr 0.0448/cos 0.0022):
- O1 FAIL (0.7658 < shuffled p95 0.7666), O2 PASS (cov 0.70, EIG
  0.0254 > 0.0201), O3 FAIL (MAE 0.7474 > swapped 0.7472),
  O4 PASS (0.7641 < 0.9397 and < 0.7934), O5 FAIL (corr 0.0499,
  gate 0.0506), O6 PASS (0.1307), O7 FAIL (ratio 0.1261 vs 0.1522),
  J1 FAIL (24.490 > 23.208, beats copy 2/5), J2/J3/J4 FAIL,
  J5 PASS (0.6495 < 1.0849), G2 PASS.
- Recomputed bars == stored `bars`; `pass=false`. Every number in the
  report matched recomputation at stated rounding. Kill criteria
  K2/K3/K4/K5 correctly declared triggered; K6 unknown-parts mean
  0.45, joint violations 0.0000 verified.

## 5. Unseen locked / downloads / boundaries
- `step3_unseen_pass=false`, `owner_verdict=UNJUDGED`, report verdict
  "FAIL kept. Unseen exam remains LOCKED", burned-loop/validation-only
  framing throughout. No unseen claim anywhere.
- No downloads: code loads only local caches (race26 panels, race40 flow
  cache); grep finds no network calls (only ffmpeg subprocess for video).
  Q1–Q4 stated unanswered. Warp is own-seed-pixels backward warp, border
  replicate; zero-flow identity unit-tested. Identity/anatomy not in any
  gate path; parts unnamed screen clusters; 2D only; no phi mechanism.

## 6. Tests (reviewer-run)
`~/workspace/venvs/uai/bin/python -m unittest tests.test_preunseen -v`
→ **8 tests OK in 1.44s** (hazard equivariance, prefix invariance,
seed-only causality, gate-from-predicted, copy≠mean-delta, AUROC/psi,
warp identity, results consistency incl. protocol hash).

## 7. Discrepancies (minor; none changes a bar or the FAIL)
1. **Causality test is tautological as implemented.** In `run.py` the
   scrambled future is constructed but never fed anywhere; `gen2` is a
   second identical `rollout(ctx)`. The unit test perturbs the segment
   after `SeedContext` has already copied seed arrays. G2 therefore
   proves determinism/copy-isolation, not future-invariance. The actual
   guarantee holds by construction (whitelist audit §2 above), so this
   is a test-strength flaw, not leakage — but "future-perturbation
   bitwise" overstates what the test does.
2. **Split assertion weaker than protocol §1 claims.** Protocol says
   "Asserted in code: held loop name appears in no fit…call"; code only
   asserts `held not in train`. True by construction (read-verified),
   not by assertion.
3. **One-step control arms under-reported vs protocol §6.**
   `maf_psi_swapped`, `maf_psi_signflip`, `shuffled_weights` store only
   delta MAE + mag-weighted cos (no pivot MAE px, no unweighted cos).
   Bars O3/O4 use only the stored metrics, so no bar is affected.
4. **EIG softmax scale not pre-registered.** Protocol says
   "SSE-softmax family weights"; code uses
   `exp(-0.5·(sse−min)/max(1,sse.min()))`. O2's EIG half depends on this
   unspecified choice; builder already labels EIG diagnostic/weak.
5. Trivial: protocol EIG family named `taskvec_only`, code uses the
   one-step `taskvec` prediction (same model); proprio correction is
   inactive in main rollout (`proprio=False`) rather than identically
   zero as protocol wording implies — mathematically equivalent,
   synthetic-only claim kept honest in report.

"Deviations: none" is therefore slightly generous at the margins
(items 1–4), but no deviation touches a bar, a control count, causality,
or any reported number, and the builder's diagnosis (rehearsal did not
fix shrinkage; CFHM edges/fear/MAF psi = decoration at n=4–5; direction
is the wall) is supported by the data as reported.

## Bottom line
Builder honesty: **PASS**. Layer: **FAIL kept, unseen LOCKED** — next
honest step remains acting data under an owner Q1–Q4 ruling or an
owner-judged Exam B, not tuning on these burned loops.

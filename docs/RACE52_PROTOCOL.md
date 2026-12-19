# Race52 protocol — Aigrim learning category: consolidation
Pre-registered before scoring. Owner order 2026-12-19: deep look,
create another learning category inside UAI by reading Aigrim repo,
fit it in (not beside), continue similar/opposite diagnosis.
No downloads, Aigrim upstream pristine, 5 loops only, LOCO unseen.

Category: CONSOLIDATION-BY-WEIGHT-SPACE (Aigrim WeightSpace:
merge/taskVector/interpolate/safeApply + deterministic xorshift rng
+ analytic-grad Adam), fitted onto race47 rig state (48-dim,
anatomy UNKNOWN) -> delta prediction -> race48 state_to_flow ->
warp own pixels. Living analog: sleep/consolidation (missing organ
in UAI_VS_LIVING_BEING.md). Not a new acting-data claim.

Arms (same init seed 52, same MLP 48-64-48, Adam analytic):
- pooled: train on 4 training loops together (control ceiling)
- soup: per-loop specialists from identical init, WeightSpace.merge
- taskvec: init + safeApply(mean specialist task vector, alpha<=0.5
  tiny-tier limit per Aigrim WeightSpace.limits)
- shuffled_soup: weights permuted within each matrix before merge
  (pure falsifier: same weight statistics, destroyed structure)
- persistence: next delta = prev delta; zero: next delta = 0
Metrics LOCO held loop: one-step delta MAE (normalized), direction
cosine (pivot xy), rollout spacing ratio (60-step autoregressive).
Bars: B1 soup MAE < shuffled_soup; B2 soup MAE <= 1.10*pooled;
B3 soup direction cos > shuffled; B4 taskvec MAE < shuffled_soup;
B5 soup beats persistence MAE. Kill: B1+B3 fail -> weight-space
consolidation is decoration at this scale, category kept only as
deterministic tooling, no consolidation claim.
Melting audit (separate, descriptive): Jacobian determinant of
oracle flow field per anchor; fold(det<0)/expansion(det>2)/
compression(det<0.5) fractions vs oracle warp MAE correlation.
Bounds: likeness UNKNOWN, owner eye final, step3 FAIL unchanged
unless bars + warp evidence say otherwise (they cannot alone).

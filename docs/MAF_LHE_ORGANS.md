# MAF + LHE as UAI organs — similar/opposite diagnosis

Owner order 2026-12-19: look at maf/lhe as more parts. Read installed
packages only (maf 1.1.1, lhe 0.1.1 in trilogy venv), no downloads.
Evidence labels: OBSERVED = code read; INFERRED = fit to UAI; UNKNOWN.

## What they really are (OBSERVED)

### maf — Mechanism–Artifact Factorization
- Encoder phi(x,tau) 6→16→8; prediction = phi·beta (mechanism) +
  phi·(U psi_env) (artifact, rank-2 per-environment), do-mask excludes
  artifact channel from interventional prediction (model.py _pred_tensor).
- Group-lasso on psi norms; adapt() freezes everything, trains only a
  fresh psi for a new environment (200 steps).
- Worlds: planted confounder h drives tau assignment and y; interventional
  data removes h. Metrics: holdout interventional RMSE, psi-vs-rho
  Spearman, artifact AUROC.
- Bound hard: hidden=16/r=2 enforced, 20 train envs, 5-dim x, scalar y,
  tau in [0,1]. Demo: interventional RMSE 0.559 vs observational 0.859.

### lhe — Ledger-and-Hypotheses Engine
- Four response families (LIN/SAT/QUAD/THR), BIC weights, mixture
  prediction with between-family variance in sigma_mix.
- Ledger: commitment (mu, sigma, interval, timestamp) recorded BEFORE
  observation; append-only update; coverage hit scored. Cannot mutate.
- Acquisition: expected information gain — sample hypothetical outcomes
  from mixture, recompute BIC weights exactly (sufficient stats), pick x
  maximizing expected entropy drop. Stop at weight >= 0.99.
- Metadata honestly says: documenting an INCONCLUSIVE active-learning
  result. 1-D x in [0,10], scalar y, closed 4-family world.

## Cosmetic vs real
- Real: maf do-mask factorization + psi-only adaptation; lhe ledger
  commitment discipline + exact EIG + mixture uncertainty.
- Cosmetic/bound: both are scalar/closed-world research artifacts.
  Neither contains motion, body, timing, psychology, or acting data.
  maf identifiability needs interventional/trial data + many envs;
  lhe families are hand-chosen curves, not discovered laws.

## Similar / opposite vs UAI and living being
Similar: all three share disease — real core, parts beside it not yet
organs. maf separates mechanism from artifact like UAI must separate
acting law from loop-specific artifact (memorized loop = artifact).
lhe commits before seeing like owner-eye gate / pre-registration.
Opposite: living being performs from inside without ledger or mask;
maf/lhe are outside-observer instruments. UAI replicates (artifact
strong), living performs (mechanism strong). maf is literally a
machine for telling those two apart. lhe is curiosity with a ledger:
living being explores by drive; lhe explores by information gain —
same function, opposite source (need vs entropy).

## Connection map — fit inside UAI, not beside
1. maf → **mechanism/artifact organ**: phi = rig state (race47) +
   intention/fear/clock; beta channel = acting law shared across loops;
   psi_loop = per-loop artifact (style/memory). Interventional
   prediction = perform new situation with artifact masked OFF.
   Adapt psi only = learn a new character/loop without touching law.
   This directly attacks replication-vs-performance confusion.
2. lhe → **curiosity/ledger organ**: hypotheses = competing acting
   families (hold-snap, excursion-return, freeze, graph-chunk);
   BIC weights over LOCO evidence; EIG chooses next test/moment/pose
   to observe; ledger commits prediction+interval before owner eye /
   held loop is seen. Replaces ad-hoc race choice with priced curiosity.
3. Chain: lhe picks discriminating moment → maf predicts mechanism-only
   vs artifact-included → warp own pixels → ledger scores coverage →
   weights update → Aigrim consolidation (race52) merges specialists.

## Smallest falsifiable tests (existing 5 loops, no downloads)
- maf test: LOCO, rig-delta target; arms mechanism-only (psi masked)
  vs full vs pooled vs shuffled-env psi. Bars: mechanism-only beats
  shuffled-psi and spacing ratio > MSE-freeze arm; kill if psi carries
  everything and beta channel is dead (then law not separable at n=4).
  Bound: 4 train loops << maf's 20 envs — expect weak, label so.
- lhe test: 4 acting families fitted on 4 loops, ledger-commit
  predictions for held loop before scoring; EIG-chosen moments vs
  random moments, same budget. Bars: EIG reduces family entropy faster
  and interval coverage near nominal; kill if coverage << nominal
  (uncertainty dishonest) or EIG = random.

## Verdict
Yes, both can help — as organs, not answers. maf = separate law from
memory. lhe = commit, then look where uncertainty is priced highest.
Neither supplies acting direction/data; Q1–Q4 unchanged. Step3 FAIL
unchanged, likeness UNKNOWN, owner eye final.

Correction 2026-12-19: trilogy has three models. Third organ cfhm
(contagion/fragility body-graph hazard) diagnosed in CFHM_ORGAN.md.

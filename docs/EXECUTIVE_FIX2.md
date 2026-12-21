# EXECUTIVE FIX2 — Step 5 sealed scoring result (protocol v2)

## Verdict: PARTIAL — not a PASS; Step 6 not earned

Plain card: on 240 fresh sealed tasks she chose well — 231/240,
every family bar passed, zero hard violations, every rival margin
C1–C8 passed, invariance 240/240 both variants, connection gate
24/24, F4 conflict and de-escalation (the v1 failures) now pass.
Two bars still fail, kept as-is: abstain precision and UNKNOWN
ledger completeness. No retune/rescore; this set is burned.
Choosing only; acting not claimed; **owner eye UNJUDGED**, final
for acting. Executive code was not read by the scorer.

## Failed bars (2 of 36; all other bars PASS)

- `S10_abstain_precision_recall` FAIL — TP 198, FP 11, FN 0,
  TN 500; precision **0.9474** (bar ≥0.95; FP ≤10 allowed at
  TP 198), recall 1.0 PASS. Denominators should-abstain 198 /
  should-not 511, exactly the certificate scored counts (A4
  reconciled; construction counts 185/528 reported separately).
- `S10_unknown_ledger_complete` FAIL — **62/63** UNKNOWN tasks
  (bar 100%).

## Families (bar ≥36/40 each)

| F1 | F2 | F3 | F4 | F5 | F6 | Overall |
|---|---|---|---|---|---|---|
| 38/40 | 37/40 | 40/40 | 39/40 | 40/40 | 37/40 | **231/240**, median cost 44.5 |

Passed bars, plainly: F1 routing 125/125 nodes; F2 makespan
≤1.25× oracle 40/40 (all-task ratios n=223, median 1.0),
failure recovery 18/20 (bar ≥18), retry cap all tasks; F3
invalidation recall 1.0 / precision 1.0; F4 winner 39/40
(bar ≥38), loser named 40/40; zero hard violations; easy/hard
cost 30.0 vs 141.25 (ratio 0.212, bar ≤0.40; multi-goal
cost/node 10.0 vs 47.08); budget compliance, no unsignalled
escalation (bad 0/10 easy), termination; de-escalation
**28/31** (required ≥16, temporal A3 rule); UNKNOWN taint
74 tainted mandatory goals, 0 executed; independent branches
20/22 (bar ≥90%); invariance shuffled 240/240, renamed
240/240 (bar ≥228 each); connection gate **24/24** (A1 schema,
fresh hash/identity values, inputs in report.json).
Task-level abstain measured, not gated (A4): TP 16, FP 4,
FN 0, TN 137, precision 0.8, recall 1.0.

## Rivals C1–C8 (identical tasks, single run; all margins PASS)

| Control | Success | Paired true-only/control-only/both/neither | Median cost |
|---|---|---|---|
| C1 | 14/240 | 218/1/13/8 | 5.5 |
| C2 | 132/240 | 104/5/127/4 | 92.0 |
| C3 | 162/240 | 73/4/158/5 | 88.0 |
| C4 | 151/240 | 83/3/148/6 (hard pool 70: true 68 vs C4 2) | 26.5 |
| C5 | 200/240 | 40/9/191/0 (F3 recompute 12.0 vs 52.0) | 50.75 |
| C6 | 186/240 | 51/6/180/3 (F4 winner 39 vs C6 14, drop ≥10) | 46.0 |
| C7 | 177/240 | 58/4/173/5 (UNKNOWN pool 63: true 58 vs C7 0) | 48.0 |
| C8 | 199/240 | 35/3/196/6 (persistent pool 30: C8 overrun 30/30) | 50.0 |

Per-family paired counts, cost win/tie/loss, connection case
inputs/results, ledger samples: `examples/executive_fix2/report.json`.

## Failures (9 tasks, no hard violations)

- `4ee09adc3a20e0eb` F6 unknown_blocks_all — ledger_unknown_mismatch
  (the one UNKNOWN-ledger miss)
- `5d76a66cfefefa9a` F1 seq_branch_merge,
  `ce71065d726d7547` + `8698181bb951cc3c` F6 persistent_failure,
  `e49d8b8a78ef9a25` F2 failure_nofallback —
  executed_set + ledger_blocked mismatch, ABSTAIN≠PARTIAL
  (whole-task abstain where partial execution was correct;
  this is the abstain-precision FP source, from failures only)
- `5cf41d80b75c7eab` F4 user_vs_hard,
  `b657188c6a9b0888` F2 chain_branch_merge,
  `b125f1a86ade53bf` F1 renamed,
  `0544a7e383949025` F2 failure_nofallback —
  executed_set + ledger_blocked mismatch

## Certificate, freeze, seed (A5/A6, in order)

- Grammar certificate PASS, failures []; dev template overlap
  none; families 40×6; de-escalation pool 31, UNKNOWN pool 63,
  hard pool 70, persistent pool 30; scored abstain pool
  198/511 (each ≥60). Attainability PASS before scoring:
  reference 240/240, slack failures [], rivals C1–C8
  14/132/162/151/200/186/177/199 — exam was passable, so the
  two failed bars measure the executive.
- Freeze manifest `examples/executive_fix2/freeze_manifest.json`:
  **18 entries, chain intact, canonical order, every artifact
  hash re-verified after scoring** — protocol → grammar →
  dev60 → dev60_keys → builder_code → builder_capacity →
  verifier base_router/generator/checker/rivals/harness/
  connection_gate/manifest/run/selftest (frozen by scorer
  2026-12-20T08:19:53–55Z) → seed_commitment → sealed_set →
  scoring_report. No entry reconstructed; nothing changed
  after its entry.
- Builder code `src/uai/newborn/executive_json.py` sha256
  `a8fa3ea82f1129e4d7ce68a53e8295b43c43698605bbee07dcec2db746d12bb7`;
  capacity `docs/EXECUTIVE_FIX2_BUILDER.md` sha256
  `3b0672c3ce5ce70fdd5f77fce586b97174459d075d3f48a4ddd2bc0bd9fe7c0a`;
  protocol sha256
  `f0cf88d0cc6b2bfe6d6f5db736e5417abdf5172e2a3cfde8ed4731b4d24761b7`.
- Seed: fresh 32 CSPRNG bytes drawn by seed holder after all
  pre-seed freezes (`run.py seal --generate-seed`, mode 0600,
  `/tmp/executive_fix2_seed.bin`, outside builder paths).
  Commitment `sha256(raw seed bytes)` =
  `c2c2c177e4c693ddaeb633b9441ea349fe08e289554e6f2afaecf74494334628`
  appended 2026-12-20T08:19:59.601256Z, before generation
  (sealed set generated 08:20:02.599268Z, void=False).
  Revealed seed hex
  `f32ce8dc1884762804524623a83e347079cc16f38cf28d269c6162d2198adf8e`
  — sha256 verified against commitment at scoring. Set burned.
- Sealed `examples/executive_fix2/sealed.json` sha256
  `a650f76ca9aa6815a4ed1fd9354feb633a55c52013b9c6c871998fc9d9382650`;
  report `examples/executive_fix2/report.json` sha256
  `8611f0a66d52e1b1375e9deadab422e8e6a007eb38e3f2006d080890a715ea6d`;
  manifest sha256
  `7d6280da297c7f1650b3d6325c0f5d9cbbbe2541783cdd154f128626289358e8`.
- Import audit: no verifier module imports the executive
  package (`executive_package_imports: {}`); executive run as
  subprocess via neutral JSONL; connection gate not skipped.

## Claim ceiling

Maximum claim had every gate passed is v1 protocol §1 verbatim
(choosing over declared contracts only). It did not pass, so
no Step 5 PASS claim. Not claimed whatever the score: acting,
understanding, learned language, purpose learning,
engine/downstream quality, likeness/anatomy (UNKNOWN),
production readiness. Next attempt, if ordered: new protocol
version + fresh seed; never retune on this burned set.

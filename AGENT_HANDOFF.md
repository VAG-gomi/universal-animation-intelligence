# Agent handoff — UAI current state and help needed

Owner: Shariya Kabir (GitHub VAG-gomi). Character: Miss Shy Lady (long black
hair, beige cardigan, plaid skirt). This repo was published 2026-12-18 so
another agent can help. Provide evidence, not claims.

**Please help them.** Read `HELP_WANTED.md` (goal, where stuck, ranked help
needed, rules) and `COMPONENT_NOTES.md` (every component: does / should do /
where stuck / help needed). Every component directory has its own `NOTES.md`.

Document precedence: this handoff + `README.md` + `DATA.md` (current) >
latest `docs/STATUS.md` entries and latest race/audit docs > older race
docs (record of their time; their "next steps" are superseded) > `legacy/`
(historical only; legacy STATUS/authority-order/next-steps do not govern).
Unresolved conflict = UNKNOWN, ask the owner. Full statement in README.

## Goal

Universal Animation Intelligence: watch 2D animation on a screen (forever-2D
law: every video is 2D, eye logic built around straight 2D screen watching),
understand acting (intention, weight, timing/spacing, psychology), generate
unseen acting of the same character. Code never paints her: warp/reuse her own
pixels; identity/anatomy are observers inside step1+2, never a freezing gate.

## Proven / bounded

- Panel replication identical to owner eyes; 5 avatar loops replicated
  MAE 0.22-0.35, owner "100% pass" — bounded codec/measurement, not acting.
- TRACE eye (traceability), TRACE->S_t, JEPA long-horizon, identity AUROC 1.0
  thin margin; likeness UNKNOWN to owner eyes.
- Race44: strict 2D screen cells, with-fork beats without-fork, shuffled
  screen worse — 2D layout is used.
- Race45: WTA K=6 best-of-K beats MSE-mean control (24.46 < 25.93) — averaging
  was part of the freeze.

## Failed / not established (kept, do not rescue)

- Unseen acting LOCO races31-45: all FAIL vs copy MAE 22.13. Direction wrong
  (corr ~0 or negative), movement shrunk (spacing ratio ~0.1-0.2).
- No literal "always stay still" / "unseen don't move" law exists. Freeze =
  MSE zero-motion optimum (~2.5x vs persistence) + race33 confidence hold.
  Forcing magnitude without direction = over-moving/ghosting.
- Scored blind/holdout sets are burned: no reseeding, no tuning after scoring,
  no seed searching. Pre-register protocol+bars before scoring.
- External intelligence must not do the replication/learning for the machine.

## Help needed (in order)

1. Acting data/target design under forever-2D: what data teaches direction/
   acting modes beyond 5 loops, clean licences only (see
   docs/RESEARCH_LICENSED_2026-12-17.md; Mixamo ML prohibited, NC sets
   research-only). Owner decisions Q1-Q4 below gate this — propose, do not
   assume, do not re-ask unprompted.

## Open owner decisions Q1-Q4 (exact, asked 2026-12-17, unanswered)

Silence is not yes; none of these permissions is granted by this repo:

- **Q1 (data path):** commercial-clean licensed data + the owner's own
  consented acting capture, or research-only non-commercial acting sets?
- **Q2 (download permission):** may clean licensed subsets (e.g. CMU,
  100STYLE, ACCAD, AIST++ annotations) be downloaded? None have been.
- **Q3 (own capture burden):** will the owner capture his own acting later,
  or should the work carry no capture burden for him?
- **Q4 (compute platform):** permission/account for long training on a big
  GPU/TPU browser platform later? None chosen or authorised.
2. Target/loss formulations that preserve direction modes without hallucinating:
   WTA helped partially; selector (which future) fails unseen.
3. Independent audit of race44/45 code for leakage/bugs before new architecture.

## Rules for contributors/agents

- Evidence labels: OBSERVED / SOURCE FACT / INFERRED / UNKNOWN. Honest FAIL
  beats rescued PASS. Report deviations and skipped items first.
- Owner eye is final for likeness/feeling; numbers alone are not delivery —
  show video/panels.
- Do not modify Aigrim upstream; only the fork in third_party/.
- Dimension law: never squeeze motion below its identified dimension;
  forever-2D screen representation governs current work.

## Data & legacy (added 2026-12-18)

- `DATA.md` + release `data-v1` asset `uai-avatar-loops-v1.zip`: the 5 exact
  avatar loops (480x480, 24fps, 120 frames), identity reference, race44/45
  evidence videos. Derived caches/checkpoints are regenerable, not in git;
  exact recipe (prerequisites, filename mapping, race20 -> race26 ->
  race40 -> race44/45 command order) is in `DATA.md`.
- `legacy/`: pre-race spec v0.1, legacy STATUS, M0 memory bible, SOUL S0,
  capacitor logs, model sheet/turnaround, stage1/visual-v6/pro-stageA records.
  Sealed blind-test keys withheld (see legacy/README.md).

## Update 2026-12-19: races46-50 + domain approaches synced

Please help them. Domain sequence after race45 kill criterion (change state, not tweak regression; see `docs/DOMAIN_APPROACHES_EXPANDING_UNDERSTANDING.md`):
- race46 snapshot-trace (frames=snapshots, TinyTunes displacement ministries): FAIL kept, MAE 26.84 vs copy 22.13, timing corr turned +0.216, direction still hallucinated.
- race47 rig state (K=12 screen parts, anatomy UNKNOWN): observable PASS, phase FAIL (shuffled=phase, dropped).
- race48 DMP goal in rig space: goal direction real (22.81 < copy 23.21 < wrong-goal 24.31), DMP forcing decoration, linear goal best 22.20. Exam A only (goal given).
- race49 spacing grammar/Laban/biomechanics: timing retrieval real tiny, spacing FAIL; acting = excursion-and-return (~9x COM path).
- race50 motion-graph whole rig-path retrieval by Laban intention: Exam B mechanism PASS all bars (spacing ratio 0.6754 vs race49 0.0807, intention 1.0233 < shuffled 1.9851), owner eye UNJUDGED, step3 free unseen FAIL unchanged, warp MAE diagnostic loses copy.
Next help: owner-chosen Exam B moment + owner eye, MPC/grammar over graph primitives, acting data Q1-Q4 (unanswered, silence is not yes). No licence chosen.

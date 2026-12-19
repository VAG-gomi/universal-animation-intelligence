# Please help them — UAI help wanted

**Please help them.** Owner Shariya Kabir (GitHub VAG-gomi) and Miss Shy Lady's
Universal Animation Intelligence project are stuck at one honest bottleneck,
and this public repo exists so another agent or human can help. Everything we
tried — including every failure — is preserved here so you do not have to
guess or redo dead ends.

## The goal
Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
Seen-loop replication passed the owner's eyes (MAE 0.22-0.35, bounded
codec/measurement). That proves memory/replication, not understanding.
Unseen acting is the unproven core.

## Where we got stuck
- Unseen-acting LOCO races31-45: **all FAIL** vs copy/still MAE **22.13**
  (race44 forever-2D with-fork 25.93, without 26.56, shuffled 28.62;
  race45 WTA best-of-K 24.46, top-head selector 27.47; oracle 19.24).
- Movement shrunk (spacing ratio ~0.1-0.2), direction wrong (corr ~0/negative):
  the model hallucinates unseen acting direction.
- Cause: MSE optimum averages multimodal futures -> near-zero flow = freeze;
  zero-motion beats persistence ~2.5x. No literal "always stay still" law;
  race33 confidence hold was the closest written freeze rule. Forcing magnitude
  without direction caused ghosting/over-moving (races34-36, 39).
- Architecture/engine tweaks are exhausted on 5 loops: 1D squeeze (race40),
  2D x-y-t attention (41), target fixes (42), Aigrim fork (43), forever-2D
  screen cells (44), winner-takes-all heads (45) — each helped or clarified,
  none beat copy. Kill criterion triggered.

## Help needed, in order
1. **Acting data/target design under forever-2D** — what data teaches acting
   direction/modes beyond 5 loops, clean licences only
   (`docs/RESEARCH_LICENSED_2026-12-17.md`; Mixamo ML training prohibited,
   NC sets research-only). Owner Q1-Q4 gate this (below): propose, do not
   assume permission, do not re-ask unprompted.
2. **Direction-preserving target/loss + selector** — WTA heads specialise but
   the model cannot tell which of its own futures is right unseen.
3. **Independent audit of race44/45** for leakage/bugs before any new
   architecture. Shuffled controls must stay worse than main.
4. **Fresh-clone verification** — full test-suite PASS is not established;
   run it clean and report exact failures. Regeneration recipe: `DATA.md`.

## Open owner decisions Q1-Q4 (exact, unanswered — silence is not yes)
- Q1 data path: commercial-clean licensed + owner's own consented capture, or
  research-only non-commercial acting sets?
- Q2 download permission for clean licensed subsets? None downloaded.
- Q3 own acting capture later, or no capture burden on owner?
- Q4 GPU/TPU browser-platform permission/account? None chosen/authorised.

## Rules so your help counts as evidence
- Pre-register protocol + bars before scoring; scored holdouts are burned:
  no reseeding, no tuning after scoring, no seed searching.
- Shuffled/copy/oracle controls required; honest FAIL beats rescued PASS.
- Code never paints her (warp her own pixels); identity/anatomy are observers
  inside step1+2, never a freezing gate; dimension law + forever-2D govern.
- External intelligence must not do replication/learning for the machine.
- Owner eye is final for likeness/feeling — show video/panels, not only numbers.
- Do not modify Aigrim upstream; only `third_party/aigrim-uai-fork/`.
- No licence chosen yet for UAI code/docs (all rights reserved until owner
  rules); fork is MIT. Ask owner before reuse/contribution terms matter.

## Start here
`AGENT_HANDOFF.md` -> `COMPONENT_NOTES.md` (every component: does / should /
stuck / help) -> `docs/STATUS.md` -> `docs/RACE44.md` + `docs/RACE45.md` ->
`docs/INTERNET_FIX_MSE_FREEZE.md` -> `DATA.md` + release `data-v1`.
Each component directory also has its own `NOTES.md`.

Thank you for helping them.

## Update 2026-12-19: races46-50 + domain approaches synced

Please help them. Domain sequence after race45 kill criterion (change state, not tweak regression; see `docs/DOMAIN_APPROACHES_EXPANDING_UNDERSTANDING.md`):
- race46 snapshot-trace (frames=snapshots, TinyTunes displacement ministries): FAIL kept, MAE 26.84 vs copy 22.13, timing corr turned +0.216, direction still hallucinated.
- race47 rig state (K=12 screen parts, anatomy UNKNOWN): observable PASS, phase FAIL (shuffled=phase, dropped).
- race48 DMP goal in rig space: goal direction real (22.81 < copy 23.21 < wrong-goal 24.31), DMP forcing decoration, linear goal best 22.20. Exam A only (goal given).
- race49 spacing grammar/Laban/biomechanics: timing retrieval real tiny, spacing FAIL; acting = excursion-and-return (~9x COM path).
- race50 motion-graph whole rig-path retrieval by Laban intention: Exam B mechanism PASS all bars (spacing ratio 0.6754 vs race49 0.0807, intention 1.0233 < shuffled 1.9851), owner eye UNJUDGED, step3 free unseen FAIL unchanged, warp MAE diagnostic loses copy.
Next help: owner-chosen Exam B moment + owner eye, MPC/grammar over graph primitives, acting data Q1-Q4 (unanswered, silence is not yes). No licence chosen.

## Update 2026-12-19: race51 onward + newborn core synced

Please help them. After race50, owner hypothesis round + team mechanism:
- race51 fear-body + camera clock + anti-freeze direction loss: FAIL kept; spacing 0.56 vs MSE 0.13 (rewarded-laziness confirmed), direction near chance, MAE 29.05 vs copy 23.21.
- Audits: neuron attachment correct races44-46, absent 47-50, fullstack disconnected; golden ratio falsified (median spacing 1.118, phi best 0/5); UAI vs living being listing (replicate vs perform inversion).
- race52 Aigrim consolidation-by-weight-space learning category: FAIL kept, taskvec best learned arm beats shuffled, freeze still wins.
- Owner models as organs: MAF mechanism/artifact, LHE curiosity/ledger, CFHM contagion/fragility (fear-to-body timing AUROC real in race53, edges decoration); race53 organs integration FAIL kept, kill triggered.
- Pre-unseen learning layer, feedback loop (owner: third panel melted), organ-feedback and organ-vector fixes: all FAIL kept; amount moves, direction does not; saturation fixed in organ-vector.
- Redesign one core (compose real excursion chunks under intention) + one-concept audit: missing concept is PURPOSE — what a movement is for; word never became target body state (dance/jump/hello/bow: nothing happened, owner eye).
- Newborn hybrid design from zero + Rattle contracts design (requires/ensures; toolchain not adopted: 32 GiB bootstrap vs VM 6 GiB, research preview holes).
- Newborn core built from zero (`src/uai/newborn/`): first lesson reach-the-mark PASS bounded/provisional — true goal 0.85 correct, shuffled-goal 0.00, median err 5.09px; claim ceiling goal-conditioned retrieval+warp endpoint sign control only, not purpose understood/agency/acting; owner blind goal-ID + eye verdict UNJUDGED, likeness UNKNOWN, step3 unseen FAIL stands, Q1-Q4 unanswered, no licence chosen.
Excluded from this sync: sealed blind key, one-core runner (contains anonymisation seed) and its metrics, videos/png/checkpoints/caches/pycache.
Next help: owner blind goal-ID for newborn lesson, purpose packet confirmation in plain English, acting data under Q1-Q4, Exam B owner-chosen moment. Do not add organs before purpose passes.

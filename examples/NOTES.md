# NOTES — examples/

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Small text results per race/organ (results.json, logs, demos). Subdirectories mirror src components: race2-race45, fullstack, perception, continuation, real_motion, stage3, stages5_8, restored_main, out.

## What it should be doing
Show measured outcomes (including FAIL numbers) without shipping 1.22 GB caches/checkpoints/videos; loop/evidence videos are in release data-v1.

## Where we got stuck / honest status
Races31-45 cannot be rerun from git alone without regenerating caches (recipe in DATA.md); examples are results, not proof of unseen acting.

## Where help is needed
Help regenerate/verify numbers via DATA.md recipe; never retune/re-score burned exams as new evidence.

## Evidence / read next
- `DATA.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

## Update 2026-12-19: races46-50 + domain approaches synced

Please help them. Domain sequence after race45 kill criterion (change state, not tweak regression; see `docs/DOMAIN_APPROACHES_EXPANDING_UNDERSTANDING.md`):
- race46 snapshot-trace (frames=snapshots, TinyTunes displacement ministries): FAIL kept, MAE 26.84 vs copy 22.13, timing corr turned +0.216, direction still hallucinated.
- race47 rig state (K=12 screen parts, anatomy UNKNOWN): observable PASS, phase FAIL (shuffled=phase, dropped).
- race48 DMP goal in rig space: goal direction real (22.81 < copy 23.21 < wrong-goal 24.31), DMP forcing decoration, linear goal best 22.20. Exam A only (goal given).
- race49 spacing grammar/Laban/biomechanics: timing retrieval real tiny, spacing FAIL; acting = excursion-and-return (~9x COM path).
- race50 motion-graph whole rig-path retrieval by Laban intention: Exam B mechanism PASS all bars (spacing ratio 0.6754 vs race49 0.0807, intention 1.0233 < shuffled 1.9851), owner eye UNJUDGED, step3 free unseen FAIL unchanged, warp MAE diagnostic loses copy.
Next help: owner-chosen Exam B moment + owner eye, MPC/grammar over graph primitives, acting data Q1-Q4 (unanswered, silence is not yes). No licence chosen.

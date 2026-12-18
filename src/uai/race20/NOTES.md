# NOTES — src/uai/race20 (race20)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
All 5 avatar loops replication + representation size optimisation; writes derived .uai artefacts.

## What it should be doing
Replicate every loop to owner eyes; feed later races' caches.

## Where we got stuck / honest status
Owner '100% pass', MAE 0.22-0.35; codec bound kept, not acting.

## Where help is needed
Regeneration recipe in DATA.md; do not claim acting from replication.

## Evidence / read next
- `docs/RACE20.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

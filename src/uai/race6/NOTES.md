# NOTES — src/uai/race6 (race6)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Blending clamp by construction (6A), identity descriptor v2 + hand-gate ground truth (6B), JEPA proper masked latent/EMA/anti-collapse (6C).

## What it should be doing
Make blending safe by construction; learn latent prediction properly.

## Where we got stuck / honest status
JEPA wins long horizon, loses short (bounded); identity thin margins.

## Where help is needed
Help JEPA/target design that preserves direction, tested vs copy/persistence baselines.

## Evidence / read next
- `docs/RACE6.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

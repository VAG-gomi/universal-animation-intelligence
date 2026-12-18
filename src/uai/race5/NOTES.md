# NOTES — src/uai/race5 (race5)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Schema/blending/latent/identity/hand/demo; identity descriptor vs decoys + painted-hand gate (5B/5C).

## What it should be doing
Separate identity from pose; gate hands/anatomy honestly.

## Where we got stuck / honest status
Bounded: descriptor/hand gates are evaluators, not generation; likeness UNKNOWN.

## Where help is needed
Help identity/anatomy as observers (never freezing gate) with owner-eye checks.

## Evidence / read next
- `docs/RACE5.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

# NOTES — src/uai/race33 (race33)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Confidence-gated velocity dynamics (cos<0.3 -> UNKNOWN hold, delta=0).

## What it should be doing
Move only where confident.

## Where we got stuck / honest status
FAIL kept: 85-87% held, froze by design (ratio 0.006). Closest written 'don't move' rule — Muse-written, not owner law.

## Where help is needed
Do not reintroduce hold/freeze gates as acting fix.

## Evidence / read next
- `docs/RACE33.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

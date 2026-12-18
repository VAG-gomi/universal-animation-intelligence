# NOTES — src/uai/race41 (race41)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
True 2D (x,y,t) attention + dimension identification 1-5D.

## What it should be doing
Remove 1D squeeze; model identifies dimension.

## Where we got stuck / honest status
FAIL: MAE 25.69 vs copy 22.13; oracle 19.24 beats copy (channel carries acting); spacing ratio 0.165; real-motion dimension ID weak (audit corrected).

## Where help is needed
Target formulation + undertraining help; audit before new architecture.

## Evidence / read next
- `docs/RACE41.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

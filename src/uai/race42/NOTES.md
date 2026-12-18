# NOTES — src/uai/race42 (race42)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Resolve race41 audit: cumulative target, anti-shrink, foreground weighting, rollout, d24+LN, probe redesign.

## What it should be doing
Fix target formulation honestly.

## Where we got stuck / honest status
FAIL: MAE 26.54, shuffled 26.34 beats main, ratio 0.203.

## Where help is needed
Shuffled beating main = kill signal; acting data/target is bottleneck.

## Evidence / read next
- `docs/RACE42.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

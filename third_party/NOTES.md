# NOTES — third_party/

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Modified Aigrim fork only (aigrim-uai-fork/, MIT LICENSE kept): continuous (x,y,t) attention, positional embeddings, t-causal mask, FFN/LN/continuous head/Adam/checkpoint; fork tests pass incl. gradcheck.

## What it should be doing
Test whether a better engine fixes unseen acting (race43/44).

## Where we got stuck / honest status
Engine is not the bottleneck: race43 shuffled beat main; race44 fork helps under forever-2D but still loses copy. Upstream Aigrim claims partly cosmetic/not reproducible (audits in docs/).

## Where help is needed
Do NOT modify Aigrim upstream; fork only. Help data/target, not engine cosmetics.

## Evidence / read next
- `docs/AIGRIM_V040_AUDIT.md, docs/RACE43.md, docs/RACE44.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

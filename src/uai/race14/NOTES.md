# NOTES — src/uai/race14 (race14)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Semantic pose transfer (A), world simulator v3 + grammar evaluator (B+C).

## What it should be doing
Transfer pose semantics; simulate world cause->body; evaluate grammar.

## Where we got stuck / honest status
Pose transfer FAIL (human pose model blind on B&W cartoons, detection 6-13%); simulator PASS bounded.

## Where help is needed
Help 2D/cartoon-native pose/acting representation, clean licences.

## Evidence / read next
- `docs/RACE14.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

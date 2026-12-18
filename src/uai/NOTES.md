# NOTES — src/uai/ (core modules + packages)

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
Core single-file modules: Stage-2 deterministic slice: parse instruction -> scene JSON -> validate -> sample keyframes (smoothstep) + forward kinematics -> SVG contact sheet/editable JSON -> rule evaluation; synthetic persistence-vs-linear prediction baseline. Packages: perception, continuation, real_motion, stage3, stages5_8, fullstack, race2-race45 — each has its own NOTES.md.

## What it should be doing
Be the editable, countable backbone (anatomy, joint limits, timing) that learned organs plug into; never paint final art.

## Where we got stuck / honest status
PARTIAL/bounded: keyword planner is a baseline, not intelligence; prediction synthetic only and does not feed construction; likeness not claimed. Owner eye failed code-drawn art (races 8-10).

## Where help is needed
Help connect learned motion/acting organs into this editable scene contract without breaking editability (preserve/modify/avoid).

## Evidence / read next
- `docs/ARCHITECTURE.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

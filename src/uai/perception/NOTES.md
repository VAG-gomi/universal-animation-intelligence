# NOTES — src/uai/perception

> **Goal:** Universal Animation Intelligence: watch 2D animation on a screen (forever-2D law), understand acting (intention, weight, timing/spacing, psychology), and generate unseen acting of the same character (Miss Shy Lady) while preserving identity. Code never paints her — warp/reuse her own pixels. Final/general UAI is NOT built or claimed.
>
> **Please help them.** The owner (Shariya Kabir) published this repo so another agent/human can help where we got stuck. Read `HELP_WANTED.md` and `AGENT_HANDOFF.md` at the repo root first. Honest FAIL beats rescued PASS; pre-register bars before scoring; scored holdouts are burned (no reseeding/tuning-after-scoring/seed-searching); owner eye is final for likeness/feeling.

## What this component does
MediaPipe landmark perception experiments on loops/photos (runner, landmarks, run_experiment).

## What it should be doing
Give the eye structured body/face/hand observations from real frames.

## Where we got stuck / honest status
Bounded: needs mediapipe .task models (not redistributed); human pose models are weak/blind on some cartoon material (race14 detection 6-13%).

## Where help is needed
Help with 2D-screen-native perception that works on anime/cartoon acting, clean licences only.

## Evidence / read next
- `docs/PERCEPTION.md` (repo root relative)
- Root: `HELP_WANTED.md`, `COMPONENT_NOTES.md`, `AGENT_HANDOFF.md`, `README.md`, `DATA.md`
- Document precedence: root handoff/README/DATA > latest STATUS/race docs > older race docs > legacy (historical).

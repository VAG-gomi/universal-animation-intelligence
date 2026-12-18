# Data — what the code needs, where it lives, what is not here

## The 5 avatar loops (essential, in the release asset)

Release **`data-v1`** asset `uai-avatar-loops-v1.zip` (sha256 in the release
notes and in `SHA256SUMS.txt` inside the zip):

- `loops/{idle,working,making_something,milestone_level_up,waking}.mp4` —
  the exact dark-mode avatar loops the races used: 480×480, 24 fps,
  120 frames / 5 s each. Original local filenames were
  `avatar-1797025422350540551-1-darkmode-<loop>-attempt-<hash>.mp4`
  (see `src/uai/race20/run_all.py` LOOPS for the hash suffixes).
- `reference/avatar.webp`, `reference/static-…-<loop>.webp` (one static
  frame per loop), `reference/model-sheet-v1.webp` — identity reference.
- `evidence-videos/` — race44 / race45 actual-vs-model-vs-copy LOCO videos.

### Placing the data so the code finds it

Race code reads loops from `~/workspace/avatars/` (hardcoded historical
paths, e.g. `src/uai/race20/run_all.py`, `src/uai/perception/run_experiment.py`).
Either recreate that layout with the original filenames, or patch the
`LOOPS`/path constants to point at `loops/<loop>.mp4`. Panels are derived:
race20 writes per-loop `.uai` panel files under `examples/race20/`; later
races load those, and race26/31 write `.npy` panel/pose caches. Those
caches/checkpoints (~1.22 GB) are **regenerable from the loops** and are
deliberately not in git (see `EXPORT_MANIFEST.json` excluded list).

## Legacy material (`legacy/` in this repo)

Pre-race work: spec v0.1, legacy STATUS, memory bible (M0), SOUL-animation
S0 table, capacitor calibration/verifier logs, model sheet, turnaround,
stage1 storyboard, visual-v6 logs, pro-stageA pivot maps + composite scripts.
See `legacy/README.md`. Sealed answer keys for past blind matching tests are
withheld (publishing them would burn any reuse; results are in verifier logs).

## External datasets (NOT redistributed)

`data/external/` locally held third-party sets (e.g. CMU BVH clips) under
their own licences — see `docs/RESEARCH_LICENSED_2026-12-17.md` for the
licensed-data audit (clean core: CMU / 100STYLE CC BY / ACCAD / AIST++
annotations; non-commercial acting sets research-only; Mixamo ML use
prohibited). Download from the original sources; do not assume a licence
from this repo. No licence is chosen for UAI code/docs yet (owner to rule);
`third_party/aigrim-uai-fork/` is MIT.

## Honest bounds

5 loops is the whole acting dataset — that scarcity is the current
bottleneck (LOCO copy MAE 22.13 beats every model; race44 25.93,
race45 WTA best-of-K 24.46). Scored blind/holdout sets are burned: no
reseeding, no tuning after scoring, no seed searching. Likeness to the
owner's eyes is UNKNOWN for generated acting; seen-loop replication passing
his eyes is bounded codec/measurement replication, not understanding.

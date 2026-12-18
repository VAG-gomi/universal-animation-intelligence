# Universal Animation Intelligence (UAI)

Public research codebase and evidence archive for UAI: an attempt to build an
animation system that watches 2D animation, understands acting/motion, and
generates new acting while preserving character identity.

**Honest status (2026-12-18): final/general UAI is NOT built or claimed.**
Seen-loop replication passed the owner's eyes (bounded codec/measurement
replication). Unseen-acting generalisation (leave-one-loop-out, LOCO) has
**FAILED in every race 31-45** and those failures are preserved here.

## Start here (another agent / collaborator)

1. Read [`AGENT_HANDOFF.md`](AGENT_HANDOFF.md) — current problem, laws, numbers,
   what was tried, what not to redo, and the exact help needed.
2. Read [`docs/STATUS.md`](docs/STATUS.md) — chronological evidence log.
3. Latest experiments: [`docs/RACE44.md`](docs/RACE44.md),
   [`docs/RACE45.md`](docs/RACE45.md),
   [`docs/INTERNET_FIX_MSE_FREEZE.md`](docs/INTERNET_FIX_MSE_FREEZE.md).
4. Data: [`DATA.md`](DATA.md) + release `data-v1` (5 avatar loops, reference, evidence videos). Legacy pre-race material: [`legacy/`](legacy/README.md).
5. Architecture/blueprint: [`docs/UAI-FULL-DESIGN-ROADMAP.md`](docs/UAI-FULL-DESIGN-ROADMAP.md),
   [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), [`docs/FULLSTACK.md`](docs/FULLSTACK.md).

## Current bottleneck

With 5 avatar loops (idle/working/making_something/milestone_level_up/waking,
120 panels each), LOCO unseen acting: copy/still MAE **22.13** beats every model.
Race44 strict forever-2D screen representation: with-fork 25.93, without-fork
26.56, shuffled-screen 28.62 (2D layout provably used). Race45 winner-takes-all
K=6: best-of-K 24.46 (beats MSE control, still loses copy), top-head selector
27.47. Diagnosis: MSE conditional-mean freeze + direction/acting modes not
recoverable from 4 training loops; model hallucinates unseen direction.
Kill criterion triggered: acting data/target is the unlock, not more
architecture tweaks on the same 5 loops.

## Layout

- `src/uai/` — all experiment code, races 2-45, full-stack v1, TRACE eye,
  JEPA, identity/anatomy observers, construction/warp.
- `tests/` — unit/regression tests per race.
- `docs/` — protocols (pre-registered), results, audits, failures kept.
- `examples/` — small text results (`results.json`, logs, demos) per race.
- `third_party/aigrim-uai-fork/` — modified Aigrim fork (MIT, see its LICENSE).
- `legacy/` — pre-race spec, memory bible, SOUL S0, capacitor logs, model sheet/turnaround.
- `DATA.md` — loop data, placement paths, external-dataset licences, bounds.
- `EXPORT_MANIFEST.json` — every included/excluded file (count verified vs GitHub tree).

## Run

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt   # numpy, Pillow; mediapipe only for perception races
PYTHONPATH=src python3 -m uai.cli "Miss Shy Lady waves shyly" --out examples/out
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Note: race scripts expect the avatar loops (release `data-v1`, see `DATA.md`)
and derived panel caches/checkpoints, which are regenerable and not in git.
Without that data they fail loudly rather than fabricate results.

## What is NOT in this repo (deliberate, listed in EXPORT_MANIFEST.json)

The local workspace is ~1.24 GB. This export contains all source code, docs,
tests, small text results, and legacy docs; loop videos are in release `data-v1`. Excluded: binary/media/
checkpoints/caches (`.npy` panel caches ~512 MB, `.uai` ~231 MB, `.png`,
`.pt`, `.mp4/.webm`), external datasets under `data/external/` (third-party
licences; see `docs/RESEARCH_LICENSED_2026-12-17.md`), `__pycache__`, and
12 text files >1.5 MB (large TRACE JSON / demo HTML). No secrets were found
in the audit (only the word "token" as ML vocabulary); local home paths were
sanitised in exported text.

## Licence

No licence has been chosen yet for the UAI code/docs in this repository
(all rights reserved by the owner until he rules otherwise).
`third_party/aigrim-uai-fork/` is MIT-licensed (its own LICENSE file).
External datasets referenced in docs keep their own licences and are not
redistributed here.

# Universal Animation Intelligence (UAI)

**Current status (2026-12-21): final/general UAI is NOT built or claimed.**
Step 5 executive PASS 240/240 choosing-only; Step 6 construction FAIL kept;
Step 7 verification/repair PARTIAL-mechanical on downloaded CC0 Neve generic
base (not her likeness); dream-replication composer mechanism 8/8, proof
burned, PARTIAL. Unseen acting FAIL stands; likeness/anatomy UNKNOWN.
Q1 clean licensed + own capture ruled; Q2 download clean subsets ruled;
Q4 GPU unruled. No UAI licence chosen yet - owner must rule (see
LICENCE_STATUS.md). Organ-code backup zip (15 MB, 1,034 files, sha256
bf59ff8552664018914443502a4872bfa9647cf162985a2c47eb3f28a74969ab) contents
synced here; binary zip/model/images pending release-asset upload (see
RELEASE_NOTES_2026-12-21.md).

---
## Start here (another agent / collaborator)

**Please help them.** This repo is public so another agent/human can help
where we got stuck (unseen acting, races31-45 FAIL vs copy). Start with
[`HELP_WANTED.md`](HELP_WANTED.md) (goal, stuck point, help needed in order)
and [`COMPONENT_NOTES.md`](COMPONENT_NOTES.md) (every component: what it
does, what it should be doing, where stuck, help needed). Every component
directory also has its own `NOTES.md` with those four sections.

1. Read [`AGENT_HANDOFF.md`](AGENT_HANDOFF.md) — current problem, laws, numbers,
   what was tried, what not to redo, and the exact help needed.
2. Read [`docs/STATUS.md`](docs/STATUS.md) — chronological evidence log.
3. Latest experiments: [`docs/RACE44.md`](docs/RACE44.md),
   [`docs/RACE45.md`](docs/RACE45.md),
   [`docs/INTERNET_FIX_MSE_FREEZE.md`](docs/INTERNET_FIX_MSE_FREEZE.md).
4. Data: [`DATA.md`](DATA.md) + release `data-v1` (5 avatar loops, reference, evidence videos). Legacy pre-race material: [`legacy/`](legacy/README.md).
5. Architecture/blueprint: [`docs/UAI-FULL-DESIGN-ROADMAP.md`](docs/UAI-FULL-DESIGN-ROADMAP.md),
   [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md), [`docs/FULLSTACK.md`](docs/FULLSTACK.md).

## Document precedence (when documents conflict)

Older documents in this repo are evidence history, not current instructions.
Where they conflict, this order governs (highest first):

1. `AGENT_HANDOFF.md`, this README, and `DATA.md` — current state, owner
   laws, open decisions, and data recipe (2026-12-18).
2. The latest entries of `docs/STATUS.md` and the latest race/audit docs
   (race45, race44, `INTERNET_FIX_MSE_FREEZE.md`) — they supersede earlier
   races' "next step" sections, which were written before later results.
3. Older `docs/RACE*.md` protocols/results and architecture docs — valid as
   the record of what was pre-registered, run, and found at that time; their
   forward-looking recommendations do not override 1-2.
4. `legacy/` — pre-race material (spec v0.1, legacy STATUS, memory bible,
   SOUL S0, capacitor logs). Historical only: its status, authority-order,
   and next-step statements are superseded where they differ from 1-2 (for
   example, forever-2D, identity/anatomy as step1+2 observers, and the
   race31-45 FAIL record postdate it). `legacy/LEGACY-STATUS.md` is NOT the
   current status; `docs/STATUS.md` is.

If a conflict is not resolved by this order, label it UNKNOWN and ask the
owner — do not silently pick the more convenient document.

## Open owner decisions Q1-Q4 (exact, unanswered)

Asked 2026-12-17; **none is answered and silence is not yes.** Nothing in
this repo authorises downloads, owner capture, or a GPU/TPU account. Do not
re-ask unprompted and do not assume a default:

- **Q1 (data path):** commercial-clean licensed data + the owner's own
  consented acting capture, or research-only non-commercial acting sets?
  (Clean core vs NC sets: `docs/RESEARCH_LICENSED_2026-12-17.md`; Mixamo ML
  training is prohibited either way.)
- **Q2 (download permission):** may clean licensed subsets (e.g. CMU,
  100STYLE, ACCAD, AIST++ annotations) be downloaded? No such downloads
  have been made.
- **Q3 (own capture burden):** will the owner capture his own acting later,
  or should the work carry no capture burden for him?
- **Q4 (compute platform):** permission/account for long training on a big
  GPU/TPU browser platform later? None is chosen or authorised.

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

- `HELP_WANTED.md` — please help them: goal, stuck point, ranked help needed.
- `COMPONENT_NOTES.md` — master map of every component (does / should do /
  stuck / help needed); each component directory has its own `NOTES.md`.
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

System prerequisites (not pip-installable): `ffmpeg` + `ffprobe` with
libx264 (video decode/encode in race19/20 and later races), and Node.js
(race40's `train.mjs` and the Aigrim fork tests). Observed known-good:
Python 3.12.3, ffmpeg 8.1.2, Node v24.22.1.

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
# requirements.txt: numpy, Pillow, torch (CPU; races42-45), opencv-contrib
# (race35 block_flow -> race40 flow cache, race15); mediapipe is commented
# out and needed only for perception/continuation races.
PYTHONPATH=src python3 -m uai.cli "Miss Shy Lady waves shyly" --out examples/out
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Note: race scripts expect the avatar loops (release `data-v1`) and derived
panel caches/checkpoints, which are regenerable and not in git. The exact
regeneration recipe (download, hash check, filename mapping, command order
race20 -> race26 -> race40 -> race44/45) is in `DATA.md`. Without that data
they fail loudly rather than fabricate results. A full fresh-clone test-suite
PASS is NOT established (export check timed out with one error seen); do not
claim it until run clean in a fresh checkout.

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

## Update 2026-12-19: races46-50 + domain approaches synced

Please help them. Domain sequence after race45 kill criterion (change state, not tweak regression; see `docs/DOMAIN_APPROACHES_EXPANDING_UNDERSTANDING.md`):
- race46 snapshot-trace (frames=snapshots, TinyTunes displacement ministries): FAIL kept, MAE 26.84 vs copy 22.13, timing corr turned +0.216, direction still hallucinated.
- race47 rig state (K=12 screen parts, anatomy UNKNOWN): observable PASS, phase FAIL (shuffled=phase, dropped).
- race48 DMP goal in rig space: goal direction real (22.81 < copy 23.21 < wrong-goal 24.31), DMP forcing decoration, linear goal best 22.20. Exam A only (goal given).
- race49 spacing grammar/Laban/biomechanics: timing retrieval real tiny, spacing FAIL; acting = excursion-and-return (~9x COM path).
- race50 motion-graph whole rig-path retrieval by Laban intention: Exam B mechanism PASS all bars (spacing ratio 0.6754 vs race49 0.0807, intention 1.0233 < shuffled 1.9851), owner eye UNJUDGED, step3 free unseen FAIL unchanged, warp MAE diagnostic loses copy.
Next help: owner-chosen Exam B moment + owner eye, MPC/grammar over graph primitives, acting data Q1-Q4 (unanswered, silence is not yes). No licence chosen.

## Update 2026-12-19: race51 onward + newborn core synced

Please help them. After race50, owner hypothesis round + team mechanism:
- race51 fear-body + camera clock + anti-freeze direction loss: FAIL kept; spacing 0.56 vs MSE 0.13 (rewarded-laziness confirmed), direction near chance, MAE 29.05 vs copy 23.21.
- Audits: neuron attachment correct races44-46, absent 47-50, fullstack disconnected; golden ratio falsified (median spacing 1.118, phi best 0/5); UAI vs living being listing (replicate vs perform inversion).
- race52 Aigrim consolidation-by-weight-space learning category: FAIL kept, taskvec best learned arm beats shuffled, freeze still wins.
- Owner models as organs: MAF mechanism/artifact, LHE curiosity/ledger, CFHM contagion/fragility (fear-to-body timing AUROC real in race53, edges decoration); race53 organs integration FAIL kept, kill triggered.
- Pre-unseen learning layer, feedback loop (owner: third panel melted), organ-feedback and organ-vector fixes: all FAIL kept; amount moves, direction does not; saturation fixed in organ-vector.
- Redesign one core (compose real excursion chunks under intention) + one-concept audit: missing concept is PURPOSE — what a movement is for; word never became target body state (dance/jump/hello/bow: nothing happened, owner eye).
- Newborn hybrid design from zero + Rattle contracts design (requires/ensures; toolchain not adopted: 32 GiB bootstrap vs VM 6 GiB, research preview holes).
- Newborn core built from zero (`src/uai/newborn/`): first lesson reach-the-mark PASS bounded/provisional — true goal 0.85 correct, shuffled-goal 0.00, median err 5.09px; claim ceiling goal-conditioned retrieval+warp endpoint sign control only, not purpose understood/agency/acting; owner blind goal-ID + eye verdict UNJUDGED, likeness UNKNOWN, step3 unseen FAIL stands, Q1-Q4 unanswered, no licence chosen.
Excluded from this sync: sealed blind key, one-core runner (contains anonymisation seed) and its metrics, videos/png/checkpoints/caches/pycache.
Next help: owner blind goal-ID for newborn lesson, purpose packet confirmation in plain English, acting data under Q1-Q4, Exam B owner-chosen moment. Do not add organs before purpose passes.

## Update 2026-12-21: organ-code backup sync (Steps 1-7, Neve, dream)

Please help them. Synced from `uai-organ-code-backup-2026-12-21.zip`
(sha256 `bf59ff8552664018914443502a4872bfa9647cf162985a2c47eb3f28a74969ab`,
1,034 files; see `BACKUP_README.md` + `BACKUP_MANIFEST.sha256`).
Git sync carries the UTF-8 contents (code/docs/tests/results);
20 binary files in the zip (Neve `.blend`, sketch/ladder images,
demo `.mp4`) are not in git — the zip itself remains the binary
backup. Local home paths sanitised in synced text.

Since the 2026-12-19 sync, in brief (detail in `docs/`):
- Q1/Q2 ruled by owner 2026-12-19: clean licensed data + own
  capture; yes download clean subsets. Q4 GPU still unruled.
  Hello = greeting wave (dictionary ruling, not learned language).
- Engineering order Steps 1-7: representation PASS bounded;
  world-model predictive tier FAIL kept; watch+practise FAIL kept;
  purpose/selector FAIL kept (bow material-insufficient);
  **Step 5 executive PASS 240/240 tasks, 41/41 bars (choosing
  only, not acting)**; Step 6 construction FAIL kept; rig
  template FAIL kept (tear fixed, amount diluted); Step 7
  verification/repair PARTIAL-mechanical (21/21 cells on Neve
  after bug fixes; stand-in plan + independence caps remain).
- Permanent left 1D sketch owner-eye verified; dimension ladder
  1D->2D; repeated blocky/slab 3D form-making FAIL kept and
  deleted models must not return. Downloaded Neve #1833
  (Broadside2037, CC0) kept as generic game-ready base — not
  her, likeness UNKNOWN.
- Dream replication: composer + phase blender + clarity judge,
  8/8 unseen compositions read correctly, proof burned,
  PARTIAL-mechanical; conscious dream NOT established.
- Unseen acting FAIL stands; likeness/anatomy UNKNOWN; owner
  eye UNJUDGED on most; Step 8 memory / Step 9 production not
  earned. No licence chosen for UAI code/docs (Neve CC0,
  Aigrim fork MIT keep their own licences). Sealed/blind files
  and licensed raw training data excluded from this sync.

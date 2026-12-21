# UAI organ-code backup — 2026-12-21

Backup of the UAI **code organs + tests + docs** only, made so the
project code survives deletion of `~/workspace/uai`.

## Contents (1031 project files + this file + manifest + requirements)

- `src/` — 240 files: 226 Python organ/code files, 13 Markdown, 1 MJS
- `tests/` — 75 Python test files
- `docs/` — 364 Markdown docs (incl. `docs/PACKAGE_MANIFEST.md`)
- `examples/` — 350 selected files (321 manifest + 29 test fixtures the manifest missed) from `docs/PACKAGE_MANIFEST.md`:
  runner scripts, small results/metrics/ledger JSON, permanent left
  sketch + legs ladder, CC0 Neve blend/demo, Step7 demo. Included
  because some tests read these result files.
- `README.md`, `.gitignore`
- `BACKUP_MANIFEST.sha256` — sha256 of every file in this zip
- `requirements-backup.txt` — Python packages the code imports

## NOT included (deleting everything loses these)

- Most of `examples/` (frame/PNG bulk, most videos/model attempts)
- `data/external/` licensed raw data (CMU conditional/no-redistribute,
  AIST hold, 100STYLE/ACCAD raw BVH) — excluded for licence reasons
- Sealed/blind/key files — excluded deliberately
- Owner GLB/Blender package uploads (Neve CC0 blend/demo IS included)
- Checkpoints/caches (`.npz/.pt/.pyc/__pycache__`) — regenerable
- No UAI licence file exists yet; owner must choose one before
  public sending. This zip is a private backup, not a release.

## Restore (fresh folder, nothing else needed for code)

```bash
unzip uai-organ-code-backup-2026-12-21.zip
cd uai-organ-code-backup
sha256sum -c BACKUP_MANIFEST.sha256
python3 -m venv .venv && .venv/bin/pip install -r requirements-backup.txt
PYTHONPATH=src .venv/bin/python -m uai.cli "Miss Shy Lady waves shyly" --out /tmp/uai_out
PYTHONPATH=src .venv/bin/python -m unittest discover -s tests
```

## Verified state at backup time (2026-12-21)

- All 420 Python files compile (301 src/tests + 119 example runners) (`compileall` OK).
- Test suite: 418 tests run, 412 pass, 1 expected failure,
  5 errors (torch not installed — race43/44/45/46/51),
  1 failure (`test_executive_fix3` expects old
  `dependency_blocked` reason; code now truthfully emits
  `task_abstain_all_mandatory_blocked` from the ledger fix —
  stale test, code behaviour is the intended one).
- Restored copy in a fresh folder: CLI smoke run OK (wave,
  8/8 checks); 418 tests, same 5 torch errors + 1 stale failure
  as original, plus 1 extra error (race2 needs licensed CMU BVH
  in data/external, excluded) and 2 skipped (data-dependent).
- Installing torch would be needed for the 5 torch tests;
  it is not in requirements because the current venv has none.

## GitHub sync note (2026-12-21)

This backup's UTF-8 contents were synced to
`VAG-gomi/universal-animation-intelligence` (main). The zip file
itself (sha256
`bf59ff8552664018914443502a4872bfa9647cf162985a2c47eb3f28a74969ab`)
and its 20 binary files (Neve `.blend`, sketch/ladder images,
demo `.mp4`) are not in git; local home paths were sanitised in
synced text, so `BACKUP_MANIFEST.sha256` hashes match the zip
contents, not every synced file. No UAI licence has been chosen;
Neve is CC0 (see `docs/OPEN_SOURCE_CHARACTER.md`), the Aigrim
fork is MIT. Sealed/blind files and licensed raw training data
remain excluded.

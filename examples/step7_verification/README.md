# Step 7 verification/repair (owner GLB)

Report: `../../docs/STEP7_VERIFICATION.md` (PARTIAL-mechanical, eye UNJUDGED).
Protocol: `../../docs/STEP7_VERIFICATION_PROTOCOL.md` (frozen, sha256 84db699f...).

- `verifier.py` measures exported bone tracks only vs purpose packet.
- `repair.py` one pose knob/round, <=3 rounds, wrong-word rejected.
- `construct_blender.py` Blender 4.0.2 pose params -> tracks (+ optional render).
- `run_step7.py` exam: plan hash before construction, sealed manifest,
  11-field ledger, C1-C5 scoring. NOTE: scored material burned; rerunning
  reproduces the exam, it does not earn a fresh claim.
- `make_media.py` before/after video + sheet from scored params
  (`BLENDER_BIN` env if blender not on PATH; xvfb-run if no GL context).

Outputs in `out/`: results.json, ledger.json, event_log.json,
step7_hello_walk_bow.mp4, verification_sheet.png.

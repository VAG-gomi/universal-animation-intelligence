# Restored main — pre-identity path (owner ruling 2026-12-17)

Owner: "Why aren't anything moving before identity add to codes
everything was so fine please restore"

## What was restored
Last good moving version = race26 full-detail learned main +
race28 fixed helper (K480), the path owner judged "Video 2 won"
and agreed to. Identity/anatomy components (races 29-36 gates,
descriptors, LOCO construction) are NOT in this path: grep of
src/uai/race26 + src/uai/race28 for identity/anatomy = 0 hits.
Those later races remain on disk as history, not main.

Main path: seed idle panel 2 -> phase-trajectory advance in
full-detail coefficient space (60x60 blocks, all 64 DCT freqs,
PCA K480) + race28 phase-specific residual helper.
Code: src/uai/race26/{learn,run}.py, src/uai/race28/{learn,run}.py

## Verification (re-measured from restored video)
Video examples/restored_main/actual_vs_restored_main_idle.mp4
(left actual, right restored main+helper; extracted left+right
from race28 K480 video, 60 frames, 24fps, 960x480):
- decoded mp4 MAE 1.3685 (pre-compression MAE 0.4020 main+helper,
  0.4463 main alone, copy-seed 12.9212)
- spacing median actual 2.0277, restored 1.9410, ratio 0.9573
  (moving, not frozen; race33 frozen ratio was 0.006)
- spacing corr 0.9997
- boundary16 actual 1.1011, restored 1.1017 (no ghost breaking;
  pre-compression 1.076 vs 1.074)

## Honest bound (unchanged)
Seen-loop memorised phase trajectory, not novel acting;
unseen/LOCO generalisation FAIL (races31-36) stands and is not
hidden by this restore. Helper learning not established per
race28 bars (most gain seed-residual removal). Owner verdict
on restored video pending.

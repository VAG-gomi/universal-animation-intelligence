# Race17 protocol — single-panel gate (pre-registered 2026-12-17)
Owner: first test with a photo; 1 photo = 1 panel/frame.
Gate: photo -> eye S_t (regions, pose-proxy, identity anchors,
composition, colour palette, lines) -> .uai representation ->
reconstruct panel from representation ONLY -> owner actual eyes
side-by-side verdict identity/composition/colour/line/detail/no_loss
-> learning locked until ALL pass.
Anti-cheat: original photo NOT stored in .uai (no declared reference;
single panel reference would be the answer). Declared detail layer =
quantized 8x8 DCT coefficients (measurement, like TinyTunes residual).
NPC reconstruct refuses original_path; isolated-dir reconstruction.
Bars: B1 intake image only, reject non-image/empty. B2 audit: no
stored entry equals original bytes/pixels. B3 replica MAE < palette-
only baseline and < shuffled-DCT control. B4 S_t contains regions/
anchors/composition/palette/lines. B5 learn() locked without all
PASS, unlocked only by full PASS verdict. B6 placeholder labelled
NOT OWNER GATE. Owner gate NOT RUN until owner photo + eyes.

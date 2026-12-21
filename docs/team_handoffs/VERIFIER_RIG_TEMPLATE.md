# Verifier handoff — rig template (independent, builder ≠ verifier)

Plain card: builder adds a Blender-style rig (bones, constraints,
keyframes) between executive and construction to fix Step 6's
shrunken amplitude and boundary tear. Your job: check the frozen
bars in `docs/RIG_TEMPLATE_PROTOCOL.md` against the builder's
report and numbers, recompute what can be recomputed, and give
one verdict per word. You did not build it; do not repair it.

## Read first (in order)

1. `docs/RIG_TEMPLATE_PROTOCOL.md` — frozen bars, stage
   causation A→B→C→D, anti-gaming, stop rules.
2. `docs/CONSTRUCTION_STEP6.md` — ledger baseline: direction
   cosine 0.95–1.00 pass; wave spacing 0.580, bow 0.792,
   walk 1.276; tear p95 wave 8.86, bow 8.30, walk 7.53 (bar 8);
   every answered word FAIL kept; eye UNJUDGED.
3. Builder report + results file for this round (named in it).

Do not open any blind key before owner judging. Do not read
builder code to rescue a claim the numbers do not support;
code reading is only for the audits listed below.

## Verify, mechanically

- **Freeze integrity**: template hash, packet hashes, chunk
  hashes, section ids match protocol §5–6 (wave/hello
  CMU 141_16 @0, walk Neutral_FW @15, bow CMU 113_02 @9);
  hash covers untracked/generated files. Scale 48 px/unit,
  cap 24 px, no per-word/per-chunk gain anywhere in report.
- **Stage arithmetic**: recompute B/A, C/B, D/C, D/A per word
  from reported A/B/C/D; check they multiply out. Culprit stage
  named in report must be the first failing boundary.
- **Bars, per word, never pooled**: cosine ≥0.70, excursion
  0.70–1.30, spacing 0.80–1.25, spacing corr ≥0.70, freeze
  ≤0.20, foldover 0, tear p95 ≤8 px, bg flow ≤0.5 px, area
  distortion p95 ≤0.25, max disp ≤24 px; stage bars B/A
  0.90–1.10, C/B ≥0.85, C/A spacing 0.80–1.25, bone length
  change ≤2%, weights sum 1±1e-6, keyframes 30/30 traced.
- **Calibration**: known-shift recovery 0.90–1.10 reported
  before pixel verdicts; raw D shown, no correction factor.
  Calibration missing/failed + pixel PASS claimed = reject.
- **Controls**: wrong/shuffled/freeze joint FAIL every word;
  dance/sit abstain, 0 frames; hello zero extra credit.
- **Audits**: grep path for paint/generate/direction-invent/
  identity-gate (must be none); determinism rerun identical;
  licences/provenance restated; waist-up, hand-down, anatomy
  UNKNOWN, bow material-insufficient bounds present.
- **Refute before PASS**: try the §6 gaming list against the
  actual numbers (scale change, easier section, smoothing/
  sharpening trade, measurer factor, pooling). A bar you did
  not try to break is not verified.

## Verdict labels (exact, per word + overall)

- `PASS-practise` — all bars + controls + calibration pass.
  Means rig connection and causation only, on burned sections.
  Never acting, likeness, fresh movement, or Step 7.
- `FAIL` — any bar fails; name culprit stage (B, C, D, tear,
  controls) and the exact number vs bar.
- `MEASURER-INVALID` — calibration failed/missing; pixel
  amplitude undecided, rig neither passed nor failed on D.
- `PARTIAL` — some words pass, some fail; list each. No pooling
  into an overall pass.
- `DOWNGRADE` — numbers pass but independence/freeze/audit
  evidence is builder-only or incomplete; say what is missing.

## Report shape (short, plain)

Lead with verdict per word in one table (word, D/A spacing,
tear p95, culprit stage, verdict), then: what was recomputed,
what was only read, gaming attempts tried and outcome, bounds
that still stand, one recommended next step with why. Failures
stay in the ledger; max 2 rig iterations per protocol §7 —
if this was iteration 2 and it failed, recommend shrink/stop,
not a third tuning round.

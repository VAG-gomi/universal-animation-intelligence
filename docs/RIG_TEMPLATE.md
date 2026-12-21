# Rig Template — FAIL kept, tear + causation fixed, amplitude culprit named

> Plain card: Blender-style rig now sits between executive and
> construction — region bones, constraints, 30 keyframes traced to
> recorded frames, smooth skinning weights. Plan is causal: made
> before selection, wrong/no plan abstains. Tear fixed (8.86→4.77
> wave, 8.30→2.42 bow, walk 7.53→3.72), direction strong
> (0.94–0.998). Amplitude still shrinks: culprit is now named
> exactly — stage C, skinning-weight dilution at serving cells
> (C/B spacing 0.59 wave, 0.73 bow), not keyframes (B/A = 1.00),
> not measurer calibration (0.985–0.988 recovery). FAIL kept,
> 2 iterations used (protocol cap), no tuning loop on burned
> sections. Dance/sit abstain. Eye UNJUDGED, likeness UNKNOWN,
> not acting, no Step 7.

Video: `examples/rig_template/rig_template.mp4` (labelled grid
rig|wrong|shuffled|freeze + bones overlay; local, CMU-derived).
Numbers `examples/rig_template/results.json`, template
`template.json`, protocol `docs/RIG_TEMPLATE_PROTOCOL.md`.

## Ledger trace (never from zero)

Carried: Step-5 executive PASS, packets, selector, same burned
sections (wave/hello 141_16@0, walk Neutral_FW@15, bow 113_02@9),
48px/unit, 24px cap. Wrong sections only: amplitude, tear,
plan bookkeeping.

Iteration 1: exact rigid projected-length enforcement destroyed
bow (B/A excursion 0.007) — 2D shortening is foreshortening
(bone rotating out of screen plane), not melt. Fix only that
section: stretch limit ≤+2%, shortening allowed. Iteration 2:
B/A wave/bow = 1.00/1.00. Protocol bone-length-change ≤2% bar
is jointly unattainable with B/A on projected motion (recorded
foreshortening exceeds it); reported in constraint_report,
reviewer to rule — not silently dropped.

## Stage causation A→B→C→D (spacing ratios)

| word | B/A keyframe | C/B weights | D/C pixels | D/A | cos | tear |
|---|---|---|---|---|---|---|
| hello=wave | 1.000 | 0.593 | 0.833 | 0.493 | 0.941 | 4.77 |
| walk | 0.792 | 1.075 | 0.807 | 0.687 | 0.967 | 3.72 |
| bow | 1.000 | 0.732 | 0.953 | 0.698 | 0.998 | 2.42 |

Walk B/A 0.79: serving-part definition mismatch (Step-6 parts
7/9/11 duplicate l_ankle; rig lower bones are l/r mean) +
stretch limit — named, not hidden. Controls wrong/shuffled/
freeze joint-FAIL every word. Calibration known shifts
2/4/8/16px recovery 0.987/0.988/0.988/0.985 PASS.

## Next honest section (new protocol, fresh material)

Stage C only: serving-region weight concentration (vertex-group
painting from part regions, sharper falloff traded against tear
in the open), then fresh sections + owner blind eye. Do not
rebuild executive/selector/keyframes. Bow fresh supply still
MATERIAL-INSUFFICIENT.

Licences as Step 6. Anatomy UNKNOWN region bones, waist-up,
hand-down bounds stand.

## Reviewer downgrade (kept whole)
FAIL confirmed recomputed. Claims downgraded: causation not fully
fixed (walk first fails B; D loses 17–24% wave/walk; calibration
was global-shift, not protocol per-region); plan causal weakened
(runner overwrites plan word, plan hash identical all words);
bone-length unattainability shown only this geometry. Tear p95
real bounded, max neighbour step >8. Amplitude worse than Step6
wave/bow — tear bought with amplitude. Stop: 2 iterations cap.

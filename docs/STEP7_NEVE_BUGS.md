# UAI Step 7 — Neve Bug-Fix Fresh Run (builder report)

**Verdict: PARTIAL-mechanical.** Step 7 verification/repair on Neve CC0
authored clips hello/walk/bow under the bug-fix protocol
(`docs/STEP7_NEVE_BUGS_PROTOCOL.md` sha256
`cbebd7695f6ebb8d2100bdd0738fe42fa04274ac48cee3e0ad9317ddbefcae16`),
verdict as scored: **21/21 required cells PASS** mechanically, clean
false alarms 0, exact 21-cell set verified — capped at
PARTIAL-mechanical for two named reasons: (1) plan provenance is
**stand-in-labelled**, not a Step 5 executive artifact (protocol §9);
(2) **independence attestation is absent** at builder scoring —
a distinct-session reviewer must audit the builder session/code paths
(protocol §10). Generic Neve CC0 model, **not her**; likeness
**UNKNOWN**; owner eye **UNJUDGED**; not acting; solar **1/5 UNKNOWN
unchanged**; **Step 8 not earned** (needs owner ruling).

Builder attestation: builder session
`8f11928c-1ce1-48f4-9d2d-7dec31952562` attests it did **not** read
`examples/step7_neve_bugs/sealed_faults.json` manually, directly, or
via tool output, and did not ask another agent to reveal it. Only
orchestrator code loaded it, in exam mode, after freeze-manifest
verification, calibration 21/21 verification, and commitment-hash
verification (`60d096450f798a422e420bfbcd2d33d5a244aaf5f255968c71ffffc382ecf3a4`,
sealed load count 1, score once). Calibration mode never opened the
sealed file. Verifier session `9ae4140e-22fa-4e6b-86ea-20a0e85c85d5`;
reviewer session UNKNOWN (not yet run).

## Per-word / per-fault results (exam, no pooling)

| cell | verdict | detected (span) | rounds | amp ratio pre→post | skate m pre→post | freeze run pre→post |
|---|---|---|---|---|---|---|
| hello_freeze | PASS | freeze [17,34] | 1 | 1.013→1.013 | 0.000→0.000 | 18→3 |
| hello_shallow | PASS | shallow [0,56] | 1 | 0.339→1.017 | 0.000→0.000 | 3→3 |
| hello_foot-skate | PASS | foot-skate [0,56] | 1 | 1.013→1.013 | 0.102→0.000 | 0→3 |
| hello_wrong-word | PASS | wrong-word [0,56] | 0 | −0.001→— | 0.000→— | 9→— |
| hello_shuffled | PASS | shuffled [0,56] | 1 | 1.013→0.996 | 0.000→0.000 | 2→4 |
| hello_clean | PASS | none | 0 | 1.013→1.013 | 0.000→0.000 | 3→3 |
| walk_freeze | PASS | freeze [14,32] | 1 | 0.988→0.988 | 0.003→0.011 | 19→0 |
| walk_shallow | PASS | shallow [0,56] | 1 | 0.435→0.977 | 0.260→0.007 | 0→0 |
| walk_foot-skate | PASS | foot-skate [0,56] | 1 | 1.196→1.016 | 0.023→0.000 | 0→0 |
| walk_wrong-word | PASS | wrong-word [0,56] | 0 | 0.000→— | —→— | 9→— |
| walk_shuffled | PASS | shuffled [0,56] | 1 | 0.988→0.988 | —→0.006 | 2→3 |
| walk_clean | PASS | none | 0 | 0.988→0.988 | 0.003→0.003 | 0→0 |
| bow_freeze | PASS | freeze [11,28] | 1 | 1.000→1.000 | 0.000→0.000 | 18→6 |
| bow_shallow | PASS | shallow [0,56] | 1 | 0.410→1.000 | 0.000→0.000 | 9→9 |
| bow_foot-skate | PASS | foot-skate [0,56] | 1 | 1.000→1.000 | 0.077→0.000 | 0→9 |
| bow_wrong-word | PASS | wrong-word [0,56] | 0 | −0.000→— | 0.000→— | 3→— |
| bow_shuffled | PASS | shuffled [0,56] | 1 | 1.000→0.900 | 0.000→0.000 | 2→9 |
| bow_clean | PASS | none | 0 | 1.000→1.000 | 0.000→0.000 | 9→9 |
| dance_abstain-word | PASS | abstain-word | 0 | — | — | — |
| sit_abstain-word | PASS | abstain-word | 0 | — | — | — |
| novel_abstain-word | PASS | abstain-word | 0 | — | — | — |

Localisation overlap (scorer-computed from detected span vs injected
range) = 1.000 for every fault cell; freeze detected spans exactly
match injected spans. All repairable cells repaired in 1 round.
Wrong-word cells detected and abstained (rounds 0, no repaired clip).
Clean cells detected `none`, rounds 0, repaired hash = faulted hash
(clean abstention would be FAIL, fixture-tested). Abstain words
derived through the same `handle_word` entry point/rule as in-scope
words (`packet_found=false`, `motor_available=false`, frames_out 0,
no clip/track file in the output listing, scorer-verified).

## Hello §5.3 and freeze/shuffled §5.4 measurements

- hello_freeze (wave-regeneration-from-plan, injected span [17,34]):
  hand.R reversals **4** (≥2), lateral excursion **0.176 m** (≥0.08),
  raised fraction **1.000** (≥0.80); serving-bone RMS **4.161°**
  (≥1.0), frame coverage **0.889** (≥0.50), segment hash differs
  (required and scorer-verified), boundary jump ratio 0.108 (≤2.0).
- walk_freeze: RMS **1.634°**, coverage **1.000**, boundary ratio
  1.502, skate post 0.011 m (<0.02).
- bow_freeze: RMS **3.725°**, coverage **0.944** over serving bones
  Spine/Spine1/Spine2/Neck/Head — the prior empty-active-set UNKNOWN
  is closed (active set is the plan serving-bone set, non-empty by
  schema; bow span on a slope). Boundary ratio 1.784.
- Shuffled repair (now required and tested, §7): reorder by plan
  signature template + frame-to-frame continuity (seed/order never
  read), then declared transform — hello scale 0.94 (RMS 5.257°,
  coverage 0.877), walk time-warp 1.03 (RMS 3.234°, coverage 0.895,
  skate post 0.006 m), bow scale 0.90 (RMS 0.731°, coverage 0.579;
  bars RMS ≥0.5°, coverage ≥0.50). Segment hashes differ, verified.
  Shuffled continuity ratios (max jump / 75th-percentile jump,
  declared before scoring — see interpretations): hello 1.442,
  walk 1.068, bow 1.210 (≤2.0); jump mean/max bars also pass.

## Bug fixes verified in this run (Appendix A correspondence)

- Strict parser (§2/§3): exact schema, no aliases/defaults anywhere
  in the load path (code audit in freeze manifest: zero `.get(`
  occurrences in parser/verifier/repair/scorer); **20/20 negative
  tests abort** with JSON-path messages, logged in the manifest.
  The sealed file parsed under the strict schema on first load —
  no prior-exam defaults were substituted for any cell.
- Scorer (§6): recomputes every bar from track files and evidence
  lists/hashes; no trusted booleans (evidence with `*_ok`/`*_pass`/
  `*_verified`/`localisation*` keys is rejected); exact 21-cell set;
  computed localisation for all fault cells; whitelist and per-cell
  geometry verified from evidence; abstain verified from entry
  trace + output listing; `hash_differs` required and verified for
  freeze/shuffled/shallow/foot-skate; **29/29 fixtures** produce the
  stated verdicts (incl. clean-abstain FAIL, shuffled-abstain FAIL,
  shallow localisation span FAIL, one-cell geometry FAIL with others
  unaffected), logged in the manifest before calibration.
- Calibration separation (§8): calibration wrong-word mapping is a
  permutation derangement (hello→bow, walk→hello, bow→walk);
  sealed mapping revealed after scoring is not a permutation
  (hello→bow, walk→bow, bow→hello) — mappings differ by
  construction. Calibration novel word `clap` (burned set); sealed
  novel word revealed as `lunge` — differs. No freeze span, shallow
  scale, skate ramp, or shuffle seed exactly matched between
  calibration and sealed. Two honest coincidences for reviewer
  ruling: (a) the single hello wrong-word source (`bow`) coincides —
  given the sealed mapping shape and the derangement constraint at
  least one single-word source coincidence is mathematically forced,
  and the mapping as a whole differs; if §8.2 is read per-word,
  hello_wrong-word independence fails (verdict already capped
  PARTIAL-mechanical either way). (b) Three construction parameters
  coincided with calibration choices (hello raise 147°, walk stride
  0.46 m, walk arm swing 19°); fault instances all differed.
- Freeze manifest (§11) incl. media code, parser negative-test log,
  fixture log, detector thresholds, baseline geometry, Step 5
  artifact hash — written before calibration scoring and
  re-verified before exam sealed load. Exam scored once; sealed
  instances are now burned and must not be reused.
- Calibration: attempt 1 scored 18/21 (all three shuffled cells
  FAIL — continuity-only reorder produced wrong timing/signature;
  failure kept in the record). The wrong section was traced
  (minimal-path cost is not clip timing) and fixed on seen material
  only: signature-template assignment + continuity local search,
  retry-from-faulted rounds (transforms never compound). Attempt 2:
  **21/21**, then exam. Calibration attempts are counted in
  `calibration_attempts.json` (2).

## Plan provenance (§9)

Real Step 5 artifact attempted first:
`src/uai/newborn/executive.py` sha256
`45eae6db94c93801414935ff0a54337eff7da584ebb42ffccfb1a0d731a34aad`
(unchanged before/after; exam `examples/executive_step5/run.py`
sha256 recorded in manifest). `route_task` per word emitted
routing/status/nodes/cost only — none of the §2.3 packet fields
(amplitude target/unit, key event, serving bones, tolerances).
Plan packets are therefore `stand-in-labelled`; no Step 5 fields
were fabricated. This caps the verdict at PARTIAL-mechanical unless
the owner explicitly rules the stand-in acceptable.

## Geometry / non-damage (§5.6)

Per-cell geometry snapshots immediately before/after each of the 21
cells (seq strictly increasing): VRM geometry hash and VRM sha256
recomputed from file bytes at each snapshot, counts equal to the
freeze-manifest baseline (vertex 5915, face 9101) in every cell;
Blender batch geometry hash constant
`3db5ae35b23bb1fd7aca189e45fc860d1970e273603b66c8a9b249e9b1534100`
equal to the baseline probe. VRM sha256
`e63696d83a75d02d977f1687ac635d7a4a7ed6e00a6caa6ceb66bb4aec27f306`
unchanged. Left sketch
`examples/design_sketch/settei_sketch.webp` sha256
`b7243fcdf6030b709af011dad9326f84887f1cdd000cb578ef2d076c4e608bb3`
and mtime unchanged pre/post. No form/geometry fix; pose/animation
only; never blocky. Walk skate is the §5.7 in-place interpretation:
residual of stance-foot travel against declared stance speed per
contact (<0.02 m), not a ground-truth locomotion claim.

## Solar, vetoes, downgrades

Solar enters and leaves at **1/5, UNKNOWN unchanged**; per-cell
C1–C5 discipline cells are derived by the scorer from evidence
(all charged in this run) and are not a solar promotion. No veto
fired. Downgrades (caps): independence attestation absent;
stand-in plan. Interpretations declared before scoring, recorded in
the freeze manifest: shuffled continuity ratio denominator is the
75th-percentile jump (max/median fails even clean hello 3.08 and
bow 2.58 in prior seen material, so the median denominator cannot
be the shuffled bar; freeze boundary ratio keeps the exact §5.2
median definition); geometry snapshot method as above; walk
shuffled transform is time-warp rather than amplitude scale (a
scale strong enough for non-identity RMS would break the
stance-travel skate bar).

## Video / sheet

Video (hello/walk/bow freeze before→after from scored tracks,
labelled generic Neve CC0 / not her / eye UNJUDGED):
`examples/step7_neve_bugs/out/step7_neve_bugs_hello_walk_bow.mp4`
sha256 `75e0dbc0ee6481cc35733c85db231c8eb00c50b37bc6ae41ad54548ec9a3befd`
(342 frames). Verification sheet:
`examples/step7_neve_bugs/out/verification_sheet.png` sha256
`db15308d1f674def76e461ff14dfb82cabbc8f50ced20f3c4617e6f30a23d738`.
Media code was frozen in the manifest before calibration and not
changed after scoring.

## Hashes and sessions

- Protocol: `cbebd7695f6ebb8d2100bdd0738fe42fa04274ac48cee3e0ad9317ddbefcae16`
- Sealed commitment: `60d096450f798a422e420bfbcd2d33d5a244aaf5f255968c71ffffc382ecf3a4`
- Freeze manifest: `examples/step7_neve_bugs/freeze_manifest.json`
  sha256 `2a4ab85d5e0d655df5c2e5f04811a40b850a9adb66ce29555287a1ec3b46d206`
- Calibration config file sha256
  `990b2bfc2c7247142a62ad8d6f7d6845881c17a00c5d86db18805827613a846e`
- Exam results `out/results.json` sha256
  `a96ac2a99d88df55e8b52fbd8459ff18e85f82f028c357626fc62598245ba13c`;
  ledger `out/ledger.json` sha256
  `e6fdc4dc06fe9653197a4dc5ffd723614282c44279126e63bb163c0a223f2eb0`
  (media entry appended after scoring, no rescore);
  evidence `out/evidence.json` sha256
  `e3388dc4bc16583c9b445ca5fde891ef91250df95905c5452d746305f05ff839`;
  calibration results `out_calibration/results.json` sha256
  `a3d00cb8d7d518b3ce79e1de8cddfaa21d4be1b640c125cfe3267c4a3aeb80c3`
- Scorer v3.0.0 sha256
  `8bd32e6beba1b1a7aed6d5e931b40d5816f00f3a8eaac5f1bb40661b2846cd2c`
- Plan packet sha256: hello
  `3e23e59778cb47d8c7a555df5576e033ccb346c5aa88e67caca29f18309d3574`,
  walk `3d3118b73f726e50994261576a472ff12a5688ed1f62d782c3d082c5d6788405`,
  bow `b931b376c419175163093bd1da42423aee98f6c702f06780a1e57b179144719f`
- Sessions: verifier `9ae4140e-22fa-4e6b-86ea-20a0e85c85d5` ≠ builder
  `8f11928c-1ce1-48f4-9d2d-7dec31952562` ≠ reviewer (UNKNOWN, pending)

Revealed sealed parameters (burned, in ledger after scoring):
freeze spans hello [17,34], walk [14,32], bow [11,28]; shallow
0.35/0.43/0.41; skate ramps 0.102/0.128/0.077 m; wrong-word
hello→bow, walk→bow, bow→hello; novel word `lunge`.

## What is NOT authorised next

Without owner ruling: Step 8, acting, likeness claims, form fixes,
rescoring/retuning on this material, reuse of revealed instances,
or treating this PARTIAL-mechanical verdict as PASS. Reviewer
attestation (distinct session) and the §8.2 coincidence reading
remain open for reviewer/owner ruling. Failures kept and named;
knowledge and repair mechanisms carry forward, only fresh proof
resets.

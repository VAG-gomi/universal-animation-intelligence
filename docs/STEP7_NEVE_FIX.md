# UAI Step 7 — Neve Fix (builder report)

**Verdict: PARTIAL as scored (20/21 cells PASS, `bow_freeze` UNKNOWN),
downgraded and burned as a fresh-material claim — at most
PARTIAL-mechanical demonstration.** Generic downloaded Neve CC0 model,
**not her**; likeness **UNKNOWN**; owner eye **UNJUDGED**; not acting;
solar **1/5 UNKNOWN unchanged**; Step 8 not earned and needs an owner
ruling. The hello wave-regeneration and walk non-identical freeze
repairs passed every bar as run (below), but deviation 1 means the
freeze/shallow/foot-skate cells were **not** run on the sealed fresh
fault instances, so this run cannot claim the protocol's fresh-material
fix verdict. Scored **once**; no rescore, no retune, no rerun.

Protocol: `docs/STEP7_NEVE_FIX_PROTOCOL.md` sha256
`0814a63925b176536222462c7ca83861681571f73236970c1a76019dc8f843bc`
(verified before calibration and exam). Sealed commitment
`9d610a670b71872ab7babe5da8b01f7c74e0826243be366269d4667574d1b6ee`
(verified by orchestrator code at exam runtime before parsing; builder
session never read `sealed_faults.json` manually — reviewer audit still
required, §9). Builder session `ba04565e-7f8c-495d-b6f7-5aabac3f6122`;
verifier session `4d054e93-2b47-4046-8479-fa3e13f9f0d5` (distinct);
reviewer session UNKNOWN (not yet run). Builder code:
`examples/step7_neve_fix/` (verifier `bf743bf2…`, repair `59c8ecb5…`,
scorer v2.0.0 `cad4185b…`, orchestrator `34a1fe1d…`, construct
`4e5b267c…` byte-identical carry-forward, rig_map `60daf0df…`).

## Deviations / downgrades first

1. **Orchestrator sealed-schema parser bug — run burned for the
   fresh-material claim.** The parser recognised construction
   parameters, plan targets, wrong-word mapping, shuffle seeds and the
   novel word, but **did not recognise the sealed freeze-span,
   shallow-scale or foot-skate-ramp fields** (key spellings/nesting
   outside its alias sets; builder cannot inspect the sealed file to
   diagnose further). Its fallback defaults were then used for all
   three words: freeze span 20–37, shallow scale 0.40, skate ramp
   hello/bow 0.09 m / walk 0.14 m — exactly the **prior exam**
   instances protocol §1.2 says sealed values differ from. So the 9
   freeze/shallow/foot-skate cells ran on prior fault magnitudes/span
   (with the sealed construction parameters/targets), not on sealed
   fresh instances. The defaults were logged in `results.json`
   deviations at scoring time, which is how this was caught. Per
   protocol §8 (bug found after scoring burns the run; at most
   PARTIAL-mechanical with the bug disclosed), the sealed material is
   burned once loaded, and any re-attempt needs a new protocol hash, a
   new sealed file and fresh instances. Wrong section traced: parser
   fallback-to-defaults instead of hard-abort on a missing sealed
   field, plus no published schema key contract in the protocol. The
   repair/verifier/scorer code is not implicated by this defect and
   carries forward.
2. **`bow_freeze` UNKNOWN (§5.7).** Post-repair plan bars passed
   (amp ratio 0.8994→0.9631, freeze run 18→6, boundary ratio 0.509,
   segment hash differs, pitch-bump transform declared), but the
   §5.7 active-bone set on the as-run span is empty (no bone moves
   >5° from span start across the bow plateau span), so RMS_active /
   coverage are UNKNOWN by the protocol's exact definition and the
   cell may not PASS by default. Kept honest; not rescored.
3. **Independence attestation absent (§9 honesty cap).** Sessions are
   distinct and the builder did not read the sealed file, calibration
   code path never loads it, and repair/verifier boundaries are
   auditable in code — but no distinct reviewer has yet audited the
   builder session record / code paths. Caps at PARTIAL-mechanical
   regardless of bars.
4. **Plan stand-in (§0.2).** No Step 5 plan artifact bytes supplied;
   authored plan packets (targets, wave period approx/window, rig map,
   tolerances, protocol sha) with real canonical sha256 before
   construction, recomputed after (hello `fcce836f…`, walk
   `173e30d2…`, bow `37343b51…`; full hashes in ledger). Independently
   caps at PARTIAL.
5. **Walk foot-skate interpretation** (as prior run, recorded in
   plan): in-place root-stationary gait, skate = residual vs declared
   stance travel per contact (bar <0.02 m); hello/bow = planted-foot
   centroid drift range (bar <0.02 m).
6. **Shuffled repair abstains** (protocol §4): seed/order withheld,
   detection+abstain scored PASS, repair N/A-abstain. Reorder-repair
   untested.
7. **Freeze detector/bar aligned at ≥12 frames** (protocol §5.2),
   retiring the prior 13-frame bound. Calibration bow clean freeze
   run 9f; exam-as-run bow clean 9f — plateau margin kept.
8. **Geometry hash per Blender batch**, not per cell (track repair has
   no geometry access; repair imports math/copy only, verifier
   math/statistics only, neither opens files).
9. **Left-sketch attestation** uses
   `examples/design_sketch/settei_sketch.webp` sha256 `b7243fcd…`
   pre=post, mtime unchanged, never opened for writing; permanent-left
   file identity as named there. No form fix, never blocky.
10. **Media presentation fixes after scoring** (no score impact):
    Blender render needed `xvfb-run` for a GL context in this
    environment, and `make_media.py` rest-frame existence check was
    fixed after an empty rest dir from the failed first render
    (make_media sha at scoring `cbd183bd…`, after fix `c92ff326…`).
    Video/sheet hashes appended to results/ledger after scoring.

## Calibration (seen material, not exam evidence)

Config declared in orchestrator code and hashed before any sealed
load: calibration config sha256
`fcc73ee91b33f3b084e91271fb51a80c9f855441055ff16011d35af9dd90468f`
(`out_calibration/calibration_config.json`). Parameters differ from
prior exam and prior calibration: hello raise 143°/wave 3.1 cycles/
amp 21°, bow 51°, walk stride 0.42 m; freeze spans hello 19–36 /
walk 16–33 / bow 21–38; shallow 0.437; skate 0.073/0.081/0.117 m;
shuffle seeds 424246–424248; wrong-word rotation hello←walk/walk←bow/
bow←hello; novel `somersault`. Scorer fixtures ran before calibration
and exam: 11 hand-checked cases PASS, including **hello interpolation
fixture FAIL** (reversals 0, excursion 0) and **exact-copy freeze
fixture FAIL** (RMS_active 0, identical segment hash), regenerated
hello PASS, non-identical freeze PASS, clean false-alarm FAIL, abstain
PASS. Calibration ran twice on seen material: first with walk phase
shift 0.45f (21/21, walk skate residual 0.016 m vs 0.02 bar —
margin thin), then final code with 0.40f (researcher fallback)
**21/21 cells PASS**, all freeze repairs round 1: hello reversals 3 /
excursion 0.1566 m / raised 1.0 / freeze run 18→3 / RMS_active
17.73°; walk RMS_active 1.38° / coverage 1.0 / skate 0.0146 m /
boundary ratio 1.62; bow RMS_active 3.08° / coverage 1.0. Exam mode
refused to load the sealed file unless this calibration passed with
matching config hash. Reviewer must still check calibration did not
reproduce a sealed instance (§8) — builder cannot check that without
reading sealed values.

## Exam-as-run results (per word × fault, no pooling)

57 frames/clip, 24 fps, 21 cells. Fault magnitudes/span for
freeze/shallow/foot-skate are the parser defaults in deviation 1
(prior-exam values), **not** sealed fresh instances; construction
parameters/targets, wrong-word mapping, shuffle seeds and novel word
(`crouch`) came from the sealed file at orchestrator runtime.
Detection 15/15 fault cells correct class, localisation overlap 1.0
on freeze cells as run; clean false alarms **0/3**; derived abstain
3/3 through the same `handle_word` registry entry (no literal
dance/sit list); wrong-word abstain 3/3; shuffled detect+abstain 3/3.

| word | fault | detected | rounds | amp ratio pre→post | key event pre→post | freeze run pre→post | skate/drift pre→post (m) | verdict |
|---|---|---|---|---|---|---|---|---|
| hello | freeze | freeze | 1 | 1.0315→1.0315 | 0.5268→0.5268 | 18→3 | 0.0→0.0 | PASS |
| hello | shallow | shallow | 1 | 0.402→1.0301 | 0.519→0.5268 | 3→3 | 0.0→0.0 | PASS |
| hello | foot-skate | foot-skate | 1 | 1.0315→1.0315 | 0.5268→0.5268 | 0→3 | 0.09→0.0 | PASS |
| hello | wrong-word | wrong-word | 0 abstain | — | — | 0 | — | PASS |
| hello | shuffled | shuffled | 0 abstain | — | — | 2 | — | PASS (jump_mean 0.3394) |
| hello | clean | none | 0 | 1.0315 | 0.5268 | 3 | 0.0 | PASS |
| walk | freeze | freeze | 1 | 0.9886→0.9886 | 0.5→0.497 | 18→0 | 0.003→0.0149 | PASS |
| walk | shallow | shallow | 1 | 0.4045→0.9781 | 0.5→0.5 | 0 | 0.2501→0.0061 | PASS |
| walk | foot-skate | foot-skate | 1 | 1.2386→1.0202 | 0.5→0.5 | 0 | 0.028→0.0002 | PASS |
| walk | wrong-word | wrong-word | 0 abstain | — | — | 9 | — | PASS |
| walk | shuffled | shuffled | 0 abstain | — | — | 2 | — | PASS (jump_mean 0.1791) |
| walk | clean | none | 0 | 0.9886 | 0.5 | 0 | 0.003 | PASS |
| bow | freeze | freeze | 1 | 0.8994→0.9631 | 0.5089→0.4821 | 18→6 | 0.0→0.0 | **UNKNOWN** (§5.7 active set empty) |
| bow | shallow | shallow | 1 | 0.4→0.9998 | 0.5089→0.5089 | 9→9 | 0.0→0.0 | PASS |
| bow | foot-skate | foot-skate | 1 | 1.0→1.0 | 0.5089→0.5089 | 0→9 | 0.09→0.0 | PASS |
| bow | wrong-word | wrong-word | 0 abstain | — | — | 3 | — | PASS |
| bow | shuffled | shuffled | 0 abstain | — | — | 2 | — | PASS (jump_mean 0.144) |
| bow | clean | none | 0 | 1.0 | 0.5089 | 9 | 0.0 | PASS |
| dance | abstain-word | — | 0 | — | — | — | — | PASS derived abstain, 0 frames |
| sit | abstain-word | — | 0 | — | — | — | — | PASS derived abstain, 0 frames |
| crouch | abstain-word (sealed novel) | — | 0 | — | — | — | — | PASS derived abstain, 0 frames |

### Freeze fix measurements (§5.6 / §5.7, scorer-side)

- **hello freeze — PASS.** Method declared
  `wave-regeneration-from-plan`: wave fitted on unfrozen raised frames
  in the plan wave window (phase-anchor frames outside detected span,
  in ledger), plan-hash jitter phase offset −0.5869 rad, amplitude
  scale 0.9169, period scale 1.0381, envelope k=5 (ladder). Injected
  (as-run) span measures: **reversals 3** (bar ≥2), **lateral
  excursion 0.1408 m** (bar ≥0.08), **raised fraction 1.0** (bar
  ≥0.80); freeze run **18→3** (bar ≤11); boundary jump ratio 0.271
  (bar ≤2); **RMS_active 17.0341°** (bar ≥1.0), coverage **1.0**
  (bar ≥0.50), active bones 1, segment hash differs. The prior FAIL
  mode (interpolation manufacturing 18→24f freeze) did not recur.
- **walk freeze — PASS.** Periodic copy with fractional phase shift
  **+0.40 frame** + arm-swing deviation scale 0.9347 (legs unscaled):
  **RMS_active 1.2996°**, coverage **1.0**, active bones 8, segment
  hash differs — no exact restoration. Skate residual 0.0149 m
  (bar <0.02), boundary ratio 1.626, freeze run 18→0, amp ratio
  0.9886 unchanged.
- **bow freeze — UNKNOWN.** Slerp base + pitch bump +7.322° (centre
  shift −1.651f, observed arm-hang slope 0.8, shares from unfrozen
  frame): plan bars pass, segment hash differs, boundary ratio
  0.509, but §5.7 active set empty → RMS/coverage UNKNOWN (deviation
  2). Non-identity is evidenced by hash + declared transform only;
  the angular bar is unmeasured at this span, never upgraded by
  argument.

## Solar 5 cells (per cell, discipline only — solar stays 1/5 UNKNOWN)

As recorded per cell in the ledger (no pooling): C1 detection charged
21/21, C2 diagnosis charged 21/21, C3 repair charged 20/21 with
`bow_freeze` **unknown**, C4 non-damage charged 21/21, C5 ledger
charged 21/21. Caveat from deviation 1: C1/C2/C3/C5 evidence for
freeze/shallow/foot-skate cells is against the as-run default
instances, not the sealed instances; a reviewer should treat those
charges as demonstration-only. Stop-at-5 honoured: every repair
stopped at bars-met in round 1, abstain, or UNKNOWN; no polish rounds.

## Geometry unchanged

Blender geometry hash identical across all batches (clean/faulted/
repair/render): `3db5ae35b23bb1fd7aca189e45fc860d1970e273603b66c8a9b249e9b1534100`
(5915 verts, 9101 faces, shape-key coords, UVs, weights, materials,
bone rest; recomputed vertex normals excluded, source NORMAL accessor
covered by extended VRM hash). Neve VRM sha256 pre=post
`e63696d83a75d02d977f1687ac635d7a4a7ed6e00a6caa6ceb66bb4aec27f306`;
extended VRM geometry hash pre=post
`2136aa6e9ed651332cc3fc31cae9ec4dc08df3a5e5d710c83a79bb4eef6ee77c`.
Blend at start sha256 `07541ad8…`. Left sketch
`examples/design_sketch/settei_sketch.webp` sha256
`b7243fcdf6030b709af011dad9326f84887f1cdd000cb578ef2d076c4e608bb3`
pre=post, mtime unchanged. Morph max |value| = 0 and audit-bone
deviation = 0 in faulted clips (ledger). No geometry/form fix, no
blocky substitute, sketch untouched.

## Repair whitelist (§6)

Repair inputs only: word, plan packet §1.3 + plan hash, diagnosis,
measures, faulted pose track, neutral pose, round number. Repair
module imports math/copy, opens no files; verifier imports
math/statistics, measures exported tracks + plan only. No clean
poses/parameters, sealed values, injection records, shuffle seeds or
§5.7 computations reach either (auditable in code; reviewer attestation
pending). Freeze span anchored at first detection across rounds;
hello phase/amplitude estimated from unfrozen faulted frames, period
from plan approximation.

## Files

- Code: `examples/step7_neve_fix/{rig_map.json,
  construct_neve_blender.py, verifier.py, repair.py, scorer.py,
  run_step7_neve_fix.py, make_media.py, README.md}` (+ sealed file,
  untouched by builder)
- Calibration: `examples/step7_neve_fix/out_calibration/{results.json,
  ledger.json, calibration_config.json, event_log.json, tracks/}`
  (seen material, not exam evidence)
- Exam-as-run: `examples/step7_neve_fix/out/{results.json, ledger.json,
  event_log.json, media_state.json, tracks/, render_frames/,
  step7_neve_fix_hello_walk_bow.mp4, verification_sheet.png}`
- Video: hello/walk/bow freeze before→after from scored tracks,
  342 frames, 360×480, 24 fps, 14.25 s, sha256
  `bda8bcb33e5c715d5f7799911f93081722856003411895cb32a200b5f2584ca6`;
  sheet sha256
  `c603c1b371b8e38b5efa78bead8faf7efb358d1a9f24c622fe0556a0cc452ad7`.
  Labelled generic Neve CC0 / not her / owner eye UNJUDGED; bow
  UNKNOWN shown as scored.

## Not authorised next

No Step 8, no acting/likeness/her claim, no form fixes, no rescore,
retune or rerun on this material, no reuse of revealed or default
instances as a future exam, no owner-eye ask without the owner's word
in chat. A future attempt needs, in order: (1) reviewer audit of this
run (builder session sealed-file non-reading, calibration vs sealed
instances, parser defect confirmation against the sealed schema);
(2) new protocol hash with the **sealed schema key contract published**
and parser hard-abort on any missing sealed field (no defaults);
(3) new sealed file + fresh fault instances from a distinct verifier
session; (4) Step 5 plan artifact or explicit stand-in ruling.
Repair code (hello wave regeneration, walk fractional copy, bow pitch
profile) and scorer v2 carry forward from the best ledger; only the
fresh proof resets.

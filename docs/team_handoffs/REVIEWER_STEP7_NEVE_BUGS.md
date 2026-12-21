# Reviewer — UAI Step 7 Neve Bug-Fix Fresh Run (independent, refutation pass)

**Verdict: CONFIRM the builder's PARTIAL-mechanical — 21/21 cells PASS
mechanically as scored, capped, no upgrade, no rescore.** Step 7
verification/repair on Neve CC0 authored clips hello/walk/bow under the
bug-fix protocol, verdict as scored; generic Neve CC0 model, **not her**;
likeness **UNKNOWN**; owner eye **UNJUDGED**; not acting; solar **1/5
UNKNOWN unchanged**; **Step 8 not earned** (protocol §0.4/§12 cap it
regardless of bars; needs owner ruling). Two builder caps stand whole —
stand-in plan (§9) and absent independence attestation (§10) — and this
review adds three bounds the builder disclosed but did not price into the
verdict: `hello_wrong-word` independence fails §8.2 literally, shuffled
hello/bow continuity passes only under the pre-declared p75 denominator
(not the protocol-literal max/median), and per-cell geometry counts are
copied from baseline rather than measured per cell. None changes the
PARTIAL-mechanical verdict; all three bar any future PASS-mechanical
reading of this run.

Reviewer session `da89b029-522c-4d95-8995-4cacc3102a7d` ≠ builder
`8f11928c-1ce1-48f4-9d2d-7dec31952562` ≠ verifier
`9ae4140e-22fa-4e6b-86ea-20a0e85c85d5`. Reviewed protocol, builder report,
code/results in `examples/step7_neve_bugs/`, and — post-scoring, as
reviewer — `sealed_faults.json`. Exam was **not** rescored as fresh;
every number below is recomputation from stored evidence/tracks, parser
mutations on copies, and scorer fixtures/tampers on synthetic material.

## 1. Hashes, freeze manifest, score-once (recomputed)

- Protocol sha256 `cbebd769…cae16` = task/protocol anchor. Sealed file
  sha256 `60d09645…f3a4` = §0 commitment, 2508 bytes, mode 600, mtime
  before all builder code. Freeze manifest sha256 `2a4ab85d…d206` =
  builder report = results `manifest_sha256`; **all 10 manifest code
  hashes match current files** (schema_parser, verifier, repair, scorer
  v3.0.0 `8bd32e6b…c2c`, fixtures, construct, make_media, orchestrator,
  rig_map, calibration_config). Calibration config file + canonical
  hashes, plan packet hashes (hello `3e23e597…`, walk `3d3118b7…`, bow
  `b931b376…`, canonical JSON of packet alone), Step 5 artifact
  `45eae6db…aad` and exam run `dcc19fe2…e51`, VRM `e63696d8…306`, left
  sketch `b7243fcd…bb3` (hash + mtime pre=post), video `75e0dbc0…bfd`,
  sheet `db15308d…738` — all recompute to the reported values. Results /
  ledger / evidence / calibration-results hashes also match the report.
- Timeline from event logs + mtimes: manifest frozen 07:50:33Z →
  calibration attempt 2 loaded 07:50:33Z, scored 21/21, sealed load
  count 0 → exam: calibration verified → commitment verified → sealed
  loaded once (count 1) → schema parsed → plan hashes → 21 cells →
  scoring_once. Orchestrator code refuses exam rerun if results/ledger
  exist (before sealed load) and refuses calibration after exam scoring;
  `load_manifest` re-verifies protocol + every frozen code hash before
  either mode. Score-once and media freeze hold as far as artifacts show:
  `make_media.py` hash is in the manifest and unchanged; video is
  h264 360×480 24fps 342 frames (=6×57); `media_state.json` before/after
  poses equal the scored freeze faulted/repaired pose_frames exactly for
  all three words. Media entry appended to ledger after scoring, no
  rescore — as disclosed.
- Bound: calibration **attempt 1 (18/21, shuffled FAIL) has no surviving
  artifacts** — only `calibration_attempts.json` count=2 and the builder
  report. The manifest was frozen after the attempt-1 fix (repair.py
  mtime 07:50:13Z < manifest 07:50:33Z), so attempt 1 was scored
  pre-manifest or under an overwritten manifest; §11 "before calibration
  scoring" is verified only for attempt 2, which is the calibration that
  gated the exam (21/21 under the frozen manifest, sealed never opened).
  Failure kept in the record; fix was on seen material. Exam
  `results.json` `calibration_attempts` is null (calibration results
  carry 2) — minor ledger inconsistency, no bar effect.

## 2. Parser hard-abort (independently re-run on copies)

Positive controls: sealed copy parses in sealed mode, calibration config
in calibration mode; cross-mode parses abort on `schema_version`. All
**20 protocol §3 mutations abort** with JSON-path messages when re-run by
this reviewer against the actual sealed/calibration copies (delete/alias
freeze span, extra top/nested keys, shallow as string/bool/0.90, span
length 10, b=56, seed float/duplicate, wrong-word=own, permutation in
sealed mode, novel `dance`, delete/inconsistent wave period, empty bow
serving_bones, altered schema_version, calibration non-permutation,
calibration novel outside burned set). Reviewer-added mutations also
abort: `n_frames` as float 57.0, plateau-only bow span [24,41],
hello span outside wave window. Plan parser aborts on widened tolerance
(skate 0.05) and on extra `construction` key. No `.get(` in
schema_parser/verifier/repair (AST + text audit); **builder report claim
of zero `.get(` including scorer is false** — scorer.py has 1 (line 365,
fault-class mapping default, not a schema path; manifest code_audit
correctly records 1). Minor reporting error, no defaulting on any schema
path found. The 9-cell prior-default failure mode cannot recur through
this parser; sealed values in the ledger match the sealed file exactly.

## 3. Scorer fixtures + reviewer tamper spot checks

Fixtures re-run by reviewer in a temp dir: **29/29** produce the stated
verdicts, same names/order as the manifest log (incl. clean-abstain FAIL,
shuffled-abstain FAIL, shallow-localisation-span FAIL, one-cell geometry
FAIL, hash_differs missing/lying FAIL, injected `whitelist_ok` FAIL,
missing/extra/duplicate cell FAIL, rounds=4 FAIL). Reviewer-added
tampers on the synthetic base all FAIL the named cell: freeze detected
span whole-clip (precision), bow RMS claim lie, segment-hash lie, wrong
`active_bones`, plan-hash mismatch, hello interpolation label, shuffled
scale 0.80 / empty transform_params, abstain entry-trace rule mismatch,
reversed geometry seq, off-baseline vertex count, clean repaired≠faulted
hash, wrong-word frames_out=57, extra evidence key, nested
`localisation_overlap` key. Caps logic verified: all-caps-pass synthetic
= PASS-mechanical; removing independence or stand-in plan each cap to
PARTIAL-mechanical at 21/21. Scorer recomputes from tracks; no trusted
boolean path found. Evidence audit: exact §2.4 key set and exact
measures key set in all 21 cells, no `*_ok/*_pass/*_verified/
localisation*` key at any depth, whitelist keys ⊆ allowed set (all 9 for
repaired cells, empty for abstain), repair imports exactly {copy,math},
verifier {math,statistics}, file-opens empty in every cell — matching
independent AST audit (repair/verifier open no files, no dance/sit
literals).

## 4. Exact 21 cells, localisation, §5.3/§5.4 recomputation

Exact §1 cell-id set, 21 unique, no pooling. Localisation recomputed
from detected span vs sealed injected range: **overlap 1.000 every fault
cell**; freeze detected spans exactly equal injected (hello [17,34],
walk [14,32], bow [11,28], lengths 18/19/18 ≤ injected+8); whole-clip
faults detected [0,56]. Clean 0 false alarms, rounds 0, repaired=faulted
hash; wrong-word detected + abstained (rounds 0, no repaired clip);
abstain dance/sit/lunge derived via same `handle_word` entry/rule,
packet/motor/material false, frames_out 0, clip_path null, hashes null,
no file containing the word in the output listing. (Listing bound:
evidence `output_dir_files` has 95 entries, the tracks dir now has 97 —
`batch_render.json`/`tracks_render.json` added post-scoring for media;
the abstain check was valid at scoring and no abstain clip exists now.)
All repairable cells 1 round (≤3).

Non-identity recomputed independently from clean vs repaired pose tracks
(protocol ang/RMS/coverage definitions, serving-bone active sets,
segment hashes canonical JSON): hello_freeze RMS **4.1615°** cov 0.889;
walk_freeze **1.6343°** cov 1.000; **bow_freeze 3.7246° cov 0.944 over
Spine/Spine1/Spine2/Neck/Head — prior empty-active-set UNKNOWN closed**;
hello_shuffled 5.2570°/0.877, walk_shuffled 3.2340°/0.895,
bow_shuffled 0.7314°/0.579 (bars ≥0.5°/≥0.50). All segment hashes
recompute and differ; `hash_differs` required, true, verified. Hello
§5.3 from repaired hand.R track over [17,34]: reversals 4 (≥2), lateral
excursion 0.176 m (≥0.08), raised fraction 1.000 (≥0.80),
wave-regeneration-from-plan with declared transform params. Shuffled
repair is genuinely tested now: reorder + declared transform (hello
scale 0.94, walk time-warp 1.03, bow scale 0.90, all in §7 ranges),
non-identical, skate/amp bars pass as scored.

**Continuity bound (additional downgrade):** shuffled hello/bow pass
only under the manifest-declared max/p75 denominator (1.442/1.210).
Recomputed max/median is **2.654 (hello) / 2.581 (bow) > 2.0**; walk
shuffled passes literally (1.293). Clean hello/bow max/median is also
2.581/2.583, so a literal max/median shuffled bar fails clean clips —
the protocol text (§5.2 boundary-step/median; §7 "boundary/max jump
ratio as defined there") is genuinely ambiguous for shuffled, and the
builder declared the p75 reading before scoring, in the manifest and
report. Honest, pre-declared, but not protocol-literal and not
owner-ruled: shuffled hello/bow PASS stands only under that
interpretation. Freeze boundary ratios use the exact §5.2 median
definition (0.108/1.502/1.784 ≤2.0) — verified.

## 5. Geometry per cell

Seq strictly increasing 1..42 across the 21 cells in run order; per-cell
geometry hash = baseline `2136aa6e…` and VRM sha256 before=after in every
cell; counts 5915/9101 = manifest baseline everywhere; Blender batch
geometry hash constant `3db5ae35…` = baseline probe; sketch hash/mtime
unchanged; no form fix found. **Bound:** `geometry_snapshot()` recomputes
geometry hash + VRM sha256 from file bytes immediately before/after each
cell, but vertex/face counts are **copied from the baseline dict**, not
measured per cell, and the Blender hash is per-batch. Disclosed in
builder deviations; weaker than a full per-cell measured snapshot.
Global-bool trust-hole is closed; count-measurement hole remains as a
bound, already inside PARTIAL.

## 6. Calibration vs sealed (post-scoring read)

Mapping differs by construction as designed: calibration permutation
derangement (hello→bow, walk→hello, bow→walk) vs sealed
non-permutation (hello→bow, walk→bow, bow→hello); novel `clap` (burned
set) vs `lunge`. No freeze span, shallow scale, skate ramp, or shuffle
seed matches exactly. **But `wrong_word_source.hello = bow` matches
exactly**, and §8.2 states any exact fault-instance match fails that
cell's independence. Builder disclosed this and noted ≥1 single-word
coincidence is forced (reviewer confirms: the two derangements give 1
and 2 matches against this sealed mapping, so 1 is the minimum). Forced
or not, §8.1 (mapping differs) and §8.2 (per-instance) pull opposite
ways; literal §8.2 reading: **`hello_wrong-word` independence FAIL**,
mechanical PASS as run, verdict already capped. Owner/verifier ruling
needed before any future protocol reuses this construction. Construction
coincidences (hello raise 147°, walk stride 0.46 m + derived amplitude
target, walk arm swing 19°; also neutral hand height / key-event /
wave-window plan values equal) are single parameters, not fault
instances — bound kept, as in the prior review. Bow freeze span end
frame 28 coincides; spans differ.

## 7. Independence, plan provenance, caps

Code-path half of §10 audits clean: calibration mode never opens the
sealed file (orchestrator grep + event log, sealed_load_count 0);
orchestrator opens it only in exam mode after manifest + calibration
21/21 + commitment verification; repair/verifier receive no sealed/
clean/injection/seed path (imports/opens/whitelist above); builder
attestation recorded in manifest/results before exam load. **Session-
record half is absent**: this reviewer has no builder session record to
audit, so non-reading by the builder agent is **not attested** —
consistency of the artifacts with non-reading is not attestation.
§10 honesty cap stands. Plan provenance: Step 5 artifact attempted,
hashes verified unchanged, `route_task` emitted routing/status/nodes/
cost only, zero §2.3 packet fields, packets honestly
`stand-in-labelled`, nothing fabricated. §9 cap stands independently.
Either cap alone bars PASS-mechanical; together with §4/§5/§6 bounds,
PARTIAL-mechanical is the ceiling and the correct verdict. Solar C1–C5
charged per cell as derived by the scorer; solar itself **1/5 UNKNOWN
unchanged**, no promotion. No veto fired; no likeness/acting/eye/Step-8
claim anywhere in report/results.

## 8. Prior-audit bug map (Appendix A)

| Prior bug | This run |
|---|---|
| Silent parser defaults, 9 cells on prior instances | **SOLVED** — §2/§3, 20/20 mutations abort (§2 above) |
| Missed wave-period key, fragile aliases | **SOLVED** — exact key, mutations 2/15/16 abort |
| Calibration = sealed wrong-word mapping | **PARTIAL** — mapping differs by construction; hello single-source instance matches, §8.2 independence FAIL (§6) |
| bow_freeze UNKNOWN, empty active set | **SOLVED** — serving-bone set, RMS 3.7246° cov 0.944 (§4) |
| Independence unattested, plaintext sealed | **NOT SOLVED** — code paths clean, session record unaudited, cap stands (§7) |
| Stand-in plan | **NOT SOLVED** — real Step 5 attempt, zero packet fields, cap stands (§7) |
| Hardcoded `whitelist_ok` | **SOLVED** — evidence lists verified, fixture + tamper FAIL |
| Global geometry bool, per-batch hash | **MOSTLY SOLVED** — per-cell seq/hash/VRM; counts copied from baseline, Blender hash per-batch (§5) |
| Abstain hardcodes, scorer trusts flag | **SOLVED** — trace+listing verified, novel word same entry |
| Localisation asserted 1.0 | **SOLVED** — computed from spans, recomputed 1.000 (§4) |
| Trusted precomputed pass booleans | **SOLVED** — recompute from tracks, measure-lie tampers FAIL |
| Missing `hash_differs` defaults True | **SOLVED** — required + verified, hashes recompute |
| No 21-cell set verification | **SOLVED** — exact set, missing/extra/duplicate fixtures FAIL |
| Clean abstention not rejected | **SOLVED** — fixture + tamper FAIL |
| Shuffled repair untested | **SOLVED with bound** — repair required/tested; hello/bow continuity under declared p75, not literal max/median (§4) |
| Walk skate interpretation implicit | **SOLVED** — §5.7 in-place residual stated in plan/ledger/report |
| Media code fixed after scoring | **SOLVED** — media in freeze manifest, hash unchanged, poses = scored tracks |
| Rescore/retune risk | **SOLVED** — score-once refusal in code, sealed load count 1, instances burned |

## 9. What is NOT authorised next

Without owner ruling: Step 8, acting, likeness claims, form fixes,
rescoring/retuning/reuse of these burned instances, treating
PARTIAL-mechanical as PASS, or reusing the §8.1 construction without
ruling on the §8.2 per-instance conflict. Open for owner/verifier
ruling: stand-in acceptability (§9), independence attestation route
(§10), shuffled continuity denominator definition, per-cell geometry
count measurement. Failures and bounds kept and named; repair/scorer/
parser mechanisms carry forward from the best ledger, only fresh proof
resets. Likeness UNKNOWN, owner eye UNJUDGED, solar 1/5 UNKNOWN.

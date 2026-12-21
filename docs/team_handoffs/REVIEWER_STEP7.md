# REVIEWER — UAI Step 7 verification/repair (independent, 2026-12-20)

> Plain card: I recomputed every cell from the ledger, event log,
> manifest, and exported bone tracks, and tried to refute the claim.
> The numbers hold. The claim wording does not hold at full strength.
> **Verdict: DOWNGRADE — PARTIAL-mechanical (bounded) retained as the
> cap; C1–C5 recompute PASS, but this is not a protocol-clean
> PASS-mechanical.** No veto fired, so FAIL is not kept. Likeness
> UNKNOWN, owner eye UNJUDGED, no form fixes, no acting claim.

Reviewed: frozen protocol `STEP7_VERIFICATION_PROTOCOL.md`
(sha256 recomputed `84db699f…c9e2e`, matches builder), builder report
`STEP7_VERIFICATION.md`, `examples/step7_verification/{construct_blender,
verifier,repair,run_step7,make_media}.py`, `out/{results,ledger,
event_log,manifest_sealed,results_attempt1_scorer_bug}.json`,
`out/tracks/{batch,tracks}_{round0,round1}.json` + packet files,
video/sheet. Nothing rebuilt; no Blender re-run.

## Recomputation (OBSERVED, independent of builder self-count)

- **C1 PASS.** From manifest × ledger `faults_detected`: wrong-word
  6/6, shuffled 6/6, freeze 6/6, shallow-bow 2/2, foot-skate 2/2,
  correct category each time; clean false alarm 0/9. Exam counts meet
  protocol §3/§4 minima (clean 3/word varied; ≥2 per fault per
  applicable word; wrong-word all 6 directed non-alias pairs).
- **C2 PASS numerically.** 16/16 repairable `repaired-pass`, all
  1 round, one knob each (ledger diffs). I re-applied protocol §5 bars
  to ledger post-repair measures myself: all 25 pass/repaired-pass
  clips pass their word bars. Improvements verified: shallow-bow
  12°→50°, 16°→50° (≥15° bar); foot-skate 0.348→0.000 and
  0.411→0.000 m/s (≤0.10 and ≥50% bars; per-frame resid median also
  falls 0.337→0.022, 0.408→0.007, so not a segment-median artifact);
  freeze hello reversals 0→7, 0→9; shuffled jump-mean e.g.
  0.371→0.051, 0.099→0.009, 0.221→0.037 m. Wrong-word 6/6 verdict
  `fail` by rejection, never relabelled.
- **Tracks re-verification.** Re-running `verifier.verify` on the
  exported `tracks_round0.json` (31 clips) and `tracks_round1.json`
  (16 clips) reproduces ledger pre/post measures and fault categories
  exactly, 0 mismatches. Ledger is not self-invented.
- **C3 PASS as ledgered.** 12/12 abstain (dance/sit/jump/spin ×3),
  `frames: 0`, reason per trial, abstain events seq < construction
  seq 45; clean answered 9/9.
- **C4 PASS with coverage bound (below).** Source GLB sha256 now
  `be66c5cf…49db` = pre = post. I re-implemented the GLB geometry hash
  from the protocol buffer list: `205516ab…27f9f`, matches ledger
  pre/post for all 43 entries. Blender batch hash single value
  `ac2e431c…306c` pre/post in both track files; 17 bones, names as
  given. No code path edits mesh/weights/materials/rest pose
  (grep + read of `construct_blender.py`); only pose-bone rotations,
  root location, declared −90° X axis correction.
- **C5 PASS on order/fields for constructed clips.** All 43 entries
  have exactly the 11 ledger keys. Strict protocol order recomputed
  per clip (plan-hash < construction_start seq 45 < first
  verification < repair < re-verification): 0 violations; abstains
  precede construction. Plan/packet hashes recomputed from
  `packet_*.json` + `batch_round0.json` initial params: 31/31 match.
  Manifest canonical sha256 recomputed `bd0de724…790f` = committed
  value, event seq 1 < construction.

## Scorer-bug correction — legitimate, with provenance bound

Attempt-1 FAIL was preserved, not deleted. Diffing
`results_attempt1_scorer_bug.json` → `results.json` shows exactly
five changes: `C5/order_ok` false→true, `solar_cells/C5_ledger`
false→true, verdict string, and the added `attempt1` annotation.
No measure, bar, clip, or other cell changed. The cited example
checks out in the preserved event log (`fault_freeze_hello_0`: plan
19 < construction 45 < verification 64 < repair 80 < re-verification
97), and my strict first-occurrence recomputation over all clips
finds no order violation — the attempt-1 failure was the scorer's
dict overwrite, not the run. Correction accepted; no bar lowered,
pooled, or redefined; no clips reconstructed.

Bounds: (a) protocol says "score once" — a second scoring happened,
justified only because the first scorer was demonstrably wrong on
preserved data; scored material stays burned, fresh claim needs
fresh material. (b) Final `results.json` is hand-annotated beyond
scorer output (verdict text + `attempt1` key are not produced by
`run_step7.py` as committed) — disclosed in substance, but it is not
raw scorer output and should not be cited as such. (c) The committed
C5 check itself is weaker than protocol §6: it tests plan <
verification and verification < repair only, never construction
order, and `fields_ok` requires only 4 of 11 fields non-null. My
stricter recomputation passes, but the scorer alone does not prove C5.

## Exact downgrades (why not protocol-clean PASS-mechanical)

1. **Distinct sessions not met (protocol §3).** Builder/verifier/
   scorer are code-separated modules in one builder session; session
   ids not recorded. Builder disclosed this. V7 code separation is
   shown (verifier imports `math`/`statistics` only, reads tracks +
   packet, never manifest/construction; repair imports `copy` only),
   so this is a protocol-compliance downgrade, not a veto/STOPPED —
   but "independent verifier" may not be claimed.
2. **Freeze/shuffled repair = exact parameter restoration +
   re-construction (12 of 16 repairs).** Freeze repair sets
   `motion_scale` 0→1.0 and shuffled sets `frame_order` to identity —
   the precise knobs fault injection edited — then the clip is
   re-constructed from parameters. No shuffled/frozen output frames
   are repaired. This is within protocol V1/V6 letter (pose/clip
   parameters, ≤3 rounds, re-verified), so C2 stands, but the claim
   must read "restored declared timing/motion parameters and
   re-constructed", not "repaired its own construction output" for
   these faults. Shallow-bow/foot-skate repairs are genuine
   measured-error scaling and keep full wording.
3. **Abstain is a hardcoded exam list, not a runtime word entry.**
   Dance/sit/jump/spin abstain because the orchestrator never calls
   packet/construction for them; there is no general entry point that
   receives an arbitrary word and abstains. C3 proves ledgered
   behaviour for these 12 trials, not a deployed abstain mechanism.
   Same bound for answerable words (hardcoded packets/motors).
4. **Packet/plan thinner than protocol §3.** Packets carry target,
   lead part, phases, stop, wrongness, bars — but no forbidden parts.
   The hashed "executive plan" is a placeholder dict with the string
   "Step5 PASS plan (choosing only), not rebuilt", not the actual
   Step 5 plan artifact. C5 hash-before-construction holds; plan
   content claim does not.
5. **C4 hash coverage gaps.** In-scene Blender hash covers rounded
   (6 dp) vertices, polygon indices, vertex-group weights, material
   *names only*, bone head/tail — not UVs, normals, texture bytes, or
   material definitions. GLB hash covers attributes (POSITION/NORMAL/
   TEXCOORD_0/JOINTS_0/WEIGHTS_0), indices, 7 image buffers,
   materials/nodes/skins JSON — but not accessor metadata, and the
   source file is never written, so its invariance is partly trivial.
   Per-clip ledger geometry hashes are the single global value copied
   to every clip, not measured per clip. Combined with code read (no
   form-edit path; the only scene edit is removing `Icosphere*`
   objects, which do not exist in the GLB node list — dead code, no
   form change), "geometry untouched" stands; "every geometry buffer
   byte-identical per clip" overstates the proof.
6. **Diagnosis thresholds not frozen in protocol.** Freeze
   (`max_bone_range < 0.01`), shuffled (jump mean > 0.08 m / max >
   0.20 m), walk-signature and contact definitions are builder-set,
   calibration-informed (disclosed). Margins are real (clean jump-mean
   max 0.058 vs shuffled-bow min 0.099; clean hello jump-max 0.180 vs
   0.20 threshold is the tightest), and detection was from measured
   tracks, not the manifest — but thresholds were not pre-registered,
   so C1 is "detected under builder thresholds", not protocol-frozen
   detection. Walk contact uses direction sign to define stance
   (disclosed); speed magnitude remains measured.
7. **V8 clean-clip check is a no-op assertion.** `repair()` on a
   passing clip returns params unchanged and the same measures are
   re-read; clean clips are not re-constructed/re-verified after a
   repair pass. Correct behaviour, weak proof: claim "repair leaves
   clean clips untouched by construction", not "9/9 re-verified".
8. **Abstain ledger entries carry null packet/plan/measure fields.**
   11 keys present, values null. Acceptable for abstain trials under
   C3, but "11 complete fields per clip, none optional" (protocol §6)
   holds only for the 31 constructed clips, not all 43 entries.

## Media

`step7_hello_walk_bow.mp4` exists: h264, 360×480, 24 fps, 348 frames,
14.5 s (ffprobe) — matches builder. `verification_sheet.png` exists
(251,463 bytes), viewed: rest front/side/three-quarter + hello/walk/
bow before/after, labelled PARTIAL-mechanical, likeness UNKNOWN, eye
UNJUDGED. Media clip params in `media_state.json` match ledger diffs
for the three shown clips. Walk before/after stills are near-identical
(skate is a timing fault) — the sheet does not by itself show walk
repair; numbers do. No likeness/anatomy claim anywhere in outputs
checked (V2 holds); no dance/sit movement (V3); every repair diff
ledgered (V4); per-fault/per-word reporting, no pooling (V5);
≤3 rounds, all 1 (V6).

## Verdict and allowed claim

**DOWNGRADE to PARTIAL-mechanical (bounded).** C1–C5 recompute PASS
and no veto fired, so FAIL-kept is refuted; but downgrades 1–8 mean
the protocol §7 claim ceiling may not be quoted at full strength.
Allowed claim: "On the owner GLB as given, for hello/wave, walk, and
bow, code-separated verifier modules measured exported bone tracks
against frozen numeric bars, detected injected wrong-word/shuffled/
freeze/shallow-bow/foot-skate faults under builder-set diagnosis
thresholds, restored/scaled one declared pose parameter per clip
(re-constructing from parameters) to pass all word bars in 1 round,
ledgered abstention on dance/sit/jump/spin trials with zero frames,
and left source GLB and hashed geometry buffers unchanged, with plan
hashes recorded before construction in a complete per-clip ledger —
after one disclosed, verified scorer-bug correction. Likeness
UNKNOWN, owner eye UNJUDGED."

NOT ESTABLISHED (unchanged): likeness/anatomy, acting, learned
language beyond hand dictionary + owner ruling, dance/sit movement,
smooth skin deformation, exporter axis fix, unseen words/styles/
speeds, Step 8–9, production readiness, independent-session
verification, runtime abstain for arbitrary words.

Next: owner eye blind cut ≤12 clips (true/fault/repaired) to lift the
PARTIAL-mechanical cap — his "not acting / melt / not her" overrides
every number above — or fresh-material re-run under a new freeze
with distinct sessions, frozen diagnosis thresholds, forbidden-parts
packets, and per-clip geometry hashing if a protocol-clean claim is
wanted. Scored material here is burned for these claims.

# Reviewer — UAI Step 7 Neve (independent refutation)

**Verdict: FAIL — builder PARTIAL downgraded.** Generic Neve CC0, not her;
likeness UNKNOWN; owner eye UNJUDGED; not acting; solar 1/5 UNKNOWN
unchanged. No Step 8 / acting / likeness / form-fix claim authorised.

Reason in one line: `walk_freeze` repair is a **bit-identical restoration**
of the withheld clean pose track, which frozen protocol §4.3 names a
**D2 veto**, and §10.2 makes a starred/D2 veto overall **FAIL**. The
builder report's statement that repaired segments "are not bit-identical
restorations" is false for walk. This reviewer did not rescore to pass
and did not edit builder files; recomputation below is read-only audit
of ledger/code/hashes.

## Numbers (recomputed from ledger, no pooling)

- Builder claim: 21/22 PASS, 1 FAIL (`hello_freeze`).
- Required protocol cells are 21 (3 words × 6 faults + dance/sit/one
  novel); builder added extra novel `kneel`, inflating the count.
  Required subset as scored by builder: **20/21 PASS**.
- After D2 veto on `walk_freeze`: **20/22 cells pass, 2 fail**
  (`hello_freeze` post-repair bars, `walk_freeze` D2 veto);
  required subset **19/21 pass, 2 fail**.
- Detection recomputed: **15/15** fault cells correct class;
  clean false alarms **0/3**; wrong-word abstain 3/3; shuffled
  detect+abstain 3/3; derived abstain 4/4 (dance/sit/spin/kneel).
- Repairable (freeze/shallow/foot-skate) post-repair plan bars:
  **8/9 mechanically**, but only **7/9 legitimate** after walk-freeze veto.
- `hello_freeze` FAIL confirmed: freeze run 18→24 frames over 3 rounds,
  amp ratio 1.0155→1.0045 and key event in tolerance, freeze bar failed.

## Refutation findings

### R1 (veto, verdict-changing) — walk freeze bit-identical restoration, D2
Ledger `walk_freeze`: `repaired_pose_sha256` =
`c944721bdec733343063aa6d2596bc83a0ea3c0a1a3f255d8cd2a2a5a3322068`,
exactly equal to `input_clean_pose_sha256` (faulted hash differs).
Mechanism (`repair.py` freeze branch, walk+`period_frames=28`): copies
pose frames from one gait period away **within the faulted clip**. No
blacklisted file was opened — but protocol §4.3 is explicit and
unconditional: repair must interpolate/re-derive from plan + unfrozen
**boundary** poses, and "Bit-identical restoration of withheld
parameters = D2 veto." Copying non-boundary cycle frames that exactly
reproduce the withheld segment is the parameter-restoration pattern D2
was written to prevent (protocol §0.3), regardless of source being the
faulted clip's unfrozen cycle. Builder disclosed "periodic copy" but
missed/denied the bit-identical outcome. Cell PASS → FAIL (veto);
overall PARTIAL → FAIL (§10.2). Exam material for freeze-repair claim
is burned; any retry needs fresh fault instances + new protocol hash,
and a freeze repair that cannot reproduce withheld poses exactly
(e.g. plan-derived regeneration with declared non-identity check, or
explicit protocol amendment by a distinct verifier before the run —
not retroactive).

### R2 — Freeze bar widened: threshold 13 vs protocol 12 (no cell flip)
`verifier.py FREEZE_RUN_MIN = 13`; protocol §1.2/§5.2 and plan
tolerances say freeze ≥12 frames. A 12-frame freeze would pass
`bars_pass` and escape `diagnose`. Disclosed by builder as calibration
bound. Recomputed with stricter ≥12: no exam cell flips (passing cells
max freeze run 9, bow clean/shallow; `hello_freeze` 24). Still a
§8 exact-tolerances deviation; future runs must use 12 or amend protocol
pre-run.

### R3 — Scorer inputs partly asserted, not measured (evidence gaps)
`run_step7_neve.py`: `whitelist_ok: True` hardcoded for every cell;
`localisation_overlap = 1.0, loc_ok = True` hardcoded for every
non-freeze fault (protocol §5.1 requires ≥50% localisation for F1–F5;
whole-clip is stated correct only for F4/F5 — shallow/foot-skate
localisation was not measured, though both faults are whole-clip by
construction); abstain cells get `plan_hash_ok: True` with no plan;
`geometry_unchanged` is one global boolean copied into every cell.
Code inspection supports the whitelist claim for `repair.py` itself
(imports math/copy only, opens no files; `verifier.py` math/statistics
only), so no blacklist access found — but the scorer did not verify
these; it trusted the orchestrator. One whitelist inaccuracy:
`neutral_quats` passed to repair comes from the clean construction
batch (`clean["neutral_quats"]`), not "neutral pose from plan" as
ledger attests; neutral pose is not in plan canonical. Not clean clip
parameters, but an unlisted input vs §6 whitelist.

### R4 — Solar C5 / ledger overstated
Ledger charges C5 22/22 and all five cells for abstain words
(including C3 repair). Protocol §2: missing session vetoes C5;
verifier session is UNKNOWN in every cell, so C5 charged is wrong —
C5 should be vetoed/drained throughout, capping at PARTIAL even absent
R1. Abstain ledger entries lack §7 fields (fault params, plan/hash,
geometry, timestamps, clip hashes); non-abstain entries lack clip
paths and per-cell geometry before/after (global batch hash copied),
and measurement tool/method is not named per cell. §5.5 ledger bar
therefore not fully met; builder's C1 22/22, C2 22/22, C4 22/22 counts
recompute as stated, C3 21/22 becomes 20/22 after R1, C5 22/22 is
refuted.

### R5 — Walk foot-skate fault below protocol magnitude; definition adapted
Protocol F3: planted-foot translation ≥0.05 m. Walk injected root ramp
0.14 m produced pre-repair skate **residual 0.0281 m** under the
builder's residual-vs-declared-stance-travel definition (disclosed
deviation, in-place plan). Post-repair residual 0.0002 m passes the
<0.02 m bar, but the injected fault as measured is below the protocol's
0.05 m injection magnitude, so this cell is weaker evidence than
protocol specifies. Hello/bow drift 0.09→0.0 m meets magnitude/bar;
note repair recentres to a constant foot-centroid offset
(y = 0.04204 m, head-forward offset 0.045 m hello) — drift range zero
but absolute position shifted from neutral; no protocol bar covers
absolute offset, recorded here as bound, not a flip.

### R6 — Scorer fixtures are not protocol §8 clip fixtures
§8 requires scorer unit-tested on known fixtures: clean clip, frozen
clip, shallow-bow clip, hand-checked. `scorer_fixtures()` runs 8
abstract cell dicts through `score_cell` (all ok, recomputed from
results.json), not clips through verifier+scorer. Scorer code itself
is per-cell, no pooling, rounds ≤3, veto reasons present; sha256
`adf3d414…` matches current file and ledger. Event log shows exactly
one `scoring_once` (seq 61) in exam mode, calibration separate and
earlier (21/21 PARTIAL-mechanical, seen material, not exam evidence).
No evidence of rescore in the artifacts; an unlogged rerun cannot be
excluded from files alone since orchestrator overwrites outputs —
bounded statement, D1 not charged beyond fixture-form deviation.

### R7 — Independence / stand-in caps confirmed (D5, §0.2)
Builder session `7840e72d-21cb-4db0-beab-e204ddd69e9b`, verifier
session UNKNOWN; fault params/seeds/novel words builder-chosen in
`CONFIG` (exam freeze 20–37, shallow 0.40, skate ramps, shuffle seed
20261221+len(word), novel spin/kneel) after calibration on seen
material with different params. Plan is labelled stand-in, targets/
period/declared stance speed authored by builder knowing motor params.
Even without R1/R4, cap was PARTIAL-mechanical. Confirmed, not new.

## Checks that held (attempted refutation, not refuted)

- **Plan hash (D4):** recomputed sha256 of canonical plan
  (`json.dumps(sort_keys=True)`) matches ledger for hello
  `8cb6eb4d…`, walk `8be2fd2e…`, bow `f2522fe3…`, and
  recomputed-after equals before. No placeholder. Protocol sha
  `a62d362d…` matches current protocol file; event log order:
  scorer fixtures → plan hashes → abstains → construction → scoring once.
- **Geometry:** current VRM sha256 `e63696d8…`, blend sha
  `07541ad8…`, sketch file `b7243fcd…` all match recorded values;
  single Blender geometry hash `3db5ae35…` across batches
  (5915 verts, 9101 faces); morph max 0, audit-bone deviation 0 in
  faulted clips. Bounds: hash per batch not per cell, vertex normals
  excluded (disclosed; source normals covered by extended VRM hash),
  morph/audit measured on faulted not repaired tracks (repair is
  track-level quats/arm_loc only, no geometry access in code),
  permanent-left file identity not established (builder deviation 7).
  No form fix / blocky substitute found in code.
- **Abstain derived (D3 mechanism):** `handle_word` has no dance/sit
  literal; registry contains only hello/walk/bow plans; dance/sit/
  spin/kneel traces show packet/material/motor all false → abstain,
  0 frames, no clip. Bounds: novel words builder-chosen (R7);
  `handle_word` is only called for abstain words in `main`, so
  in-scope non-abstain is shown by construction, not by the same entry.
- **Per-cell bars recomputed** from ledger post measures (amp ±20%,
  duration ±10%, key ±15%, freeze ≥12 stricter, skate/drift <0.02 m,
  signature): all repairable+clean cells pass except `hello_freeze`;
  detection classes match injection 15/15; rounds ≤3 everywhere
  (wrong-word/shuffled ledger lists an abstain "round 1" but
  rounds_used 0 — cosmetic inconsistency).
- **Whitelist/blacklist in modules:** repair/verifier import only
  math/copy/statistics, open no files, receive no clean clip, injection
  record, or shuffle seed as arguments (orchestrator holds those).
  Exception is outcome-level R1 and neutral_quats sourcing R3, not
  blacklisted-file access.

## Downgrades summary

- **D2: VETO (new, reviewer-found)** — walk freeze bit-identical
  restoration; overall FAIL.
- D5: confirmed — independence not shown; plan stand-in (§0.2).
- D1: fixture-form deviation only; scorer once in artifacts, no rescore
  evidence; scorer hash matches.
- D3: mechanism derived, but novel words builder-chosen.
- D4: cleared — real plan hashes recomputed.
- Additional: freeze threshold 13≠12 (no flip), C5/ledger overcharge,
  hardcoded scorer inputs, walk skate injection magnitude below spec,
  extra kneel cell inflating 21/22 (required 20/21 → 19/21 after veto).

## Not authorised next

No Step 8, acting/likeness/her claim, form fixes, rescore/retune on
this exam material, or owner-eye ask without owner's word. A future
attempt needs: distinct verifier sealing fault params/novel words,
Step 5 plan artifact or explicit stand-in ruling, freeze repair that
provably cannot bit-restore withheld poses (with repaired≠clean hash
check as a scored bar), freeze threshold = protocol 12, measured
localisation/whitelist/geometry inputs to scorer, honest C5, fresh
fault instances, new protocol hash. Knowledge carried forward:
detection 15/15, clean 0 false alarms, shallow/foot-skate/wrong-word/
shuffled/abstain mechanisms, hello-freeze oscillatory-boundary failure
diagnosis — trace the wrong section (walk freeze repair + scorer-input
assertions), do not restart from zero.

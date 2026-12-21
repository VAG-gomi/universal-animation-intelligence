# Reviewer handoff — newborn UAI step 1 representation

Verdict: **DOWNGRADE.** Numbers reproduce and protocol bars pass
literally, but B3 is the verifier trap T1 (same-array), B6 is
vacuous (decoded chunk chosen 0/16), B7 is true by construction,
and the verifier's video/real arms were scoped out. This is a
bounded explicit-slot record + exact-comparator regression pass,
**not** the step-1 gate as specified in AI_ENGINEERING_ORDER
step 1 / VERIFIER §1, §5.3. Step 2 may be designed, but must not
build on "cross-format equivalence" until §4 items close.

## 1. Independent recompute (uai venv)

- Reran `run_representation.py`: all B1–B7 true, n=16, controls
  16/16 each, max_float_err 0.0, pass=true — identical to
  `examples/representation_step1/results.json` (original restored
  after rerun). Protocol sha256 in results matches file
  (`64b5c92a…dbcf`, verified by sha256sum).
- Tests: `unittest tests.test_representation tests.test_newborn`
  13 OK.
- Beyond runner's checks, recomputed exact: endpoint, excursion,
  centroid, absolute-position (centroids+path) errors all 0.0;
  dt=1/12, duration=1.25 exact; angle_scale roundtrip exact;
  zero-motion hold encodes as value (not Unknown) and
  self-equivalent; two-unknown purpose = None (not agreement);
  truncate/garbage/empty/hash-only/coordinate-flip → Unknown.
- Freeze evidence weak: verifier/researcher/protocol/code/doc/
  results mtimes all within ~2.5 min in one session, and
  REPRESENTATION_STEP1.md predates final results.json. Sha
  binding is real; independence of pre-registration is not
  established by timestamps. No git history to check.

## 2. Refutation results

**Tautology / same-array (T1, present).** `encode_motion_data`
and `encode_chunk` both call `_slots` on the identical array;
B3 distance 0.0 by construction. It proves two wrappers share a
constructor, not video-derived ≡ motion-data. Protocol named
this deferral honestly; headline wording "cross-format motion
equivalent 16/16" / "format equivalence" still overstates it.

**B6 parity vacuous.** Replicated runner libraries: decoded
chunk chosen **0/16**, another library chunk chosen 16/16,
abstain 0. Synthetic chunk endpoint (e.g. lead (−9.35,−6.65)
vs target (0,−12)) never wins, so parity only proves replacing
an unchosen element doesn't change the choice. No evidence the
decoded chunk itself serves purpose identically.

**B4/B7 trivial-by-construction.** Compare is exact norm ≤1e-9;
control distances 53–142 px. Detection proves comparator isn't
constant, nothing about near-threshold/extraction noise. B7:
`compare` never reads visual slot — identity ablation
bit-identical for None/corrupted/1e9/garbage visual (probed).
Law holds, as code inspection, not measurement.

**Hash theatre (partial, T14).** `deserialize` guard is
`sha256(body)!=h and json.loads(body) is None` — body hash is
never actually enforced; only recomputed canonical payload hash
is. Tampering body `coord_frame`→`normalized_y_up`,
`anatomy`→`hand`, or injecting extra fields, keeping original
hash, is **accepted** and silently reset to constants. A future
record with a genuinely different frame would be reinterpreted
as `screen_px_480_y_down` (researcher trap 5). Coordinate flips
are caught. Integrity = accidental-corruption detection for
slot payload only, not byte/frame integrity.
Also: visual `{"unknown":"oops"}` roundtrips to `Unknown` with
**identical hash** (silent type change, hash-invisible);
visual `{"arr":…}` → hash-mismatch Unknown. Visual slot has no
schema/tagged encoding. Record "frozen" but slots dict/arrays
mutable in place (hash goes stale; serialize→Unknown).

**Unknown fills / validation holes.** Audio slot present but
unfillable (no encode parameter) and no embedding slot exists
(verifier §2.2/§5.6 wanted explicit UNKNOWN embedding).
Production slot invents `keyframes=[0,T-1], editable=True`
defaults with provenance claiming the source. Provenance for
Unknown semantic/visual/spatial still reads "motion-data array"
(only audio corrected). Semantic slot keeps only
word/packet_hash/lead_part — target/timing/stop/wrongness/
confirmation dropped, packet not reconstructable; runner still
hardcodes `confirmed_by_owner=True` (researcher trap 8) and the
record launders it by omission.
Encoder silently accepts NaN/inf path (self-compare then
non-equivalent, duplicate control would fail), centroid K≠path
K, `path[0]≠0`, T=1 — latter two then make `decode_chunk`
raise ContractViolation instead of Unknown. One-part-occluded
(verifier §5.5) is unrepresentable except as NaN fill.

**Compare blind spots.** `motion_equivalent` ignores spatial,
temporal, angle_scale: same path + permuted centroids + 9.0
angle_scale change → all verdicts equivalent, distances 0.
Time-scaled pair is `motion_equivalent=True` (only separate
temporal verdict false) — a consumer reading one verdict is
misled. `compare` with Unknown motion raises TypeError, not
Unknown. Downstream discipline fails: serving path with known
far centroids + lead gate → Unknown, but UNKNOWN centroids →
chosen (start gate silently skipped in `choose_chunk`).

**Claim ceiling audit.** results.json ceiling and STEP1 bounds
(no understanding/world/acting, step3 FAIL, likeness/anatomy
UNKNOWN, owner UNJUDGED, video extraction NOT established) are
honest. Inflation is only in "cross-format/format equivalence"
labels and "PASS" for a gate whose verifier arms (independent
video extraction, real recorded arm, calibration thresholds,
≥4 corruption types in-runner, y-flip/0.5×/partial-part/
frames-vs-timestamps controls, unknown probes) were scoped out
by the narrower protocol.

## 3. Exact claim ceiling (licensed sentence)

> "An explicit 7-slot record (semantic/visual/spatial/motion/
> temporal/production/audio, anatomy UNKNOWN, frame declared
> screen_px_480_y_down) round-trips exactly on 16 synthetic
> trajectories, an exact-norm comparator detects large
> shuffle/reversal/permutation/xy/time-scale/purpose-swap
> controls, absent semantic/visual/audio slots abstain as
> Unknown, and the same array wrapped as motion-data vs Chunk
> compares identical — notebook integrity on a frozen synthetic
> set only."

Not licensed: video-derived ≡ motion-data equivalence; decoded
chunk purpose parity; identity/likeness preservation;
understanding, world model, agency, acting, newborn learning.
Step3 unseen FAIL stands; Q1–Q4 unanswered; owner UNJUDGED.

## 4. Required before step 2 builds on equivalence

1. Real arm: recorded avatar-loop chunks + independent
   extraction path (verifier §3.1/§5.3, calibration thresholds),
   or explicitly re-scope engineering-order step 1 by owner
   ruling. Same-array B3 renamed wrapper-equivalence meanwhile.
2. B6 redesign: library where decoded chunk is the winner
   (assert chosen), parity vs original.
3. Encoder validation: finite coords, centroid K match, T≥2,
   path[0]=0 or Unknown; per-part unknown representation.
4. `deserialize`: enforce sha(body)==hash, reject frame/anatomy
   mismatch and unknown fields; tagged encoding so user dicts
   can't collide with Unknown/arr markers.
5. `compare`: Unknown-safe (return Unknown verdicts), spatial +
   angle_scale distances/verdicts, single overall verdict that
   cannot call time-scaled/spatially-permuted pairs equivalent.
6. Downstream: unknown spatial must not silently skip start
   gate; production/semantic provenance honest (derived vs
   measured; confirmation provenance recorded, not hardcoded).
7. Embedding slot explicit UNKNOWN or schema note why absent.

None of these rescue-by-organ; all are notebook-integrity fixes
inside step 1's own scope. FAILs above stay on record.

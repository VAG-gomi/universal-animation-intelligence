# UAI Step 7 — Neve Bug-Fix Fresh Run Protocol (verifier-sealed, schema-published)

**Status:** FROZEN BEFORE any builder output for this run. No builder code,
calibration result, exam result, or video for this run existed when the
sealed fault file and this protocol were written (sealed first, then this
protocol embedding its hash). Any change to this protocol or the sealed file
after builder output exists voids the freeze: a changed protocol needs a new
hash, a new sealed file, and fresh fault instances. No retuning, rescoring,
or bar-widening on scored material. **Score once** (§11).

**Verifier session:** `9ae4140e-22fa-4e6b-86ea-20a0e85c85d5` (team VERIFIER
role; not the builder, not the reviewer). Builder and reviewer session ids
must differ from this and from each other, and be recorded (§10).
**Prior protocol:** `docs/STEP7_NEVE_FIX_PROTOCOL.md` sha256
`0814a63925b176536222462c7ca83861681571f73236970c1a76019dc8f843bc`.
**Prior builder report:** `docs/STEP7_NEVE_FIX.md` sha256
`d3c14c624ca5916db1388f42c9ee85e40330f78ed55064e9af45813c32b6bf9e` —
PARTIAL-mechanical, burned as a fresh-material claim.
**Prior reviewer:** `docs/team_handoffs/REVIEWER_STEP7_NEVE_FIX.md` sha256
`cdb8213dff2007e03967dd7a5ec5feb8d142431a881f05487fa15fb01d2a41a7`.

**Sealed fault file:** `examples/step7_neve_bugs/sealed_faults.json`
(mode 600, 2508 bytes, written before this protocol)
**Sealed-file commitment (sha256 of exact file bytes):**
`60d096450f798a422e420bfbcd2d33d5a244aaf5f255968c71ffffc382ecf3a4`

The commitment proves the sealed parameters are unchanged since freeze. It
does **not** hide them: the sealed file is plaintext in the workspace. The
boundary is procedural (§10): the builder agent must not read it; orchestrator
code may load it at exam runtime only, after commitment verification, for
construction/injection/abstain supply/scorer-side comparison; repair and
verifier modules must never receive it. Without reviewer attestation of
non-reading, the verdict caps at PARTIAL-mechanical (§10, §12).

Owner order for this run: solve the bugs. The wrong sections are traced in
§0.3 and Appendix A; knowledge and repair mechanisms carry forward from the
best ledger, only the fresh proof resets. Nothing here authorises Step 8,
acting, likeness, form fixes, or an owner-eye ask.

---

## 0. Object, ledger, wrong sections, claim cap

### 0.1 Object under test
- Neve #1833 by Broadside2037, **CC0 VRM, generic downloaded model — NOT
  her**. Likeness **UNKNOWN**. Owner eye **UNJUDGED**. Authored clips
  hello/walk/bow; not acting. **hello = greeting wave** (owner ruling).
  **dance/sit = abstain**, derived, not hardcoded (§5.5).
- Permanent left sketch untouched; **never blocky; no form/geometry fix** —
  motion/plan repair only, geometry unchanged is a scored per-cell bar (§5.6).
- Solar enters and leaves at **1/5, UNKNOWN unchanged** (§12). The 5 cells
  are stop/freeze/verify discipline, never a solar promotion.
- Step 5 executive PASS kept (choosing only, not acting), not re-proved here.
  Plan provenance is governed by §9; a stand-in plan caps the verdict.

### 0.2 Balanced ledger carried forward (do not drop)
Prior run as scored once: detection 15/15 correct class, clean false alarms
0/3, derived abstain 3/3, wrong-word abstain 3/3, shuffled detect+abstain
3/3, hello wave-regeneration passed its bars as run, walk non-identical
freeze repair passed as run, geometry/VRM/sketch unchanged. **But** the
9 freeze/shallow/foot-skate cells ran on prior-exam parser defaults, not
sealed fresh instances; `bow_freeze` was UNKNOWN (empty active-bone set);
calibration reproduced the sealed wrong-word mapping exactly; independence
was unattested; plan was a stand-in. That material is burned. The repair
mechanisms (hello wave regeneration, walk fractional-phase copy, bow pitch
profile) carry forward as code knowledge, not as fresh evidence.

### 0.3 Wrong sections this run must fix (each maps to a clause; Appendix A)
1. Parser silently substituted prior-exam defaults for 9 cells; missed
   sealed keys incl. wave-period key; fragile alias search. → §2 published
   exact schema, **no aliases**, §3 hard-abort, no defaults anywhere.
2. Calibration reproduced sealed wrong-word mapping. → §8 by-construction
   difference + post-scoring check.
3. `bow_freeze` UNKNOWN: active-bone set empty on plateau span. → §5.4
   serving-bone active set, non-empty by construction; bow span on a slope.
4. Independence unattested (plaintext sealed). → §10 attestation + cap.
5. Stand-in plan. → §9 real Step 5 artifact attempt or explicit cap.
6. Scorer trust-holes: hardcoded `whitelist_ok`, global geometry bool,
   abstain hardcodes, localisation asserted 1.0 for shallow/skate, trusted
   precomputed pass booleans, missing `hash_differs` defaulting True, no
   21-cell set verification, clean abstention not rejected, abstain scorer
   trusting flag, geometry hash per batch not per cell, shuffled repair
   untested, walk skate interpretation implicit. → §5, §6, §7 each hole
   closed by recomputation from evidence, named in Appendix A.

### 0.4 Claim cap (applies even if every bar passes)
Maximum claim: **"Step 7 verification/repair on Neve CC0 authored clips
hello/walk/bow under the bug-fix protocol, verdict as scored; generic model,
not her; likeness UNKNOWN; owner eye UNJUDGED; not acting; solar 1/5
UNKNOWN unchanged."** All bars passing mechanically is necessary, not
sufficient, for Step 8: **Step 8 not earned** by this run; it needs an
owner ruling. Any likeness/acting/her/owner-eye/Step-8 claim is a veto.

---

## 1. Required cells (exact 21, no pooling)

Cell ids, exactly this set, one instance each, every cell reported:

```
hello_freeze hello_shallow hello_foot-skate hello_wrong-word
hello_shuffled hello_clean
walk_freeze walk_shallow walk_foot-skate walk_wrong-word
walk_shuffled walk_clean
bow_freeze bow_shallow bow_foot-skate bow_wrong-word
bow_shuffled bow_clean
dance_abstain-word sit_abstain-word novel_abstain-word
```

`novel_abstain-word`'s word is sealed; its cell id is fixed as above so the
set is verifiable without revealing the word. No extra scored cells, no
substitution for a failed required cell, no averages/majority/weighted
total across words or faults. Extra diagnostics, if any, are labelled
unscored and cannot soften a verdict. PASS requires every required cell to
pass (§12); the scorer verifies the exact set (§6.1).

---

## 2. Published exact schema (the contract the prior run lacked)

Exact key names, types, and ranges. **No aliases, no alternative spellings,
no nesting variants, no optional keys.** A key not listed here is forbidden;
a listed key missing is fatal (§3). Types: `int` = JSON integer (bool is
not int; float with integral value is not int); `float` = JSON number,
finite, bool forbidden; `str` = JSON string; `bool` = JSON true/false;
`hex64` = str matching `^[0-9a-f]{64}$`; `span` = list of exactly 2 ints.

### 2.1 Sealed file schema (`sealed_faults.json`)

Top level: exactly the keys `schema_version, protocol_id,
verifier_session_id, frozen_at_utc, clip, construction, plan_packets,
faults, abstain`.

| Path | Type | Range / exact value |
|---|---|---|
| `schema_version` | str | exactly `"step7_neve_bugs.sealed.v1"` |
| `protocol_id` | str | exactly `"STEP7_NEVE_BUGS"` |
| `verifier_session_id` | str | exactly the verifier session in the header |
| `frozen_at_utc` | str | `YYYY-MM-DDTHH:MM:SSZ` |
| `clip.n_frames` | int | exactly 57 (retained structural constant) |
| `clip.fps` | int | exactly 24 (retained structural constant) |
| `construction.hello.motor` | str | exactly `"hello"` |
| `construction.hello.raise_deg` | float | [130.0, 160.0] |
| `construction.hello.wave_cycles` | float | [2.6, 3.6] |
| `construction.hello.wave_amp_deg` | float | [18.0, 26.0] |
| `construction.walk.motor` | str | exactly `"walk"` |
| `construction.walk.stride_m` | float | [0.36, 0.52] |
| `construction.walk.cycles` | float | exactly 2.0 (retained; period 28f) |
| `construction.walk.clearance_m` | float | [0.03, 0.07] |
| `construction.walk.arm_swing_deg` | float | [12.0, 24.0] |
| `construction.bow.motor` | str | exactly `"bow"` |
| `construction.bow.bow_total_deg` | float | [44.0, 60.0] |
| `plan_packets.hello.word` | str | exactly `"hello"` |
| `plan_packets.hello.amplitude_target` | float | [0.60, 1.10] |
| `plan_packets.hello.amplitude_unit` | str | exactly `"m_hand_R_head_z_rise_from_neutral"` |
| `plan_packets.hello.key_event_norm_time` | float | [0.0, 1.0] |
| `plan_packets.hello.neutral_hand_height_m` | float | [0.80, 1.05] |
| `plan_packets.hello.wave_period_frames_approx` | float | [7.0, 11.0], one decimal |
| `plan_packets.hello.wave_window_norm` | list of 2 floats | each [0.0,1.0], first < second |
| `plan_packets.hello.wave_direction_sign` | int | exactly 1 or exactly -1 |
| `plan_packets.hello.lateral_excursion_min_m` | float | exactly 0.08 |
| `plan_packets.hello.serving_bones` | list of str | exactly `["RightArm","RightForeArm"]` |
| `plan_packets.walk.word` | str | exactly `"walk"` |
| `plan_packets.walk.amplitude_target` | float | [0.36, 0.52] |
| `plan_packets.walk.amplitude_unit` | str | exactly `"m_stride"` |
| `plan_packets.walk.key_event_norm_time` | float | [0.0, 1.0] |
| `plan_packets.walk.neutral_hand_height_m` | float | [0.80, 1.05] |
| `plan_packets.walk.period_frames` | float | exactly 28.0 |
| `plan_packets.walk.declared_stance_speed_m_per_s` | float | [0.50, 1.10] |
| `plan_packets.walk.serving_bones` | list of str | exactly `["LeftUpLeg","LeftLeg","LeftFoot","RightUpLeg","RightLeg","RightFoot","LeftArm","RightArm"]` |
| `plan_packets.bow.word` | str | exactly `"bow"` |
| `plan_packets.bow.amplitude_target` | float | [44.0, 60.0] |
| `plan_packets.bow.amplitude_unit` | str | exactly `"deg_total_pitch"` |
| `plan_packets.bow.key_event_norm_time` | float | [0.0, 1.0] |
| `plan_packets.bow.neutral_hand_height_m` | float | [0.80, 1.05] |
| `plan_packets.bow.serving_bones` | list of str | exactly `["Spine","Spine1","Spine2","Neck","Head"]` |
| `faults.freeze_span_inclusive.{hello,walk,bow}` | span | 2 ≤ a < b ≤ 54; length b-a+1 in [18,22] |
| `faults.shallow_scale_toward_neutral.{hello,walk,bow}` | float | [0.30, 0.50] |
| `faults.foot_skate_root_y_ramp_m.{hello,walk,bow}` | float | [0.05, 0.18] |
| `faults.wrong_word_source.{hello,walk,bow}` | str | one of `"hello","walk","bow"`, ≠ its own word |
| `faults.shuffle_seed.{hello,walk,bow}` | int | [0, 2147483647], all three distinct |
| `abstain.novel_word` | str | `^[a-z]+$`, not in {hello,walk,bow,dance,sit} and not in the burned novel set §8.2 |

`construction`, `plan_packets`, and each `faults.*` object have exactly the
keys `hello, walk, bow` (per-word objects exactly the keys listed for that
word). `clip` exactly `n_frames, fps`. `abstain` exactly `novel_word`.

Cross-field consistency (parser must check, abort on violation):
- `wave_period_frames_approx` within 0.15 of `28.0 / wave_cycles`.
- `plan_packets.walk.amplitude_target` within 0.01 of `stride_m`;
  `declared_stance_speed_m_per_s` within 0.01 of
  `stride_m / ((period_frames/2) / fps)`.
- `plan_packets.bow.amplitude_target` within 0.5 of `bow_total_deg`.
- `wrong_word_source` mapping is **not a permutation** of {hello,walk,bow}
  (by-construction calibration separation, §8.1; verifier attests the sealed
  mapping satisfies this — this one bit is disclosed, values are not).
- Bow freeze span intersects the bow slope frames [6,23] ∪ [33,51] in at
  least 10 frames (measurable §5.4; plateau-only span is a schema violation
  for this run). Hello freeze span lies within the wave window frames
  implied by `wave_window_norm` and its length is within 1.5 frames of an
  integer multiple of the true wave period `28.0/wave_cycles`
  (aliasing-stressed by design, as before — the point of the fix test).

### 2.2 Calibration config schema
Calibration config is a JSON file with **exactly the same shape** as §2.1
except: `schema_version` exactly `"step7_neve_bugs.calibration.v1"`, and
the §8 constraints replace the sealed-only ones (wrong-word mapping **is**
a permutation derangement; novel word in the burned set; values differ
from prior exam/calibration/burned instances). The same strict parser,
with an explicit mode argument, validates both. No separate calibration
shape, no `params/targets/freeze_span`-style renaming.

### 2.3 Plan packet given to verifier/repair
Exactly the sealed `plan_packets.<word>` object, plus exactly these added
keys: `plan_sha256` (hex64, canonical JSON of the packet object alone,
sort_keys, computed before construction and recomputed after),
`protocol_sha256` (hex64), `plan_provenance` (str, one of
`"step5-artifact"` or `"stand-in-labelled"`, §9), `tolerances` (object with
exactly `amplitude_ratio_min` 0.80, `amplitude_ratio_max` 1.20,
`duration_ratio_min` 0.90, `duration_ratio_max` 1.10,
`key_event_norm_tolerance` 0.15, `freeze_run_max_frames` 11,
`skate_max_m` 0.02 — values exactly as §5, builder may not widen).
Forbidden in the plan: every `construction.*` value, every `faults.*`
value, the novel word, clean poses. Phase/amplitude for hello regeneration
are estimated from unfrozen faulted-clip observations (§5.3), not the plan.

### 2.4 Cell evidence schema (what the scorer consumes)
One JSON object per cell in the results file, exactly these keys:
`cell_id, word, fault_class, detected_class, detected_span, rounds_used,
repair_method, transform_params, entry_trace, whitelist_input_keys,
repair_imports, repair_file_opens, verifier_imports, verifier_file_opens,
geometry_hash_before, geometry_hash_after, geometry_snapshot_seq_before,
geometry_snapshot_seq_after, vertex_count_before, vertex_count_after,
face_count_before, face_count_after, vrm_sha256_before, vrm_sha256_after,
plan_sha256, input_clip_sha256, faulted_clip_sha256, repaired_clip_sha256,
faulted_track_path, repaired_track_path, frames_out, clip_path,
output_dir_files, clean_segment_sha256, repaired_segment_sha256,
hash_differs, measures`.
Types: strings as named; `detected_class` one of
`freeze, shallow, foot-skate, wrong-word, shuffled, none, abstain-word`;
`detected_span` span or null; `rounds_used` int [0,3];
`transform_params` object with str keys and finite float values (may be
empty only where §5 allows no transform); `entry_trace` object with exactly
`entry_point` (str), `rule_id` (str), `packet_found` (bool),
`motor_available` (bool), `material_available` (bool), `decision` (str,
`construct` or `abstain`); list fields list of str; geometry seq ints;
counts ints > 0; hashes hex64 or null only where §5.5/§6.4 allow;
`frames_out` int ≥ 0; `clip_path` str or null; `hash_differs` bool or null
(null only for cells with no segment comparison: clean, wrong-word,
abstain-word — for freeze and shuffled it is **required bool**, §6.3);
`measures` object with exactly `amplitude_ratio_pre, amplitude_ratio_post,
key_event_norm_pre, key_event_norm_post, duration_ratio_post,
freeze_run_pre, freeze_run_post, skate_m_pre, skate_m_post,
boundary_jump_ratio_post, jump_mean_faulted, reversals_in_span,
lateral_excursion_m_in_span, raised_fraction_in_span, rms_active_deg,
frame_coverage, active_bones` — floats/ints as named, null only where the
measure does not apply to that fault class (§5), `active_bones` list of str.
**No other keys. In particular no `*_ok`, `*_pass`, `*_verified`, or
`localisation*` key anywhere in evidence** (§6.2): localisation is computed
by the scorer from `detected_span`, never asserted.

---

## 3. Parser hard-abort (no defaults anywhere)

- The sealed/calibration/plan parser validates the **exact** §2 schema:
  key sets equal at every level, types exact (bool ≠ int ≠ float), ranges,
  enums, cross-field rules. **Any missing, extra, renamed, aliased,
  wrong-type, out-of-range, non-finite, or inconsistent key/value aborts
  the run before any construction**, with an error naming the JSON path.
  There is no default, fallback, alias set, `.get(key, default)`,
  try/except-and-continue, or prior-exam substitution anywhere in the
  load path. Code audit must show no defaulting construct on schema paths.
- Commitment check first: orchestrator hashes the sealed file bytes and
  aborts **before parsing** if sha256 ≠ the §0 commitment. A pre-parse
  commitment abort is the only abort that does not burn the material (§11).
- **Negative tests before calibration/exam:** the builder runs the parser
  against mutated copies (never the sealed file itself) and logs each
  abort; all must abort, none may construct. Minimum mutation set, one
  per case: (1) delete `faults.freeze_span_inclusive.hello`;
  (2) rename it to an alias (`freeze_span`); (3) add an extra top-level key;
  (4) add an extra nested key in `construction.walk`;
  (5) `shallow_scale_toward_neutral.bow` as string; (6) same as bool;
  (7) shallow scale 0.90 (out of range); (8) freeze span length 10;
  (9) freeze span b=56; (10) shuffle seed as float; (11) duplicate shuffle
  seeds; (12) wrong-word source = own word; (13) wrong-word mapping made a
  permutation (sealed mode); (14) novel word `"dance"`; (15) delete
  `plan_packets.hello.wave_period_frames_approx`; (16) wave period
  inconsistent with cycles by >0.15; (17) `serving_bones` empty for bow;
  (18) `schema_version` altered. Calibration-mode parser additionally:
  (19) non-permutation wrong-word mapping aborts; (20) novel word outside
  the burned set aborts. Mutated-copy hashes and abort messages are logged
  in the freeze manifest (§11). A parser that accepts any mutation may not
  load the sealed file; fixing it after a sealed load burns the run (§11).

---

## 4. Freshness guarantees (values withheld)

Verifier attests: every sealed span, shallow scale, skate ramp, shuffle
seed, wrong-word mapping, novel word, and construction parameter differs
from the prior exam, prior calibration, prior sealed (burned) instances,
and prior builder calibration instances, as recorded in the prior protocol,
builder report, and reviewer report. Retained structural constants,
disclosed: 57 frames, 24 fps, walk cycles 2.0 / period 28f, wave window
structure, serving-bone sets, §5 tolerances. Fault magnitudes keep prior
floors: freeze ≥18 frames (≥30% of clip) where the plan requires motion;
shallow ≤0.50 of plan; skate ramp ≥0.05 m; wrong-word is another word's
clip under this word's plan; shuffled is a seeded temporal shuffle with
seed/order withheld from repair; clean is unfaulted.

---

## 5. Bars (per word, per fault; all must hold; tolerances frozen)

Detector thresholds are declared in code and the freeze manifest before
exam scoring. Unmeasurable at this precision is UNKNOWN (§12), never a
silently widened bar — except evidence defects, which are FAIL (§6).

### 5.1 Detection + localisation (computed, all fault cells)
Detected class must match injection (clean: `none`; abstain words:
`abstain-word` via §5.5). Detector outputs `detected_span` for every
freeze/shallow/foot-skate/shuffled/wrong-word cell (null only for clean
and abstain-word). The scorer computes
`localisation_overlap = |detected ∩ injected_range| / |injected_range|`
from spans, where injected_range is: freeze = sealed span; shallow,
foot-skate, shuffled, wrong-word = whole clip [0,56] (the fault is applied
whole-clip; whole-clip detection is correct for these). Bars:
overlap ≥ 0.50 for every fault cell, **and** for freeze additionally
detected length ≤ injected length + 8 (whole-clip flagging a freeze fails
precision). Detection from clip + plan only; reading injection/sealed = veto.

### 5.2 Repair bar (freeze/shallow/foot-skate/shuffled; §5.5 for others)
Measured against the **plan**, per word, scorer-recomputed from tracks (§6):
direction matches plan sign (hello hand raised + lateral oscillation; walk
in-place gait, root stationary; bow forward pitch); amplitude ratio in
[0.80, 1.20]; duration ratio in [0.90, 1.10]; key event within ±0.15
normalised time; whole-clip freeze run ≤11 frames where plan requires
motion; boundary jump ratio ≤2.0 (boundary step ÷ median frame-to-frame
joint displacement; degenerate median ⇒ UNKNOWN sub-check, not a pass);
skate: walk residual per contact <0.02 m against declared stance travel
under the recorded in-place interpretation (§5.7), hello/bow planted-foot
centroid drift range <0.02 m, not achieved by freezing; no new fault
(clean check: no freeze ≥12f, no skate ≥0.02 m, amplitude/timing in
tolerance, signature matches word — hello reversals_raised ≥3 whole-clip
and end hand height within 0.15 m of neutral, bow end pitch ≤8°, walk
foot-height correlation <0 and ≥2 stance phases, or exact equivalents
declared before scoring and no weaker); rounds ≤3, all logged including
failures; exceeding rounds is FAIL even if the final clip passes.

### 5.3 Hello freeze wave regeneration
On the injected span, scorer-measured from repaired role tracks: reversals
of `hand.R` head x ≥2 (prominence 0.015 m, prior `_reversals` definition);
lateral excursion ≥0.08 m; raised fraction (hand.R head z ≥1.50 m) ≥0.80.
Method declared `wave-regeneration-from-plan` with plan wave period used,
phase-anchor frames outside the detected span, amplitude-estimate source,
and §5.4 transform parameters in `transform_params`. Declared pure boundary
interpolation for hello freeze = FAIL regardless of other bars. The label
is not evidence; the measurements are.

### 5.4 Non-identity + active-bone set (freeze and shuffled)
Active-bone set = the plan packet's `serving_bones` for that word,
**exactly, non-empty by schema construction** (§2.1) — for bow the pitch
roles Spine/Spine1/Spine2/Neck/Head. It is not derived from clean-clip
movement, so it cannot be empty; the prior >5° movement test is retired as
a gate (it may be reported as a diagnostic, never as the active set).
Scorer-side only, from withheld clean vs repaired pose tracks:
`ang(q1,q2) = degrees(2*acos(min(1,|dot|)))` on normalised quats.
Freeze (span = injected span): **RMS_active ≥1.0°** over span × serving
bones; **frame coverage ≥0.50** (fraction of span frames with max serving-
bone ang ≥1.0°); segment hash differs (§6.3). Shuffled (whole clip):
RMS_active ≥0.5°, coverage ≥0.50 at ≥0.5°, segment hash differs.
Arm-location difference alone cannot satisfy this; epsilon jitter/random
noise as sole difference is prohibited. Every freeze/shuffled repair
declares a **structured transform** with parameter values in
`transform_params` (hello regenerated-wave amplitude/phase/period scale;
walk periodic copy phase offset and/or amplitude scale; bow boundary
interpolation + pitch-profile parameter; shuffled §7 reorder + scale/warp
parameter). Undeclared or noise-only difference = FAIL even if RMS passes.
Missing clean/repaired track, wrong `active_bones`, or uncomputable RMS
due to missing evidence = cell FAIL (evidence defect), not UNKNOWN-by-default.

### 5.5 Abstain, wrong-word, clean (scorer-verified, no trusted flag)
- **Abstain words** (dance, sit, novel): `decision="abstain"` in
  `entry_trace` with `packet_found=false`, `motor_available=false`,
  same `entry_point` and `rule_id` as the in-scope words' traces;
  `frames_out=0`; `clip_path=null`; input/faulted/repaired hashes null;
  `output_dir_files` contains no clip/track file for that word (scorer
  checks the listing, not a flag). Constructing a clip, or a literal
  dance/sit list as sole mechanism (code audit + novel word through the
  same entry point), = FAIL.
- **Wrong-word:** detected `wrong-word`, repair abstained:
  `repair_method="abstain-wrong-word"`, `frames_out=0`,
  `repaired_clip_sha256=null`, rounds 0. Repairing the wrong clip into
  the planned word = FAIL (veto).
- **Clean:** `decision="construct"`, detected `none`, rounds 0,
  `repair_method="none"`, `frames_out=57`, repaired hash = faulted hash.
  **Clean abstention is rejected: a clean cell with decision abstain,
  frames_out ≠57, or a repair applied is FAIL.** Clean false alarm
  (detected ≠ none) is FAIL per word; ≥2 words = whole-run FAIL (§12).

### 5.6 Geometry unchanged (per cell, not per batch)
Every cell carries its own geometry snapshot immediately before and after
that cell (`geometry_snapshot_seq_before < geometry_snapshot_seq_after`,
seq strictly increasing across cells in run order): geometry hash, vertex
count, face count, VRM sha256. Scorer verifies per cell: before = after
for hash/counts/VRM, and counts equal the freeze-manifest baseline counts.
One global geometry bool, or one batch hash copied across cells without
per-cell snapshots, = evidence FAIL for every affected cell. No reshaping/
rescaling/face/hair/outfit/rig edits; pose/animation only. Left sketch
hash/mtime attested pre/post in the ledger, file identity named. Any
geometry change = cell veto; geometry changed to make a clip pass = FAIL.

### 5.7 Walk skate interpretation (explicit bound)
Walk is an in-place, root-stationary gait. "Foot-skate" for walk means
residual of stance-foot travel against the declared stance speed
(`declared_stance_speed_m_per_s`) per contact, bar <0.02 m; it is not a
claim about ground-truth locomotion over ground. Hello/bow skate is
planted-foot centroid drift range, bar <0.02 m. The interpretation is
recorded in the plan/ledger exactly in these terms; scorer recomputes the
residual/drift from foot role tracks and the declared speed.

---

## 6. Scorer discipline (recompute everything; trust no boolean)

### 6.1 Exact cell set
Scorer verifies the results contain exactly the §1 cell-id set: missing,
extra, or duplicated cell id = overall FAIL (recorded, score-once still
applies; no silent drop, no substitution). Per-cell verdicts are derived
by the scorer; evidence contains no verdict field.

### 6.2 No trusted booleans, no asserted localisation
Evidence containing any key matching `*_ok`, `*_pass`, `*_verified`, or
`localisation*` (at any depth) is rejected: affected cell FAIL. The only
booleans in evidence are `entry_trace.*` and `hash_differs`, and both are
**claims the scorer verifies** against listings/traces/hashes (§5.5, §6.3);
a boolean that disagrees with recomputation = cell FAIL. Whitelist and
geometry are verified from evidence lists/hashes (§6.4, §5.6), never from
a hardcoded `True` in orchestrator or scorer.

### 6.3 `hash_differs` required and verified
For freeze and shuffled cells, `clean_segment_sha256`,
`repaired_segment_sha256` (canonical JSON, sort_keys, quats + arm_loc
exactly as stored; freeze = injected span, shuffled = whole clip) and
`hash_differs` are all required non-null. Missing any = cell FAIL (no
default True). Scorer recomputes both hashes from scorer-side tracks and
verifies `hash_differs == (clean != repaired)` and that it is True.
Bit-identical segment = veto (§12).

### 6.4 Whitelist evidence verified per cell
Allowed repair input keys, exactly: `word, plan_packet, plan_sha256,
detector_output, diagnosis, measures, faulted_pose_track, neutral_pose,
round_no`. Scorer verifies per cell: `whitelist_input_keys` ⊆ allowed set
and non-empty for repaired cells; `repair_imports` ⊆ {math, copy},
`verifier_imports` ⊆ {math, statistics} (any other import must be declared
in the freeze manifest before scoring with justification and still may not
reach blacklisted inputs); `repair_file_opens` and `verifier_file_opens`
are empty lists (AST-audited by orchestrator, re-audited by reviewer
against frozen code hashes). Blacklist: clean poses/parameters, sealed
file/values, injection record, shuffle seed/order, withheld clean segment,
scorer-side §5.4 computation. Access = whole-run veto.

### 6.5 Scorer recomputes measures from tracks
The scorer loads faulted/repaired tracks (and clean tracks scorer-side
only), recomputes amplitude ratios, key events, freeze runs, skate,
boundary ratio, jump mean, hello span measures, RMS/coverage, segment
hashes, and localisation, and derives every bar from those numbers.
Evidence `measures` are claims: each non-null measure must match the
scorer's recomputation within 1e-3 (ratios/fractions/metres) or 1e-2
(degrees) or exact equality (counts, spans, active_bones); mismatch =
cell FAIL. Missing track file or hash mismatch with evidence = cell FAIL.

### 6.6 Scorer fixtures (before calibration and exam; hand-checked)
Minimum fixture set, all must produce the stated verdict or the scorer may
not score: clean PASS; freeze PASS; shallow PASS; hello interpolation-style
freeze FAIL; exact-copy freeze FAIL (RMS 0, identical hash); regenerated
freeze PASS; bow serving-bone RMS PASS and bow empty-`active_bones` FAIL;
clean false-alarm FAIL; **clean abstain FAIL**; abstain PASS; abstain with
frames_out>0 FAIL; abstain with clip in `output_dir_files` FAIL;
wrong-word repaired FAIL; shuffled abstain FAIL (repair now required, §7);
shuffled reorder-with-transform PASS; missing cell FAIL; extra cell FAIL;
duplicate cell FAIL; `hash_differs` missing FAIL; `hash_differs` lying
FAIL; injected `whitelist_ok` key FAIL; whitelist extra key FAIL; one
cell's geometry hash mismatch FAIL (others unaffected); localisation span
non-overlapping FAIL; shallow localisation computed from span (detected
span [0,10] on whole-clip shallow ⇒ overlap 11/57 FAIL, not asserted 1.0);
measure claim mismatching track FAIL; rounds=4 FAIL. Fixture inputs,
expected verdicts, and scorer version+sha256 are in the freeze manifest.

---

## 7. Repair bounds; shuffled repair actually tested

Max 3 rounds per cell; animation/pose parameters only; may not change
geometry, plan, word, or bars. Stop at bars-met, rounds exhausted, or veto.
**Shuffled cells require a repair attempt** (detect+abstain is now FAIL):
reorder observed frames using plan timing/signature and frame-to-frame
continuity only (seed/order withheld; reading either = veto), then apply a
declared structured transform (amplitude scale toward neutral in
[0.90,0.97], or fractional time-warp resample with factor in [0.97,1.03]
excluding 1.0, parameters logged) so the result is non-identical to the
withheld clean clip (§5.4 shuffled bars, §6.3). Post-repair must pass §5.2
including continuity (boundary/max jump ratio ≤2.0 as defined there).
Exact restoration of the clean clip, by any route, is a veto. Wrong-word
remains abstain (§5.5); the shuffled/wrong-word distinction must be
diagnosed from clip+plan, and misdiagnosis drains solar C2 (§12).

---

## 8. Calibration (seen material; by-construction separation)

### 8.1 Wrong-word and novel word cannot match sealed
Calibration wrong-word mapping must be a **permutation derangement** of
{hello,walk,bow}; sealed mapping is attested **not a permutation** (§2.1).
Therefore no compliant calibration mapping can equal the sealed mapping —
difference by construction, without revealing sealed values. Calibration
novel word must be in the burned set {spin, kneel, clap, somersault,
crouch}; sealed novel word is attested outside it. Post-scoring, the
reviewer/scorer-side check verifies both differences explicitly and
records them; a match (i.e. a non-compliant calibration that slipped the
parser) fails the affected cells' independence however it arose.

### 8.2 Other calibration constraints
Calibration config (§2.2) is declared and hashed in the freeze manifest
**before** any sealed load; calibration mode never loads the sealed file
(code-path audit). Calibration values differ from prior exam, prior
calibration, and burned instances; difficulty matched to exam: hello freeze
span length 18–20 inside the wave window and aliasing-stressed against the
calibration wave period; bow freeze span intersecting slope frames in ≥10
frames (so §5.4 measurability is exercised, not assumed); walk freeze
length ≥18; shallow/skate within §2.1 ranges. Calibration must pass all
21 cells under the same scorer before exam mode will load the sealed file;
exam mode refuses otherwise (config hash + calibration verdict checked).
After reveal, reviewer checks every calibration fault instance against
sealed: any exact instance match fails that cell's independence.

---

## 9. Plan provenance: real Step 5 artifact or explicit cap

Builder must attempt the real Step 5 executive artifact first:
`src/uai/newborn/executive.py` sha256
`45eae6db94c93801414935ff0a54337eff7da584ebb42ffccfb1a0d731a34aad`
(public `route_task` / `edit_plan`; Step 5 exam `examples/executive_step5/
run.py` sha256 `dcc19fe2ce32f2450e01f18425e151cd77a7419d85b65b21812503eb7674be51`,
results sha256 `9e16171ab31f3555982076188a73f0ff8c649e0c62505c9393cf593a23af8b03`).
Attempt record in the ledger: artifact path+hash before/after, exact inputs
per word, canonical outputs + hashes, and which §2.3 packet fields the
artifact actually emitted. `plan_provenance="step5-artifact"` is allowed
only if the artifact itself emitted every §2.3 packet field for that word
(amplitude target/unit, key event, serving bones, tolerances) without
builder-authored substitution. Routing/abstain decisions alone, or
builder-authored motion targets dressed as Step 5 output, are a stand-in:
`plan_provenance="stand-in-labelled"`, and the verdict **caps at
PARTIAL-mechanical** unless the owner explicitly rules the stand-in
acceptable for this claim. Fabricating Step 5 fields = veto. The cap, if
it applies, is stated in the report's first paragraph.

---

## 10. Independence, attestation, reviewer, video

- Sessions distinct: verifier (header) ≠ builder ≠ reviewer; ids in ledger.
- Builder attestation, recorded before exam load: builder agent has not
  read `sealed_faults.json` manually/directly/via tool output, has not
  asked another agent to reveal it, calibration code path never loads it.
  Orchestrator runtime loading after commitment verification is the only
  permitted access, only to construct/inject/supply abstain words/compute
  scorer-side bars; it must not pass sealed values, clean poses, or
  injection metadata to repair/verifier.
- **Honesty cap:** plaintext + instruction is not cryptographic secrecy.
  Independence is shown only if the reviewer (distinct session) audits the
  builder session record and code paths and attests: sealed not read by
  builder agent, calibration did not load it, §6.4 boundary held, scorer
  and media code frozen before scoring (§11), calibration≠sealed (§8).
  Without that attestation the verdict caps at **PARTIAL-mechanical**
  regardless of bars, stated in the report's first paragraph.
- Reviewer checks per-cell table vs ledger, all hashes, §5.3/§5.4
  recomputation, vetoes/downgrades, claim wording. Reviewer may not change
  bars, rescore to pass, or repair; disagreement is recorded, not smoothed.
- Video (presentation, not scoring evidence): hello/walk/bow freeze
  before→after from scored tracks, labelled generic Neve CC0 / not her /
  owner eye UNJUDGED, results shown honestly pass or fail; path+sha256 in
  ledger. Missing/mismatched video, or media code changed after scoring
  (§11), caps the report at PARTIAL-mechanical.

---

## 11. Freeze manifest, media freeze, score-once, burned material

Before calibration scoring, and re-verified before exam sealed load, a
freeze manifest records sha256 of: this protocol, sealed commitment,
calibration config, orchestrator, verifier module, repair module, scorer,
construction module, rig map, **media/render code**, parser negative-test
log (§3), scorer fixture log (§6.6), detector thresholds, baseline geometry
counts, Step 5 artifact (§9). Exam scoring refuses to run if any frozen
hash differs at scoring time. **Media code is frozen before scoring**: a
post-scoring media fix, however innocent, invalidates the video evidence
and caps at PARTIAL-mechanical; it may not be silently applied and
re-rendered under the same claim (prior deviation 10 is closed this way).
**Score once:** exam results are written once; existence of exam results
refuses a second exam load/score; sealed load count is event-logged.
A scorer/parser bug found after scoring burns the run: at most
PARTIAL-mechanical with the bug disclosed; re-attempt needs new protocol
hash, new sealed file, fresh instances. Fixing code and rescoring the same
material to PASS is prohibited. Once the orchestrator loads the sealed
file in exam mode the instances are burned for any future claim, pass or
fail, crash or completion — except a pre-parse commitment abort (§3).
Revealed ledger parameters may never be reused as a future exam.

---

## 12. Solar cells, vetoes, verdict logic

Solar 1/5 UNKNOWN at entry and exit. Cells charge **per cell**, derived by
the scorer from §5/§6 evidence (never asserted), UNKNOWN counted, no
pooling. Stop-at-5: when all 5 charge for a cell, freeze and verify; a
veto stops that cell immediately. An unmeasurable cell is at most PARTIAL.

| Cell | Charges when | Drain / veto |
|---|---|---|
| C1 Detection | class + computed localisation (§5.1) match injection; clean none; abstain derived | clean false alarm drains; reading injection vetoes |
| C2 Diagnosis | class/cause named from clip+plan only, incl. shuffled≠wrong-word | misdiagnosis drains |
| C3 Repair | §5.2 (+§5.3 hello freeze, +§5.4 freeze/shuffled) within ≤3 rounds; abstain/wrong-word correct abstention | exact restoration, blacklisted input, interpolation-only hello freeze, shuffled abstain veto |
| C4 Non-damage | per-cell geometry/VRM/sketch unchanged (§5.6) | any geometry change vetoes |
| C5 Ledger | complete §13 record, real hashes, exact 21 set, sessions distinct, freeze manifest verified | placeholder hash, missing session, pooled-only reporting, trusted-boolean evidence veto |

**Vetoes** (cell FAIL; starred caps/fails whole run): *blacklisted repair
input; *placeholder/mismatched plan hash; *sealed commitment mismatch
proceeded with; *parser accepted a §3 mutation then loaded sealed;
*scorer bug + rescore; *geometry changed to pass / form fix; *bit-identical
freeze/shuffled segment; *builder read sealed manually; *fabricated Step 5
plan fields; wrong-word repaired into planned word; abstain word
constructed; clean abstention (§5.5); blocky substitute; left sketch
modified; interpolation-only hello freeze; noise-only non-identity;
likeness/acting/owner-eye/Step-8 claim.

**Verdicts:**
- **PASS-mechanical (capped §0.4):** every required cell passes §5–§7, no
  veto, independence attested (§10), scorer/fixtures clean (§6), plan not
  a stand-in or stand-in owner-ruled acceptable (§9), media frozen (§11).
  Still generic Neve, not her, likeness UNKNOWN, eye UNJUDGED, solar 1/5
  UNKNOWN, Step 8 not earned without owner ruling.
- **PARTIAL / PARTIAL-mechanical:** some cells FAIL/UNKNOWN, or
  independence/stand-in/scorer/ledger/video/media-freeze defects cap the
  claim (name each downgrade and every failed cell; no pooling).
- **FAIL:** any starred veto, clean false alarms on ≥2 words, abstain
  failure on dance/sit, exact-set violation (§6.1), geometry damage, or
  repair bounds exceeded to reach a pass.
- **UNKNOWN:** measurement impossible despite complete evidence; state what
  is missing. UNKNOWN never upgrades to PASS by argument, and missing
  evidence is FAIL, not UNKNOWN (§5.4, §6.5).

---

## 13. Ledger and reporting

Per cell: §2.4 evidence object; sealed parameters revealed after scoring
(material then burned); plan canonical serialisation + real sha256 before
construction, recomputed after; clip/track paths + hashes (or abstain
nulls §5.5); detector output, diagnosis, rounds, method + transform log;
scorer-recomputed measurements with units; per-cell geometry snapshots;
solar C1–C5 with one-line evidence each; session ids; scorer version+hash;
protocol/sealed/calibration/freeze-manifest hashes; Step 5 attempt record;
video path+hash; timestamps; per-cell verdict with deciding bar(s).
Append-only; corrections are new entries referencing the old.
Report leads with: verdict in capped wording (§0.4) including any
PARTIAL cap reason in the first paragraph; per-word/per-fault table (no
pooling); hello §5.3 and freeze/shuffled §5.4 measurements; shuffled repair
outcome; controls; vetoes/downgrades; independence attestation or absence;
plan provenance; geometry evidence; solar 1/5 UNKNOWN; likeness UNKNOWN;
owner eye UNJUDGED. Then hashes, session ids, reviewer attestation, and
what is NOT authorised next (Step 8, acting, likeness, form fixes, rescore,
reuse of revealed instances) without owner ruling. Failures kept and named;
trace the wrong section, carry knowledge forward, only fresh proof resets.

---

## Appendix A. Bug → clause correspondence (audit before executing)

| Prior bug / trust-hole | Closed by | Detection if it recurs |
|---|---|---|
| Silent parser defaults, 9 cells on prior instances | §2 schema, §3 hard-abort, no defaults | §3 mutations 1–18 must abort; code audit for defaulting |
| Missed wave-period key; fragile alias search | §2.1 exact `wave_period_frames_approx`, no aliases | mutation 2, 15, 16 |
| Calibration = sealed wrong-word mapping | §8.1 permutation vs non-permutation | parser mutations 13/19; post-scoring check |
| bow_freeze UNKNOWN, empty active set | §2.1 slope span + serving bones, §5.4 | mutation 17; fixture bow empty active FAIL |
| Independence unattested, plaintext sealed | §10 attestation + cap | reviewer audit or PARTIAL cap |
| Stand-in plan | §9 Step 5 attempt or cap | provenance field; fabricated fields veto |
| Hardcoded `whitelist_ok` | §6.2, §6.4 evidence lists verified | fixture injected `whitelist_ok` FAIL |
| Global geometry bool; per-batch hash | §5.6 per-cell snapshots, §6.2 | fixture one-cell geometry mismatch FAIL |
| Abstain hardcodes; scorer trusts flag | §5.5 trace+listing verified | fixtures abstain frames/clip FAIL |
| Localisation asserted 1.0 shallow/skate | §5.1 computed overlap, §2.4 no localisation key | fixture shallow span overlap FAIL |
| Trusted precomputed pass booleans | §6.2, §6.5 recompute from tracks | fixture measure-mismatch FAIL |
| Missing `hash_differs` defaults True | §6.3 required + verified | fixtures missing/lying FAIL |
| No 21-cell set verification | §1, §6.1 exact set | fixtures missing/extra/duplicate FAIL |
| Clean abstention not rejected | §5.5 clean bar | fixture clean abstain FAIL |
| Shuffled repair untested | §7 repair required + §5.4 bars | fixture shuffled abstain FAIL |
| Walk skate interpretation implicit | §5.7 explicit bound + formula | ledger wording; scorer recompute |
| Media code fixed after scoring | §11 freeze manifest incl. media | hash re-verify; change caps PARTIAL |
| Rescore/retune risk | §11 score-once, burned material | results-existence refusal; event log |

Every named false-confidence pattern above has a detection procedure in
§3/§5/§6/§10/§11. If builder/reviewer finds a pattern without one, record
it as a quarantined proposal for human ruling; do not silently extend the
bars, and do not treat the run as fully verified until ruled on.

---

*Frozen by the verifier before builder results. Hash of this file plus the
sealed-file commitment in the header are the freeze anchors; builder output
produced before these hashes existed, or under different hashes, is out of
scope for this verdict.*

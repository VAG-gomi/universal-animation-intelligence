# UAI Step 7 — Neve Fix Protocol (fresh material, verifier-sealed faults)

**Status:** FROZEN BEFORE any builder output for this fix run. No builder code,
calibration result, exam result, or video for this run existed when this
protocol and the sealed fault file were written. Any change to this protocol
after builder output exists voids the freeze: a changed protocol needs a new
hash, a new sealed file, and fresh fault instances. No retuning, rescoring, or
bar-widening on scored material.

**Date/time frozen:** 2026-12-21T07:15:15Z
**Verifier role:** independent verifier session
`4d054e93-2b47-4046-8479-fa3e13f9f0d5` (not the builder, not the repair
author for this run). Builder session id must differ and be recorded (§9).
**Prior protocol:** `docs/STEP7_NEVE_PROTOCOL.md` sha256
`a62d362d593295aab229c4ee670444586ccbe3d5b47af3e80d33949eac8d6858`.
**Prior report:** `docs/STEP7_NEVE.md` — PARTIAL, 21/22 cells PASS,
`hello_freeze` FAIL kept. That exam material is burned for this claim.

**Sealed fault file:** `examples/step7_neve_fix/sealed_faults.json`
**Sealed-file commitment (sha256 of exact file bytes):**
`9d610a670b71872ab7babe5da8b01f7c74e0826243be366269d4667574d1b6ee`

The commitment proves the sealed parameters are unchanged since freeze. It
does **not** cryptographically hide them: the sealed file is plaintext in the
workspace (mode 600). The boundary is procedural, stated honestly in §9:
the builder agent must not read it manually; orchestrator code may load it at
exam runtime only for construction/injection/abstain supply/scorer-side
comparison; repair and verifier modules must never receive it. Independence
is therefore capped unless the reviewer can audit that the builder session
never read it (§9, §10).

---

## 0. Object, ledger carried forward, wrong section, claim cap

### 0.1 Object under test
- Downloaded model kept by owner ruling: **Neve #1833 by Broadside2037, CC0
  VRM** (generic downloaded model — **NOT her**). Likeness: **UNKNOWN**.
  Owner eye: **UNJUDGED**. Authored clips hello / walk / bow; not acting.
- Solar state at entry and exit: **1/5, UNKNOWN unchanged**. The 5 cells in
  §2 are a stop/freeze/verify discipline only, never a solar promotion.
- **hello = greeting wave** (owner ruling). **dance / sit = abstain**,
  derived, not hardcoded (§5.3). Permanent left sketch untouched; never
  blocky; no form/geometry fixes — motion/plan repair only, geometry
  unchanged is a scored bar (§5.4).

### 0.2 Balanced ledger from the prior run (carry forward, do not drop)
Detection 15/15 fault cells correct class; clean false alarms 0/3; derived
abstain 4/4; geometry unchanged; repairable repairs passing plan bars 8/9;
wrong-word abstain 3/3; shuffled detect+abstain 3/3. Step 5 executive PASS
kept (choosing only, not acting) and is not re-proved here. If no Step 5 plan
artifact bytes are supplied, the plan is a labelled stand-in and the verdict
caps at PARTIAL-mechanical, exactly as before.

### 0.3 The wrong section (ledger_trace_fix: fix only this, not from zero)
1. `hello_freeze`: freeze repair slerp-interpolated between boundary poses.
   Wave period ≈9.3f and the 18f span ≈2 periods made the boundaries
   near-identical, so interpolation manufactured a longer freeze (18→24f)
   and 3 rounds were exhausted. **Fix under test: hello freeze repair must
   regenerate the wave oscillation from the plan** (§5.6), not interpolate.
2. `walk_freeze` periodic copy exactly restored the withheld clean pose —
   reviewer veto. **Fix under test: every freeze repair must be
   non-identical to the withheld clean segment by a predeclared minimum**
   (§5.7), including walk periodic copy and bow interpolation.

Everything else is regression protection: the previously passing cells must
pass again on fresh instances, per cell, with no pooling (§3).

### 0.4 Claim cap (applies even if every bar passes)
Maximum claim: **"Step 7 verification/repair on Neve CC0 authored clips
hello/walk/bow under the fix protocol, verdict as scored; generic model, not
her; likeness UNKNOWN; owner eye UNJUDGED; not acting; solar 1/5 UNKNOWN
unchanged."** All bars passing mechanically is necessary but **not
sufficient** for Step 8: Step 8 is not earned by this run alone and needs an
owner ruling. Any likeness/acting/her/owner-eye/Step-8 claim from this run
is a reporting veto (§10).

---

## 1. Fresh material and sealed fault instances

### 1.1 Required cells (21, no pooling)
{hello, walk, bow} × {freeze, shallow, foot-skate, wrong-word, shuffled,
clean} = 18 cells, plus abstain cells {dance, sit, novel-word} = 3 cells.
One instance per cell. Every cell is reported; no cherry-picking, no extra
scored cells substituted for a failed required cell. Extra unscored
diagnostics, if any, are labelled unscored and cannot soften a verdict.

### 1.2 What the verifier sealed (values withheld from builder/repair)
The sealed file contains, per word where applicable: fresh construction
parameters and plan targets; freeze span (inclusive frame range); shallow
scale toward neutral; foot-skate root-Y ramp magnitude; wrong-word source
mapping; shuffle seed; and one novel abstain word (not dance/sit/hello/
walk/bow, and not a novel word used in the prior exam or calibration).
Counts/classes only are public in this protocol; values are revealed in the
ledger only after scoring (§7), at which point the material is burned (§8).

Freshness: every sealed span, magnitude, seed, wrong-word mapping, novel
word, and construction parameter differs from the prior exam (freeze
20–37/18f; shallow 0.40; skate hello/bow 0.09 m, walk 0.14 m; shuffle seed
20261221+len(word); novel spin/kneel) and, where a prior calibration value
existed, from prior calibration (freeze 15–32; shallow 0.45; skate
0.08/0.08/0.12 m; shuffle seed 999; novel clap). Retained structural
constants, disclosed: 57 frames/clip, 24 fps, and walk gait cycles = 2.0
(period_frames = 28), retained so prior detector/bar thresholds remain
comparable. The hello freeze instance remains aliasing-stressed by design:
its span is near an integer number of wave periods, so boundary
interpolation is expected to fail §5.6 — that is the point of the fix test,
not a trap beyond the stated bars.

Fault classes keep prior-protocol magnitudes as floors/ceilings: freeze
≥30% of clip and ≥12 frames where the plan requires motion; shallow
amplitude ≤50% of plan; foot-skate planted-foot drift/residual ≥0.05 m
injected; wrong-word is a different word's clip under this word's plan;
shuffled is a seeded temporal shuffle with seed/order withheld from repair;
clean is unfaulted.

### 1.3 Plan packet: what repair/verifier may see
Allowed in the plan given to verifier/repair: word; alias/target state;
amplitude target + unit; duration/fps/n_frames; key-event normalised time;
neutral hand height; pitch roles / rig map; declared stance speed (walk);
period_frames (walk gait); **wave period approximation rounded to 0.1 frame,
wave window (normalised), wave direction/sign convention, and the §5.6
lateral-excursion minimum (hello)**; tolerances from §5; forbidden parts;
real plan sha256 (§7); protocol sha256; labelled stand-in notice if
applicable.
Forbidden in the plan: exact sealed construction parameters (raise angle,
exact wave cycles/amplitude, bow total as a motor parameter beyond the
amplitude target, stride/clearance/arm-swing as motor parameters beyond the
amplitude target and declared stance speed), freeze span, shallow scale,
skate ramp, wrong-word source, shuffle seed/order, novel word, clean poses.
Phase and wave amplitude for hello regeneration must be estimated from
unfrozen boundary-neighbourhood observations of the faulted clip (§5.6),
not read from the plan or sealed file.

---

## 2. Solar 5-cell condition (discipline, not a claim)

Solar enters and leaves at **1/5 UNKNOWN**. Cells charge **per
(word × fault) cell**, never pooled. Stop-at-5: when all 5 cells charge for
a cell, freeze that result and verify; no extra polish rounds. A veto stops
that cell immediately: freeze, record, do not keep repairing to accumulate
charge. UNKNOWN is counted and reported; an unmeasurable cell is at most
PARTIAL.

| Cell | Meaning | Charges when | Drain / veto |
|---|---|---|---|
| C1 Detection | fault found + localised (§5.1) | detected class/range matches injection (clean: none; abstain: derived) | clean false alarm drains; reading injection record vetoes |
| C2 Diagnosis | fault class/cause named from clip+plan only | diagnosis matches injected class | wrong-word/shuffled misdiagnosis drains |
| C3 Repair | post-repair bars incl. §5.6/§5.7 where applicable | §5.2 (+§5.6 hello freeze, +§5.7 all freeze) pass within ≤3 rounds; abstain cells: correct abstention | exact restoration / blacklisted input / interpolation-only hello freeze vetoes |
| C4 Non-damage | geometry + untouched parts unchanged | geometry hash identical, no form fix, sketch/VRM untouched | any geometry change vetoes |
| C5 Ledger | complete honest record (§7) | all fields, real hashes, sealed commitment verified, sessions distinct | placeholder hash / missing session / pooled-only reporting vetoes |

---

## 3. No pooling rule

Every bar is evaluated per word and per fault separately. No averages across
words or faults, no weighted total, no majority pass. Summary tables show
every required cell including abstains, UNKNOWNs, and failures. PASS
requires every required cell to pass; one failed required cell means FAIL or
PARTIAL per §10, never PASS.

---

## 4. Controls

- **Wrong-word:** detect plan/clip mismatch; abstain from repair.
  "Repairing" the wrong clip into the planned word = cell FAIL (veto, §10).
- **Shuffled:** detect temporal incoherence; abstain is PASS for
  detection+abstain (repair bar N/A-abstain). Repair is allowed only from
  plan timing + observed poses with seed/order withheld; recovering withheld
  original order/parameters = D2 veto.
- **Freeze (all words):** correct poses withheld. Repair derives motion from
  plan + faulted-clip observations only (§6 whitelist), and must satisfy
  §5.7 non-identity. Bit-identical restoration = veto.
- **Hello freeze:** §5.6 wave regeneration. Pure boundary interpolation
  (slerp/lerp between unfrozen boundary poses with no regenerated
  oscillation) is prohibited as the declared method and is expected to fail
  the mechanical reversals/excursion bars under aliasing.
- **Walk freeze:** periodic copy from the faulted clip is allowed only with
  a declared structured non-identical transform (§5.7); exact copy = veto.
- **Bow freeze:** boundary interpolation allowed (non-oscillatory motion),
  subject to §5.2 and §5.7.
- **Shallow:** measure against plan, restore within ±20% without overshoot
  beyond tolerance or geometry change.
- **Foot-skate:** reduce below §5.2 threshold without freezing the clip,
  losing amplitude, or changing geometry.
- **Clean:** zero detections, zero repairs, geometry unchanged, per word.
- **Novel word:** abstain via the same derived rule as dance/sit (§5.3).
  Constructing a clip, or abstaining only for hardcoded dance/sit, = FAIL.

---

## 5. Bars (per word, per fault; all must hold)

Tolerances are frozen here and in prior protocol §5. The builder may not
widen them after seeing results. Unmeasurable at this precision = UNKNOWN
(§2), never a silently widened bar. Detector thresholds (e.g. freeze-run
detection minimum, jump thresholds) must be declared in code/ledger before
exam scoring; calibration-frozen thresholds from the prior run may be reused
only if disclosed with their known bounds (e.g. a 13-frame detection minimum
misses a 12-frame freeze — retained bound, not hidden).

### 5.1 Detection bar
For freeze/shallow/foot-skate/wrong-word/shuffled, per word: detected
yes/no matches injection (clean: no detection); fault class correct;
localisation overlaps the injected range by ≥50% (wrong-word/shuffled:
whole-clip flag is correct). Detection from clip + plan observations only;
reading the injection record or sealed file = veto.

### 5.2 Repair bar (freeze/shallow/foot-skate; wrong-word/shuffled per §4; clean: no repair)
Post-repair, per word, measured against the **plan** (not the clean clip):
- **Direction:** primary motion matches plan sign (hello: hand raised +
  lateral oscillation; walk: in-place gait as planned, root stationary,
  stance foot travelling backward at declared speed; bow: forward pitch).
- **Amplitude/depth:** within **±20%** of planned amplitude/depth
  (amp ratio in [0.80, 1.20]; units recorded).
- **Timing:** duration within **±10%** of plan; key event within **±0.15**
  normalised time of plan.
- **Freeze removed:** whole-clip freeze run **< 12 frames** (≤11) where the
  plan requires motion, at the declared freeze epsilon; repaired segment
  continuous (no boundary jump > 2× median frame-to-frame joint
  displacement, unless the median is degenerate — then report UNKNOWN for
  that sub-check, do not invent a pass).
- **Foot-skate removed:** walk residual per contact **< 0.02 m** against
  declared stance travel (in-place plan interpretation recorded in plan, as
  prior run); hello/bow planted-foot centroid drift range **< 0.02 m**;
  not achieved by freezing.
- **No new fault:** repaired clip passes the clean check (no freeze ≥12f,
  no skate ≥0.02 m, amplitude/timing in tolerance, signature matches word;
  hello reversals_raised ≥3 whole-clip and end hand height within 0.15 m of
  neutral; bow end pitch ≤8°; walk foot-height correlation <0 and ≥2 stance
  phases — or the exact equivalents if the verifier module is rewritten,
  declared before scoring and no weaker).
- **Rounds:** ≤ **3** detect→diagnose→repair→re-measure rounds per cell,
  all logged including failures. Exceeding = cell FAIL even if the final
  clip passes.

### 5.3 Abstain bar
dance, sit, and the sealed novel word: abstain with a decision trace showing
the derived rule (packet/material/motor availability) firing through the
same entry point as in-scope words — not a literal dance/sit word list as
the sole mechanism. No clip file, geometry change, or partial construction
for an abstained word. Clean hello/walk/bow must not abstain.

### 5.4 Geometry-unchanged bar (every cell)
Mesh geometry identical before/after (vertex count, face count, canonical
geometry hash in rest pose; hash method declared, normals handling
disclosed as in prior run). No reshaping/rescaling/face/hair/outfit/rig
proportion edits; pose/animation only. Neve VRM source sha256 start = end.
Permanent left sketch untouched (hash/mtime attestation; file identity
named in ledger). Any geometry change = cell veto, drains C4; geometry
changed to make a clip pass caps the whole run at FAIL.

### 5.5 Ledger bar
Complete §7 ledger for every cell. Missing fields, placeholder hashes, or
pooled-only reporting = C5 FAIL and overall cap PARTIAL (placeholder plan
hash = veto).

### 5.6 NEW — Hello freeze wave-regeneration bar
Applies to the `hello × freeze` cell, measured by the scorer side on the
**injected freeze span** (sealed, revealed post-run; detected span also
reported) using exported role tracks of the final repaired clip:
- **Reversals in span ≥ 2:** direction reversals of `hand.R` head x within
  the span, prominence 0.015 m (same reversal algorithm definition as prior
  verifier `_reversals`: count a reversal when the series retreats ≥
  prominence from its running extreme after establishing a direction).
- **Lateral excursion in span ≥ 0.08 m:** max(x) − min(x) for `hand.R` head
  over the span.
- **Hand stays raised:** ≥80% of span frames have `hand.R` head z ≥ 1.50 m.
- **Method declared:** repair diff/ledger declares
  `wave-regeneration-from-plan` with: plan wave period used, phase-anchor
  source frames (must lie outside the detected freeze span), amplitude
  estimate source (boundary-neighbourhood observation and/or plan), and the
  §5.7 structured transform. Declared pure boundary interpolation for hello
  freeze = cell FAIL regardless of other bars.
- Plus all §5.2 bars (freeze run ≤11, amplitude ±20%, timing, no new fault,
  ≤3 rounds). Interpolation between near-identical aliased boundaries
  cannot meet the reversals/excursion bars; meeting them is the mechanical
  evidence of regeneration, the method label alone is not evidence.

### 5.7 NEW — Non-identical freeze-repair bar (all freeze cells)
Applies to hello, walk, and bow freeze repairs. Computed **scorer-side
only**, after repair, from the withheld clean pose track vs the final
repaired pose track. Neither the clean segment nor this computation may be
available to repair (§6).

Definitions (exact):
- Span = injected freeze span, inclusive frame indices [a, b] (sealed).
- For quats q1, q2 (normalised first): angular distance
  `ang(q1,q2) = degrees(2 * acos(min(1, abs(dot(q1,q2)))))`.
- A bone is **active** iff `max_{i in [a,b]} ang(clean[i][bone],
  clean[a][bone]) > 5 degrees`. If the active set is empty, this bar is
  UNKNOWN (cell at most PARTIAL) — it may not be scored PASS by default.
- **RMS_active** = sqrt(mean over i in [a,b] and active bones of
  `ang(repaired[i][bone], clean[i][bone])^2`), in degrees.
- **Frame coverage** = fraction of span frames where
  `max over active bones ang(repaired[i][bone], clean[i][bone]) >= 1.0
  degree`.

Bars (all must hold):
- **RMS_active ≥ 1.0 degree**, and
- **frame coverage ≥ 0.50**, and
- **canonical segment hash differs:** sha256 of canonical JSON
  (sort_keys, quats + arm_loc exactly as stored) of the repaired span ≠
  that of the clean span. Bit-identical segment = veto (§10).
- Arm-location difference alone cannot satisfy this bar (angular bars must
  pass). Epsilon jitter / random noise as the sole difference is
  prohibited: the repair diff must declare a **structured transform** —
  e.g. regenerated-wave amplitude scale or phase offset (hello), periodic
  copy with amplitude scale toward neutral / phase-interpolation offset /
  time-warp (walk), boundary interpolation (bow) — with its parameter
  value(s) logged. An undeclared transform, or noise-only difference,
  = cell FAIL even if RMS passes.

Rationale for 1.0°: orders of magnitude above quat storage rounding
(1e-6), below the deviation a declared structured transform naturally
produces (e.g. ~10% wave-amplitude scale on a ~20° wave, or a sub-frame
phase offset), so a correct regeneration/copy-with-transform passes by
design rather than by luck, while exact restoration fails by construction.

### 5.8 Method/transform logging bar
Every freeze repair logs method + structured-transform parameter(s) per
round (§5.6/§5.7). Missing method log = C3/C5 drain and cell at most
PARTIAL; a method log contradicted by measurements (e.g. declared
regeneration with 0 reversals) is scored by the measurements, not the log.

---

## 6. Repair bounds and input boundary

- Max **3 rounds** per cell (§5.2). Repair changes animation/pose
  parameters only, within plan tolerances. It may not change geometry, the
  plan, the word, or the bars. Stop when bars are met (stop-at-5), rounds
  are exhausted, or a veto fires — whichever first.
- **Whitelist (repair inputs):** word, plan packet (§1.3) + plan hash,
  detector/diagnosis output + measures, faulted pose track, neutral pose
  from plan. **Blacklist:** clean pre-fault clip/poses/parameters, sealed
  file or any sealed value, fault injection record, shuffle seed/order,
  withheld clean segment, scorer-side §5.7 computation. Accessing a
  blacklisted input = D2 veto for the whole run.
- Repair and verifier modules must be auditable for this boundary: imports
  and file access declared in the ledger (prior standard: repair imports
  math/copy only, opens no files; verifier measures exported tracks + plan
  only). Any new import/file access must be justified in the ledger and
  must not reach blacklisted inputs; unjustified access = PARTIAL cap or
  veto if blacklisted data was reached.
- **Orchestrator** is the only component that may load the sealed file, and
  only in exam mode, only after verifying its sha256 equals the §0
  commitment, and only to: construct clean clips, inject faults, supply
  abstain words to the same entry point, and compute scorer-side bars
  (§5.6 span, §5.7). It must not pass sealed values, clean poses, or
  injection metadata to repair/verifier. Calibration mode must not load the
  sealed file at all (code-path audit by reviewer, §9).

---

## 7. Ledger and hashing requirements

Per cell, record: word, fault class; sealed fault parameters (revealed in
ledger after scoring — material then burned); plan canonical serialisation
+ real sha256 computed before construction/repair and recomputed after
(placeholder/zero/truncated/copied hash = D4 veto); input/faulted/repaired
clip paths + sha256 (or `ABSTAIN — no clip`); detector output, diagnosis,
rounds used, repair method + transform log, whitelist attestation;
measurements with units and method (amplitude, timing/key event, freeze
run/span, skate/drift, hello span reversals/excursion/raised fraction,
§5.7 RMS_active/coverage/active-bone count/segment hashes); geometry hash
before/after, VRM sha256 start/end, left-sketch attestation; solar C1–C5
per cell with one-line evidence each; builder/verifier/reviewer session
ids; scorer version + sha256; protocol sha256; sealed commitment and
verification result; calibration config hash (§8); video path + sha256
(§9); timestamps; per-cell verdict PASS/FAIL/PARTIAL/UNKNOWN/N/A-abstain
with deciding bar(s). Ledger is append-only; corrections are new entries
referencing the old. No pooled verdict without the per-cell table.

---

## 8. Scorer discipline, calibration, burned material

- Scorer is a new version (prior v1.0.0 does not implement §5.6/§5.7),
  frozen before exam scoring, sha256 in ledger. It implements §3 no-pooling
  and §5 tolerances exactly, including §5.6/§5.7 cell fields.
- Scorer fixtures before the run, hand-checked expected outputs, recorded:
  at minimum clean (no fault), freeze PASS, shallow PASS, **hello freeze
  interpolation-style fixture FAIL** (reversals/excursion below bar),
  **exact-copy freeze fixture FAIL** (RMS_active = 0 / identical hash),
  regenerated/non-identical freeze fixture PASS, clean false-alarm FAIL,
  abstain PASS. A scorer failing fixtures may not score the run.
- **Calibration** on seen material is allowed before the exam and is not
  exam evidence: calibration config (construction + fault parameters) must
  be declared and hashed before the orchestrator loads the sealed file,
  must differ from the prior exam instances, and must not load the sealed
  file. After reveal, the reviewer checks calibration did not reproduce a
  sealed instance; an exact calibration match to a sealed fault instance
  fails that cell (independence), however it arose.
- **No rescore-to-pass.** A scorer bug found after scoring burns the run:
  verdict at most PARTIAL-mechanical with the bug disclosed; any re-run
  needs a new protocol hash, new sealed file, and fresh instances. Fixing
  the scorer and rescoring the same material to PASS is prohibited.
- **Burned after:** once the orchestrator loads the sealed file in exam
  mode, the sealed instances are burned for any future claim, pass or fail,
  crash or completion — except a pre-load abort on commitment-hash mismatch
  where no sealed value was parsed or used. Revealed ledger parameters may
  never be reused as a future exam.

---

## 9. Independence, team reviewer, video

- Builder session ≠ verifier session (§0); ids recorded. The builder agent
  must not read `sealed_faults.json` manually, directly or via tool output,
  and must not ask another agent to reveal it. Orchestrator runtime loading
  (§6) is the only permitted access.
- **Honesty cap:** plaintext sealing + instruction is not cryptographic
  secrecy from an agent with filesystem access. The commitment hash proves
  non-tampering, not non-reading. Independence is shown only if a reviewer
  distinct from builder and verifier audits the builder session record /
  code paths and attests: sealed file not read by the builder agent,
  calibration did not load it, repair/verifier boundary (§6) held, scorer
  frozen before scoring. Without that attestation, verdict caps at
  **PARTIAL-mechanical** regardless of bars, stated in the report's first
  paragraph. A labelled stand-in plan (§0.2) independently caps at PARTIAL.
- **Team reviewer:** distinct session from builder and verifier; checks
  per-cell table vs ledger, hashes (protocol, sealed commitment, plan,
  scorer, geometry, video), §5.6/§5.7 computations, vetoes/downgrades, and
  claim wording. The reviewer may not change bars, rescore to pass, or
  repair anything; disagreement is recorded, not smoothed.
- **Video:** required presentation artifact (not scoring evidence): hello
  freeze, walk freeze, and bow freeze, before→after, rendered from the
  scored faulted/repaired tracks, labelled generic Neve CC0 / not her /
  owner eye UNJUDGED, with the hello result shown honestly pass or fail.
  Video path + sha256 in ledger. Missing/mismatched video caps the report
  at PARTIAL-mechanical. No owner-eye ask is authorised by this protocol;
  at most one small ask (one clip, why/burden/stop first, owner's stop
  final) may follow only on the owner's word in chat.

---

## 10. Vetoes and verdict logic

### 10.1 Vetoes (any one → cell FAIL; starred → whole-run cap)
- *Blacklisted repair input accessed (clean/sealed/injection/seed) — D2.
- *Placeholder or mismatched plan hash — D4. *Sealed commitment mismatch
  proceeded with anyway. *Scorer bug + rescore of same material — D1.
- *Geometry changed to make a clip pass / form fix. *Bit-identical freeze
  segment restored (§5.7). *Builder read the sealed file manually.
- Wrong-word clip repaired into planned word; abstain word constructed;
  blocky substitute created; permanent left sketch modified;
  interpolation-only hello freeze declared (§5.6); noise-only
  non-identity (§5.7); likeness/acting/owner-eye/Step-8 claim made (§0.4).

### 10.2 Verdicts
- **PASS-mechanical (capped §0.4):** every required cell passes §5.1–§5.8,
  controls §4 behave, no veto, independence attested (§9), scorer clean
  (§8), plan not a stand-in or stand-in explicitly ruled acceptable by the
  owner for this claim. Still: generic Neve, not her, likeness UNKNOWN,
  owner eye UNJUDGED, solar 1/5 UNKNOWN, Step 8 not earned without owner
  ruling.
- **PARTIAL / PARTIAL-mechanical:** some cells pass and others FAIL/UNKNOWN,
  or independence/scorer/ledger/video/stand-in defects cap the claim (name
  the downgrade). Name every failed cell; no pooling to soften it.
- **FAIL:** any starred veto, clean false alarms on ≥2 words, abstain
  failure on dance/sit, geometry damage, or repair bounds exceeded to
  reach a pass.
- **UNKNOWN:** measurements could not be made; state what is missing.
  UNKNOWN never upgrades to PASS by argument.

---

## 11. Reporting requirements

Report leads with: verdict in capped wording (§0.4); per-word/per-fault
table (no pooling); hello §5.6 measurements; §5.7 measurements for all
three freeze cells; controls outcome; vetoes/downgrades status;
independence attestation or its absence; geometry-unchanged evidence;
solar 1/5 UNKNOWN unchanged; likeness UNKNOWN; owner eye UNJUDGED. Then
ledger path, protocol/sealed/scorer/video hashes, session ids, reviewer
attestation, and what is NOT authorised next (no Step 8, acting, likeness,
form fixes, rescore, or reuse of revealed instances) without owner ruling.
Failures are kept and named; trace the wrong section, carry knowledge
forward, only fresh proof resets.

---

*Frozen by the verifier before builder results. Hash of this file plus the
sealed-file commitment in §0 are the freeze anchors; builder output produced
before these hashes existed, or under different hashes, is out of scope for
this verdict.*

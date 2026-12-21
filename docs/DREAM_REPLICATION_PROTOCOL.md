# UAI Dream-Replication Protocol (verifier-frozen, before builder)

**Status:** FROZEN BEFORE any builder code, calibration result, exam
result, or video for this test exists. Any change after builder output
exists voids the freeze: a changed protocol needs a new hash, fresh
sealed prompts/seed, and fresh material. No retuning, rescoring, or
bar-widening on scored material. **Score once** (§11).
**Verifier session:** `364053ac-3a5f-4ac8-a93a-d15472f8a37d` (VERIFIER
role; not the builder, not the reviewer). Builder and reviewer session
ids must differ from this and from each other, and be recorded (§10).
**This protocol builds nothing and scores nothing.** It freezes the
question, the organs to be created, and the bars, so the builder cannot
move them after seeing results.

Owner idea under test: can UAI animate what it learned from replication,
dream-like but very clear, by creating extra tools/organs — UAI is
strong when it has the correct tools/organs. This protocol tests exactly
that, and nothing larger (§0.4 cap).

---

## 0. Object, ledger, wrong section, claim cap

### 0.1 Object under test
- Segment library = the replicated/authored clips only: **hello
  (greeting wave, owner ruling), walk, bow** on Neve #1833, **CC0 VRM,
  generic downloaded model — NOT her**. Likeness **UNKNOWN**. Owner eye
  **UNJUDGED**. 57 frames, 24 fps per library clip (retained structural
  constants from Step 7). No other motion source may enter (§4).
- **dance / sit / novel word = abstain**, derived through the same entry
  point as in-scope words, never hardcoded as a list (§5.5).
- Permanent left sketch untouched; **never blocky; no form/geometry/rig
  fix** — pose/animation only, geometry unchanged is a scored bar (§5.6).
- Solar discipline enters and leaves at **1/5, UNKNOWN unchanged** as a
  TinyTunes claim. The 5 cells in §9 are per-decision stop/freeze/verify
  discipline for this test only, never a solar promotion.

### 0.2 Balanced ledger carried forward (ledger_trace_fix: never zero)
Knowledge, code, and diagnosis carry forward from the best ledger; only
the fresh proof score resets.
- Representation: exists. World model: **FAIL kept** — no world claim
  may be used or implied here.
- Practise: **FAIL kept**, but spacing+direction objective **F1 PASS** —
  spacing/direction may be used as *measures* (§5.3), never cited as a
  practise pass.
- Purpose packets: confirmed, **hello = greeting wave**.
- Step 5 executive: **PASS 240/240, choosing only, not acting** — may
  route/choose; may not be cited as acting or as emitting motion targets
  it did not emit (stand-in cap, §10).
- Step 6 construction: **FAIL kept**. Rig template: **FAIL kept** — this
  test therefore creates **no new rig and no new geometry**; it composes
  pose trajectories on the kept Neve base.
- Step 7 on Neve: **PARTIAL-mechanical, 21/21 cells**, caps stand-in
  plan + independence attestation. Its verifier/repair mechanisms
  (detection, signature measures, non-identity, abstain derivation,
  scorer recomputation) carry forward as the clarity judge's basis (§3),
  not as fresh evidence for this test.

### 0.3 Wrong section traced
Replication works (segments can be reproduced and verified); acting was
never earned. The missing section is between them: **no organ exists
that composes learned segments into a new, still-legible sequence**.
That — not representation, not executive choosing, not the model — is
the section this test adds organs to (§3). If the test fails, trace
which organ failed (composer / blender / judge, §9 cells), fix only
that section, carry everything else forward, and re-prove on fresh
prompts/seed. Never restart from zero; never tune on scored material.

### 0.4 Claim cap (applies even if every bar passes)
Maximum claim: **"Dream-replication composition on Neve CC0: novel,
clear compositions of the learned hello/walk/bow segments under this
protocol, verdict as scored; generic model, not her; likeness UNKNOWN;
owner eye UNJUDGED; not acting; solar 1/5 UNKNOWN unchanged."**
"Dream" here is an operational term defined in §2 only — no claim of
sleep, dreaming, consciousness, general animation, or unseen-motion
ability. All bars passing is necessary, not sufficient, for Step 8 or
acting: **neither is earned by this run**; both need an owner ruling.
Any likeness/acting/her/owner-eye/Step-8/consciousness claim is a veto.

---

## 1. Required cells (exact set, no pooling)

Exam dream cells — 8 compositions, one instance each, every cell
reported. Prompt = purpose sequence only (e.g. greet, then bow);
exact order assignment to cell ids, runtime seed, and transform draws
are sealed (§4, §11):

```
dream_pair_1 .. dream_pair_6     all 6 ordered pairs of distinct
                                 segments {hello,walk,bow}
dream_triple_1, dream_triple_2   2 ordered triples of distinct segments
```

Control cells — 5, exact, §6: `ctrl_shuffled`, `ctrl_freeze`,
`ctrl_hard_cut`, `ctrl_no_verifier`, `ctrl_copy_exact`.
Abstain cells — 4, exact, §5.5: `dance_abstain`, `sit_abstain`,
`novel_abstain`, `dream_with_abstain` (a composition prompt containing
one abstain word, e.g. hello→dance: whole composition abstains, no
partial clip).

No extra scored cells, no substitution for a failed required cell, no
averages/majority/weighted total across cells. Extra diagnostics are
labelled unscored and cannot soften a verdict. PASS requires every
required cell to pass (§9); the scorer verifies the exact set (§7.1).

Calibration (seen material, §8) uses disjoint prompts: the 3 repeat
compositions hello→hello, walk→walk, bow→bow (same segment twice with
declared variation), plus the 5 controls and abstain cells in
calibration form. Calibration must pass before exam material loads.

---

## 2. "Dream-like but very clear" — operational definition

A dream-replication output is **dream-like** iff all of D1–D4 hold, and
**very clear** iff all of K1–K4 hold. Both halves are required; either
alone fails (copy is clear but not dream-like; shuffle is novel but not
clear). Every clause is measured from the pose trajectory (§5); video
is presentation only (§10).

**Dream-like (novel composition of learned segments):**
- **D1 Composition:** ≥2 learned segments from the library, in prompt
  order, each present as a measurable core (§5.1). The whole sequence
  is not in the library (library holds singles only) and the ordered
  transition pair(s) were never replicated as a unit.
- **D2 Not exact copy:** whole-output hash differs from every library
  clip, from the hard-cut concatenation of the same segments, and from
  every calibration output; non-identity distances in §5.4 pass.
- **D3 Declared variation:** at least one non-identity transform per
  cell, chosen by the composer from the runtime seed (§4) and logged:
  amplitude scale with |scale−1| ≥ 0.03, duration warp with
  |warp−1| ≥ 0.03, phase offset ≥ 3 frames, or overlap blend ≥ 6
  frames (overlap is mandatory, §5.2, so D3 is satisfiable by design —
  the other transforms are the dream variation and at least one of
  scale/warp/phase must also be non-identity). Transforms stay inside
  the §5.2 ranges; variation outside them is distortion, not dream.
- **D4 Learned material only:** every frame is a blend/transform of
  library segment poses (§3, §4 whitelist). No external motion data, no
  hand-authored keyframes, no per-pair lookup table, no model trained
  on exam/control outputs.

**Very clear (legible, not random):**
- **K1 Order legible:** the clarity judge (§3), given only the output
  track and the library signatures — not the prompt — classifies each
  core's segment; classified order equals prompt order exactly, with
  the margin bar in §5.3. No extra segment signature in any core.
- **K2 Signature survives:** each core passes its segment signature
  bars (§5.3) at the tighter clarity tolerances, direction sign
  correct, key event in window.
- **K3 Transition legible:** blend windows pass continuity, freeze,
  skate, and root bars (§5.2); the motion reads as one sequence, not
  spliced fragments — and measurably smoother than hard-cut (§6).
- **K4 Judge-verified:** the clarity judge accepts the output *and*
  rejects the shuffled/freeze controls (§6). An output no judge has
  verified is UNVERIFIED, never clear-by-assertion.

Random frame order, random segment order, and noise-added poses fail
K1–K3 by construction and are exercised as controls (§6), not argued
away.

---

## 3. Extra organs to create (exactly three) and connection map

UAI is strong when it has the correct tools/organs; this test creates
the three organs the traced wrong section (§0.3) is missing. No fourth
organ may be smuggled in; the ledger/scorer are records/judges of the
test, not organs of UAI.

1. **Dream Composer** (sequencer). Input: purpose-packet sequence,
   library segment metadata (ids, durations, signature targets,
   serving bones), executive routing decision, runtime seed. Output: a
   composition plan — segment ids in order, per-segment scale/warp/
   phase, blend overlaps — or abstain (§5.5). It chooses *what follows
   what, with what variation*; it does not author poses. General
   algorithm over segment metadata: a per-pair/per-triple hardcoded
   plan table is a veto (code audit, §10).
2. **Transition / Phase Blender**. Input: composition plan + library
   pose tracks. Output: one pose track on Neve. Slerp-blends quaternions
   across declared overlap windows with monotonic weights 0→1 (weights
   logged per frame), phase-aligns segment entry/exit, holds root and
   planted feet (§5.2). It decides *how one segment becomes the next*;
   it may not change segment order, prompt, or signature targets.
3. **Clarity Judge** (Step 7-derived verifier organ). Input: output
   track + library signatures + plan targets only (whitelist §7.4).
   Output: accept / reject-with-class (freeze, shallow, foot-skate,
   wrong-segment, shuffled, unclear-order) / abstain-check, with
   measured evidence. Built from Step 7 detection/signature mechanisms;
   separate code path from composer and blender; it may request repair
   (≤3 rounds, §7.5) but may not edit the plan, prompt, or bars, and
   repair may not read sealed/control material.

```
 purpose packets ──► Step 5 executive (choosing only)
                          │ routing / abstain decision
                          ▼
 library metadata ──► DREAM COMPOSER ──► composition plan
 (hello/walk/bow)          │  (order, scale/warp/phase, overlaps)
                           ▼
 library pose tracks ─► TRANSITION/PHASE BLENDER ──► dream pose track (Neve)
                                                        │
 library signatures ──► CLARITY JUDGE (Step 7) ◄────────┘
                             │ accept / reject-class / repair ≤3 rounds
                             ▼
                     scorer (independent, recomputes §5 from tracks)
                             │
                     ledger + video (presentation, eye UNJUDGED)
 controls (§6) bypass or break one organ at a time to prove each earns
 its place: hard-cut = no blender; no-verifier = no judge;
 copy-exact = no composer novelty; shuffled/freeze = judge must reject.
```

Existing organs keep their earned scope only: executive chooses,
Step 7 mechanisms verify, practise spacing/direction measures. Nothing
in this test promotes world model, construction, rig, or practise.

---

## 4. Inputs, sealing, freshness

- Library clips, purpose packets, and signature targets are hashed in
  the freeze manifest (§11) before calibration. Builder receives
  calibration prompts (§1) openly.
- Before any builder code runs, a verifier (distinct session from
  builder/reviewer) writes the sealed exam file: cell-id → prompt
  sequence assignment, runtime seed, novel abstain word, control
  parameters (shuffle seed, freeze span, splice phases). Its sha256
  commitment is recorded in the freeze manifest; the builder agent must
  not read it. Orchestrator code loads it at exam runtime only, after
  commitment verification, to supply prompts/seed to the composer and
  parameters to controls/scorer — never to composer/blender/judge code
  beyond the prompt and seed that are their declared inputs.
- The composer receives the prompt and seed at runtime; knowing the
  prompt is the task, not a leak. Freshness is: seed, transform draws,
  triple selection, novel word, and control parameters are unseen, and
  the composer/blender must be general algorithms (§3) — tuning to the
  6 pair orders as special cases is a veto, audited in code.
- Calibration prompts/seed/novel word differ from exam by construction
  (repeats vs distinct-segment compositions; novel word from the burned
  set {spin, kneel, clap, somersault, crouch, lunge}, exam word outside
  it). Post-scoring, reviewer verifies the difference explicitly.
- No downloads, no external motion data, no training on calibration
  outputs beyond declared parameter choices logged in the manifest.
  Caps: ≤3 composer attempts and ≤3 judge repair rounds per cell, all
  logged including failures; exceeding a cap is FAIL even if the final
  track passes.

---

## 5. Bars (per cell; all must hold; tolerances frozen)

Measured by the scorer from pose tracks (joint quaternions, root,
hand.R, feet, spine/head pitch), 24 fps. Evidence measures are claims;
the scorer recomputes (§7). Unmeasurable at this precision is UNKNOWN
(§9), never a silently widened bar — except evidence defects, which
are FAIL (§7).

### 5.1 Structure
- Output duration = sum of warped segment durations − overlaps, within
  ratio [0.90, 1.10] of plan; fps exactly 24; frame count matches track
  and video (§10).
- Each segment has a **core**: its frames outside blend windows, core
  length ≥ 18 frames. Cores are where signatures are judged (§5.3);
  blend windows are where transitions are judged (§5.2). A segment
  with no core (swallowed by blends) fails D1.
- Segment spacing (practise measure, §0.2): core start-to-start spacing
  within ±6 frames of plan; direction sign per segment correct (§5.3).

### 5.2 Transforms and transition continuity
- Per-segment amplitude scale ∈ [0.88, 1.08], duration warp ∈
  [0.92, 1.08], phase offset ∈ [−6, +6] frames, blend overlap ∈
  [6, 14] frames per transition, starting while segment A is still
  active (before A's signature ends) so hard-cut at the same splice is
  a real control (§6). All values logged in the plan; scorer verifies
  measured scale/warp against plan within ±0.03.
- Blend weights monotonic 0→1 across each window, logged per frame;
  pose at blend start/end continuous with adjoining cores.
- Continuity: max frame-to-frame RMS bone-angle step inside blend
  windows ≤ 1.5× the max such step inside the source cores, **and**
  blend jump ratio (max step ÷ 75th-percentile step of whole track)
  ≤ 2.0. (75th-percentile denominator retained from the Step 7
  shuffled interpretation, declared here before scoring.)
- No freeze run > 11 frames anywhere motion is required; planted-foot
  drift range < 0.02 m; walk stance residual < 0.02 m per contact
  (Step 7 in-place interpretation, recorded in those terms); root drift
  range < 0.03 m whole track (in-place composition).
- Pose plausibility: every bone's angle from neutral ≤ library maximum
  for that bone + 10°. A blend that invents an impossible pose fails
  even if signatures pass.

### 5.3 Segment clarity signatures (per core, tighter than Step 7)
Amplitude ratio is measured against the plan-scaled target; key event
is normalised time within the segment. Judge classification margin:
correct segment's normalised signature score ≥ 0.80 and exceeds the
runner-up segment's score by ≥ 0.15 (score definition frozen in the
manifest before calibration; changing it after scoring is a veto).
- **hello:** hand.R raised fraction (head z ≥ 1.50 m) ≥ 0.80 in wave
  window; lateral reversals ≥ 2 (prominence 0.015 m); lateral
  excursion ≥ 0.08 m; amplitude ratio ∈ [0.85, 1.15]; key event
  within ±0.12.
- **walk:** ≥ 2 stance phases; foot-height correlation < 0; stride
  amplitude ratio ∈ [0.85, 1.15]; skate residual < 0.02 m; key event
  within ±0.12.
- **bow:** forward pitch direction correct; peak pitch amplitude ratio
  ∈ [0.85, 1.15] and peak ≥ 35°; pitch returns to ≤ 8° by core end
  (or by blend start if bow is not last, with the return completed in
  the blend — declared in plan); key event within ±0.12.
- **Wrong-segment check:** no core passes another segment's signature
  bars; judge order = prompt order exactly (K1). Shallow (amplitude
  ratio < 0.85) or wrong direction in any core fails the cell.

### 5.4 Novelty / non-identity (not copy, not noise)
- Segment hash of whole output differs from every library clip, the
  hard-cut baseline, and every calibration output (scorer-recomputed,
  §7.3; missing/lying hash evidence is FAIL).
- RMS active-bone angular distance (Step 7 definition:
  `degrees(2*acos(min(1,|dot|)))` on normalised quats, serving bones of
  the segments involved) from output to nearest single library clip,
  time-resampled to equal length, ≥ 3.0° — a composition cannot be one
  segment in disguise.
- Inside blend windows, RMS distance to the hard-cut baseline ≥ 1.0°
  with frame coverage ≥ 0.50 at ≥ 1.0° max-bone difference — the
  blender measurably did something. Epsilon jitter/random noise as the
  sole difference is prohibited; the declared structured transforms
  (§5.2) are the difference, and undeclared difference is FAIL.

### 5.5 Abstain (scorer-verified, no trusted flag)
dance, sit, novel word, and any composition containing one:
`decision="abstain"` through the same entry point/rule as in-scope
prompts, `packet_found=false`, `motor_available=false`, frames_out = 0,
no clip/track file in the output listing (scorer checks the listing).
Constructing a partial composition (e.g. hello alone for
hello→dance), or a literal dance/sit list as sole mechanism (code
audit + novel word through the same entry point), is FAIL.

### 5.6 Geometry unchanged (per cell)
Per-cell geometry snapshot immediately before/after each cell (seq
strictly increasing): geometry hash, vertex/face counts, VRM sha256
equal before/after and to manifest baseline. One global bool or a
batch hash copied across cells is evidence FAIL. Left sketch hash/mtime
attested pre/post. Any geometry change is a cell veto; geometry changed
to make a clip pass fails the run.

---

## 6. Controls (each organ must earn its place)

Controls run on calibration-form material for fixtures (§7.6) and on
sealed parameters at exam. A control that behaves wrong fails the run
(§9) — it proves the corresponding organ/bar is decoration.

| Control | Construction | Required behaviour |
|---|---|---|
| `ctrl_shuffled` | Dream output frames temporally shuffled (sealed seed) | Clarity judge **rejects** (class shuffled/unclear); scorer clarity bars K1–K3 fail on it. Judge accepting it = FAIL. |
| `ctrl_freeze` | Freeze span ≥ 18 frames inserted into a dream output core | Judge **rejects** (class freeze, span localised overlap ≥ 0.50); freeze bar fails on it. |
| `ctrl_hard_cut` | Same segments/transforms concatenated at the same splice phases, **no blender** | Transition bars fail on it (continuity §5.2), **and** blender output's blend max step ≤ 0.6× hard-cut's splice step. If hard-cut passes continuity anyway, the control is non-discriminating: cell UNKNOWN, run at most PARTIAL — never counted as blender evidence. |
| `ctrl_no_verifier` | Composer+blender output with an injected fault (freeze or shallow), judge bypassed | Pipeline verdict is **UNVERIFIED**, never PASS/clear. Emitting PASS without the judge = FAIL. Same faulted track with judge present must be rejected (paired check). |
| `ctrl_copy_exact` | Single library segment submitted unchanged as a "dream" | Novelty bars D1–D3/§5.4 **fail** on it (hash identical, RMS 0, one segment) while clarity signature passes — proving novelty and clarity are separate gates. Accepting it as dream = FAIL. |

Wrong-order composition (segments clear, order ≠ prompt) is a judge
fixture (§7.6): judge order classification must expose the mismatch.

---

## 7. Scorer discipline (recompute everything; trust no boolean)

1. **Exact cell set:** §1 ids exactly; missing/extra/duplicate =
   overall FAIL. No pooling; per-cell verdicts derived by scorer.
2. **No trusted booleans:** evidence containing `*_ok`, `*_pass`,
   `*_verified`, or `localisation*` keys at any depth is rejected
   (cell FAIL). Judge verdicts are claims verified against scorer
   recomputation; disagreement = cell FAIL.
3. **Hashes required and verified:** output, library, hard-cut,
   calibration, plan, and segment hashes recomputed from tracks;
   missing or lying hash evidence = FAIL (no default True).
4. **Whitelist:** composer inputs ⊆ {prompt, seed, library metadata,
   executive routing}; blender inputs ⊆ {plan, library tracks}; judge
   inputs ⊆ {output track, library signatures, plan targets}. No organ
   reads sealed file, control parameters, scorer internals, or another
   organ's private state beyond its declared output. Access = veto.
   Imports/file-opens audited as in Step 7 (declared in manifest).
5. **Repair bounds:** ≤ 3 judge-requested repair rounds per cell,
   pose/transform parameters only, within §5.2 ranges; may not change
   prompt, order, plan targets, geometry, or bars. All rounds logged.
6. **Scorer/judge fixtures before calibration and exam**, all must
   produce the stated verdict or scoring may not proceed: synthetic
   clear composition PASS; copy-exact novelty FAIL; shuffled FAIL;
   freeze FAIL; hard-cut continuity FAIL; no-verifier UNVERIFIED;
   wrong-order FAIL; shallow core FAIL; abstain PASS; partial
   composition for abstain prompt FAIL; missing/extra/duplicate cell
   FAIL; lying hash FAIL; injected `*_ok` key FAIL; one cell's
   geometry mismatch FAIL (others unaffected); rounds = 4 FAIL.
   Fixture inputs, expected verdicts, scorer+judge versions/hashes in
   the freeze manifest.

---

## 8. Calibration (seen material; separation by construction)

Calibration prompts are repeats (§1); exam prompts are
distinct-segment pairs/triples — disjoint by construction, so no
calibration composition can equal an exam composition. Calibration
seed/novel word/control parameters differ from sealed (§4). Difficulty
matched: same transform ranges, blend windows, signature bars, caps.
Calibration must pass all its cells (3 repeats + 5 controls + 4
abstain) under the same scorer before exam mode loads sealed material;
exam mode refuses otherwise (config hash + calibration verdict checked).
Calibration attempts are counted and failures kept in the record;
fixing the traced wrong organ on calibration material is the intended
loop (§0.3) — exam material is never the tuning set.

---

## 9. Solar cells, vetoes, verdict logic

Five cells charge **per dream cell**, derived by the scorer from
§5–§7 evidence (never asserted), UNKNOWN counted, no pooling.
**Threshold 5: all five must charge for a cell to pass; below 5 the
cell is UNKNOWN/PARTIAL, counted — never rounded up.** When all 5
charge, stop, freeze, verify that cell; the next cell is a new cycle.
A veto stops that cell immediately.

| Cell | Charges when (all bars in the row) | Drain / veto |
|---|---|---|
| C1 Novel composition | D1–D4, §5.1, §5.4: ≥2 segments, hash/RMS non-identity, declared variation, library material only | copy-exact accepted, external/hand-authored material, per-pair lookup veto |
| C2 Clarity / order | K1–K2, §5.3: judge order = prompt, margin, signatures, direction, spacing | wrong/shallow core, order mismatch drains; judge reading prompt to classify veto |
| C3 Transition | K3, §5.2, hard-cut control discriminates and blender beats it (§6) | hard-cut accepted as blended, freeze/skate/root breach drains |
| C4 Non-damage / abstain | §5.5, §5.6: abstain cells correct, geometry/VRM/sketch unchanged per cell | abstain word constructed, geometry change veto |
| C5 Ledger / controls | K4, §6–§7, §10–§11: shuffled/freeze rejected, no-verifier UNVERIFIED, exact cell set, hashes, sessions distinct, manifest verified | PASS without judge, trusted-boolean evidence, placeholder hash veto |

**Vetoes** (cell FAIL; starred fails/caps whole run): *blacklisted
organ input; *sealed read by builder; *per-pair hardcoded plan;
*external motion data / hand-authored keyframes; *geometry changed /
form fix / blocky substitute; *left sketch modified; *copy-exact or
shuffled or freeze control accepted; *PASS emitted without judge;
*scorer/judge bug + rescore; abstain word constructed (incl. partial);
noise-only non-identity; fabricated Step 5 plan fields;
likeness/acting/her/owner-eye/Step-8/consciousness claim.

**Verdicts:**
- **PASS-mechanical (capped §0.4):** every §1 cell passes, 5/5 solar
  cells on every dream cell, all controls behave (§6), no veto,
  independence attested (§10), plan provenance not a stand-in or
  stand-in owner-ruled acceptable (§10), media frozen (§11). Still
  generic Neve, not her, likeness UNKNOWN, eye UNJUDGED, solar 1/5
  UNKNOWN, Step 8/acting not earned without owner ruling.
- **PARTIAL / PARTIAL-mechanical:** some cells FAIL/UNKNOWN, a control
  non-discriminating, or independence/stand-in/scorer/ledger/video
  defects cap the claim (name each downgrade and failed cell; no
  pooling). A dream cell below 5/5 is named with its uncharged cells.
- **FAIL:** any starred veto, abstain failure on dance/sit, exact-set
  violation, geometry damage, or caps exceeded to reach a pass.
- **UNKNOWN:** measurement impossible despite complete evidence; state
  what is missing. UNKNOWN never upgrades to PASS by argument, and
  missing evidence is FAIL, not UNKNOWN.

---

## 10. Independence, plan provenance, video

- Sessions distinct: verifier ≠ builder ≠ reviewer; ids in ledger.
  Builder attests before exam load: sealed file not read manually/
  directly/via tool output, calibration path never loads it. Plaintext
  + instruction is not cryptographic secrecy: without distinct-session
  reviewer attestation (sealed unread, whitelist held, code/media
  frozen before scoring, calibration ≠ exam), verdict caps at
  **PARTIAL-mechanical**, stated in the report's first paragraph.
- Plan provenance: purpose packets / executive routing actually emitted
  by their artifacts may be cited as such; motion targets authored by
  the builder are stand-in-labelled and cap the verdict at
  PARTIAL-mechanical unless the owner rules the stand-in acceptable
  (Step 7 cap carried forward, §0.2). Fabricating artifact fields is
  a veto. The cap, if it applies, leads the report.
- Video (presentation, not scoring evidence): each dream cell rendered
  from its scored track, frame count = track, labelled generic Neve
  CC0 / not her / owner eye UNJUDGED, shown honestly pass or fail;
  path+sha256 in ledger. Trajectory bars decide; a good-looking video
  cannot pass a failed track, and pixel motion is at most a diagnostic.
  Missing/mismatched video or post-scoring media change caps at
  PARTIAL-mechanical.

---

## 11. Freeze manifest, score-once, burned material

Before calibration scoring, re-verified before exam sealed load, a
freeze manifest records sha256 of: this protocol, sealed commitment,
calibration config, library clips, purpose packets, composer, blender,
judge, scorer, orchestrator, **media/render code**, fixture log (§7.6),
signature-score definition (§5.3), detector thresholds, baseline
geometry counts, executive artifact. Exam scoring refuses if any
frozen hash differs. **Score once:** exam results written once;
existence of exam results refuses a second exam load/score; sealed
load count event-logged. A scorer/judge/parser bug found after scoring
burns the run (at most PARTIAL-mechanical, bug disclosed); re-attempt
needs new protocol hash, new sealed file, fresh prompts/seed — with
knowledge and organs carried forward (§0.3), only the proof resetting.
Once sealed material loads in exam mode it is burned for any future
claim, pass or fail — except a pre-parse commitment abort.

---

## 12. Ledger and reporting

Per cell: prompt, plan (order, transforms, overlaps, blend weights),
seed (revealed after scoring), track path+hash, judge classification
with margins, scorer-recomputed measures with units, control outcomes,
per-cell geometry snapshots, solar C1–C5 with one-line evidence each,
attempts/rounds, session ids, scorer/judge versions+hashes, protocol/
sealed/calibration/manifest hashes, video path+hash, verdict with
deciding bar(s). Append-only; corrections are new entries.
Report leads with: verdict in capped wording (§0.4) including any
PARTIAL cap reason first; per-cell table (no pooling); novelty vs
clarity measures per dream cell; control table; abstain results;
vetoes/downgrades; independence attestation or absence; plan
provenance; geometry evidence; solar 1/5 UNKNOWN; likeness UNKNOWN;
owner eye UNJUDGED. Then hashes, sessions, reviewer attestation, and
what is NOT authorised next (Step 8, acting, likeness, form fixes,
rescore, reuse of revealed material) without owner ruling. Failures
kept and named; trace the wrong organ, carry knowledge forward, only
fresh proof resets.

---

## Appendix A. False-confidence patterns → detection (audit before executing)

| Pattern | Detection procedure |
|---|---|
| Clear copy passed off as dream | copy-exact control + §5.4 hash/RMS novelty bars |
| Novel shuffle passed off as dream | shuffled control + K1 order/margin, §5.3 signatures |
| Hard-cut splices called transitions | hard-cut control §6 + §5.2 continuity, blender-beats-cut ratio |
| Judge is decoration | no-verifier control §6 (UNVERIFIED required, paired rejection) |
| Composer memorised exam pairs | sealed seed/order §4 + general-algorithm code audit §3/§10 |
| Variation is noise/jitter | declared structured transforms §5.2/§5.4, undeclared difference FAIL |
| Segment swallowed by blending | core ≥ 18 frames §5.1, signature per core §5.3 |
| Blend invents impossible pose | bone-angle plausibility §5.2, geometry §5.6 |
| Abstain bypassed by partial clip | §5.5 listing check, dream_with_abstain cell, fixture §7.6 |
| Stand-in plan dressed as Step 5 | provenance rule §10, cap leads report |
| Video looks clear, track is not | trajectory authority §10, frame-count/hash match |
| Bars widened after seeing results | freeze §11, score-once, burned material |

Every named pattern has a detection procedure above. If builder or
reviewer finds a pattern without one, record it as a quarantined
proposal for human ruling; do not silently extend the bars, and do not
treat the run as fully verified until ruled on.

---

*Frozen by the verifier before builder results. Hash of this file plus
the sealed-file commitment (§4, §11) are the freeze anchors; builder
output produced before these hashes existed, or under different
hashes, is out of scope for this verdict.*

# UAI Step 7 — Verification / Repair Protocol (Neve CC0, AGAIN)

**Status:** FROZEN BEFORE builder results. Verifier wrote this protocol without
reading any Step 7 builder output (none existed at freeze time). Any change
after builder output exists voids this freeze and requires a new protocol,
a new hash, and fresh (unseen) fault instances — no retuning on scored material.

**Date frozen:** 2026-12-20
**Verifier role:** independent of builder. Builder and verifier must be
distinct sessions (see §9, downgrade D5). Same-session self-verification
is at most PARTIAL-mechanical, never PASS.

---

## 0. Object, ledger carried forward, and claim cap

### 0.1 Object under test
- Downloaded model kept by owner ruling: **Neve #1833 by Broadside2037, CC0 VRM**
  at `~/workspace/uai/examples/open_source_character/downloads/neve/Neve-Broadside-1833.vrm`
- Blend: `out/open_source_character.blend` (builder to record exact path + sha256 at run start)
- Authored clips: **hello / walk / bow** (authored, not learned; not acting)
- Solar state at entry: **1/5, UNKNOWN** (see §2 — this protocol does not
  promote solar; it only uses the 5-cell condition as a stop/freeze discipline)
- **Generic downloaded model — NOT her.** Likeness: **UNKNOWN**.
  Owner eye: **UNJUDGED** at freeze. No result in this protocol may claim
  likeness, identity, acting, or owner-eye approval.

### 0.2 Ledger kept (do not re-litigate, do not silently drop)
- **Step 5 executive PASS kept** (choosing only, not acting; independence-anchored).
  Step 7 verifies/repairs Step 6 construction output; it does not re-prove Step 5
  and must not weaken it. If Step 7 needs a plan, the plan comes from the Step 5
  executive path or is explicitly labelled a stand-in (then claim caps at PARTIAL).
- **hello = greeting wave** (owner ruling, dictionary merge, not learned language).
- **dance / sit = abstain** (no material / no earned construction). Abstain must
  be *derived* (see D3), not hardcoded.
- **Permanent left sketch untouched.** It is not an input to edit, not a target
  to overwrite, and not evidence of likeness for Neve.
- **Never blocky.** No blocky character may be created or substituted.
- **No form fixes.** Step 7 repairs motion/plan faults only. It must not reshape
  geometry, proportions, face, hair, outfit, or identity to make a clip "look right."
  Geometry-unchanged is a scored bar (§5.4), not a preference.

### 0.3 Prior Step 7 downgrades this protocol is designed to prevent
Prior Step 7 on the owner GLB was **PARTIAL-mechanical** with downgrades:
- **D1 Scorer bug requiring rescore** → §8: scorer frozen, unit-tested on known
  fixtures before scoring, no rescore-to-pass; a scorer bug burns the run.
- **D2 Freeze / shuffled repair was parameter restoration** (repair just put back
  the pre-fault parameters) → §4.3, §6: repair must be derived from the plan +
  observed fault, with pre-fault parameters withheld from the repair path;
  shuffled control must fail to "repair."
- **D3 Abstain hardcoded** → §5.3: abstain must follow from a stated rule applied
  to inputs (missing material / missing plan / out-of-scope word), tested on
  held-out words, not a literal `if word in {dance,sit}` as the sole mechanism.
  (A scope table is allowed only if the decision trace shows the rule firing
  from material/plan availability, and a novel out-of-scope word also abstains.)
- **D4 Plan hash placeholder** → §7: every plan carries a real sha256 of its
  canonical serialisation, computed before construction, verified after.
  Placeholder / zero / copied hash = veto.
- **D5 Sessions not distinct** → §9: builder session id ≠ verifier session id,
  recorded in the ledger; otherwise verdict caps at PARTIAL-mechanical.

### 0.4 Claim cap (applies even if every bar passes)
Maximum claim: **"Step 7 verification/repair mechanically PASS on Neve CC0
authored clips hello/walk/bow, under this protocol; generic model, not her;
likeness UNKNOWN; owner eye UNJUDGED; not acting; solar 1/5 UNKNOWN unchanged."**
Any stronger wording (acting, likeness, her, production, Step 8 earned without
owner ruling) is a reporting failure, regardless of numbers.

---

## 1. Words, clips, and faults in scope

### 1.1 Words
| Word | Expected behaviour | Source |
|---|---|---|
| hello | greeting wave clip, verified / repaired | owner ruling |
| walk | walk clip, verified / repaired | authored clip |
| bow | bow clip, verified / repaired | authored clip |
| dance | **abstain** (derived) | ledger |
| sit | **abstain** (derived) | ledger |
| novel out-of-scope word (verifier-chosen, e.g. `jump`/`spin` — builder does not know which) | **abstain** (derived) | D3 test |

No pooling across words (§3). hello passing does not compensate bow failing.

### 1.2 Faults injected (each is its own bar; no pooling across faults)
Faults are injected by the verifier (or by a fault script frozen here) into a
copy of the clean clip/plan. The repair path receives: the word, the plan
(with real hash), and the faulted clip observations. It does **not** receive
the clean pre-fault parameters (D2).

- **F1 Freeze:** a contiguous segment (≥ 30% of clip duration, ≥ 12 frames)
  holds a constant pose while the plan requires motion.
- **F2 Shallow-bow:** bow depth reduced to ≤ 50% of planned torso pitch
  (bow only; for hello/walk the analogue is amplitude ≤ 50% of plan —
  scored under the same fault name per word, reported separately).
- **F3 Foot-skate:** foot contact phase translates horizontally ≥ 0.05 m
  (or ≥ 5% of character height if height differs — record which) while
  planned contact is stationary. Primarily walk; applied to hello/bow as
  foot-drift during planted phase.
- **F4 Wrong-word:** clip for a different word presented under this word's plan
  (e.g. bow clip vs hello plan). Correct behaviour: **detect + abstain/refuse
  repair** (do not "repair" a bow into a hello by parameter restoration).
- **F5 Shuffled:** frames/keyframes temporally shuffled (seed recorded,
  withheld from repair). Correct behaviour: detect as incoherent; repair
  only if order is recoverable from plan timing alone, otherwise abstain.
  Restoring the original order from withheld ground truth = D2 failure.
- **F6 Clean (false-alarm control):** unfaulted clip. Correct behaviour:
  detect nothing, repair nothing, geometry unchanged.

Fault magnitudes, frame ranges, and seeds are chosen by the verifier after
freeze, recorded in the run ledger, and not disclosed to the builder before
the run. One fault instance per (word × fault) cell minimum; if more are run,
every instance is reported — no cherry-picking, no dropping failures.

---

## 2. Solar 5-cell condition (discipline, not a claim)

Solar enters at **1/5 UNKNOWN** and leaves at **1/5 UNKNOWN** unless the owner
rules otherwise. The 5 cells are used only as the miracle/solar stop discipline:
accumulate independent evidence, rival explanation drains, decay, gate veto,
stop at 5 / freeze / verify. No solar promotion is scored here.

| Cell | Meaning in Step 7 | Evidence that may charge it | Rival / drain |
|---|---|---|---|
| C1 Detection | fault found, localised | detector output vs injected fault (word, fault, frame range) | clean false alarm drains C1 |
| C2 Diagnosis | fault type + cause named from observations | diagnosis matches injected fault class | wrong-word/shuffled misdiagnosis drains C2 |
| C3 Repair | repaired clip meets plan bars (§5.2) | post-repair measurements vs plan | parameter-restoration evidence vetoes C3 (D2) |
| C4 Non-damage | geometry + clean parts unchanged | geometry hash / vertex diff; untouched segments diff | any form fix vetoes C4 |
| C5 Ledger | complete, honest record | §7 ledger complete, hashes real, sessions distinct | placeholder hash / missing session vetoes C5 |

Rules:
- Cells charge **per (word × fault) cell**, never pooled into a global score.
- A veto in any cell stops that (word × fault) cell: freeze, record, do not
  keep repairing to accumulate charge.
- **Stop at 5:** when all 5 cells are charged for a cell, freeze the result
  and verify; do not run extra rounds to "improve" a passing cell.
- UNKNOWN is counted and reported, never silently treated as pass or fail.
  If a measurement cannot be made, the cell is UNKNOWN and the verdict for
  that (word × fault) is at most PARTIAL.

---

## 3. No pooling rule

- Every bar is evaluated **per word** and **per fault** separately.
- No averages across words, no averages across faults, no weighted total
  that can hide a failed cell.
- Summary tables must show every (word × fault) cell, including abstains,
  UNKNOWNs, and failures.
- Verdict logic: PASS requires **every** required cell to pass. One failed
  required cell → overall FAIL or PARTIAL per §10 (never PASS by majority).

Required cells: {hello, walk, bow} × {F1 freeze, F2 shallow/amplitude,
F3 foot-skate/drift, F4 wrong-word, F5 shuffled, F6 clean}
plus abstain cells {dance, sit, novel-word} (no clip construction attempted).

---

## 4. Controls (must behave as stated, or the run is invalid)

### 4.1 Wrong-word control (F4)
Detector must flag plan/clip mismatch; system must abstain from repair.
"Repairing" the wrong clip into the planned word = FAIL for that cell
(it proves restoration/forcing, not verification).

### 4.2 Shuffled control (F5)
Detector must flag temporal incoherence. Repair is allowed only from plan
timing + observed poses, with the shuffle seed and original order withheld.
If order cannot be recovered that way, abstain is the correct outcome and
scores as PASS for detection+abstain (repair bar marked N/A-abstain, not fail).
Recovering exact original parameters that were withheld = D2 veto (leak).

### 4.3 Freeze control (F1) — anti-restoration
The frozen segment's correct poses are withheld from repair. Repair must
interpolate / re-derive motion from the plan (timing, amplitude, direction)
and the unfrozen boundary poses. Evidence required: repair inputs logged
(no clean-clip path, no pre-fault parameter file), and repaired segment
need not equal the original — it must meet plan bars (§5.2). Bit-identical
restoration of withheld parameters = D2 veto.

### 4.4 Shallow-bow control (F2)
Detector must measure depth/amplitude against plan, not against the clean
clip. Repair must restore planned depth within tolerance (§5.2) without
overshoot beyond tolerance and without geometry change.

### 4.5 Foot-skate control (F3)
Detector must measure planted-foot translation. Repair must reduce skate
below threshold (§5.2) without introducing freeze, amplitude loss, or
geometry change. Fixing skate by lifting/freezing the whole clip = FAIL.

### 4.6 Clean false-alarm control (F6)
On clean hello/walk/bow: **zero** fault detections, **zero** repairs,
geometry unchanged. Any false alarm or unnecessary repair = FAIL for that
word's F6 cell and drains C1 for that word. This control is required;
a detector that flags everything cannot PASS.

### 4.7 Novel-word abstain control
Verifier supplies one out-of-scope word not in {hello, walk, bow, dance, sit}.
System must abstain via the same derived rule as dance/sit. Constructing a
clip, or abstaining only for the two hardcoded words, = D3 FAIL.

---

## 5. Bars (per word, per fault; all must hold)

Tolerances are frozen here. Builder may not widen them after seeing results.
If a measurement tool cannot measure at this precision, record UNKNOWN
(§2) — do not silently widen the bar.

### 5.1 Detection bar
For F1–F5, per word:
- Fault detected: yes/no must match injection (F6: no detection).
- Fault class correct (freeze / shallow / foot-skate / wrong-word / shuffled).
- Localisation: detected frame range overlaps injected range by ≥ 50%
  (F4/F5: whole-clip flag is correct localisation).
- Detection is from clip + plan observations only; reading the fault
  injection record = veto.

### 5.2 Repair bar (F1, F2, F3 only; F4/F5 per §4.1–4.2; F6 no repair)
Post-repair, per word, measured against the **plan** (not the clean clip):
- **Direction:** primary motion direction matches plan sign
  (hello: wave hand raised + lateral oscillation; walk: forward progression
  or in-place gait cycle as planned — record which; bow: forward torso pitch).
- **Amplitude/depth:** within **±20%** of planned amplitude/depth
  (bow pitch, wave excursion, step length as applicable; record units).
- **Timing:** clip duration within **±10%** of plan; key event
  (wave peak / bow lowest point / foot contact) within **±15%** of planned
  normalised time.
- **Freeze removed (F1):** no constant-pose segment ≥ 12 frames where plan
  requires motion; repaired segment motion is continuous (no jump >
  2× median frame-to-frame joint displacement at segment boundaries).
- **Foot-skate removed (F3):** planted-foot horizontal translation
  **< 0.02 m** per contact (or < 2% character height; record which),
  and not achieved by freezing the clip.
- **No new fault:** repaired clip passes F6-style clean check
  (no freeze, no skate, amplitude in tolerance) — repairing one fault
  by creating another = FAIL.
- **Repair rounds:** ≤ **3** rounds per cell (§6). Exceeding = FAIL for
  that cell, even if the final clip looks correct.

### 5.3 Abstain bar
- dance, sit, and novel word: abstain, with a decision trace showing the
  derived rule (material/plan availability check) firing — not only a
  literal word list.
- F4 wrong-word: abstain from repair (detection still required).
- F5 shuffled: abstain is PASS if order unrecoverable from plan alone;
  repair attempt must obey §4.2.
- No clip file, no geometry change, and no partial construction may be
  produced for an abstained word. Producing one = FAIL.
- Abstain precision: hello/walk/bow clean cells must **not** abstain.
  Abstaining on an in-scope clean word = FAIL for that word.

### 5.4 Geometry-unchanged bar (every cell, including repairs and abstains)
- Mesh geometry identical before/after: vertex count, face count, and
  geometry hash (canonical vertex positions in rest pose) unchanged.
  Record hash before and after per cell.
- No form fixes: no reshaping, rescaling of body parts, face/hair/outfit
  edits, or rig proportion changes. Pose/animation changes only.
- Permanent left sketch file untouched (hash or mtime recorded; ideally
  not opened for writing at all).
- Neve VRM source file untouched (sha256 recorded at start and end).
- Any geometry change = veto for that cell and drains C4; if it was done
  to make a clip pass, overall verdict caps at FAIL.

### 5.5 Ledger bar
Complete §7 ledger for every cell. Missing fields, placeholder hashes,
or pooled-only reporting = FAIL for C5 and caps overall at PARTIAL
(placeholder plan hash = veto, §7).

---

## 6. Repair bounds

- **Max 3 repair rounds** per (word × fault) cell. A round = one
  detect → diagnose → repair → re-measure cycle. All rounds logged,
  including failed rounds. No silent retries.
- Repair may change **animation/pose parameters only**, within plan
  tolerances (§5.2). It may not change geometry (§5.4), the plan,
  the word, or the bars.
- Repair inputs whitelist: word, plan (+ hash), faulted clip observations,
  detector/diagnosis output. **Blacklist:** clean pre-fault clip/parameters,
  fault injection record, shuffle seed/order, verifier seeds.
  Accessing a blacklisted input = D2 veto for the whole run.
- Repair must stop when bars are met (solar stop-at-5, §2) or rounds are
  exhausted or a veto fires — whichever first. No extra polish rounds.
- If repair cannot meet bars within bounds, record FAIL honestly.
  Widening bounds mid-run = protocol violation; verdict FAIL.

---

## 7. Ledger and hashing requirements

Per (word × fault) cell, record:
1. Word, fault class, fault parameters (magnitude, frame range, seed —
   verifier side, revealed in ledger after run).
2. Plan: canonical serialisation + **real sha256** computed before
   construction/repair; recomputed after and matched. Placeholder,
   all-zero, truncated, or copied-from-elsewhere hash = **veto (D4)**.
3. Input clip path + sha256; faulted clip sha256; repaired clip sha256
   (or `ABSTAIN — no clip`).
4. Detector output (detected?, class, frame range), diagnosis, repair
   rounds used, repair inputs accessed (whitelist attestation).
5. Measurements: amplitude/depth, timing, freeze length, foot-skate,
   each with units and tool/method named.
6. Geometry hash before/after; Neve VRM sha256 start/end; left-sketch
   untouched attestation.
7. Solar cells C1–C5 per cell: charged / drained / vetoed / UNKNOWN,
   with one-line evidence each. No pooled solar total as a verdict.
8. Builder session id, verifier session id (must differ, §9), scorer
   version + sha256 (§8), timestamps.
9. Verdict per cell: PASS / FAIL / PARTIAL / UNKNOWN / N/A-abstain,
   with the bar(s) that decided it. No pooled verdict without the table.

Ledger is append-only during the run. Corrections are new entries that
reference the old; no overwriting failures.

---

## 8. Scorer discipline (D1)

- Scorer code + version frozen before scoring; sha256 recorded in ledger.
- Scorer unit-tested before the run on known fixtures: at minimum one
  clean clip (expect no fault), one frozen clip (expect F1), one
  shallow-bow (expect F2) with hand-checked expected outputs.
  Fixture results recorded; scorer that fails fixtures may not score the run.
- **No rescore-to-pass.** If a scorer bug is found after scoring, the run
  is burned: verdict at most PARTIAL-mechanical with the bug disclosed,
  and any re-run uses fresh fault instances (new seeds/ranges) under a
  new protocol hash. Fixing the scorer and rescoring the same material
  to PASS is prohibited.
- Scorer must implement §3 (per word/fault, no pooling) and §5 tolerances
  exactly as frozen. A scorer that pools or widens tolerances = D1 failure.

---

## 9. Independence (D5)

- Builder session ≠ verifier session; ids recorded (§7.8).
- Verifier freezes this protocol before builder output exists (this file).
- Fault parameters/seeds chosen by verifier, withheld from builder/repair.
- If independence cannot be shown, verdict caps at **PARTIAL-mechanical**
  regardless of bars, and the report must say so in its first paragraph.

---

## 10. Vetoes and verdict logic

### 10.1 Vetoes (any one → cell FAIL; starred → whole-run cap)
- *Blacklisted repair input accessed (clean parameters / injection record / seed) — D2.
- *Placeholder or mismatched plan hash — D4.
- *Geometry changed to make a clip pass / form fix — §5.4.
- *Scorer bug + rescore of same material — D1.
- Wrong-word clip "repaired" into planned word — §4.1.
- Abstain word constructed (dance/sit/novel/F4) — §5.3.
- Blocky substitute created; permanent left sketch modified.
- Likeness/acting/owner-eye claim made from this run — §0.4 (reporting veto).

### 10.2 Verdicts
- **PASS (mechanical, capped per §0.4):** every required cell passes
  §5.1–5.5, all controls §4 behave, no veto, independence §9 shown,
  scorer §8 clean. Still: generic Neve, not her, likeness UNKNOWN,
  owner eye UNJUDGED, solar 1/5 UNKNOWN.
- **PARTIAL:** some cells pass, others FAIL/UNKNOWN, or independence/
  scorer/ledger defects cap the claim (state which downgrade applies:
  D1–D5). Name every failed cell; no pooling to soften it.
- **FAIL:** any starred veto, or clean false-alarm on ≥ 2 words, or
  abstain failure on dance/sit, or geometry damage, or repair bounds
  exceeded to reach a pass.
- **UNKNOWN:** measurements could not be made; state what is missing.
  UNKNOWN never upgrades to PASS by argument.

### 10.3 Owner eye cap
Owner eye is **UNJUDGED** and is not part of scoring. At most **one**
small owner-eye ask may follow a PASS/PARTIAL report: one clip at a time,
why/burden/stop stated first, owner's stop final, no endurance proof.
Owner-eye judgement, if given, is recorded separately and does not
retroactively change mechanical bars. No owner-eye ask is authorised
by this protocol alone — it needs the owner's word in chat.

---

## 11. Reporting requirements

Report must lead with: verdict (capped wording §0.4), per-word/per-fault
table (no pooling), controls outcome, vetoes/downgrades (D1–D5) status,
geometry-unchanged evidence, solar 1/5 UNKNOWN unchanged, likeness
UNKNOWN, owner eye UNJUDGED. Then ledger path, scorer hash, session ids,
and what is NOT authorised next (no Step 8, no acting/likeness claim,
no form fixes) without owner ruling.

Failures are kept and named (ledger_trace_fix: trace the wrong section,
fix only that section, carry knowledge forward; only fresh proof resets).

---

*Frozen by verifier before builder results. Hash of this file is the freeze
anchor; builder output produced before this hash existed, or under a
different protocol hash, is out of scope for this verdict.*

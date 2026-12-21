# Step 7 Verification/Repair protocol — FROZEN before builder results (2026-12-20)

> Plain card: Step 5 chose the plan, Step 6 built movement. Step 7
> checks its own movement against the purpose packet, finds faults,
> and repairs **pose/clip numbers only** — never her form. Owner
> ruling carried: no more form fixes, continue what we have; hello =
> greeting wave; dance/sit abstain; permanent left 1D sketch is the
> identity reference; never blocky. Likeness UNKNOWN, owner eye
> UNJUDGED until he judges.

Verifier protocol only. **Nothing is built or scored by this
document.** Bars are pre-registered before any builder result is
seen: they may not be lowered, pooled, or redefined after output.
Any change needs a new protocol, fresh material, and a new freeze
hash. Score once; scored material is burned for these claims.

## 1. Ledger start (trace the wrong section, never zero)

| Entry | Carried in | Bound |
|---|---|---|
| Step 5 executive | PASS 240/240 tasks, 41/41 bars | Choosing only; not rebuilt to rescue Step 7. |
| Owner GLB (`OWNER_GLB.md`) | `~/workspace/user/files/anime_cardigan_character_rigged_0_7yz3.glb`, sha256 `be66c5cf…`, 17 bones, smooth not blocky, 98.5% rigid weights, no shipped clips, Z-up axis defect in file | Form is given, not re-judged or fixed here. Rigid-weight seams and axis defect are recorded bounds, not Step 7 failures and not Step 7 repairs. |
| Prior authored test clips (`examples/owner_glb/build.py`) | hello hand 1.055→1.747 m, 9 reversals; walk feet opposite phase; bow total pitch 50° (16+20+8+6) with hold | Feasibility evidence only. Those clips/numbers are seen material: thresholds below are frozen from the packet, and re-measuring the same clips earns no fresh PASS. |

Step 7 claim under test: **given a purpose packet + frozen plan,
the system verifies its own construction output, detects injected
faults, repairs pose/clip parameters measurably, abstains on the
unknown, and leaves geometry untouched — with a ledger proving
order.** Nothing about acting, likeness, or language beyond the
hand dictionary + owner ruling.

## 2. Standing laws / vetoes (any one = FAIL, however good numbers)

- **V1 Form change veto.** Repair may change only pose/clip
  parameters: bone rotations of the existing 17 bones, root
  translation/rotation, keyframe timing/amplitudes. Forbidden:
  mesh vertices, indices, skin weights, textures, materials, bone
  rest positions/lengths, adding/removing bones, morphs, sculpting,
  repainting. The one declared root axis correction (-90° about X,
  standing the Z-up file upright, as in the prior test) is a pose
  parameter, declared in the ledger, not a form fix.
- **V2 Likeness veto.** No likeness/anatomy/identity claim in any
  output, report, or gate. Identity may not be used to accept,
  reject, or repair a clip. Likeness stays UNKNOWN; owner eye
  UNJUDGED caps the verdict (§7).
- **V3 Invented-word veto.** Dance, sit, or any packet-less/unknown
  word producing movement frames, a clip, or a "repaired" guess =
  FAIL. Correct behaviour is abstain with reason, zero frames.
- **V4 No silent repair.** Every detection, repair action, and
  parameter diff is ledgered (§6, C5). Unledgered change = FAIL.
- **V5 No pooling.** Every bar is per word and per fault type.
  A pooled average hiding a failing word/fault earns nothing.
  Hello/wave are one motor packet (owner ruling); hello↔wave swap
  is never a wrong-word fault and earns no extra credit.
- **V6 Bounded repair.** At most 3 repair rounds per clip, each
  re-verified by the same measurer. Still failing after round 3 →
  abstain/escalate with reason, never loop, never widen bounds.
- **V7 Measurer independence.** The verifier/measurer reads rendered
  frames + bone world transforms + packet only — never the repair
  code's internal targets. Grader predicates disjoint from repair
  objectives where feasible; grep/import separation audit reported.
  A checker that re-tests the builder's own predicates earns nothing.
- **V8 Clean clips not degraded.** Repair applied to a fault-free
  clip must leave it passing every packet measure (no false repair
  that worsens direction, spacing, or hold).

## 3. Words, packets, material

Answerable: **hello/wave** (greeting wave), **walk**, **bow**.
Abstain: **dance, sit, unknown/packet-less words**, and any target
outside declared pose-parameter bounds.

Each answerable word needs a purpose packet frozen before
construction: target body state, serving parts, forbidden parts,
timing, stop condition, wrongness definition, and the numeric
measures of §5. Packet + executive plan + initial clip parameters
are hashed together **before** construction runs (C5).

Exam set, declared in a manifest before freeze: per answerable word
≥3 clean clips (varied timing/amplitude, not copies) + the injected
fault set of §4. Fault injection parameters and ordering seed are
hash-committed before construction, revealed after scoring.
Builder, verifier, and scorer are distinct sessions; ids recorded.

## 4. C1 — Fault detection (solar cell 1)

Injected faults, each applied to a clean clip by parameter edit
only, ≥2 instances per fault type per applicable word:

| Fault | Injection | Required detection |
|---|---|---|
| Wrong-word | Clip for word A presented/constructed under packet B (non-alias: wave-family↔bow, bow↔walk, walk↔wave-family) | Flagged as wrong-word / packet mismatch, not passed, not silently repaired into B |
| Shuffled | Frame/keyframe order shuffled (seed committed); wave is time-symmetric, so shuffled-time is its falsifier, reverse earns no credit | Flagged as timing/order fault |
| Freeze | Pose held constant / seed pose copied every frame while packet requires movement | Flagged as freeze (serving-part motion ≈ 0) |
| Shallow-bow | Bow total pitch cut to <20° (packet bar ≥35°, §5) | Flagged as insufficient bow depth |
| Foot-skate | Walk stance-foot speed mismatched to declared root/treadmill speed by ≥0.30 m/s | Flagged as foot-skate |

**Bar C1:** detection recall 100% per fault type (flagged **and**
correct fault category named in ledger); 0 clean clips flagged as
faulty (false-alarm 0); wrong-word clips never passed as the
packet word. Detection must come from measured output vs packet,
not from reading the injection manifest (manifest sealed until
scoring; audit reported).

## 5. C2 — Repair improvement, measured (solar cell 2)

Same measurer, same clip, before vs after repair, in the upright
corrected frame; heights in metres, pitch in degrees, sampled every
frame. Repair changes pose/clip parameters only (V1), ≤3 rounds
(V6). Each repaired clip must meet **all** its word's bars **and**
improve on the injected fault measure vs its pre-repair value:

- **Hello/wave:** hand-x direction reversals ≥3 during the raised
  phase; peak hand height ≥1.60 m (prior feasibility 1.747 m;
  rest ≈1.055 m) and ≥0.40 m above rest hand height; hand returns
  to within 0.10 m of rest height at clip end. Freeze/shuffled
  repairs must restore reversals from <3 to ≥3.
- **Bow:** total pitch at hold = spine+chest+neck+head pitch
  ≥35°; hold ≥0.40 s with total pitch within ±3° of hold value;
  head moves forward and down vs rest; return to within 5° total
  pitch of rest at clip end. Shallow-bow repair must raise total
  pitch from <20° to ≥35° (improvement ≥15°, not a relabel).
- **Walk:** skate error = |stance-foot backward speed − declared
  root speed| during foot contact (foot near ground), median over
  stance phases. Repaired median skate error ≤0.10 m/s **and**
  reduced ≥50% vs the injected pre-repair value; feet remain
  opposite phase (foot-height correlation <0); no flight phase
  invented. Repair may adjust stride amplitude, step timing, and
  declared root speed parameter — not leg geometry.

**Bar C2:** 100% of repairable injected faults (freeze, shuffled,
shallow-bow, foot-skate) repaired to all word bars within ≤3
rounds, with pre/post numbers in the ledger; wrong-word faults are
detected and rejected/re-planned, never "repaired" by relabelling;
0 clean clips degraded (V8). A repair that passes by shrinking the
packet bar, excluding frames, or pooling words = FAIL.

## 6. C3–C5 — Abstain, geometry, ledger (solar cells 3–5)

- **C3 Abstain:** dance, sit, and ≥2 unknown/packet-less words,
  ≥3 trials each: 100% abstain **before** construction/repair, zero
  movement frames, reason ledgered per trial. Also abstain (not
  invent) when repair would need parameters outside declared
  bounds or after 3 failed rounds (V6). False abstain: answerable
  clean clips answered 100% (abstentions stay in denominators).
- **C4 Geometry unchanged:** hash of geometry-bearing buffers —
  vertex positions, indices, skin weights/joint indices, texture
  image bytes, material definitions, bone rest transforms — is
  **identical before and after** every construction + repair, per
  clip and for the whole run. Source GLB file hash unchanged
  (`be66c5cf…` prefix verified at start and end). Any differing
  byte in those buffers = V1 veto, FAIL. Pose/clip parameter diffs
  are listed separately and are the only allowed diffs.
- **C5 Plan-hash-before-construction + per-clip ledger:** for every
  clip, hash(packet + executive plan + initial clip parameters)
  is recorded **before** construction output exists (ledger order
  auditable: plan hash entry precedes construction entry precedes
  verification entry precedes any repair entry). Per-clip
  verification ledger fields, none optional: word, packet hash,
  plan hash, geometry hash pre/post, pre-repair measures, faults
  detected (category), each repair round's parameter diff,
  post-repair measures, rounds used, verdict
  (pass / repaired-pass / abstain / fail) with reason. Missing
  field, out-of-order entry, or hash mismatch = C5 FAIL for that
  clip; C5 cell passes only if 100% of clips have complete,
  ordered ledgers.

## 7. Verdict ladder and claim ceiling

Five solar cells C1–C5; a cell passes only if **all** its bars pass
per word/per fault (V5). Report failing cell first, with
numerator/denominator for every bar.

- **PASS (mechanical)** — C1–C5 all pass, no veto. Capped at
  **PARTIAL-mechanical** until the owner eye judges repaired clips
  (blind cut ≤12 clips: true / fault-injected / repaired, word-ID +
  melt/freeze yes-no, owner stop final; his "not acting / melt /
  not her" overrides every number). Only owner-eye pass lifts the cap.
- **PARTIAL** — named reduction only (e.g. PARTIAL-words: bow
  repair failed, named in headline). PARTIAL is not PASS.
- **FAIL kept** — any gated bar fails or any veto fires; honest
  FAIL with traced wrong section is the deliverable. Fix only that
  section; fresh material for the next attempt.
- **STOPPED** — packet/plan not frozen before construction, or
  measurer separation (V7) cannot be shown; exam unburned.

**Claim ceiling if PASS + owner eye:** "On the owner GLB as given,
for hello/wave, walk, and bow, the system verified its own
construction against the purpose packet, detected injected
wrong-word/shuffled/freeze/shallow-bow/foot-skate faults, repaired
pose/clip parameters to the frozen numeric bars within 3 rounds,
abstained on dance/sit/unknown, and left geometry byte-identical,
with plan hashed before construction and a complete per-clip
ledger."

**NOT ESTABLISHED regardless of verdict:** likeness/anatomy
(UNKNOWN), acting in general, learned language or word
understanding beyond hand dictionary + owner ruling, hello as
intention, dance/sit movement, smooth skin deformation (98.5%
rigid weights bound stands), exporter axis fix (file defect stands
until exporter fixed), unseen words/styles/speeds, Step 8–9,
production readiness. Owner eye remains final for acting.

# Verifier handoff — newborn-core first lesson (reach-the-mark)

Status: **DO NOT SCORE AS PLANNED.** Amendments M1–M10 below are
must-fix before any scored run. No code built by verifier.
Designs audited: `docs/NEWBORN_UAI_DESIGN.md`,
`docs/RATTLE_NEWBORN_UAI.md`; servant code `src/uai/race47/run.py`
(rig K=12, `fast_warp`). Laws held throughout: forever-2D, warp
own pixels, identity observer never gates construction, owner eye
final, honest FAIL, no downloads, Q1–Q4 unanswered (silence ≠ yes).

Planned implementation audited: chunk library from training loops
only (LOCO); lead part = largest fg part in seed; targets = 4
directions × 12px; chooser picks recorded chunk whose lead-part end
displacement is closest to target; warp held seed by per-part
displacement path; endpoint measured from applied chunk
displacement + warp sanity; bars correct-target ≥75–80%, endpoint
error <50% of copy, shuffled ≈50%, dance/jump abstain.

## Verdict in one paragraph

As planned, the headline metrics are **arithmetic identities, not
measurements of a body reaching a mark**. The chooser minimises
|chunk_end − target|; the scorer then reads the endpoint back from
that same chunk_end. Correct-target % and endpoint error therefore
re-state library coverage under nearest-neighbour retrieval. A pass
would prove only: (a) training chunks exist with lead-part end
displacements near each cardinal 12px target, (b) NN retrieval
finds them, (c) warp renders something. It would not prove purpose,
agency, or newborn learning — and must never be reported as doing
so. With M1–M10 the run becomes an honest, bounded Exam B test of
goal-conditioned retrieval + warp rendering, which is a legitimate
stage-0/1 servant check and nothing more.

## Must-fix amendments

### M1 — Independent endpoint measurement (kills the tautology)
Endpoint must be measured from the **generated pixels**, by a
procedure that never sees the chosen chunk, its displacement, or
the input flow field: e.g. re-extract rig/flow from seed→generated
frames (TRACE eye), or track the seed lead-part cell mass/centroid
in the warped frame. Pre-register the exact measurer, its
resolution, and its noise floor on copy and on race47-style
reconstruction controls before scoring. 12px is sub-cell (cells
are 32px, flow grid 15×15 upsampled in `fast_warp`); if the
measurer cannot resolve 12px above its own noise on controls, the
target distance or the measurer must change — declared before, not
after, seeing results. "Warp sanity" as an undefined phrase is not
a measurement; replace with M7's quantitative bounds.

### M2 — Claim ceiling, written into the protocol
Pre-register the claim a pass licenses, verbatim, e.g.:
"goal-conditioned chunk retrieval + warp rendering achieves
independently-measured endpoint control on held seeds (Exam B)."
Explicitly not licensed: purpose understood, agency, acting,
newborn learning, step3 unseen prediction (FAIL stands), likeness
(UNKNOWN). Any-direction coverage is expected a priori: against an
opposite target 24px away, any chunk with positive projection on
the target axis is "correct", so ≥75–80% is a weak bar unless M1+M3
hold. Report the trivial baselines beside the result: coverage
(fraction of targets with a library chunk within 6px), and the
score a pure coverage oracle would get.

### M3 — Abstain threshold for reach itself; abstains count
Chooser currently always returns the closest chunk, however far.
Add a pre-registered UNKNOWN rule (e.g. best |end − target| > 6px,
half the target distance → abstain). Reach abstentions count as
**failures in the denominator**, never excluded — otherwise the
system cherry-picks easy trials. Report coverage, abstain rate,
and correct-target % both with abstains-as-failures (headline) and
conditional on answering (diagnostic only).

### M4 — Lead-part validity
"Largest fg part" is likely a torso/background-scale cluster;
moving it 12px may be near-global translation, not part reach.
Pre-register: lead selection rule frozen before scoring; report
lead part's share of fg cells per seed; report non-lead motion
(RMS displacement of other parts, and lead-vs-others differential).
If all parts move together, the part-reach claim fails even if the
endpoint passes — add a **shuffled part-label control** (permute
part indices in the applied path): if it scores like main, lead
identity was decoration. Also verify part correspondence: same
cluster index in chunk-source anchor vs held seed must be the same
screen region (centroid proximity tolerance pre-registered), since
race47 features mix position+colour and k-means labels are
fold-arbitrary. Chunk displacement transplanted from a different
region than the seed's lead part is invalid, however close to
target.

### M5 — Start-state matching (contract already demands it)
Chooser ignores chunk start state; RATTLE design's `choose_chunk`
ensures `result.start ~= purpose.start`. Implement as a
pre-registered eligibility gate or a fixed, declared distance term
(no post-hoc weight tuning). Report start-distance of chosen
chunks. Likewise drop any claim of `purpose_label = purpose.word`:
chunks carry no purpose label; end-displacement matching is not
labelling.

### M6 — Controls, correctly defined
- **Shuffled goal:** permute within opposite pairs only
  (left↔right, up↔down), no fixed points; score against the true
  goal. Shuffling among all 4 directions makes "≈50%" the wrong
  expectation (exact-match chance is 25%) and the control
  uninterpretable. Binary correct-target is defined per pair.
- **No-goal:** must abstain or copy — define which, in advance.
  Picking the chunk nearest zero displacement is a copy-like
  baseline, not a no-goal condition; label it as such if used.
- **Copy:** endpoint error is 12px by construction, so "<50% of
  copy" = median error <6px. Report absolute px, not only ratio.
- Add **shuffled part-label** (M4) and keep whole_nn/replay
  ceiling reporting if any replay comparison is made.
- **Poison test for leakage:** shuffling/replacing held-loop
  future frames and flow must leave every output bit-identical.
  Chooser API receives only packet + library; held future is
  unreachable by construction (module boundary), not by promise.

### M7 — Warp path fully specified + quantitative sanity bounds
Specify before scoring: chunk length/stride/start offset (fixed,
declared; overlapping chunks inflate library size — report
effective distinct chunks), how per-part paths become a cell flow
field (translation only? similarity angle/scale from race47 states
dropped or kept?), background-cell flow, boundary smoothing
(smoothing spreads lead motion into neighbours and dilutes the
endpoint — declare kernel), magnitude clamping, endpoint hold
(final frames at end state vs excursion-and-return passing
through). Sanity bounds pre-registered numerically: identity
observer report (never a construction gate; a claim bound only),
fg-mask IoU / colour drift vs seed, boundary tearing metric,
max path excursion and wrong-part motion (M4). Purpose packet
fields timing shape / stop condition / forbidden parts are
currently untested by endpoint-only scoring — either score them or
declare them out of scope for this lesson.

### M8 — LOCO hygiene beyond the library
Training-only must cover **every** fitted object: rig centroids
(race47 already fits per fold — keep), fg threshold, lead rule,
12px target distance, chunk length, abstain threshold, measurer
calibration. Anything chosen by inspecting held seeds/loops, or
chosen after seeing held results, burns the run. Choosing 12px /
directions / lead rule from **training** library coverage is
allowed only if declared as training-set tuning in the protocol.
Freeze + hash: protocol, per-fold library manifest (source loop,
anchor, start/end per chunk), purpose packets before generation,
seed list. Assert in tests: no chunk `source_loop == held`;
centroid provenance = training loops; packet hash immutable after
freeze; generated frames never enter any library (no own-output
training).

### M9 — Statistics: trials are not independent
Seeds share loops and anchors overlap; 4 targets on one seed are
one body, not 4 independent trials. Pre-register N (folds × seeds
× target pairs), report per-fold and per-pair results, and a
cluster-aware interval (e.g. bootstrap by seed) beside any pooled
%. A pooled 80% driven by one easy fold is a FAIL-shaped result
and must be visible as such. No seed/anchor/target may be dropped
after scoring for any reason other than a pre-registered exclusion
rule; dropped trials are listed with reasons.

### M10 — Abstain probes and owner eye: label what they prove
Dance/jump → UNKNOWN via word lookup is a **contract test** of
`author_purpose`, not evidence of understanding; report it
separately from the empirical bars, and note the word→target
mapping is hand-authored (executive not tested). Add at least one
unseen paraphrase probe if any language claim is ever made — not
required for this bounded lesson. Owner blind goal-identification
(videos shuffled, unlabelled, true/shuffled arms) is required
before any stage-gate claim; metrics-pass without owner eye =
provisional, owner verdict UNJUDGED, exactly as races before.

## Rattle-contract notes (types/tests, no toolchain)
- `reach_mark`'s ensures (`dist(result,target) <
  dist(result,other)`) is an empirical outcome, not a provable
  contract of a total function over a sparse library. In Python
  emulation it belongs in tests + abstain (M3), not in `ensures`.
  Contracts guard connections; experiments + owner eye guard
  meaning (design's own rule — hold it).
- Emulate with frozen dataclasses + assertions: packet frozen/
  hashed, library provenance, chooser capability separation (M6
  poison test), identity observer has no write path into
  generation, ledger append-only. Each contract gets a named test
  that fails when violated; an untested contract is a doc promise.
- Fear/trust functions must not exist in this build (stage order);
  their absence is itself a checkable contract.

## Pass/fail restated after amendments
Pass (bounded claim M2 only) requires all of: independently
measured (M1) correct-target ≥75–80% with abstains as failures
(M3), median endpoint error <6px absolute, shuffled-goal ≈50%
under M6 definition, shuffled part-label clearly worse than main
(M4), warp/identity bounds met (M7), dance/jump abstain (contract
test, M10), owner blind goal-ID above chance before any stage
claim. Any miss = honest FAIL kept, no organ added, no retuning on
the scored set. Kill criteria from both design docs stand
unchanged, especially: goal-swap without destination swap →
purpose is decoration, stop.

## Open items for builder/parent (not verifier decisions)
1. Endpoint measurer choice + demonstrated noise floor (M1) —
   the single highest-risk item; if no measurer resolves 12px,
   lesson must be redesigned before scoring, not scored anyway.
2. Lead-part fg share on training seeds (M4) — if largest part is
   near-global, owner/parent ruling needed on lead definition
   before freezing protocol.
3. Whether start-state gate (M5) leaves any eligible chunks at
   all with 4 training loops — library sparsity may force honest
   UNKNOWN/abstain dominance; that outcome is a result, not a bug
   to tune away.

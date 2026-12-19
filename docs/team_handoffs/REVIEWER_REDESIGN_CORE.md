# REVIEWER — UAI redesign one core: challenge + required amendments

Reviewer role, independent. Reviewed: `docs/REDESIGN_ONE_CORE.md`
(R0–R2 draft) against `RESEARCHER_REDESIGN_CORE.md`,
`VERIFIER_REDESIGN_CORE.md`, spot-checked `docs/RACE50.md` numbers.
No code changed, no rerun, no downloads. Laws held: forever-2D,
warp own pixels only, identity/anatomy observer never gate,
owner eye final, likeness UNKNOWN, step3 unseen FAIL stands,
Q1–Q4 unanswered (silence ≠ yes), burned loops = validation.

## Verdict in one paragraph

**Conditional accept as candidate, reject as "solid core" yet.**
Whole-chunk composition (race50) is correctly chosen as the only
candidate worth testing — researcher and verifier agree, numbers
check out. But the draft promotes a mechanism PASS under a
leaked-proxy query into design certainty ("freeze impossible by
construction", "melt bounded", "direction correct inside chunk",
"plausible novel acting composition"). None of those four phrases
survives its own controls. And the draft's smallest test is
materially weaker than the verifier's §4: unblinded, no replay
control, and its intention-adherence bar is circular. Amendments
M1–M10 below are required before any build or owner sitting;
without them this redesign repeats the exact false-confidence
pattern races44–53 were kept honest to avoid — a cleaner story
around the same unproven link.

---

## 1. Core choice — challenged

What is actually proven (OBSERVED, race50): composing 4 real rig
chunks restores amount (spacing 0.6754 vs race49 grammar 0.0807,
COM 0.7864), intention distance 1.0233 vs shuffled 1.9851 /
mean_path 2.0100, seam 0.8836, distinct segments 3.35/4, replay
forbidden. That earns candidacy. It does not earn the draft's
claims, for five reasons the draft omits or understates:

1. **The query was leaked.** The descriptor was computed from the
   held whole rig path (verifier §2.1). Adherence therefore proves
   retrieval matches a summary of the answer, not that owner words
   direct acting. The draft's core sentence assumes the untested
   link (words → descriptor → acting) as the design. That link is
   the whole question; a core built on it is a hypothesis.
2. **Replay beats composition.** whole_nn intention 0.9356 <
   graph 1.0233, spacing 1.0707 closer to 1. Composition buys
   novelty (3.35/4 segments) at adherence cost. "Novel
   composition" ≠ novel acting semantics, and composition is not
   yet proven better than replay for acting quality. The draft
   never mentions whole_nn.
3. **Amount does not separate intention.** Shuffled-intention
   graph spacing 0.8827 / COM 1.0933 sit closer to 1 than the
   true graph. Any chunk soup unfreezes. So "freeze impossible"
   is true of *any* real-chunk composition including wrong-
   intention — it is not evidence the core directs her.
4. **Freeze is not impossible; it is reduced and fold-dependent.**
   Graph spacing 0.6754 is itself under-amount; milestone fold
   0.3499, waking 0.4618. Library sparsity can and does shrink
   her toward still. "Impossible by construction" is false as
   written and must be struck (M2).
5. **Melt is not bounded by chunk realism.** Direction correct in
   48-dim rig space ≠ direction correct in pixels: oracle warp
   MAE is still 20.17 with healthy Jacobian (32px cells, face/
   hands below cell size, occlusion border-replicate). Seams are
   transitions never recorded — direction there *is* invented by
   beam search. Spacing corr −0.027 and warp MAE 25.03 losing to
   copy 23.21 stand. "Remaining melt is measurable and repairable
   locally" is a promise, not a result.

Also: candidate list R1 is incomplete as an audit. It omits
whole-path 1-NN (ranked #3 by researcher, beats the chosen core
on adherence), linear goal interpolation (researcher K5, the
only clean shuffled-direction separation, races48/49), and the
snapshot spacing-rhythm channel (+0.216 corr, race46). A
redesign that deletes the runner-up controls from the record
cannot later tell composition from replay. And the
similar/opposite inversion ("living performs / UAI composes")
is framing, not evidence — it may motivate, it must not appear
in the claim chain.

**Goal-redefinition flag:** "UAI does not predict movement"
quietly abandons unseen-acting prediction, which was the
blueprint's north star and step3's exam. That may be the right
call, but it is the owner's ruling to make in his own words,
not a consequence a redesign doc can enact by sentence. Until
ruled, the doc must state: Exam B core proposed *beside* the
standing step3 FAIL, prediction goal neither met nor retired.

## 2. Removals / keeps / adds — challenged

Removals from the core path are broadly right and match both
handoffs (flow prediction, WTA heads, fear/clock gain, organ
feedback/vector, MAF psi, CFHM edges/hazard, Aigrim in-path,
fullstack report organs, golden ratio, jiggle). Three defects:

- **Remove ≠ delete, and the draft doesn't say so.** Researcher
  R1–R15 archive as negative evidence. The draft must carry that
  sentence plus: no deletion, no claim removal from history,
  FAILs stand. "They remain history/falsifiers" is close but
  must be explicit that code/docs are kept.
- **Keeps are vaguer than the evidence.** "TRACE eye (trace
  chunks)" — what operation, driving what? Races47–50 have no
  neurons; chunk tracing is rig extraction, not TRACE-the-organ.
  Name the actual servant (K=12 rig extraction, anatomy UNKNOWN)
  or TRACE becomes a label that smuggles the fullstack back in.
  Missing keeps with evidence: linear keyframe mode (K5, as
  director mode/constraint, never path), biomechanics observer
  (the excursion finding that unlocked race50), abstain/UNKNOWN
  rule (researcher A3 — absent from draft entirely; without it,
  sparse-library intentions get hallucinated acting instead of
  an honest bound), Exam A/B label on every claim (A7).
  CFHM/taskvec: draft removes them from path but is silent on
  observer/tooling status (K11/K12). Silence invites either
  deletion of real-but-weak signals or quiet re-integration.
  State the demotion explicitly.
- **Adds smuggle the next organ round.** (a) Library growth
  assumes Q1–Q4/capture rulings not given — must be gated
  "owner-approved own material only, no download/capture until
  ruled". (b) Words→descriptor mapping is the unproven link;
  hand-mapping by the builder is exactly where decoration hides
  — it needs the verifier's frozen-hash + owner confirm/amend
  in plain English before generation, or the builder grades his
  own mapping. (c) Finer warp/occlusion repair *before* the
  owner test contradicts verifier §3 (fixing resolution while
  direction is unproven melts in higher fidelity) and researcher
  A4 (only if owner eye names melt). Sequencing it as a core
  add now rebuilds beside-not-inside. (d) Per-chunk owner labels
  as "curation, not gain" — unproven distinction; labels that
  select chunks are a feedback signal and inherit the three
  feedback kills until they pass an amount-matched/shuffled
  control. Burden also uncapped. Defer (c) and (d) until after
  the §4 test; they are not core lacks, they are next-round
  candidates.

Fear/clock: draft removes learned mapping (correct) but drops
the owner's observation entirely. Researcher A8 keeps fear only
as owner-set director knob in the descriptor. Adopt or explicitly
reject with reason — do not silently erase an owner observation
because its learned form was falsified.

## 3. Test bars / kills — draft test is not falsifiable as written

Draft test: one owner-chosen moment → compose → owner labels
sections good/bad + melt/freeze; bars spacing [0.5,1.5],
adherence beats shuffled, majority good, no melt label.
Refutation, point by point:

1. **Adherence bar is circular.** The graph is beam-searched to
   minimise distance to the target descriptor; reporting that it
   beats shuffled on that same distance re-states the optimiser.
   Race50's adherence meant something only because the query
   summarised a held path. With a hand-mapped target, adherence
   is tautology. Primary bar must be blind owner ranking
   (verifier B1), adherence demoted to sanity (B4).
2. **Unblinded majority-good is false confidence.** Owner knows
   which video is the redesign's output; "majority" over an
   undefined n of sections, labelled good/bad with no wrong-
   intention comparison, can pass on amount alone (shuffled
   chunks also unfreeze, §1.3 above). No whole_nn arm → cannot
   detect composition-is-decoration (verifier K2). No mean_path
   arm → averaging control lost. Copy as labelled reference only.
3. **Spacing bar [0.5,1.5] separates nothing.** Shuffled graph
   0.8827 passes; whole_nn 1.0707 passes; true graph 0.6754
   passes; milestone-type sparsity 0.3499 fails for library
   reasons, not core reasons. It is a degenerate-amount gate
   only and must be labelled as such (verifier B4 [0.4,1.6] —
   pick one range, pre-register, justify; the two docs currently
   disagree).
4. **Kill is too weak.** "Majority bad/melt" lets 49% bad pass
   and defines neither melt nor likeness break. No burn rule:
   nothing stops retuning the mapping on the same prompt and
   re-claiming — the precise rescue pattern banned since
   race45. No leakage check, no mapping hash, no stop rule,
   no partial-result rule if owner stops early.
5. **Small-n honesty missing.** Even verifier B1 (≥3/4 pairwise
   wins) has 31% coin-flip probability; B2 counts ties (≥) for
   graph. That is acceptable only declared as a screen earning
   a larger round, never an acting claim — verifier declares
   it, draft does not. Reviewer addition: report exact rankings
   verbatim, ties counted separately, so a tie-driven B2 pass
   is visible as such.

**Required:** replace the draft test wholesale with verifier §4
(4 prompts cap, frozen hashed mapping confirmed by owner in
plain English, 4 blind anonymised arms incl. farthest-intention
and whole_nn, B1–B4, K1–K4, leakage + anonymisation-seed
checks, stop-is-final, burned prompts). Any deviation needs
its own pre-registered reason before generation.

## 4. Claim ceiling — required wording

Until verifier §4 passes blind, the ceiling is exactly:

> "Race50 mechanism PASS (Exam B, proxy intention): composing
> real rig chunks restores excursion amount without averaging,
> under a descriptor summarised from the held path. Owner-
> directed acting, likeness, and generalisation beyond the
> 5-loop library are UNJUDGED/UNKNOWN. Step3 unseen prediction
> FAIL stands."

Forbidden until then: "solid core" as fact (candidate only),
"freeze impossible", "melt bounded", "direction correct",
"plausible novel acting" (plausibility is owner's eye to grant),
"UAI does not predict" as settled goal, any Exam A implication,
any likeness claim. On §4 PASS, ceiling rises only to
verifier §4.4's sentence (4 prompts, existing library, blind
match) — earns labelled-data design and/or Q1–Q4 decision,
nothing more. On any kill: FAIL kept, no organ added, next
decision is owner's (labels / Q1–Q4 / stop); silence ≠ yes.

## 5. Required amendments (MUST, before build or owner sitting)

- **M1.** Retitle/relabel: candidate core under test, not solid
  core; add goal-redefinition flag (§1) for owner ruling.
- **M2.** Strike/replace "freeze impossible", "melt bounded",
  "direction correct inside chunk" with bounded versions
  carrying milestone/waking folds, oracle 20.17, seam invention,
  shuffled-amount fact.
- **M3.** Add whole_nn, linear keyframe, snapshot-rhythm to
  candidate/keep record with their numbers; whole_nn as standing
  replay control in every future test.
- **M4.** Removals: add archive-not-delete sentence; explicit
  demotions for CFHM meter / taskvec tooling / fear-as-owner-knob
  (adopt A8 or reject with reason).
- **M5.** Keeps: replace "TRACE eye" with named rig-extraction
  operation; add biomechanics observer, abstain/UNKNOWN rule
  (pre-registered threshold), Exam A/B labelling.
- **M6.** Adds: gate (a) on Q1–Q4/owner-approved material;
  freeze+hash+owner-confirm (b) per verifier §4.1; defer (c)
  finer warp until owner names melt, as its own pre-registered
  step with oracle-ceiling + identity bars; defer (d) labels
  until post-test, with shuffled/amount-matched control and
  burden cap if revived.
- **M7.** Replace smallest-test section with verifier §4 intact
  (arms, blindness, B1–B4, K1–K4, leakage, burn, stop rules);
  resolve spacing range [0.5,1.5] vs [0.4,1.6] to one
  pre-registered degenerate-amount gate; adherence demoted
  from bar to sanity.
- **M8.** Insert claim-ceiling wording (§4 above) verbatim into
  the redesign doc; list forbidden phrases.
- **M9.** Declare small-n screen status + verbatim rankings +
  ties-visible reporting in the protocol.
- **M10.** One next step only: pre-registered §4 package on
  existing material. No core-module build-out, renderer, or
  label system before its verdict. If owner eye fails it, the
  redesign stops — it does not iterate organs.

SHOULD: per-part secondary-lag check (researcher A5) as observer
metric in §4 reporting; long-generation (>60f) and phone-fps
listed UNKNOWN in bounds (currently absent).

## Bottom line for parent

Core choice directionally right, certainty and test wrong.
With M1–M10 folded in, REDESIGN_ONE_CORE becomes an honest
candidate-core doc whose next step can actually kill it.
Without them, it is idea-proliferation with fewer ideas —
the owner's complaint, renamed.

# REVIEWER — Purpose selector fix (independent audit, no retuning)

Date: 2026-12-19. Inspected: `docs/PURPOSE_SELECTOR_FIX_PROTOCOL.md`,
`examples/purpose_selector_fix/{run.py,measurer.py,results.json}`,
`examples/purpose_step4/packets.json`, verifier + researcher handoffs
(`VERIFIER_PURPOSE_SELECTOR_FIX.md`, `RESEARCHER_PURPOSE_SELECTOR_FIX.md`).
Read-only recomputations only (tau dev distribution, label counts under the
builder's EXACT lambdas, grep/hash audit). Nothing retuned, rerun, or rescored
with new thresholds.

## Verdict: CONFIRM FAIL — and downgrade three sub-claims

`results.json` verdict **FAIL stands**. It is not close, and it fails under
both yardsticks: the builder's own weakened PARTIAL rule (semantic +
abstention + fresh crouch) and, more comprehensively, the verifier's B1–B9.
Three things that look like partial successes do not survive audit:

1. **Fresh crouch "pass" is non-discriminating** (§5): the opposite-direction
   control passes too.
2. **Abstention 4/4 is gate-only** (§3): tau and gap did no work; wave's tau
   is a vacuous sentinel.
3. **Disjointness is name-level only** (§2): selector features are early-half
   versions / monotone transforms of end-check quantities, with one exact
   threshold copied.

Headline that may be carried: wave-while-walking picked a `Waving_FW`
section and passed its predicates (prevalence 9.6%); walk-gait answered
`C14_RunTurnRight90` (WRONG, end-check fail); crouch answered
`D6_CartWheel` (WRONG, end-check fail); bow×2/jump/raise correctly
abstained via qualitative gate; hello/dance/sit abstained by dictionary
absence (zero language evidence); owner blind UNJUDGED; fresh bow/jump/wave
NOT ESTABLISHED; not acting, not likeness. Step 4 FAIL and step3
unseen-acting FAIL stand.

## 1. Semantic bar — FAIL (1/3 EXACT + 4/4 abstain), under a loosened table

OBSERVED in `results.json`:

| Trial | Answered | Pick label | Semantic | End-check | Prevalence |
|---|---|---|---|---|---|
| wave-while-walking | yes | `Waving_FW` | EXACT | pass | 0.0961 |
| walk-gait | yes | `C14_RunTurnRight90` | WRONG | fail (`ankle_y_rise` 0.1228 > 0.12) | 0.4648 |
| crouch | yes | `D6_CartWheel` | WRONG | fail (head-mean below band, ankle excursion 3.106 > 0.8) | 0.0183 |
| bow-arrive / bow-return | abstain | `D2_Wait` / `A10_LieToCrouch` | — | fail | 0.0061 / 0.0074 |
| raise-right-arm / jump | abstain | `D5_RandomStuff2` ×2 | — | fail | 0.0 / 0.0419 |

Verifier Bar S requires EXACT 3/3 + abstain 4/4. Got 1/3 + 4/4. Worse, the
builder's EXACT lambdas in `run.py` are **looser than the verifier's frozen
family table**: `"Walk" in label` (minus Run) plus `March_FW` credits 484
library sections as walk-EXACT (transitions, backwards, turns, box-carrying,
March — verifier: PARTIAL/WRONG, EXACT = `Walk`/`Walk1`/`Neutral_FW` only);
`"Crouch" in label` credits 71 sections (composites `CrouchToLie`,
`WalkToCrouch`, … — verifier EXACT = `A07_Crouch`/`A7_Crouch`, 11 sections).
The run fails even with the wider net, so the loosening does not change the
verdict — but it must not be reused: under it, a future composite pick would
be silently rounded up to EXACT (verifier K12).

Walk prevalence 46.5% of the 1,478-section CMU-excluded library passes the
walk predicates: a walk predicate-pass would have been near-worthless
evidence anyway, and the selector still landed on a run turn that fails it.
The selector's argmax remains caricature-seeking (crouch pick head_y_early
−0.25, i.e. inverted; bow/jump/raise argmaxes are wait/lie/random-stuff
sections) — the margin-maximisation disease was replaced by hand-weighted
score maximisation with the same symptom, rescued only where a gate fires.

## 2. Disjointness / tautology / leakage — name-disjoint only; verifier §3 not met

What is true: selector feature names (`*_early`, frames 0–7) share no string
with end-check feature names; grep finds no end-check feature name, threshold
list, or predicate in `sfeat`/`sscore`/`gate`; `measurer.py` imports only
numpy. The exact Step-4 tautology (maximise the tested margins) is gone.

What is not true: that these are different measures. Pairwise, the selector
features are early-half analogues / monotone transforms of end-check
quantities, which verifier §3.1 explicitly bans ("no monotone transform of
one may appear in selector code"):

- `head_vy_early`/`chest_vy_early` ≈ `head_y_disp`/`chest_y_disp` ÷ 7 over
  the first half; `rw_vy_early`, `ank_vy_early` likewise vs wrist/ankle rise.
- `head_y_early` is `head_y_mean` restricted to frames 0–7 (and the
  walk/wave score returns the −9 sentinel iff `head_y_early ≤ 0.35` — the
  packet's exact `head_y_mean ≥ 0.35` threshold, copied).
- `wrist_h_early`/`rwh_early` are `r_wrist_y_rel_mean`/`wrist_y_rel_max`
  analogues; `wrist_zc_early` is `osc_max`/`osc_r` on the first half;
  `ank_sp_early`/`wrist_sp_early` are `ankle_exc`/`wrist_exc_max` per-frame;
  `knee_rel_early` tracks `knee_y_mean`.

Early-vs-full timing gives partial decorrelation, not independence; both
sides read the same joints of the same 15 frames, autocorrelated. Further
verifier §3 items absent: restored B2 end-check (direction cos ≥ 0.70,
magnitude ratio [0.5, 1.5], forbidden ≤ serving, stop/seam) — `measurer.py`
tests predicates only, and serving/forbidden/target/timing/wrongness packet
fields are still read by nobody (only `predicates` is consumed; K9 shape
unchanged from Step 4). No rename-invariance audit, no input-schema log
(selector scoring in fact sees only `X`, but `choose()` uses clip identity
for the rival rule and labels are read in the same process — unaudited),
no derivation log for selector weights/gate thresholds. Those weights and
gates were authored after Step-4 prevalence/labels were known, on the same
burned train library now used as the exam: in-sample design, undisclosed as
such (verifier §3.4e). `run.py` also imports `check` from `measurer` at
module level (used only after selection, but the literal §3.2/K5 separation
— selector code not importing the measurer — is not met).

Packet/owner binding: protocol quotes the owner's plain-word confirmation
("Packets correct", 2026-12-19 15:48 −06), but `packets.json` still carries
`"owner_confirmed": false` and "NOT obtained this run", and no hash binds
the confirmation to the predicate bytes scored (verifier §1.6/§3.2, K4
shape). The owner confirmed meanings, not thresholds; the record must say so.

## 3. Abstention — correct answers, wrong mechanism; tau vacuous for wave

All four expected-abstain trials abstained, but **solely** on "qualitative
gate fail": every one cleared tau by 0.36–1.15 and the 0.02 gap by
0.026–0.356. Tau/gap therefore contributed nothing; the hand-authored gate
thresholds (no derivation log, not in the verifier's τ/δ design) did all the
work — and the same gate style passed `D6_CartWheel` as crouch (gate is only
`head_y_early < 0.38`, no lower bound, although the packet band is
[0.15, 0.30]) and `C14_RunTurnRight90` as walk.

Tau derivation defect, OBSERVED by recomputation: all 134 dev sections score
the −9 sentinel for wave-while-walking, so tau_wave = −9.0 and the absolute
gate can never fire for wave (best score − tau = 10.14). The sentinel
contaminates the percentile; dev false-accept/coverage targets (verifier
§4.2) were never computed, δ = 0.02 is asserted not derived, and with
n = 134 the 99th percentile is essentially the dev max (crouch tau 0.249 vs
dev max 0.251) — fragile by construction. Coverage was at least measured,
not hardcoded; hello/dance/sit abstention is dictionary absence, correctly
labelled in results, zero evidence. Near-miss/contradictory probes
(verifier B6: ≥3 more, ≥5/6) were not run.

## 4. Controls — present in form, unscored and partly degenerate

Shuffled map is a derangement (+3 rotation) and wrong map differs from it,
but: the wrong map deviates from the verifier's frozen map (crouch→walk not
jump; wave→crouch not raise; four trials share wrong = crouch), and neither
arm is graded — no semantic tier vs the prompted word, no end-check under
the prompted packet, so Bar C (0/7 semantic, ≤1/7 end-check) is
**NOT ESTABLISHED** from the artefacts. Random/mean/freeze arms are absent.
Structurally, control arms are deterministic re-labellings of the same seven
`choose()` calls (wrong = crouch always returns the answered `D6_CartWheel`),
so they add no independent evidence beyond re-exposing that the crouch and
walk selectors answer wrong actions under any prompt that routes to them.
Reading labels off `results.json` myself: shuffled picks are WRONG/abstain
for their prompted words 7/7 — consistent with Bar C semantically, but that
grading is mine, post hoc, and end-check control counts remain uncomputed.
Do not cite controls as passed.

## 5. Fresh segment — search rule honoured, discrimination failed

The whole-clip W15/stride-5 search was implemented as protocolled
(D14: 50 frames, 8 windows, crouch-passing starts 25/30/35, contiguous;
wrong walk/jump packets 0). But the opposite control
`Male2_D13_CrouchToReady` **also passes crouch** (57 frames, 9 windows,
starts 0/5/10): the crouch packet is a state test (head-mean in band), so
the opening of CrouchToReady satisfies it. The packet therefore does not
discriminate ReadyToCrouch from CrouchToReady — direction/transition is
untested, exactly what verifier §6/§7 required D13 to establish ("must
fail"). `run.py`'s `fresh_ok` checks only D14 ≥ 1 passing start and ignores
the D13 pass, so even the builder's PARTIAL rule was evaluated with the
control failure edited out of the criterion (the FAIL came from semantics
regardless). No shuffled packet was run on fresh clips; raise-right-arm
fresh (Superman_FW) and walk PARTIAL-tier fresh (BigSteps_FW) required by
verifier B7 were dropped by the builder protocol without a verifier
amendment — the protocol silently redefined PARTIAL below the verifier's
B1–B9 ceiling definition. D13/D14 are now burned; subject Male2 was already
seen (unseen-action only), and whole-clip height normalisation is non-causal
— both bounds correctly stated in protocol, neither rescues discrimination.

## 6. Verdict accounting vs verifier bars

- B1 packet integrity: **fail** (no schema completion, no hash/owner binding,
  serving/forbidden unread).
- B2 end-check: **fail** (no restored B2; predicate end-check itself fails
  on 2/3 answered trials).
- B3 selector≠end-check: **fail** as specified (name-disjoint only, §2 above).
- B4 abstention: **partial mechanism, fail as specified** (4/4 correct
  abstentions, but gate-only; tau vacuous for wave; δ underived).
- B5 semantic: **fail** (1/3 EXACT).
- B6 probes: **incomplete** (3/3 dictionary absence; near-miss probes absent).
- B7 fresh: **fail** (D13 control passes; raise/walk fresh not run;
  bow/jump/wave NOT ESTABLISHED, correctly declared).
- B8 owner blind: **UNJUDGED** (correctly declared; PASS impossible).
- B9 capacity/bounds: **incomplete** (prevalence + library/dev counts printed;
  no capacity table, near-duplicate report, attribution, or hashes in results).

No kill criterion needs invoking to reach FAIL — ordinary bar failures
suffice — but K5-adjacent (monotone-transform overlap), K9 (unread packet
fields), and K12-adjacent (loosened EXACT table; D13 pass omitted from the
fresh criterion) shapes are present and must be named so they are not
carried into the next attempt as accepted practice.

## 7. What this run does establish, and what must not be claimed

Established (bounded): a hand-authored early-half selector can retrieve a
real `Waving_FW` section for wave-while-walking from this library and pass
its packet predicates; qualitative gates can force abstention where the
library has no gold; the crouch state-packet matches crouched windows in
both fresh D13 and D14. Not established: purpose understanding, learned
language, walk/crouch selection, direction-sensitive crouch prediction,
control discrimination, owner recognisability, acting, likeness (UNKNOWN).
Any next attempt needs new bars frozen before scoring, a semantic table at
verifier strictness, a discriminating (transition-aware) fresh design on
unburned material or owner capture, and tau/gate derivation that cannot
return a sentinel — under a new protocol, not a retune of this one.
D13/D14 and these seven selections are burned.

Hashes at audit: protocol `992837a2…`, run.py `b93128f0…`,
measurer.py `2ff9b753…`, results.json `a6fcc5cb…`, packets.json `2406b61b…`,
verifier `348bd71f…` (sha256, first 8).

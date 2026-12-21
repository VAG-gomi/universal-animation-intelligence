# REVIEWER — UAI direction-aware selector (independent audit)

Date: 2026-12-19. Role: independent reviewer only. Read
`docs/DIRECTION_SELECTOR_PROTOCOL.md`,
`docs/team_handoffs/VERIFIER_DIRECTION_SELECTOR.md`,
`docs/team_handoffs/RESEARCHER_DIRECTION_SELECTOR.md`,
`examples/direction_selector/{run.py,selector.py,grader.py,results.json,freeze.json,selections.json}`,
plus `docs/DIRECTION_SELECTOR.md`, `owner_record.json`, and the packet
file the run hashes. **No retuning and no rescoring of the burned fresh
clips was done**; checks below are static code reading, hash
recomputation, and arithmetic on recorded results only.

## 0. Verdict

**FAIL stands, and is wider than the builder headline.** The builder's
FAIL is correct; several sub-claims that read as partial successes must
be downgraded further (see §9). PARTIAL ceiling was not approached:
Bar S is EXACT **1/3** (walk only) + correct abstention **2/4**
(raise/jump, both by capped-score gap tie, not by τ); fresh positives
0/2; hard-negative run-family section **gate-passes** walk; controls
as recorded fail Bar C's grader arm and lack the random arm entirely.
Owner blind UNJUDGED; fresh bow/jump/wave/crouch-down exact
NOT ESTABLISHED. No retune/rescore on burned fresh
(Superman/RaisedLeftArm/BigSteps/Crouched now burned).

## 1. Bars B1–B10

| Bar | Verdict | Deciding evidence |
|---|---|---|
| B1 Packet integrity | **FAIL / NOT ESTABLISHED** | Packets are the old `purpose_step4` file: no start-state, toward-whom, or confidence fields; `crouch` is one generic state packet ("hold or transition") mapped to both crouch-down and crouch-up, so opposite direction-sign divergence 3/3 is not shown; packet file itself says `owner_confirmed:false`, "NOT obtained this run". The owner record is a hardcoded string generated inside `run.py` and does not contain the packet hash — confirmation is not hash-bound to the packet bytes scored (K4 in form; the owner's meaning confirmation itself is recorded in protocol/verifier, thresholds correctly not confirmed). |
| B2 Root channel | **PARTIAL, identity proof incomplete** | Root is genuinely retained from raw BVH (no K15 proxy). Library 1,478 + dev 134 = 1,612 matched sections, max root-relative diff **0.002634** height units. But no tolerance was declared in the freeze record, no per-section clip/start match table, no mismatch/exclusion log; `prepare()` silently skips unconverted/short sections and counts a section "matched" regardless of diff size. Ground method (whole-clip 2nd percentile of min ankle, all sources) and joint map were never frozen/printed as protocol §1 requires. Claim allowed: "root retained, max observed identity diff 0.0026"; not "identity proven". Whole-clip ground is non-causal (declared). |
| B3 Selector≠grader | **NOT ESTABLISHED (audit incomplete)** | Static grep is clean in one direction: `selector.py` imports only numpy, no labels/grader; `grader.py` imports only numpy, no selector/slopes by name. But rename-invariance, input-schema log, and derivation log were never run/printed. `run.py`'s orchestrator holds labels/clips beside features and `selections.json` itself contains label+clip, so "selections hashed before labels revealed" is a code-order statement, not an audited separation. Prevalence is printed (good). Grader also computes endpoint-displacement/std motion (`leg_motion`/`arm_motion`), which is dynamics-adjacent, not a pure level contrast. Operational disjointness only; no independence claim survives. |
| B4 Direction gates | **FAIL** | Hard negative `C08_RunBackwardsToStand` **gate-passes** walk (flight 0, speed 0.553, cadence 1.071, phase 0.448, score 0.297). The run-family pool also excludes any label containing "Walk", so RunToWalk/WalkToRun transitions were never the hard negative. Held-crouch state negative did reject (fresh Crouched 0/178), the one B4 sub-result that survives, single-clip bounded. |
| B5 Semantic Bar S | **FAIL** | EXACT 1/3: walk `Neutral_FW` answered. Wave abstained (gap tie) with pick `B03_Walk1` WRONG; crouch-down abstained (gap tie) with pick `A5_PickUpBox` PARTIAL. Abstain 2/4: bow-arrive answered `D3_ConversationGestures` WRONG, bow-return answered `D2_Wait` WRONG; raise/jump abstained only on gap tie. |
| B6 Abstention τ/δ | **FAIL (derivation non-compliant)** | See §3. Probes are a hardcoded dict, never run through any dictionary/parser — B6 probe count is tautological, zero evidence even as dictionary absence. |
| B7 Fresh | **FAIL** | Superman raise 0 passing windows, BigSteps walk 0 passing (1 answered, grader-fail); RaisedLeftArm and Crouched negatives 0/178 answered (pass, bounded). Fresh bow/jump/wave/crouch-down NOT ESTABLISHED — correctly named. |
| B8 Controls Bar C | **FAIL / partly NOT ESTABLISHED** | See §5: recorded grader-pass wrong 7/7, shuffled 6/7 (bar ≤1/7); random-chunk arm absent; fresh shuffled/opposite arms absent; reversal statistic is not the protocol statistic. Semantic EXACT 0/7 both arms is the only Bar C element met. |
| B9 Owner blind | **UNJUDGED** | Correctly not claimed. Video shows only true wave/walk/crouch picks with word+label titles — not true\|shuffled\|wrong, no blind cut, false bow answers not shown. |
| B10 Capacity/bounds | **FAIL (K13)** | No capacity table: no dictionary/packet/predicate counts, feature/hyperparameter count, library scalars, near-duplicate report, or effective N (subjects/styles/clips). Attribution is in the doc, absent from results. Bounds line itself is honest. |

The run's own verdict logic (`sem_all and ctrl_ok and fresh_ok and hard
gate-fail`) omits B1/B3/B6/B8-grader/B10 entirely; even a hypothetical
pass under that logic would not have earned PARTIAL. Actual result is
FAIL under any reading.

## 2. Leaks and protocol deviations in code

No label/filename leak into `selector.feats` was found (K1 not
evidenced), and burned material was not reused as fresh (K7 clean;
allocated reserve exactly as protocol §7). Deviations that change what
was actually tested:

- **Wave gate** adds `root_speed ≥ 0.15`, absent from protocol §3 wave
  gate; it enters the weakest-link score, so wave scores are not the
  frozen scores.
- **Jump gate** is flight-fraction only; the protocol's ankle-height
  slope sign-change / flight-onset condition and its freeze-record rule
  do not exist. Pick `Depressed_FW` (flight 0.267 while walking) is the
  predictable consequence.
- **Gate strictness**: `gate()` requires every margin `> 0`, so protocol
  boundary values fail — most materially `wrist_osc ≥ 2` becomes
  effectively ≥3 crossings, and flight exactly 1/14 fails walk/wave.
- **Pitch is unsigned** (`atan2(hypot(x,z), y)`): backward/sideways lean
  counts as bow pitch. Verifier §3.1 required signed forward pitch from
  a facing estimate. Bow false answers are consistent with this.
- **Score cap ties**: weakest-link capped at 1.0 makes best and rival
  both 1.0 on 4/7 trials; ranking among capped sections falls to a
  position-hash tie-break, and δ-gap then abstains. Wave/crouch/raise/
  jump abstentions are cap artefacts, not direction evidence.
- **Grader vacuity**: serving/forbidden ratio defaults to 1.0 whenever
  `forbidden` is empty — wave, walk, crouch, jump — so the packet ratio
  never binds there; walk instead uses hardcoded leg/arm motion.
  Packet timing/stop/wrongness/predicates are never read (K9). Jump
  grader `|ankle_level_delta| ≤ 0.12` was invented in code (freeze
  record never declared it) with library prevalence **0.9966** —
  vacuous. Walk grader prevalence **0.6685** — pass is weak evidence.
  Bow-return grader has no pitch-level band; its pick ends at pitch
  level 65.8°, head level −0.08, still bowed, yet grader-passes.
- **Semantic table loosening (PARTIAL inflation, K12-adjacent)**:
  `semantic()` returns PARTIAL for every non-run walk label and every
  non-cartwheel crouch label, so control PARTIALs (e.g. walk wrong-arm
  `A5_PickUpBox` PARTIAL) carry no tier meaning. EXACT credit itself
  was not inflated; walk EXACT set (`B03_Walk1`/`B3_Walk`/`Neutral_FW`)
  matches the protocol families under label encoding.

## 3. τ/δ derivation audit

Protocol §6 required: dev-only derivation targeting dev false-accept
≤1/9 on wrong-word + abstain dev queries at dev true-word coverage
≥2/3, with dev query list, dev scores, and τ/δ printed and hashed
before exam scoring. Implemented instead:
`τ_word = max(0.05, p95 of dev section scores whose label is not EXACT)`,
`δ = 0.02` hardcoded. That is a per-section percentile, not a query
false-accept rate; no dev queries, coverage, or false-accept count
exist anywhere. The 0.05 floor binds 6/8 words; wave τ=0.6548;
**jump τ=1.0**, exactly the score cap — τ can never reject a capped
best score, the sentinel-like vacuity K16 exists to ban (builder doc
discloses "sentinel-like"; disclosure does not cure it). Timing is the
one clean part: in code order, τ/freeze precede selections and fresh
download. But freeze.json is self-generated in the same run after dev
features were computed, with no external anchor, and it omits the
semantic-table hash, derivation, control maps/seeds as used (shuffled
list is hardcoded, not generated from seed 20261219), joint map, ground
method, tolerance, jump-onset rule, and fresh rival rule. Hashes that
are present (protocol, verifier, selector, grader, packets, owner,
selections) **do match the current files** — verified by recomputation.

Consequence: no τ/δ claim. Abstention in this run is gate + cap-tie
gap only; bow false-accepts at scores 0.86/0.82 against τ=0.05 show τ
did no protective work where it mattered.

## 4. Fresh reserve audit

Allocation and burn discipline are correct: the four allocated clips,
178 windows each (W=15, stride 5, 900-frame cap; N formula checks),
downloaded in code after freeze+selections, SHA-256 recorded, no
substitution, negatives/positives not swapped. Bounds and defects:

- No acquisition log verifying exact filenames against
  Dataset_List/Frame_Cuts before extraction; if a file already existed
  locally, `run.py` uses it with no provenance — "not parsed before
  freeze" is asserted by code order, not evidenced.
- 900-frame cap and Frame_Cuts preparation are not declared in the
  freeze record; "whole prepared clip" means whole capped/cut clip.
- Fresh answering rule drops δ: `rival` is computed and ignored;
  answer = score ≥ τ and gate. This makes answering *easier*, so the
  two negative passes (0/178) and the two positive failures both stand
  a fortiori — but the §8 rival rule was never frozen or applied, and
  no per-window scores are recorded, so *why* Superman/BigSteps failed
  (τ vs gate vs grader) is NOT ESTABLISHED. Do not diagnose from these
  artefacts, and do not rescore to find out.
- BigSteps state rule compares true non-overlapping fraction against
  wrong-packet fraction over *all* wrong windows — asymmetric budget
  (moot: true fraction 0). Transition contiguity was not checked
  (moot: 0 windows). Fresh shuffled/opposite arms absent.
- 178 overlapping windows from one clip, one actor, FW walking confound:
  effective N is 1 clip per result, not 178.

Surviving fresh claim, exactly: under τ+gate (no gap), raise-right
answered 0/178 windows of RaisedLeftArm_FW and crouch-down answered
0/178 windows of Crouched_FW. Nothing about Superman/BigSteps beyond
failure, and no fresh wave/bow/jump/crouch-down claim.

## 5. Controls audit

- Wrong/shuffled semantic EXACT 0/7 each: met. But recorded
  grader-pass is **wrong 7/7, shuffled 6/7** against Bar C ≤1/7, and
  `ctrl_ok` ignores grader entirely. Note the recorded grader is
  evaluated under the *control* word, so it partly measures "best
  section for that word passes its own grader" — either the bar as
  recorded fails, or the arm was misconstructed relative to the bar.
  Post-hoc reinterpretation cannot rescue it; B8 grader arm is
  FAIL-as-recorded / NOT ESTABLISHED-as-intended.
- Random-chunk control: absent (unscored = NOT ESTABLISHED, per
  protocol, not pass). Shuffled map is a derangement with
  shuffled ≠ wrong ≠ true (checked), but hardcoded, not seed-derived.
- Opposite: crouch-up pick `C21_RunToPickUpBox` abstained (gap tie),
  grader-pass; "same section" check compares clip+label only, no
  section index/start recorded, so same-section exclusion is weakly
  evidenced. Bow pair answered two different wrong sections — opposite
  discrimination is not demonstrated by two false accepts.
- Reversal: computed on all 134 dev sections (not bend/crouch
  sections), any sign flip counts (no ≥δ margin), no reversed-walk
  gate-invariance arm. Bow flip 0.731 / crouch flip 0.955 are therefore
  **not the protocol falsifier**; slope-sign antisymmetry makes flips
  largely algebraic. Direction-sensitivity claim: NOT ESTABLISHED as
  specified, zero semantic evidence either way.

## 6. Identity diff

Matched 1,612/1,612 expected (1,478 library + 134 dev), max diff
0.002634 height units, no section dropped in the count. Without a
pre-declared tolerance this is an observed bound, not a passed identity
proof; the nonzero diff (frame-cut replication is the likely source,
unlogged) means re-prepared sections are near-identical, not identical,
to the prior library. Root/speed features are real (K15 clean);
travel/causal claims remain bounded by whole-clip ground and height
normalisation (K10 clean as reported — wave is claimed
while-walking only).

## 7. Kills

Triggered or in-form: **K9** (packet timing/stop/wrongness/predicates
unread; ratio vacuous for 4 words), **K13** (capacity uncounted),
**K4 in form** (hardcoded owner record, not hash-bound to packets;
packet file's own `owner_confirmed:false`), **K16-adjacent** (jump
τ=1.0 at score cap; jump gate missing onset condition). K12-adjacent
PARTIAL inflation in controls. Not evidenced: K1, K2, K3, K5 (imports
clean; audit incomplete is B3, not proof of tautology), K6 post-output
retune, K7, K8 semantic, K10, K11 post-output change (deviations were
in the hashed code from the start — protocol non-compliance, not
post-hoc change), K14, K15.

## 8. Claim ceiling (downgraded)

Allowed, with bounds attached:

> A hand-authored dictionary (Track H) plus a direction-feature
> selector over a root-retaining re-preparation (max identity diff
> 0.0026, tolerance undeclared) retrieved one EXACT library walk
> section (`Neutral_FW`, grader prevalence 0.67) and answered 0/178
> windows on each of two fresh single-clip negatives
> (RaisedLeftArm for raise-right; Crouched state for crouch-down)
> under τ+gate without gap. It falsely answered both bow words,
> abstained on wave and crouch-down by capped-score ties, gate-passed
> a run-family transition section as walk, and failed both fresh
> positives (Superman raise, BigSteps walk). Fresh bow/jump/wave/
> crouch-down exact NOT ESTABLISHED; owner blind UNJUDGED; not acting,
> likeness/anatomy UNKNOWN, step3 unseen-acting FAIL stands.

Not allowed: walk/run discrimination, bow direction, wave or
crouch-down selection, τ/δ abstention, reversal direction-sensitivity,
controls-beaten, identity-proven library, packet integrity, or any
PARTIAL-ceiling wording from verifier §11.

## 9. Downgrades vs builder report

1. "Walk fixed" → one EXACT library retrieval; walk/run discrimination
   explicitly **not established** (hard negative gate-passes; builder
   doc admits this for transitions — the downgrade is that the
   headline must not carry "fixed" at all).
2. Raise/jump "abstain" → cap-tie abstention; jump τ vacuous. No
   abstention-mechanism credit.
3. Reversal fractions → non-protocol statistic; remove as evidence.
4. Controls → semantic arm only; grader arm fails as recorded, random
   arm missing. "Beat controls" not claimable.
5. Identity "matched 1612" → observed max diff without declared
   tolerance; not a proof.
6. Fresh negatives pass → survives, but single-clip, no-gap rule,
   effective N=1 each; fresh positives fail without diagnosable cause
   in the artefacts.
7. Probes 6/6 → hardcoded, zero evidence.

Next attempt needs new bars/fresh material per verifier §7/§10; the
four fresh clips are burned and must not be rescored or tuned against.
Attribution: 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State.

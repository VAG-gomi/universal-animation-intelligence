# Researcher — newborn bow + wave practise/selector connection map (2026-12-19)

Owner ruling taken as given: **hello := greeting wave** (merge, not a
separate motor class). Prior FAILs kept: PURPOSE_STEP4, PURPOSE_SELECTOR_FIX,
DIRECTION_SELECTOR, WATCH_PRACTISE_STEP3, WORLD_MODEL_STEP2 predictive tier,
CLEAN_PRACTISE2 1/3. This handoff builds/scores nothing. Phase numbers below
are descriptive measurement of `examples/hello_bow_wave/sections_material.npz`
by this researcher (pitch = torso angle from vertical; y-up, height units).

## Short plain summary

> Bow and wave material now exists, but it is thin and impure: most
> "bow"/"wave" 1-second sections are standing, raising, lowering, or
> walking — only a few are the act itself. Bow is one clean person doing
> one deep bend twice; the burned ACCAD bow is a different, shallow
> martial bow with walking pooled in. Wave standing is the same one
> person; hello-wave is a second person, walking. So this can be a
> practise + retrieval diagnostic with honest bars — it cannot be an
> unseen-person exam, and hello=waving must be declared as a dictionary
> merge, never as understood language. Phase-label first, then build.

## 1. Connection map — where bow/wave plugs in, where it must not

Engineering order (`AI_ENGINEERING_ORDER.md`): 1 representation →
2 world → 3 watch/practise → 4 purpose/language → … PURPOSE is the one
core (`NEWBORN_CORE.md`); bow/wave is a **step-4 word→packet→chunk**
lesson with a step-3 practise arm. It earns nothing for steps 5–9.

| Layer | Connection (real) | Trap / non-connection |
|---|---|---|
| Core `src/uai/newborn/core.py` | `author_purpose` (word→packet\|Unknown) + `choose_chunk` (packet+library→chunk\|Unknown) is the contract shape to reuse: abstain over invention, hash-frozen packet, owner confirmation gate. | `OUTSIDE_LIBRARY` still contains `hello`,`bow`; `REACH_WORDS`/`PurposePacket.target_disp` is 2D px endpoint only. Bow/wave packets are joint-relation packets (`purpose_step4/packets.json` schema v2). Two packet systems coexist — builder must unify or declare the mocap packet a separate servant schema. Silently editing `OUTSIDE_LIBRARY` without recording the owner merge ruling = contract violation. |
| Step 1 representation | Contract-level only: 7 explicit slots, per-slot provenance, Unknown abstention, hash-bound record. Semantic slot can carry packet hash + phase; temporal slot carries dt=1/15. | **Data-level equivalence does NOT exist.** Record frame is `screen_px_480_y_down`, K=12 rig parts; mocap is 17 joints, 3D, height-normalised, y-up. Step-1 reviewer trap T1 (same-array, not video-derived equivalence) is inherited. Do not encode mocap sections as Records and claim notebook equivalence; either build a declared adapter with its own falsifiers, or keep the selector outside the Record family and say so. |
| Step 2 world model | Servant tracker idea: causal prefix state, events vocab (`peak_excursion`, `direction_reversal`, `arrival_at_goal`) maps naturally to bow apex / wave reversal / arrival bowed. | Predictive tier FAIL kept (loses to freeze on real loops, direction cos −0.15@h4). **Do not build on `world.predict()`**, and phase detection by `world._events` is NOT ESTABLISHED (B3 part-permutation 5/24). Phase labels must come from annotation (§3), not from the world model grading itself. |
| Step 3 watch/practise | Owner repetition idea; section = practise unit; dose arms + shuffled-label control + retention-under-interference design reusable. | Step-3 FAIL + reviewer kill: mechanism NOT established, dose miscounted, 12,960 params vs 16 sections, `practise.label_of` leaks endpoint descriptor, mean-label beat full model. Bow/wave practise inherits **no** repetition claim; it must re-earn a bounded one or stay diagnostic. |
| Step 4 purpose (prior runs) | Packet fields (serving/forbidden, target relation, timing, stop, wrongness), owner-confirmation gate, opposite/paraphrase/probe design, hashed selections before scoring, semantic-label reveal after. | Step-4 Exam C tautology, selector-fix name-level disjointness, direction-selector cap-tie abstentions + false bow answers — see §5. Reuse the discipline, not the scores/thresholds. |
| Clean practise 2 | 27-param spacing+direction objective, paired MSE ablation, freeze/shuffled/mean-label/CV controls, split-by-cluster manifest discipline, ledger reconciliation. | Its train library (1,666 sections) contains **no bow and one waving style** (`Waving_FW`, 1 actor, walking). Spacing success there is not bow/wave evidence. F2/F3 FAIL kept. |
| Construction/avatar | Nothing. Mocap skeleton ≠ her pixels; warp servant untouched. | Any bow/wave skeleton video is artefact only. Likeness/anatomy UNKNOWN, owner eye UNJUDGED, step-3 unseen-acting FAIL stands. |

## 2. Material inventory — effective N is clusters, not sections

Clean/conditional material (`HELLO_BOW_WAVE_DATA.md`, manifest verified):

| Label | Clips | W=15 sections | Person-clusters | Notes |
|---|---|---|---|---|
| bow (CMU conditional) | `111_02`, `113_02` | 3+4=7 | **1** (`cmu111_113`, pregnant+post-pregnant, likely same woman) | 1 bow cycle per clip |
| wave standing (CMU cond.) | `113_27`, `111_37` | 3+2=5 | **1** (same `cmu111_113`) | right hand, wrist ≈ shoulder height |
| wave_hello (CMU cond.) | `141_16` | 2 | 1 (`cmu141`) | walking while waving; `106_16` byte-identical duplicate, excluded |
| bow_transition (ACCAD CC BY 3.0) | `Male2_D7_WalkToBow`, `Male2_D8_BowToReady` | 6+4=10 | 1 (`accadMale2`) | **burned** in step-4 Exam P; never fresh |
| Waving_FW (100STYLE CC BY 4.0, in clean library) | 1 style | in 1,478-section selector library | 1 actor | walking wave; already used in selector-fix/direction runs (burned as exam, usable as library/foil) |

Effective totals: **3 unburned clusters** across bow+wave
(`cmu111_113`, `cmu141`, 100STYLE actor); **bow = 1 cluster, 2 reps**.
Same cluster does both bow and standing wave — good for within-person
discrimination, useless for unseen-person generalisation. No fresh
reserve exists for bow or wave: any "fresh exam" claim is impossible
this round; ceiling is **PARTIAL/diagnostic** before building starts.
CMU derived sections are conditional: local only, never redistributed,
every number carries the licence bound.

## 3. Label purity / phase audit (measured, this handoff)

Whole-clip labels on W=15 sections are **impure**. Measured per section:

**Bow CMU (deep bend, pitch max 90–101°):** of 7 sections — 2 pure
stand (`111_02@0` pitch 9.8→7.5°, head_y 0.308; `113_02@45` pitch
0.7→1.5°), 2 down (`111_02@15` 12→90°, `113_02@0` 2→65°), 1 deep
hold/start-up (`113_02@15` pitch 72–101°, head_y mean −0.061), 2 up
(`111_02@30` 91→5°, `113_02@30` 73→1°). A selector rewarded for
picking "bow" sections can pass by picking standing.

**Bow ACCAD burned (shallow martial bow, pitch max 25–27°):** different
movement from CMU deep bow — pooling them teaches "bow = anything
between 25° and 101°". `D7@0,@15` are pure walking (root speed
0.96/0.93, pitch ≤13°) labelled bow_transition; `D7@75`, `D8@30,@45`
are stand/ready; only `D7@45` down, `D7@60` up, `D8@0` down, `D8@15`
up carry bow phase. **Transition walking pooled as bow is present in
the data as shipped** — the exact failure the task named.

**Wave standing CMU:** raise/hold/lower arc, oscillation small.
`113_27`: @0 raise (rwrist−shoulder −0.35→−0.01), @15 hold-wave
(wrist ≈ shoulder, forearm x-sway amplitude ≈0.02–0.05), @30 pure
stand (wrist down −0.33) labelled wave. First 5 frames frozen padding.
`111_37`: starts already raised, @0/@15 hold-wave, lowering (t35–40)
falls in the dropped remainder. Wrist never goes far above shoulder
(max +0.006); a packet requiring "hand above head/shoulder + margin"
fails the true material.

**Wave_hello `141_16`:** raise t0–5, clearest oscillation t5–23
(forearm x alternating ≈−0.10/−0.03, ~3-frame period), lower t24–27,
stand t28–37 (remainder). But root speed median 0.15, ankle speed
≈0.29: **walking wave**, unlike standing CMU wave. Sections @0 =
raise+wave, @15 = wave+lower. Hello-merge therefore merges a walking
greeting with standing wave and walking `Waving_FW` — root condition
must be declared in the packet (see §4).

**Measurement traps found:**
- Sign-count oscillation is noise: a still left arm scored osc=7
  (`113_27@15`) from tiny jitter; true wave scored oscR=1–2 by x/z
  sign. Oscillation must be **amplitude-gated, forearm-based**
  (wrist−elbow lateral), or it grades noise.
- Absolute level thresholds do not transfer across datasets: upright
  head_y ≈0.31 (CMU) vs ≈0.42 (ACCAD), root_y ≈0.69 vs ≈1.26 —
  height normalisation/skeleton proportions differ. Step-4 predicate
  `head_y_end ≤ 0.30` is dataset-bound. Use pitch angle + within-clip
  deltas, or declared per-clip upright baseline.
- Dropped remainders (clip length mod 15) contain real phases
  (lowering, standing). Annotate full clips first, cut second.
- Bow arms hang/swing (wrist excursion large in down/up sections);
  "arms quiet" wrongness would fail true bow. Foil vs pick-up-box is
  knee/root behaviour, not arm stillness.

## 4. Hello merge semantics (owner ruling, consequences)

1. `hello` becomes an **alias to the greeting-wave packet**. Paraphrase
   convergence hello↔wave is then true by dictionary — **zero language
   evidence**, declared as such (same bound as step-4 paraphrases).
2. Hello leaves the abstain-probe set; probes become dance/sit/fly +
   contradictory ("raise your right arm and keep it down"). Keeping
   hello as a probe after the merge would grade the ruling, not her.
3. Blind owner test must **not** ask hello-vs-wave discrimination —
   indistinguishable by design. Ask wave-vs-bow / wave-vs-stand instead.
4. Packet must declare root condition: standing wave (CMU), walking
   wave (`141_16`, `Waving_FW`), or both. "Both" widens foils
   (conversation gestures, arm swing while walking — the exact false
   positives of direction-selector bow). Owner confirms this choice;
   thresholds remain builder's, unconfirmed (direction run:
   `thresholds_confirmed=False` — keep that honesty).
5. No claim "she understands/can do hello as its own act" is licensed.
   Licensed wording at best: "hello routed to greeting-wave packet by
   owner ruling; wave chunk retrieved/practised under stated bounds."

## 5. Risks carried from prior FAILs (must be designed out, not re-found)

- **Tautological grader** (step-4: selector maximised the predicates
  the end-check tested; hidden labels 0/8 named action; walk predicates
  passed 41% of library). Selector quantity, window, and transform must
  differ from grader's — selector-fix disjointness was name-level only
  (early-half transforms of end-check quantities) and reviewer downgraded
  it. Require a written disjointness table: feature × window × transform
  for selector vs grader, checked by verifier before scoring.
- **Semantic ground truth = phase label, not whole-clip label.**
  Otherwise stand/walk sections pass as bow/wave (§3). Phase annotation
  frozen + hashed before scoring, annotator blind to selector output,
  provenance declared (human/derived — if derived by pitch thresholds,
  those thresholds may not reappear in selector or grader).
- **False bow from gestures/waiting** (direction: bow-arrive answered
  `D3_ConversationGestures`, bow-return `D2_Wait`, grader passed both).
  Bow packet needs knee/root/feet conditions vs crouch/pick-up/gesture,
  and abstention must actually fire: direction tau collapsed to 0.05
  floor, weakest-link cap ties caused gap abstentions on wave/crouch.
  Fix cap (uncapped margin or lexicographic), derive tau from dev
  negatives only, and predeclare a test that tau/gap/gate each fire
  somewhere or abstention claim is gate-only (selector-fix downgrade).
- **Direction vs state** (selector-fix fresh crouch: opposite clip also
  passed — state matched, direction didn't). Bow-down vs bow-return and
  wave raise vs lower are opposite pairs; reversed-time control must
  flip the answer, per word, reported separately (direction dev flip
  bow 0.731 / crouch 0.955 is the pattern to beat honestly, on dev only).
- **Prevalence**: report fraction of library passing grader per word;
  a grader passing >~10% of foils cannot certify retrieval.
- **Burned material**: ACCAD D7/D8, `Waving_FW` exam use, D13/D14,
  Superman/BigSteps etc. stay burned. Re-cutting into new windows does
  not unburn. ACCAD bow may appear only as labelled diagnostic/foil.
- **Source confound**: bow mostly CMU-deep, wave split CMU/100STYLE.
  Selector can learn skeleton/normalisation instead of action. Report
  per-source picks; include same-source foils (CMU stand/curtsey-type
  sections if already on disk — do not download without owner order).

## 6. Concrete build recommendations

**Two arms, separate verdicts, never pooled:**

**Arm S — selector (step 4).** Word ∈ {bow-down, bow-return, wave,
hello(=wave alias), + foils walk/crouch/stand} → packet → choose from
mixed library = existing 1,478 non-CMU sections **plus phase-labelled
bow/wave sections** (CMU conditional bound declared; library inclusion
is what makes EXACT possible, so exam question is retrieval among
foils, not fresh generalisation — say so). Eligibility of sections
must not use the label. Ground truth = frozen phase label of the pick.
Controls: shuffled-word, wrong-word (opposite), reversed-time,
random pick; abstain probes dance/sit/fly/contradictory. Per-word
verdicts, prevalence, per-source breakdown. No fresh-reserve arm —
state fresh bow/wave NOT ESTABLISHED.

**Arm P — practise (step 3).** With 14 clean sections (7 bow + 5 wave
+ 2 wave_hello, several impure) a training claim is not available.
Honest options, pick one in protocol: (a) retention diagnostic —
spacing/direction model (clean-practise2 objective, params ≪ sections)
practised on phase-pure sections only, dose arms vs single-exposure
and shuffled-label, measured on held-out **phase** (e.g. practise
down, probe return) with freeze/mean-label controls, ceiling =
mechanism diagnostic on 1–2 clusters; or (b) watch/practise as library
familiarisation feeding Arm S (retrieval improves after practise
exposure vs before, same exam, declared). Do not reuse
`practise.py` label_of (endpoint leak) or its parameter count.

**Phase annotation first (both arms):** annotate full clips
(still/down/hold/up/still; still/raise/wave/lower/still) in seconds
before cutting; sections inherit phase span; mixed sections tagged
transition and excluded from phase scoring (usable as practise context
only if declared). Suggested phase-pure cores from §3 measurement —
builder re-derives and freezes, does not copy blindly: bow-down
`111_02@15`,`113_02@0`; bow-hold `113_02@15`; bow-return
`111_02@30`,`113_02@30`; wave-hold `113_27@15`,`111_37@0,@15`;
wave_hello `141_16@0,@15` (mixed raise/lower, walking); stand foils
`111_02@0`,`113_02@45`,`113_27@30`. ACCAD sections diagnostic only.

**Packets (owner confirms meaning, not thresholds):** bow-down =
torso pitch increases to owner-confirmed depth range (deep CMU 90°+
vs shallow 25° must be ruled: one packet or two variants), head drops
with torso, knees near-straight, feet planted/root still, stop bowed;
bow-return = reverse, stop upright. Wave = one wrist at/above shoulder
level, elbow below wrist, amplitude-gated forearm lateral oscillation
≥2 cycles, other arm down, torso upright (pitch small — anti-bow foil),
root condition per §4.4. Serving/forbidden joints per packet; grader
serving/forbidden ratio only if disjoint from selector features.

**Reusable code:** `hello_bow_wave/prepare.py:convert` (FK, canonical
17 joints, root kept separate), `direction_selector/selector.py:feats`
pattern (dynamics) + `grader.py:levels` pattern (level contrasts) —
as patterns with new quantities, not copied thresholds;
`purpose_selector_fix/measurer.py` independence pattern; freeze/hash/
selections-before-scoring discipline; skeleton video artefact pattern;
clean library foils + split manifest. **Not reusable:** step-4 selector
score, any tau/threshold value, whole-clip section labels,
`practise.py` model/label, `world.predict`, Record encoding of mocap
without adapter falsifiers.

## 7. Amendments verifier/builder must fold (DO-NOT-SCORE until folded)

- **A1** Claim ceiling predeclared: diagnostic/PARTIAL max; no
  unseen-person, fresh-exam, acting, likeness, or hello-understood claim.
- **A2** Phase annotation frozen+hashed before cutting/scoring; mixed
  sections excluded from phase scoring; stand/walk sections never
  labelled bow/wave. ACCAD bow_transition excluded from positives.
- **A3** Bow depth variant ruled by owner (deep vs shallow) and root
  condition for wave ruled (§4.4); packet meanings owner-confirmed,
  thresholds declared unconfirmed; hello alias + probe-set change
  recorded; `OUTSIDE_LIBRARY`/packet-schema change recorded, not silent.
- **A4** Selector/grader disjointness table (quantity × window ×
  transform) verified before scoring; semantic phase label is primary
  ground truth; grader prevalence per word reported with a predeclared
  prevalence ceiling.
- **A5** Abstention: tau from dev negatives only, cap-tie fix, and a
  predeclared firing test for tau/gap/gate; gate-only abstention
  downgrades the claim automatically.
- **A6** Controls scored, not decorative: shuffled-word, wrong/opposite
  word, reversed-time flip per word, random; opposite pairs
  (bow-down/return, raise/lower) must diverge.
- **A7** Effective N reported as sections/clips/reps/clusters, four
  numbers, per word; per-source picks reported; CMU conditional bound
  on every bow/wave number; burned list named in protocol.
- **A8** Practise arm: params ≪ phase-pure sections, dose counted
  exactly (step-3 miscount lesson), no endpoint-leaking label,
  mean-label + freeze + shuffled controls, retention measured without
  retuning on probed material.
- **A9** Oscillation amplitude-gated forearm measure with still-arm
  noise floor reported; absolute head_y thresholds banned across
  datasets (pitch/delta or declared baseline only).
- **A10** Owner blind test designed hello≠wave-safe (§4.3), burden
  capped, explained before clips; UNJUDGED until spent. Video is
  artefact, never evidence.

Bounds restated: likeness/anatomy UNKNOWN; step-3 unseen-acting FAIL
stands; Q1–Q4 beyond the hello ruling remain owner-pending; no
download, capture, or NC material authorised by this handoff.

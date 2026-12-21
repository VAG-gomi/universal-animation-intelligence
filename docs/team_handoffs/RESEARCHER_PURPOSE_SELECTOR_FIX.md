# RESEARCHER — Purpose selector fix: connection map, fresh reserve, semantic labels, disjoint selector + abstention design

Date: 2026-12-19. Role: researcher only. **Nothing built, run, downloaded,
prepared, or scored for this handoff.** No motion from any reserve clip was
parsed; reserve accounting is from manifests, acquisition logs, filenames,
`Dataset_List.csv` / `Frame_Cuts.csv` descriptions, and the archived licence
page link list only. Library label counts are from the burned practise2
train manifest (labels only).

Inspected (OBSERVED): `examples/purpose_step4/{run.py,packets.json,
results.json,selections.json}`, `docs/PURPOSE_STEP4{,_PROTOCOL}.md`,
`docs/team_handoffs/{RESEARCHER,VERIFIER,REVIEWER}_PURPOSE_STEP4.md`,
`examples/clean_data/{prepare.py,manifest.json,sections.json}`,
`examples/clean_practise2/{run.py (acquire + train-section sections),
split_manifest.json,acquisition_log.json,config.json}`,
`data/external/{accad/*.zip inventories,100style/Dataset_List.csv,
100style/Frame_Cuts.csv,licences/clean_practise2_100style.html}`,
`docs/ONE_CONCEPT.md`.

Evidence labels: OBSERVED = in a file above; INFERRED = my reading of a
label/description/design consequence; UNKNOWN = not established locally.

## 0. Short plain card / bottom line

> The selector did not fail because its thresholds were slightly wrong.
> It maximised the same predicate margins the end-check then tested, so
> Exam C measured "an extreme chunk exists", and it chose the wrong
> action 8/8 times. Fix = selector and end-check must look at different
> measurements, the chooser must be allowed to say "I don't know", and
> the hidden action label + owner eye must be a bar, not a footnote.
> Fresh material still exists (79 untouched 100STYLE styles, 81 untouched
> ACCAD Male2 clips), but exact fresh bow / wave / two-foot-jump /
> raise-right material is now burned or never existed — those words
> cannot be re-examined fresh from clean downloads. Crouch, walk-gait,
> raise-left, hop, duck, victory/taunt-type words can.

Five load-bearing findings:

1. **Tautology is structural, not tuning.** `score()` sums capped
   normalised margins of the packet predicates; `margins()` passes iff
   the same predicates hold (reviewer §2, confirmed in code). Any fix
   that keeps selector objective = end-check predicates — even with
   better thresholds, satisficing instead of maximising, or new windows
   on burned clips — keeps the defect.
2. **Library semantics do not cover the word list.** In the 1,666-section
   train library: bow exact = 0 clips, raise-right exact = 0, jump pure
   = 0 (2 composite clips), wave = 1 stochastic style clip, crouch pure
   = 2 clips, walk pure = 2 clips but walk-family/style gait is abundant.
   A correct chooser must abstain (or packet-only) on bow/raise-right in
   this library; forcing an argmax manufactures wrong actions.
3. **Fresh reserve is real but asymmetric** (§3): 79/100 styles and
   81 Male2 clips untouched per record, yet the four words burned in
   Exam P (bow, jump, raise-right, Morris-wave) have no exact clean
   replacement. Next fresh exam must change words to what reserve
   actually contains, or get owner capture / a new-source ruling.
4. **Disjointness must be designed at measurement level** (§5):
   different features, and preferably different joints and/or time
   halves, with an independent measurer, a semantic-label bar, and
   prevalence/base-rate reporting. Feature-name disjointness alone is
   weak because joints are mechanically coupled — declare that bound.
5. **Abstention is three gates, not dictionary absence** (§6): author
   gate (unknown/contradictory word), chooser gate (no chunk good
   enough / margin over opposite too small / outlier), segment gate
   (no phase-aligned window). Thresholds calibrated on clip-disjoint
   dev, frozen before fresh material is touched; coverage and accuracy
   reported separately so abstain-everything and answer-everything both
   fail.

Owner packet confirmation + blind eye remain absent (verifier K4/B6);
nothing here lifts that. Step3 unseen-acting FAIL and likeness UNKNOWN
stand. This document proposes design options for verifier/owner ruling;
it freezes no bars.

## 1. Connection map — how the pieces actually connect

```
data/external/                         (raw, local/gitignored)
  accad/{Female1,Male1}_bvh.zip        81 + 69 clips
  accad/Male2_bvh.zip                  149 clips (downloaded practise2)
  100style/*.bvh                       23 files on disk (see §3)
  100style/{Dataset_List,Frame_Cuts}.csv   100 styles, 810 files listed
  cmu/*.bvh                            27 files, labels unknown
  licences/*.html                      archived licence/link pages
        |
        v
examples/clean_data/prepare.py         canonical 17 joints, FK,
  convert(): parse BVH -> FK -> root-relative -> /height
  (median head-hips + hips-ankle, WHOLE clip), 15 fps, cap 900
  outputs practise_material.npz (pos + root per clip),
          manifest.json (174 clips), sections.json (1,740 x W15)
        |
        v
examples/clean_practise2/run.py        acquire() + train_stage()
  old_material(): ALL clean_data sections reused; only change =
    13 Male1 clips carved to val_accad (every 5th sorted Male1 clip);
    clean_data val/test splits DO NOT survive (Proud/Depressed/Old/
    Waving/Elated/Male1-mostly become train)
  acquire_100style(): alphabetical unseen FW styles -> 8 F1 + 2 val_style
  acquire_accad_male2(): A/B/C family only (tier F2-A) -> 66 F2 clips;
    D/E/G/Extended/Form never prepared (83 non-primary names logged)
  acquire_cmu(): subjects 01,17 -> F3; 24 -> val_cmu; rejects logged
  outputs prepared_sections.npz  X[2288,15,17,3]  (root DROPPED)
          split_manifest.json    clips + sections with label/subject/split
  train_stage(): 27-param spacing/direction model on train 1,666;
    F1/F2/F3 scored once -> FAIL 1/3, all burned as fresh material
        |
        v
examples/purpose_step4/run.py          imports convert/canonical/download/
  sha_* from clean_practise2/run.py; parse_bvh from src
  library  = practise2 train sections only (1,666; X + split_manifest)
  packets  = packets.json (8 words, 35 predicates, hand dictionary)
  author() = exact-string match word/paraphrase -> packet | None
  feats()  = 21 hand features per 15-frame section
  select() = argmax capped predicate-margin sum, hash tie-break
  arms     = true / shuffled-word / wrong-word / random / mean / freeze
  selections.json hashed -> THEN fresh acquisition (Exam P):
    ACCAD Male2 D7/D8 from on-disk zip; 100STYLE TwoFootJump/
    RaisedRightArm/Morris FW downloaded via licence-page links
  score    = margins() on selected chunks (Exam C) and on one fixed
             15-frame window per fresh clip (Exam P); hidden labels
             read only after selection, for the report
        |
        v
docs/PURPOSE_STEP4.md  FAIL (mechanical, owner UNJUDGED), Exam C 6/8,
                       Exam P 0/5; reviewer strengthens to K4+B6+B7
```

Connection facts that constrain any fix (OBSERVED):

- **Representation:** 17 canon joints (`hips, spine, chest, neck, head,
  l/r_shoulder, l/r_elbow, l/r_wrist, l/r_hip, l/r_knee, l/r_ankle`),
  root-relative, height-normalised over the whole prepared clip
  (non-causal), 15 fps, non-overlapping W=15 sections. No fingers, face,
  gaze, toes, object, or root trajectory in `prepared_sections.npz`
  (root exists in clean_data npz but `old_material()` and practise2
  acquisition keep only `pos`). Consequences: "walk forward" travel,
  "toward viewer", ground contact, and jump height above ground are
  unmeasurable; only gait/ankle-vs-hips proxies exist. Facing rotates
  in x/z, so signed forward claims are unsafe; y-up relations are the
  usable geometry.
- **Library composition (train):** 1,666 sections / 161 clips /
  17 subjects = 100STYLE 10 clips/555 sections (1 actor; 8 FW styles +
  Neutral_FR + Neutral_ID), ACCAD Female1 81/618 + Male1 56/305,
  CMU 14/188 (13 `unknown` + `35_01` walk). Sections are
  pseudo-replication: 100STYLE clips contribute 60 sections each
  (cap 900), ACCAD clips 1–50. Effective N is clips/subjects/styles,
  never sections.
- **Excluded from library, all burned:** val_style 2/60
  (BentForward, BentKnees), val_accad 13/74, val_cmu 1/17, F1 8/120,
  F2 66/277 (Male2 A/B/C), F3 2/74. None may return as fresh exam or
  be threshold-tuned-then-examined; dev/train-library reuse only with
  disclosure (verifier L4).
- **Packet schema vs use:** `packets.json` carries serving/forbidden
  joints, target_relation, timing, stop, wrongness, provenance
  (4 authored: bow-arrive, bow-return, jump, raise-right-arm;
  4 derived-from-dev: crouch, stand-still, walk-gait,
  wave-while-walking), paraphrase, predicates. `run.py` reads only
  `predicates`, `paraphrase`, `opposites`, `abstain_probes` (grep:
  serving/forbidden/target_relation/timing/wrongness/provenance/
  owner_confirmed never consumed). Missing vs verifier §3.1: start
  state, toward-whom, confidence/Unknown. Newborn
  `src/uai/newborn/contracts.py:PurposePacket` (lead_part + 2-D
  target_disp) is a different, avatar-rig packet; purpose_step4 does
  not use it — do not silently merge the two schemas.
- **Capacity actually spent:** 8 words + 8 paraphrases + 6 probes +
  opposites map, 35 predicates over 18 unique features, 21-feature
  extractor, selector scales/clips, and the 1,666-section retrieval
  library (1,274,490 scalars). The library is the capacity that makes
  margin-existence pass; it must be printed beside any future claim.
- **Freeze-order weakness to fix:** hashes prove internal consistency,
  not that packets were never edited after a prior look; `download()`
  returns `cached-existing` if the file is already on disk, so a future
  "acquired after freeze" claim must assert HTTP 200 (as Exam P logs
  show) or pre-hash absence. Derived-from-dev packets have no
  derivation log / named dev split — in-sample tuning on the Exam C
  library is NOT ESTABLISHED either way (reviewer §1).

## 2. What the current selector did, precisely

- `feats(section)`: 21 scalars — head/chest y displacement, head
  horizontal-distance change, head y end/mean, head/ankle/wrist/total
  excursion (summed frame-to-frame joint path), wrist-y relative to
  shoulder (mean/max, per side), right wrist–shoulder distance, ankle
  y rise (min over ankles of max rise) and end displacement, wrist
  oscillation sign-changes (x or z, larger-variance axis), knee y mean.
- `score(features, predicates)`: sum over predicates of
  `clip(margin / max(|threshold|,0.1), -2, +1)`. It rewards exceeding
  thresholds up to the cap; it is not pass-maximising (crouch and
  raise-right-arm have passing chunks in-library — reviewer prevalence
  audit: 27 and 1 — yet both selections failed a predicate because a
  failing chunk outscored every passing one) and it actively rewards
  caricature (bow-arrive selection head_y_end −0.04, head below hips).
- `select(word, pool)`: argmax over all 1,666 chunks, always answers.
  No abstention, no margin-over-opposite, no typicality bound.
  Coverage B4 was hardcoded `len(WORDS)`.
- End-check `margins()`: all predicates true on the same features.
  Shuffled/wrong arms optimise packet A and are scored on packet B, so
  0/8 + 0/8 is near-guaranteed construction, not semantic evidence.
  Reviewer prevalence (burned train): walk-gait predicates pass
  687/1666 (41%), stand-still 225, wave 142, jump 67, crouch 27,
  bow-return 11, bow-arrive 9, raise-right-arm 1 (a CMU `unknown`).
- Hidden labels of true selections (revealed after, never input):
  bow-arrive=`B21_PutDownBoxToWalk`, bow-return=`A5_PickUpBox`,
  jump=`C04_RunToWalk1`, wave=`C10_RunBackwardsStopRunForward`,
  walk-gait=`B21_S2_PutDownBoxToWalk`, stand-still=`A07_Crouch`,
  crouch=`A10_LieToCrouch` (failed predicate), raise-right-arm=
  `D3_ConversationGestures` (failed predicate). **0/8 is the named
  action.** Predicate-pass ≠ purpose identity, demonstrated.
- Exam P: one fixed window per fresh clip (D7 last-15, D8 first-15,
  100STYLE middle-15 of a 900-frame cap). All 5 failed; wrong-word also
  failed 3/3, so zero discrimination. Failure is packet × window
  inseparable (phase misalignment shown in margins: D7 window already
  upright, D8 window still dropping; jump ankle rise 0.078 vs 0.10;
  raise wrist mean −0.119 vs −0.10; Morris oscillation 1 vs 2).
  **These five clips are burned: their numeric margins must not be
  used to retune thresholds** (e.g. lowering jump rise to 0.07 would
  be tuning on the exam). The qualitative lesson — fixed edge/middle
  windows assume phase alignment that transition/periodic clips do
  not have — is the only reusable output.

## 3. Fresh reserve — what exists untouched, what is burned

"Untouched/pristine" below means: motion unprepared, uninspected,
unscored per the local record; filenames/labels/descriptions visible
(selection by label is therefore label-informed, disclosed). If any
builder has plotted/parsed reserve motion beyond the logs, it is
burned and this accounting must be corrected before use.

### 3a. ACCAD (CC BY 3.0, Ohio State) — subjects exhausted, actions remain

| Subject | Zip clips | Status |
|---|---:|---|
| Female1 | 81 | All train (clean_data train → practise2 train). Burned. |
| Male1 | 69 | 56 train + 13 val_accad carve. Burned. |
| Male2 | 149 | 66 A/B/C = F2 burned; 83 non-primary; minus D7/D8 burned in Exam P = **81 untouched** |

Male2 is a *seen* subject (F2); reserve clips are unseen-action only.
No other ACCAD BVH subjects exist in the local record; unseen-subject
material is exhausted without own capture (Q3) or a new ruling.
Single "Figure" clips on the archived ACCAD page (Dog Walk,
Handspring, Quick Walk, Spring/sprint, Swagger — prior researcher
inventory) are not downloaded, subject UNKNOWN; not counted as reserve
and not recommended for purpose words.

The 81 untouched Male2 clips (from `acquisition_log.json`
`f2_nonprimary_names`, minus `D7_WalkToBow`, `D8_BowToReady`):

- **D (15):** D1_StandToReady, D2_WalkToReady, D3_RunToReady,
  D4_ReadyToRelax, D5_ReadyToWalkAway, D6_ReadyToRun, D9_Victory1,
  D10_Victory2, D9_WarmUpToReadyToWarmUp, D11_ReadyToTaunt1ToReady,
  D12_ReadyToTaunt1ToReady, D13_CrouchToReady, D14_ReadyToCrouch,
  D15_SwitchStance, D16_SwitchStanceMore.
  Purpose value: D13/D14 is the strongest fresh opposite pair in the
  whole reserve (same parts, opposite target: crouch↔ready);
  D2/D5 walk transitions; D1/D4 stand/relax; D9/D10 victory and
  D11/D12 taunt are authored-meaning words (semantics UNKNOWN until
  owner defines expected body state — do not invent from the label).
- **E (38, martial):** jab/hook/cross/block/dodge/duck/advance/retreat/
  bounce families (E1_JabLeft … E22_DuckRight, full list in
  acquisition log). Purpose value: E21/E22 Duck (crouch-like),
  E3/E4/E7 Advance vs E5/E6 Retreat (direction pair, root-relative
  bound), E8_Bounce (jump-adjacent, not two-foot jump), blocks
  (raise-arm-adjacent). Mostly a later-exam reserve; do not spend
  casually.
- **G (21, kicks/capoeira):** G1_SidekickLeadingLeft …
  G20_ReverseSpinCrescentRight, G7_Capoeira. Kick words only; keep
  reserved.
- **C short rejects (3):** C3_Run, C12_RunTurnLeft45, C22_RunWithBox.
  Caveat: these were qualification-parsed in practise2 (frame counts
  computed, <30 frames_out) — metadata-inspected, not pristine in the
  strict sense, and too short. Exclude from fresh exams.
- **Extended_1/2/3, Form_1 (4):** label semantics UNKNOWN. Exclude
  until semantics are established without inspecting motion.

Tier note (OBSERVED in code): practise2 tier F2-A succeeded on A/B/C,
so D/E/G/Extended/Form were never qualification-parsed. That is what
keeps them untouched; any exploratory parse before a frozen protocol
burns the clip.

### 3b. 100STYLE (CC BY 4.0, Ian Mason) — 79 styles untouched

100 styles total, 1 actor. Burned styles = **21**:

- practise2 train (8): ArmsFolded, Depressed, Elated, March, Neutral,
  Old, Proud, Waving (Neutral also FR/ID files);
- practise2 val_style (2): BentForward, BentKnees;
- practise2 F1 (8): Aeroplane, Akimbo, Angry, ArmsAboveHead,
  ArmsBehindBack, ArmsBySide, Balance, BeatChest;
- purpose Exam P (3): Morris, RaisedRightArm, TwoFootJump (FW files
  downloaded and scored — whole styles burned for fresh purposes).

**Unused styles = 79** (never downloaded; descriptions visible in
`Dataset_List.csv`):

BigSteps, BouncyLeft, BouncyRight, Cat, Chicken, CrossOver, Crouched,
CrowdAvoidance, Dinosaur, DragLeftLeg, DragRightLeg, Drunk, DuckFoot,
FairySteps, Flapping, FlickLegs, Followed, GracefulArms,
HandsBetweenLegs, HandsInPockets, Heavyset, HighKnees, InTheDark,
KarateChop, Kick, LawnMower, LeanBack, LeanLeft, LeanRight, LeftHop,
LegsApart, LimpLeft, LimpRight, LookUp, Lunge, Monk, OnHeels,
OnPhoneLeft, OnPhoneRight, OnToesBentForward, OnToesCrouched,
PendulumHands, Penguin, PigeonToed, Punch, Quail, RaisedLeftArm,
RightHop, Roadrunner, Robot, Rocket, Rushed, ShieldedLeft,
ShieldedRight, Skip, SlideFeet, SpinAntiClock, SpinClock, Star,
StartStop, Stiff, Strutting, Superman, Swat, Sweep, Swimming,
SwingArmsRound, SwingShoulders, Teapot, Tiptoe, TogetherStep,
WalkingStickLeft, WalkingStickRight, WhirlArms, WideLegs, WiggleHips,
WildArms, WildLegs, Zombie.

File accounting (OBSERVED): `Frame_Cuts.csv` lists 810 movement files
(BR/BW/FR/FW/ID/SR/SW/TR1 ×100, TR2 ×8, TR3 ×2); archived licence page
carries 810 BVH links (counted); 23 files on disk; 787 not downloaded
= 642 unseen-style files + 145 burned-style/unseen-movement files.
The 145 are **contaminated** (style seen; e.g. `Waving_ID`,
`Morris_ID`, `TwoFootJump_ID`, `RaisedRightArm_ID`) — usable as dev
with disclosure, never called pristine/fresh. Movement-code expansions
(FW=forward walk etc.) are INFERRED from practise2 usage; **ID's
meaning is UNKNOWN locally** — verify on the official page at
acquisition before relying on ID as stationary/idle (this matters for
any standing-hello design).

Purpose-relevant unused styles (description OBSERVED in Dataset_List):

| Style | Description | Purpose reading (INFERRED) |
|---|---|---|
| RaisedLeftArm | Raise left arm perpendicular to body | Exact raise-left; side-opposite of burned raise-right |
| Superman | Right arm raised like superman flying | Raise-right proxy, not neutral raise |
| Teapot | One arm on hip other arm raised | Raise proxy, side UNKNOWN |
| ShieldedRight / Left | Squat down, arm raised in block above head | Crouch+raise compound |
| Crouched / OnToesCrouched | Squat slightly and bend back (+tiptoes) | Crouch-style (locomotion confound) |
| PendulumHands | Squat slightly, swing hands freely | Crouch near-miss |
| Monk | Hands interlocked, head slightly bowed | Bow near-miss/negative, not bow action |
| HandsBetweenLegs / OnToesBentForward / Rocket | Bent back / bent forward variants | Trunk-flexion near-misses, not bow |
| LeftHop / RightHop | Hop on left/right foot | Hop words, not two-foot jump |
| BouncyLeft / Right, Skip, HighKnees | Spring off foot / skipping / knees high | Jump-adjacent negatives |
| GracefulArms, Swimming, SwingArmsRound, WhirlArms, WildArms, Flapping, KarateChop | Various arm swings | Wave-adjacent negatives, none is wave |
| LookUp | Tilt head to look at ceiling | Look-up word (opposite of bowed head) |
| LeanLeft / LeanRight | **Descriptions swapped:** LeanLeft = "tilted right", LeanRight = "tilted left" | Trap: packet must follow owner meaning/measured motion, never filename |

All FW styles share the locomotion confound: style is the variable,
walking is constant. Claim ceiling is unseen-style, same actor.

### 3c. Excluded sources

- **CMU:** 27 files on disk, 17 in practise2 manifest, 11 short
  candidates qualification-rejected (frame counts checked), labels
  `unknown` except `35_01` walk, conditional licence/mirror
  provenance. Not purpose reserve (no label, no word), derived data
  never redistributed.
- **AIST++:** quarantined, metadata only, no motion. Excluded.
- **NC / Mixamo:** excluded by Q1/Q2.

### 3d. Per-word fresh availability — the hard bound

| Word | Exact fresh material left? | Nearest reserve |
|---|---|---|
| bow (arrive/return) | **No.** D7/D8 burned; no other bow label | Monk (near-miss), bent-forward styles; own capture needed |
| wave-while-walking | **No exact.** Morris + Waving burned | Arm-swing styles as negatives only |
| hello (standing) | **No.** Never existed | Own capture (Q3); ID meaning UNKNOWN |
| jump (two-foot) | **No exact.** TwoFootJump burned | Left/RightHop, Bouncy, Skip, E8_Bounce — different words |
| raise-right-arm | **No exact.** RaisedRightArm burned | Superman, Teapot, ShieldedRight proxies; RaisedLeftArm exact for raise-left |
| walk-gait | Yes, abundant | Unused FW styles, D2/D5, E advance/retreat |
| crouch | Yes, strong | D13/D14 opposite pair, Crouched, E21/E22 Duck |
| stand/relax/ready | Yes | D1/D4, D15/D16 stance |
| victory/taunt | Yes, meaning authored | D9/D10, D11/D12 (owner must define body state) |
| dance/sit/fly | No | Abstain probes only |

Consequence: a next fresh exam that re-asks bow/jump/raise-right/wave
as fresh words would either rescore burned clips (kill) or silently
substitute proxy semantics (kill). Honest options: (a) fresh exam on
reserve-supported words (crouch pair, walk-gait, raise-left, hop,
stand/relax, look-up, duck) + bow/wave/jump/raise-right as
library-abstention or packet-only checks; (b) owner capture for
bow/hello/jump/raise; (c) new clean source under a fresh ruling.
Verifier/owner must choose before any acquisition.

## 4. Semantic label mapping — library clips per word

Tiers (apply in order; a clip gets the strongest tier it earns, and
section-level truth is weaker than clip-level truth for composites
and stochastic styles):

- **GOLD** — clip label is the action itself (pure clip).
- **COMPOSITE** — label contains the action as one phase of a
  transition (e.g. `WalkToCrouch`); some sections contain it, others
  do not. Weak supervision; never count all its sections as positives.
- **STYLE** — 100STYLE style label; movement code is separate, style
  is performed while locomoting (FW/FR) unless ID (meaning UNKNOWN).
- **NEAR-MISS** — semantically adjacent action that a correct selector
  must reject for this word (hard negative).
- **UNKNOWN** — CMU `unknown` (185 train sections) and unlabelled
  material; cannot ground any word, must be excluded from semantic
  scoring or reported as its own tier (the sole raise-right predicate
  passer was CMU unknown — exactly the failure this tier prevents).

Counts below are train library only, clips/sections, subjects in
brackets. Sections are pseudo-replication; clips decide.

### bow-arrive / bow-return
- GOLD: **0 clips / 0 sections.** No bow label in library.
- NEAR-MISS (trunk flexion, must reject as bow): box family
  PickUpBox/LiftBox/PutDownBoxToWalk/WalkToPickUpBox/RunToPickUpBox/
  PutDownBoxToRun = 14 clips/80 sections [Female1, Male1] — object
  purpose, knee bend, walking phases; `Depressed_FW` 1/60 ("head
  bowed" posture while walking, STYLE); `Old_FW` 1/60 (hunchbacked
  slow walk, STYLE). `BentForward_FW` is val_style, not library.
- Implication: chooser must abstain on bow in this library (or
  packet-only Exam P on fresh material — now exhausted, §3d). Any
  library chunk served for bow is semantically wrong by construction,
  however well it matches head-drop predicates. Box clips are the
  hard-negative set for bow predicates.

### wave-while-walking
- STYLE: `Waving_FW` 1 clip/60 sections [actor1], description
  "Waving at somebody else at random", Stochastic=Yes. Section-level
  gold is UNKNOWN: many 15-frame sections may contain no wave.
  Burned-train section annotation (owner/dev) would be needed before
  Waving sections can serve as positives; clip-level "contains wave
  somewhere" is the strongest honest label.
- NEAR-MISS: `Elated_FW` (swing arms with spring), `March_FW`/
  `Proud_FW` (arm swing), `D3_ConversationGestures` 1/50 [Female1],
  `A03_Swing`/`A3_SwingArms` 3 clips/27 sections. None is wave.
- Implication: wave is servable only as declared wave-while-walking
  with weak section labels; standing hello must abstain. Fresh exact
  wave is exhausted (§3d).

### walk-gait
- GOLD: `Female1_B03_Walk1` 7 + `Male1_B3_Walk` 6 = 2 clips/13
  sections; CMU `35_01` walk 1/3 (conditional, keep separate).
- COMPOSITE: ACCAD walk-substring total 57 clips/392 sections
  [Female1, Male1] — includes turns, backwards, stand↔walk,
  walk↔crouch/skip/hop/leap, walk-with/put-down-box, run↔walk.
  Only the gait-phase sections are walk-gait positives.
- STYLE: 8 FW styles ×60 = 480 sections are walking-in-a-style;
  `Neutral_FW` 1/60 is the cleanest gait reference; `Neutral_FR`
  (running) and `March_FW` (high knees) are near-misses;
  `Neutral_ID` 1/15 meaning UNKNOWN.
- NEAR-MISS: run family (46 clips/140 sections substring, incl.
  `B16_WalkTrunChange` typo), skip/hop/leap 15/70, sidestep
  B22/B23/C24/C25, crawl 4 clips/68 sections.
- Implication: walk-gait is the easy word (41% predicate prevalence).
  It cannot carry a purpose claim; it needs hard negatives
  (run/skip/march/backwards/sidestep) and a magnitude/phase bar, and
  must be renamed gait-only in every claim (root dropped).

### crouch
- GOLD: `Female1_A07_Crouch` 5 + `Male1_A7_Crouch` 6 = 2/11.
- COMPOSITE: crouch-substring total 14 clips/71 sections
  (CrouchToLie, LieToCrouch, WalkToCrouch, CrouchToWalk,
  RunToCrouch, CrouchToRun ×2 subjects).
- NEAR-MISS: lie/crawl family 9 clips/97 sections (head low, wrong
  purpose), box pick-up (low trunk, object), `BentKnees_FW`
  (val, not library).
- Implication: best-supported transition word in library; fresh
  D13/D14 pair + Crouched style make crouch the natural next-exam
  core word. End-check must separate crouch (knees bent, head up-ish,
  hips low) from bow/box (trunk pitched, head down) and lie/crawl.

### raise-right-arm (and raise-left)
- GOLD: **0 clips.** No raise-arm label in library, either side.
- Partial/STYLE proxies (none gold): `Waving_FW` (arm up sometimes,
  side/timing stochastic), `Elated_FW`, `D3_ConversationGestures`,
  SwingArms family. F1 `ArmsAboveHead`/`Aeroplane`/`Balance` are
  burned exam material, not library.
- Implication: chooser must abstain on raise-right in this library.
  Fresh exact material exists only for raise-left (`RaisedLeftArm`);
  a side-swap control (raise-left packet must reject right-arm
  proxies and vice versa) is available if the word list changes
  honestly to raise-left.

### jump
- GOLD: **0 pure clips.**
- COMPOSITE: `Female1_C20_RunToJumpToWalk` 4 + `Male1_C20_Run2Jump2Walk`
  3 = 2 clips/7 sections; jump phase is a fraction of each clip.
- NEAR-MISS: hop/leap/skip 15 clips/70 sections, run family,
  `D6_CartWheel` 1/4. Hop (one foot) ≠ jump (both feet) — the packet
  wrongness field already says so; selector features must encode
  both-ankles-together, not just ankle rise (running also rises).
- Implication: library jump serving is weak-composite at best;
  abstention or composite-tier reporting required. Fresh two-foot
  jump exhausted; hop is a different, available word.

### stand-still (context word)
- GOLD: `A01_Stand` 3 + `A1_Stand` 6 = 2/9; `D2_Wait` 1/38
  [Female1] is duration-stand purpose; stand-substring composites
  19 clips/108 sections. A still section of `A07_Crouch` passing
  stand-still predicates (as selected) shows stillness ≠ standing:
  end-check needs upright-head/hip-height relation, not only low
  excursion.

## 5. Selector design options — selector features disjoint from end-check

### 5.0 Principles (any option must satisfy all)

1. **Disjoint measurements:** selector feature set S and end-check
   feature set E share no scalar; preferably also disjoint in joints
   and/or time window. Publish the S/E partition per word in the
   protocol, hashed before fresh acquisition.
2. **Independent measurer:** end-check code does not import selector
   feature/score code (verifier Exam P already required this; Exam C
   must too). Different author/agent for measurer is stronger.
3. **Semantic bar:** hidden-label tier (GOLD/COMPOSITE/STYLE/
   NEAR-MISS/UNKNOWN, §4) reported per selection and gated; owner
   blind ID gated. Predicate-pass on a NEAR-MISS/UNKNOWN chunk is a
   fail, not a pass.
4. **No caricature reward:** selector score is target-band /
   direction-cosine with excess penalised, never unbounded margin
   maximisation. Magnitude ratio [0.5,1.5]-style bound lives in
   end-check (verifier B2) on E-features.
5. **Prevalence + controls:** report % of library passing end-check,
   % of selector top-k in each semantic tier, random/mean/freeze/
   shuffled/wrong arms under identical S/E. Easy words (walk) cannot
   subsidise core words; per-word reporting, no pooling.
6. **Dev/exam separation:** thresholds/prototypes tuned only on a
   named clip-disjoint dev split (e.g. Female1 dev → Male1+100STYLE
   selection, rotated), never on the exam library selections or fresh
   clips. Derived-from-dev packets need a derivation log naming the
   dev clips.
7. **Declared track:** Track H (hand dictionary, owner-confirmed
   meanings first) vs Track L (learned from labelled pairs, filename
   labels = supervision, declared). Mixing = kill (verifier K3).
   Options C/F below are Track L by construction.
8. **Correlation bound declared:** disjoint features on coupled joints
   are not independent evidence; S/E disjointness removes the
   tautology, not all correlation. Semantic + owner bars carry the
   remaining weight.

### 5.1 Options compared

**A. Split-half time (selector early, end-check late).**
Selector sees frames 0–7 (trajectory direction/order), end-check sees
frames 8–14 (end pose/stop relation), or odd/even frames for periodic
words. Pros: same joints allowed, simple, phase-honest for transitions
(bow-arrive, crouch, stand↔walk). Cons: halves are autocorrelated;
periodic words (wave/walk) leak phase; 15 frames is short (halves of
7–8 frames at 15 fps). Verdict: useful component, insufficient alone.

**B. Split-joint / serving-vs-witness.**
Selector uses serving-joint trajectory shape (normalised direction,
order, phase); end-check uses witness relations (head-vs-hips end
pose, forbidden-joint quietness, opposite-side stillness, ankle
separation). Pros: directly encodes serving/forbidden packet fields
that run.py ignored. Cons: mechanical coupling (chest pitch moves
head); needs per-word joint partition care. Verdict: strong component,
pair with A or D.

**C. Prototype retrieval from clip-disjoint dev (Track L).**
Word prototype = mean/median selector-feature vector over GOLD/
COMPOSITE dev clips of that word (dev subjects/clips disjoint from
selection pool, cross-fitted by subject); selector = cosine/band
distance to prototype; end-check = packet predicates (E-features) +
semantic tier + owner. Pros: selector never sees end-check predicates;
typicality built in (anti-caricature). Cons: no prototype exists for
bow/raise (correctly abstains), jump/wave prototypes are
composite/stochastic-weak; filename-label supervision must be
declared; prototype capacity counted. Verdict: best option for
crouch/walk/stand where dev gold exists.

**D. Two-view feature partition (coarse selector, strict end-check).**
Selector: sign/order/phase features only — direction signs of serving
joints, monotonicity, zero-crossing counts, inter-ankle phase,
relative timing of extrema. End-check: magnitude/end-pose/forbidden
predicates with absolute thresholds + magnitude ratio + stop relation.
No shared scalar. Pros: smallest change from current packets; selector
cannot caricature because it has no magnitude to maximise; end-check
keeps verifier B2 shape. Cons: sign features are correlated with
magnitude predicates; thresholds still need dev calibration.
Verdict: recommended base design (with B's joint partition).

**E. Satisficing / nearest-to-band on same predicates.**
Replace margin-max with distance-to-target-band + typicality prior.
Pros: fixes caricature and the crouch/raise pass-maximising failure.
Cons: **still tautological if end-check tests the same predicates.**
Verdict: reject as sole fix; acceptable only if end-check is purely
semantic/owner (then declare Exam C as semantic, not predicate).

**F. Learned classifier selector (Track L).**
Train P(word | chunk) on labelled train clips, clip/subject-disjoint
validation, calibrated abstention; end-check as in C. Pros: strongest
selector where labels exist. Cons: tiny per-class clip counts
(crouch gold 2, jump composite 2, wave style 1, bow/raise 0),
composite label noise, capacity/overfit risk, imported-embedding
trap. Verdict: premature at current label counts; revisit after
owner capture / section annotation. Do not let a classifier's
confidence substitute for the semantic bar.

**G. Segment/phase selector for fresh clips (Exam P repair).**
Selector chooses the window inside a whole fresh clip by a frozen
phase rule on S-features (e.g. serving-joint extremum anchors window
centre; or fixed quantile grid); end-check evaluates E-features on
that window; wrong-word arm gets identical search budget; multiplicity
(number of candidate windows) predeclared and reported. Pros: fixes
fixed-window phase misalignment honestly. Cons: window search is
selection — whole clip burns once searched; search budget is capacity.
Verdict: required for any future Exam P; never apply to burned
D7/D8/TwoFootJump/RaisedRightArm/Morris.

### 5.2 Recommended hybrid (for verifier to freeze, not frozen here)

**D + B + A where applicable, C for words with dev gold, G for fresh
clips, semantic + owner bars always.** Illustrative S/E partition
(features named generically; exact scalars/thresholds are builder/
verifier work on dev only):

| Word | Selector S (sign/order/phase, serving joints, early half) | End-check E (magnitude/end-pose/forbidden, witness joints, late half) |
|---|---|---|
| bow-arrive | chest/neck pitch direction sign + monotonic down-order, frames 0–7 | head-vs-hips end relation + ankle quietness + magnitude ratio, frames 8–14; library: abstain (no gold) |
| crouch | knee-flexion order + hip-drop sign, early | head-height band + knee/hip relation + not-lie/crawl witness, late |
| walk-gait | inter-ankle phase alternation + cycle count | ankle excursion band + head upright + not-run magnitude cap |
| wave-while-walking | wrist oscillation sign-changes + phase vs steps, first half | wrist-above-shoulder relation + gait continues, second half |
| raise-left/right | wrist rise order + side sign | wrist-shoulder height relation held + opposite wrist down + oscillation absent |
| jump/hop | both-ankle (jump) vs one-ankle (hop) rise synchrony sign | ankle rise magnitude band + landing return + head relation |
| stand-still | excursion order/flatness sign pattern | upright head/hip relation + total excursion cap (still crouch must fail) |

Rules: S and E share no scalar; end-check measurer independently
implemented; selector score band-shaped; top-1 plus runner-up margin
reported; semantic tier of every arm's selection reported; prevalence
of E-pass in library reported per word.

## 6. Abstention design

Three gates, each with named reason codes; abstention is a first-class
output (`Unknown(reason)`), counted in coverage, never hidden.

**Gate 1 — Author (word → packet | Unknown).**
- Unknown word / outside-library (hello, dance, sit, fly): abstain.
  Track H: novel paraphrase abstains too — correct behaviour, zero
  generalisation claim; paraphrase convergence may only be claimed
  for owner-confirmed mappings frozen before generation, or under
  Track L with held-out paraphrases absent from any dictionary
  (grep-audited, verifier L2/L5).
- Contradiction detection by packet conflict, not string absence:
  e.g. "raise right arm and keep it down" = serving direction vs
  stop relation conflict; "wave hello standing still" = wave packet
  requires gait, prompt forbids locomotion → abstain or declared
  partial packet, frozen in advance. A keyword matcher must not
  accept near-misses ("dance a little", "bow and return" if
  composition undeclared).
- Owner confirmation of packet meanings in plain words before
  generation (Track H); hardcoded confirmation = kill.

**Gate 2 — Chooser (packet + library → chunk | Unknown).**
Abstain if any holds (thresholds τ, δ frozen from dev, §6.1):
- best selector score < τ_word (no chunk serves the packet);
- margin best-vs-opposite-word best < δ (word does not separate);
- best chunk is a typicality outlier vs dev distribution for the word
  (caricature guard);
- forbidden-joint motion in selector view exceeds frozen bound;
- semantic coverage absent by design (bow/raise-right in current
  library): predeclared abstain, counts against coverage, packet may
  still be scored packet-only on fresh material where it exists.
Coverage bar (≥6/8-style) and probe bar together prevent
abstain-everything and answer-everything degenerate wins. Report
answered/abstained per word with reason; accuracy conditioned on
answered, coverage unconditional — never pooled into one number.

**Gate 3 — Segment (fresh clip → window | Unknown).**
Phase rule (option G) finds no window meeting frozen anchor criteria
→ abstain on that clip/word, denominator shrinks visibly, no
substitute clip, no window-rule edit after seeing output.

### 6.1 Calibration without burning the exam
- Calibrate τ/δ/typicality on clip-disjoint dev: e.g. leave-one-
  subject-out over Female1/Male1/actor1 for words with gold/composite
  dev clips; wrong-word and NEAR-MISS clips as false-accept set.
  Predeclare target false-accept rate on near-misses; freeze τ/δ;
  report dev calibration table in protocol.
- Words without dev gold (bow, raise) get no calibrated τ — chooser
  abstention is predeclared, not tuned. Authored thresholds from
  plain-English meaning are allowed only if frozen before fresh
  motion is touched and never adjusted to burned Exam P margins.
- Probes frozen and hashed: hello, dance, sit, fly, standing-wave,
  contradictory raise, side-swap raise, compositional unseen
  (e.g. crouch-and-wave if undeclared). Probe list absent from
  dictionary/training (grep audit).

## 7. Fresh-exam sketch the reserve can actually support

Proposal only; verifier freezes bars, owner confirms meanings and
blind burden (≤12 clips, one sitting, stop rule first) before any
acquisition/extraction. Selections hashed before scoring; fresh
downloads assert HTTP 200 / not cached; whole searched clip burns.

- **Core opposite pair:** ACCAD Male2 D13_CrouchToReady vs
  D14_ReadyToCrouch (crouch-arrive / crouch-return), segment rule G.
- **Walk-gait + hard negatives:** one unused FW style as gait target
  only if style confound declared, or D2_WalkToReady/D5_ReadyToWalkAway
  transitions; negatives from burned library arms, not fresh spend.
- **Raise-left + side control:** RaisedLeftArm_FW fresh; raise-right
  packet must fail/abstain on it; Superman/Teapot held in reserve
  unless needed as proxies with declared semantics.
- **Crouch-style / duck:** Crouched_FW or E21/E22 Duck — pick one,
  keep the other reserved.
- **Look-up vs bowed-head negative:** LookUp_FW fresh; Monk_FW as
  bow near-miss that bow packet must reject/abstain on (bow itself
  packet-only/abstain — no fresh bow claim).
- **Hop (renamed honestly):** LeftHop or RightHop FW as hop word;
  jump packet must not claim it as two-foot jump.
- **Abstain probes:** hello/dance/sit + contradictory/standing-wave
  phrases (Gate 1) and bow/raise-right library chooser abstention
  (Gate 2).
- **Keep reserved:** all E/G except any single duck clip spent,
  D9–D12 victory/taunt until owner defines meanings, 70+ unused
  styles, all non-FW movements of unused styles.

Arms per word: true / shuffled / wrong-opposite / random / mean /
freeze, identical S/E and search budget; nearest-label oracle
diagnostic only. Bars per verifier shape: B1 packet integrity +
opposite divergence (serving/direction sign, all pairs incl.
raise-left↔right), B2 disjoint end-check + semantic tier, B3 controls
fail, B4 coverage, B5 abstention, B6 owner blind, B7 fresh packet
prediction with segment rule, B8 capacity/prevalence/bounds.

## 8. Bounds, kills, and decisions needed

- Do not rescore/retune on D7/D8, TwoFootJump, RaisedRightArm, Morris,
  F1/F2/F3/val, or purpose selections. Burned margins inform design
  qualitatively only.
- Do not call burned-style/unseen-movement files, CMU rejects, or
  Male2 C-rejects pristine. Do not parse reserve motion to "check"
  semantics (Extended/Form, Victory/Taunt, ID movement) before a
  frozen protocol — inspection burns.
- Claim ceiling unchanged: executable word→packet→chunk interface
  (Track H) or declared-label learned mapping (Track L); not learned
  language, purpose understood, acting, likeness/anatomy (UNKNOWN),
  or avatar transfer. Walk = gait, wave = while-walking.
- Attribution travels: 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0
  Ohio State; CMU conditional if any CMU chunk remains in library
  (recommend excluding CMU `unknown` from purpose library entirely —
  it supplied the sole raise passer and cannot be semantically
  scored; if kept, UNKNOWN tier + conditional bound in every claim).
- Decisions for owner/verifier before building: (1) Track H vs L;
  (2) word list the reserve supports vs owner capture for
  bow/hello/jump/raise-right; (3) hello strict vs wave-equivalent;
  (4) packet meanings confirmed in plain words; (5) blind burden cap;
  (6) CMU in/out of library; (7) ID-movement verification route if
  stationary words are wanted.

## Appendix — reserve lists for protocol drafting

Male2 untouched 81: D1_StandToReady, D2_WalkToReady, D3_RunToReady,
D4_ReadyToRelax, D5_ReadyToWalkAway, D6_ReadyToRun, D9_Victory1,
D10_Victory2, D9_WarmUpToReadyToWarmUp, D11_ReadyToTaunt1ToReady,
D12_ReadyToTaunt1ToReady, D13_CrouchToReady, D14_ReadyToCrouch,
D15_SwitchStance, D16_SwitchStanceMore; E-family 38 and G-family 21
as listed in `examples/clean_practise2/acquisition_log.json`
(`f2_nonprimary_names`); C3_Run, C12_RunTurnLeft45, C22_RunWithBox
(qualification-inspected, exclude); Extended_1/2/3, Form_1 (semantics
UNKNOWN, exclude). Burned from that list: D7_WalkToBow, D8_BowToReady.

100STYLE unused 79 styles: listed in §3b. Burned 21 styles listed in
§3b; 145 burned-style/unseen-movement files contaminated, 642
unseen-style files untouched per record.

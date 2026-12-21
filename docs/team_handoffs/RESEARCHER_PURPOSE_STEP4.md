# RESEARCHER — Step 4 Purpose/Language: label inventory, burned vs pristine, smallest fresh exam

Date: 2026-12-19. Role: researcher only. No code/results edited.
Sources inspected (OBSERVED): `examples/clean_data/manifest.json` +
`sections.json` (174 clips / 1,740 sections), `examples/clean_practise2/
split_manifest.json` + `acquisition_log.json` (253 clips / 2,288 sections),
`docs/ONE_CONCEPT.md`, `docs/CLEAN_DATA.md`, `docs/CLEAN_PRACTISE2.md`,
`docs/AI_ENGINEERING_ORDER.md` Step 4, local `Dataset_List.csv` /
`Frame_Cuts.csv` (100STYLE), ACCAD licence page archive, newborn
`contracts.py` PurposePacket. No motion data was parsed for this inventory;
counts are from manifests/filenames/descriptions only.

Evidence labels: OBSERVED = in a manifest/log/doc above; INFERRED = my
reading of a label/description; UNKNOWN = not established locally.

## 0. Short card

> Clean labels can test purpose, but not every owner word.
> Wave/walk/stand/crouch/look: burned examples exist to learn from.
> Bow: only 2 pristine clips (ACCAD Male2, already downloaded, never used).
> Hello / sit / dance: NO clean label anywhere — abstain probes, or own capture.
> Smallest fresh exam: 12 pristine ACCAD Male2 "D" clips + 6 unseen
> 100STYLE styles. No CMU (labels unknown, conditional), no AIST (quarantined).

## 1. What the labels actually are (do not conflate)

| Dataset | Licence (Q1/Q2) | Label meaning | Subjects | Joints |
|---|---|---|---|---|
| 100STYLE | CC BY 4.0, credit Ian Mason | **Style** (Waving, Proud…), movement code is separate (FW/FR/ID/…) | 1 actor (`actor1`) | 17 canon |
| ACCAD | CC BY 3.0, credit ACCAD/Ohio State | **Action** (A1_Stand, B3_Walk, D7_WalkToBow…) | Female1, Male1, Male2 | 17 canon |
| CMU | Conditional free-use, no resale/redistribution, mirror provenance | **`unknown`** for 16/17 clips (only `35_01` = walk) | 17 subjects, 1 clip each | 17 canon |
| AIST++ | QUARANTINED (licence conflict) | — | — | excluded, metadata only |

Canon 17 joints (OBSERVED, both manifests):
`hips, spine, chest, neck, head, l_shoulder, l_elbow, l_wrist, r_shoulder,
r_elbow, r_wrist, l_hip, l_knee, l_ankle, r_hip, r_knee, r_ankle`.
No fingers, face, gaze, or toes. Coordinates root-relative,
height-normalised (median head–hips + hips–ankle), 15 fps, W=15 sections;
root trajectory saved separately in the npz (`__root`) but excluded from
clean_practise2 prediction. Axis/facing convention per source BVH:
UNKNOWN in the manifests — builder must verify up/forward axes on burned
dev clips before freezing any signed packet field.

Consequence: 100STYLE "Waving_FW" is a walking style, not a stationary
hello; ACCAD labels are the only true action labels; CMU cannot ground
any purpose word (label unknown) even before its licence bound.

## 2. Burned inventory (clean_practise2 = current state)

All 253 clips / 2,288 sections in `split_manifest.json` are burned for
fresh-exam purposes: train was trained on, val selected dose, F1–F3 scored
(FAIL 1/3, `CLEAN_PRACTISE2.md`). Reuse as train/dev only, with disclosure.

| Split | Clips | Sections | Composition |
|---|---:|---:|---|
| train | 161 | 1,666 | 100STYLE 10 clips/555 (all old clean_data styles incl. former val/test: Waving, Elated, Proud, Depressed, Old) + ACCAD Female1 81 + Male1 56 (=137 clips/923) + CMU 14/188 |
| val_style | 2 | 60 | 100STYLE BentForward_FW, BentKnees_FW |
| val_accad | 13 | 74 | ACCAD Male1 carve (incl. A4_LookAround, B2_WalkToStand) |
| val_cmu | 1 | 17 | CMU 24_01 unknown |
| F1 | 8 | 120 | 100STYLE Aeroplane, Akimbo, Angry, ArmsAboveHead, ArmsBehindBack, ArmsBySide, Balance, BeatChest (all _FW) |
| F2 | 66 | 277 | ACCAD Male2 A/B/C primary clips |
| F3 | 2 | 74 | CMU 01_01, 17_01 unknown (conditional) |

Note the burn cascade: every clean_data clip (174) is now train (161) or
val_accad carve (13). Nothing from clean_data or clean_practise2 can be a
fresh exam again; any retune/rescore burns F1–F3 further (already stated
in CLEAN_PRACTISE2 bounds).

### 2a. Purpose-word labels in burned material (clips / sections, by split)

Substring counts over `label` in split_manifest (OBSERVED):

| Word | Clips | Sections | Where | Reading |
|---|---:|---:|---|---|
| hello | 0 | 0 | — | No label. UNKNOWN/absent. |
| bow | 0 | 0 | — | No burned label (see pristine §3). 100STYLE descriptions only: Depressed "head bowed" (train), Monk "head slightly bowed" (pristine style) — posture, not bow action. |
| wave/waving | 1 | 60 | 100STYLE Waving_FW, train (was val in clean_data) | "Waving at somebody else at random" while walking FW. Locomotion confound. |
| walk (substring) | 91 | 555 | ACCAD train 58 / val_accad 4 / F2 29 | All ACCAD; plus semantically all 100STYLE FW/BW styles are locomotion but labelled by style, not counted here. Pure B3_Walk/B03_Walk1: Female1 train, Male1 train, Male2 F2. |
| stand (substring) | 33 | 163 | ACCAD train 19 / val_accad 3 / F2 11 | Incl. transitions. Pure stand: Female1 A01_Stand train (3 sec), Male1 A1_Stand train (6), Male2 A1_Stand F2 (3). |
| sit | 0 | 0 | — | No label anywhere clean. |
| jump | 3 | 9 | ACCAD RunToJumpToWalk: Female1+Male1 train, Male2 F2 | Transition only, tiny. Pristine TwoFootJump style exists (§3). |
| dance | 0 | 0 | — | No label; AIST quarantined. Abstain probe. |
| look | 3 | 47 | Female1 A04_Look train 21, Male1 A4_LookAround val 16, Male2 F2 10 | Head/neck purpose, usable dev. |
| crouch | 21 | 97 | ACCAD train 14 / F2 7 | Incl. WalkToCrouch, CrouchToWalk, LieToCrouch. |
| lie | 9 | 49 | train 5 / val 1 / F2 3 | |
| run | 73 | 207 | train 46 / val 5 / F2 22 | |
| skip | 15 | 61 | train 9 / val 1 / F2 5 | |
| gesture | 1 | 50 | Female1 D3_ConversationGestures train | Only gesture-labelled clip; long (761 frames). |
| wait | 1 | 38 | Female1 D2_Wait train | Nearest to "stand/stay" purpose with duration. |
| sway / swing | 4 / 4 | 47 / 37 | ACCAD A2/A3 families, train+F2 | |
| pick-up/lift box | 14 | 76 | train 9 / val 1 / F2 4 | Object purpose, but no object in joints — hand-to-floor relation only. |
| crawl | 6 | 88 | train 4 / F2 2 | |
| hop/leap | 9 | 41 | train 6 / F2 3 | Transitions. |
| unknown (CMU) | 16 | 276 | train 13 / val 1 / F3 2 | Unusable for purpose words. |

Female1 D-family (train, the only burned "expressive" ACCAD):
D1_Urban 15 sec, D2_Wait 38, D3_ConversationGestures 50,
D4_RandomStuff 20, D5_RandomStuff2 16, D6_CartWheel 4.
Male1 bundle (69) and Female1 bundle (81) are fully consumed — no
undownloaded clips remain for those subjects (zip inventories = manifest).

## 3. Pristine candidates (still clean under Q1/Q2)

### 3a. ACCAD Male2 non-primary: 83 clips, already on disk, never used

Male2 bundle (149 BVH, CC BY 3.0) was downloaded whole for F2;
66 A/B/C clips became F2. The other **83 are listed by filename in
`acquisition_log.json` (`f2_nonprimary_names`) and appear in no split,
section, training, or scoring** (OBSERVED). Bound: filenames/labels are
visible (selection by label is therefore label-informed, like 100STYLE
descriptions in practise2); motion is uninspected per the record. If any
builder has plotted/parsed these motions, they are burned — protocol must
state this and extract only pre-registered files, hashed, no exploration.
Subject Male2 is now a *seen* subject (F2); these are unseen-*action* only.

| Family | n | Labels |
|---|---:|---|
| D (ready/bow/victory/taunt) | 17 | D1_StandToReady, D2_WalkToReady, D3_RunToReady, D4_ReadyToRelax, D5_ReadyToWalkAway, D6_ReadyToRun, **D7_WalkToBow, D8_BowToReady**, D9_Victory1, D10_Victory2, D9_WarmUpToReadyToWarmUp, D11_ReadyToTaunt1ToReady, D12_ReadyToTaunt1ToReady, D13_CrouchToReady, D14_ReadyToCrouch, D15_SwitchStance, D16_SwitchStanceMore |
| E (martial: jab/hook/block/dodge…) | 41 | E1_JabLeft … E22_DuckRight (incl. Advance/Retreat, Bounce) |
| G (kicks/capoeira) | 21 | G1_SidekickLeadingLeft … G20_ReverseSpinCrescentRight, G7_Capoeira |
| C short rejects | 3 | C3_Run, C12_RunTurnLeft45, C22_RunWithBox (frames_out < 30 in F2 filter) |
| Extended/Form | 4 | Extended_1/2/3, Form_1 (label semantics UNKNOWN) |

This is the only clean source of a bow label anywhere. D7+D8 are
transition clips (walk→bow, bow→ready), not an isolated bow — packet
checking must be window/segment-level, clip label is weak supervision.
Also pristine on the ACCAD page (OBSERVED in licence archive, not
downloaded): 5 single "Figure" BVH clips — Dog Walk, Handspring 1,
Quick Walk, Spring (`sprint_BVH.ZIP`), Swagger 1. Subject UNKNOWN;
reserve only, not recommended for Step 4 (locomotion, unknown subject).

No other ACCAD BVH subjects exist in the local record (Female1/Male1/
Male2 only) — after Male2 D/E/G, clean unseen-subject material is
exhausted; further subject exams need own capture (Q3) or a new ruling.

### 3b. 100STYLE: 82 unseen styles, 666 unseen-style files downloadable

100 styles total; 18 used (10 train + 2 val + 8 F1, all actor1).
**82 styles never downloaded** (OBSERVED vs Dataset_List/Frame_Cuts):
BigSteps, BouncyLeft/Right, Cat, Chicken, CrossOver, Crouched,
CrowdAvoidance, Dinosaur, DragLeft/RightLeg, Drunk, DuckFoot, FairySteps,
Flapping, FlickLegs, Followed, GracefulArms, HandsBetweenLegs,
HandsInPockets, Heavyset, HighKnees, InTheDark, KarateChop, Kick,
LawnMower, LeanBack/Left/Right, Left/RightHop, LegsApart, LimpLeft/Right,
LookUp, Lunge, Monk, Morris, OnHeels, OnPhoneLeft/Right, OnToesBentForward,
OnToesCrouched, PendulumHands, Penguin, PigeonToed, Punch, Quail,
RaisedLeftArm, RaisedRightArm, Roadrunner, Robot, Rocket, Rushed,
ShieldedLeft/Right, Skip, SlideFeet, SpinAntiClock/Clock, Star, StartStop,
Stiff, Strutting, Superman, Swat, Sweep, Swimming, SwingArmsRound,
SwingShoulders, Teapot, Tiptoe, TogetherStep, TwoFootJump,
WalkingStickLeft/Right, WhirlArms, WideLegs, WiggleHips, WildArms,
WildLegs, Zombie.

Each style has movement files BR/BW/FR/FW/ID/SR/SW/TR1 (TR2: 8 styles,
TR3: 2) per Frame_Cuts = 810 files total; 20 downloaded;
**790 downloadable, of which 666 unseen-style and 124 seen-style/
unseen-movement** (contaminated style — e.g. Waving_ID; do not call
pristine). Movement-code expansions (FW=forward walk etc.) are INFERRED
from practise2 usage, not defined in local docs; ID's meaning is UNKNOWN
locally — verify on the official page at acquisition before relying on
ID as stationary/idle. Descriptions are already visible in
Dataset_List.csv (label-informed selection, motion pristine).

Purpose-relevant unseen styles (description OBSERVED):
Morris "swing hands side to side as if waving hankies" (wave-like, both
hands, skipping feet), RaisedLeftArm / RaisedRightArm "raise arm
perpendicular" (raise ≠ wave, side-opposite pair), Monk "hands interlocked,
head slightly bowed" (bow near-miss/negative), TwoFootJump "feet together
and jump", LookUp "tilt head to look at ceiling", Crouched, Skip,
GracefulArms, OnPhoneLeft/Right, HandsInPockets, Star/Teapot/Superman
(arm-pose contrasts). All are locomotion styles in FW — style is the
variable, walking is the shared confound; claim ceiling is unseen-style,
same actor, never unseen-subject or general action.

### 3c. Excluded

CMU: labels unknown + conditional licence/mirror provenance — avoid for
Step 4 entirely (task ruling). 11 short candidate clips already on disk
(03/06/07/10/11/12/18/19/21/22/23_01) had frame counts checked in
acquisition; not pristine purpose material. AIST++: quarantined, no
motion downloaded, must not be used. NC/Mixamo: excluded by Q1/Q2.

## 4. Recommended smallest fresh exam (proposal; verifier freezes bars)

Step 4 gate (AI_ENGINEERING_ORDER): opposite purposes diverge, paraphrase
converges, outside-library words abstain. Design as word → PurposePacket →
select/check among pristine clips (purpose selects/checks; recorded chunks
supply direction — ONE_CONCEPT narrowing). Scoring unit = clip/purpose,
never sections (pseudo-replication). No next-frame prediction claim.

**Exam P4-A (primary, ACCAD D, 12 clips, no new download):**
D7_WalkToBow + D8_BowToReady (bow), D1_StandToReady (stand→ready),
D4_ReadyToRelax (relax/settle), D9_Victory1 + D10_Victory2 (victory),
D11 + D12 ReadyToTaunt1ToReady (taunt, 2 takes), D13_CrouchToReady +
D14_ReadyToCrouch (opposite-direction pair — strongest single test:
same parts, opposite target), D2_WalkToReady + D5_ReadyToWalkAway (walk).
Reserve unburned: D3, D6, D9_WarmUp, D15, D16 + all E/G (68 clips) for a
later exam; do not extract them now.

**Exam P4-B (secondary, 100STYLE FW, 6 clips, download by description rule):**
Morris_FW (wave-like), RaisedRightArm_FW + RaisedLeftArm_FW (raise, side
pair), TwoFootJump_FW (jump), Monk_FW (bow near-miss), LookUp_FW (look up).
FW only, for comparability with burned styles; ID variants stay pristine
for a later movement-transfer exam (after ID definition is verified).

**Arms per word:** true word / shuffled word / wrong-opposite word;
one owner-confirmed paraphrase per purpose (e.g. victory≈celebrate,
relax≈settle — owner confirms meaning before any motion is parsed).
**Abstain probes:** dance, sit (no clean label — must abstain), and
hello under the strict ONE_CONCEPT definition (hand rises toward viewer,
waves, lowers; locomotion forbidden): no pristine clip satisfies it
(Morris_FW walks/skips), so correct behaviour is abstain, while the word
"wave" may select Morris. Owner must rule hello strict-vs-wave-equivalent
at the spec gate, before download/extraction; either ruling is valid if
frozen first, but they test different things and must not be swapped after
seeing outputs. Stationary hello ultimately needs own capture (Q3).

**Packet provenance split (claim ceiling, per word):**
- DERIVED-FROM-DEV (burned examples exist): walk, stand, crouch, wave,
  look — template relations may be measured on burned clips.
- AUTHORED (no burned example): bow, victory, taunt, relax, jump
  (jump has only 9 burned transition sections) — packet written from
  plain-English definition + joint relations, frozen/hashed before
  pristine motion is touched. Pass = executable word→packet→selection
  interface, NOT learned meaning, for authored words. Do not pool the two
  provenances into one score.

**Suggested bars (verifier to freeze):** true-word selection beats
shuffled and wrong-word arms on both P4-A and P4-B separately (never
pooled); D13/D14 opposite pair both direction-correct; paraphrase selects
same clip as true word; dance+sit (+hello if strict) abstain; Monk not
selected for bow and RaisedArm not selected for wave (wrongness checks);
any retune after scoring burns all 18 clips. Owner eye: skeleton renders
of selected windows only, blind arm names, capped — owner confirms packet
meanings at spec gate, not clip-by-clip labelling.

## 5. Purpose packet fields grounded in the 17 joints

Existing newborn `PurposePacket` (word, single lead_part int, 2D
target_disp px, timing_steps, stop, wrongness, owner_test) is an avatar-rig
packet; it cannot express multi-joint relations. Step 4 needs a v2 packet
or an explicit adapter — do not silently reuse it. Proposed fields, each
measurable from canon joints + root trajectory, relations not absolute
coordinates (root-relative, height-normalised):

| Field | Grounded in | Example (bow) |
|---|---|---|
| `word`, `paraphrases[]`, `provenance` (derived/authored), `owner_confirmed`, `packet_hash` | spec gate | bow / "bend forward in greeting" / authored |
| `lead_joints[]`, `serving_joints[]`, `forbidden_joints[]` | canon names | lead: head, chest; serving: spine, neck; forbidden: ankles stepping |
| `start_relation`, `target_relation`, `avoid_relation` | joint-relative inequalities (height-normalised units): wrist vs head/shoulder height, head/chest forward-down vs hips, ankle separation, knee/hip flexion proxies from joint triangles | target: head drops + moves forward of hips, chest pitch down; avoid: sideways sway, wrist-led |
| `root_disp` (required/forbidden, direction, magnitude band) | `__root` trajectory (must be carried through adapter; practise2 dropped it) | bow: root ~still during bow window; walk: root translates; stand: root still |
| `facing/toward` | shoulder-line + head–neck vector proxy; gaze UNKNOWN (no face joints) | toward = facing direction only, never "toward viewer" claim from mocap |
| `timing_shape` | 15 fps windows: monotonic transition / rise-hold-return / oscillate (cycles, wrist sign changes) / hold duration band | bow: down-hold-return; wave: wrist oscillates ≥2 cycles above shoulder; raise: up-hold, no oscillation |
| `stop_condition`, `wrongness[]` | plain words + measurable checks | wrong: no return, sideways, locomotion during hello |
| `abstain_if` | library coverage check | no clip satisfies target+forbidden → Unknown |
| `confidence/UNKNOWN`, `owner_test` | — | blind owner pick + melt/identity not applicable to skeleton exam |

Per-word measurable cores: wave = one/both wrists above shoulder +
side-to-side oscillation (wrist is hand proxy; no fingers); raise =
wrist up + hold, oscillation absent; bow = spine/chest/neck/head pitch
down-forward + return, hips/ankles quiet; stand/ready/relax = root still,
ankles planted, arm/torso tone change only (ready vs relax distinction is
INFERRED from labels — weakest packet, flag UNKNOWN); walk = root
translation + alternating ankle/knee swing + arm swing; crouch = root
height drop + knee/hip flexion, head stays up (vs bow); jump = root
vertical rise + both ankles leave ground proxy (ankle height), land-return;
look = head–neck vector tilt, torso quiet; victory/taunt = AUTHORED,
semantics UNKNOWN until owner defines expected body state — do not invent
from the label alone.

## 6. Bounds

- Pristine = motion uninspected/unscored per record; labels/descriptions
  visible. Any exploratory parsing before protocol freeze burns the clip.
- Effective N: P4-A = 1 seen subject, 7 purposes, 12 clips; P4-B = 1 seen
  actor, 6 styles. No unseen-subject, likeness, anatomy, acting, or
  avatar-transfer claim. Step 3 unseen-acting FAIL stands; owner eye
  UNJUDGED until spec gate + blind renders.
- Attribution must travel: 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0
  ACCAD/Ohio State; changes FK/canonical/resampled/normalised (full text
  in CLEAN_DATA.md). Raw/derived files stay local/gitignored per existing
  practice; CMU/AIST absent from Step 4 by design.
- After this exam, remaining clean reserve: ACCAD Male2 E/G/D-reserve
  (~71 clips), 100STYLE 76 unseen styles + ID/other movements, 5 ACCAD
  figure clips. Hello/sit/dance/stationary greeting still require own
  capture (Q3, owner ruling pending) — no clean download fixes them.

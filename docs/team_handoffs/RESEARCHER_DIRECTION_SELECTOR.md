# RESEARCHER — Direction-aware selector: connection map, reserve inventory, feature definitions

Date: 2026-12-19. Role: researcher only. **Nothing implemented, run,
downloaded, prepared, or scored for this handoff.** No reserve motion was
parsed; reserve accounting is from manifests, acquisition logs, filenames,
and `Dataset_List.csv` descriptions. Label counts are from the burned
library manifest (`examples/clean_practise2/split_manifest.json`, labels
only) and `examples/clean_data/sections.json`.

Inspected (OBSERVED): `docs/PURPOSE_SELECTOR_FIX.md`,
`docs/CLEAN_PRACTISE2.md`, `docs/CLEAN_DATA.md` (note: these live under
`docs/`, not workspace root), `examples/purpose_selector_fix/results.json`
+ `run.py` + `measurer.py`, `examples/clean_data/sections.json` +
`manifest.json` + `prepare.py`, `examples/clean_practise2/split_manifest.json`
+ `acquisition_log.json`, `docs/team_handoffs/RESEARCHER_PURPOSE_SELECTOR_FIX.md`,
`REVIEWER_PURPOSE_SELECTOR_FIX.md`, `data/external/100style/Dataset_List.csv`.

Evidence labels: OBSERVED = in a file above; INFERRED = reading of a
label/description/design consequence; UNKNOWN = not established locally.

## 0. Bottom line

> The last selector picked running for "walk" and a cartwheel for
> "crouch", and a crouch-state test passed both crouch-down and
> crouch-up clips. Those are direction failures, not threshold failures:
> nothing in the selector measured travel speed, flight phase, or the
> *sign* of height/pitch change over time. The fix direction is to add
> signed, time-ordered features (root speed, flight/contact, cadence,
> root-height slope, torso-pitch slope) — but two of them cannot even be
> computed from the current library, because preparation dropped the
> root trajectory. And the fresh material that could prove direction
> (Male2 D13/D14 crouch pair, D7/D8 bow pair) is now burned; what
> remains can test walk-vs-run and crouch-like duck, not bow.

Load-bearing findings:

1. **Root is missing where it matters.** `convert()` returns root-relative
   `pos` **and** height-normalised `root`, and `clean_data` keeps both
   (`practise_material.npz`: `__pos` + `__root` per clip). But
   `clean_practise2/prepared_sections.npz` is `X[2288,15,17,3]` only —
   root dropped — and the selector-fix library is those sections
   (train, CMU excluded, 1,478). Root speed and root-height slope are
   **uncomputable** from `X` (hips are pinned at origin). Any
   direction-aware selector must re-prepare sections retaining root
   from raw BVH, which changes hashes/library identity and must be
   declared, not silently swapped.
2. **State ≠ direction, demonstrated.** Fresh D14 `ReadyToCrouch`
   passed crouch at starts 25/30/35 and opposite D13 `CrouchToReady`
   also passed at 0/5/10 (results.json). A head-height band cannot
   distinguish down from up; only a signed slope (root height and/or
   pitch) plus start/end level ordering can. D13/D14 are now burned —
   their pass starts must not be used to tune slope thresholds.
3. **Walk/run was never measured.** Walk pick `C14_RunTurnRight90`
   (WRONG) vs crouch pick `D6_CartWheel` (WRONG); wave `Waving_FW`
   EXACT; bow×2/raise/jump abstained by qualitative gate only
   (reviewer downgrade). Selector walk score used ankle phase +
   ankle-speed closeness to 0.035 + head height — no travel speed, no
   flight phase. Running and walking share ankle alternation; they
   differ definitionally in flight phase and typically in root speed
   and cadence. None was in the feature set.
4. **Reserve after this run:** ACCAD Male2 79 clips untouched
   (81 prior − D13/D14 burned), of which 72 named-usable (13 D + 38 E +
   21 G; 3 short C rejects and Extended/Form excluded). 100STYLE 79
   styles untouched (selector fix spent none; Superman/BigSteps were
   dropped, not spent). No fresh bow, wave, two-foot jump, or
   raise-right exists. CMU remains conditional + label-unknown:
   exclude from semantic library.
5. **Disjointness trap repeats.** If the selector maximises a slope and
   the end-check tests the same slope/displacement, that is the Step-4
   tautology again (reviewer: early-half features were monotone
   transforms of end-check quantities). Direction features make this
   *more* likely, because slope and displacement are the same quantity
   divided by time. Primary grader for direction must be hidden label
   tier + owner blind; predicate end-checks are secondary and must use
   witness quantities (end level, forbidden joints), not the selector
   scalar.

## 1. Connection map

```
data/external/ (raw, local/gitignored)
  accad/{Female1,Male1,Male2}_bvh.zip   81 + 69 + 149 clips
  100style/*.bvh + Dataset_List/Frame_Cuts.csv   100 styles, 1 actor
  cmu/*.bvh                            labels unknown, conditional
        |
        v
examples/clean_data/prepare.py  convert()
  BVH -> FK -> canonical 17 joints -> root-relative pos / height
  ALSO returns root / height   (height = median head-hips + hips-ankle,
  WHOLE clip, non-causal; 15 fps; cap 900 frames/clip)
  clean_data: practise_material.npz keeps pos AND root (174 clips)
        |
        v
examples/clean_practise2/run.py  acquire + prepare sections
  prepared_sections.npz = X[2288,15,17,3]  *** root DROPPED ***
  split_manifest.json: train 1666 / val 151 / F1 120 / F2 277 / F3 74
        |
        v
examples/purpose_selector_fix/run.py
  library = train minus CMU = 1478 sections (ACCAD 923 + 100STYLE 555)
  dev     = val_accad + val_style = 134 (tau = dev p99; gate + gap)
  selector sfeat(): early-half (frames 0-7) head/chest vy, ankle/wrist
    speed, ankle phase, wrist zc/height, head_y, knee_rel — NO root,
    NO flight/contact, NO cadence, NO signed height/pitch slope
  measurer.py check(): full-window predicate end-check (head/chest
    displacement, excursions, wrist relations, ankle rise, osc)
  fresh: Male2 D14/D13 whole-clip W15 stride-5 segment search
        |
        v
  FAIL kept: walk->C14_RunTurnRight90, crouch->D6_CartWheel,
  wave EXACT, bow/raise/jump gate-abstain, D13 opposite also passes
```

Constraints that follow (OBSERVED):

- **Representation:** 17 joints (`hips, spine, chest, neck, head,
  l/r_shoulder, l/r_elbow, l/r_wrist, l/r_hip, l/r_knee, l/r_ankle`),
  root-relative, height-normalised, 15 fps, W=15 sections
  (14 intervals ≈ 0.93 s). No toes/heels (contact is ankle-proxy only),
  no fingers/face/gaze/object. Facing rotates in x/z; y-up relations
  and unsigned magnitudes are safe, signed forward needs a facing
  estimate (§4.5).
- **Library composition:** 1,478 sections = ACCAD Female1 (81 clips) +
  Male1 train (56 clips) + 100STYLE 10 clips/555 sections (1 actor).
  Sections are pseudo-replication (100STYLE 60/clip); effective N is
  clips/subjects/styles. Walk-predicate prevalence 46.5% — walk pass
  is near-worthless alone (reviewer).
- **Burned, never fresh again:** all Female1/Male1, Male2 A/B/C (F2,
  66 clips), F1 8 styles, val styles BentForward/BentKnees, val_accad
  13 clips, F3/val CMU, purpose Exam P clips (Male2 D7/D8 bow,
  TwoFootJump, RaisedRightArm, Morris), selector-fix D13/D14, and the
  seven selector-fix selections. Reuse as dev/library only with
  disclosure; never tune-then-examine.
- **Clean practise 2 context:** spacing+direction objective FAIL 1/3
  exams (F1 styles PASS, F2 Male2 FAIL B6/B7, F3 CMU conditional FAIL
  B1). That "direction" is per-joint displacement direction in
  prediction, **not** action-direction (down vs up, walk vs run)
  selection. Do not conflate the two claims.

## 2. Inventory — labelled material and reserve not burned

### 2a. ACCAD (CC BY 3.0, Ohio State) — subjects exhausted, actions remain

| Subject | Clips | Status |
|---|---:|---|
| Female1 | 81 | All library/train. Burned. A/B/C/D families incl. D6_CartWheel. |
| Male1 | 69 | 56 train + 13 val_accad carve. Burned. A/B/C only. |
| Male2 | 149 | 66 A/B/C = F2 burned; D7/D8 bow burned (Exam P); D13/D14 crouch burned (selector fix); **79 untouched** |

Male2 is a *seen* subject; reserve is unseen-action only. No other
ACCAD subjects in local record; unseen-subject exam needs own capture
(Q3) or new ruling.

The 79 untouched Male2 clips (acquisition_log `f2_nonprimary_names`
83, minus D7/D8, D13/D14):

- **D (13):** D1_StandToReady, D2_WalkToReady, D3_RunToReady,
  D4_ReadyToRelax, D5_ReadyToWalkAway, D6_ReadyToRun, D9_Victory1,
  D10_Victory2, D9_WarmUpToReadyToWarmUp, D11_ReadyToTaunt1ToReady,
  D12_ReadyToTaunt1ToReady, D15_SwitchStance, D16_SwitchStanceMore.
  Direction value: D2/D5 walk transitions, D3/D6 run transitions
  (walk-vs-run fresh pair material, same subject), D1/D4 stand/relax.
  Victory/taunt semantics UNKNOWN until owner defines body state.
- **E (38, martial):** jab/hook/cross/block/dodge families plus
  E3_Advance/E4_QuickAdvance/E7_SuperFastAdvance vs E5_Retreat/
  E6_QuickRetreat (travel-direction pair), E8_Bounce (flight-adjacent,
  not jump), **E21_DuckLeft/E22_DuckRight** (crouch-like down/up —
  strongest remaining crouch-direction reserve), sidesteps/turns.
- **G (21, kicks/capoeira):** kick words only; keep reserved.
- **Excluded:** C3_Run, C12_RunTurnLeft45, C22_RunWithBox
  (qualification-parsed, <30 frames — metadata-inspected, too short;
  note C3_Run is *not* a clean fresh pure-run clip), Extended_1/2/3,
  Form_1 (semantics UNKNOWN; inspecting motion to check burns them).

### 2b. 100STYLE (CC BY 4.0, Ian Mason) — 79 styles untouched, 1 actor

Burned styles = 21 (train 8: ArmsFolded, Depressed, Elated, March,
Neutral, Old, Proud, Waving; val 2: BentForward, BentKnees; F1 8:
Aeroplane, Akimbo, Angry, ArmsAboveHead, ArmsBehindBack, ArmsBySide,
Balance, BeatChest; Exam P 3: Morris, RaisedRightArm, TwoFootJump).
Unused = 79 styles, never downloaded; descriptions visible in
`Dataset_List.csv` (label-informed selection, disclosed). Full list in
RESEARCHER_PURPOSE_SELECTOR_FIX §3b. Direction-relevant subset:

| Style | Description (OBSERVED) | Direction reading (INFERRED) |
|---|---|---|
| Rushed | Rushing about, swinging arms | Fast walk style — walk/run boundary hard negative, NOT run gold (FW movement) |
| Roadrunner | Arms behind as wings, knees up, bent a little | Fast/bent gait near-miss, not run gold |
| BigSteps | As large steps as possible | Stride-length confound for root speed/cadence |
| StartStop | Pause briefly after each step | Cadence/speed confound; segment-timing probe |
| Skip / LeftHop / RightHop / BouncyLeft/Right / HighKnees | Skipping / hop one foot / spring off foot / knees high | Flight-phase positives that are NOT run — flight alone must not answer "run" |
| Crouched / OnToesCrouched | Squat slightly and bend back (+tiptoes) | Crouch *state* while walking; not down/up segment gold |
| PendulumHands / ShieldedLeft/Right | Squat slightly… / squat down, arm block | Crouch-state near-misses (Shielded = crouch+raise compound) |
| Monk | Hands interlocked, head slightly bowed | Bow near-miss (state), must reject for bow action |
| OnToesBentForward / HandsBetweenLegs / Rocket | Bent forward/back variants | Trunk-pitch state near-misses, not bow |
| LeanBack / LeanLeft / LeanRight | Bent backwards / tilted right / tilted left (**descriptions swapped vs names**) | Pitch/roll trap: follow measured motion/owner meaning, never filename |
| LookUp | Tilt head to ceiling | Opposite-sign head/pitch control |
| RaisedLeftArm / Superman / Teapot | Raise left / right-arm superman / one arm raised | Raise words; not direction-selector core |

Movement codes (FW/BW/FR/BR/ID/SR/SW/TR): expansions INFERRED from
usage (FW forward walk, FR forward run); **ID meaning UNKNOWN locally**
— verify officially before any stationary claim. All FW styles share
the locomotion confound: style varies, walking is constant; claim
ceiling is unseen-style, same actor. Burned-style/unseen-movement
files (145) are contaminated dev, never pristine.

### 2c. CMU — conditional, label-unknown, exclude from semantic use

Practise2 manifest: train 14 clips/188 sections (subjects 02,05,08,09,
13,14,15,16,20,25,35,49,54,60), val_cmu subject 24, F3 subjects
01/17. Labels `unknown` except `35_01` walk (CLEAN_DATA). Licence
conditional/mirror provenance; official page fetch failed; derived
CMU data never redistributed/sold. **No CMU label distinguishes
walk/run, crouch direction, or bow** in the local record. Selector fix
correctly excluded CMU from library. Recommendation stands: keep
excluded from any semantic/direction library; at most an unlabelled
negative pool with conditional bound in every claim — and even then it
cannot grade direction. AIST++ quarantined (metadata only), NC/Mixamo
excluded by Q1/Q2.

## 3. Which labels distinguish what

Tiers: GOLD = label is the action; COMPOSITE = action is one phase
(section truth weaker than clip truth); STYLE = performed while
locomoting; NEAR-MISS = must reject; UNKNOWN = cannot ground a word.
Counts = selector-fix library (1,478 sections) unless stated.

### 3a. Walk vs run

- **GOLD walk:** `Female1_B03_Walk1` (7 sections) + `Male1_B3_Walk`
  (6) = 2 clips/13 sections; STYLE `Neutral_FW` 1/60 (cleanest gait
  reference). **GOLD run:** `Female1_C03_Run` 1 section in library
  (Male1 C03 is val_accad; Male2 C3_Run is short/qualification-
  inspected reserve-excluded); STYLE `Neutral_FR` 1/60 (INFERRED
  forward run). Pure-clip evidence is thin: 2 walk clips, ~1 run clip.
- **COMPOSITE:** ACCAD B-family walk-substring 392 sections (turns,
  backwards, stand↔walk, walk↔crouch/skip/hop/leap, box, run↔walk);
  C-family run-substring 140 sections (run↔stand/walk, backwards,
  turns, hop/jump/box, run↔crouch). Transition clips contain both
  gaits — `C04_RunToWalk`/`C05_WalkToRun` sections are phase-unknown.
  Substring EXACT (`"Walk" in label`, reviewer K12-adjacent) credits
  transitions/backwards/March as walk — must not be reused.
- **NEAR-MISS:** March_FW (high knees, 60), skip/hop/leap (flight,
  not run), sidestep B22/B23/C24/C25, crawl, backwards walk/run
  (travel direction reversed — root speed unsigned will confuse),
  turns (root speed drops, cadence persists).
- **Reserve:** Male2 D2_WalkToReady/D5_ReadyToWalkAway vs
  D3_RunToReady/D6_ReadyToRun (transition pairs, seen subject);
  E3/E4/E7 Advance vs E5/E6 Retreat (travel direction, gait UNKNOWN);
  100STYLE Rushed/Roadrunner/BigSteps/StartStop/Skip/Hop/Bouncy as
  boundary/flight controls. No fresh pure run clip; fresh walk/run
  claim ceiling is transition-segment discrimination, declared.

### 3b. Crouch down vs crouch up (segments)

- **GOLD state:** `Female1_A07_Crouch` (5) + `Male1_A7_Crouch` (6) =
  2 clips/11 sections — but a pure crouch clip plausibly contains
  down + hold + up phases; section-level direction is UNKNOWN from
  label alone. State gold, direction weak.
- **COMPOSITE direction-labelled:** down: B24_WalkToCrouch (15+Male1),
  C26_RunToCrouch (6+Male1), A08/A8_CrouchToLie (down-ish, ends lying);
  up: B25_CrouchToWalk, C27_CrouchToRun, A10_LieToCrouch (up-ish,
  starts lying). Crouch-substring total 71 sections/10 label kinds.
  These are the only library labels whose *name* encodes direction —
  and only some sections contain the transition.
- **BURNED fresh pair:** Male2 D14_ReadyToCrouch (down) / D13_
  CrouchToReady (up) — both passed state packet; direction
  discrimination NOT ESTABLISHED; no retune on them.
- **NEAR-MISS:** lie/crawl (head low, wrong purpose), box pick-up
  (trunk pitch + knee bend, object purpose), BentKnees_FW (val,
  burned), cartwheel D6 (head below hips — crouch gate `head_y<0.38`
  had no lower bound; direction features must add level band +
  pitch/roll bound), D2_Wait-type stillness.
- **Reserve:** E21_DuckLeft/E22_DuckRight (down+up in one clip,
  phase UNKNOWN — segment search with slope sign is the test);
  Crouched/OnToesCrouched/PendulumHands/Shielded styles (state
  controls that a *down-segment* selector should reject or abstain
  on, since no transition occurs). No fresh labelled down-vs-up pair
  remains; duck + state-style controls are the honest ceiling, or
  owner capture.

### 3c. Bow (arrive vs return)

- **GOLD: 0 clips in library, 0 in reserve.** Male2 D7_WalkToBow /
  D8_BowToReady burned in Exam P (fixed windows failed; margins must
  not retune thresholds). No other bow label anywhere in record.
- **NEAR-MISS:** box family (PickUpBox/LiftBox/PutDownBox…, trunk
  flexion + knee bend + walk phases), Depressed_FW/Old_FW (bowed/
  hunched posture while walking), BentForward_FW (val, burned),
  reserve Monk/OnToesBentForward/HandsBetweenLegs/Rocket (pitch
  states). All must be rejected for bow action.
- **Consequence:** bow-arrive/bow-return can only be (a) library
  abstention, (b) packet-definition exercise with pitch-slope sign,
  or (c) owner capture / new clean source under fresh ruling. Any
  fresh bow claim from current reserve would be proxy substitution
  (kill). Direction features (§4) define what bow *would* look like;
  they cannot validate it.

## 4. Feature definitions (proposed, not implemented, no thresholds frozen)

Conventions: window W frames at fps=15 (W=15 library sections;
segment search may need longer, §5). Positions `pos[t,j]` root-relative
/height; `root[t]` height-normalised (must be retained, §0.1).
Height unit = median head-hips + hips-ankle over whole clip
(non-causal bound declared). Slopes by least-squares regression on t
(seconds), reported per second; also early/late level difference as
robust companion. All thresholds calibrated on clip-disjoint dev only,
frozen before reserve is touched; none are proposed numerically here
because dev distributions have not been computed for these features —
inventing numbers would be false precision.

### 4.1 Root speed, normalised

- Horizontal path speed: `mean_t ||root[t+1]-root[t]||_xz * fps`
  (heights/s). Net travel speed: `||root[W-1]-root[0]||_xz / T`.
  Report both: path ≫ net ⇒ turning/back-and-forth; net ≈ path ⇒
  straight travel. Vertical root speed is §4.4, keep separate.
- Facing-relative signed speed (optional): project root velocity on
  facing unit vector (§4.5); negative ⇒ backwards gait. Without it,
  WalkBackwards/RunBackwards are indistinguishable from forward by
  speed alone — label tier must carry that bound.
- Discriminates: run > walk typically; transitions/turns/box/backwards
  overlap. **Never sufficient alone** (BigSteps walk vs slow run turn;
  Rushed style). Pair with flight phase (definition) + cadence.
- Leak risk: root exists in raw BVH/`clean_data` npz but not in
  practise2 `X`; re-preparation must reproduce section alignment
  exactly or declare a new library. Whole-clip height normalisation
  leaks future frames into scale (declared, non-causal).

### 4.2 Flight phase / contact (both feet off vs support)

- Absolute ankle height: `a_j[t] = root_y[t] + pos[t,ankle_j,y]`
  (heights above BVH ground origin; ground offset per clip UNKNOWN —
  BVH origin/floor convention varies by dataset/subject).
- Contact proxy per foot: `a_j[t] <= g + eps` AND `|da_j/dt| small`,
  where `g` = frozen ground estimate. Options: (i) dev-frozen eps in
  height units with per-clip `g` = low percentile of min-ankle height
  over the *whole clip* (non-causal, declared; burns segment-search
  purity), or (ii) relative proxy without root: ankle height vs hips
  + ankle vertical velocity sign (weaker; crouch/cartwheel confound).
  Option (i) is the honest flight measure; its non-causality must be
  printed beside any claim.
- Features: flight fraction = share of frames with **both** feet
  non-contact; longest both-off run (frames); double-support fraction
  = share with both contact; single-support fraction. Walk ⇒ flight
  ≈ 0, double-support > 0. Run ⇒ flight > 0, double-support ≈ 0.
  Skip/hop/leap/jump also flight > 0 — flight distinguishes gait
  class, not the word "run" (hard negatives §3a).
- Risks: ankle joint ≠ toe/heel (no foot joints; push-off/landing
  timing biased); 15 fps aliasing (flight may be 1–3 frames; W=15
  window may contain zero flight frames of a run by phase);
  eps sensitivity must be reported as a sweep on dev, frozen after.

### 4.3 Cadence

- Step events from ankle vertical minima / contact onsets (§4.2), or
  inter-ankle phase zero-crossings; cadence = steps/s; stride
  frequency = cadence/2. Autocorrelation of ankle-height difference
  as companion estimate with peak lag in frames.
- W=15 (≈0.93 s) contains ~1–3 steps: cadence estimate is coarse and
  phase-sensitive. Prefer longer segment windows for gait words or
  whole-clip segment search with predeclared budget; report event
  count beside cadence (cadence from <2 events = UNKNOWN, abstain
  feature, not zero).
- Discriminates: run cadence > walk typically, but March/HighKnees/
  StartStop/Rushed styles attack exactly this; pair with root speed
  (speed ≈ cadence × step length; BigSteps = long steps, low cadence).

### 4.4 Root height slope (crouch/bow direction)

- `slope_root_y` = regression slope of `root_y[t]` (heights/s);
  level companions: mean root_y early third vs late third
  (`delta_level`), start level, end level.
- Crouch-down segment: slope < 0 with end level in crouch band and
  start level near standing; crouch-up: slope > 0, reverse levels;
  crouch-hold/state style: slope ≈ 0, level low throughout — must
  not answer a down/up word. Bow: root_y slope small (hips stay),
  pitch slope large (§4.5) — that contrast separates bow from crouch.
  Box pick-up: root slope < 0 *and* pitch slope > 0 (compound).
  Cartwheel/lie: level far below crouch band / pitch-roll extreme —
  level band + pitch bound reject.
- Segment timing: transition may occupy part of W; slope over full W
  dilutes. Predeclare sub-window rule (e.g. slope on best contiguous
  sub-window is selection capacity — count it, same budget for
  wrong-word arm). D13/D14 pass-start pattern (state windows at clip
  edges) is the failure this prevents; do not tune on those starts.

### 4.5 Torso pitch slope (bow/crouch/box separation)

- Facing estimate: lateral axis `l = normalize(r_shoulder -
  l_shoulder)` (or hips), facing `f = normalize(cross(up, l))`
  (sign convention frozen on dev; flips when arms cross/turn —
  report facing-confidence, e.g. shoulder-axis stability).
- Pitch angle: `theta[t] = atan2( dot(chest-hips, f), (chest-hips)_y )`
  (signed forward pitch, degrees); unsigned companion
  `angle_from_vertical(chest-hips)` when facing is unstable.
  `slope_pitch` = regression slope (deg/s); level companions as §4.4.
- Bow-arrive: slope_pitch > 0 large, root slope ≈ 0, ankles quiet;
  bow-return: slope_pitch < 0. Crouch-down: root slope < 0, pitch
  slope moderate; crouch-up reverse. BentForward/Monk/Rocket states:
  pitch level high, slope ≈ 0 — state, not action. LeanLeft/Right:
  roll, not pitch (descriptions swapped — measured axis decides).
- Risks: chest joint definition differs per dataset skeleton mapping
  (canonicalisation table in manifest); shoulder-axis facing fails
  in cartwheel/crawl/lie (pitch UNKNOWN there — feature abstains,
  gate rejects on level/roll instead); pitch slope vs head_y
  displacement end-check = monotone-transform overlap (§5).

## 5. Risks, leaks, and design guards

1. **Tautology by slope/displacement identity.** Selector slope +
   end-check displacement (or early/late delta) = same quantity.
   Guard: primary grade = hidden label tier (strict table, no
   substring EXACT) + owner blind; end-check predicates only on
   witness quantities (end level band, forbidden-joint quietness,
   opposite-foot contact) and prevalence reported. Publish S/E
   partition per word, hashed before reserve acquisition.
2. **Tuning on burned direction evidence.** D13/D14 starts, D7/D8
   margins, C14/D6 picks, walk prevalence — qualitative lessons only.
   Any threshold whose derivation touches them is exam tuning (kill).
   Calibrate on clip/subject-disjoint dev (e.g. Female1 dev →
   Male1/100STYLE selection, rotated), derivation log named.
3. **Composite phase label noise.** B24/B25/C26/C27/C04/C05 sections
   are phase-unknown; treating all sections as direction positives
   trains/evaluates on mislabelled windows. Guard: clip-level tier +
   segment-search multiplicity declared; section positives only where
   slope/level rule (frozen, dev-derived) locates the transition —
   and then that rule is part of the selector, not the grader.
4. **Pseudo-replication + seen subject/style.** 60 sections/style,
   Male2 seen, 100STYLE one actor. Report per clip/style/subject,
   never pooled sections; effective N printed. Fresh claim ceiling:
   unseen-action (Male2) / unseen-style (100STYLE), not unseen person.
5. **Abstention must do work.** Prior abstention was gate-only; tau
   vacuous for wave (sentinel −9 in dev percentile), gap never fired.
   Guard: tau from dev false-accept target on near-miss set, no
   sentinel contamination (exclude gated-out dev scores or model
   separately), coverage + answered-accuracy reported separately,
   bow/hello/dance/sit predeclared abstain (no gold), near-miss
   probes (Monk for bow, Skip/Hop for run, Crouched-state for
   crouch-down, Rushed for walk) frozen in protocol.
6. **Caricature argmax.** Unbounded score maximisation chose inverted
   head (cartwheel) and run-turn. Guard: band-shaped scores (target
   range, excess penalised), typicality bound vs dev, runner-up
   margin over opposite-direction best (down vs up, walk vs run)
   as abstention gate — direction margin, not just rival-clip gap.
7. **Window/phase capacity.** Longer windows, stride, sub-window
   slope search, whole-clip segment search all spend selection
   capacity and burn the searched clip. Predeclare budget; identical
   budget for shuffled/wrong-opposite arms; controls graded
   semantically + end-check (prior controls unscored — do not cite
   as passed).
8. **Measurement bounds.** 15 fps aliasing (flight/cadence), ankle-
   proxy contact, ground-offset UNKNOWN, whole-clip height/ground
   non-causality, facing flips, chest-mapping differences, root
   re-preparation changing library identity. Each printed beside
   claims; feature-level UNKNOWN/abstain instead of silent zero.
9. **Licence/attribution.** 100STYLE CC BY 4.0 Ian Mason; ACCAD
   CC BY 3.0 Ohio State; CMU conditional (excluded; derived never
   redistributed); AIST quarantined. Attribution travels with any
   artefact/video.
10. **Claim ceiling unchanged.** Direction-aware selection, if it
    passes, establishes word→segment retrieval with direction
    discrimination on reserve-supported words — not purpose
    understood, learned language, acting, likeness/anatomy (UNKNOWN),
    avatar transfer, or owner recognisability (blind UNJUDGED until
    owner session, capped burden, stop rule first). Walk = gait
    (root travel now measured, but style/subject bound stands);
    bow/jump/wave fresh NOT ESTABLISHED.

## 6. Reserve-supported exam sketch (proposal only; verifier freezes)

- **Walk vs run:** Male2 D2/D5 (walk transitions) vs D3/D6 (run
  transitions) segment search; controls Rushed/Skip/Hop styles
  (flight/fast, not run) + library March/backwards/turns as graded
  negatives. Spend at most one style control; keep rest reserved.
- **Crouch direction:** E21 or E22 Duck (one spent, one reserved)
  down-segment vs up-segment within clip by frozen slope rule;
  Crouched_FW state control must reject/abstain for down word.
  No down-vs-up *pair* claim — single-clip segment discrimination,
  declared.
- **Bow:** abstain/packet-only; Monk_FW near-miss probe if spent.
  Fresh bow requires owner capture or new source ruling.
- **Keep reserved:** G family, remaining E, victory/taunt (owner
  meaning first), 70+ styles, all non-FW movements of unused styles.

Decisions needed before building: (1) root-retaining re-preparation
declared as new library version; (2) word list reserve supports vs
owner capture for bow; (3) strict semantic tier table; (4) S/E
partition + label-primary grading; (5) dev split + tau derivation;
(6) owner packet-meaning confirmation + blind burden cap.

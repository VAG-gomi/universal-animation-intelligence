# Direction selector protocol (frozen before build/scoring, 2026-12-19)

Governing bars: `docs/team_handoffs/VERIFIER_DIRECTION_SELECTOR.md`
(B1–B10, K1–K16). This protocol freezes the operational spec. Builder
hashes this file + verifier + owner record + packets + selector code +
grader code + semantic table + τ/δ derivation + reserve list + control
maps/seeds before extracting reserve material or seeing any output.
Numeric τ/δ are inserted by the §6 derivation (dev only) into the
freeze record before exam scoring; every other number below is frozen
here. No selector is implemented by this document.

Owner packets confirmed 2026-12-19 ("Packets correct"): bow torso
bends forward, head down, then return upright; wave one hand up,
side–side; walk legs alternate, body travels; crouch knees bend, body
low; raise hand above shoulder; jump feet leave ground, land;
hello/dance/sit unknown, abstain. Meanings confirmed, thresholds not.

Trials: bow-arrive, bow-return, wave-while-walking, walk-gait,
crouch-down, raise-right-arm, jump. Expected answer: wave, walk,
crouch-down. Expected abstain (library): bow-arrive, bow-return,
raise-right-arm, jump. Probes: hello, dance, sit + ≥3 near-miss
(e.g. "wave hello standing still", "raise your right arm and keep it
down", "dance a little"). Track H hand dictionary, declared.

## 1. Data and root channel

- Library: practise2 train sections, CMU excluded (prior count 1,478;
  recount printed). Dev: val_accad + val_style only. Excluded from
  library: F1/F2/F3, val, all Male2, §7 reserve, CMU.
- Re-prepare from raw BVH at 15 fps, W=15, height-normalised,
  retaining root trajectory `root_xyz[t]` (height units, ground-
  referenced) beside root-relative joints. Prior
  `prepared_sections.npz` root is identically zero — using it for
  root/speed features is kill K15.
- Identity proof: clip/start per section matches prior manifest;
  root-relative joints match prior array within tolerance declared in
  freeze record; mismatches logged, affected sections excluded
  pre-scoring.
- Ground: raw floor if documented for source, else per-clip 2nd
  percentile of min(left,right ankle height) over the whole clip.
  Method per source frozen in freeze record before scoring;
  whole-clip estimation is non-causal, declared in every claim.
- Joint map printed from preparation code and verified before freeze
  (expected: 0 root/pelvis, 2 chest, 4 head, 5/8 shoulders, 7/10
  wrists, 11/14 hips, 12/15 knees, 13/16 ankles; y-up). If the map
  differs, this protocol is amended and re-hashed **before** any
  output exists — never after.
- Clip with unrecoverable root: excluded pre-scoring, logged,
  denominator visible. No proxy renamed root/speed.

## 2. Selector features (dynamics only; exhaustive list)

All slopes = ordinary-least-squares regression slope per second over
the 15 frames. Angles in degrees. Selector computes **only**:

| Feature | Definition |
|---|---|
| `root_speed` | median per-frame horizontal root displacement × 15 (height/s); net displacement/time also printed, gate uses median |
| `flight_frac` | fraction of frames both ankle heights > ground + 0.02 |
| `double_support_frac` | fraction of frames both ankle heights ≤ ground + 0.02 |
| `cadence` | zero crossings of mean-centred (left−right ankle height) ÷ duration (steps/s); resolution limit declared, never sole decider |
| `ankle_phase` | −corr(left, right ankle height rate) (alternation) |
| `root_y_slope` | slope of root height (height/s) |
| `knee_flex_slope` | slope of mean knee flexion, flexion = 180° − angle(hip−knee, ankle−knee), both knees (deg/s) |
| `torso_pitch_slope` | slope of torso pitch, pitch = angle of pelvis→chest vector from vertical (deg/s) |
| `head_y_slope`, `chest_y_slope` | slopes of head/chest height rel. root (height/s) |
| `wrist_osc` | max over wrists of lateral zero crossings of (wrist − same-side shoulder) projected on hip axis, mean-centred |
| `wrist_h_slope` | slope of max wrist height rel. same-side shoulder (height/s) |
| `rwrist_h_slope` | slope of right wrist height rel. right shoulder (height/s) |
| `ankle_h_slope` | slope of min ankle height rel. ground (height/s) |
| `wrist_speed`, `ankle_speed` | mean per-frame joint displacement × 15 (height/s), serving/forbidden guard inputs to score only as caps (§3) |

Banned in selector: any level/mean/end-state quantity (head/root/
knee/pitch/wrist level means, first-vs-last-third contrasts), grader
feature names/thresholds/margins, labels, filenames, clip/subject/
dataset/style identity. Score finite for every section; no sentinels.

## 3. Selector gates and score (frozen, a-priori)

Direction gates (all conditions required; sign = direction):

| Word | Gate |
|---|---|
| walk-gait | `flight_frac ≤ 1/14` **and** `root_speed ≤ 1.25` **and** `cadence ≤ 2.4` **and** `ankle_phase > 0.3` **and** `root_speed ≥ 0.15` (travels, not marching in place labelled walk) |
| crouch-down | `root_y_slope < −0.05` **and** `knee_flex_slope > +10` **and** `ankle_speed ≤ 0.6` (not cartwheel/locomotion caricature) |
| crouch-up (diagnostic opposite) | `root_y_slope > +0.05` **and** `knee_flex_slope < −10` |
| bow-arrive | `torso_pitch_slope > +8` **and** `head_y_slope < 0` **and** `ankle_speed ≤ 0.3` |
| bow-return | `torso_pitch_slope < −8` **and** `head_y_slope > 0` **and** `ankle_speed ≤ 0.3` |
| wave-while-walking | `wrist_osc ≥ 2` **and** walk flight/speed conditions (`flight_frac ≤ 1/14`, `root_speed ≤ 1.25`) |
| raise-right-arm | `rwrist_h_slope > +0.10` **and** `ankle_speed ≤ 0.6` |
| jump | `flight_frac ≥ 2/14` **and** `ankle_h_slope` sign change declared via flight onset in window (exact onset rule in freeze record) |

Score per word = **weakest-link**: minimum over that word's gate
conditions of (signed margin ÷ frozen scale), capped at 1.0. Scales:
flight 1/14, speed 0.5 height/s, cadence 0.8 steps/s, phase 0.5,
root slope 0.05 height/s, knee slope 10 deg/s, pitch slope 8 deg/s,
head slope 0.05 height/s, wrist osc 1 crossing, wrist slope
0.10 height/s, ankle speed cap 0.3 height/s. Weakest-link (not summed
margins) is the anti-caricature rule: exceeding one condition cannot
compensate for failing direction on another. Any weight/scale change
after output = K11.

Walk/run note: run is not a scored word. Run-family sections are hard
negatives: best run-family walk score + gate values printed; gate
must fail on flight/speed/cadence. March/transitions are PARTIAL
semantic tier even if they gate-pass.

## 4. Grader (independent measurer; levels + labels only)

Separate module; no imports either way between selector and grader.
Grader computes **only**: hidden label tier (§5, after selections
hashed); first-third vs last-third median **level** contrasts —
`root_level_delta`, `knee_flex_level_delta`, `pitch_level_delta`,
`head_level_delta`, `rwrist_level_delta` (right wrist rel. right
shoulder), `wrist_level_max` — plus serving/forbidden mean-motion
ratio from packet fields. Banned in grader: slopes, derivatives,
flight/contact, cadence, speed, selector scores/gates.

Level-contrast pass (a-priori deltas, all required per word):
crouch-down root delta ≤ −0.04 **and** knee-flexion delta ≥ +10°;
bow-arrive pitch delta ≥ +8° **and** head delta < 0; bow-return pitch
delta ≤ −8° **and** head delta > 0; raise-right rwrist delta ≥ +0.10
**and** last-third rwrist level > 0 (above shoulder); wave last-third
wrist level max > 0 with serving/forbidden ratio ≥ 1; walk
serving (legs) / forbidden (arms) ratio ≥ 1 and root level delta
within ±0.06 (gait, not falling/crouching); jump min-ankle level
last-third vs first-third declared in freeze record. Anti-caricature
bands: crouch-down last-third head level rel. root ≥ −0.10 (head not
below hips); bow pitch level ≤ 80°. Prevalence of grader-pass per
word in library printed beside every pass. Packet serving/forbidden/
timing/stop/wrongness fields must be read by grader (grep audit);
packet hash covers all fields + owner record.

Operational disjointness only — level contrast correlates with slope;
deciding evidence is semantic label + fresh + opposite/reversal
controls (verifier §3.3). No statistical-independence claim.

## 5. Semantic table (strict, frozen)

EXACT only earns credit. Wave: `Waving_FW`. Walk: `Walk`/`Walk1`,
`Neutral_FW` (PARTIAL: March, transitions, Waving_FW; WRONG: run
family incl. `C14_RunTurnRight90`). Crouch-down: `A07_Crouch`/
`A7_Crouch` **and** grader down-contrast (PARTIAL: composites
WalkToCrouch/CrouchToWalk/RunToCrouch/CrouchToLie/LieToCrouch, held
state; WRONG: `D6_CartWheel`, inverted caricature). Bow×2/raise/jump:
no EXACT in library, expectation abstain. Loosened substring lambdas
banned (K12). Bar S: EXACT 3/3 + abstain 4/4.

## 6. Abstention τ/δ derivation (dev only, before exam)

Answer iff score ≥ τ_word **and** gap to best different-clip rival
≥ δ **and** §3 gate passes; else Unknown with reason. τ_word, δ
derived from dev (val_accad + val_style) queries only: rule targets
dev false-accept ≤1/9 (wrong-word + abstain dev queries) at dev
true-word coverage ≥2/3 (dev-answerable words); exact quantile/rule,
dev query list, dev scores, τ/δ values printed in freeze record and
hashed before exam scoring. No sentinel contamination (scores finite
by §2). If τ/gap never fire in exam+controls, report gate-only
abstention, no τ/gap claim. Coverage measured per word, never pooled,
never hardcoded.

## 7. Fresh reserve (burned inventory + allocation)

Burned, never fresh, no retune/rescore: Male2 `D13_CrouchToReady`,
`D14_ReadyToCrouch`, `D7_WalkToBow`, `D8_BowToReady`; 100STYLE
`TwoFootJump_FW`, `RaisedRightArm_FW`, `Morris_FW`; practise2
F1/F2/F3/val; prior seven selections. Burned clips usable only as
labelled diagnostics.

Allocated fresh (exact filenames verified against Dataset_List/
Frame_Cuts in acquisition log **before extraction**; name correction
pre-extraction logged, semantics unchanged; each clip burned by
scoring; no substitution):

| Clip | Tier | Packet | Required |
|---|---|---|---|
| `Superman_FW` | raise-right PARTIAL proxy | raise-right-arm | §8 transition pass; wrong 0 |
| `RaisedLeftArm_FW` | side-opposite negative | raise-right-arm | 0 answering windows |
| `BigSteps_FW` | walk PARTIAL variant | walk-gait | §8 state pass incl. flight/speed gate; wrong crouch-down 0 |
| `Crouched_FW` | crouch-state negative | crouch-down | 0 answering windows (state ≠ direction) |

Fresh bow/jump/wave/crouch-down exact: **NOT ESTABLISHED** (no reserve;
own capture/new ruling needed), named in headline. All other reserve
(E/G ACCAD, unused 100STYLE styles) stays unextracted. Exploratory
parsing/plotting of reserve motion before freeze burns that clip.
Attribution: 100STYLE CC BY 4.0 Ian Mason; ACCAD CC BY 3.0 Ohio State.
Raw/derived reserve data local only per licence bounds in
`docs/CLEAN_DATA.md`.

## 8. Fresh window search

W=15 @15 fps, stride 5, whole prepared clip, preparation/cap declared
up front, N=⌊(T−15)/5⌋+1 windows printed per clip; identical budget
true/shuffled/wrong/opposite. Transition (Superman raise): ≥1
contiguous region where selector answers (τ/δ/gate, rival = best
different-clip library section score, rule frozen in freeze record)
**and** grader passes same windows; wrong packet 0 passing windows.
State (BigSteps walk): ≥30% of non-overlapping windows pass
selector+grader and exceed wrong-packet fraction by ≥0.20. Negatives
(RaisedLeftArm, Crouched): 0 answering windows under named packet.
Control passing where true passes = no discrimination = fail.
Qualification failure (mapping, <30 frames, root unrecoverable) drops
clip pre-scoring, logged, no substitution.

## 9. Controls (scored, identical budgets)

Wrong map: bow-arrive↔bow-return; crouch-down→jump; jump→crouch-down;
raise-right→crouch-down; wave→raise-right; walk→crouch-down.
Shuffled: derangement of 7 trials, seed in freeze record, shuffled ≠
wrong ≠ true per trial. Random chunk: seed frozen. Opposite:
crouch-up diagnostic packet (library pool + crouch pick's clip);
bow pair cross-check. Hard negative: best run-family section under
walk packet. Reversal falsifier (synthetic, zero semantic evidence):
time-reversed dev/burned bend+crouch sections flip bow-arrive/return
and crouch-down/up score ordering by ≥δ on ≥2/3 sections; reversed
walk sections keep walk flight/speed gate result.

Bar C: shuffled/wrong EXACT 0/7 (vs prompted word), grader-pass ≤1/7
each; random EXACT 0/7, grader ≤1/7; fresh controls 0 where true
passes; opposite packets never both answer same section; reversal
conditions hold. Unscored controls = NOT ESTABLISHED, not pass.

## 10. Verdict, report, kills

Ceiling PARTIAL (owner blind UNJUDGED; fresh bow/jump/wave/
crouch-down NOT ESTABLISHED): verifier B1–B8 + B10 pass, headline
names passing and NOT-ESTABLISHED words. FAIL: any B2–B8 fail.
Kills K1–K16 per verifier, incl. K15 root/speed from zeroed channel
or renamed proxy, K16 sentinel τ / state-only gate as direction.
Report per verifier §12: per-trial + fresh + reversal + probe tables,
audits (grep/import, rename-invariance, input-schema, prevalence,
derivation), root identity proof, τ/δ log, capacity, hashes
(verifier, this protocol, owner record, packets, selector, grader,
semantic table, reserve list, selections-before-scoring),
attribution, bounds (not acting, likeness/anatomy UNKNOWN, step3
unseen FAIL stands, wave while-walking, Track H). Video: plain card +
skeleton true|shuffled|wrong, word hidden in blind cut.

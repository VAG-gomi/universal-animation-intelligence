# RESEARCHER — Fresh exam material + spacing/direction objective (clean practise 2)

Role: researcher/audit only. **No download, no training, no other edits.**
Material audited: `docs/CLEAN_DATA.md`, `examples/clean_data/{manifest,sections}.json`,
`prepare.py`, raw dirs `data/external/{100style,accad,cmu}` (local listing),
`docs/CLEAN_PRACTISE.md` + protocol. Evidence labels: OBSERVED = read locally;
WEB = checked 2026-12-19, URL cited; CONSTRUCTION = proposal; UNKNOWN = not established.

Standing bounds: previous clean practise FAIL 0/3 exams kept (spacing
0.442–0.473, direction cos 0.40–0.48 on E1/E2, E3 CMU failed B1/B2/B4/B5);
test is burned for tuning; step3 unseen-acting FAIL stands; likeness/anatomy
UNKNOWN; owner eye UNJUDGED; AIST quarantined (licence conflict), no NC, no
Mixamo. Q1/Q2 ruling carried in: clean-licensed subsets may be downloaded.

## 1. What is already seen (contamination baseline, OBSERVED)

Previous run (`examples/clean_practise/train.py`): 27-param damped-velocity
calibrator, frames 0–7 → 8–14, MSE, dose ladder selected on val, test scored
once per group. Therefore:

| Material | Status for practise-2 |
|---|---|
| Train 935 sections (ACCAD Female1 618, 100STYLE actor1 255, burned CMU 62) | Trained on. Reusable as train only. |
| Val 212 (100STYLE Elated/Waving 120, CMU 14/15 92) | Seen: dose/checkpoint selection. Dev only, never fresh exam. |
| Test 593 (E1 100STYLE Proud/Depressed/Old 180; E2 ACCAD Male1 379; E3 CMU 54/60 34) | Seen + objective design is motivated by its spacing failure. **Now dev** (lambda/arm selection), never fresh exam. |
| Burned CMU 10 clips in train | Train/dev only, as before. |
| Design knowledge (spacing ≈0.45, cos ≈0.4–0.5, E3 repetition hurt) | Legitimate prior for designing the objective, provided fresh exam material is chosen by a rule fixed before any model sees it. Choosing fresh styles/subjects *because* they look easy/hard for the current model would contaminate; choosing by description/diversity rule does not. |

## 2. Unused material already on disk (OBSERVED)

Almost none of it is fresh in the sense that matters (unseen style/subject):

- **100STYLE tails beyond the 900-frame cap.** `prepare.py` caps each clip at
  900 frames @15 fps = first 3,600 raw frames of the Frame_Cuts span. Unused
  tails exist: e.g. Old_FW 11,349 raw frames (~189 W15 sections), Depressed_FW
  5,144 (~85), Proud_FW 2,084 (~34), Waving_FW 4,120 (~68), plus train-style
  tails (Neutral_FW ~58, ArmsFolded ~54, March ~44 sections). **Not fresh
  exam material**: same actor, same styles already scored/selected on;
  adjacent-in-time sections of a scored clip. Usable only as extra dev/train,
  and adding test-style tails to train would destroy any future unseen-style
  claim for those styles. Do not use as the fresh exam.
- **ACCAD**: both downloaded zips fully consumed — Female1 81/81 clips,
  Male1 69/69 clips in manifest. Only sub-section remainders (1,041 frames
  total across 150 clips, <15 frames each) and overlapping-offset sections
  remain; both are same-clip pseudo-replication of seen material. No unused
  ACCAD subject/clip on disk.
- **CMU**: all 14 local clips used (10 burned train, 14/15 val, 54/60 test);
  87 remainder frames. Nothing fresh on disk.
- **100STYLE other movement types** (BW/BR/SW/SR/TR for downloaded styles)
  are not on disk; downloading them gives unseen *movement* but seen style +
  same actor — a weaker, semi-fresh exam, inferior to unseen styles (§3).

Conclusion: a genuinely fresh exam requires a small new download under Q2.
That is permitted; this handoff only specifies it.

## 3. Fresh material downloadable under Q1/Q2 (WEB-checked)

### 3a. 100STYLE — ~90 unseen styles, same actor (best fresh style exam)
Official page: 100 styles, one actor for all styles, individual BVH per
style×movement (FW/BW/FR/BR/SW/SR/ID/TR), 60 fps, CC BY 4.0, credit
"The 100STYLE Dataset - Ian Mason" — https://www.ianxmason.com/100style/
Local `Dataset_List.csv`/`Frame_Cuts.csv` already enumerate all 100 styles
with cut spans, so candidate lengths are known without downloading.
Only 8 styles are seen (Neutral, ArmsFolded, March, Elated, Waving, Proud,
Depressed, Old); ~92 styles are untouched. No second actor exists — this
can only ever be an unseen-*style* exam, never unseen-subject.

### 3b. ACCAD Male 2 — unseen subject, 149 BVH files (best fresh subject exam)
Official ACCAD page lists Female 1 (81 BVH), Male 1 (69 BVH), **Male 2
(149 BVH)** plus C3D-only subsets; page footer: Open Motion Project by
ACCAD/The Ohio State University, CC BY 3.0 —
https://accad.osu.edu/research/motion-lab/mocap-system-and-data
Male 2 was noted but not downloaded in the clean-data round (verifier:
"includes martial arts"). Caveats: action mix differs from Female1/Male1
(martial-arts breadth), so it is unseen-subject **and** partly unseen-action;
bundle size UNKNOWN until fetched (Female1+Male1 were 8.1 MB total, so
expect same order, not GB). Figure/Break-Dancer single clips on the same
page are too few to form an exam group.

### 3c. CMU — many fresh subjects, conditional provenance (diagnostic only)
Official site: 2,605 trials, >140 subjects, free for all uses, may include
in commercially-sold products, may not resell data even converted,
acknowledgement mocap.cs.cmu.edu / NSF EIA-0196217; same person may appear
under multiple subject numbers; higher-numbered subjects advised —
https://mocap.cs.cmu.edu/
Fresh subjects are plentiful, but the standing downgrades travel: mirror
provenance (official server empty-reply last round), action labels unknown,
subject-number ≠ guaranteed distinct person, converted data never
redistributed. E3 also showed the failure mode of a 34-section/2-subject
gate. CMU should not carry a pass/fail bar this round.

### 3d. Not proposed
AIST (quarantined, licence conflict), NC datasets, Mixamo — excluded by
ruling. Own capture (Q3) remains the only route to likeness/words; not
needed for this objective exam.

## 4. Recommended smallest fresh exam design (CONSTRUCTION)

Two primary fresh exams + one conditional diagnostic. Selection lists are
frozen in the protocol **before** download, by the diversity rule stated
here, not by inspecting model behaviour on them. Download → hash manifest →
seal; scored once, after objective/arm/lambda are frozen on burned dev (§5).

| Exam | Material | Size target | What it tests |
|---|---|---|---|
| F1 unseen style | 100STYLE FW, 8 new styles spanning spacing regimes by Dataset_List description, e.g. Angry, Drunk, Heavyset, HighKnees, Robot, Stiff, Tiptoe, Zombie (all FW cut spans 2,922–15,367 raw frames, OBSERVED in local Frame_Cuts) | Cap 225 frames/clip @15 fps = 15 sections/style → **120 sections, 8 styles** | Style generalisation of amount+direction. More styles × fewer sections beats 3 styles × 60 (previous E1): sections within a clip are pseudo-replication, styles are the effective N. |
| F2 unseen subject | ACCAD Male2 BVH; pre-registered filter: keep clips whose labels match the Female1/Male1 general/walk/run families if present, else all clips with family reported per group; cap sections/clip at Male1-like density | **≥40 clips, ≥200 sections** expected (Male1: 69 clips/379 sections); if filter yields <25 clips, report as thin exam, do not silently widen | Subject (+partly action) generalisation under clean CC BY 3.0. |
| F3 diagnostic (no pass bar) | CMU 4–6 fresh higher-numbered subjects, 1–2 clips each, via same documented mirror route, labels unknown | ≥100 sections, ≥4 subjects (fixes E3's 34/2 underpowering) | Conditional-provenance sanity check only; reported, never pooled, never gates PASS. |

Rules: per-exam/per-group reporting only, never pooled (pseudo-replication
bound); clip/style-level bootstrap or clip-median beside section medians;
≥100 sections and ≥6 independent clips/styles per gated group is the floor
— E3's 34 sections is the counterexample. Fresh material is never used for
lambda, dose, gain-clip, or arm selection; one scoring pass; a second look
burns it and the next exam needs new styles/subject (100STYLE has ~84
styles left after F1, so this is sustainable; ACCAD has no fourth BVH
subject — after Male2, subject exams must come from CMU or own capture).

Train/dev for practise-2: train = same 935 (isolates the objective as the
only change); dev = burned val+test (212+593) for arm/lambda/dose selection,
declared as burned-dev in every report. Do not add F1/F2 tails or test-style
tails to train before scoring.

## 5. Spacing+direction objective: options and risks

Diagnosis carried in (plausible, not isolated — reviewer downgrade):
position-MSE optimum is the conditional mean over multimodal futures, so
amount shrinks (~0.45) while direction survives. Literature agrees MSE
regression under-articulates/freezes motion; velocity as auxiliary loss
helps long-horizon prediction in siMLPe (https://arxiv.org/pdf/2207.01567);
zero-velocity/freeze is a strong short-horizon baseline (Martinez et al.,
summarised https://peasant98.github.io/digest/1705.02445/); WTA prevents
mode collapse but hard assignment has its own pathologies
(https://arxiv.org/html/2606.26424) and race45 WTA already failed to beat
copy here.

| Option | Mechanism | Risk |
|---|---|---|
| Velocity loss `Huber(Δpred−Δtrue)` | Penalises step-size/direction error directly, not just accumulated position; cheap, same params | Still a conditional-mean objective on velocity — damping reduced, not abolished. Over-weighting → jitter (spacing inflated by noise, direction cos falls). |
| Cosine direction loss `1−cos(Δpred,Δtrue)`, masked to true-speed above threshold | Scale-invariant direction pressure | Fixes direction, not amount — spacing can stay 0.45 or run away; unstable/meaningless near zero velocity without masking; can trade MAE for angle. Diagnostic first, small term at most. |
| Magnitude-ratio penalty `(log((sp+ε)/(st+ε)))²`, per section (and/or per joint-group), clipped | Directly targets the observed failure; log makes overshoot and undershoot symmetric — the anti-melt guard step3 lacked | Gameable: path-length can be inflated by jitter/wrong-direction motion. Must be paired with MAE + direction bars and computed on smoothed/net displacement as well as path spacing; ε and clip frozen on dev. |
| Winner-takes-all K heads | One head per mode, no averaging | Params ×K, inference must choose a head without oracle (best-of-K scoring is cheating); race45 evidence negative; changes architecture + objective together — confounds the experiment. **Reject this round.** |
| Gain rescale only (post-hoc ×~2) | Trivially fixes mean spacing | Not learning; overshoot/melt exactly where direction is wrong; per-group gains already in model. Reject as the fix; keep as a dev diagnostic arm to show objective beats naive rescale. |

**Recommended objective (one change, same 27-param calibrator):**
`L = MSE_pos + α·Huber_vel + β·clip(log-ratio)²`, α/β from a small
pre-declared grid selected on burned dev only; arms on dev: (A) MSE
baseline retrain, (B) +velocity, (C) +velocity+log-ratio (primary),
(D) naive gain-rescale diagnostic. Only the dev-selected primary arm is
scored on F1/F2 (other arms reported on dev only) — no arm selection on
fresh material. Keep gain clip but tighten from [0,2] to a dev-frozen
bound ≤1.5; spacing success band pre-declared (suggest median per-section
ratio in [0.7,1.3] with per-clip worst-case bar, verifier to set exact
bars) **jointly** with beat-freeze MAE and direction-cos above shuffled —
spacing alone is the melt trap, MAE alone is the freeze trap.

Capacity: keep 27 params (<<935 sections). The failure is objective-shaped,
not capacity-shaped; adding parameters now confounds attribution and
repeats the step3 overshoot pattern (12,960 params/16 sections). If C
fails on fresh exams with spacing still ≪1, next variable is substrate
(purpose-selected chunks), not a bigger calibrator.

## 6. Claim ceiling

This handoff establishes only: local raw data contains no fresh
style/subject exam (tails/remainders are seen material); fresh exams are
available cleanly as 100STYLE unseen styles (CC BY 4.0) and ACCAD Male2
unseen subject (CC BY 3.0), with CMU fresh subjects conditional/diagnostic;
and a one-variable objective design (velocity + symmetric log-ratio,
dev-selected, WTA rejected) with overshoot/melt guards. It does not
establish that the new objective fixes spacing, that F2's action mix is
comparable until the bundle is inventoried, or any acting/likeness claim.
Next: verifier bars + protocol freezing F1 style list, F2 filter, α/β grid
and spacing band before any download.

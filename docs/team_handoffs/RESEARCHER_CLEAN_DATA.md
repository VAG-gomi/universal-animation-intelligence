# RESEARCHER — Clean practise material: schema + splits

Role: researcher only. **No download performed in this handoff, no
training run, no training claim.** Owner rulings taken as given for
this proposal: Q1 = clean licensed + own capture; Q2 = yes, download
the *smallest* CMU / 100STYLE / ACCAD / AIST++-annotations subsets;
no NC data, no Mixamo. Evidence labels: OBSERVED = read in workspace
code/docs or official dataset pages (2026-12-19); CONSTRUCTION =
proposal for builder/verifier; UNKNOWN = not established.

Standing bounds: 5 avatar loops burned; newborn practise FAIL kept
(overshoot: path MAE repeated 2.353–2.591 vs freeze 2.302, spacing
0.943, direction real; small practise opposite FAIL: spacing 0.24,
freeze wins — `docs/WATCH_PRACTISE_STEP3.md`, `docs/SMALL_PRACTISE.md`);
step3 unseen-acting FAIL stands; likeness/anatomy UNKNOWN; owner eye
final, UNJUDGED. More data is a hypothesis about the overshoot, not
an established cure: reviewer bound stands (12,960 params vs 16
sections, endpoint-bearing label, mean-label beat full on direction).

## 1. What the existing formats force (OBSERVED)

- `newborn/representation.py` Record: 7 slots
  (semantic/visual/spatial/motion/temporal/production/audio),
  per-slot provenance, `Unknown` abstention, hash-bound serialize;
  motion path `(T,K,2)`, temporal `dt_s/T/duration/timestamps`,
  semantic `{word,packet_hash,lead_part}`. But `coord_frame` is
  hard-coded `screen_px_480_y_down` and `anatomy="UNKNOWN"` — mocap
  joints must **not** be silently poured into this frame or into the
  K=12 unsupervised avatar screen-clusters (`race47`, `practise.py`
  K=12/T=15). A mocap skeleton is known; avatar anatomy stays UNKNOWN.
  Schema v2 / sidecar manifest is required (§3), not a silent edit.
- `newborn/contracts.py` Chunk: `(T,K,2)` displacement vs chunk
  start, `path[0]=0`, source key `(source_loop,anchor,start_t)`.
  Practise section = non-overlapping W=15, anchor0, 4/loop,
  16 train/fold; cue label = 8-way end-displacement sector +
  magnitude (`practise.label_of`) — endpoint leak by construction.
  Small practise instead: prefix 0..3 → predict 4..14, no label.
  Clean material must support the prefix-cue form; dataset
  action/style labels replace the computed endpoint label as cue.
- `real_motion/bvh.py`: BVH parser honouring declared channel order
  + FK `extract_positions` → `(frames,joints,3)` file units,
  unconverted. CMU/100STYLE/ACCAD BVH all enter through this one
  door — no new runtime. Local CMU already present: 10 clips
  (`02,05,08,09,13,16,20,25,35,49 _01`, 149–2314 frames @120fps,
  31 joints, 5.8 MB total) — but all burned in races 2–15 and
  action identity across subjects unverified (`docs/RACE4.md`).
  They are dev/pipeline material only, never a fresh exam.
- `perception/`: MediaPipe Pose Landmarker Lite (Apache-2.0,
  bundle already in `data/external/mediapipe/`), 33 landmarks,
  plausibility evaluation; landmarks never establish identity.
  This is the own-capture teacher; no new model needed.

## 2. Sources: smallest clean subset each (OBSERVED licence/format)

| Source | Licence (official page) | Native form | Smallest download unit | What it can / cannot test |
|---|---|---|---|---|
| CMU Mocap | Free for all uses incl. commercial products; **may not resell data directly, even converted**; credit mocap.cs.cmu.edu, NSF EIA-0196217; do not crawl | ASF/AMC native; BVH conversion (Hahne, no added restrictions); 2,605 trials, 6 categories, >140 subjects @120 Hz | Individual BVH clips (~0.1–1.7 MB each, local observed) | Unseen **subject** + unseen **action**. Caveat: same person may appear under >1 subject number; prefer higher-numbered subjects; finger/toe joints not captured — exclude from mapping |
| 100STYLE | CC BY 4.0, credit Ian Mason et al. | Unedited BVH per `<Style>_<Movement>.bvh`, 60 fps, 28-bone, 100 styles × FW/BW/FR/BR/SW/SR/ID/TR; full zip ~1.4 GB — **do not take it** | Individual BVH files from official table | Unseen **style** only: **one actor** for all styles, locomotion only. Never an unseen-subject or general-action claim. Trim T-pose via official frame cuts |
| ACCAD Open Motion | CC BY 3.0, credit ACCAD / Ohio State University | BVH/C3D/AMC/FBX; BVH bundles Female 1 (81 files), Male 1 (69), Male 2 (149); some categories C3D-only | BVH bundle per subject (size UNKNOWN — check before fetching, §5 cap) | Unseen **subject** (only ~3 BVH subjects — thin) + action (general/gestures/martial arts). Subject exam rests mainly on CMU/AIST++; ACCAD is action breadth |
| AIST++ annotations | Annotations CC BY 4.0 (Google). **Video and music are not under this licence — excluded. SMPL body model is separately licensed — excluded** | 1,408 dance sequences, 30 subjects, 10 genres, 7.4–48 s; per frame 17 COCO 2D/3D keypoints, camera params, SMPL params | Annotation files only, subset by sequence if granularity allows (UNKNOWN — verify; if only a full archive exists, stop at cap, §5) | Unseen **subject** + unseen **genre/choreography**. Use 3D keypoints only; ignore SMPL params in v0. Genre ≠ style; same choreography/music across subjects is a leakage group |
| Own capture | Owner-consented, owner-owned | Phone video → MediaPipe 33 landmarks (existing bundle) | No download; one short session (§4) | The only material in avatar-like 2D screen terms and the only source for owner words (hello/bow/dance/jump). Identity/likeness still UNKNOWN; session split only |

Excluded by ruling, named so they cannot creep back: Mixamo (ML
training prohibited), all NC sets (Bandai Namco, BEAT2, ZeroEGGS,
Trinity, LAFAN1 CC BY-NC-ND, AMASS/HumanML3D), 100STYLE retarget
meshes with separate terms (e.g. Geno FBX non-commercial), AIST
video/music, SMPL model/params as a body representation.

## 3. Minimal practise-material schema (CONSTRUCTION)

Two layers. Source-native files stay untouched on disk; everything
learned-from is a derived, hash-bound section. No layer invents
joints: missing = mask + `Unknown` provenance, never filler.

### 3a. Clip manifest (one row per downloaded/captured clip)

```
clip_id            "<source>:<native_id>"   e.g. cmu:NN_MM (fresh subjects only)
source_dataset     cmu | 100style | accad | aistpp_ann | own
licence            exact licence string + attribution string (verbatim)
source_url, sha256, bytes, downloaded_utc   (provenance; CMU: no-resale flag)
subject_id         source-native; cmu_duplicate_person_risk: bool
style_id           100style style name | aist genre | null (never invented)
action_id          dataset label, tier=dataset | owner word, tier=owner
                   | null. Computed descriptors are NOT action_id.
take_id, choreography_id / music_id (aist), movement_type (100style)
fps_native, n_frames_native, units_native, joint_names_native
trim               {start_frame,end_frame,reason: tpose|frame_cuts|manual}
quality_flags      [root_jump, marker_dropout, transition_multi_action, ...]
burned             bool + burned_by (existing 10 CMU + 5 loops: true)
split_group        {subject, style, action, choreography} keys (§4)
consent            own capture only: who/when/scope; else null
```

### 3b. Canonical section (the practise unit)

Canonical skeleton **UAI-15** (mappable from every source, no
fingers/face/toes): pelvis, chest, head, L/R shoulder, elbow,
wrist, hip, knee, ankle. Mapping table per source is versioned
(`mapping_version`) and frozen in the manifest; AIST++ 17-COCO and
MediaPipe-33 map by name, BVH by joint name via FK. Head from
neck/head joint or nose landmark — declared per source, not equated
silently.

```
section_id, clip_id, start_frame_native, start_s
T=15, dt_s=1/12           # matches practise timing; resample declared,
                          # anti-alias filter named; native fps kept in manifest
path_rootrel  (15,15,3)   # joint pos rel. pelvis, / torso_length (scale stored)
root_path     (15,3)      # pelvis trajectory, same scale; kept separate so
                          # locomotion translation cannot swamp limb motion
mask          (15,15)     # observed vs missing per joint-frame
view2d        optional (15,15,2) declared front projection, y-down,
              camera {azimuth,elevation,scale} stored — a view, never
              a replacement for the 3D path (forever-2D is the avatar
              screen law; mocap truth stays 3D + declared camera)
cue           {action_id, style_id, prefix_len=4}  # prefix frames given,
                          # never scored; NO endpoint-derived label in cue
descriptor    computed-from-full-section geometry (spacing, excursion,
              return ratio) — scoring/diagnostics only, never cue
split         train | dev | exam_<subject|style|action>  (per exam, §4)
group_id      clip_id     # overlap/near-duplicate containment unit
record_hash   sha256 over canonical arrays + manifest row
```

Record integration: builder extends representation with
`coord_frame="mocap_rootrel_torso"` (or a sidecar manifest keyed by
`record_hash`) and keeps `anatomy="UNKNOWN"` for the avatar;
`source_skeleton` is a manifest field, not an anatomy claim.
`practise.py` K=12/`label_of` are not reused for mocap; a new
adapter consumes sections. Parameter count vs section count must be
reported beside every future result (the 12,960-vs-16 lesson).

Sectioning rules: scored sections **non-overlapping** within a clip
(stride ≥ T); overlapping windows allowed only as declared train
views sharing `group_id`, never counted as independent sections,
never split across train/exam. Transitions (100STYLE TR, ACCAD
multi-action takes) are their own `action_id=transition` or
excluded from action exam — never labelled as a single action.
Normalisation statistics (torso scale is per-clip anatomical, ok;
any dataset mean/std) fitted on train split only. Mirror
augmentation, if ever used, stays inside the source clip's split
and flips L/R style names (limp-left → limp-right is a different
style label — mirroring across a style split is leakage).

## 4. Smallest material + splits (CONSTRUCTION)

Two stages, so "smallest" and "enough to practise" are not confused:

**Stage P (pipeline pilot, no practise claim):** ~30 clips total
(8 fresh CMU, 10× 100STYLE FW/ID across 5 styles, 1 ACCAD subject
subset, 6 AIST++ sequences, 6 own takes). Purpose: prove
download→manifest→FK/keypoints→section→split audit end-to-end.
Any number from Stage P is plumbing evidence only.

**Stage E (exam material):** target ≈120–180 clips yielding
≈800–1,500 non-overlapping sections, with effective N reported as
subjects/styles/actions/clips — sections from one clip are
correlated and must never be quoted as independent N.

- CMU: 12 fresh subjects (not the burned 10; higher-numbered,
  index-verified same action across subjects — selection rule, IDs
  chosen from official index at download time, not invented here)
  × 3 actions (e.g. walk, run, jump/sit-stand class) ≈36 clips.
- 100STYLE: 30 styles × FW + 10 of those × ID = 40 individual BVH
  files. Breadth of styles over depth per style (each FW file is
  long; sections within it are one actor, one style).
- ACCAD: 3 BVH subjects, subset ≈10 actions each ≈30 clips
  (general + gestures + martial-arts where BVH exists).
- AIST++ annotations: 10 genres × 3 subjects × 2 sequences = 60
  sequences, keypoints only.
- Own capture: 8 owner actions (incl. hello/bow/dance/jump if owner
  performs them) × 3 takes × ~5 s, one session, burden-capped;
  a second short session on another day is the held session.
  Owner words become labels only by owner performance/confirmation.

**Splits — three separate exams, group-disjoint, never random
frames/sections.** Assignment by hash of group key, frozen in a
manifest whose sha256 is recorded before any training; exam rows
sealed (not inspected for tuning; eligibility checks only).

| Exam | Held out (whole groups) | Train contains | Sources that count |
|---|---|---|---|
| Unseen subject | ~25% of subjects | other subjects, same actions/styles where possible | CMU, AIST++, ACCAD (thin); **100STYLE excluded** (1 actor); own = held session only, separate report |
| Unseen style | ~20% of 100STYLE styles (6/30); AIST++ genre holdout reported separately as genre, not style | other styles, same movement types | 100STYLE primary |
| Unseen action | 1–2 action classes per source | other actions, same subjects | CMU, ACCAD, 100STYLE movement-type (locomotion-bounded), AIST++ choreography/music holdout |

A clip may be train in one exam and exam in another; split is a
per-exam field, and results are never pooled across exams.
Near-duplicate containment: same choreography/music (AIST++),
same take family (ACCAD calibration vs action), CMU possible
duplicate person, and overlapping sections all share a group and
land on one side. Dev split is carved from train groups only.

## 5. Download discipline for the builder (CONSTRUCTION)

1. Inventory first: list exact files/URLs/sizes from official
   pages; record licence + attribution text verbatim in manifest.
2. Caps: Stage P ≤ ~100 MB total; Stage E ≤ ~500 MB total;
   ACCAD bundle or AIST++ archive size UNKNOWN until checked —
   if a single unit busts the cap or forces video/music/SMPL/NC
   material in, stop and report, do not fetch-and-filter silently.
3. CMU: individual clips via official routes, no crawling; store
   locally, no redistribution as data (no-resale term); public repo
   gets manifest + hashes + attribution, not the BVH files, unless
   owner separately rules per-source (CC BY sources may be shared
   with credit; CMU term still binds).
4. Every file sha256'd on arrival; manifest frozen + hashed before
   sectioning; burned registry updated (new exam groups become
   burned once scored — no reseeding, no retune on exam).
5. Controls beside any future practise number: freeze, mean-label,
   shuffled-label, shuffled-time, retrieval ceiling; direction +
   spacing + path error together, per group, never MAE alone
   (freeze trap) and never spacing alone (melt trap).

## 6. Claim ceiling

This handoff establishes only: a licence-clean source set exists
with smallest-unit downloads, existing BVH/MediaPipe code can ingest
it, and a schema/split design that avoids the known leaks
(endpoint label, overlap pseudo-replication, single-actor style
confound, random-frame splits). It does **not** establish that
practise on this material will unfreeze without overshoot, that
mocap sections transfer to the avatar's K=12 screen parts, or any
acting/likeness/anatomy claim. Transfer mocap→avatar is its own
future exam (declared 2D view + warp, owner eye), not assumed here.

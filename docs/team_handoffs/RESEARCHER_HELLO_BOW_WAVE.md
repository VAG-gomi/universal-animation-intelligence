# Researcher — clean hello / bow / wave dataset search (2026-12-19)

## Short plain summary

> Clean bow and wave examples exist, but only from very few people.
> Wave is the stronger set. Bow is thin and mostly transitions.
> "Hello" is not a separate body movement in the clean data — the
> clips are literally labelled "Wave Hello", so hello must stay
> unknown/abstain unless the owner defines a different movement.
> No download was made in this research. Smallest next download,
> if ordered: a few named CMU trials + ACCAD Male 2 stances only.
> SFU and most other mocap sets are research/non-commercial only,
> so they are out under the no-NC rule.

Bounds honoured: no owner capture, no download, no NC, no Mixamo.
Existing material taken as given: 100STYLE Waving (walking wave,
CC BY 4.0, one actor), ACCAD Female1/Male1 gestures (CC BY 3.0),
CMU conditional (free-use, no resale of data even converted;
provenance/terms caveat from `CLEAN_DATA.md` still travels).
Purpose packets confirmed: bow = torso bends forward, head down,
return; wave = hand up, side-to-side; hello = unknown/abstain;
dance/sit = abstain.

---

## 1. Semantic gap: hello vs wave — is hello a distinct gesture?

**No, not as a motor form in any clean inventory found.**

- "Hello" is a speech act / intention (greeting). "Wave" is one
  motor form that can carry it. The same wave also means goodbye,
  "come here" attention, or traffic direction. A nod, bow, handshake,
  salute, palm-show, or namaste can also carry "hello".
- The clean data itself conflates them: CMU labels the trial
  **"Wave Hello"** (141_16; 106_16 "wave hello" in the BVH-conversion
  listing). There is no separate CMU "hello" trial distinct from wave
  in the keyword search. ACCAD and 100STYLE have no hello label.
- Dictionary-level definitions agree: wave = move hand to greet /
  say hello or goodbye; bow = bend head/upper body as formal
  greeting/respect; nod = lower/raise head briefly in greeting.
  Hello has no unique joint trajectory.

Consequence: training `hello` and `wave` as two classes on the same
or near-same motion teaches label noise, or worse, dataset-source
recognition (e.g. hello = CMU skeleton, wave = 100STYLE skeleton).
That would be a false distinction, not acting understanding.

Only two honest options, owner to rule if ever changed:

1. **Keep confirmed packet: hello = unknown/abstain** (recommended
   now). Wave clips may be *described* as greeting-wave, but the
   system must not claim it can do/recognise "hello" as its own act.
2. Merge: hello := greeting-wave packet. Then hello is not abstain,
   but it is also not a new capability beyond wave.
3. Define a distinct hello form first (e.g. small hand raise beside
   face + slight nod, no side-to-side oscillation, return to still),
   then find/capture examples of *that* form. No clean inventory
   below supplies it labelled as such. Do not invent it from wave
   clips by relabelling.

Same logic for negatives: dance and sit stay abstain. They are useful
as "not bow/wave" foils only if the packet says abstain, never as
silently-learned new actions.

## 2. Bow variants — what counts, what does not

Confirmed packet is narrow: **standing, torso bends forward, head
down, return to upright.** Variants that must not be pooled blindly:

| Variant | Body form | Verdict for packet |
|---|---|---|
| Slight bow / nod-bow | head + small torso pitch (~15–30°) | borderline: only if torso clearly bends; pure head nod = not bow, abstain/unknown |
| Standard bow | torso pitch ~30–60°, arms at sides/front, hold, return | core example |
| Deep / theatrical bow | large pitch, arm sweep, step | different style; label variant, do not pool as same without note |
| Martial-arts bow | feet together, hands at sides, bend at waist, return to ready stance | close, but start/end is "ready", not relaxed still; transition clips (see ACCAD Male2) |
| Curtsey | knee bend + torso dip, often skirt hold | **not bow** — separate/abstain foil (CMU 111_04, 113_03, 141_26) |
| Namaste + slight bow | palms together at chest + dip | compound greeting; abstain unless packet expanded |
| Bend over / pick up box / crouch | torso pitch to reach object, knees bend, load | **not bow** — biggest false friend in ACCAD/CMU; must be explicit negative/abstain |
| Walk-to-bow / bow-to-ready | locomotion or stance change around the bow | usable only after trimming to the bow phase; walking part is not bow |

Depth, speed, hold time, arm placement, and gaze/head pitch are the
axes to record per clip. A bow with no return (ends bent) or no still
start does not teach the full packet arc.

Wave variants likewise: standing wave (hand up beside/above head,
forearm/hand side-to-side oscillation, return down) is the packet.
Walking-wave (100STYLE Waving FW/ID etc.) adds gait; traffic wave
(CMU 13/14) adds pointing/directing and is not greeting; both-hands
wave, beckon (fingers curl toward self), and salute are different
forms. Keep variant tags; do not pool traffic wave as greeting wave.

## 3. Clip inventories found (no download made)

### 3.1 ACCAD Open Motion Project — CC BY 3.0, clean

Official page lists, by subject bundle: Female 1 (81 files),
Female 1 General (18), Female 1 Gestures (6), Female 1 Running (27),
Female 1 Walking (30); Male 1 (69), Male 1 General (17),
Male 1 Running (27), Male 1 Walking (27); **Male 2 (149)**,
Male 2 General (15), Martial Arts Extended, Kicks (21),
Punches (15), **Stances (15)**, Walks/Turns (22), Running, Walking;
plus Break Dancer 1, Dance Motion 1, Figure clips, Performance 1–6.
Licence line on the page: CC BY 3.0 Unported.

Relevant contents from the official PDFs:

- **Female 1 Gestures (6):** Urban, Wait, Conversation gestures,
  Random stuff1, Random stuff2, Cartwheel. No bow, no wave, no hello
  label. Conversation gestures may contain hand motion but it is
  unlabelled compound material — not a wave example without
  frame-level inspection and relabelling, which would be our label,
  not the dataset's.
- **Female 1 General / Male 1 General:** Stand, Sway, Swing arms,
  Look (around), Pick up box, Lift box, Crouch, lie/crawl, Skip…
  No bow/wave. Pick-up-box/crouch are bow foils (abstain/negative).
- **Male 2 (149) / Martial Arts Stances (15):** … Stand to ready,
  Walk to ready, Run to ready, Ready to relax, Ready to walk away,
  Ready to run, **Walk to bow, Bow to ready**, Victory, Warm up…,
  Ready to taunt, Crouch to ready, Ready to crouch, Switch stance…
  This is the only ACCAD bow material found, from **one subject
  (Male 2)**, and both clips are transitions: one arrives walking,
  one leaves into ready stance. Neither is still→bow→still.
- No ACCAD wave/hello clip found in any subject bundle listing.

So ACCAD all-subjects = effectively 3 named subjects (Female1,
Male1, Male2) for this purpose. Adding Male2 adds exactly one bow
person, in martial form. That is still valuable as a second bow
cluster, but it is not a bow dataset.

### 3.2 CMU Graphics Lab — conditional (free for all uses, no resale)

CMU homepage: "free for all uses", 2,605 trials, and the warning
that **the same person may appear under more than one subject
number**; higher-numbered subjects are generally higher quality.
Local bound stands: conditional provenance, never redistribute/sell
converted data, acknowledgement required.

Keyword inventory for wave (official search):

| Trial | Description | Use |
|---|---|---|
| 13_26, 13_27, 13_28 | direct traffic, wave (, point) | not greeting wave; foil/abstain only |
| 14_24, 14_25, 14_26 | direct traffic, wave, point | same |
| 111_37 | Wave | standing wave candidate |
| 113_27 | Wave | standing wave candidate |
| 141_16 | Wave Hello | standing greeting-wave candidate |
| 106_16 | wave hello (BVH-conversion listing; CMU description gap) | candidate, label provenance weaker |

Bow / near-bow inventory:

| Trial | Description | Use |
|---|---|---|
| 111_02 | Bow | core bow candidate |
| 113_02 | Bow | core bow candidate |
| 111_04 / 113_03 / 141_26 | Curtsey | abstain foil, not bow |
| 106_26 | Dance - walk, bow, turn, walk backward (conversion listing) | compound; bow phase only if trimmed, dance context = abstain risk |
| 111_05 / 113_04 | Dance | abstain foil |
| 141_17 / 106_17 | Sit on Stool / walk to stool, sit, get up | abstain foil |

Critical identity risk: 111 = "Pregnant Woman", 113 = "Post pregnant
woman" (114 also pregnant). These are plausibly **the same woman**
at different times. Until proven otherwise, count 111+113 as **one
person-cluster**, not two subjects. The same caution applies to any
CMU general-subject repeats (106, 141, and any 142–144 templates must
be checked in the official index before counting them as new people;
this research did not verify distinct identity for them).

Net CMU clean-ish candidates: wave ≈ 3 person-clusters
(111/113 cluster, 141, 106), bow ≈ 1 person-cluster (111/113)
plus compound 106. That is the honest count.

### 3.3 100STYLE — CC BY 4.0, clean, already held

One actor, locomotion styles. Waving style files include
Waving_FW/BW/FR/BR/SW/SR/ID/TR1. Waving_ID (idle) is closest to
standing wave; Waving_FW is walking-wave. All styles = same person,
so style count is not subject count. Useful for wave form under
gait and as a style-held-out exam, never as unseen-person proof.

### 3.4 SFU Motion Capture Database — OUT under no-NC

Official page: "free for research purposes. The data cannot be used
for commercial products or resale." That is a research-only /
non-commercial restriction in effect, so SFU fails the owner's
clean rule regardless of content. Content is also mostly locomotion,
dance (cha-cha, Xinjiang), martial arts (kendo, wushu), jumps,
obstacles — secondary summaries disagree on subject count (7–8 in
AMASS-era papers), and no bow/wave/hello inventory was verified on
the official page. Do not download; do not use via AMASS either
(AMASS itself is NC research licensing, and it would launder the
restriction, not remove it).

### 3.5 Other CC BY / open mocap checked — none fills the gap cleanly

- **Bandai Namco Research mocap** (walks/runs/waving, 3,077 moves):
  CC BY-NC-ND — out (NC + ND).
- **LAFAN1** (Ubisoft): CC BY-NC-ND — out.
- **BMLmovi / BMLrub, Eyes Japan, DanceDB, TotalCapture, AMASS:**
  non-commercial research terms — out. BMLmovi licence explicitly
  bars commercial use and training for commercial use.
- **GRACE video database:** CC BY 4.0 article, 26 actors, but it is
  video of locomotion manners (incl. "bowing" as a way of moving
  across space) + iconic gestures, not skeletal mocap, and bowing-
  locomotion ≠ standing bow packet. Not a drop-in clip source.
- No other CC BY skeletal dataset with labelled standing bow +
  standing wave from multiple subjects was found in this search.
  Absence here is "not found", not proof none exists.

## 4. Minimal clip set needed

Distinguish two bars. Confusing them is how pseudo-proof happens.

**A. Practise material (learn the form, no generalisation claim):**
per action, ≥3 person-clusters, ≥3 repetitions each where available,
each rep still→act→still. Current clean holdings almost reach this
for wave (100STYLE actor + CMU 111/113 + 141, +106 if label accepted)
and do **not** reach it for bow (111/113 cluster + ACCAD Male2
transition = 2 clusters, no clean still-bow-still reps).

**B. Unseen-person exam (claim it works for a new person):**
per action, ≥5 person-clusters total as a floor (more is better),
with at least 2 whole clusters never seen in practise, ≥3 reps per
cluster, balanced bow/wave/abstain foils from the same clusters.
Current clean sources cannot supply this for bow, and only
borderline for wave. Say so; do not lower the bar silently.

Per-clip requirements (both bars):

- Start still ≥0.5 s and end still ≥0.5 s, standing, facing a
  declared direction; feet planted for bow/wave packet.
- Full arc in one clip: prepare → onset → apex/hold or oscillation
  → return → still. No clip that starts mid-bow or ends bent.
- Wave: ≥2 full side-to-side oscillations, hand clearly up;
  record hand side, height, oscillation count.
- Bow: record pitch depth, hold time, arm placement; head down
  with torso, not head-only.
- Same-cluster foils: stand/idle, crouch or pick-up (bow foil),
  curtsey/dance/sit (abstain), traffic/point wave if used at all
  labelled as not-greeting.
- Metadata per clip: dataset, subject/cluster id, trial id, licence,
  variant tags, phase timings, skeleton, fps, provenance hash.
  A clip without cluster id cannot be split honestly.

Smallest next download **if the owner orders it** (not done here):
CMU individual trials only — 111_02, 113_02, 111_37, 113_27,
141_16, 106_16, plus same-subject foils 111_04/113_03/141_26
(curtsey), one dance and one sit trial — and ACCAD Male 2 Martial
Arts Stances subset (15 files) or Male2 BVH bundle only if the
stances subset lacks usable BVH. No whole-database zips, no SFU,
no AMASS, no NC sets. CMU provenance caveat must be re-checked at
download time; if only a mirror is reachable, it stays conditional.

## 5. Preparing sections W=15

Local convention (`CLEAN_DATA.md`): 15 fps, non-overlapping
W=15 sections = 1.0 s each, root-relative, height-normalised,
canonical joints. A bow or wave takes ~2–4 s, so **one section is
never the whole act**. Preparation rules:

1. Trim/pad to still→act→still first; annotate phases in seconds
   (still, onset, apex/hold or oscillation, return, still) before
   cutting. Cutting first and labelling after invents boundaries.
2. Cut non-overlapping W=15 sections anchored at clip start (or at
   onset with declared offset — pick one, record it). Keep every
   section's clip id, cluster id, phase span, and whole-clip purpose
   label. A section covering only still is `still`, not bow/wave,
   even inside a bow clip.
3. Sections straddling a phase boundary get a mixed/transition tag
   or abstain for phase scoring; never force a single clean label.
4. Keep root trajectory separate from root-relative pose (walking-
   wave and walk-to-bow must not teach "bow = moving forward").
5. Resample to 15 fps with declared method; CMU/ACCAD source rates
   differ, and wave oscillation aliases if downsampled carelessly —
   check oscillation survives at 15 fps before scoring it.
6. No overlapping windows for exam material. Overlap may be used
   for practise augmentation only if labelled as augmentation,
   never counted as more examples.
7. Mirror-flip (left/right hand wave) is augmentation of the same
   rep, not a new rep or subject. Same for speed warps and noise.
8. Report sections, clips, reps, and person-clusters as four
   separate numbers, always. The exam N is clusters/clips.

## 6. Split by subject

- Split unit = **person-cluster**, assigned before any section
  cutting. All clips, reps, sections, mirrors, and warps of a
  cluster stay in one partition. Cutting windows first and splitting
  after leaks near-duplicates across train/test.
- Cluster, not subject number: CMU 111+113 = one cluster until
  disproven; 100STYLE all styles = one cluster; ACCAD Female1,
  Male1, Male2 = three clusters. Dataset is also a confound: if
  bow is mostly CMU and wave mostly 100STYLE, the system can learn
  skeleton/source instead of action. Balance actions within source
  where possible and report per-source results.
- With so few clusters, use leave-one-cluster-out and report each
  held-out cluster separately. A pooled average over sections hides
  the only question that matters: did it work on a person it never
  saw? With 2 bow clusters, leave-one-out is a diagnostic, not proof.
- Foils/abstain clips follow their cluster's partition too; a seen
  person's dance in test is not unseen-person abstention evidence.

## 7. Pseudo-replication risks (the main danger here)

- **Sections ≠ examples.** 1,740 sections from few people is still
  few people. Effective N for generalisation = person-clusters;
  for form learning, at most independent reps.
- **Reps ≠ subjects.** Ten bows by one woman teach her bow.
- **Subject numbers ≠ people** (CMU warning; 111/113 case).
- **Styles ≠ subjects** (100STYLE: 100 styles, 1 actor).
- **Augmentation ≠ data.** Mirror/warp/noise/overlap multiply rows,
  not evidence. Counting them inflates confidence without information.
- **Source leakage:** skeleton proportions, fps, marker noise, and
  root-motion conventions identify the dataset; action labels
  correlated with source will be "learned" as source.
- **Transition leakage:** walk-to-bow sections labelled bow teach
  walking; still sections labelled wave teach standing. Phase
  labelling (§5) is the guard.
- **Label leakage by relabelling:** calling conversation gestures
  or traffic wave "wave/hello" because we need examples manufactures
  the category. Our labels must be marked as ours, with inspection
  evidence, or the clip stays unlabelled/abstain.
- **Burned material:** clips already used in earlier races/exams
  cannot become fresh exam material by re-cutting into W=15 sections.

## 8. Recommendation

1. Hello stays unknown/abstain. Wave packet may be described as
   greeting-wave; no separate hello claim.
2. Wave practise can proceed on existing + named CMU trials if
   download is ordered; unseen-person claim stays bounded by
   ~3–4 clusters.
3. Bow is the gap: 2 clusters, one transitional/martial. Practise
   diagnostic only; no unseen-person bow claim from clean data
   found. Filling bow properly needs either a new clean source not
   found here, or owner-ruled capture later — which the owner has
   currently ruled out ("search without letting you see me"), so
   the gap stays open and named, not papered over.
4. SFU/AMASS/NC sets stay out. Smallest-subset download list is in
   §4 if ordered; nothing was downloaded for this handoff.

## Sources

- ACCAD MoCap System and Data (bundles + CC BY 3.0):
  https://accad.osu.edu/research/motion-lab/mocap-system-and-data
- ACCAD Female 1 Gestures PDF (Urban/Wait/Conversation/Random/Cartwheel):
  https://accad.ohio-state.edu/sites/accad.osu.edu/files/ACCAD_mocap_Data_Female_1_Gestures.pdf
- ACCAD Male 2 PDF (Walk to bow / Bow to ready):
  https://accad.osu.edu/sites/accad.osu.edu/files/ACCAD_mocap_Data_Male_2.pdf
- ACCAD Male 2 Martial Arts Stances PDF:
  https://accad.ohio-state.edu/sites/accad.osu.edu/files/ACCAD_mocap_Data_Male2_MartialArtsStances.pdf
- CMU Mocap homepage (free for all uses; same person, multiple numbers):
  https://mocap.cs.cmu.edu/
- CMU wave keyword search (13/14 traffic, 111_37, 113_27, 141_16):
  http://mocap.cs.cmu.edu/search.php?subjectnumber=&motion=wave
- CMU subject 111 (111_02 Bow, 111_04 Curtsey, 111_37 Wave):
  http://mocap.cs.cmu.edu/search.php?subjectnumber=111
- CMU subject 113 (113_02 Bow, 113_03 Curtsey, 113_27 Wave):
  https://mocap.cs.cmu.edu/search.php?subjectnumber=113
- CMU subject 141 (141_16 Wave Hello, 141_26 Curtsey):
  http://mocap.cs.cmu.edu/search.php?subjectnumber=141
- CMU BVH-conversion motions list (106_16 wave hello, 106_26 compound bow):
  https://sites.google.com/a/cgspeed.com/cgspeed/motion-capture/the-motionbuilder-friendly-bvh-conversion-release-of-cmus-motion-capture-database/bvh-conversion-release-motions-list
- 100STYLE (Waving files, CC BY 4.0): https://www.ianxmason.com/100style/
- SFU Mocap (research only, no commercial/resale): https://mocap.cs.sfu.ca/
- BMLmovi licence (non-commercial research only): https://www.biomotionlab.ca/movi/
- Local bounds: `~/workspace/uai/docs/CLEAN_DATA.md`
  (W=15 @15 fps, splits, CMU conditional, pseudo-replication note).

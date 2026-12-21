# Verifier — clean hello / bow / wave dataset search

Date: 2026-12-19. Scope (owner Q1/Q2): clean licensed only, smallest clean
subsets, **no NC, no Mixamo, no owner capture**. No data was downloaded.
Labels: OBSERVED = read on source/search result; INFERRED = licence reading;
UNKNOWN = not established in this pass. Not legal advice.

## Bottom line

- **OBSERVED:** Only three mocap sources in this sweep are commercial-usable
  *and* contain named hello/bow/wave material: **CMU** (conditional custom
  terms), **ACCAD** (CC BY 3.0, bow only), and — hand-authored, not mocap —
  **Quaternius UAL** (CC0, `WAVE`).
- **OBSERVED:** 100STYLE is CC BY 4.0 but locomotion-only (idle/walk/run/
  sidestep/transitions); no hello/bow/wave clip type exists in it.
- **OBSERVED:** Every speech-gesture / SMPL-family candidate (AMASS, GRAB,
  BEAT/BEAT2, TalkSHOW/SHOW, Trinity, GENEA, ZEGGS, EgoBody) and SFU,
  BMLrub/BMLmovi, NTU RGB+D are NC / research-only / academic-only.
  Kinetics annotations are CC BY 4.0 but the underlying YouTube videos are
  not cleared — not clean.
- **Recommendation (smallest clean):** see §3.

## 1. Table

| Dataset | Licence exact (OBSERVED) | Commercial / model training? | hello/bow/wave present? | Smallest download | Source URL |
|---|---|---|---|---|---|
| ACCAD Open Motion Project | CC BY 3.0 Unported | Yes / Yes (INFERRED: CC BY permits any purpose incl. commercial, with attribution) | **Bow yes** (Male 2: "Walk to bow", "Bow to ready"); wave/hello **not named** in Female 1 (81 files: …"Conversation gestures", "Random stuff") or Male 2 lists; **no Female 2 / Male 3 subject exists on page** — only Female 1, Male 1, Male 2 | Male 2 BVH zip (149 files) for bow; size UNKNOWN. Female 1 Gestures = 6 C3D files (contents unnamed in list) | https://accad.osu.edu/research/motion-lab/mocap-system-and-data ; https://accad.osu.edu/sites/accad.osu.edu/files/ACCAD_mocap_Data_Male_2.pdf ; https://accad.osu.edu/sites/accad.osu.edu/files/ACCAD_mocap_Data_Female_1.pdf |
| 100STYLE | CC BY 4.0 International | Yes / Yes (INFERRED, attribution) | **No** — movement types only FW/BW/FR/BR/SW/SR/ID/TR1-3 across 100 locomotion styles; no greeting/bow/wave type | Individual `<Style>_<Movement>.bvh` files; full zip ~1.4 GB (secondary source) | https://www.ianxmason.com/100style/ |
| CMU Graphics Lab Mocap | Custom: "free for all uses… You may include this data in commercially-sold products, but you may not resell this data directly, even in converted form" | Commercial product **yes, conditional**; model training not named — INFERRED allowed as product inclusion, **not** dataset resale/redistribution as data. Flagged conditional, not CC | **Yes, all three:** 141_16 "Wave Hello"; 111_02 & 113_02 "Bow"; 111_37 & 113_27 "Wave"; also 13/14 "direct traffic, wave" | **Per-trial files** (AMC + subject ASF, or C3D) — smallest of all candidates; byte size UNKNOWN. Full C3D set >4 GB (secondary) — do not take it | https://mocap.cs.cmu.edu/ ; http://mocap.cs.cmu.edu/search.php?subjectnumber=141 ; https://mocap.cs.cmu.edu/search.php?subjectnumber=113 ; http://mocap.cs.cmu.edu/subjects/141/ |
| SFU Mocap | Custom: "free for research purposes. The data cannot be used for commercial products or resale" | **No / No** | Greeting/wave reported in secondary use, irrelevant — licence fails Q1 | n/a (excluded) | https://mocap.cs.sfu.ca/ |
| Edinburgh Locomotion Mocap (ELMD) / Emotion-Gait | UNKNOWN — no licence statement found in this pass; locomotion/gait only (1,835 gait sequences) | NOT ESTABLISHED → excluded under clean-only rule | No (gait) | n/a | https://service.tib.eu/ldmservice/dataset/edinburgh-locomotion-mocap-database |
| BMLrub / BMLmovi | Custom non-commercial: sole purpose non-commercial research/education/art; commercial + training-for-commercial prohibited (BMLmovi licence text; BMLrub grouped under same lab terms in secondary sources) | **No / No** | UNKNOWN, irrelevant | n/a | https://www.biomotionlab.ca/Data/Licenses/licenseBMLmovi.pdf |
| KIT Whole-Body / KIT-ML | No open licence established; account required; "freely available to the whole scientific community"; imported CMU motions retain CMU provenance | NOT ESTABLISHED → excluded (use CMU originals instead) | Bow/Wave present only as imported CMU 113 trials | Per-file after registration; size UNKNOWN | https://motion-database.humanoids.kit.edu/faq/ ; https://motion-database.humanoids.kit.edu/details/motions/1129/?listpage=147 |
| GRAB | MPI custom: non-commercial scientific research/education/art only; training for commercial prohibited | **No / No** | No (object grasping) | n/a | https://grab.is.tue.mpg.de/license.html |
| AMASS (incl. SMPL/SMPL+H) | MPI Dataset Copyright License for non-commercial scientific research; commercial use + training for commercial explicitly prohibited; separate commercial licence via MPI | **No / No** (without paid MPI licence) | Contains bow/wave via constituent sets (incl. CMU/SFU/BMLrub) but licence fails Q1 | ~43 GB compressed (secondary); per-constituent downloads exist but excluded | https://amass.is.tue.mpg.de/license.html |
| HumanML3D / KIT-ML | Repo MIT, but data derived from AMASS/HumanAct12; AMASS distribution policy blocks direct data distribution (scripts to rebuild from AMASS) | **No** for the motion data (inherits AMASS NC) | Text descriptions include wave/bow-type motions (INFERRED) but licence fails | Scripts only | https://github.com/EricGuo5513/HumanML3D |
| NTU RGB+D 60/120 | Research-only release agreement; non-commercial research only (secondary sources; signed agreement) | **No / No** | Yes: "hand waving", "nod head/bow" classes — licence fails | Skeleton-only subset exists; excluded | https://github.com/shahroudy/NTURGB-D |
| Kinetics | Annotations/links CC BY 4.0; underlying videos are third-party YouTube uploads, rights stay with uploaders | **No** (video layer not cleared) | Waving-type classes exist (INFERRED) — rights fail | Link lists only | https://www.edgepedia.org/kinetics-dataset |
| EgoBody | CC BY-NC-SA 4.0 + additional terms; "only for acedemic purposes" [sic] | **No / No** | No named greeting clips established | n/a | https://egobody.ethz.ch/ |
| BEAT / BEAT2 | Ambiguous/conflicting tags (Apache-2.0 mirror vs "Non-commercial license" official page; CC BY-NC-SA reported for BEAT2) → NOT ESTABLISHED clean | **No** under clean-only rule | Co-speech gesture, no named hello/bow/wave clips established | n/a | https://huggingface.co/datasets/prateek-0-gupta/beat-audio2blendshape ; https://www.emergentmind.com/topics/beat2-dataset |
| TalkSHOW / SHOW | "released for research purposes"; commercial licensing via MPI contact; SMPL-X registration also required | **No** without MPI commercial licence | No named clips; reconstructed from YouTube (extra rights layer) | SHOW_dataset_v1.0.zip after login; size UNKNOWN | https://talkshow.is.tue.mpg.de/ |
| Trinity Speech-Gesture | Custom non-commercial research licence; commercial + training-for-commercial prohibited | **No / No** | Co-speech only, no named clips | n/a | https://trinityspeechgesture.scss.tcd.ie/ |
| GENEA (2020/2022/2023) | 2020 built on Trinity → Trinity NC licence; challenge data under signed licence agreement | **No / No** | No named clips | n/a | https://genea-workshop.github.io/2020/ ; https://people.kth.se/~ghe/pubs/txt/kucherenko2020genea-readme.txt |
| ZEGGS (ZeroEGGS) | Ubisoft © all rights reserved in repo; no permissive data licence established in this pass | NOT ESTABLISHED → excluded | 19 motion styles, monologue; no named hello/bow/wave | n/a | https://github.com/ubisoft/ubisoft-laforge-ZeroEGGS |
| Quaternius Universal Animation Library 1/2 (own candidate) | CC0 — "Free to use in personal, educational and commercial projects. (CC0 License)" (secondary-verified) | Yes / Yes | **Wave yes** (`WAVE` named in UAL2); "bow" clips are archery (Bow_Aim/Shoot), **not bowing**; hello = wave only. Hand-authored animation, not mocap | Single pack download; size UNKNOWN | https://github.com/khavee-ai/khavee-sdk/blob/HEAD/.planning/phases/wayfinder-map-1-animation-architecture/ASSET-RESEARCH.md |

## 2. Notes / traps

- **ACCAD remaining subjects:** OBSERVED page lists Female 1, Male 1, Male 2
  only — there is no Female 2 to check. Bow is in Male 2's martial-arts
  sequence ("Walk to bow" → "Bow to ready"), i.e. a dojo bow, context-bound.
  Female 1 "Conversation gestures" (6 C3D) might contain wave-like motion —
  UNKNOWN until inspected; do not claim hello/wave from the name.
- **CMU conditional status:** the no-resale clause is the binding condition.
  Training a model whose *product* ships is INFERRED permitted; publishing
  the clips (even converted to BVH/2D landmarks) as a dataset is the
  prohibited act. Keep attribution text the lab requests.
- **Derivative-laundering trap:** HumanML3D (MIT repo), KIT (CMU imports),
  AMASS constituents, BEAT mirrors (Apache tag) do not clean the underlying
  data. Licence follows the motion, not the wrapper.
- **"Bow" ambiguity:** archery bow (Quaternius, CMU 79_86 "shooting bow and
  arrow") ≠ bowing. Only CMU 111_02/113_02 and ACCAD Male 2 are bowing.

## 3. Recommendation — smallest clean subset

**Tier 1 (all three actions, mocap, smallest bytes): CMU per-trial only**
- `141_16` Wave Hello (hello + wave in one), `113_02` Bow, `113_27` Wave
  (same subject for bow+wave), optionally `111_02`/`111_37` as second
  performer. Take AMC + ASF per subject (or C3D if marker data preferred).
  Condition: no dataset resale/redistribution; keep CMU acknowledgment.

**Tier 2 (strict CC/CC0 only, if CMU custom terms are ruled not clean):**
- Bow: ACCAD Male 2 BVH zip (CC BY 3.0) — extract only Walk-to-bow /
  Bow-to-ready.
- Wave/hello: Quaternius UAL2 `WAVE` (CC0, hand-authored — disclose as
  non-mocap reference, not captured acting).
- Gap under Tier 2: **no clean CC mocap hello exists in this sweep** —
  that absence is the finding; do not fill it with NC data.

**Do not download:** AMASS, SFU, BML, GRAB, NTU, Kinetics videos, EgoBody,
BEAT/BEAT2, TalkSHOW/SHOW, Trinity/GENEA, ZEGGS, HumanML3D data, KIT,
Edinburgh — NC, research-only, or licence not established.

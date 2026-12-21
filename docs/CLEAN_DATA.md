# Clean licensed practise material — Q1/Q2 (2026-12-19)

Owner rulings: Q1 clean licensed + own capture; Q2 yes download
smallest clean subsets. No NC, no Mixamo. Team: verifier
`team_handoffs/VERIFIER_CLEAN_DATA.md`, researcher
`team_handoffs/RESEARCHER_CLEAN_DATA.md`, reviewer
`team_handoffs/REVIEWER_CLEAN_DATA.md`.

## Short plain card
> Clean acting material downloaded: real people walking, gestures,
> standing, crouching, proud/depressed/old styles.
> 174 clips, 1,740 practise sections. Not trained yet, not acting.
> AIST dance held out: licence conflict, not clean enough.
> Your own capture still needed later for her likeness/words.

## Downloaded (raw local only, `data/external/`, gitignored)
- **100STYLE** CC BY 4.0, credit "The 100STYLE Dataset - Ian Mason":
  10 individual BVH (Neutral FW/ID/FR, Proud, Depressed, Elated, Old,
  ArmsFolded, Waving, March FW) + Frame_Cuts/Dataset_List from
  https://www.ianxmason.com/100style/ — 51 MB (not 1.5 GB zip).
  One actor, locomotion only; unseen-style exam only.
- **ACCAD Open Motion Project** CC BY 3.0, credit ACCAD/The Ohio
  State University: Female1_bvh.zip (81 clips, 5,171,377 B) +
  Male1_bvh.zip (69 clips, 3,283,636 B) from accad.osu.edu — 8.1 MB.
  Labelled actions incl. Stand/Sway/Look/PickUpBox/ConversationGestures.
- **CMU Mocap** free-use, may include in commercial products, may
  NOT resell data even converted; acknowledgement mocap.cs.cmu.edu,
  NSF EIA-0196217. Official server returned empty reply (no crawl
  attempted); 4 new clips (14_01, 15_01, 54_01, 60_01) via documented
  Bruce Hahne BVH conversion mirror una-dinosauria/cmu-mocap, plus
  10 existing burned clips (train/dev only, marked burned).
- **AIST++ annotations: HOLD / quarantined.** Annotations CC BY 4.0
  (Google) but underlying AIST Dance DB terms require commercial
  licence for products/models from its use; conflict unresolved on
  official pages (verifier §4). Downloaded ONLY splits.zip +
  ignore_list.txt + cameras.zip metadata (52 KB) into
  `data/external/aist_quarantine/`; NO motions/keypoints/video/music,
  excluded from practise material. Needs AIST written clearance or
  owner research-only re-ruling before any training use.
- Licence pages archived `data/external/licences/` (CMU page fetch
  failed empty-reply; terms from prior verified record + verifier).

## Practise material prepared (no training)
`examples/clean_data/prepare.py` → `practise_material.npz`
(sha256 7e7c43f4…58258), `manifest.json`, `sections.json`,
`SHA256SUMS.txt` (35 raw files hashed).
174 clips, 27,228 frames @15 fps, canonical 17 joints, FK,
root-relative, height-normalised, cap 900 frames/clip,
1,740 non-overlapping W=15 sections (train 935 / val 212 / test 593).
Splits by style/subject/clip, never random frames:
100STYLE test=Proud/Depressed/Old styles; ACCAD train=Female1,
test=Male1 subject; CMU val=14/15, test=54/60 fresh subjects,
burned 10 train/dev only. 0 parse errors, all finite.

## Bounds
Material only — no practise/training run, no acting claim, step3
unseen FAIL stands, likeness/anatomy UNKNOWN, owner UNJUDGED.
CMU action labels unknown (except 35_01 walk); 100STYLE one actor;
ACCAD only 2 subjects; mocap→avatar transfer unproven (researcher
§6); representation coord_frame mismatch must be handled by adapter,
not silent pour-in. Raw CMU must not be redistributed/sold as data;
public repo gets manifest/hashes/attribution only unless owner rules.
Next: practise run on this material with controls (freeze/mean-label/
shuffled), params << sections, or own capture session (Q3).

## Reviewer downgrade + attribution (must travel with material)
Reviewer CONDITIONAL PASS, clean DOWNGRADED: 100STYLE+ACCAD fully
evidenced; CMU conditional (mirror provenance, CMU terms page not
archived — server empty reply). Derived npz now gitignored; never
sync/redistribute converted CMU. Sections are pseudo-replication
(93% train from 2 people); report per-exam/per-group, never pooled.
Attribution: "The 100STYLE Dataset - Ian Mason (Mason, Starke,
Komura 2022), CC BY 4.0 https://creativecommons.org/licenses/by/4.0/
changes: FK, canonical joints, resampled, normalised";
"Open Motion Project by ACCAD / The Ohio State University, CC BY 3.0
https://creativecommons.org/licenses/by/3.0/ changes as above";
"The data used in this project was obtained from mocap.cs.cmu.edu.
The database was created with funding from NSF EIA-0196217."

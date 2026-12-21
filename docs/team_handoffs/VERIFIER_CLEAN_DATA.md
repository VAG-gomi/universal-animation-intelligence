# VERIFIER — Clean licensed motion data (CMU / 100STYLE / ACCAD / AIST++ annotations)

Role: Verifier. Date checked: 2026-12-19.
Owner rulings taken as given: Q1 = clean licensed + own capture only;
Q2 = yes, download smallest clean subsets; no NC, no Mixamo.
**Nothing was downloaded for this report.** Licence text below is paraphrased
from the primary/official pages listed; this is a licence reading, not legal advice.

## Verdict summary

| Dataset | Commercial ML training? | Licence | Smallest clean subset | Size |
|---|---|---|---|---|
| CMU Graphics Lab Mocap DB | **YES, with condition** — no resale of the data itself, even converted | Custom free-use terms (no formal licence name) | `allasfamc.zip` (ASF/AMC only; skip C3D/MPG/AVI) | Not stated on official page (C3D set alone is >4 GB — do not fetch it) |
| 100STYLE | **YES, with attribution** | CC BY 4.0 | Individual BVH files from author page, or `100STYLE.zip` (skip the 14.8 GB labelled set) | `100STYLE.zip` = 1.5 GB; labelled = 14.8 GB (avoid) |
| ACCAD Open Motion Project | **YES, with attribution** | CC BY 3.0 Unported | BVH bundles only (e.g. Male 1, 69 files; Female 1, 81 files); skip C3D/TXT/MOV | Not stated on official page |
| AIST++ annotations | **CONDITIONAL — NOT clean for a commercial product yet** (see §4) | Annotations: CC BY 4.0 (Google LLC); underlying AIST Dance DB: separate restrictive terms | Annotations only (motions/keypoints); never videos/music | Not stated on official page |

CC BY (3.0 and 4.0) in plain terms: share and adapt the material for any
purpose, including commercially, provided you give appropriate credit, link
the licence, indicate changes, do not imply endorsement, and add no extra
legal/technological restrictions on others' licensed use. Neither version
contains any prohibition on ML training. Official deeds:
https://creativecommons.org/licenses/by/4.0/ and
https://creativecommons.org/licenses/by/3.0/

---

## 1. CMU Graphics Lab Motion Capture Database

- Official home / terms: https://mocap.cs.cmu.edu/
- Official FAQ (bulk download + reuse): https://mocap.cs.cmu.edu/faqs.php
- Smallest sanctioned bulk file: `http://mocap.cs.cmu.edu/allasfamc.zip`
  (all ASF skeletons + AMC motions; 2,605 trials). Size not published on the
  official pages — record actual bytes + hash at download time.
- Do NOT fetch: the C3D zips (`allc3d_*.zip`, >4 GB total), `allavi.zip`,
  MPG zips — not needed for skeleton-motion training.
- Licence paraphrase (homepage): the dataset is free for all uses / free for
  research; you may include the data in commercially sold products, but you
  may not resell the data directly, even in converted form. FAQ adds: the
  motion data may be copied, modified, or redistributed without permission.
  Published work is asked (not strictly required) to carry the acknowledgment
  naming mocap.cs.cmu.edu and NSF grant EIA-0196217, and to send the citation
  to the lab.
- ML-training reading: training a model and shipping it inside a sold product
  fits "include in commercially-sold products." The hard edge is the no-resale
  clause: do not sell or ship the clips themselves (raw, converted to BVH, or
  as a bundled dataset) as data. Keep raw CMU files out of any public repo
  release that could read as data redistribution-for-value; attribution line
  goes in credits regardless.
- Risks / notes:
  - Custom terms, not a standard licence — keep a dated copy/screenshot of the
    homepage + FAQ text with the dataset manifest.
  - Site explicitly asks users not to crawl it; use the single zip (or a few
    hand-picked subject/trial files), never a scraper.
  - Data quirks (official notes): ASF/AMC lengths are inches scaled by 0.45 —
    multiply by 0.056444 for metres; finger/thumb joints are not captured
    (ignore); toe/hand joints noisy; same person may appear under several
    subject numbers; higher-numbered subjects are generally higher quality.
  - Third-party BVH conversions (e.g. cgspeed) are conversions of this grant,
    not a separate licence — prefer the primary ASF/AMC to keep provenance clean.

## 2. 100STYLE (Mason, Starke, Komura 2022)

- Official author page (licence + per-file BVH table):
  https://www.ianxmason.com/100style/
- Official archive record: https://zenodo.org/records/8127870
  - `100STYLE.zip` — 1.5 GB, md5 `3cf627852fd8192024c04a8d0ef49583` (original BVH)
  - `100Style-Labelled-Data.zip` — 14.8 GB (processed features) — **do not download**;
    we derive our own features.
- Smallest subset option: individual `<Style>_<Movement>.bvh` files linked in
  the table on the author page (e.g. only Neutral + a few styles × FW/FR/ID),
  plus `Frame_Cuts.csv` / `Dataset_List.csv` linked there. Exact per-file
  Google Drive URLs are on that page; take them from the page at download
  time rather than from any mirror.
- Licence paraphrase: CC BY 4.0. Author page asks academic users to cite the
  paper (doi 10.1145/3522618) and creative/commercial users to credit
  appropriately, e.g. "The 100STYLE Dataset - Ian Mason".
- ML-training reading: CC BY 4.0 permits commercial adaptation with
  attribution; no ML restriction. Credit + licence link + "changes made"
  note must travel with any shipped product/model card.
- Risks / notes:
  - One actor, locomotion/idle/transitions only, 100 styles, 60 fps, 28-bone
    skeleton, unedited BVH with T-pose head/tail frames (use Frame_Cuts).
    Style diversity is high; body/identity diversity is one person — do not
    claim generalisation across bodies from this set.
  - Avoid unofficial derivatives (retargeted FBX/BVH, SOMA conversions) as the
    source of record; they add a second provenance layer for no licence gain.

## 3. ACCAD Open Motion Project (Ohio State University)

- Official page (data + licence footer):
  https://accad.osu.edu/research/motion-lab/mocap-system-and-data
- Smallest useful subsets: the BVH bundles linked on that page —
  Male 1 (69 files), Female 1 (81 files), Male 2 (149 files, includes martial
  arts). Single-figure BVH clips (Quick Walk, Swagger, Spring, Handspring,
  Dog Walk) are the absolute smallest. Skip C3D/TXT/TVD/MOV variants and the
  calibration C3D sets. File sizes are not published on the page — record
  bytes + hashes at download time. Take exact file URLs from the official
  page links at download time (they are not reproduced here because the page
  is the source of record and link targets may move).
- Licence paraphrase: page footer states the Open Motion Project by
  ACCAD/The Ohio State University is licensed under CC BY 3.0 Unported —
  share/adapt for any purpose including commercially, with attribution, no
  endorsement implication, no added restrictions.
- ML-training reading: permitted commercially with attribution
  (e.g. "Motion data: Open Motion Project, ACCAD / The Ohio State University,
  CC BY 3.0", licence link, changes noted).
- Risks / notes:
  - Small, older sample sets; expect cleanup/retargeting; BVH skeletons differ
    from CMU ASF and 100STYLE rigs — normalise to one joint set before mixing.
  - AMASS's SMPL-fitted ACCAD is a different, paid/licensed product — not this
    grant; do not use AMASS fittings under the CC BY reading.
  - Keep a dated copy of the official page footer with the manifest (the
    licence statement lives in the footer, not in the zip files).

## 4. AIST++ annotations — CONDITIONAL, quarantine from the clean commercial set

- Official description + licence: https://google.github.io/aistplusplus_dataset/factsfigures.html
- Official download page: https://google.github.io/aistplusplus_dataset/download.html
- Underlying source terms: https://aistdancedb.ongaaccel.jp/terms_of_use/
- What is clean on its face: Google LLC licenses the **annotations**
  (3D/2D keypoints, camera parameters, SMPL-format motion parameters for
  1,408 dance sequences) under CC BY 4.0 — which by itself permits commercial
  use and ML training with attribution.
- Why it is **not** verified clean for a commercial product:
  1. The annotations are derived from the AIST Dance Video DB. That DB's own
     terms say it is free for research (academic, company, individual), but if
     the DB **or any output developed/obtained through its use — explicitly
     including models, systems and technologies** — is incorporated into or
     used to provide a product/service, a commercial licence agreement with
     AIST must be entered into **before** such use; redistribution of DB
     content is prohibited; an application form is required before using the DB.
  2. AIST++ is precisely such an output of the DB. Whether Google's CC BY 4.0
     grant on the annotations fully clears downstream commercial use against
     AIST's terms is not stated on either official page. A verifier cannot
     resolve that conflict from public text.
  3. The videos/music are **not** CC BY — the download page requires agreeing
     to the AIST Dance DB terms before fetching them. Never download
     videos/images/music (and do not run `downloader.py`) under the clean-data
     ruling.
  4. SMPL-format poses need the SMPL body model to render, which carries its
     own separate (MPI) licensing — if AIST++ is ever used, prefer
     `keypoints3d` (COCO 17 joints) and avoid depending on the SMPL model.
- Verdict: **HOLD.** Do not train the shippable/commercial model on AIST++
  annotations, and do not count it in the clean set, until one of:
  (a) AIST confirms in writing (commercial contact on the terms page) that
      annotation-only use under Google's CC BY 4.0 needs no AIST commercial
      licence, or a commercial licence is obtained; or
  (b) owner explicitly re-rules it as research-only/quarantined data, kept
      out of any commercial training run and labelled as such.
  Internal research use of annotations alone, with CC BY attribution and
  AIST++/AIST Dance DB citation, is the most the public text supports today.
- Smallest subset if/when cleared: annotations archive only from the official
  download page (motions/keypoints3d/cameras/splits/ignore_list), honouring
  `ignore_list.txt`; exact archive URL and size are behind the links on that
  page and were not exposed in text form — capture them at download time.
  Never the video/music downloader path.

---

## Recommended download manifest (smallest clean set, when builder runs)

1. CMU: `http://mocap.cs.cmu.edu/allasfamc.zip` — ASF/AMC only. Size unknown
   until fetched; hash on arrival. No crawling, no C3D/AVI/MPG.
2. 100STYLE: per-file BVH subset from https://www.ianxmason.com/100style/
   (styles/movements chosen by builder) + Frame_Cuts.csv; or, if the full
   style set is wanted, `100STYLE.zip` (1.5 GB) from
   https://zenodo.org/records/8127870 — never the 14.8 GB labelled zip.
3. ACCAD: Male 1 + Female 1 BVH bundles (150 files) from
   https://accad.osu.edu/research/motion-lab/mocap-system-and-data
   (+ Male 2 BVH only if martial-arts/gesture breadth is needed).
4. AIST++: **not in the clean download** — held per §4.
5. Own capture remains the identity/likeness source; none of the above
   licences grant rights in the owner's avatar likeness or vice versa.

Attribution block to ship with any model/product trained on 1–3:
- "The data used in this project was obtained from mocap.cs.cmu.edu. The
  database was created with funding from NSF EIA-0196217." (CMU, requested)
- "The 100STYLE Dataset - Ian Mason (Mason, Starke, Komura 2022), CC BY 4.0"
  + licence link + changes note.
- "Open Motion Project by ACCAD / The Ohio State University, CC BY 3.0"
  + licence link + changes note.

## Residual risks (all datasets)

- Licence pages can change; archive dated copies of each official page with
  the dataset manifest before training, and re-check before any commercial release.
- CC BY covers copyright/database rights the licensor holds; it is not a
  warranty about performer/personality rights. These are lab mocap sets
  released for reuse, which is the strongest available signal, but no dataset
  here should be marketed as endorsing the product.
- Model-weight memorisation: CC BY sets may be redistributed with attribution;
  CMU data may not be resold as data even converted — do not ship raw or
  converted CMU clips, and do not present extracted clips as a dataset product.
- Mixing rigs (CMU ASF, 100STYLE 28-bone, ACCAD BVH) needs one canonical
  skeleton + documented retargeting; licence cleanliness does not imply
  format compatibility.

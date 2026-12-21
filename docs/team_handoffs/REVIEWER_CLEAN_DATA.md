# REVIEWER — Clean licensed practise material (independent, 2026-12-19)

Read: `docs/CLEAN_DATA.md`, `VERIFIER_CLEAN_DATA.md`,
`RESEARCHER_CLEAN_DATA.md`, `examples/clean_data/{prepare.py,
manifest.json,sections.json,SHA256SUMS.txt}` + raw inventory under
`data/external/`. No downloads, no training. All counts/hashes below
recomputed mechanically, not copied from the claims.

## Verdict: CONDITIONAL PASS as practise material; clean claim DOWNGRADED

Counts, hashes, splits, quarantine and burned handling verify exactly.
"Clean" is fully evidenced only for 100STYLE + ACCAD. CMU rests on a
third-party mirror with no archived CMU terms, and the derived `.npz`
is a redistribution hazard if synced. Material may be practised on
locally under the bounds below; it is **not** yet clean-for-publication
or a commercial-ship claim, and no acting/step3 claim is licensed
(step3 unseen FAIL stands, likeness/anatomy UNKNOWN, owner UNJUDGED).

## Verified (OBSERVED, recomputed)

- **Counts exact:** 174 clips (ACCAD 150 = Female1 81 train + Male1 69
  test; 100STYLE 10 = 5/2/3 train/val/test; CMU 14 = 10/2/2),
  27,228 frames @~15 fps, 1,740 W=15 sections (935/212/593), 0 errors.
  Section count recomputed from `frames_out`; sections non-overlapping
  within every clip; every clip yields ≥1 section.
- **Hashes exact:** all 35 `SHA256SUMS.txt` entries verify against raw
  files and cover the whole raw inventory (100STYLE 12, ACCAD 2 zips,
  CMU 14, AIST quarantine 3, licences 4 — nothing unlisted, nothing
  missing). ACCAD zip sizes match the doc byte-for-byte
  (5,171,377 / 3,283,636 B; 81/69 BVH inside, BVH only).
  `practise_material.npz` sha256 `7e7c43f4…58258` matches CLEAN_DATA;
  348 arrays = 174×(pos+root), all finite, shapes `(frames,17,3)`,
  hips exactly 0 (root-relative as claimed), pos max |v| 0.93.
- **Frame cuts real:** all 10 100STYLE `frames_raw` = Frame_Cuts
  STOP−START exactly. Cap 900 frames/clip applied (9/10 clips capped).
- **Splits are group splits, no frame leakage:** no clip in two splits,
  no duplicate clip ids or content hashes; ACCAD subject-disjoint
  (Female1 train / Male1 test), CMU subject-disjoint, 100STYLE
  style-disjoint (Proud/Depressed/Old test, Elated/Waving val).
- **Burned handled:** the 10 pre-existing CMU clips are exactly the
  `burned=true` set and all sit in train; fresh 14/15 = val,
  54/60 = test, `burned=false`. No burned clip in val/test.
- **AIST quarantine real:** `aist_quarantine/` holds only
  `splits.zip` + `cameras.zip` + `ignore_list.txt` (44,965 B total);
  zip contents are split lists and camera JSON only — no motions,
  keypoints, video, music or SMPL. Zero AIST clips in manifest,
  sections or npz keys (only the exclusion note). HOLD honoured.
- **No NC, no Mixamo:** sources/licences in manifest are only
  CC BY 4.0 (100STYLE), CC BY 3.0 (ACCAD), CMU free-use; archived
  licence pages contain the matching `licenses/by/4.0` and
  `licenses/by/3.0` links. No Mixamo/NC/SMPL string or source anywhere
  in prepare.py, manifest or sections.
- **Axes compatible:** head−hips median is +Y in all three datasets —
  no up-axis mismatch was silently mixed.

## Refutations / downgrades (trying to break the clean claim)

1. **CMU provenance is the weak link (must-fix for "clean").** Clips
   came from the una-dinosauria/Bruce Hahne BVH mirror, not CMU;
   verifier said prefer primary ASF/AMC. No CMU licence page is
   archived (fetch failed), no mirror licence/readme archived, manifest
   source is a string with no URL. CMU cleanliness therefore rests on
   the prior verified record + verifier paraphrase, not primary text
   in hand. Label CMU **conditional**, not verified-clean, until the
   CMU terms page is archived (or clips re-fetched from CMU).
2. **Redistribution hazard (must-fix before any public sync).**
   `.gitignore` covers `data/external/` only.
   `examples/clean_data/practise_material.npz` contains converted CMU
   motion and is *not* ignored — syncing examples/ would redistribute
   converted CMU data, which the CMU terms and verifier forbid.
   Exclude the npz (or split CMU arrays out) before sync; manifest +
   hashes + attribution only, as CLEAN_DATA already states.
3. **Attribution does not travel with the artifact.** Manifest carries
   licence names but no credit strings ("The 100STYLE Dataset - Ian
   Mason", ACCAD/OSU, CMU/NSF EIA-0196217), no licence links, no
   changes note, no bytes/downloaded_utc/record_hash — thinner than
   the researcher schema. CC BY requires credit with the material.
4. **1,740 sections is pseudo-replication, not N.** Train sections:
   873/935 (93%) from two people (ACCAD Female1 618 + 100STYLE actor1
   255); burned CMU adds 62. Test: 559/593 (94%) from Male1 (379) +
   actor1's 3 held styles (180). Effective subjects: 17 ids total.
   Any practise result must report per-exam, per-group numbers with
   params ≪ sections — pooled train/val/test mixes three different
   exams (unseen-style / unseen-subject / unknown-action), which the
   researcher explicitly forbade pooling.
5. **Split semantics bound each exam:** ACCAD action labels overlap
   train/test (29 labels both sides) — valid unseen-*subject* exam,
   **not** unseen-action. 100STYLE same actor in all splits — unseen
   *style* only. CMU label is `unknown` in all splits (except 35_01
   walk, burned/train) — CMU can supply no action cue and no
   unseen-action claim; same-action/same-person-across-subject-numbers
   risk (verifier) is unresolved. Val is thin: 4 clips, no ACCAD val,
   120/212 val sections are actor1 styles.
6. **Val subjects 14/15 are not pristine.** Race-4 downloaded them,
   excluded them on the size cap and deleted them (`docs/RACE4.md`
   deviation 1) — not scored or tuned on, but previously handled and
   size-known. Acceptable for val; would not be acceptable as test.
   54/60 have no prior mention in docs — genuinely fresh. Disclose
   the 14/15 history wherever val is reported.
7. **Hand-picked holdout:** test/val styles were chosen by name in
   prepare.py, not by hash/random draw. Legitimate, but it is a
   chosen exam — no reselection after seeing practise results, and
   test styles become burned once scored.
8. **Representation bounds:** canonical joints are not anatomically
   identical across datasets (100STYLE LeftShoulder vs ACCAD/CMU
   LeftArm; median hips→head 0.42/0.41 vs CMU 0.32 of normalised
   height) — mapping is declared in the manifest, proportions differ.
   Decimation is plain stride (no anti-alias filter, contra researcher
   schema). 900-frame cap keeps only the first ~60 s after frame-cut
   (Old_FW: 900 of ~3,737 resampled frames) — truncation bias toward
   clip beginnings. Height normalisation is pose-dependent for
   lie/crawl clips. None fatal; all must travel as bounds.
9. **Small doc/hash inaccuracies:** AIST quarantine is 44,965 B, not
   52 KB; 100STYLE BVH total 53.2 MB (50.7 MiB), "51 MB" only as MiB;
   CMU `sha256_text` in manifest hashes newline-normalised text
   (CRLF→LF on read) and does **not** match the raw files —
   SHA256SUMS.txt is the raw-file authority; prepare.py error text
   says "<15" joints, check is <17. Licence archive lacks the AIST
   terms-of-use page (the restrictive document behind the HOLD).

## Conditions before a practise run / sync

- Exclude `practise_material.npz` from any public sync (item 2);
  add the attribution block to manifest + CLEAN_DATA (item 3);
  archive CMU terms when reachable, keep CMU labelled conditional
  until then (item 1).
- Pre-register per-exam reporting (style/subject/CMU-unknown separate,
  never pooled), controls (freeze/mean-label/shuffled), params vs
  effective groups, and the burn rule for test groups once scored.
- Report effective N (subjects/styles/clips) beside section counts;
  disclose 14/15 history, hand-picked styles, first-60s truncation.

## Claim ceiling

Established: a licence-clean-for-local-practise material set exists,
mechanically as described, with AIST correctly quarantined and no
NC/Mixamo contamination. Not established: CMU primary-source
provenance, redistribution cleanliness of the derived artifact,
mocap→avatar transfer, practise efficacy, acting, likeness, anatomy.

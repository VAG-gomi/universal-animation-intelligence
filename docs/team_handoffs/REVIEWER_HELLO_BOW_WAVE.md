# Reviewer — hello / bow / wave clean material (2026-12-19)

Independent audit of `docs/HELLO_BOW_WAVE_DATA.md`,
`examples/hello_bow_wave/{prepare.py,manifest.json,SHA256SUMS.txt}`,
`VERIFIER_HELLO_BOW_WAVE.md`, `RESEARCHER_HELLO_BOW_WAVE.md`.
No download, no training. All numbers below recomputed from disk.

## Verdict: CONDITIONAL PASS (material inventory only)

Hashes, sections, clusters, duplicate exclusion, burned labelling and
hello-abstain all recompute exactly. Downgrades below bind any use:
this is thin practise material, not an unseen-person exam set, and
"clean licence" in the short card overstates the CMU half.

## Recomputed — PASS

- **Hashes:** `sha256sum -c SHA256SUMS.txt` 6/6 OK from `uai/` root.
  Manifest `sha256_raw`/`bytes_raw` match disk for all 5 CMU clips
  (141_16 d428d2c4… 233,582 B; 111_02 a6af93af…; 113_02 ec649ab1…;
  113_27 fa589f0d…; 111_37 96578c57…). ACCAD zip members recomputed:
  D7 4799a559… 111,306 B, D8 5da9be08… 79,371 B — match manifest.
  Total CMU download 1,710,685 B ≈ 1.7 MB as claimed.
- **Duplicate:** 106_16 byte-identical to 141_16 (same sha256, `cmp`
  equal). Absent from manifest clips/sections and from npz keys.
  Correctly excluded — but the duplicate file still sits in
  `data/external/cmu_hello_bow_wave/`; future glob-based prepare
  scripts could silently re-include it. Delete or quarantine-note it.
- **Sections/clusters:** 7 clips, 24 W=15 non-overlapping sections,
  recomputed per clip from `frames_15fps` and section starts — all
  match. bow 2 clips/7 sec/1 cluster (`cmu111_113`); wave 2/5/1
  (same cluster); wave_hello 1/2/1 (`cmu141`); bow_transition 2/10/1
  (`accadMale2`, burned). npz: 14 arrays, shapes = manifest frames
  ×17×3 (+root), all finite, hips root-relative exactly 0.
- **Clusters honest:** 111 pregnant + 113 post-pregnant counted as
  ONE cluster (likely same woman, researcher §3.2) — conservative,
  correct. Total effective N = 3 person-clusters, not 24 sections.
- **Burned ACCAD:** verified in record — D7/D8 were fresh Exam P
  targets in `PURPOSE_STEP4.md` (last-15/first-15 windows, failed,
  "fresh clips now burned"), listed burned again in selector-fix
  handoff. `split=burned, burned=true` on both clips and all 10
  sections is correct; they can never be fresh exam material.
- **Hello abstain:** no `hello` label anywhere in manifest/sections;
  `wave_hello` labelled as wave motor form; manifest and doc state
  ABSTAIN. Researcher semantic argument (hello = intention, wave =
  form; CMU label literally "Wave Hello") is sound.
- **Gitignore:** `.gitignore` contains `data/external/` (covers raw
  BVH + ACCAD zips) and explicit
  `examples/hello_bow_wave/sections_material.npz`. Rule exists.

## Downgrades / conditions (must travel with material)

1. **"Clean licence" overstates CMU.** Only ACCAD is fully clean
   (CC BY 3.0). CMU is conditional custom terms: commercial product
   inclusion yes, resale/redistribution of data *even converted* no,
   acknowledgement required — and these files came via the
   una-dinosauria/Bruce Hahne BVH mirror, not CMU (mirror readme:
   "AFAIK, yes"), with the CMU terms page still not archived
   (empty-reply, per `CLEAN_DATA.md` reviewer downgrade, which this
   doc does not repeat). Short card "real bow + wave-hello clips,
   clean licence" must read "conditional licence" wherever quoted.
   Manifest attribution has CMU text but ACCAD credit lacks
   Ohio State / licence URL / changes note — fix before any sync.
2. **Section labels are whole-clip, phase-blind.** Every W=15 section
   inherits the clip label; no still/onset/apex/return annotation,
   contrary to researcher §5 (still section ≠ bow/wave; boundary
   sections = mixed). Section-label purity is NOT ESTABLISHED.
   Worst case is labelled safely (`bow_transition`, root displacement
   D7 = 2.16 height-units = walking), but those 10/24 sections must
   never be pooled as "bow". Bow/wave sections may contain still.
3. **No exam possible, no split.** All fresh clips `split=train`;
   bow = 1 fresh cluster, wave = 1, wave_hello = 1 different person.
   Pooled greeting-wave = 2 clusters but with person/source confound
   (wave_hello person ≠ wave person; bow person = wave person).
   Any selector result is practise-diagnostic only. Doc states this;
   keep it attached.
4. **`wave_hello` is a de facto separate label.** If a selector
   trains wave vs wave_hello as two classes it learns person/source,
   and hello-abstain is violated in effect. Predeclare merge-or-abstain
   before any practise run; owner ruling still required for merge.
5. **Wave inventory incomplete / verifier error.** Verifier claims
   100STYLE has no wave; researcher and `CLEAN_DATA.md` show
   `Waving_FW` already on disk (CC BY 4.0, 1 actor, walking-wave,
   likely burned). Main doc omits it, so "wave 1 cluster" understates
   holdings while overstating freshness. Reconcile before counting.
6. **Minor claim errors.** Bandai "exact hello/bow/wave but CC BY-NC"
   is unsupported by both handoffs (researcher: walks/runs/waving,
   CC BY-NC-ND). `prepare.py` starts at frame index 1 undocumented —
   ACCAD yields 91/64 frames vs step4's 92/65; section anchor offset
   must be declared. `fps_out` float noise (15.00006) cosmetic.
7. **Reproducibility gaps.** SHA256SUMS covers only 6 CMU raw files —
   not ACCAD members, npz, manifest, or prepare.py. No `.git` exists
   in `uai/` or `workspace/`, so "gitignored" is a rule on paper, not
   tracked-status proof; any public sync must re-verify the staged
   exclusion list (raw BVH, npz, duplicate 106_16) before push.
8. **141 distinctness assumed.** CMU warns same person under multiple
   subject numbers; `cmu141` as a separate cluster is plausible but
   not proven. Cluster counts are upper bounds.

## Bounds confirmed

Material only, no training run found in the example dir, no acting
claim, likeness UNKNOWN, owner UNJUDGED, hello ABSTAIN stands, bow
unseen-person exam NOT possible from this material. Next step
(practise/selector) needs phase annotation or whole-clip scoring,
cluster-honest bars, and the wave_hello merge ruling first.

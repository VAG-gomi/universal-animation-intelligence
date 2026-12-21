# Clean practise 2 — spacing+direction objective, fresh exams (2026-12-19)

## Short plain card
> She practised again, now rewarded for right amount + right direction, not only closeness. Fresh exam clips she never practised on: new walking styles, a new ACCAD person, new CMU people (conditional). A same-size closeness-only twin practised beside her, so we can tell if the new reward itself helped. Still not acting, not her likeness.

**Verdict: FAIL 1/3 exams**

Protocol `docs/CLEAN_PRACTISE2_PROTOCOL.md` sha256 `ca0486a6ad439d697e9d9077926ee955d5c68fcb693a78035310f0a9df3eb07c`; verifier `docs/team_handoffs/VERIFIER_CLEAN_PRACTISE2.md` sha256 `57d29d06aebd4524b521dfd93e9be94bcfb81c394c8f6ea8bdf0093698a687c7` (amendment governs). Split manifest sha256 `67b809c0879a795972d0f4174e4329a08942eb4bc861c9be01afaa99114098bc` (frozen before training); config sha256 `3b81a82f7caeaa0878d16254766deb3148e6f97a2d2aa6eeb3d47146c6079263`; code sha256 `783906c3a7fbcf0e3ce8cc28b8b6068513c064b91e19a0c426069e8f952f21db`.
Exam predictions sha256 `73f91725ae22c8d2b143323fd921a30867684b2019b118cde38c5072ae89f3dc` (written and hashed before any exam scoring).

## Material and split
Counts: {'train': 1666, 'val_accad': 74, 'F1': 120, 'val_style': 60, 'F2': 277, 'F3': 74, 'val_cmu': 17}. Train 1,666 sections (100STYLE old 555 + ACCAD Female1 618 + ACCAD Male1-minus-val-carve 305 + CMU old 188), 161 clips, 17 subjects; 27 parameters vs 1,666 sections / 161 clips / 17 subjects (cap 32; retrieval banned). F1 = 8 unseen 100STYLE FW styles x 15 sections = 120 (effective N = 8 styles, same actor, locomotion only). F2 = ACCAD Male2 pristine unseen subject, tier F2-A (effective N = 1 subject). F3 = 2 fresh CMU subjects, pristine + conditional (every F3 number carries the conditional licence/provenance bound; derived CMU data never redistributed). Val: 2 new 100STYLE styles x30 = 60, ACCAD Male1 carve 74, 1 fresh CMU subject. Style names/descriptions were visible in Dataset_List.csv; motion was never inspected for selection. Acquisition log with every candidate and qualify/reject reason: `examples/clean_practise2/acquisition_log.json`; raw files gitignored under `data/external/`, hashes in `examples/clean_practise2/SHA256SUMS.txt`.

## Objective and dose
Main loss `400*L_pos + 1.0*L_dir + 1.0*L_space`; MSE ablation `400*L_pos`; identical 27-param model/init/data/order-per-seed/dose. Tau = 0.007953 (0.1 x median train true step norm); L_dir-empty train sections = 119. Gradient finite-difference check worst relative error 1.565e-09 (<1e-4 required). Selected dose = 10 epochs (16660 presentations/arm-seed) by frozen val rule; median seed by val = 33 (video only; verdict metrics are median-of-3-seeds per metric). Repetition not shown to help here (frozen >=5% val rule unmet or dose 1).

### Val ladder (median-seed MAE/freeze ratio per subgroup; score = equal-weight mean)
| epochs | val_style | val_accad | val_cmu | score |
|---|---|---|---|---|
| 1 | 0.8300 | 0.9272 | 0.8148 | 0.8573 |
| 5 | 0.8364 | 0.9224 | 0.8251 | 0.8613 |
| 10 | 0.8305 | 0.9166 | 0.8125 | 0.8532 |
| 20 | 0.8301 | 0.9159 | 0.8200 | 0.8554 |
| 50 | 0.8386 | 0.9170 | 0.8266 | 0.8607 |

Val gate at selected dose: **PASS** {'a_each_subgroup_mae_le_095_freeze': True, 'a_equal_weight_le_090_freeze': True, 'b_equal_weight_le_095_shuffled': True, 'c_spacing_055_145_each': True, 'd_cos_ge_020_each': True, 'e_spacing_closer_than_ablation_by_005': True}; equal-weight main/freeze 0.8532, main/shuffled 0.6566.

| val subgroup | n | main MAE/spacing/cos | ablation spacing | shuffled MAE | freeze MAE |
|---|---|---|---|---|---|
| val_style | 60 | 0.0162/0.8849/0.4892 | 0.4802 | 0.0254 | 0.0195 |
| val_accad | 74 | 0.0164/0.9200/0.4089 | 0.4541 | 0.0221 | 0.0179 |
| val_cmu | 17 | 0.0053/0.9510/0.4975 | 0.4648 | 0.0090 | 0.0065 |

## F1 100STYLE unseen styles (pristine, effective N=8 styles) — PASS (B1-B6)
n=120 sections, 8 clips, groups ['Aeroplane', 'Akimbo', 'Angry', 'ArmsAboveHead', 'ArmsBehindBack', 'ArmsBySide', 'Balance', 'BeatChest']. Mean-label match rate 0.000 (vs mean-label; control scalars (71 keys + 1 global) x 7x17x3 = 25704). Near-duplicate context cosine vs train: max 0.9962, median-max 0.9647, exact duplicates 0.

| arm | MAE | MAE median | spacing | direction cos | coverage | net_ratio | net cos |
|---|---|---|---|---|---|---|---|
| main | 0.0178 | 0.0157 | 0.9061 | 0.4513 | 1.0000 | 0.6224 | 0.2385 |
| ablation | 0.0177 | 0.0155 | 0.4890 | 0.4095 | 1.0000 | 0.4317 | 0.3276 |
| shuffled | 0.0274 | 0.0256 | 2.7313 | -0.0215 | 1.0000 | 0.4503 | 0.2267 |
| main_1epoch | 0.0172 | 0.0148 | 1.0325 | 0.3299 | 1.0000 | 0.3700 | 0.4715 |
| freeze | 0.0206 | 0.0183 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 |
| mean_label | 0.0206 | 0.0184 | 0.0365 | -0.0010 | 1.0000 | 0.0343 | 0.0229 |
| cv | 0.0235 | 0.0204 | 1.0350 | 0.1963 | 1.0000 | 1.4637 | 0.2502 |

Per-seed main MAE/spacing/cos: s0.0176/0.9061/0.4576; s0.0179/0.9374/0.4423; s0.0178/0.8874/0.4513. Per-seed ablation: 0.0172/0.5116/0.4334; 0.0177/0.4890/0.4057; 0.0177/0.4784/0.4095.

Bars: {'B1': True, 'B2': True, 'B3': True, 'B4': True, 'B5': True, 'B6': True, 'B7': True, 'cv_guard': True}. Margins: B1 MAE/freeze 0.8646 (<=0.90); B2 MAE/mean-label 0.8640 (<=0.95); B3 MAE/shuffled 0.6501 (<=0.95), shuffled/freeze 1.3299 (>0.90); B4 spacing 0.9061 in [0.60,1.40], shuffled 2.7313, sub-floors pass; B5 cos 0.4513 vs shuffled -0.0215 (>=0.20 and +0.10); B6 every clip <=1.25x freeze True, 8/8 styles win vs freeze (need >=6); B7 spacing gain vs ablation 0.4171 (>=0.10), cos diff 0.0418 (>=-0.02), MAE/ablation 1.0092 (<=1.05); CV guard MAE/CV 0.7574 (<=1.05 else claim downgrades to beats freeze/controls, not trivial extrapolation).

| group | n | main MAE | freeze MAE | main spacing | ablation spacing | main cos | net_ratio |
|---|---|---|---|---|---|---|---|
| Aeroplane | 15 | 0.0195 | 0.0224 | 0.8462 | 0.4578 | 0.3925 | 0.5602 |
| Akimbo | 15 | 0.0150 | 0.0178 | 0.9036 | 0.5071 | 0.5089 | 0.6674 |
| Angry | 15 | 0.0314 | 0.0358 | 0.9401 | 0.4788 | 0.3202 | 0.6539 |
| ArmsAboveHead | 15 | 0.0163 | 0.0192 | 0.9432 | 0.5198 | 0.5052 | 0.6414 |
| ArmsBehindBack | 15 | 0.0143 | 0.0171 | 0.9321 | 0.5137 | 0.5083 | 0.6105 |
| ArmsBySide | 15 | 0.0141 | 0.0175 | 0.8848 | 0.4926 | 0.5262 | 0.6020 |
| Balance | 15 | 0.0149 | 0.0161 | 0.8579 | 0.4687 | 0.4294 | 0.5824 |
| BeatChest | 15 | 0.0172 | 0.0189 | 0.9106 | 0.4863 | 0.3843 | 0.6474 |

Worst clips by main/freeze MAE ratio: 100style__Balance_FW n=15 ratio 0.923 spacing 0.858; 100style__BeatChest_FW n=15 ratio 0.910 spacing 0.911; 100style__Angry_FW n=15 ratio 0.875 spacing 0.940; 100style__Aeroplane_FW n=15 ratio 0.869 spacing 0.846; 100style__ArmsAboveHead_FW n=15 ratio 0.846 spacing 0.943. Full per-clip table in `examples/clean_practise2/results.json`.

## F2 ACCAD Male2 pristine unseen subject, tier F2-A (effective N=1 subject) — FAIL (B1-B6)
n=277 sections, 66 clips, groups ['A', 'B', 'C']. Mean-label match rate 0.986 (vs mean-label; control scalars (71 keys + 1 global) x 7x17x3 = 25704). Near-duplicate context cosine vs train: max 0.9980, median-max 0.9778, exact duplicates 0.

| arm | MAE | MAE median | spacing | direction cos | coverage | net_ratio | net cos |
|---|---|---|---|---|---|---|---|
| main | 0.0208 | 0.0182 | 0.9143 | 0.4053 | 0.8757 | 0.6160 | 0.3127 |
| ablation | 0.0204 | 0.0183 | 0.4710 | 0.4330 | 0.8757 | 0.4620 | 0.3371 |
| shuffled | 0.0294 | 0.0272 | 2.6712 | -0.0087 | 0.8757 | 0.4969 | 0.3099 |
| main_1epoch | 0.0220 | 0.0202 | 1.0543 | 0.3039 | 0.8757 | 0.4708 | 0.3516 |
| freeze | 0.0247 | 0.0238 | 0.0000 | 0.0000 | 0.8757 | 0.0000 | 0.0000 |
| mean_label | 0.0268 | 0.0247 | 0.3423 | -0.0107 | 0.8757 | 0.2734 | -0.0290 |
| cv | 0.0366 | 0.0305 | 1.0359 | 0.0906 | 0.8757 | 1.6422 | 0.0858 |

Per-seed main MAE/spacing/cos: s0.0208/0.9143/0.4053; s0.0208/0.9630/0.3980; s0.0207/0.8911/0.4194. Per-seed ablation: 0.0205/0.4942/0.4381; 0.0204/0.4710/0.4236; 0.0204/0.4666/0.4330.

Bars: {'B1': True, 'B2': True, 'B3': True, 'B4': True, 'B5': True, 'B6': False, 'B7': False, 'cv_guard': True}. Margins: B1 MAE/freeze 0.8423 (<=0.90); B2 MAE/mean-label 0.7735 (<=0.95); B3 MAE/shuffled 0.7064 (<=0.95), shuffled/freeze 1.1922 (>0.90); B4 spacing 0.9143 in [0.60,1.40], shuffled 2.6712, sub-floors pass; B5 cos 0.4053 vs shuffled -0.0087 (>=0.20 and +0.10); B6 every clip <=1.25x freeze False, 51/66 clips win vs freeze (need >=70%); B7 spacing gain vs ablation 0.4433 (>=0.10), cos diff -0.0277 (>=-0.02), MAE/ablation 1.0164 (<=1.05); CV guard MAE/CV 0.5676 (<=1.05 else claim downgrades to beats freeze/controls, not trivial extrapolation).

| group | n | main MAE | freeze MAE | main spacing | ablation spacing | main cos | net_ratio |
|---|---|---|---|---|---|---|---|
| A | 95 | 0.0128 | 0.0140 | 1.0036 | 0.5315 | 0.3437 | 0.6910 |
| B | 124 | 0.0191 | 0.0263 | 0.8561 | 0.4620 | 0.4807 | 0.6031 |
| C | 58 | 0.0372 | 0.0386 | 0.9541 | 0.4563 | 0.2894 | 0.5835 |

Worst clips by main/freeze MAE ratio: accad__Male2_C26_RunToCrouch n=2 ratio 1.690 spacing 1.368; accad__Male2_A1_Stand n=3 ratio 1.655 spacing 1.298; accad__Male2_C19_RunToJumpToWalk n=2 ratio 1.504 spacing 1.759; accad__Male2_A9_Lie n=3 ratio 1.443 spacing 1.369; accad__Male2_C7_RunBackwards n=2 ratio 1.278 spacing 0.882. Full per-clip table in `examples/clean_practise2/results.json`.

## F3 CMU unseen subjects (pristine + conditional) — FAIL (B1-B6)
n=74 sections, 2 clips, groups ['01', '17']. Mean-label match rate 0.000 (vs mean-label; control scalars (71 keys + 1 global) x 7x17x3 = 25704). Near-duplicate context cosine vs train: max 0.9950, median-max 0.9671, exact duplicates 0.

| arm | MAE | MAE median | spacing | direction cos | coverage | net_ratio | net cos |
|---|---|---|---|---|---|---|---|
| main | 0.0231 | 0.0231 | 0.9091 | 0.3845 | 1.0000 | 0.5647 | 0.1776 |
| ablation | 0.0229 | 0.0227 | 0.4733 | 0.3489 | 1.0000 | 0.3950 | 0.2434 |
| shuffled | 0.0345 | 0.0341 | 2.7832 | -0.0233 | 1.0000 | 0.4335 | 0.1452 |
| main_1epoch | 0.0222 | 0.0223 | 1.0346 | 0.2986 | 1.0000 | 0.3692 | 0.3504 |
| freeze | 0.0252 | 0.0250 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.0000 |
| mean_label | 0.0252 | 0.0249 | 0.0291 | 0.0028 | 1.0000 | 0.0269 | 0.0220 |
| cv | 0.0316 | 0.0275 | 1.0505 | 0.1895 | 1.0000 | 1.4590 | 0.2221 |

Per-seed main MAE/spacing/cos: s0.0229/0.9091/0.3862; s0.0232/0.9512/0.3756; s0.0231/0.9041/0.3845. Per-seed ablation: 0.0225/0.4951/0.3619; 0.0230/0.4733/0.3431; 0.0229/0.4729/0.3489.

Bars: {'B1': False, 'B2': True, 'B3': True, 'B4': True, 'B5': True, 'B6': True, 'B7': True, 'cv_guard': True}. Margins: B1 MAE/freeze 0.9162 (<=0.90); B2 MAE/mean-label 0.9164 (<=0.95); B3 MAE/shuffled 0.6705 (<=0.95), shuffled/freeze 1.3664 (>0.90); B4 spacing 0.9091 in [0.60,1.40], shuffled 2.7832, sub-floors pass; B5 cos 0.3845 vs shuffled -0.0233 (>=0.20 and +0.10); B6 every clip <=1.25x freeze True, 2/2 subjects <=1.05x freeze (need all); B7 spacing gain vs ablation 0.4358 (>=0.10), cos diff 0.0356 (>=-0.02), MAE/ablation 1.0089 (<=1.05); CV guard MAE/CV 0.7308 (<=1.05 else claim downgrades to beats freeze/controls, not trivial extrapolation).

| group | n | main MAE | freeze MAE | main spacing | ablation spacing | main cos | net_ratio |
|---|---|---|---|---|---|---|---|
| 01 | 22 | 0.0199 | 0.0228 | 0.9587 | 0.4738 | 0.3922 | 0.5226 |
| 17 | 52 | 0.0245 | 0.0263 | 0.8879 | 0.4755 | 0.3809 | 0.5804 |

Worst clips by main/freeze MAE ratio: cmu__17_01 n=52 ratio 0.934 spacing 0.888; cmu__01_01 n=22 ratio 0.875 spacing 0.959. Full per-clip table in `examples/clean_practise2/results.json`.

Kill criteria triggered: none.

## Artefacts
- `examples/clean_practise2/run.py` (builder; acquire/train stages), `config.json`, `split_manifest.json`, `acquisition_log.json`, `SHA256SUMS.txt`, `ledger.json` (separate, reconciled: sum sections = sum clips = epochs x 1,666 asserted per arm/seed/checkpoint), `results.json` (all arms/seeds/per-clip), `exam_predictions.npz` + `prepared_sections.npz` (derived, gitignored; CMU conditional — never redistributed), video `skeleton_F1_actual_main_ablation_freeze.mp4` (predeclared first section, actual/main/ablation/freeze, x-y and z-y, 5 fps, shared context marked; artefact only, owner eye UNJUDGED).

## Attribution
"The 100STYLE Dataset - Ian Mason (Mason, Starke, Komura 2022), CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ changes: FK, canonical joints, resampled, normalised"; "Open Motion Project by ACCAD / The Ohio State University, CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ changes as above"; "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217" (CMU conditional, mirror provenance, no resale/redistribution of data). AIST absent/quarantined.

## Bounds and deviations
Pseudo-replication: sections within a style/clip/subject are not independent; effective N is 8 styles (F1), 1 subject (F2), 2 subjects (F3, conditional). Whole-prepared-clip height normalisation is non-causal; no causal/online claim. Root excluded from prediction; no label/clip/subject/dataset input. Likeness/anatomy UNKNOWN; step3 unseen-acting FAIL stands; owner eye UNJUDGED; not acting, not purpose, not avatar transfer. Cross-run comparison with the prior FAIL is descriptive only (split changed); the paired MSE ablation (B7) is the objective evidence. No retune/reseed/rescore after scoring; any change now burns F1-F3. Deviations from protocol: none in model/loss/dose/bars; implementation notes — canonical preparation code copied verbatim from `examples/clean_data/prepare.py` with an added frame-cap argument for the amendment F1/val/F2 caps (height normalisation over the capped prepared clip); val-gate equal-weight ratios computed as equal-weight mean of subgroup ratios; video seed = median seed by val score (predeclared in config before training); 1-epoch is a checkpoint of the main trajectory, not an independent arm.


Post-scoring artefact note: the video was re-rendered once from the hashed predictions to wrap the plain-card text (clipped in first render); no model, prediction, metric, or verdict changed. CMU official licence page fetch failed again at acquisition (logged in acquisition_log.json); CMU remains conditional/mirror provenance as bounded above.

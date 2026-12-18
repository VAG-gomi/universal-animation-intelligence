# Race20 — all 5 avatar loops + representation size optimisation

Owner challenged pause ("Why you paused"): continue autonomously.
Race19 video-panel gate run on all 5 actual avatar loops (darkmode,
activated avatar), machine thought inside, no external intelligence.
Owner gate still NOT RUN — needs his video; verdicts UNJUDGED;
panel learning unlocked only, video learning LOCKED.

## Deep numbers (120 panels each, 480x480, 24fps)

| Loop | Verifier | MAE before→after | PSNR | Exact | ≤1 | Max | Spacing corr | Copy-first / shuffled MAE |
|---|---|---|---|---|---|---|---|---|
| idle | 1.605→0.090 (7 it, 70%) | 5.7605→0.2924 | 55.038 | 29.74% | 88.39% | 6 | 1.0 | 16.7082 / 18.8348 |
| making_something | 1.367→0.067 (5 it, 50%) | 5.2508→0.2305 | 55.196 | 48.08% | 89.30% | 17 | 0.9999 | 14.428 / 14.3945 |
| milestone_level_up | 2.088→0.091 (7 it, 70%) | 7.2162→0.3539 | 51.596 | 25.89% | 84.71% | 21 | 1.0 | 33.5308 / 29.7514 |
| waking | 2.240→0.084 (9 it, 90%) | 7.2622→0.3187 | 54.740 | 11.95% | 87.45% | 4 | 1.0 | 45.3726 / 30.3409 |
| working | 0.992→0.074 (5 it, 50%) | 4.1122→0.2229 | 56.116 | 48.33% | 90.78% | 6 | 1.0 | 8.0906 / 7.1978 |

NPC refusal / isolated-dir reconstruct / no-original audit PASS all 5.
Side-by-side videos (lossless replica) in `examples/race20/`.

## Size optimisation (compact v3, `src/uai/race20/compact.py`)
Race19 idle v2 39.6 MB breakdown: residual 26.5 MB, delta 6.8 MB,
verifier targets 6.1 MB compressed. V3: verifier targets dropped
from replica file (sha256 kept), coefficient planes reordered +
LZMA preset1, packed selection mask. Budget arms declared lossy.

| Loop | v2 | v3 lossless | v3 budget_drop1 (MAE) | v3 budget_drop2 (MAE) | v3 topk32 (MAE) |
|---|---|---|---|---|---|
| idle | 39,623,078 | 30,164,333 (−23.87%) | 26,524,570 (−33.06%, 0.4773) | 24,354,760 (0.7342) | 16,618,776 (2.8732) |
| making | 34,050,439 | 27,053,809 (−20.55%) | 24,688,718 (−27.49%, 0.3543) | 23,003,206 (0.5529) | 14,258,671 (2.7268) |
| milestone | 51,772,722 | 42,679,725 (−17.56%) | 39,538,314 (−23.63%, 0.4869) | 37,459,598 (0.7310) | 24,367,549 (3.9553) |
| waking | 52,446,927 | 40,943,819 (−21.93%) | 36,707,025 (−30.01%, 0.4895) | 34,063,532 (0.7659) | 23,557,091 (3.6091) |
| working | 27,541,945 | 20,266,428 (−26.42%) | 17,763,234 (−35.50%, 0.3611) | 16,257,202 (0.5541) | 10,505,872 (2.0596) |

Lossless v3 replica verified identical to thought replica.
Top-K per block REJECTED as quality arm: halves size but MAE
2.06–3.96 (visible loss territory) — recorded, not adopted.
Kept deliverable per loop: `*_v3_budget1.uai`.
Still large (17.8–39.5 MB): size NOT solved. Next honest step is
representation redesign (keyframes + finer delta, no residual bank
on 50–90% of blocks), not more entropy coding — LZMA already beat
zstd-10 on residual/delta in probe; zstd-19 was slower, modest gain.

## Honest bound
Declared DCT measurement + block displacement: codec-like
reconstruction, not semantic drawing/acting/understanding.
Numbers do not pass gate; owner actual eyes do, on his video.
Tests race17+18+19+20: 11 OK. Files `examples/race20/` —
results.json (+ per-loop), side_by_side_*.mp4/png, verdict_*.json
(UNJUDGED), *_v3_budget1.uai.

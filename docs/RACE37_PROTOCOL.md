# Race37 protocol — step1+2 added as observers only (owner ruling)

Owner: step1+2 "should be added too", after restore of pre-identity
moving main (race26+race28 K480, spacing ratio 0.957).
Design law for this race: step1 (TRACE->S_t contract + JEPA) and
step2 (identity/anatomy) are OBSERVERS/EVALUATORS ONLY. They read
the restored main output and report. They must not shrink, freeze,
reject, reshape, gate, or otherwise feed back into the main panels.
No gain, no threshold applied to output, no panel dropped.

Input: examples/restored_main/actual_vs_restored_main_idle.mp4
(60 panels, 960x480: left actual, right restored main).
Output video: actual | restored main (copied verbatim) | observer
dashboard. Dashboard is a separate third panel; main panel pixels
are copied, never recomputed.

Observers:
- Step1: race11 eye + race24 TRACE fine48 on restored main panels
  (240px scale) merged into S_t_v1 contract {G,A,P,M,C,E,provenance,
  confidence,unknown}, codec separate audit; JEPA (race29 masked
  encoder/EMA/VICReg) re-run on 5-loop actual S_t features,
  observer prediction only.
- Step2: identity descriptor_v2 distance (race30, report only;
  known blind to ghosting, race34 deep read — not a gate),
  race35 local/boundary panel metrics + gate_sequence_v2 verdict
  reported only, MediaPipe pose/hand detection rates (imported,
  params not claimed, accuracy UNKNOWN).

Bars (fixed before scoring):
- B1 main unchanged: pre-encode output actual+main panels
  pixel-identical to restored input panels (maxdiff 0, all 60).
- B2 spacing unchanged: spacing (median per-frame MAE diff)
  ratio main/actual recomputed = restored verification 0.9573
  within 0.001, spacing corr >= 0.999; post-encode middle-panel
  spacing ratio within 0.02 of pre-encode (encoding only).
- B3 step1 observer: S_t contract 60 panels complete, codec
  forbidden-key audit clean, confidence/unknown reported,
  shuffled-panel falsifier ratio > 2.
- B4 JEPA observer: effective rank > 2, shuffled latent worse,
  decoded h15 < persistence (race29 narrow long-horizon bar;
  short-horizon losses reported, not hidden).
- B5 step2 observer: identity/anatomy metrics reported for main
  and actual (descriptor distance, boundary16, pose/hand rates,
  race35 v2 verdict) — verdict recorded, never applied.
- B6 observer-only audit: race37 code contains no write into
  main/actual panel arrays and no output branch on observer
  verdicts (grep + B1 pixel proof).

Bound: seen-loop memorised main unchanged; unseen generalisation
FAIL stands; likeness UNKNOWN owner-eye; observers reporting a
pass does not upgrade main or identity claims.

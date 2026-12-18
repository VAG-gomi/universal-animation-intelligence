# Race37 step1+2 added as observers only (owner: "They should be added too")

Protocol RACE37_PROTOCOL.md sha 7ed704fa pre-registered. Restored
main (race26+race28 K480) untouched; step1 TRACE->S_t + JEPA and
step2 identity/anatomy read its panels and report only. No shrink,
no freeze, no reject, no feedback into main.

Video examples/race37/actual_vs_main_vs_observers_idle.mp4
(actual | restored main verbatim | observer dashboard, 60f/24fps
1440x480 ffprobe verified).

Bars B1-B6 all PASS:
- B1 main pixel-identical pre-encode: maxdiff 0 actual and main,
  all 60 panels (observers cannot have altered output).
- B2 spacing unchanged: ratio 0.9573 = restored verification,
  corr 0.9997, post-encode ratio 0.9599 (encoding only).
- B3 step1 S_t observer on main: 60 panels, codec audit clean,
  mean confidence 0.932, unknown frac 0.048, shuffled ratio 4.78.
  TRACE summary mean confidence 0.970, unknown 0.048, occluded
  0.020. (TRACE token displacement ~0.009px is sub-cell token
  position, not body spacing; eye spacing shown in dashboard.)
- B4 JEPA observer: h15 decoded 0.471 < persistence 0.490,
  rank 6.12, shuffled latent worse; h1/h4/h8 losses kept.
- B5 step2 report only: descriptor dist main 0.139 vs actual
  0.139, boundary16 main 1.086 vs actual 1.085, pose main 1.00
  hand 0.83 (actual 0.92/0.83), wrist range main 0.409,
  race35 v2 verdict accept for both — recorded, never applied.
- B6 observer-only audit clean.

Bound: observers passing does not upgrade main; seen-loop
memorised trajectory, unseen generalisation FAIL stands,
likeness UNKNOWN owner-eye, descriptor_v2 known blind to
ghosting (report only), MediaPipe imported params not claimed
accuracy UNKNOWN. Tests race37+29+30 7 OK. Owner verdict UNJUDGED.

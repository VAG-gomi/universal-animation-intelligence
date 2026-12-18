# Experiment Plan — UAI
Evidence class: CONSTRUCTION; E-02 synthetic baseline IMPLEMENTATION.

| ID | Capability | Input / expected | Baseline / negative control | Metric | Status |
|---|---|---|---|---|---|
| E-01 | Vertical slice contracts | instruction → scene→frames→SVG+JSON+evaluation | invalid scene must be rejected | tests pass; findings structured | Stage 2, see STATUS |
| E-02 | Future-state prediction (synthetic) | linear trajectories, predict next | persistence vs linear extrapolation | MSE, deterministic seed | Stage 2 baseline only |
| E-03 | Anatomy gate | poses incl. planted joint/finger violations | evaluator must FAIL planted, PASS clean | 0 missed planted | partial (joint/bone); fingers visual stage pending owner card |
| E-04 | Identity preservation | same character, varied pose/scene | decoy characters, shuffled, caption-free | anchor checklist + owner eye separate | not run; M0 anchors exist |
| E-05 | Capacitor readability (visual) | painted sequences, hidden labels | dramatic comparator, foils | matching + felt-her separate floors | not run; paper version FAIL preserved |
| E-06 | Motion extraction/reconstruction | licensed motion data | deterministic IK/FK baseline | joint error, bone constancy | blocked: no dataset/licence |
| E-07 | Physical vs stylised | contact/gravity scenes | analytic physics | plausibility + artistic override honoured | not run |
| E-08 | Local editing | edit one part, preserve rest | whole-regeneration comparator | unaffected-part diff = 0 | not run |
| E-09 | Memory correction | correction → later unseen scene | no-memory ablation | recall without drift | not run |
| E-10 | Adaptive computation | varied complexity | fixed full compute, equal quality | time/memory at equal quality | not run; no 700× assumption |
| E-11 | Generalisation | unseen character/style/format | trained-on examples excluded | per-stratum results, failures kept | not run |

Failed experiments are results: R1 bound unscored, R2 2/6, R2v2 1/9, visual v6
FAIL cap, Stage A layers FAIL cap, organ v1/v2 FAIL — all preserved in
`workspace/your_files/STATUS.md`, never rescored or tuned upon.

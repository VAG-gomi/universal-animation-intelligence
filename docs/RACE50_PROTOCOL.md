# Race50 protocol — motion graph whole rig path retrieval
# by Laban intention (Exam B, domain step 4)

Owner direction (2026-12-18): domain approaches after work
runs end. Domain sequence: race47 rig PASS / phase FAIL,
race48 goal direction real / DMP forcing decoration,
race49 retrieved timing real but tiny / spacing FAIL —
biomechanics observer proved acting is excursion-and-return
(actual COM path 37.8246 vs straight goal path 4.2308), so
progress timing alone cannot create movement amount. Next
per RACE49.md: motion graph over snapshots (Exam B baseline,
synthesis = path search over real excursions, zero
hallucinated frames) and/or whole rig path retrieval by
Laban intention, not just its progress curve. This race does
both as one mechanism. Written BEFORE any race50 scoring.
No tuning after scoring; failures kept. Forever-2D: state on
the 2D screen. Code never paints her: generation warps seed
own pixels only. Identity/anatomy/biomechanics observers
only, never a gate, never shrink/freeze motion. No external
intelligence in loop. Anatomy UNKNOWN (screen-cluster parts,
race47). Acting data Q1-Q4 unanswered, silence is not yes.

## Exam definition (honest bound)
Exam B generation, LOCO intention-descriptor proxy: given
seed snapshots anchor..anchor+2 AND a Laban intention
descriptor (10 numbers, below), generate panels
anchor+3..anchor+62. NO goal keyframe, NO held future panel,
NO held rig trajectory enters generation. The descriptor is
computed from the held segment's whole rig path and stands
in for a director/owner specifying the acting quality
("sudden, light, direct, bound, large excursion, returns") —
declared proxy, because no owner-chosen intention exists for
held loops. It is 10 summary numbers, not a trajectory; the
shuffled-intention falsifier tests whether it carries real
direction or is decoration. Scoring against the held loop
(spacing/COM ratios, intention adherence) measures whether
generated acting has the right amount/quality; warp MAE vs
held panels is reported as DIAGNOSTIC ONLY and is not a bar
(Exam B: many futures are correct acting, MAE rewards
stillness — DOMAIN_APPROACHES exam split). Passing does NOT
rescue step3 free unseen acting (races31-49 FAIL stands) and
is not claimed as such; true Exam B is owner eye on an
owner-chosen moment, verdict UNJUDGED here. Likeness UNKNOWN
owner eyes.

## Rig + library (race47, unchanged)
K=12 unsupervised screen parts, centroids k-means seed 47
on TRAINING loops only (LOCO), held cells assigned by
seed-panel features only. Per part similarity state (pivot
dx, dy, angle, log-scale), 48-dim, Procrustes from race40
cumulative flow cache (declared reuse). Library = 16
training segments (4 loops x anchors 0/15/30/45). Each
segment contributes its WHOLE rig delta path
D(t) = y(t) - y(2), t=2..62 (61x48) — the excursion shape,
kept whole, never averaged in the main arm. Part k is the
same screen cluster across segments within a fold (shared
centroids); whole-path transfer assumes that correspondence,
which this race tests.

## Laban intention descriptor (fixed here, 10 numbers)
Computed on a delta path D (61x48), pivots reshaped (61,12,2):
- Weight: log1p(mean pivot accel norm) (strong/light proxy)
- Time: log(peak pivot speed / mean pivot speed) (sudden/
  sustained proxy)
- Space: COM directness |COM end-start| / COM path length
  (direct/indirect proxy)
- Flow: log1p(100 * mean |third difference| of rig state)
  (bound/free jerk proxy)
- Excursion: log1p(COM path length)
- Reach: log1p(mean over parts of max pivot displacement)
- Spacing: log1p(mean rig step RMS)
- Return: |end delta RMS| / (max excursion RMS + eps)
- Secondary: log((mean |angle speed|+eps) /
  (mean pivot speed+eps))
- Hold fraction: fraction of steps with step RMS below
  0.2 * mean step RMS
Declared proxies, not Laban certification. Standardised by
training-segment mean/std only. Query descriptor = held
segment descriptor (director proxy, above).

## Motion graph (fixed here)
Nodes = chunk instances: each library segment split at
delta indices 0/15/30/45/60 into 4 chunks of 16 points
(15 steps); chunk shape = D[b:b+16] - D[b] (starts at zero).
A generated path = 4 chunks composed by cumulative offset
(position-continuous by construction; every generated delta
point is offset + a real recorded chunk point — no blended
or hallucinated frames; only the offsets/composition are
synthetic). Constraints: no chunk instance reused; not all
4 chunks from one segment (whole-segment replay forbidden,
novelty by construction). Search = beam width 300, cap 30
paths per last chunk. Partial cost per added chunk:
seam velocity mismatch (RMS over dims normalised by
training step std; first chunk seam = mismatch vs seed
velocity y(2)-y(1)) + 0.5 * chunk effort distance (chunk
Weight/Time/Space/Flow/Hold descriptor vs query effort,
standardised by training-chunk stats). Final rerank of beam
finalists by total cost = mean seam mismatch + intention
distance (RMS, composed-path descriptor vs query, training-
segment standardisation) + 0.5 * return magnitude (end
delta RMS normalised by training delta std) + 0.1 * number
of same-segment adjacencies. Deterministic, no seed choice.

## Arms (identical rig protocol, LOCO)
- graph_laban: motion graph search, true intention query.
- graph_shuffled: same search, query = descriptor of the
  library segment FARTHEST from true query (wrong-intention
  falsifier; deterministic).
- whole_nn: single nearest library segment whole delta
  path by intention distance (retrieval without graph;
  novelty expected low).
- mean_path: mean library delta path (averaging control;
  excursion expected shrunk, race45/48/49 lesson).
- copy: zero flow (stillness reference).
- oracle_rig: fitted held rig state warp (ceiling, declared
  oracle state; diagnostic only).
Generated rig state = y0_held + composed delta; warp seed
own pixels only (race35/47 construction).

## Metrics (mean over 5 LOCO folds, anchors pooled)
- spacing ratio/corr per arm vs actual held flow spacing
  (race49 definition; race49 grammar ratio 0.0807 ref).
- COM path ratio per arm vs actual held COM path
  (race49 actual 37.8246 vs grammar 4.2308 ref).
- intention distance per arm: descriptor distance to TRUE
  query (adherence; shuffled must be worse).
- seam ratio graph arms: mean seam velocity-jump RMS /
  mean step RMS (normalised dims; seam visibility proxy).
- novelty: distinct source segments per generated path;
  min normalised RMSE to any library whole delta path
  (replay = ~0).
- joint violations (race47 observer), return ratio,
  biomech observer table (race49 biomech, observer only).
- warp MAE per arm vs held panels: DIAGNOSTIC ONLY, no bar.
  Declared refs race49 panel set copy 23.2084, grammar
  22.1237, oracle rig 20.1748.

## Bars (mean LOCO)
B1 graph_laban spacing ratio in [0.5, 1.5]
   (excursion amount restored vs race49 0.0807)
B2 graph_laban COM path ratio in [0.5, 1.5]
B3 graph_laban intention distance < graph_shuffled
   intention distance to true query (Laban retrieval real,
   wrong intention hurts)
B4 graph_laban intention distance < mean_path intention
   distance (retrieval/composition beats averaging)
B5 graph_laban seam ratio < 2.0 (seams not dominant)
B6 novelty: mean distinct source segments >= 2 AND mean
   min library-path RMSE > 0.05 (not replay, not copy)
B7 joint violations < 0.05 AND return ratio < 0.8
   (rig sane, excursion settles/returns)
EXAM B MECHANISM PASS = B1+B2+B3+B5+B6+B7.
Kill criterion: B1 and B2 both fail, OR B3 fails =>
motion-graph/Laban retrieval is decoration or graph too
sparse at 5 loops; do not build MPC/grammar stack on it,
next is acting data Q1-Q4 (unanswered, silence is not yes)
and/or owner-chosen Exam B moment judged by owner eye.
B5 fail alone => transitions visible, graph sparsity bound.
Step3 free unseen acting FAIL stands regardless.
Video: idle anchor0 copy seed | graph_laban |
graph_shuffled | whole_nn, 60f/24fps + mid.png. No actual
column: Exam B has no recorded future; owner eye judges
acting/likeness, UNJUDGED here.

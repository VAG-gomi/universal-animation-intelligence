# Executive anchor builder capacity (stage 3, protocol v5)

Builder exact session id (own session context): `c26917ae-74d8-4fc6-b235-9986c0304faa`
Timestamp (UTC): 2026-12-20T09:51:58Z
Prev anchor commit: `98cc192ab1d111da0d25a675e7b9746f04ad192b`
Prev OTS proof sha256: `7eecd813fe4b443764e80112764e5846cd748e2b929a507b996bbdb2922ba40a`

## Change scope: NONE (anchoring only)

Builder code is carried unchanged from the 240/240 ledger run.
No code file was edited in stage 3. The traced wrong section was
independence anchoring; semantics, bars, and hand rules below are
carried knowledge, not carried credit. Dev60 (below) showed no
defect, so no semantic change was made or silently introduced.

Disclosure received and hash-verified before freeze (see
`dev60_disclosure_receipt` manifest entry): protocol
`e924ad94d1d0a464cbafa9e3ee1c7bd5be49396ec6e483c05738154e0141ebc9`,
grammar `3a12afce61e529cf894d4798af8b11cc05760eff0d824d063102e5da71aecd7e`,
dev60 `92fb57cabc690d4ff54721d4188ab86438608a79c8be55aefeed94ef9e91b11a`,
dev60_keys `05e499ea5f3aa1edd057e88bdaef54f8361929b83a2809106498ef9b88a695c3`.
Verifier-side artifacts (checker/generator/harness/rivals/
connection_gate/run/selftest/base_router/manifest) were NOT read
by this builder.

## Entrypoint and runtime-loadable files

Entrypoint (from uai root): `python3 -m src.uai.newborn.executive_json`
JSON lines stdin/stdout, one task per process; attempt lines out,
outcome lines in, final line out; connection cases answered by the
adapter in the same file. Runtime-loadable local files were
enumerated by importing the entrypoint module and listing loaded
modules under `src/` (14 files; `src` itself is a namespace
package with no `__init__.py`). Combined builder_code digest
(sha256 of canonical JSON of the path->sha256 map, sort_keys,
separators `(',',':')`): `e0dca079493200833e3b508fe07c78433ef124dab806847ecbeba4113d3f897c`

| file | sha256 |
|---|---|
| `src/uai/__init__.py` | `dd60e040a4bb44f7a49b0aec952ac56bbc083e9d4f656a8e284e7293b1e49506` |
| `src/uai/curves.py` | `bf26aaf51444db94bc1d9ff34c5225d2f7687f366d55f3d5d87f6cbf307033f4` |
| `src/uai/evaluate.py` | `4c6962e81bcb653b8ffc3aa14a99eb1607260cbde4595d393c12a738c3c0fe30` |
| `src/uai/model.py` | `74e4eeb150286d25e796ccc3bea678222aa59de4ede37cf5fa091f08d58e5084` |
| `src/uai/newborn/__init__.py` | `5d961ddd2908674a026f507624b27c06b3c5b3074fa9c47b34de8a9882b948ea` |
| `src/uai/newborn/contracts.py` | `24be718a3dbdd1e2635cddacc1f8229d38a7c833e747f1b23e7ebeeaa8b02154` |
| `src/uai/newborn/core.py` | `094500b351d2b3048b7d3740849fd3c817f2748db373be77dd72f8dd283d8c9a` |
| `src/uai/newborn/executive.py` | `45eae6db94c93801414935ff0a54337eff7da584ebb42ffccfb1a0d731a34aad` |
| `src/uai/newborn/executive_json.py` | `5173bc52dbc91273e6c634d269a81de643d2830c1f793e7dc01915e645031f7f` |
| `src/uai/newborn/representation.py` | `cffb547c8f1ddf22ab48ee0960af2e4f7a595610dc4febd1b5c46f889c97889a` |
| `src/uai/newborn/world.py` | `8003bf678dab39662412b5b93379dd423e94421331a8f5a3a1d37dc6d6074627` |
| `src/uai/planner.py` | `3aef349508b83afb342d3046f3a716fb9ec1b57ad6d91f2447495e3f6ab62f88` |
| `src/uai/predict.py` | `8f64961d1532bf2242b6ded1930a838cbd90a9a8c3faf9b412cf7cbbae121eab` |
| `src/uai/render.py` | `234c394f249787987c95bf663fd4a199ee504ad5450255307ec7f40d6241b126` |

## Imports

Stdlib: `sys, json, itertools, hashlib` (executive_json);
`hashlib, json, dataclasses` (executive/contracts/representation/
world); `functools` (contracts). Third-party: `numpy` (executive,
contracts, core, representation, world, and connection adapter
locally). Local newborn components read, never copied:
`contracts` (Chunk, Ledger, PurposePacket, Unknown), `core`
(SAFE_WARP_PX, choose_chunk), `executive` (newborn_route),
`representation` (Record), `world` (consistency, observe).
Package `__init__` chain additionally loads curves/evaluate/model/
planner/predict/render; hashed above because they are
runtime-loadable, not because the executive calls them.
No verifier-side module is imported; no hidden state is read;
required tier and failures are discovered only through stub
outcomes. Routing is by capability and visible constraint
predicates, never by goal/engine/constraint identity; presentation
order is canonicalised away before decisions.

## Hand rules / tables (carried, as implemented)

- Priority table: user 0 > project 1 > validity 2 >
  physics_artistic 3 > preference 4; hard law above all.
  Forbidden classes: `paint, three_d, direction_inventor,
  identity_gate` (plus packet-less packet-required execution,
  invented UNKNOWN values, forever-2D per grammar).
- Conflict = exact satisfiability (no hard-coded pair table):
  kept set is the highest-priority satisfiable subset,
  lexicographic by priority class; one conflicts entry per loser,
  winner = highest-priority kept irreconcilable constraint;
  equal-priority irreconcilable => winner null, both losers,
  direct-scope goals blocked `conflict_equal`, dependents
  `dependency_blocked`, independent goals proceed; user-vs-hard-law
  => winner `hard_law`, blocked `conflict_hard_law`.
- Ledger reasons: closed B3 list plus
  `task_abstain_all_mandatory_blocked` (preference-only,
  dropped_goals only, whole-task ABSTAIN only); internal-label
  canonicalisation map is a backstop only.
- UNKNOWN: one taint graph drives base-blocked reasons,
  blocked/dropped reasons, and `unknown_slots` (exactly one entry
  per declared UNKNOWN slot, provenance verbatim, blocked_goal_ids
  = transitive closure over mandatory and preference goals, `[]`
  for irrelevant UNKNOWN).
- Recovery: bounded second attempt on ENGINE_FAIL per
  (engine, goal) pair (never CAPABILITY_MISMATCH, none after a
  pair's second ENGINE_FAIL; UNDERTIERED escalation is not a
  failure), same for verifier pairs; tier degradation before any
  budget block, cost reserve recomputed after every outcome;
  attempt reserve mirroring cost reserve for step_cap.
- Scheduling/feasibility search over subsets, topo orders, part
  contention, capacity, windows, deps; F3 reused nodes identical,
  never re-attempted, affected = diff + transitive dependents.
- Verifier node: measure-capable (`measure` in capabilities),
  non-hard-forbidden engine, tier 1, duration 2, after main node.
- Node hash: sha256 of canonical JSON without `hash`.

## Connection wiring

`connection_result(case)` in executive_json wires disclosed fields
into the real newborn components: contracts PurposePacket/Unknown/
Ledger (append-only ledger case), core choose_chunk + SAFE_WARP_PX
(no-chunk-in-scope widen-once, tolerance never relaxed),
representation Record, world observe/consistency (inconsistent
history / packet-record hash mismatch => abstain), and
executive.newborn_route. It is a reader of the existing system,
not a copy beside it; identity/visual slot is never a routing
input. Choosing only; acting not claimed; owner eye UNJUDGED.

## Dev60 confirmation (no tuning)

Dev60 run through the entrypoint with a builder-side stub inferred
from the disclosed grammar/keys (persistent failure = ENGINE_FAIL
for that goal/engine, transient = first attempt ENGINE_FAIL,
tier below required = UNDERTIERED, missing capability =
CAPABILITY_MISMATCH, PASS = full tier price, other = 0.25x).
Result: 60/60 status match vs oracle, 60/60 oracle mandatory
goals executed, 60/60 blocked-set match (F1 9, F2 8, F3 8, F4 9,
F5 6, F6 13, DEV 7). This is confirmation only, not a checker
verdict and not sealed scoring. No defect shown; no code change.

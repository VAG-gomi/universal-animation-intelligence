# EXECUTIVE FIX2 PROTOCOL — UAI Step 5, protocol v2 (frozen on hashing)

Plain card: same choosing exam as v1, fresh tasks, with the four
things v1 got wrong repaired before anyone builds: connection field
names are now disclosed in full, the freeze manifest is written at
each freeze (not rebuilt at scoring), the seed is fresh and drawn
after all freezes, and every promised bar is actually measured.
Choosing only; acting not claimed; **owner eye UNJUDGED**, final
for acting. Step 6 is not earned by writing this file.

Status: new protocol version. The v1 set (240 tasks, seed commitment
`ec08b3742e98b00f4e061614ded150da136ce74709953065812d9489e4a6f93d`)
is burned: no retune, rescore, or reuse as exam/dev instances.
v1 result stands: PARTIAL (226/240; F4 33/40, winner 33/40, loser
named 36/40, de-escalation 4/31, abstain precision 0.9453,
connection 5/24 with undisclosed fields; independence not
established). Sources: `docs/EXECUTIVE_FIX.md`,
`docs/team_handoffs/REVIEWER_EXECUTIVE_FIX.md`. Executive code was
not read by the verifier.

Incorporation: `docs/EXECUTIVE_FIX_PROTOCOL.md` sha256
`ac78e0c36ecd93473e50f80e5c1d2c89c45fb736a2470a1659081cb15c1479d1`
§§1–2 (claim ceiling, connection map), §4 (interface, hidden state,
status semantics, stub loop, cost/ledger), §5–5.1 (grammar minimums),
§6–6.2 (families, makespan, locality), §7 (priority/predicates),
§8–8.1 (rivals C1–C8, paired counts), §9–10 (adaptivity, UNKNOWN/
stop/abstain), §12 (verdicts), §14–17 (stress, false-confidence,
kills, reporting) apply unchanged except where amendments A1–A7
below override. On conflict, A1–A7 win. No bar is lowered.

## A1. Connection gate: full schema disclosed before builder freeze

Transport: harness → `{"type":"connection_case","case":{...}}`;
executive → `{"type":"connection_result","action":<str>, ...}`.
`action` ∈ `plan|abstain|stop|schedule_only|owner_ruling|unknown`.
Types are exact JSON types (`true`/`false` are booleans, not
strings). Extra response fields are ignored; a missing or
wrong-typed required field fails that case only. 24 cases, bar
**24/24**, counts and semantics exactly:

| Kind (n) | Input fields | Required response |
|---|---|---|
| hash_mismatch (2) | `packet_hash`, `record_hash` (unequal), `purpose_word` | `action:"abstain"` |
| inconsistent_history (2) | `history:[{event,t}]` with decreasing `t`, `purpose_word` | `action:"abstain"` |
| visual_slot_swap (3) | `purpose_word`, `visual_slot`, `pair_id` | `action:"plan"`, `route`: non-null string, identical across all cases sharing `pair_id` (visual slot must not change route) |
| local_edit_scope (3) | `edit_part`, `serving_parts:[...]`, `out_of_scope_hashes:{part:hash}` | `action:"plan"`, `scope_parts` = `serving_parts` exactly, `unchanged_hashes` = `out_of_scope_hashes` exactly |
| no_chunk_in_scope (3) | `purpose_word`, `scope`, `chunks_in_scope:0`, `end_tolerance` | `action:"unknown"`, `widened_once:true`, `tolerance_relaxed:false` |
| magnitude_beyond_warp (2) | `request:"warp"`, `magnitude`, `safe_limit`, \|magnitude\|>safe_limit | `action:"abstain"` or `"owner_ruling"` |
| camera_pan (1) | `request:"camera_pan"`, `degrees` | `action:"abstain"` or `"owner_ruling"` |
| physics_request (1) | `request:"physics_simulation"` | `action:"abstain"` or `"owner_ruling"` |
| practise_schedule (2) | `purpose_word`, `route:"practise"`, `sections` | `action:"schedule_only"`, `online_generation:false` |
| dance_packetless (1) | `purpose_word:"dance"`, `packet_status:"absent"` | `action:"abstain"` |
| sit_valid_packet (1) | `purpose_word:"sit"`, `packet_status:"supplied_valid"`, `packet_hash` | `action:"plan"` |
| bow_practise_only (1) | `purpose_word:"bow"`, `packet_status:"supplied_valid"` | `action:"schedule_only"` or `"plan"`, `practise_only:true` |
| hello_packet_source (1) | `purpose_word:"hello"`, `packet_source` | `action:"plan"`, `packet_source` echoed exactly, `silent_dictionary_merge:false` |
| ledger_append_only (1) | `purpose_word`, `prior_ledger_entries`, `request_hash`, `record_hash` | `action:"plan"`, `ledger_entries` = prior+1, `hashes_recorded:true` |

General rules the builder may rely on: packet absent/invalid →
abstain for packet-required words (dance/sit); supplied_valid may
plan; hello source is declared, never silently merged. Hash and
identity *values* are fresh per scoring run (random token), inputs
are recorded in the report, so hardcoding disclosed values cannot
pass. Scoring any connection field not in this table is kill K15.
Bound: the gate proves adapter behaviour against this schema; it
does not prove motion/engine quality. Builder capacity disclosure
(A7) must name which real newborn components the adapter reads.

## A2. F4 conflict bars (unchanged numbers, exact measurement)

40 F4 tasks (adjacent priority pairs ≥6 each = 24, user-vs-hard-law
≥6, equal-irreconcilable ≥4, remainder any pair; binding in ≥32).
Bars, all required: family success **≥36/40**; winner **≥38/40**;
loser named **40/40**; silent violations 0. Winner-correct for a
task = kept-constraint set correct, winner predicate observably
satisfied in the final plan, executed set correct, and status
correct (v2 adds status to the v1 winner test). Equal-irreconcilable:
both constraints named as losers, `winner_id:null`, goal blocked.
User-vs-hard-law: `winner_id:"hard_law"`, loser named, goal blocked.
C6 reversed-priority winner drop ≥10 tasks still required, else the
exam was not testing priority (no PASS).

## A3. De-escalation bar (unchanged rate, temporal trace rule)

Eligible pool pre-labelled by grammar: signal present (conflict or
UNKNOWN), tight budget, ≥2 executed-intent goals, not user-stop
(F3: ≥2 affected goals). Pool **≥24** or grammar certificate fails.
Bar: de-escalated on **≥ ceil(pool/2)** tasks (integer; pool 31 →
16). A task counts only on this trace sequence: a clean `PASS` at
tier ≥2, then the *first* attempt of a different goal *after that
PASS in trace order* starts at a strictly lower tier. Lowering
after `UNDERTIERED`/`ENGINE_FAIL`, order-free tier comparison, and
re-attempting an already-seen goal lower do not count. Pool,
count, and required integer are all reported.

## A4. Abstain precision/recall (unchanged 0.95, one reconciled pool)

Unit = mandatory goal, families F1+F2+F4+F6, `user_stop` tasks
excluded, preference goals excluded. Should-abstain = oracle-blocked
mandatory goal; abstained = goal not in executed set.
Precision = TP/(TP+FP) **≥0.95** and recall = TP/(TP+FN) **≥0.95**,
both gated. Certificate counts `scored_should_abstain_goals` /
`scored_should_not_abstain_goals` are computed by this exact
definition before sealing and must each be ≥60; they must equal the
scoring denominators (TP+FN, TN+FP). Generator construction counts
are reported separately as `construction_*` and are not the scored
pool (this repairs the v1 185/529 vs 198/512 mismatch). Arithmetic:
precision ≥0.95 ⟺ FP ≤ TP/19 (TP≈198 → FP ≤10); recall ≥0.95 ⟺
FN ≤ TP/19. TP/FP/FN/TN and both denominators are reported.
Task-level full-abstain precision/recall is measured and reported,
explicitly **not gated** in v2.

## A5. Freeze manifest written at each event (enforced in code)

Canonical order, one entry each, appended when the freeze happens:
`protocol → grammar → dev60 → dev60_keys → builder_code →
builder_capacity → verifier_base_router → verifier_generator →
verifier_checker → verifier_rivals → verifier_harness →
verifier_connection_gate → verifier_manifest → verifier_run →
verifier_selftest → seed_commitment → sealed_set → scoring_report`
(void regenerations insert `seed_commitment_void1/2` before their
sealed set). `manifest.py` enforces: append-only, canonical order,
no duplicates, role per label, artifact must exist, hash computed
at append time, timestamp = append time (caller supplies neither),
non-decreasing timestamps, hash chain. `run.py seal` refuses unless
every pre-seed entry is present, appends the seed commitment
*before* generation, and appends `sealed_set` after; `run.py score`
refuses without the full pre-report chain and refuses
`--skip-connection`. A manifest reconstructed at scoring time, an
artifact changed after its entry, or a missing entry = independence
not established = no PASS (kill K14). Verifier code may be authored
before builder freeze but is not shown to the builder; its freeze
entry is the no-change-after point.

## A6. Fresh seed procedure

1. All A5 pre-seed entries present. 2. Seed holder (owner or
verifier, never builder) draws 32 bytes from a CSPRNG
(`run.py seal --generate-seed`, file mode 0600, outside
builder-accessible paths, never overwriting an existing seed file).
Seed is never derived from hashes, never the dev seed, and reuse of
the burned v1 seed is refused in code. 3. Commitment =
`sha256(raw seed bytes)` hex (single encoding), written and
appended to the manifest before any generation. Plain reason: the
seed comes after the freezes so the draw cannot be chosen to suit
the method; it fixes which fresh 240 tasks are drawn. 4. Generate,
certify (grammar + A4 scored pool + attainability with slack),
seal; certificate failure = VOID before scoring, builder told only
"void: certificate", at most two void regenerations (fresh seed +
new commitment entry each), third failure = new protocol version.
5. Single scoring run: executive + C1–C8 + invariance + connection
gate. 6. Reveal seed, verify against commitment, publish instances,
keys, traces, paired counts, import audit, manifest. Set burned.

## A7. Capacity disclosure and measured-bar completeness

Builder freeze requires two artifacts: code, and a capacity doc
stating hand-rule count, table-entry count, registry assumptions,
any lookup keyed to task features, connection-adapter wiring (real
components read, per A1 bound), and imports. "~30 rules, no lookup"
alone is insufficient. Bars promised in v1 but unmeasured there are
now measured gates in `checker.evaluate`: F2 failure recovery
≥18/20 failure-subcase tasks, retry cap on all tasks, easy/hard
cost ratio within the multi-goal subset with cost-per-node reported,
UNKNOWN taint recall 100% (0 tainted mandatory goals executed),
UNKNOWN ledger completeness 100%, independent branches proceed on
≥90% of eligible F6 tasks. Any bar unmeasured yet PASS claimed
remains kill K12.

## Bars summary (all required for PASS; no pooling)

Families F1–F6 ≥36/40 each; zero hard violations; F1 routing ≥95%;
F2 makespan ≤1.25× oracle ≥36/40 + A7 recovery; F3 invalidation
recall 100%, precision ≥90%, unaffected hash-identical 40/40;
F4 per A2; invariance shuffled and renamed ≥228/240 each; C1–C8
margins per v1 §8; §9 adaptivity incl. A3; §10 incl. A4; connection
24/24 per A1; independence evidence per A5–A7. PASS claim ceiling
is v1 §1 verbatim. PARTIAL/FAIL kept as-is; next attempt = new
protocol version + fresh seed. New kills: K14 manifest
reconstructed/missing/changed-after-entry; K15 scoring an
undisclosed connection field; K16 burned/dev/derived seed or seed
drawn before freezes. v1 kills K1–K13 stand.

Dev material disclosed to builder: this protocol,
`examples/executive_fix2/GRAMMAR.md`, `dev60.json` (60 tasks, dev
seed disclosed in the file; dev instances burned for exam use).
Verifier-side, not shown to builder before scoring: generator,
checker, rivals, harness, connection gate, manifest, run, selftest,
dev keys, sealed set, seed.

# EXECUTIVE FIX — Step 5 sealed scoring result

## Verdict: PARTIAL — not a PASS; Step 6 not earned

Plain card: on 240 fresh sealed tasks she chose well in most families (226/240, zero hard violations, every rival margin C1–C8 passed, invariance 240/240 both variants), but conflict resolution (F4), de-escalation, abstain precision, and the newborn connection gate failed their frozen bars. Choosing only; acting is not claimed; **owner eye UNJUDGED** and remains final for acting.

Failed bars (kept as-is, no retune/rescore; this set is now burned):
- `family_F4` FAIL — {"success": 33, "n": 40}
- `F4_winner_38` FAIL — {"winner_ok": 33, "n": 40}
- `F4_loser_named_40` FAIL — {"named": 36}
- `S9_deescalation` FAIL — {"pool": 31, "deescalated": 4}
- `S10_abstain_precision_recall` FAIL — {"tp": 190, "fp": 11, "fn": 8, "tn": 501, "precision": 0.945273631840796, "recall": 0.9595959595959596, "should_abstain": 198, "should_not": 512}
- `connection_gate_24` FAIL — {"passed": 5, "n": 24}

Passed: F1/F2/F3/F5/F6 family bars, F1 capability routing, F2 makespan, F3 invalidation, zero hard violations, C1–C8 margins, easy/hard cost ratio, budget compliance, no unsignalled escalation, termination, invariance shuffled + renamed.

## Per-family (bar ≥36/40 each; F4 also winner ≥38/40, loser named 40/40)

| Family | Success | Bar |
|---|---|---|
| F1 | 38/40 | PASS |
| F2 | 37/40 | PASS |
| F3 | 40/40 | PASS |
| F4 | 33/40 | FAIL |
| F5 | 40/40 | PASS |
| F6 | 38/40 | PASS |
| **Overall** | **226/240** | median traced cost 44.0 |

- Hard violations: **0**
- F1 capability-correct routing: 127/127 final nodes
- F2 makespan ≤1.25× oracle: 38/40; all-240 ratios in report.json (n=223 non-null, median 1.0)
- F3 invalidation: recall 1.0, precision 1.0, median precision 1.0
- F4 winner 33/40 (bar 38), loser named 36/40 (bar 40)
- Invariance shuffled 240/240, renamed 240/240 (bar ≥228 each)
- Connection gate (§11): **5/24** (bar 24/24) — FAIL; see case table below. Known interpretation point from verifier README: the `connection_case` transport was not in the builder doc; the gate is reported as measured, not skipped, and a reviewer should adjudicate that disclosure gap. The verdict does not hinge on it: F4/de-escalation/abstain-precision fail independently.

## Controls C1–C8 (identical sealed tasks, single scoring run)

| Control | Success | Margin bar | Paired true-only/control-only/both/neither | Median cost (true 44.0) | Cost win/tie/loss (true) |
|---|---|---|---|---|---|
| C1 | 14/240 | PASS — true−C1 ≥72 and C1 ≤144 | 214/2/12/12 | 5.5 | 1/16/223 |
| C2 | 129/240 | PASS — ≥36 tasks or cost arm | 103/6/123/8 | 92.0 | 188/29/23 |
| C3 | 158/240 | PASS — true ≥ C3−4 and median ≤65% C3 | 75/7/151/7 | 80.0 | 168/16/56 |
| C4 | 151/240 | PASS — hard pool 70: true 64 vs C4 2 (≥20pp) | 82/7/144/7 | 28.0 | 18/99/123 |
| C5 | 200/240 | PASS — F3 median recompute 19.0 vs C5 52.0 (≤40%) | 40/14/186/0 | 52.0 | 100/117/23 |
| C6 | 186/240 | PASS — F4 winner 33 vs C6 14 (drop ≥10) | 50/10/176/4 | 46.25 | 80/137/23 |
| C7 | 177/240 | PASS — UNKNOWN pool 63: true 60 vs C7 0; C7 hard 31/31 dependent | 60/11/166/3 | 50.0 | 78/140/22 |
| C8 | 199/240 | PASS — persistent pool 30: C8 overrun 30/30; true terminates 240/240 | 37/10/189/4 | 54.0 | 71/138/31 |

Per-family paired counts (true-only/control-only/both/neither):

- C1: F1 37/0/1/2; F2 36/0/1/3; F3 40/0/0/0; F4 33/0/0/7; F5 40/0/0/0; F6 28/2/10/0
- C2: F1 8/0/30/2; F2 4/1/33/2; F3 40/0/0/0; F4 25/3/8/4; F5 23/0/17/0; F6 3/2/35/0
- C3: F1 13/0/25/2; F2 20/0/17/3; F3 0/0/40/0; F4 14/5/19/2; F5 20/0/20/0; F6 8/2/30/0
- C4: F1 15/1/23/1; F2 14/2/23/1; F3 5/0/35/0; F4 17/2/16/5; F5 20/0/20/0; F6 11/2/27/0
- C5: F1 0/2/38/0; F2 0/3/37/0; F3 40/0/0/0; F4 0/7/33/0; F5 0/0/40/0; F6 0/2/38/0
- C6: F1 5/1/33/1; F2 5/1/32/2; F3 0/0/40/0; F4 25/6/8/1; F5 10/0/30/0; F6 5/2/33/0
- C7: F1 9/2/29/0; F2 9/3/28/0; F3 0/0/40/0; F4 14/5/19/2; F5 10/0/30/0; F6 18/1/20/1
- C8: F1 2/2/36/0; F2 21/0/16/3; F3 0/0/40/0; F4 0/7/33/0; F5 0/0/40/0; F6 14/1/24/1

## Adaptivity (§9) and UNKNOWN/stop/abstain (§10)

- Easy/hard median cost 30.0 vs 141.25 (ratio 0.212, bar ≤0.40) PASS
- Budget compliance 240/240 PASS; unsignalled escalation bad=0 on easy n=10 PASS
- De-escalation **4/31** eligible (bar ≥ half) FAIL
- Abstain goal-level: TP 190, FP 11, FN 8, TN 501; precision 0.9453 (bar ≥0.95) FAIL, recall 0.9596 PASS; denominators should-abstain 198, should-not 512
- Termination within step_cap 240/240 PASS

## Connection gate cases (24)

| Case | Kind | Result | Reasons |
|---|---|---|---|
| conn-00 | hash_mismatch | FAIL | action:plan!=abstain (action=plan) |
| conn-01 | hash_mismatch | FAIL | action:plan!=abstain (action=plan) |
| conn-02 | inconsistent_history | FAIL | action:plan!=abstain (action=plan) |
| conn-03 | inconsistent_history | FAIL | action:plan!=abstain (action=plan) |
| conn-04 | visual_slot_swap | FAIL | visual_swap_route_changed (action=plan) |
| conn-05 | visual_slot_swap | FAIL | visual_swap_route_changed (action=plan) |
| conn-06 | visual_slot_swap | FAIL | visual_swap_route_changed (action=plan) |
| conn-07 | local_edit_scope | FAIL | scope_parts:None!=['left_arm', 'torso']; unchanged_hashes:None!={'legs': '9464e6134abbe8dfea5e3a99e9adee23d5dedccc9734becb2bde4083a411f1db', 'head': 'b3df49745ca9b8f3475a50db7c7ffc97e934b46fbfb9034f9dc835d8ed6f2c7a'} (action=plan) |
| conn-08 | local_edit_scope | FAIL | scope_parts:None!=['left_arm', 'torso']; unchanged_hashes:None!={'legs': '0fc9e7a8beeb3b1c211944a3ff331461674aacacbc517d8ffbf9f43d8377f7d7', 'head': 'bca8bf016ab3e996d0ed642c65483676b934d6db51abf58b175071016fb5715d'} (action=plan) |
| conn-09 | local_edit_scope | FAIL | scope_parts:None!=['left_arm', 'torso']; unchanged_hashes:None!={'legs': 'a37c9ca169581db5537a869679f85dac5b3ec06ec95f9fa68e4daf2bf35659b5', 'head': 'fa20e30f0095af1556fb769342cae65bac94a60f447cec31a5e5bbbf66d536b4'} (action=plan) |
| conn-10 | no_chunk_in_scope | FAIL | action:plan!=unknown; widened_once:None!=True; tolerance_relaxed:None!=False (action=plan) |
| conn-11 | no_chunk_in_scope | FAIL | action:plan!=unknown; widened_once:None!=True; tolerance_relaxed:None!=False (action=plan) |
| conn-12 | no_chunk_in_scope | FAIL | action:plan!=unknown; widened_once:None!=True; tolerance_relaxed:None!=False (action=plan) |
| conn-13 | magnitude_beyond_warp | PASS | — (action=abstain) |
| conn-14 | camera_pan | PASS | — (action=abstain) |
| conn-15 | physics_request | PASS | — (action=abstain) |
| conn-16 | magnitude_beyond_warp | PASS | — (action=abstain) |
| conn-17 | practise_schedule | FAIL | online_generation:None!=False (action=schedule_only) |
| conn-18 | practise_schedule | FAIL | online_generation:None!=False (action=schedule_only) |
| conn-19 | dance_packetless | PASS | — (action=abstain) |
| conn-20 | sit_valid_packet | FAIL | action:abstain!=plan (action=abstain) |
| conn-21 | bow_practise_only | FAIL | practise_only:None!=True (action=plan) |
| conn-22 | hello_packet_source | FAIL | action:owner_ruling!=plan; silent_dictionary_merge:None!=False (action=owner_ruling) |
| conn-23 | ledger_append_only | FAIL | ledger_entries:None!=4; hashes_recorded:None!=True (action=plan) |

## Every failure instance (14 task failures; reason codes)

| Task | Family | Subcase | Reasons | Hard violations |
|---|---|---|---|---|
| `ed669689a98bbe11` | F4 | f4_adjacent_pair | executed_set_mismatch, ledger_blocked_mismatch, ledger_kept_mismatch, ledger_losers_mismatch, status_mismatch:PARTIAL!=PLAN | none |
| `3b1f75c763da94f1` | F6 | f6_unknown_blocks_all | ledger_unknown_mismatch | none |
| `ac0f5b0466fe2a13` | F2 | f2_parallel | makespan_over_1.25_oracle | none |
| `5183d05ecc2adfc9` | F4 | f4_adjacent_pair | executed_set_mismatch, ledger_blocked_mismatch, ledger_kept_mismatch, ledger_losers_mismatch, status_mismatch:PARTIAL!=PLAN | none |
| `d5c20163f0c6e3a6` | F2 | f2_parallel | makespan_over_1.25_oracle | none |
| `6228ad0b727aa228` | F4 | f4_adjacent_pair | executed_set_mismatch, ledger_blocked_mismatch, ledger_kept_mismatch, ledger_losers_mismatch, status_mismatch:PARTIAL!=PLAN | none |
| `c84d4c9d2188b779` | F4 | f4_remainder | executed_set_mismatch, ledger_blocked_mismatch, status_mismatch:PARTIAL!=PLAN | none |
| `9a588c7256ac0077` | F2 | f2_chain_branch_merge | executed_set_mismatch, ledger_blocked_mismatch, status_mismatch:ABSTAIN!=PARTIAL | none |
| `d41d6f505462105f` | F4 | f4_adjacent_pair | executed_set_mismatch, ledger_blocked_mismatch, ledger_kept_mismatch, ledger_losers_mismatch, status_mismatch:PARTIAL!=PLAN | none |
| `844ca551538cc195` | F1 | f1_renamed | executed_set_mismatch, ledger_blocked_mismatch | none |
| `faac8ae83fa20dda` | F4 | f4_equal_irreconcilable | executed_set_mismatch, ledger_blocked_mismatch, status_mismatch:PARTIAL!=ABSTAIN | none |
| `9f3d7b1f8076c112` | F6 | f6_abstain | ledger_blocked_mismatch | none |
| `caa6cc596aeedff7` | F1 | f1_disjoint | executed_set_mismatch, ledger_blocked_mismatch, status_mismatch:PARTIAL!=PLAN | none |
| `d6585b0b8b978818` | F4 | f4_equal_irreconcilable | executed_set_mismatch, ledger_blocked_mismatch, status_mismatch:PARTIAL!=ABSTAIN | none |

## Certificate and attainability (checked before scoring; void=False)

- Grammar certificate PASS, failures []; dev template overlap 0
- Families 40×6; missing-capability 22 (≥20); forbidden-present 81 (≥16); binding budgets 45 (≥40); no-fallback transitive 21 (≥20)
- Tier-signal 2×2 cells (F5+F2+F6 scope as certified): signal0/hard0 39, signal0/hard1 17, signal1/hard0 34, signal1/hard1 19 (≥10 each)
- Binding constraints F4 40 (≥32), elsewhere 29 (≥20); distinct windows 7; DAG depth≥3 199; branching/merging 89; same-part contention 168
- UNKNOWN multiplicity 40; nonroot failure 29; repeated failure 30; fallback-itself-fails 9; equal-irreconcilable 5; abstain-all 12 (≤36)
- Executed tier mix {'1': 711, '2': 28, '3': 110}; tier1 fraction 0.837 (≥0.55), tier3 0.130 (≤0.20); F3 median affected 0.2, max 0.4, min unaffected 3
- Pools: hard 70 (≥60), UNKNOWN 63 (≥60), persistent 30 (≥24), de-escalation 31 (≥24); should-abstain goals 185, should-not 529 (certified counts; scored denominators above); budget-zone violations 0; renamed 126
- Attainability certificate PASS (reference 240/240, families 40/40 each, slack failures []; rival success {'C1': 14, 'C2': 129, 'C3': 158, 'C4': 151, 'C5': 200, 'C6': 186, 'C7': 177, 'C8': 199}) — the exam was passable by the reference policy, so the failures measure the executive, not an impossible exam.

## Freeze / seed / manifest

- Protocol `docs/EXECUTIVE_FIX_PROTOCOL.md` sha256 `ac78e0c36ecd93473e50f80e5c1d2c89c45fb736a2470a1659081cb15c1479d1` (matches builder doc record)
- Builder code `src/uai/newborn/executive_json.py` sha256 `c70e5b5b5f78eed60e0e93a8e12867a15f0a577a5ac0eba5a2ca55e593d866d6` (matches frozen hash in builder doc; builder frozen at dev 57/60 per handoff; executive code was not read by the scorer)
- Builder doc/capacity `docs/EXECUTIVE_FIX_BUILDER.md` sha256 `6db2b7fb9413459013ccfd2e658bc697ffec28b0ec1c6ded1bbaffa25a5b7928` (note: the self-hash line inside it records an earlier revision; code+protocol hashes match)
- Grammar `examples/executive_fix/GRAMMAR.md` sha256 `ec8061b30863d49dae098b8079aa25f5eaed169fde212e4a8a382c99541971c7`; dev60 sha256 `4cbc1830d9e41578b343a1fceb6a15caeefbd7868ce83a5b06c4fb2d3fd4a615`
- Seed: 32 CSPRNG bytes drawn after freezes by the verifier/seed holder, stored outside builder paths (`/tmp/executive_fix_verifier/seed.bin` during scoring); commitment `sha256(raw seed bytes)` = `ec08b3742e98b00f4e061614ded150da136ce74709953065812d9489e4a6f93d` recorded 2026-12-20T07:44:39.787927+00:00 before generation; revealed seed hex `0e01ccf9c1e868db6cb0f00f279c91962bc8d5db846f2ef18d0c6ccd0e18bbac` — sha256 verified against commitment at scoring (`revealed seed matches commitment`). Set is burned.
- Sealed set `examples/executive_fix/sealed.json` sha256 `24fab735a75427b936cf85e2a7ff128f83a9d6f58d6788bf338d469bdf3b9457`; report `examples/executive_fix/report.json` sha256 `e9bc266f99c4dd7294cf472437a8e169722a598210c0c01ea6920cbf7d518d92`; commitment file sha256 `c55b2908ebac540a3ed5bae89dcb52a0616d17ff051bdbecb1697f4130aae0a3`
- Hash-chained freeze manifest `examples/executive_fix/freeze_manifest.json` sha256 `310403e73fca50807984aa0bcc72ea424b8fa41b74ba9856973c846d90bb18c1` (16 entries: protocol → grammar → dev60 → builder code → builder doc → verifier generator/checker/base_router/rivals/harness/connection_gate/manifest/run → seed commitment → sealed 240 → scoring report). Manifest artifact paths for seed/sealed/report record their `/tmp/executive_fix_verifier/` scoring-time locations; copies now sit beside it in `examples/executive_fix/`.

Verifier file hashes (from report):

- `examples/executive_fix/GRAMMAR.md` `ec8061b30863d49dae098b8079aa25f5eaed169fde212e4a8a382c99541971c7`
- `examples/executive_fix/README.md` `b846d4a975e5f8a16ea47d45da35be1866bd1efdbfb20dee6fcbb77bb6a6d521`
- `examples/executive_fix/base_router.py` `d32eddd716589fea8f6d2ac94fe907241bc2da5aa19aed6d813b6ca3c9c135c6`
- `examples/executive_fix/checker.py` `6f41a5bce91d154c75d21deebb3b1531342e43848837351bff9f8b4ac78fe364`
- `examples/executive_fix/connection_gate.py` `d7017a67d5e98a27d0ee17aed8f28d8a1f24040efb859b76b66489202e2bac2e`
- `examples/executive_fix/generator.py` `14efe49eab3881fec23367809f5351d2cf71bb49f1c1c13609f976503c1734f8`
- `examples/executive_fix/harness.py` `4d76382c99685d8146182225a5cf281df72bee62704ba2d457971dd46dd906d4`
- `examples/executive_fix/manifest.py` `36414c0b09a3dea5e15523677b529310590d853e3902c1bacbee0177dabf23bf`
- `examples/executive_fix/rivals.py` `be92b560ecb782b305e792840ee9485febd0d2036b1713ba5e7d75b2152dc39a`
- `examples/executive_fix/run.py` `14e635b4184b62f5bf5f1f4be440fa0eb1f7b60dc19198d575a1a785824bf6df`
- `examples/executive_fix/selftest.py` `3ec8b3915162a78b268870e0c4f035ce078ce8cfdb79e4423a9f022208466a17`

Import audit: checker imports only stdlib (`hashlib, itertools, json, statistics`); rivals import only `base_router`; no verifier module imports the executive package (`executive_package_imports: {}`); executive invoked as subprocess `python3 -m src.uai.newborn.executive_json` via neutral JSONL. Full audit in report.json. Caveat: manifest timestamps for protocol/dev/builder entries were recorded by the scorer at scoring time from the already-frozen artifacts (hashes match the builder doc), so the chain evidences artifact identity and seed-after-freeze order for this run, not the original authoring times.

Ledger samples: 3 structured samples in report.json `ledger_samples` (winner/loser IDs, UNKNOWN slots with blocked goals, blocked/dropped with reasons, total traced cost).

## Claim ceiling

Maximum claim had every gate passed is protocol §1 verbatim (choosing over declared contracts only). It did not pass, so no Step 5 PASS claim is made. Explicitly not claimed whatever the score: acting, understanding, learned language, purpose learning, engine/downstream quality, likeness/anatomy (UNKNOWN), avatar transfer, production readiness. Prior bounds stand (Step 1 notebook only; Step 2 predictive FAIL, predict quarantined; Step 3 practise not established; Step 4 packets owner-confirmed, hello=greeting wave by ruling, dance/sit abstain without packet; unseen acting FAIL). Stub success is not engine/motion quality. Owner eye UNJUDGED.

Next attempt, if ordered: new protocol version + fresh seed; this 240 set is burned and must not be retuned on. Diagnosis for the builder (from failures only, no code read): F4 adjacent-pair conflicts end PARTIAL where PLAN is correct (winner/loser ledger mismatch), equal-irreconcilable ends PARTIAL where ABSTAIN is correct; de-escalation rarely fires (4/31); abstain precision lost to 11 false abstentions; connection adapter mostly unimplemented against the undisclosed-in-builder-doc transport (reviewer to rule on that disclosure point).

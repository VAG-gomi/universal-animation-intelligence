# REVIEWER — Executive ledger (UAI Step 5, protocol v4)

Role: independent reviewer, neither builder nor checker author.
Refutation attempted before any PASS language; no burned set was
rescored or retuned. Sources read: `EXECUTIVE_LEDGER_PROTOCOL.md`,
`EXECUTIVE_LEDGER.md`, `EXECUTIVE_LEDGER_BUILDER.md`,
`team_handoffs/RESEARCHER_EXECUTIVE_LEDGER.md`,
`examples/executive_ledger/{report,sealed,freeze_manifest}.json`,
grammar/anchor declaration, manifest hashes, builder/checker
import and conflict-function surface (scope/semantics audit only;
bars recomputed from report + sealed + keys + ledgers, not from
checker code). Choosing only; acting not claimed; **owner eye
UNJUDGED**, final for acting.

## Verdict: PARTIAL (stands) — 40/41 gated, Step 6 NOT earned

> The fresh 240 was scored from 0/240 and every performance bar
> re-earned: 240/240 tasks, all families 40/40, F4 winner/loser/
> silent 40/40, abstain precision/recall 1.0, UNKNOWN ledger
> 67/67, rivals/invariance/connection all PASS as measured. The
> one failed gated bar is `independence_evidence` (12/17), and it
> caps the verdict exactly as the report states: bars as
> measured, independence consistent at most, NOT established.
> PARTIAL is honest; PASS would trigger K17/K23. The ledger
> method itself reconciles (below); the deficit is evidence
> anchoring, not choosing.

## 1. Ledger reconciliation — refutation attempted, holds

- Base: fix2 families 38+37+40+39+40+37 = 231/240, 9 open
  entries by section (1 UNKNOWN-ledger + 4 abstain/PARTIAL +
  4 executed/blocked residual) reconcile with family failures
  (2+3+0+1+0+3 = 9). No double-count found.
- Fix3 repairs carried as knowledge, not credit: abstain
  precision (FP 11→3), UNKNOWN ledger (62/63→67/67), connection
  recording, gated counting. Fresh run re-earned each from zero;
  no pooling/averaging with fix2/fix3 anywhere in report bars.
- Only F4 section changed, as far as reviewer can verify:
  builder doc scope = † preference-drop label + equal-conflict
  direct-scope PARTIAL, one file (`executive_json.py`
  1691→1814 lines, sha256 `5173bc52…` matches builder doc,
  `builder_code_hashes.json`, and current file); all other
  newborn module hashes match the builder doc's unchanged list;
  no task/family/ID-keyed rule found by grep (only comments
  naming F3/F4 sections); imports stdlib + newborn + numpy
  (connection fixtures), no verifier-side import — this
  partially repairs the report's "builder import audit UNKNOWN"
  item, but does not repair independence timing (below).
  **Downgrade kept:** the pre-fix baseline file is preserved
  outside the repo, so a line-level diff proving *only* the F4
  section changed is builder-asserted + hash-consistent, not
  independently diff-verified by this reviewer. K22 not
  triggered on available evidence; scope claim is bounded.
- Fresh ledger states: every carried entry re-proved except
  independence. **Correction:** report labels independence
  "REGRESSED" — it did not regress; it was not established in
  fix2 or fix3 and is still not established (12/17 items, more
  present than fix3). Correct label: still-open entry, recorded,
  not excused. The mislabel does not change the verdict.

## 2. Bars recomputed (not copied)

Recomputed independently from `per_task` + sealed tasks/keys:

- Families 40/40 ×6, total 240/240; status = oracle status
  240/240 (PLAN 132, PARTIAL 84, ABSTAIN 20, STOP 4); failures
  list empty; hard-violation fields empty; no attempt on a
  hard-forbidden engine class.
- Abstain B2: TP 198, FP 0, FN 0, TN 512 (excluded preference
  30, user-stop 20, F3/F5 360) — precision/recall 1.0, pool
  bounds held. Note denominators identical to fix3 (198/512):
  construction quotas fix the skeleton; instances/IDs are fresh
  and dev signature overlap is 0, so this is a cloned difficulty
  profile, not reuse — stated as a bound on "freshness".
- UNKNOWN ledger: closure recomputed goal-by-goal (transitive
  slot deps): 67/67 exact, provenance verbatim, no duplicates;
  blocked/dropped completeness exact on all 240.
- F4: kept/loser partition exact on all 240 tasks (62 conflict
  entries, no constraint in neither/both, no loser twice);
  F4 kept sets and loser→winner mapping match the L4.6
  certificate 40/40 (adjacent pairs 6×4, user-vs-hard-law 6,
  equal-irreconcilable 4, remainder 4, three-way 2; binding 40).
- Traced shape, the heart of the repair: 9 verifier+forbidden
  tasks. The 2 with a measure-capable `measurer_alt` engine
  (both F1) kept **both** constraints, verifier ran on the alt
  engine, no conflict entry — satisfiability semantics, not the
  fix3 pairwise table. The 7 F4 instances have only `measurer`
  measure-capable, so conflict is genuine under L4.3 and the
  forbidden constraint is correctly the loser. No plan
  satisfying both a named winner and loser (no exam defect).
- † reason: 7 uses, all preference goals in whole-task ABSTAIN
  (3 F4 + 4 F6), never in PLAN/PARTIAL/STOP, never mandatory.
  Equal-conflict: 2 PARTIAL with independent goals executed
  (direct goal `conflict_equal`, dependents
  `dependency_blocked`), 2 ABSTAIN where nothing could execute —
  the whole-task-abstain-where-PARTIAL pattern did not recur.
  User-vs-hard-law: 6, winner `"hard_law"`, 3 PARTIAL/3 ABSTAIN
  by executability. Reason vocabulary closed (13); counts:
  unknown_slot 83, dependency_blocked 69, engine_failure 25,
  missing_capability 20, user_stop 20+1, conflict_hard_law 6,
  conflict_equal 4, packet_absent 3, forbidden_only 2, budget 1,
  † 7.
- Budget: 0 overruns (15 zero-budget ABSTAINs at cost 0).
  Easy/hard median 40.0/152.25 = 0.263 ≤ 0.40 (easy n=10, hard
  n=20; multi-goal subset identical pools — same numbers, not
  an independent second measurement). De-escalation pool 49 by
  keys. Connection: 24 cases, 24 distinct inputs recomputed,
  full input/response/fields recorded.
- Rivals: paired counts arithmetic exact (both+true_only+
  rival_only+neither = 240; rival totals C1 25, C2 149, C3 174,
  C4 97, C5 200, C6 188, C7 191, C8 215; per-family both-sums
  reconcile); margins all clear their thresholds with slack
  (C6 winner drop 30 ≥ 10; C4 pool 68, C7 pool 67, C8 pool 37).
- Seed: sha256(revealed seed) = commitment `0ffa18eb…`,
  verified; commitment differs from burned fix1/fix2/fix3
  commitments; void regenerations 0.
- Certificate/attainability: all certificate checks PASS as
  listed; reference 240/240, attainability bars 40/41 with
  independence the sole FAIL (excluded from attainability, as
  stated). **Downgrades kept:** (a) checker imports shared
  helpers from the reference module (`candidate_engines`,
  `kept_predicates`, `slot_closure`, …) — conflict *search*
  functions are separate (`satisfiable`/`resolve_conflicts_checker`
  vs `_ref_satisfiable`/`resolve_conflicts`), so L4.6 separate-
  implementation is met for search, but the 240/240 checker/
  reference agreement is not a fully independent cross-check:
  shared candidate/predicate helpers could carry one misreading
  into both. (b) Several bars are scorer-asserted rather than
  recomputable from published artifacts (invariance match counts
  without variant ledgers; F3 recall/precision aggregates
  without invalidated-node lists; F1 routing aggregate; rival
  per-task outcomes beyond paired counts) — B8's "recompute
  every bar" is met for the ledger/abstain/UNKNOWN/F4/budget/
  connection core, partial elsewhere. (c) Weak pools, named:
  independent-branches eligible only 8 (all `unknown_transitive`,
  ≥90% bar on n=8), easy cell n=10, `all_or_nothing` tasks 0 in
  the sealed set (that †/equal sub-shape untested fresh).

## 3. Independence — refutation succeeds; FAIL stands

- Manifest: 19 entries, canonical order, hash chain linked,
  every artifact hash matches the current file. `dev60_keys`
  and `builder_capacity` present (fix3 gap repaired).
- But: anchor declaration was written after protocol freeze and
  after builder work began (declared honestly in the artifact);
  stages 1–3 (protocol, grammar+dev60 disclosure, builder
  freeze) have no external anchor; anchors are local git
  commits in `examples/executive_ledger/.git` — not third-party
  timestamp, pushed repo, or owner receipt; all freeze entries
  carry the same timestamp second (09:33:41Z), so intra-run
  freeze order rests on the hash chain and the run script, not
  on external time; builder/protocol-author session IDs are
  `unknown_session` (L2 fails); dev60 disclosure to builder
  before freeze unverified; checker author = seed holder (same
  session id in both roles — allowed by L5 wording, weaker than
  four separate roles as drawn in L2).
- Kills: K17/K23 trigger only if independence is claimed — it
  was not; the report caps itself. K21: no evidence of non-L4
  scoring (traced shape above). K22: no evidence of ledger
  discard or unlisted outside-scope change (bounded per §1).
  Therefore PARTIAL, not FAIL, and not PASS.

## 4. Gaming checks

No ID/order/family keying found in builder surface; invariance
240/240 both variants as measured (scorer-asserted, §2b);
both-kept loophole closed by certificate-proven joint
unsatisfiability on all 40 F4; † not usable as universal excuse
(7 uses, all in-shape); abstain pool not diluted (198/512);
connection inputs distinct with fresh values; gated count
exactly 41, non-gated separate, every bar detailed. Perfect
240/240 is consistent with reference attainability 240/240 and
quota-cloned construction; it proves choosing over these
declared contracts, nothing about acting.

## Bottom line

Ledger method validated as accounting: start 231/240, trace F4,
fix only that section, carry fix3 repairs, fresh score reset —
and the fresh exam re-proved every performance account. The
single open entry is independence evidence, unchanged in kind
since fix2: without pre-stage-1 external anchors and recorded
role identities, PASS and Step 6 remain unearned however clean
the bars are. Next attempt, if ordered: protocol v5, fresh seed,
anchors declared before stage 1 with a genuinely external
mechanism, baseline builder file retained in-repo for diff
verification, variant/F3/rival per-task artifacts published for
full B8 recomputation — still starting from this ledger, never
from zero. This set/seed/connection cases are burned.

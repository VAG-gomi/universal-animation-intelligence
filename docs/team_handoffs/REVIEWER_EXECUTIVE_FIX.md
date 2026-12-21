# REVIEWER — EXECUTIVE FIX (Step 5) independent refutation

## Verdict: PARTIAL confirmed; strength downgraded; Step 6 NOT earned

Plain card: the report's PARTIAL is correct and cannot be upgraded —
four independent frozen bars fail by wide margins. But two of its
framings are downgraded: (1) "fresh sealed / independent" is
**not established** by the artifacts (freeze order was reconstructed
at scoring time), so this is a measured PARTIAL on a revealed set,
not a fully evidenced independent sealed proof; (2) the connection
gate's exact 5/24 is **not a fair adapter score** (expected output
field names were undisclosed), though the gate FAIL itself stands
under any fair crediting. Choosing only; acting not claimed;
**owner eye UNJUDGED**, final for acting. Set is burned; no
retune/rescore; next attempt = new protocol version + fresh seed.

Reviewed: `docs/EXECUTIVE_FIX.md`, `docs/EXECUTIVE_FIX_PROTOCOL.md`,
`docs/EXECUTIVE_FIX_BUILDER.md`, `examples/executive_fix/{GRAMMAR.md,
README.md,report.json,sealed.json,commitment.json,
freeze_manifest.json,checker.py,connection_gate.py,run.py}`,
builder entrypoint imports. All hashes in the report re-verified
against current files (protocol `ac78e0c3…`, builder code
`c70e5b5b…`, grammar, dev60, sealed, report, manifest, verifier
files) — OBSERVED match. Revealed seed sha256 re-computed =
commitment `ec08b374…` — OBSERVED match.

## 1. Bars: refutation attempted, PARTIAL survives

Recomputed from `report.json` (paired counts sum to 240 and to
226/control-success for every C1–C8; families sum to 226):

Failed, each alone blocks PASS (§12), none marginal except abstain:
- F4 33/40 (bar ≥36); winner 33/40 (bar ≥38); loser named 36/40
  (bar 40/40). 7 of 14 failures are F4, mostly adjacent-pair
  PARTIAL-where-PLAN and equal-irreconcilable PARTIAL-where-ABSTAIN.
- De-escalation 4/31 (bar ≥ half = ≥15.5). Not close.
- Abstain precision 190/201 = 0.9453 (bar ≥0.95; one fewer FP
  would pass), recall 190/198 = 0.9596 PASS. Denominators reported.
  Note unexplained: certificate counts should-abstain 185 /
  should-not 529 vs scored pool 198/512 (checker: mandatory goals,
  F1+F2+F4+F6, user-stop excluded; reference TP=198 confirms the
  scored pool is internally consistent). Minimums ≥60+60 hold
  either way; report should have explained the two count bases.
- Connection gate 5/24 (bar 24/24) — see §3 for fairness bound.

Passed as measured: F1 38, F2 37, F3 40, F5 40, F6 38 (bar 36);
zero hard violations; invariance 240/240 shuffled and renamed
(bar ≥228); C1–C8 margins all pass with room (C1 226−14=212 ≥72
and 14 ≤144; C2 +97 ≥36; C3 44.0 ≤ 0.65×80 and 226 ≥ 158−4;
C4 hard pool 64 vs 2, diff 62 ≥14; C5 19.0 ≤ 0.40×52; C6 winner
drop 33→14 = 19 ≥10; C7 UNKNOWN pool 60 vs 0, C7 hard 31/31
dependent; C8 overrun 30/30, termination 240/240); easy/hard cost
30.0 vs 141.25 (ratio 0.212 ≤0.40); budget compliance; no
unsignalled escalation (0/10 easy); F1 routing 127/127; F2
makespan 38/40; F3 invalidation recall/precision 1.0/1.0.
Attainability: `sealed.json` carries reference 240/240, all bars
pass, rival successes identical to scoring run — exam was passable
by the reference policy; failures measure the executive. (Slack
check in `run.py` is weaker than §14's letter for C4–C8/§9–§10,
but reference numbers themselves clear those bars widely, so the
conclusion stands.)

Downgrade on "passed" completeness (K12 would bite only a PASS
claim; none is made): several protocol bars have no separate
measured entry in `report.json` — F2 failure-recovery ≥36/40 and
retry-cap, §9 easy/hard ratio within multi-goal subset and
cost-per-node, §10 taint recall 100%, independent-branch ≥36/40,
UNKNOWN-ledger completeness, task-level abstain precision/recall.
Some are implied (F3 unaffected identity by 40/40 + zero hard
violations), but the report's passed list must be read as
"measured bars", not "every §6–§10 clause verified".

## 2. Independence: NOT ESTABLISHED (downgrade)

- Manifest entries 1–13 (protocol → verifier run.py) are
  timestamped 2026-12-20T07:44:32–33Z within ~1 second, recorded
  by the scorer at scoring time from already-frozen artifacts —
  the report admits this. The chain therefore evidences artifact
  identity, **not** freeze order, authoring times, or that the
  builder froze before the seed draw. Seed commitment artifact
  timestamp 07:44:39Z precedes sealed generation 07:44:42Z, but
  the manifest seed entry is 07:44:44Z, after generation. §3/§13
  order is asserted, not evidenced. Absence = independence not
  established = no PASS whatever the score (§3) — consistent with
  PARTIAL, fatal to any stronger claim.
- Builder doc self-hash line (`af545069…`) does not match the
  file (`6db2b7fb…`); report discloses this. Capacity disclosure
  is thin: "~30 hand rules, no lookup" with no registry
  assumptions stated (§3.3 asks for them). "Frozen at dev 57/60"
  is a handoff assertion, not in the artifacts checked.
- Import audit covers verifier files only: checker stdlib-only,
  rivals import only `base_router`, no verifier module imports the
  executive package — OBSERVED. The converse (builder imports
  nothing verifier-side) is not in the report; reviewer checked
  `executive_json.py` imports directly: `sys, json, itertools,
  hashlib` only. Neutral JSONL subprocess transport OBSERVED in
  harness/grammar. No evidence builder saw sealed instances —
  and, symmetrically, no artifact evidence it could not have.
  UNKNOWN, not a kill: no K3/K9/K11 violation is observed.

## 3. Connection gate disclosure: FAIL stands, 5/24 downgraded

Ruling on the flagged point: the `connection_case` transport
**was** disclosed in `GRAMMAR.md` (the builder-facing spec) and
§11 behaviours were in the frozen protocol; "not in the builder
doc" is literally true but the builder doc is not the disclosure
boundary. However, the case-specific expected **output field
names** (`scope_parts`, `unchanged_hashes`, `widened_once`,
`tolerance_relaxed`, `online_generation`, `practise_only`,
`silent_dictionary_merge`, `ledger_entries`, `hashes_recorded`,
`route`) appear in neither GRAMMAR, builder doc, nor protocol.
Pure missing-field failures: conn-07/08/09, 17/18, 21, 23 (7);
visual-swap conn-04/05/06 fail only on undisclosed `route`.
Crediting all 10 gives at most 15/24 — still FAIL. Legitimate
behaviour failures remain: hash-mismatch and inconsistent-history
did not abstain (4), no-chunk did not return unknown (3),
sit-with-valid-packet abstained (1), hello returned owner_ruling
instead of plan (1). The adapter that ran is a keyword heuristic
echoing the case, not a wiring to the real newborn servants, so
§2/§11 connection is genuinely unproven — but 5/24 must not be
quoted as a fair adapter-quality number. Next protocol version
must disclose the full connection schema (fields included) as dev
material before builder freeze, per §11's own "disclosed" term.

## 4. Claim ceiling and bounds

Report's ceiling is honoured: no acting/understanding/language/
likeness/anatomy claim; prior Step 1–4 bounds restated; stub
success not sold as engine quality; owner eye UNJUDGED. Maximum
honest claim from this run: *on this revealed 240-task set, under
this checker, the executive scored 226/240 with zero hard
violations and all measured rival margins passed, while conflict
resolution, de-escalation, abstain precision, and the connection
gate failed their frozen bars — PARTIAL, Step 6 not earned, set
burned.* Anything calling it an independent sealed proof, or
quoting 5/24 without the disclosure bound, overclaims.

Required before any next attempt: new protocol version; freeze
manifest written at each freeze event (not reconstructed);
connection schema fully disclosed; capacity disclosure completed;
unmeasured §6/§9/§10 bars either measured or explicitly scoped;
abstain count bases reconciled. No retune on this set.

# Executive ledger verifier artifacts (protocol v4)

Independent checker/scorer side for
`docs/EXECUTIVE_LEDGER_PROTOCOL.md`. The checker author read that
protocol, the fix3 harness (burned-set diagnosis), and the fix2
harness oracle semantics — not executive implementation code and
not the builder doc (existence + file hashes only).

- `GRAMMAR.md` — disclosed grammar/interface (L4 predicate fields,
  conflict satisfiability, applicable reasons).
- `dev60.json` / `dev60_keys.json` — disclosed dev material (L4.7
  shapes with correct ledgers), burned for exam use.
- `base_router.py` — verifier-side reference policy + rival
  variants; reference conflict resolution is an independent exact
  search (goal-by-goal backtracking), separate from checker code.
- `generator.py` — fresh 240 generator, grammar + L4.6 F4
  determinacy certificate, dev60 generation.
- `checker.py` — oracle, checker exact-search conflict resolution
  (assignment enumeration + permutation scheduling), plan/ledger
  validation, invariance variants, 41 gated bars.
- `rivals.py` — C1-C8. `harness.py` — stub + subprocess JSONL
  transport. `connection_gate.py` — B5 24-case gate.
- `manifest.py` — L5 append-only hash-chained manifest + local git
  stage anchors (bounds in `anchor_declaration.md`).
- `selftest.py` — disclosed test-seed selftest; never runs the
  executive. `run.py` — freeze, anchors, CSPRNG seed after freezes,
  commitment before generation, seal, single scoring run; refuses
  re-run once `freeze_manifest.json` exists.

Outputs after scoring: `commitment.json`, `sealed.json`,
`freeze_manifest.json`, `builder_code_hashes.json`, `report.json`,
`docs/EXECUTIVE_LEDGER.md`. Set burned after scoring.

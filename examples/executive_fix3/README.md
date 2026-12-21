# Executive fix3 verifier artifacts

Independent checker/scorer side for `docs/EXECUTIVE_FIX3_PROTOCOL.md`.
The checker author read only that protocol (incorporating v1/v2) and
the disclosed grammar/transport specification — not executive
implementation code and not the builder doc.

- `GRAMMAR.md` — disclosed grammar/interface (B2/B3/B5 overrides).
- `base_router.py` — verifier-side competent base scheduler; reference
  policy and rival variants share it (visible input only).
- `generator.py` — fresh 240-task generator + grammar certificate.
- `checker.py` — oracle, plan/ledger validation, gated-bar accounting
  (B8: numerator/denominator/pool/threshold/detail per bar).
- `rivals.py` — C1-C8 rival routers.
- `harness.py` — stub outcome engine; executive subprocess transport
  over the public JSON interface only.
- `connection_gate.py` — B5 24-case gate, full response recording.
- `invariance.py` — shuffled/renamed variants.
- `manifest.py` — B6 append-only hash-chained freeze manifest.
- `selftest.py` — disclosed test-seed selftest (never runs executive).
- `run.py` — seal + single scoring run. Refuses re-run once
  `freeze_manifest.json` exists; seed file in `/tmp`, mode 0600,
  never overwritten; commitment recorded before generation.

Outputs after scoring: `commitment.json`, `sealed.json`,
`freeze_manifest.json`, `report.json`, and
`docs/EXECUTIVE_FIX3.md`. The set is burned after scoring.

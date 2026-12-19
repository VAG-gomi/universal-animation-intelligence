# preunseen — Seen-Loop Rehearsal & Attachment Validation layer

Protocol: `docs/PREUNSEEN_PROTOCOL.md` (hashed before scoring).
Report: `docs/PREUNSEEN_LEARNING_LAYER.md`.
Results: `examples/preunseen/results.json`.

What it is: the learning layer BEFORE any unseen exam. Organs rehearsed
and attachment-validated on seen/validation material only (outer
leave-one-loop-out = validation; all 5 loops burned races31-53; inner
nested folds only for LHE ledger calibration). Step3 unseen FAIL stands
regardless; this layer earns (or fails to earn) the right to ask.

Connection map (inside existing organs, not beside):
race47 rig K=12 -> segment deltas -> [CFHM hazard (predicted-history) +
fear/clock gate (predicted spacing) + prev issued delta (efference)] ->
rehearsed ridge (trained on own rollout inputs, 3 rounds) blended with
Aigrim taskvec specialists -> delta -> state -> race48 state_to_flow ->
warp own seed pixels. MAF psi separability, LHE ledger/EIG, proprio
perturbation recovery are organ tests with non-degenerate controls.

Run: `~/workspace/venvs/uai/bin/python -m uai.preunseen.run`
(from `~/workspace/uai`, PYTHONPATH=src) — prints progress only.
Tests: `tests/test_preunseen.py`.

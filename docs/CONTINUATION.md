# Continuation (2026-12-17)
Evidence: EXPERIMENTAL EVIDENCE exact assets/clips only. Protocol
UPPER_BODY_PROTOCOL.md pre-registered sha256 e99c6cf1… before scoring.
Results examples/continuation/results.json. Run:
`PYTHONPATH=src ~/workspace/venvs/uai/bin/python -m uai.continuation.run_experiment`
- Upper-body mode landmarks 0-22: pass_bounded 5/8 (fails elbow_angle_l
  idle/waking, forearm_ratio_l working), controls 0/2. Full-body 0/8 stands.
- Hand (7.8MB) / face (3.8MB) Apache-2.0 same MediaPipe runtime:
  hands total 5, faces 2/8. Weak on anime; finger anatomy NOT verified.
- Video mode idle: 60/60 detected, wrist jump mean .142 max .389 —
  temporal continuity poor/unproven, accuracy UNKNOWN.
- Cross-subject CMU 02/08/16/35: ridge 0/4 beats both; linear wins
  3/4, persistence 16_01. Action-label identity across subjects unverified.
- Transfer to 0.8x skeleton exact directions/bones; local edit preserves
  outside bit-identical; 10x loop seam discontinuity reported.
Bounds: imported models not UAI-trained, params not claimed; identity
owner-eye; no general/pro claim.

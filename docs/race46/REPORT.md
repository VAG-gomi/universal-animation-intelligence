# UAI race46 kit — built after data-path decision (2026-12-18)

Creator polymath chose: commercial-clean licensed data + own capture.
Protocol was pre-registered and pushed (0fabbe3). This kit builds the
two pieces that do not need data yet, so capture is the only wait.

## 1. Direction+magnitude loss (deterministic reference, pure numpy)
`direction_loss.py` — separates which-way (cosine) from how-much
(bounded log-magnitude), plus a stillness term for intentionally
still targets. The torch version must match this reference exactly.

Proven by `test_race46_kit.py` (all pass):
- The freeze wound, measured: when the future is left-or-right,
  MSE scores freeze 0.500 vs committing 1.000 — MSE *prefers* freezing.
  New loss scores freeze 1.500 vs committing 1.000 — no free pass.
- Identical motion = 0 loss. Half-magnitude right direction (0.19)
  < freeze (1.50) < opposite direction (2.00).
- Still target: predicting still is free, predicting motion is taxed.
- Two defects caught in my own first version before delivery:
  epsilon made identical motion score 1.7e-9 (fixed, now exact 0);
  unbounded log-magnitude made freeze explode to 188.7 (bounded 0..1).

## 2. Manifest gate (data legality + leakage, checked before training)
`manifest_gate.py` — a clip enters race46 only with commercial-clean
source (own_capture / commercial_licensed / public_domain / cc0),
consent flag for own capture, declared split, explicit intention,
and zero content-hash overlap between train and held_out.
Gate tests pass: clean manifest accepted; research-only source,
missing consent, and train/held-out overlap all rejected.

## 3. Capture checklist
`CAPTURE_CHECKLIST.md` — 10 actions × 3 takes on a phone is enough
to start. Creator sends clips; hashing, manifest, split, gate,
training and held-out judging are already prepared.

## Honest limits
- This does not fix UAI yet. No race46 training has run; torch is
  still missing here and no capture data exists yet.
- Loss is proven on synthetic deltas only — that proves the freeze
  incentive is removed, not that unseen acting will pass.
- Final gate unchanged: held-out beats copy/still AND creator's eyes.

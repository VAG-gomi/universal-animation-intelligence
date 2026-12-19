"""Aigrim-fitted learning category inside UAI: consolidation.

Ported mechanisms from owner's Aigrim repo (MIT, VAG-gomi/aigrim
v0.4.0, upstream pristine in workspace/aigrim-fresh): deterministic
xorshift rng, WeightSpace ops + safety limits, analytic-gradient
Adam training. Fitted onto UAI rig state, not beside it: weights
here are UAI delta-predictor weights; merge/task-vector = offline
consolidation of per-situation specialists (living analog: sleep
consolidation, missing organ per docs/UAI_VS_LIVING_BEING.md).
Cosmetic Aigrim parts NOT ported: CNN sum-collapse, WebGPU shell,
multiplier/dial claims (unreproduced, audit 2026-12-17)."""
from .core import (rng, interpolate, task_vector, apply_vector,
                   merge, prune, quantize, limits, safe_apply,
                   DeltaMLP)
__all__ = ["rng", "interpolate", "task_vector", "apply_vector",
           "merge", "prune", "quantize", "limits", "safe_apply",
           "DeltaMLP"]

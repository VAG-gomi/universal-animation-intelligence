"""Seen-Loop Rehearsal & Attachment Validation layer (pre-unseen).
Protocol docs/PREUNSEEN_PROTOCOL.md. Seen/validation only, burned loops,
no unseen claim. See NOTES.md."""
from .core import (Pipeline, Segment, SeedContext, HazardTracker,
                   hazard_features_from_history, edges_from_seed,
                   rollout_metrics, delta_metrics, direction_cos,
                   auroc, ROLLOUT_ARMS, ONE_STEP_ARMS, BASE_SEED)
__all__ = ["Pipeline", "Segment", "SeedContext", "HazardTracker",
           "hazard_features_from_history", "edges_from_seed",
           "rollout_metrics", "delta_metrics", "direction_cos",
           "auroc", "ROLLOUT_ARMS", "ONE_STEP_ARMS", "BASE_SEED"]

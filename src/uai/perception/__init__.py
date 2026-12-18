"""Perception: imported MediaPipe pose landmarks + UAI-side evaluation.

The pose model is imported (Google MediaPipe BlazePose GHUM 3D Lite,
Apache-2.0), not trained by this project. UAI code here only evaluates
landmark plausibility (anatomy bounds) and records identity bounds:
pose landmarks never establish identity/likeness.
"""
from .landmarks import LANDMARK_NAMES, evaluate_pose, proportion_descriptor

__all__ = ["LANDMARK_NAMES", "evaluate_pose", "proportion_descriptor"]

"""UAI prototype: deterministic Stage 2 vertical slice (baseline only)."""

from .curves import sample_keyframes, smoothstep
from .evaluate import evaluate
from .model import Character, Keyframe, Scene, validate_scene
from .planner import (
    ACTIONS,
    BONES,
    JOINTS,
    JOINT_LIMITS,
    forward_kinematics,
    parse_instruction,
)
from .predict import run_experiment
from .render import export_project, render_svg

__version__ = "0.1.0"

__all__ = [
    "ACTIONS",
    "BONES",
    "JOINTS",
    "JOINT_LIMITS",
    "Character",
    "Keyframe",
    "Scene",
    "__version__",
    "evaluate",
    "export_project",
    "forward_kinematics",
    "parse_instruction",
    "render_svg",
    "run_experiment",
    "sample_keyframes",
    "smoothstep",
    "validate_scene",
]

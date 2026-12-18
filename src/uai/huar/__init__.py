"""HUAR + Animation World Model (draft v0.2 L1/L2).
Scene state S_t=(O,G,P,M,C,E); future prediction with uncertainty.
Identity anchor separate from pose/delta. No freeze gates."""
import numpy as np
from dataclasses import dataclass, field

@dataclass
class SceneState:
    objects: list = field(default_factory=list)      # O identities
    geometry: np.ndarray = None                       # G
    pose: np.ndarray = None                           # P
    motion: np.ndarray = None                         # M velocity
    camera: dict = field(default_factory=lambda: {"fixed": True})  # C
    events: list = field(default_factory=list)        # E
    identity_anchor: np.ndarray = None                # never motion

def predict_future(state, steps=10, uncertainty=0.1):
    """Constant-velocity world prediction; uncertainty grows with horizon."""
    futures = []
    pose = state.pose.copy(); vel = state.motion.copy()
    for k in range(1, steps + 1):
        pose = pose + vel
        futures.append({"k": k, "pose": pose.copy(),
                        "uncertainty": uncertainty * k})
    return futures

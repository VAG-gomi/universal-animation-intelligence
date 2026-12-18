"""Minimal BVH parser + forward kinematics (stdlib + numpy).

BVH channel order is honoured exactly as declared (CMU conversion uses
Zrotation Yrotation Xrotation). Rotations are degrees, intrinsic composition
in declared channel order: R = R_first @ R_second @ R_third.
Units are BVH file units (CMU conversion: inches, per CMU FAQ tradition;
this module reports file units and does not silently convert).
"""
from __future__ import annotations
import math, re
from dataclasses import dataclass, field
import numpy as np

@dataclass
class Joint:
    name: str
    offset: np.ndarray
    channels: list[str] = field(default_factory=list)
    children: list["Joint"] = field(default_factory=list)
    parent: str | None = None
    channel_start: int = 0
    end_site_offset: np.ndarray | None = None

@dataclass
class BVH:
    root: Joint
    joints: list[Joint]          # preorder, excluding End Sites
    frames: np.ndarray           # (n_frames, n_channels)
    frame_time: float
    @property
    def fps(self): return 1.0 / self.frame_time
    @property
    def joint_names(self): return [j.name for j in self.joints]

_TOKEN = re.compile(r"\{|\}|[^\s{}]+")

def parse_bvh(text: str) -> BVH:
    tokens = _TOKEN.findall(text)
    pos = 0
    joints: list[Joint] = []
    channel_cursor = [0]
    def peek(): return tokens[pos] if pos < len(tokens) else None
    def take():
        nonlocal pos; t = tokens[pos]; pos += 1; return t
    def expect(t):
        got = take()
        if got != t: raise ValueError(f"BVH parse: expected {t!r} got {got!r}")
    def parse_joint(parent_name):
        kind = take()
        if kind not in ("ROOT", "JOINT"): raise ValueError(f"BVH parse: expected ROOT/JOINT got {kind!r}")
        name = take(); expect("{")
        joint = Joint(name=name, offset=np.zeros(3), parent=parent_name)
        joints.append(joint)
        while True:
            t = peek()
            if t == "OFFSET":
                take(); joint.offset = np.array([float(take()) for _ in range(3)])
            elif t == "CHANNELS":
                take(); n = int(take())
                joint.channels = [take() for _ in range(n)]
                joint.channel_start = channel_cursor[0]; channel_cursor[0] += n
            elif t in ("JOINT",):
                joint.children.append(parse_joint(name))
            elif t == "End":
                take(); expect("Site"); expect("{"); expect("OFFSET")
                joint.end_site_offset = np.array([float(take()) for _ in range(3)])
                expect("}")
            elif t == "}":
                take(); break
            else:
                raise ValueError(f"BVH parse: unexpected token {t!r} in joint {name}")
        return joint
    expect("HIERARCHY")
    root = parse_joint(None)
    expect("MOTION"); expect("Frames:"); n_frames = int(take())
    expect("Frame"); expect("Time:"); frame_time = float(take())
    values = [float(t) for t in tokens[pos:]]
    n_channels = channel_cursor[0]
    if len(values) != n_frames * n_channels:
        raise ValueError(f"BVH motion size {len(values)} != {n_frames}x{n_channels}")
    frames = np.array(values, dtype=np.float64).reshape(n_frames, n_channels)
    return BVH(root=root, joints=joints, frames=frames, frame_time=frame_time)

def _rot(axis: str, deg: float) -> np.ndarray:
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == "X": return np.array([[1,0,0],[0,c,-s],[0,s,c]], float)
    if axis == "Y": return np.array([[c,0,s],[0,1,0],[-s,0,c]], float)
    if axis == "Z": return np.array([[c,-s,0],[s,c,0],[0,0,1]], float)
    raise ValueError(axis)

def forward_kinematics(bvh: BVH, frame_index: int) -> dict[str, np.ndarray]:
    """World positions (file units) for every joint in one frame."""
    values = bvh.frames[frame_index]
    out: dict[str, np.ndarray] = {}
    def walk(joint: Joint, parent_R: np.ndarray, parent_p: np.ndarray):
        local_p = joint.offset.copy(); R = np.eye(3)
        for i, ch in enumerate(joint.channels):
            v = values[joint.channel_start + i]
            if ch == "Xposition": local_p[0] += v
            elif ch == "Yposition": local_p[1] += v
            elif ch == "Zposition": local_p[2] += v
            elif ch.endswith("rotation"): R = R @ _rot(ch[0], v)
            else: raise ValueError(f"unknown BVH channel {ch}")
        world_R = parent_R @ R
        world_p = parent_p + parent_R @ local_p
        out[joint.name] = world_p
        for child in joint.children: walk(child, world_R, world_p)
    walk(bvh.root, np.eye(3), np.zeros(3))
    return out

def extract_positions(bvh: BVH, joint_names: list[str], frame_indices) -> np.ndarray:
    """(len(frame_indices), len(joint_names), 3) world positions."""
    rows = []
    for fi in frame_indices:
        pos = forward_kinematics(bvh, int(fi))
        missing = [n for n in joint_names if n not in pos]
        if missing: raise KeyError(f"joints not in BVH: {missing}")
        rows.append([pos[n] for n in joint_names])
    return np.array(rows, dtype=np.float64)

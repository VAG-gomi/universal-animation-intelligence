"""Smoothstep keyframe interpolation for the UAI prototype."""

from __future__ import annotations

from typing import Any

from .planner import forward_kinematics


def smoothstep(u: float) -> float:
    """Clamped smoothstep easing: 0 at u<=0, 1 at u>=1, 0.5 at u=0.5."""
    u = min(1.0, max(0.0, float(u)))
    return u * u * (3.0 - 2.0 * u)


def _angles_at(keyframes: list[dict[str, Any]], t: float) -> dict[str, float]:
    """Interpolated sparse angles at time t (missing joint means 0 deg)."""
    if t <= keyframes[0]["t"]:
        return dict(keyframes[0].get("angles") or {})
    if t >= keyframes[-1]["t"]:
        return dict(keyframes[-1].get("angles") or {})

    for earlier, later in zip(keyframes, keyframes[1:]):
        if earlier["t"] <= t <= later["t"]:
            span = later["t"] - earlier["t"]
            u = 0.0 if span == 0 else (t - earlier["t"]) / span
            s = smoothstep(u)
            joints = set(earlier.get("angles") or {}) | set(later.get("angles") or {})
            return {
                joint: (1.0 - s) * float((earlier.get("angles") or {}).get(joint, 0.0))
                + s * float((later.get("angles") or {}).get(joint, 0.0))
                for joint in sorted(joints)
            }
    return dict(keyframes[-1].get("angles") or {})  # unreachable for sorted input


def sample_keyframes(
    keyframes: list[dict[str, Any]], fps: int, duration: float
) -> list[dict[str, Any]]:
    """Sample keyframes into frames [{t, angles, positions}].

    Produces round(duration * fps) + 1 frames from t=0 to t=duration
    inclusive, with smoothstep easing between keyframes and FK positions
    attached to every frame.
    """
    if not keyframes:
        raise ValueError("keyframes must be non-empty")
    if fps <= 0:
        raise ValueError("fps must be positive")
    if duration <= 0:
        raise ValueError("duration must be positive")

    ordered = sorted(keyframes, key=lambda kf: kf["t"])
    steps = int(round(duration * fps))
    frames: list[dict[str, Any]] = []
    for i in range(steps + 1):
        t = duration if i == steps else i / fps
        angles = _angles_at(ordered, t)
        frames.append(
            {"t": t, "angles": angles, "positions": forward_kinematics(angles)}
        )
    return frames

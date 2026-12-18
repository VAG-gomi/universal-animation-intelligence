"""Synthetic trajectory-prediction experiment.

Compares two trivial predictors on synthetic 2D trajectories:
  * persistence:          x_t = x_{t-1}
  * linear extrapolation: x_t = 2*x_{t-1} - x_{t-2}

This is a deterministic sanity experiment on generated data only. It is
not evidence about real motion, animation quality, or intelligence.
"""

from __future__ import annotations

import math
import random
from typing import Any


def _mse(predictions: list[tuple[float, float]], actuals: list[tuple[float, float]]) -> float:
    if not actuals:
        return 0.0
    total = sum(
        (px - ax) ** 2 + (py - ay) ** 2
        for (px, py), (ax, ay) in zip(predictions, actuals)
    )
    return total / len(actuals)


def _score(trajectory: list[tuple[float, float]]) -> dict[str, float]:
    """One-step-ahead MSE for both predictors over t >= 2."""
    persistence_pred, linear_pred, actuals = [], [], []
    for t in range(2, len(trajectory)):
        persistence_pred.append(trajectory[t - 1])
        linear_pred.append(
            (
                2.0 * trajectory[t - 1][0] - trajectory[t - 2][0],
                2.0 * trajectory[t - 1][1] - trajectory[t - 2][1],
            )
        )
        actuals.append(trajectory[t])
    return {
        "persistence_mse": _mse(persistence_pred, actuals),
        "linear_extrapolation_mse": _mse(linear_pred, actuals),
    }


def run_experiment(seed: int = 0, n_steps: int = 64) -> dict[str, Any]:
    """Run the deterministic experiment; same seed, same result."""
    if n_steps < 3:
        raise ValueError("n_steps must be at least 3")
    rng = random.Random(seed)

    # Linear scenario: constant velocity, guaranteed non-trivial speed.
    x0, y0 = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
    angle = rng.uniform(0.0, 2.0 * math.pi)
    speed = rng.uniform(0.05, 0.15)
    vx, vy = speed * math.cos(angle), speed * math.sin(angle)
    linear = [(x0 + vx * t, y0 + vy * t) for t in range(n_steps)]
    linear_scores = _score(linear)

    # Curved scenario (reported for honesty; no winner is claimed as a
    # general result from one synthetic curve).
    phase = rng.uniform(0.0, 2.0 * math.pi)
    curved = [
        (0.02 * t, 0.5 * math.sin(0.15 * t + phase)) for t in range(n_steps)
    ]
    curved_scores = _score(curved)

    persistence_mse = linear_scores["persistence_mse"]
    linear_mse = linear_scores["linear_extrapolation_mse"]
    return {
        "seed": seed,
        "n_steps": n_steps,
        "scenario": "linear",
        "persistence_mse": persistence_mse,
        "linear_extrapolation_mse": linear_mse,
        "winner": (
            "linear_extrapolation" if linear_mse < persistence_mse else "persistence"
        ),
        "scenarios": {
            "linear": linear_scores,
            "curved_sine": curved_scores,
        },
        "note": (
            "Synthetic trajectories only; deterministic baseline comparison, "
            "not evidence about real motion or intelligence."
        ),
    }

"""Prove the freeze wound and that the new loss + gate catch it."""
import numpy as np
from direction_loss import direction_magnitude_loss, mse
from manifest_gate import validate_manifest

rng = np.random.default_rng(46)

# 1. Identical motion -> zero loss.
t = rng.normal(size=(64, 8))
loss, _ = direction_magnitude_loss(t, t)
assert loss < 1e-12, loss

# 2. THE WOUND: uncertain direction (left or right equally likely).
# MSE prefers freeze (0) over committing to either side.
left = np.tile(np.array([-1.0, 0.0]), (50, 1))
right = np.tile(np.array([1.0, 0.0]), (50, 1))
targets = np.vstack([left, right])
freeze = np.zeros_like(targets)
commit = np.tile(np.array([1.0, 0.0]), (100, 1))  # always right
assert mse(freeze, targets) < mse(commit, targets), "MSE must prefer freeze here"
# Direction+magnitude loss must NOT give freeze a free pass:
freeze_loss, fp = direction_magnitude_loss(freeze, targets)
commit_loss, _ = direction_magnitude_loss(commit, targets)
assert fp["direction"] > 0.99, fp          # freeze: no direction at all
assert freeze_loss > commit_loss, (freeze_loss, commit_loss)

# 3. Opposite direction is worse than freeze-direction; right direction
# with half magnitude beats both.
opp, _ = direction_magnitude_loss(-t, t)
half, _ = direction_magnitude_loss(0.5 * t, t)
frz, _ = direction_magnitude_loss(np.zeros_like(t), t)
assert half < frz < opp, (half, frz, opp)

# 4. Intentionally still target: predicting motion is penalised,
# predicting still is free.
still_t = np.zeros((10, 4))
assert direction_magnitude_loss(still_t, still_t)[0] == 0.0
assert direction_magnitude_loss(np.ones((10, 4)), still_t)[0] > 0

# 5. Shape mismatch is a clear error, not silent broadcasting.
try:
    direction_magnitude_loss(np.zeros((3, 2)), np.zeros((3, 4)))
    raise AssertionError("should have raised")
except ValueError:
    pass

# 6. Manifest gate: clean commercial + own capture passes.
good = [
    {"clip_id": "cap_wave_01", "source": "own_capture", "licence": "creator-owned",
     "split": "train", "intention": "wave", "sha256": "a" * 64, "consent": True},
    {"clip_id": "cap_bow_01", "source": "own_capture", "licence": "creator-owned",
     "split": "held_out", "intention": "bow", "sha256": "b" * 64, "consent": True},
]
ok, problems = validate_manifest(good)
assert ok, problems

# 7. Gate rejects: research-only source, missing consent, train/held overlap.
bad = [
    {"clip_id": "x", "source": "research_only", "licence": "non-commercial",
     "split": "train", "intention": "wave", "sha256": "c" * 64},
    {"clip_id": "y", "source": "own_capture", "licence": "creator-owned",
     "split": "held_out", "intention": "bow", "sha256": "c" * 64},
]
ok, problems = validate_manifest(bad)
assert not ok and len(problems) >= 3, problems

print("ALL RACE46 KIT TESTS PASS")
print(f"freeze wound: MSE freeze={mse(freeze, targets):.3f} < commit={mse(commit, targets):.3f}"
      f" | new loss freeze={freeze_loss:.3f} > commit={commit_loss:.3f}")

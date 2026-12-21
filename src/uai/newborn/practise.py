"""Step 3 watch + practise: repeated section practice.

Owner law: replication once = memory; sections practise
material many times, then action. Arms isolate repetition,
curriculum order, dream (own-error rollout augmentation),
review/repair (worst-section upweight). Linear map only;
claim ceiling is training-mechanism evidence, not acting.
"""
import numpy as np
from .contracts import ensures, requires

K, T = 12, 15


def label_of(path):
    """Computed action descriptor: 8-way direction of mean end
    displacement + magnitude px. No semantic name claimed."""
    end = path[-1].mean(0)
    mag = float(np.linalg.norm(end))
    ang = np.arctan2(end[1], end[0])
    sector = int(np.floor((ang + np.pi) / (np.pi / 4))) % 8
    return sector, mag, end


def features(start_disp, sector, mag):
    """start rig displacement (K,2) + label -> feature vector."""
    requires(start_disp.shape == (K, 2), "start (K,2)")
    one = np.zeros(8); one[sector] = 1.0
    th = -np.pi + (sector + 0.5) * np.pi / 4
    return np.concatenate([start_disp.ravel() / 12.0, one,
                           [mag / 12.0, np.cos(th), np.sin(th),
                            1.0]])


class SectionModel:
    """Linear features -> section path (T,K,2), GD + ridge."""

    def __init__(self, n_feat, seed=0):
        rng = np.random.default_rng(seed)
        self.W = rng.normal(0, 0.01, (n_feat, T * K * 2))

    def predict(self, X):
        return (X @ self.W).reshape(-1, T, K, 2)

    def epoch(self, X, Y, lr=0.05, ridge=1e-3, weights=None,
              order=None):
        n = len(X)
        w = np.ones(n) if weights is None else weights
        idx = np.arange(n) if order is None else order
        # full-batch GD in given order blocks of 32 (order matters
        # for curriculum; deterministic)
        for s in range(0, n, 32):
            b = idx[s:s + 32]
            pred = X[b] @ self.W
            err = pred - Y[b].reshape(len(b), -1)
            grad = (X[b].T @ (err * w[b][:, None])) / len(b) \
                + ridge * self.W
            self.W -= lr * grad
        ensures(np.isfinite(self.W).all(), "weights finite")

    def path_mae(self, X, Y):
        return float(np.abs(self.predict(X) - Y).mean())


def train_arm(X, Y, mags, arm, seed=0, epochs=60):
    """Returns trained model. Arms per protocol."""
    requires(arm in ("single", "repeated", "curriculum", "full",
                     "shuffled_label"), f"unknown arm {arm}")
    rng = np.random.default_rng(seed)
    m = SectionModel(X.shape[1], seed=seed)
    n = len(X)
    if arm == "single":
        m.epoch(X, Y, order=rng.permutation(n))
        return m
    if arm == "repeated":
        for _ in range(epochs):
            m.epoch(X, Y, order=rng.permutation(n))
        return m
    # curriculum: easy->hard phases then mixed
    easy = np.argsort(mags)
    for e in range(epochs):
        if e < epochs // 3:
            order = easy[:max(32, n // 2)]
            order = np.concatenate([order, rng.permutation(n)])
        elif e < 2 * epochs // 3:
            order = np.concatenate([easy, rng.permutation(n)[:n // 2]])
        else:
            order = rng.permutation(n)
        m.epoch(X, Y, order=order)
    if arm == "curriculum":
        return m
    # full / shuffled_label: dream + review/repair
    # DREAM: rollout own errors — perturb inputs by own
    # prediction error direction, target unchanged (correction
    # practice in sandbox, own output never becomes truth).
    for _ in range(10):
        pred = m.predict(X)
        err_start = (pred[:, -1] - Y[:, -1])  # (n,K,2) own error
        Xd = X.copy()
        Xd[:, :K * 2] += (0.5 * err_start).reshape(n, -1) / 12.0
        m.epoch(Xd, Y, order=rng.permutation(n))
        m.epoch(X, Y, order=rng.permutation(n))
    # REVIEW/REPAIR: localise worst sections, upweight, retrain
    per = np.abs(m.predict(X) - Y).mean(axis=(1, 2, 3))
    worst = per >= np.quantile(per, 0.75)
    w = np.where(worst, 3.0, 1.0)
    for _ in range(15):
        m.epoch(X, Y, weights=w, order=rng.permutation(n))
    return m


def interfere(model, X, Y, seed=0, epochs=20):
    """Interference phase: practise opposite material, then
    retention is measured on original sections."""
    rng = np.random.default_rng(seed)
    for _ in range(epochs):
        model.epoch(X, Y, order=rng.permutation(len(X)))
    return model

"""Race27: double neural networking (owner order).

One network learns from rebuild data, then helps the main network.

- MAIN network: race26 full-detail phase model (linear autoencoder
  / PCA subspace, K by var-frac criterion) generating the learned
  replica from seed panel only. Declared honestly: main is a linear
  autoencoder, not a deep NN.
- HELPER network: small MLP (numpy, own training loop, no external
  intelligence) trained ONLY on rebuild/replica error data:
  for training panels, main reconstruction vs actual panel, the
  residual error per 8x8 block is the teaching signal.
  Input per block: main-replica block mean RGB, block std,
  laplacian energy, temporal-diff magnitude, block x/y, phase
  sin/cos. Output per block: residual DC correction dRGB +
  detail-gain log (restores high-frequency contrast the main
  subspace truncated).
  Helper training panels EXCLUDE the test horizon (idle 3..62):
  other 4 loops all phases + idle 63..119. Test = idle seed
  panel 2, horizon 60, same as race25/26.
- Ablation: main alone vs main+helper vs main+helper-trained-on-
  shuffled-errors (control: if shuffled helper also helps, the
  gain is not from error learning) vs copy-seed.

Bounds: main seen-loop memorized subspace (race26 bound stands);
helper learns systematic main-model error structure, it cannot
create novel acting or fix cross-loop transfer (LOCO FAIL stands).
Helper correction is per-block DC+gain only: it cannot invent
detail the main replica does not contain, only re-weight it.
"""
import numpy as np

HIDDEN = 128
EPOCHS = 10
# v1 helper (hidden64, phase sin/cos only) honest negative at K320:
# main 3.1055 -> main+helper 3.1086 MAE. Diagnosis: main rebuild
# error is phase/position-specific missing detail, not block-local
# bias; v2 adds phase harmonics + position interactions so helper
# can learn where/when main systematically errs.
LR = 2e-3
BATCH = 8192


def block_features(main_panels, phases):
    """main_panels (n,480,480,3) float; phases (n,) panel index.
    Returns X (n,60,60,F), block_mean (n,60,60,3), detail panels."""
    n = len(main_panels)
    b = main_panels.reshape(n, 60, 8, 60, 8, 3)
    mean = b.mean(axis=(2, 4))                       # (n,60,60,3)
    std = b.std(axis=(2, 4)).mean(axis=3)            # (n,60,60)
    gray = main_panels.mean(axis=3)
    lap = np.zeros_like(gray)
    lap[:, 1:-1, 1:-1] = np.abs(-4 * gray[:, 1:-1, 1:-1]
        + gray[:, :-2, 1:-1] + gray[:, 2:, 1:-1]
        + gray[:, 1:-1, :-2] + gray[:, 1:-1, 2:])
    lap_b = lap.reshape(n, 60, 8, 60, 8).mean(axis=(2, 4))
    td = np.zeros((n, 60, 60), np.float32)
    if n > 1:
        d = np.abs(np.diff(main_panels, axis=0)).mean(axis=3)
        td[1:] = d.reshape(n - 1, 60, 8, 60, 8).mean(axis=(2, 4))
        td[0] = td[1]
    yy, xx = np.mgrid[0:60, 0:60]
    ph = np.asarray(phases, np.float32) / 120.0 * 2 * np.pi
    feats = [mean / 255.0,
             (std / 64.0)[..., None], (lap_b / 64.0)[..., None],
             (td / 32.0)[..., None],
             np.broadcast_to((xx / 59.0)[None, :, :, None], (n, 60, 60, 1)),
             np.broadcast_to((yy / 59.0)[None, :, :, None], (n, 60, 60, 1)),
             np.broadcast_to(np.sin(ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.cos(ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.sin(2 * ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.cos(2 * ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.sin(3 * ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.cos(3 * ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.sin(4 * ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to(np.cos(4 * ph)[:, None, None, None], (n, 60, 60, 1)),
             np.broadcast_to((xx * yy / 3481.0)[None, :, :, None], (n, 60, 60, 1)),
             np.broadcast_to(((xx / 59.0) ** 2)[None, :, :, None], (n, 60, 60, 1)),
             np.broadcast_to(((yy / 59.0) ** 2)[None, :, :, None], (n, 60, 60, 1))]
    X = np.concatenate(feats, axis=3).astype(np.float32)
    return X, mean.astype(np.float32)


def block_targets(main_panels, actual_panels):
    """Residual teaching signal per block: dRGB (actual-mean minus
    main-mean) and optimal detail gain log-ratio."""
    n = len(main_panels)
    mb = main_panels.reshape(n, 60, 8, 60, 8, 3)
    ab = actual_panels.reshape(n, 60, 8, 60, 8, 3)
    m_mean = mb.mean(axis=(2, 4)); a_mean = ab.mean(axis=(2, 4))
    d_rgb = (a_mean - m_mean) / 32.0                 # scaled target
    m_det = (mb - m_mean[:, :, None, :, None, :]).reshape(n, 60, 60, -1)
    a_det = (ab - a_mean[:, :, None, :, None, :]).reshape(n, 60, 60, -1)
    num = (m_det * a_det).sum(axis=3)
    den = (m_det * m_det).sum(axis=3) + 1e-3
    gain = np.clip(num / den, 0.5, 2.0)
    # only where main has detail to re-weight; else gain target 1
    energy = den / m_det.shape[3]
    gain = np.where(energy > 4.0, gain, 1.0)
    Y = np.concatenate([d_rgb, np.log(gain)[..., None]], axis=3)
    return Y.astype(np.float32)


class HelperMLP:
    """One-hidden-layer MLP, tanh, Adam, own numpy training."""
    def __init__(self, d_in, hidden=HIDDEN, d_out=4, seed=27):
        rng = np.random.default_rng(seed)
        self.W1 = (rng.normal(0, 1, (d_in, hidden))
                   / np.sqrt(d_in)).astype(np.float32)
        self.b1 = np.zeros(hidden, np.float32)
        self.W2 = (rng.normal(0, 1, (hidden, d_out))
                   / np.sqrt(hidden) * 0.1).astype(np.float32)
        self.b2 = np.zeros(d_out, np.float32)
        self.params_count = int(self.W1.size + self.b1.size
                                + self.W2.size + self.b2.size)

    def forward(self, X):
        h = np.tanh(X @ self.W1 + self.b1)
        return h @ self.W2 + self.b2, h

    def predict(self, X):
        return self.forward(X)[0]

    def fit(self, X, Y, epochs=EPOCHS, lr=LR, batch=BATCH, seed=27):
        rng = np.random.default_rng(seed)
        params = [self.W1, self.b1, self.W2, self.b2]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        step = 0; hist = []
        for ep in range(epochs):
            idx = rng.permutation(len(X))
            tot = 0.0
            for s in range(0, len(X), batch):
                b = idx[s:s + batch]
                xb, yb = X[b], Y[b]
                out, h = self.forward(xb)
                err = out - yb
                tot += float((err ** 2).mean()) * len(b)
                g = (2.0 / (len(b) * Y.shape[1])) * err
                gW2 = h.T @ g; gb2 = g.sum(0)
                gh = (g @ self.W2.T) * (1 - h ** 2)
                gW1 = xb.T @ gh; gb1 = gh.sum(0)
                step += 1
                for i, grad in enumerate((gW1, gb1, gW2, gb2)):
                    m[i] = 0.9 * m[i] + 0.1 * grad
                    v[i] = 0.999 * v[i] + 0.001 * grad ** 2
                    mh = m[i] / (1 - 0.9 ** step)
                    vh = v[i] / (1 - 0.999 ** step)
                    params[i] -= lr * mh / (np.sqrt(vh) + 1e-8)
            hist.append(round(tot / len(X), 5))
        return hist


def apply_helper(main_panels, phases, helper):
    """Main replica + helper correction -> assisted panels."""
    n = len(main_panels)
    X, mean = block_features(main_panels, phases)
    pred = helper.predict(X.reshape(-1, X.shape[3])).reshape(n, 60, 60, 4)
    d_rgb = np.clip(pred[..., :3], -2, 2) * 32.0
    gain = np.exp(np.clip(pred[..., 3], -0.7, 0.7))
    b = main_panels.reshape(n, 60, 8, 60, 8, 3)
    detail = b - mean[:, :, None, :, None, :]
    corrected = (mean + d_rgb)[:, :, None, :, None, :] + \
        gain[:, :, None, :, None, None] * detail
    return corrected.reshape(n, 480, 480, 3)

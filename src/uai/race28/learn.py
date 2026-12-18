"""Race28: fix the helper (owner: we can fix the problem).

Race27 helper FAIL diagnosis: per-block DC+detail-gain cannot learn
phase-specific missing detail. Diagnostic probes before this design
(declared, coeff space only, no NN result yet):
- Residual (actual - main recon) is orthogonal to the main subspace;
  local linear features of the main replica (laplacian, centre-blur)
  correlate ~0.002 with residual -> sharpening/gain cannot fix it.
- Residual PC-channel coefficients are anti-correlated lag-1
  (alpha -0.26 K320 / -0.45 K480, per-channel mean -0.38/-0.50):
  missing detail sign-flips panel to panel (race25 sign-flip signal).
- Main generation error = resid_future - resid_seed exactly
  (seed-anchored construction carries seed residual into every
  panel). So a helper that predicts resid_future and subtracts the
  known resid_seed can help; predicting 0 == unanchored recon,
  included as its own arm so gain decomposition is honest.

Helper NN v2, phase-specific residual channels:
- Channels = residual PC channels j=K..599 (280 @K320, 120 @K480).
- Shared per-channel MLP: input [resid coeff now (normalised),
  phase Fourier harmonics 1..8 of source phase, channel features
  (index fraction, log eigenvalue)] -> next-panel resid coeff.
  Linear skip a*r (a learned) + MLP correction.
- Training: rebuild-error transitions from all 5 actual loops,
  excluding any transition touching idle test horizon 3..62
  (source or target). No external intelligence, no own-output
  training (targets are main-rebuild errors on actual panels).
- Generation: rollout helper 60 steps from seed resid coeff
  (seed panel 2, phase advancing); correction coeff delta =
  pred_resid_future - resid_seed, converted to panel weights over
  the 600 deviation panels and streamed from race26 cache.
- Controls: main alone (seed-anchored, race26/27), main+helper,
  main+shuffled-helper (targets shuffled across samples, same
  architecture/training), unanchored recon (pred resid = 0),
  copy-seed.

Bars fixed before NN training:
 B1 main MAE matches race27 (K320 3.1055, K480 0.4477) within .01
 B2 helper MAE < main, both K
 B3 helper MAE < shuffled-helper, both K
 B4 helper MAE < unanchored recon MAE, both K (learned prediction
    must beat predicting zero residual, not only unanchoring)
 B5 helper spacing_corr >= 0.99, both K
 B6 helper boundary16 <= actual + 0.02, both K
 B7 videos exist, 60 frames
Helper established only if B2+B3+B4 at both K. Any fail kept.

Amendment v2 (declared after v1 result, before v2 result): v1
no-gate rollout MAE K320 helper 1.8329 / shuffled 1.8222 / recon
1.8204; K480 0.4035 / 0.4044 / 0.4024 (main 3.1054 / 0.4463).
B2 passed both K, B3 K480 only, B4 failed both: learned rollout
beyond ~2 panels is noise and harms. Fix: per-horizon shrinkage
gate g_h in [0,1] multiplying predicted resid, learned from
validation rollouts on the other 4 loops (starts every 10 phases,
horizon 60, actual resid targets; idle excluded entirely so no
test-horizon touch), same procedure for shuffled helper. Bars
unchanged. v1 results preserved results_v1_nogate.json.

Bounds: seen-loop memorised main subspace stands; helper predicts
rebuild-error dynamics, not novel acting; LOCO FAIL stands.
"""
import numpy as np

HARMONICS = 8
HIDDEN = 64
EPOCHS = 30
LR = 3e-3
BATCH = 8192


def resid_coeffs(evals, U, K):
    """(600, R) residual PC coefficients per panel."""
    return (U[:, K:] * np.sqrt(np.maximum(evals[K:], 0))[None, :]).astype(np.float32)


def transitions():
    """(src_idx, dst_idx, src_phase) excluding idle 3..62 touch."""
    src, dst, ph = [], [], []
    for li in range(5):
        for t in range(119):
            if li == 0 and (3 <= t <= 62 or 3 <= t + 1 <= 62):
                continue
            src.append(li * 120 + t); dst.append(li * 120 + t + 1); ph.append(t)
    return np.array(src), np.array(dst), np.array(ph)


def channel_features(evals, K):
    R = len(evals) - K
    idx = np.arange(R, dtype=np.float32) / max(R - 1, 1)
    lev = np.log10(np.maximum(evals[K:], 1.0)).astype(np.float32)
    lev = (lev - lev.mean()) / (lev.std() + 1e-6)
    return np.stack([idx, lev], axis=1)  # (R,2)


def phase_features(phases):
    a = 2 * np.pi * np.asarray(phases, np.float32) / 120.0
    cols = []
    for h in range(1, HARMONICS + 1):
        cols += [np.sin(h * a), np.cos(h * a)]
    return np.stack(cols, axis=1).astype(np.float32)  # (n,16)


def make_samples(Rc, evals, K):
    """Per (transition, channel) samples. Rc (600,R) resid coeffs.
    Returns X (S,19), Y (S,), scale (R,)."""
    src, dst, ph = transitions()
    scale = np.sqrt(np.maximum(evals[K:], 1.0) / 600.0).astype(np.float32)
    r_now = (Rc[src] / scale[None, :])          # (T,R)
    r_next = (Rc[dst] / scale[None, :])
    T, R = r_now.shape
    pf = phase_features(ph)                      # (T,16)
    cf = channel_features(evals, K)              # (R,2)
    X = np.empty((T, R, 19), np.float32)
    X[..., 0] = r_now
    X[..., 1:17] = pf[:, None, :]
    X[..., 17:19] = cf[None, :, :]
    return X.reshape(T * R, 19), r_next.reshape(T * R), scale


class ResidualHelperNN:
    """pred = a*r + MLP(features); shared across residual channels."""
    def __init__(self, d_in=19, hidden=HIDDEN, seed=28):
        rng = np.random.default_rng(seed)
        self.W1 = (rng.normal(0, 1, (d_in, hidden)) / np.sqrt(d_in)).astype(np.float32)
        self.b1 = np.zeros(hidden, np.float32)
        self.W2 = (rng.normal(0, 1, (hidden, 1)) / np.sqrt(hidden) * 0.1).astype(np.float32)
        self.b2 = np.zeros(1, np.float32)
        self.a = np.zeros(1, np.float32)  # learned AR skip
        self.params_count = int(self.W1.size + self.b1.size + self.W2.size
                                + self.b2.size + self.a.size)

    def forward(self, X):
        h = np.tanh(X @ self.W1 + self.b1)
        return self.a[0] * X[:, 0] + (h @ self.W2 + self.b2)[:, 0], h

    def predict(self, X):
        return self.forward(X)[0]

    def fit(self, X, Y, epochs=EPOCHS, lr=LR, batch=BATCH, seed=28):
        rng = np.random.default_rng(seed)
        params = [self.W1, self.b1, self.W2, self.b2, self.a]
        m = [np.zeros_like(p) for p in params]
        v = [np.zeros_like(p) for p in params]
        step = 0; hist = []
        for ep in range(epochs):
            idx = rng.permutation(len(X)); tot = 0.0
            for s in range(0, len(X), batch):
                b = idx[s:s + batch]; xb, yb = X[b], Y[b]
                out, h = self.forward(xb); err = out - yb
                tot += float((err ** 2).mean()) * len(b)
                g = (2.0 / len(b)) * err                    # (batch,)
                gW2 = h.T @ g[:, None]; gb2 = np.array([g.sum()])
                gh = (g[:, None] @ self.W2.T) * (1 - h ** 2)
                gW1 = xb.T @ gh; gb1 = gh.sum(0)
                ga = np.array([(g * xb[:, 0]).sum()])
                step += 1
                for i, grad in enumerate((gW1, gb1, gW2, gb2, ga)):
                    m[i] = 0.9 * m[i] + 0.1 * grad
                    v[i] = 0.999 * v[i] + 0.001 * grad ** 2
                    mh = m[i] / (1 - 0.9 ** step)
                    vh = v[i] / (1 - 0.999 ** step)
                    params[i] -= lr * mh / (np.sqrt(vh) + 1e-8)
            hist.append(round(tot / len(X), 5))
        return hist


def rollout(helper, Rc, evals, K, seed_idx=2, seed_phase=2, horizon=60):
    """Predict resid coeffs for future phases. Returns (horizon,R)."""
    scale = np.sqrt(np.maximum(evals[K:], 1.0) / 600.0).astype(np.float32)
    cf = channel_features(evals, K)
    R = Rc.shape[1]
    r = (Rc[seed_idx] / scale).copy()
    preds = []
    for h in range(horizon):
        pf = phase_features([seed_phase + h])[0]
        X = np.empty((R, 19), np.float32)
        X[:, 0] = r; X[:, 1:17] = pf[None, :]; X[:, 17:19] = cf
        r = np.clip(helper.predict(X), -4, 4)
        preds.append(r * scale)
    return np.stack(preds).astype(np.float32)


def learn_horizon_gate(helper, Rc, evals, K, horizon=60):
    """Per-horizon shrinkage g_h from validation rollouts on loops
    1..4 (idle excluded), starts every 10 phases. g_h minimises
    coeff MSE of g*pred vs actual resid, clipped [0,1]."""
    num = np.zeros(horizon); den = np.zeros(horizon)
    for li in range(1, 5):
        for start in range(0, 60, 10):
            seed_idx = li * 120 + start
            pred = rollout(helper, Rc, evals, K, seed_idx=seed_idx,
                           seed_phase=start, horizon=horizon)
            actual = Rc[seed_idx + 1:seed_idx + 1 + horizon]
            num += (pred * actual).sum(axis=1)
            den += (pred * pred).sum(axis=1)
    return np.clip(num / np.maximum(den, 1e-9), 0, 1).astype(np.float32)


def coeff_delta_to_panel_weights(delta, evals, U, K):
    """delta (horizon,R) resid coeff correction -> weights (horizon,600)
    over deviation panels: panel = sum_i w_i dev_i,
    w_i = sum_j delta_j U[i,K+j]/sqrt(evals[K+j])."""
    inv = 1.0 / np.sqrt(np.maximum(evals[K:], 1.0))
    return (delta * inv[None, :]) @ U[:, K:].T.astype(np.float32)

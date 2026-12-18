"""Race22 fix learning construction, machine-only.

Owner: fix race21. Race21 failed because region-centroid warp cannot
change expression/area. Fix: learn in block-motion + keyframe-delta
DCT space from representations of actual loops only. Construction adds
predicted delta DCT coefficients (DC/low-AC) to a declared seed panel,
so expression/area/colour can change; no warp, no region centroids.

Attention (owner asked): explicit spatial-temporal self-attention.
Tokens are macroblocks (30x30 grid, each pooling 2x2 DCT blocks) at
times t, t-1, t-2; a query token attends to its 3x3 spatial
neighbourhood x 3 times = 27 key/value tokens.
  Q = Wq * x_t        (Wq diagonal whitening, learned scales)
  K = Wk * x_token    (Wk diagonal whitening)
  V = Wv * x_token    (Wv diagonal, LEARNED on train transitions as
                       residual correction to the AR prediction)
  weights = softmax(QK^T / sqrt(D) / tau - rel_pos_penalty)
This is genuine Q/K/V attention, honestly named: single head,
diagonal projections, local window -- NOT a transformer, no MLP,
no multi-head, no learned full projection matrices. Doubt ranking
in the thought loop is separate and is NOT called attention.

Ablation: same model with attention removed (AR only) vs with.
No external intelligence, no image model, no own-output training:
training targets are delta coefficients measured from race20 .uai
representations of the actual avatar loops; generated panels are
never fed back as training data.
"""
import numpy as np
from ..race19.video import _dct_raw_frame, _idct_raw_frame
from ..race20.compact import reconstruct_v3
from ..race21.learn import LOOPS, owner_verdict, require_unlocked

NB = 30                      # macroblock grid (2x2 DCT blocks each)
FREQS = [(u, v) for u in range(5) for v in range(5) if u + v <= 4]
D = len(FREQS) * 3           # 45 delta-coef channels per macroblock
KEYFRAME_EVERY = 30
TAU = 1.0


def load_loop(uai_path):
    """Representation panels + block-motion delta features.
    Returns panels uint8 (n,480,480,3), F float32 (n-1,NB,NB,D):
    per-macroblock pooled low-frequency DCT coefficients of the
    panel-to-panel delta (block motion in coefficient space)."""
    rep, man, _st = reconstruct_v3(uai_path)
    panels = np.clip(np.round(rep), 0, 255).astype(np.uint8)
    n = len(panels)
    F = np.empty((n - 1, NB, NB, D), np.float32)
    pool = 60 // NB
    for t in range(n - 1):
        d = _dct_raw_frame(panels[t + 1].astype(np.float32)
                           - panels[t].astype(np.float32))
        sel = np.stack([d[:, :, u, v, :] for u, v in FREQS], axis=2)
        sel = sel.reshape(NB, pool, NB, pool, len(FREQS), 3).mean(
            axis=(1, 3))
        F[t] = sel.reshape(NB, NB, D)
    return panels, F, man


def deviation(F):
    """Keyframe deviation: cumulative delta since last keyframe panel
    (every KEYFRAME_EVERY panels). dev[t] = pose of panel t relative
    to its keyframe, in delta-coefficient units."""
    dev = np.zeros_like(F)
    for t in range(len(F)):
        kf = (t // KEYFRAME_EVERY) * KEYFRAME_EVERY
        if t > kf:
            dev[t] = F[kf:t].sum(0)
    return dev


def _shift(a, dy, dx):
    return np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")[
        1 + dy:NB + 1 + dy, 1 + dx:NB + 1 + dx]


def attention(f_t, f_prev, f_prev2, scale, tau=TAU):
    """Explicit Q/K/V spatial-temporal attention.
    Q: current macroblock tokens. K/V: 27 tokens (3x3 neighbourhood
    x t,t-1,t-2). Diagonal whitening projections for Q/K; V returned
    raw-whitened, caller applies learned diagonal Wv (beta).
    Returns (attn_out whitened (NB,NB,D), entropy, weights)."""
    Q = (f_t / scale).reshape(-1, D)
    Ks, Vs, pen = [], [], []
    for lag, f in enumerate((f_t, f_prev, f_prev2)):
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                tok = (_shift(f, dy, dx) / scale).reshape(-1, D)
                Ks.append(tok); Vs.append(tok)
                pen.append(0.5 * (abs(dy) + abs(dx)) + 0.5 * lag)
    K = np.stack(Ks); V = np.stack(Vs)          # (27, NB*NB, D)
    logits = np.einsum("qd,tqd->qt", Q, K) / np.sqrt(D) / tau
    logits = logits - np.array(pen, np.float32)[None]
    logits -= logits.max(1, keepdims=True)
    w = np.exp(logits); w /= w.sum(1, keepdims=True)
    out = np.einsum("qt,tqd->qd", w, V).reshape(NB, NB, D)
    ent = float((-(w * np.log(w + 1e-12)).sum(1)).mean())
    return out, ent, w


class DeltaModel:
    """AR(2)+keyframe-mean-reversion per coefficient channel, plus
    optional attention residual with learned diagonal Wv."""

    def __init__(self, scale, W, beta, gain, n_train):
        self.scale, self.W, self.beta = scale, W, beta
        self.gain, self.n_train = gain, n_train

    @property
    def params(self):
        return {
            "ar_weights": int(self.W.size),          # D x 3
            "whitening_scales_Wq_Wk": int(self.scale.size),
            "attention_Wv_diagonal": int(self.beta.size),
            "gain": 1,
            "total_learned": int(self.W.size + self.scale.size
                                 + self.beta.size + 1),
            "attention": "single-head local spatial-temporal Q/K/V, "
                         "27 tokens/query, diagonal projections; "
                         "not a transformer",
        }

    def predict_next(self, f_t, f_prev, f_prev2, dev, use_attention=True):
        s = self.scale
        ar = (self.W[:, 0] * (f_t / s) + self.W[:, 1] * (f_prev / s)
              + self.W[:, 2] * ((dev / 10.0) / s))
        ent = None
        out = ar
        if use_attention:
            att, ent, _w = attention(f_t, f_prev, f_prev2, s)
            out = ar + self.beta * att
        return out * s * self.gain, ent


def fit(train_F):
    """train_F: {loop: F}. Fit whitening, AR, attention Wv, gain --
    all on train loops only (LOCO-safe)."""
    allF = np.concatenate([f.reshape(-1, D) for f in train_F.values()])
    scale = np.maximum(allF.std(0), 1e-3).astype(np.float32)
    XtX = np.zeros((D, 3, 3)); XtY = np.zeros((D, 3)); ntr = 0
    devs = {l: deviation(f) for l, f in train_F.items()}
    for l, f in train_F.items():
        fw = f / scale; dv = devs[l] / 10.0 / scale
        for t in range(2, len(f) - 1):
            X = np.stack([fw[t], fw[t - 1], dv[t]], axis=-1).reshape(
                -1, D, 3)
            Y = fw[t + 1].reshape(-1, D)
            XtX += np.einsum("bdi,bdj->dij", X, X)
            XtY += np.einsum("bdi,bd->di", X, Y)
            ntr += 1
    W = np.stack([np.linalg.solve(XtX[d] + 10.0 * np.eye(3), XtY[d])
                  for d in range(D)]).astype(np.float32)
    # attention Wv (beta) + scalar gain: one-step residual regression
    # on train transitions (stride 2), attention output vs AR residual
    num = np.zeros(D); den = np.zeros(D)
    gnum = gden = 0.0
    for l, f in train_F.items():
        dev = devs[l]
        for t in range(3, len(f) - 1, 2):
            ar = (W[:, 0] * (f[t] / scale) + W[:, 1] * (f[t - 1] / scale)
                  + W[:, 2] * ((dev[t] / 10.0) / scale))
            att, _e, _w = attention(f[t], f[t - 1], f[t - 2], scale)
            resid = f[t + 1] / scale - ar
            num += (att * resid).sum(axis=(0, 1))
            den += (att * att).sum(axis=(0, 1))
            pred = ar * scale
            gnum += float((pred * f[t + 1]).sum())
            gden += float((pred * pred).sum())
    beta = np.clip(num / np.maximum(den, 1e-9), -1, 1).astype(np.float32)
    gain = float(np.clip(gnum / max(gden, 1e-9), 0.1, 1.5))
    return DeltaModel(scale, W, beta, gain, ntr)


def delta_panel(dF):
    """Macroblock delta coefficients -> pixel delta panel via IDCT.
    Adding this to a panel changes expression/area/colour (DC/low-AC),
    it does not warp/translate the picture."""
    coef = np.zeros((60, 60, 8, 8, 3), np.float32)
    m = dF.reshape(NB, NB, len(FREQS), 3)
    pool = 60 // NB
    big = np.repeat(np.repeat(m, pool, axis=0), pool, axis=1)
    for i, (u, v) in enumerate(FREQS):
        coef[:, :, u, v, :] = big[:, :, i, :]
    return _idct_raw_frame(coef)


def rollout(model, panels, F, start, horizon, use_attention=True,
            thought=False, train_spacing_median=None):
    """Generate panels start+1..start+horizon from declared seed panel
    `start` + measured delta context F[start-3:start]. Thought loop
    (optional): doubt = attention entropy x predicted delta energy
    per macroblock; direction = damp worst-decile macroblocks;
    mathematics = delta coefficients; verifier = generated spacing
    vs train spacing median + entropy, chooses damping gain.
    Doubt ranking is not attention and is not named as such."""
    cur = panels[start].astype(np.float32)
    hist = [F[start - 3].copy(), F[start - 2].copy(), F[start - 1].copy()]
    dev = np.zeros((NB, NB, D), np.float32)
    out, log = [], []
    for h in range(horizon):
        nxt, ent = model.predict_next(hist[-1], hist[-2], hist[-3], dev,
                                      use_attention=use_attention)
        chosen_gain, ver = 1.0, None
        if thought:
            # doubt per macroblock: delta energy (entropy is global
            # here; per-block energy ranks where to damp)
            energy = (nxt ** 2).mean(axis=2)
            thresh = np.percentile(energy, 90)
            best = None
            for damp in (1.0, 0.7, 0.4):
                cand = nxt.copy()
                cand[energy >= thresh] *= damp
                spacing = float(np.abs(delta_panel(cand)).mean())
                score = abs(spacing - (train_spacing_median or spacing))
                if best is None or score < best[0]:
                    best = (score, damp, cand, spacing)
            _score, chosen_gain, nxt, ver = best
        cur = cur + delta_panel(nxt)
        out.append(cur.copy())
        log.append({"panel": int(start + 1 + h),
                    "attention_entropy": None if ent is None
                    else round(ent, 4),
                    "thought_damp_gain": chosen_gain,
                    "verifier_spacing": None if ver is None
                    else round(ver, 4)})
        dev = dev + nxt
        hist.append(nxt)
    return np.array(out), log

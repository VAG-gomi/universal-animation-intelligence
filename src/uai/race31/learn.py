"""Race31 step3: learned construction generalisation LOCO unseen.
Main = PC-score linear dynamics (seed-conditioned, no loop ID);
ablations attention / helper / JEPA. See RACE31_PROTOCOL.md."""
import numpy as np
from ..race22.learn import NB, D, attention

K = 48
RIDGE = 10.0
HORIZON = 60
SEED = 2  # seed context panels 0,1,2; generate 3..62


class PCModel:
    def __init__(self, train_P):
        """train_P {loop: (120,NB,NB,D)} pose coef."""
        self.loops = sorted(train_P)
        self.means = {n: train_P[n].mean(0) for n in self.loops}
        self.global_mean = np.mean([self.means[n] for n in self.loops], 0)
        Xs = {n: (train_P[n] - self.means[n][None]).reshape(120, -1)
              for n in self.loops}
        Xall = np.concatenate(list(Xs.values())).astype(np.float64)
        G = Xall @ Xall.T
        evals, evecs = np.linalg.eigh(G)
        idx = np.argsort(evals)[::-1]
        evals = np.maximum(evals[idx], 0); evecs = evecs[:, idx]
        self.var_frac = float(evals[:K].sum() / max(evals.sum(), 1e-9))
        S = np.sqrt(evals[:K])
        self.comps = ((evecs[:, :K].T @ Xall)
                      / np.maximum(S, 1e-9)[:, None]).astype(np.float32)
        self.scores = {n: (Xs[n] @ self.comps.T).astype(np.float32)
                       for n in self.loops}
        # full linear dynamics A: score_{t+1} = A score_t, pooled ridge
        Xo = np.vstack([self.scores[n][:-1] for n in self.loops]).astype(np.float64)
        Yo = np.vstack([self.scores[n][1:] for n in self.loops]).astype(np.float64)
        self.A = np.linalg.solve(Xo.T @ Xo + RIDGE * np.eye(K),
                                 Xo.T @ Yo).astype(np.float32)  # (K,K) x@A
        allsc = np.vstack(list(self.scores.values()))
        self.clip = np.percentile(np.abs(allsc), 99.5, axis=0).astype(np.float32)
        self.score_scale = (allsc.std(0) + 1e-9).astype(np.float32)

    def seed_score(self, seed_coef):
        return ((seed_coef - self.global_mean).reshape(-1)
                @ self.comps.T).astype(np.float32)

    def rollout_scores(self, s0, horizon=HORIZON):
        out, s = [], np.clip(s0, -self.clip, self.clip)
        for _ in range(horizon):
            s = np.clip(s @ self.A, -self.clip, self.clip)
            out.append(s.copy())
        return np.array(out)

    def delta_coef(self, scores, s_seed):
        """(h,K) scores -> delta coef (h,NB,NB,D) vs seed recon."""
        d = (scores - s_seed[None]) @ self.comps
        return d.reshape(len(scores), NB, NB, D).astype(np.float32)

    def recon_dev(self, scores):
        return (scores @ self.comps).reshape(len(scores), NB, NB, D)


def template_delta(model, seed_coef, horizon=HORIZON):
    """Race25 phase advance among TRAIN loops only (identification)."""
    chan = np.maximum(np.std(np.concatenate(
        [model.scores[n] for n in model.loops]), 0), 1e-9)
    s0 = model.seed_score(seed_coef)
    best = None
    for n in model.loops:
        d = np.sum(((model.scores[n] - s0) / chan) ** 2, axis=1)
        ph = int(np.argmin(d))
        if best is None or d[ph] < best[0]:
            best = (float(d[ph]), n, ph)
    _, loop, ph = best
    fut = model.scores[loop][(ph + 1 + np.arange(horizon)) % 120]
    return model.delta_coef(fut, model.scores[loop][ph]), loop, ph


def inner_residuals(train_P):
    """Inner-LOCO: for each train loop, main model on other train loops,
    residual coef trajectory panels 3..62 (actual dev - recon dev,
    dev vs that inner model's global mean) + main delta + seed resid."""
    out = {}
    for held in sorted(train_P):
        sub = {n: p for n, p in train_P.items() if n != held}
        m = PCModel(sub)
        P = train_P[held]
        s_seed = m.seed_score(P[SEED])
        scores = m.rollout_scores(s_seed)
        delta = m.delta_coef(scores, s_seed)
        actual_dev = P[SEED + 1:SEED + 1 + HORIZON] - m.global_mean[None]
        resid = actual_dev - m.recon_dev(scores)
        seed_resid = (P[SEED] - m.global_mean) - m.recon_dev(s_seed[None])[0]
        out[held] = {"delta": delta, "resid": resid.astype(np.float32),
                     "seed_resid": seed_resid.astype(np.float32),
                     "scores": scores, "s_seed": s_seed}
    return out


def fit_attention_beta(inner):
    """Diagonal Wv: residual delta_t ~ beta * attention(delta history).
    True delta_t = resid_t - resid_{t-1} (resid_0 = seed_resid)."""
    scale = None
    deltas = []
    for v in inner.values():
        r = np.concatenate([v["seed_resid"][None], v["resid"]], 0)
        deltas.append(np.diff(r, axis=0))  # (60,NB,NB,D) residual delta
    allf = np.concatenate([v["delta"].reshape(-1, D) for v in inner.values()])
    scale = np.maximum(allf.std(0), 1e-3).astype(np.float32)
    num = np.zeros(D); den = np.zeros(D)
    for v, rd in zip(inner.values(), deltas):
        d = v["delta"]
        for t in range(2, HORIZON):
            att, _, _ = attention(d[t], d[t - 1], d[t - 2], scale)
            att = att * scale
            num += (att * rd[t]).sum(axis=(0, 1))
            den += (att * att).sum(axis=(0, 1))
    beta = np.clip(num / np.maximum(den, 1e-9), -1, 1).astype(np.float32)
    return beta, scale


def attention_correction(delta, beta, scale):
    """Cumulative correction coef: sum of beta*attention(delta hist)."""
    corr = np.zeros_like(delta)
    acc = np.zeros((NB, NB, D), np.float32)
    for t in range(len(delta)):
        if t >= 2:
            att, _, _ = attention(delta[t], delta[t - 1], delta[t - 2], scale)
            acc = acc + beta * att * scale
        corr[t] = acc
    return corr


class Helper:
    """Residual-PC AR1 channels learned on inner-LOCO residuals."""
    KR = 64

    def __init__(self, inner):
        seqs = []
        for v in inner.values():
            r = np.concatenate([v["seed_resid"][None], v["resid"]], 0)
            seqs.append(r.reshape(len(r), -1))
        Xall = np.concatenate(seqs).astype(np.float64)
        G = Xall @ Xall.T
        evals, evecs = np.linalg.eigh(G)
        idx = np.argsort(evals)[::-1]
        evals = np.maximum(evals[idx], 0); evecs = evecs[:, idx]
        kr = min(self.KR, len(evals))
        self.comps = ((evecs[:, :kr].T @ Xall)
                      / np.maximum(np.sqrt(evals[:kr]), 1e-9)[:, None]
                      ).astype(np.float32)
        alphas = []
        for s in seqs:
            sc = s @ self.comps.T
            alphas.append(sc)
        num = np.zeros(kr); den = np.zeros(kr)
        for sc in alphas:
            num += (sc[1:] * sc[:-1]).sum(0)
            den += (sc[:-1] ** 2).sum(0)
        self.alpha = np.clip(num / np.maximum(den, 1e-9), -1, 1).astype(np.float32)

    def correction(self, seed_resid, shuffled=False, seed=31):
        """pred_resid_t - resid_seed, t=1..60, coef shape."""
        a = self.alpha.copy()
        if shuffled:
            np.random.default_rng(seed).shuffle(a)
        s0 = seed_resid.reshape(-1) @ self.comps.T
        ts = np.arange(1, HORIZON + 1)
        pred = (a[None] ** ts[:, None]) * s0[None]     # (60,KR)
        corr = pred @ self.comps - seed_resid.reshape(-1)[None]
        return corr.reshape(HORIZON, NB, NB, D).astype(np.float32)


def jepa_rollout_scores(model, s_seed, epochs=200, seed=7):
    """JEPA on train PC scores: masked enc, EMA target, VICReg,
    latent predictor h=1 rollout, ridge decoder latent->scores."""
    rng = np.random.default_rng(seed)
    tr = [model.scores[n] / model.score_scale for n in model.loops]
    Din, H, Z = K, 32, 8
    def init(a, b):
        lim = np.sqrt(6 / (a + b))
        return rng.uniform(-lim, lim, (a, b)).astype(np.float64), np.zeros(b)
    W1, b1 = init(Din, H); W2, b2 = init(H, Z)
    V1, c1 = init(Z, H); V2, c2 = init(H, Z)
    eW1, eb1, eW2, eb2 = [x.copy() for x in (W1, b1, W2, b2)]
    params = [W1, b1, W2, b2, V1, c1, V2, c2]
    m = [np.zeros_like(p) for p in params]
    v = [np.zeros_like(p) for p in params]
    origins = [(ci, t) for ci, x in enumerate(tr) for t in range(len(x) - 1)]
    step = 0
    for _ in range(epochs):
        rng.shuffle(origins)
        for s in range(0, len(origins), 64):
            batch = origins[s:s + 64]; step += 1
            X = np.array([tr[ci][t] for ci, t in batch], float)
            Y = np.array([tr[ci][t + 1] for ci, t in batch], float)
            mask = (rng.random(X.shape) > 0.30).astype(float)
            Xm = X * mask
            h1 = np.tanh(Xm @ W1 + b1); z = h1 @ W2 + b2
            h2 = np.tanh(z @ V1 + c1); zp = h2 @ V2 + c2
            zt = np.tanh(Y @ eW1 + eb1) @ eW2 + eb2
            dzp = 2 * (zp - zt) / zp.size
            gV2 = h2.T @ dzp; gc2 = dzp.sum(0)
            dh2 = (dzp @ V2.T) * (1 - h2 ** 2)
            gV1 = z.T @ dh2; gc1 = dh2.sum(0); dz = dh2 @ V1.T
            zc = z - z.mean(0); std = np.sqrt(zc.var(0) + 1e-4)
            dz = dz + np.where(std < 1, -zc / (len(z) * std), 0) / Z
            cov = (zc.T @ zc) / (len(z) - 1)
            off = cov - np.diag(np.diag(cov))
            dz = dz + 0.04 * (2 * zc @ off / (len(z) - 1)) / Z
            gW2 = h1.T @ dz; gb2 = dz.sum(0)
            dh1 = (dz @ W2.T) * (1 - h1 ** 2)
            gW1 = Xm.T @ dh1; gb1 = dh1.sum(0)
            grads = [gW1, gb1, gW2, gb2, gV1, gc1, gV2, gc2]
            for i in range(len(params)):
                m[i] = 0.9 * m[i] + 0.1 * grads[i]
                v[i] = 0.999 * v[i] + 0.001 * grads[i] ** 2
                params[i] -= 0.003 * (m[i] / (1 - 0.9 ** step)) / (
                    np.sqrt(v[i] / (1 - 0.999 ** step)) + 1e-8)
            W1, b1, W2, b2, V1, c1, V2, c2 = params
            for e, p in zip([eW1, eb1, eW2, eb2], [W1, b1, W2, b2]):
                e[:] = 0.996 * e + 0.004 * p
    enc = lambda X: np.tanh(X @ W1 + b1) @ W2 + b2
    enc_t = lambda X: np.tanh(X @ eW1 + eb1) @ eW2 + eb2
    Ztr = np.vstack([enc_t(x) for x in tr]); Xall = np.vstack(tr)
    Aa = np.hstack([Ztr, np.ones((len(Ztr), 1))])
    coef = np.linalg.solve(Aa.T @ Aa + np.eye(Z + 1), Aa.T @ Xall)
    z = enc((s_seed / model.score_scale)[None].astype(float))[0]
    out = []
    for _ in range(HORIZON):
        z = np.tanh(z @ V1 + c1) @ V2 + c2
        sc = np.hstack([z, [1.0]]) @ coef * model.score_scale
        out.append(np.clip(sc, -model.clip, model.clip).astype(np.float32))
    rank_z = enc(np.vstack(tr)); zc = rank_z - rank_z.mean(0)
    sv = np.linalg.svd(zc, compute_uv=False); p = sv ** 2; p = p / p.sum()
    info = {"params_trainable": int(sum(p.size for p in params)),
            "latent_dim": Z,
            "effective_rank": round(float(np.exp(-np.sum(p * np.log(p + 1e-12)))), 3)}
    return np.array(out), info

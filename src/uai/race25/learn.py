"""Race25: after learning, replicate what it saw (owner correction).

Raw TRACE overlay is not the deliverable. The model must learn from
TRACE of actual loops and then generate a replica from the learned
model + ONE seed panel only. No raw trace overlay in the replica, no
external intelligence, no own-output training.

What is learned (actual loops only, race20 representations + race24
TRACE summaries):
- Pose-coefficient space: 30x30 macroblocks x 45 low-freq DCT
  channels (race22 space; construction adds coefficient deltas to
  the seed panel, expression/area can change, no warp).
- Per-macroblock/channel oscillator: spectral frequency theta,
  amplitude RMS map, delta sign-flip rate (TRACE displacement sign
  flips are the oscillation signal), AR(2) pose coefficients.
- Phase manifold: PCA (K=80, var-frac>=0.94 criterion) of pose deviation trajectories.
  Loops are acted phase progressions (dominant periods are loop
  harmonics 120/60/40), not stationary oscillation, so generation
  is phase identification + phase advance: the seed panel alone
  identifies (loop, phase) on the learned manifold, the model
  advances phase along the learned trajectory and reconstructs
  coefficient deltas relative to the seed.
- TRACE confidence gates amplitude (mean trace confidence scalar).

Honesty bounds, kept in results:
- Seen-loop replication is memorized trajectory advance (the model
  saw that loop in training); it is NOT novel acting.
- LOCO arm (held loop never trained) is the generalization test.
- Pure per-macroblock oscillator ablation (seed-only, v0=0) is
  reported; single panel cannot determine velocity sign.
"""
import numpy as np
from ..race22.learn import NB, D, FREQS, delta_panel
from ..race19.video import _dct_raw_frame
from ..race21.learn import LOOPS

K = 80  # chosen by declared criterion: PC var frac >= 0.94 on train

def pose_coef(panels):
    """Panels (n,480,480,3) -> macroblock pose coefficients (n,NB,NB,D)."""
    P = np.empty((len(panels), NB, NB, D), np.float32)
    for t in range(len(panels)):
        d = _dct_raw_frame(panels[t].astype(np.float32))
        sel = np.stack([d[:, :, u, v, :] for u, v in FREQS], axis=2)
        P[t] = sel.reshape(NB, 2, NB, 2, len(FREQS), 3).mean(
            axis=(1, 3)).reshape(NB, NB, D)
    return P

def panel_coef(panel):
    return pose_coef(panel[None])[0]

class PhaseOscillatorModel:
    def __init__(self, train_P, trace_summaries=None):
        self.loops = sorted(train_P)
        self.means = {n: train_P[n].mean(0) for n in self.loops}
        Xs = {n: (train_P[n] - self.means[n][None]).reshape(
            len(train_P[n]), -1) for n in self.loops}
        Xall = np.concatenate(list(Xs.values()))
        G = Xall @ Xall.T
        evals, evecs = np.linalg.eigh(G)
        idx = np.argsort(evals)[::-1]
        evals = np.maximum(evals[idx], 0); evecs = evecs[:, idx]
        S = np.sqrt(evals)
        self.var_frac = float(evals[:K].sum() / max(evals.sum(), 1e-9))
        self.comps = ((evecs[:, :K].T @ Xall)
                      / np.maximum(S[:K], 1e-9)[:, None]).astype(np.float32)
        self.scores = {n: (Xs[n] @ self.comps.T).astype(np.float32)
                       for n in self.loops}
        self.score_scale = (np.sqrt(np.mean(
            np.concatenate(list(self.scores.values())) ** 2, axis=0))
            + 1e-9).astype(np.float32)
        # per-channel oscillator: spectral theta, amplitude map, sign flips
        power = np.zeros((31, D))
        amp2 = np.zeros((NB, NB, D)); flips = []; lag1 = []
        for n in self.loops:
            X = train_P[n] - self.means[n][None]
            F = np.fft.rfft(X, axis=0)[:31]
            power += (np.abs(F) ** 2).mean(axis=(1, 2))
            amp2 += (X ** 2).mean(0)
            d = np.diff(X, axis=0)
            flips.append(float((d[1:] * d[:-1] < 0).mean()))
            lag1.append(float(np.corrcoef(d[1:].ravel(),
                                          d[:-1].ravel())[0, 1]))
        kbin = np.argmax(power[1:], axis=0) + 1
        self.theta = (2 * np.pi * kbin / 120.0).astype(np.float32)
        self.periods = (120.0 / kbin).astype(np.float32)
        self.amp = np.sqrt(amp2 / len(self.loops)).astype(np.float32)
        self.sign_flip_rate = float(np.mean(flips))
        self.delta_lag1_corr = float(np.mean(lag1))
        self.trace_confidence = (float(np.mean(
            [trace_summaries[n]["mean_confidence"]
             for n in self.loops if n in (trace_summaries or {})]))
            if trace_summaries else None)
        if self.trace_confidence:
            self.amp = self.amp * self.trace_confidence
        # channel scale for loop identification
        self.chan_scale = (np.sqrt(np.mean(
            np.concatenate([ (train_P[n] - self.means[n][None]).reshape(-1, D)
                             for n in self.loops]) ** 2, axis=0))
            + 1e-9).astype(np.float32)

    @property
    def params(self):
        return {"pc_components_K": K,
                "pc_var_frac": round(self.var_frac, 4),
                "oscillator_theta_channels": int(D),
                "amplitude_map_values": int(self.amp.size),
                "sign_flip_rate": round(self.sign_flip_rate, 4),
                "delta_lag1_corr": round(self.delta_lag1_corr, 4),
                "trace_confidence_gate": self.trace_confidence,
                "median_period_panels": round(
                    float(np.median(self.periods)), 1)}

    def identify(self, seed_coef):
        """Seed panel only -> (loop, phase, distances)."""
        dists = {}
        for n in self.loops:
            dists[n] = float(np.mean(
                ((seed_coef - self.means[n]) / self.chan_scale) ** 2))
        loop = min(dists, key=dists.get)
        s0 = ((seed_coef - self.means[loop]).reshape(-1)
              @ self.comps.T)
        d = np.sum(((self.scores[loop] - s0) / self.score_scale) ** 2,
                   axis=1)
        phase = int(np.argmin(d))
        return loop, phase, {n: round(v, 4) for n, v in dists.items()}, s0

    def generate(self, seed_panel, horizon, mode="phase"):
        """Replica panels from learned model + seed panel only."""
        seed_coef = panel_coef(seed_panel)
        loop, phase, dists, s0 = self.identify(seed_coef)
        n_panels = len(self.scores[loop])
        out = []
        if mode == "phase":
            templ0 = self.scores[loop][phase] @ self.comps
            for h in range(1, horizon + 1):
                fut = self.scores[loop][(phase + h) % n_panels]
                delta = (fut @ self.comps - templ0).reshape(NB, NB, D)
                out.append(seed_panel.astype(np.float32)
                           + delta_panel(delta.astype(np.float32)))
        elif mode == "oscillator":
            x = (seed_coef - self.means[loop]).copy(); x0 = x.copy()
            prev = x.copy()  # v0 = 0: seed panel gives no velocity sign
            lim = 1.5 * np.maximum(self.amp, 1e-3)
            for h in range(horizon):
                nxt = 2 * np.cos(self.theta) * x - prev
                nxt = np.clip(nxt, -lim, lim)
                out.append(seed_panel.astype(np.float32)
                           + delta_panel((nxt - x0).astype(np.float32)))
                prev, x = x, nxt
        else:
            raise ValueError(mode)
        info = {"identified_loop": loop, "identified_phase": phase,
                "loop_distances": dists, "mode": mode}
        return np.array(out), info

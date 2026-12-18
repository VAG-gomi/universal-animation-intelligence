"""Race26: fix breaking learned pixels (owner: full animation
starts breaking in alert).

Diagnosis of race25 breaking, three stacked limits:
1. 30x30 macroblocks = 16px cells, 2x2 DCT blocks POOLED (averaged)
   into one coefficient set -> 16px block artifacts, edges smeared
   across cell boundaries.
2. Only DCT frequencies u+v<=4 kept (15 of 64 per 8x8 block) ->
   high-frequency detail (hair strands, plaid, blush hatch, line
   art) has NO channel to move through; when the character moves,
   detail stays/ghosts instead of travelling -> breaking.
3. PCA K=80 truncation on top of (1)+(2); spacing magnitude was
   0.659 vs actual 2.193 (motion energy lost in the limits).

Fix, no limits in construction:
- 60x60 blocks (8px, no pooling), ALL 64 DCT frequencies x3
  channels. That transform is invertible, so full-detail
  coefficient space == pixel space exactly; construction is done
  in pixel space and is mathematically identical to adding
  full-frequency DCT deltas at 60x60 blocks (declared equivalence,
  not a shortcut around detail).
- Phase manifold PCA now on full-detail deviation panels
  (panel - loop mean). K chosen by declared criterion
  var_frac >= 0.99, smallest K in sweep; K sweep reported so the
  truncation cost is visible. K=full is reported ONLY as the
  memorization ceiling: at full K the delta is the stored future
  trajectory itself, i.e. codec memorization, NOT learning.
- Identification unchanged from race25 (seed panel only -> loop,
  phase). Generation = seed panel + (recon[future phase] -
  recon[seed phase]) where recon is the K-PC projection of the
  learned deviation trajectory. Via the Gram eigendecomposition
  recon[t] = sum_i (U_K U_K^T)[t,i] * deviation[i], so no
  component panels need materializing.

Honesty bounds, kept:
- Seen-loop = memorized phase-trajectory advance in a learned
  subspace, NOT novel acting, NOT generalization. LOCO FAIL from
  race25 stands; full detail does not fix cross-loop transfer.
- Training panels are race20 .uai representation panels of the
  actual loops (budget1, already lossy), same as race25, for
  comparability. No external intelligence, no own-output training.
"""
import numpy as np

K_SWEEP = (80, 160, 320, 480)  # 480 added by amendment: var-frac
# at 320 was 0.9861 < 0.99 criterion (known before any K480 result);
# owner no-limits law -> extend sweep rather than accept unmet bar
VAR_FRAC_CRITERION = 0.99


def gram_eig(blocks):
    """blocks: list of deviation arrays (n_i, D) float32.
    Returns evals desc, U (N,N) eigenvectors of Gram X X^T."""
    ns = [len(b) for b in blocks]
    N = sum(ns)
    G = np.empty((N, N), np.float64)
    off = np.concatenate([[0], np.cumsum(ns)])
    for i, bi in enumerate(blocks):
        for j in range(i, len(blocks)):
            g = (bi @ blocks[j].T).astype(np.float64)
            G[off[i]:off[i + 1], off[j]:off[j + 1]] = g
            G[off[j]:off[j + 1], off[i]:off[i + 1]] = g.T
    evals, U = np.linalg.eigh(G)
    idx = np.argsort(evals)[::-1]
    return np.maximum(evals[idx], 0), U[:, idx]


def var_frac(evals, k):
    return float(evals[:k].sum() / max(evals.sum(), 1e-9))


def choose_k(evals, sweep=K_SWEEP, criterion=VAR_FRAC_CRITERION):
    for k in sweep:
        if var_frac(evals, k) >= criterion:
            return k
    return sweep[-1]


def delta_weights(U, k, seed_idx, future_idx):
    """Weights W (len(future), N): recon[future]-recon[seed]
    = W @ X_deviation, K-PC projection via Gram eigenvectors."""
    Uk = U[:, :k]
    P = Uk @ Uk.T                      # (N,N) projection in sample space
    return (P[list(future_idx)] - P[seed_idx][None, :]).astype(np.float32)


def generate(seed_panel, W, blocks, panel_shape):
    """seed + W @ deviation blocks -> panels (len(W), *panel_shape)."""
    out = np.zeros((len(W), int(np.prod(panel_shape))), np.float32)
    off = 0
    for b in blocks:
        out += W[:, off:off + len(b)] @ b
        off += len(b)
    return seed_panel.astype(np.float32).reshape(
        (1,) + tuple(panel_shape)) + \
        out.reshape((len(W),) + tuple(panel_shape))


# ---- breaking diagnostics ----
def boundary_ratio(panels, cell=16):
    """Mean |diff| across cell boundaries / interior. >1 = block
    artifacts at that cell size. Panels (n,H,W,3) float."""
    dx = np.abs(np.diff(panels, axis=2)).mean(axis=(0, 1, 3))  # (W-1,)
    dy = np.abs(np.diff(panels, axis=1)).mean(axis=(0, 2, 3))  # (H-1,)
    def ratio(d):
        bnd = np.zeros(len(d), bool)
        bnd[cell - 1::cell] = True
        return float(d[bnd].mean() / max(d[~bnd].mean(), 1e-9))
    return round((ratio(dx) + ratio(dy)) / 2, 4)


def laplacian_energy(panels):
    """High-frequency energy: mean |laplacian| of gray panels."""
    g = panels.mean(axis=3)
    lap = (-4 * g[:, 1:-1, 1:-1] + g[:, :-2, 1:-1] + g[:, 2:, 1:-1]
           + g[:, 1:-1, :-2] + g[:, 1:-1, 2:])
    return float(np.abs(lap).mean())


def diagnostics(actual, gen):
    return {
        "boundary_ratio_16px_actual": boundary_ratio(actual, 16),
        "boundary_ratio_16px_gen": boundary_ratio(gen, 16),
        "boundary_ratio_8px_actual": boundary_ratio(actual, 8),
        "boundary_ratio_8px_gen": boundary_ratio(gen, 8),
        "laplacian_energy_actual": round(laplacian_energy(actual), 4),
        "laplacian_energy_gen": round(laplacian_energy(gen), 4),
        "laplacian_ratio_gen_over_actual": round(
            laplacian_energy(gen) / max(laplacian_energy(actual), 1e-9), 4),
    }

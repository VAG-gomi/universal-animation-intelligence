"""Race18 self-thought correction loop, inside the machine only.

Owner law: if Muse/external intelligence helps, that is cheating; the
machine must replicate by itself. Same skills/methods used when thoughts
are needed, now as organs inside the tool:

  research/eye : intake measures the panel once, writes representation
  doubt        : where is replica-vs-measurement mismatch largest?
  direction    : which blocks/coefficients get correction next?
  mathematics  : iterative residual correction in tranches
  verifier     : re-measure replica vs stored measurements, re-check

After intake the loop NEVER touches the original. It compares replica
measurements against measurements stored in the representation
(quadrant means, block std, per-block residual-energy doubt map) and
applies residual coefficients from the declared bank in the
representation. Scoring against the original happens only afterwards,
outside the loop, for the deep-numbers report.

Honest bound: correction can only use detail the eye measured and
stored at intake. Thought allocates that detail where doubt is
largest; it does not invent unmeasured detail, and it is not semantic
understanding/drawing. Learning stays LOCKED until owner actual eyes
PASS every verdict field.
"""
import hashlib, io, json, os, zipfile
import numpy as np
from ..race17.panel import (intake, eye_st, _dct_encode, _dct_decode,
                            _M, VERDICT_FIELDS, verdict_template,
                            learning_unlocked, learn)  # noqa: F401  (re-export)

BASE_QDIV = 2.0        # coarse/blurry starting representation
RESID_QSTEP = 1.0      # residual coefficient quantization step
TRANCHE_FRAC = 0.10    # doubt-directed tranche: worst 10% blocks/iter
STOP_MISMATCH = 0.10   # verifier score (mean quad+std mismatch) target
STOP_REL_IMPROVE = 0.01
MAX_ITERS = 12


def _hash(b):
    return hashlib.sha256(b).hexdigest()


# ---------- block measurement helpers (the eye's instruments) ----------
def to_blocks(x):
    h, w = x.shape[:2]
    return x.reshape(h // 8, 8, w // 8, 8, 3).transpose(0, 2, 1, 3, 4)


def from_blocks(b):
    nbh, nbw = b.shape[:2]
    return b.transpose(0, 2, 1, 3, 4).reshape(nbh * 8, nbw * 8, 3)


def quad_means(x):
    """4x4 quadrant means inside each 8x8 block: (nbh, nbw, 2, 2, 3)."""
    nbh, nbw = x.shape[0] // 8, x.shape[1] // 8
    b = to_blocks(x).reshape(nbh, nbw, 2, 4, 2, 4, 3)
    return b.mean(axis=(3, 5))


def block_std(x):
    return to_blocks(x).std(axis=(2, 3))


def measure(x):
    rc = np.clip(np.round(x), 0, 255)
    return quad_means(rc), block_std(rc)


def verifier_score(replica, quad_target, std_target):
    """Replica measurements vs representation measurements. No original."""
    q, s = measure(replica)
    quad_mis = float(np.abs(q - quad_target).mean())
    std_mis = float(np.abs(s - std_target).mean())
    per_block = (np.abs(q - quad_target).mean(axis=(2, 3, 4))
                 + np.abs(s - std_target).mean(axis=2))
    return {"score": round((quad_mis + std_mis) / 2, 6),
            "quad_mismatch": round(quad_mis, 6),
            "std_mismatch": round(std_mis, 6)}, per_block


def _dct_raw(x):
    nbh, nbw = x.shape[0] // 8, x.shape[1] // 8
    out = np.zeros((nbh, nbw, 8, 8, 3))
    for c in range(3):
        blocks = x[:, :, c].reshape(nbh, 8, nbw, 8).transpose(0, 2, 1, 3)
        out[:, :, :, :, c] = _M @ blocks @ _M.T
    return out


def _idct_raw(d):
    nbh, nbw = d.shape[:2]
    out = np.zeros((nbh * 8, nbw * 8, 3))
    for c in range(3):
        blocks = _M.T @ d[:, :, :, :, c] @ _M
        out[:, :, c] = blocks.transpose(0, 2, 1, 3).reshape(nbh * 8, nbw * 8)
    return out


def _save_npy(z, name, arr):
    b = io.BytesIO(); np.save(b, arr); z.writestr(name, b.getvalue())


def _load_npy(z, name):
    return np.load(io.BytesIO(z.read(name)))


# ---------- intake: eye measures once, writes representation v1 ----------
def encode_v1(a, meta, out_uai, provenance="owner_photo"):
    ow, oh = meta.get("orig_size", [a.shape[1], a.shape[0]])
    st = eye_st(a[:oh, :ow])
    base_coef = _dct_encode(a, BASE_QDIV)
    base_replica = _dct_decode(base_coef, BASE_QDIV)
    resid = a - base_replica
    resid_bank = np.clip(np.round(_dct_raw(resid) / RESID_QSTEP),
                         -2048, 2047).astype(np.int16)
    quad_t, std_t = measure(a)
    energy = (to_blocks(resid) ** 2).mean(axis=(2, 3, 4)).astype(np.float32)
    manifest = {
        "format": "uai-panel-thought/1", "provenance": provenance,
        "meta": meta, "declared_original_stored": False,
        "declared_detail": (
            f"base quantized 8x8 DCT QDIV={BASE_QDIV} + residual "
            f"coefficient bank qstep={RESID_QSTEP} + eye measurements "
            "(quadrant means, block std, residual-energy doubt map); "
            "all measured at intake, declared"),
        "base_qdiv": BASE_QDIV, "resid_qstep": RESID_QSTEP,
        "blocks": [int(energy.shape[0]), int(energy.shape[1])],
        "original_hash": _hash(a.astype(np.uint8).tobytes()),
        "learning": "LOCKED until owner-eye PASS on all fields",
    }
    with zipfile.ZipFile(out_uai, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest))
        z.writestr("st.json", json.dumps(st))
        _save_npy(z, "base_coef.npy", base_coef)
        _save_npy(z, "residual_bank.npy", resid_bank)
        _save_npy(z, "quad_target.npy", np.round(quad_t * 8).astype(np.int16))
        _save_npy(z, "std_target.npy", np.round(std_t * 8).astype(np.int16))
        _save_npy(z, "doubt_energy.npy", energy)
    manifest["uai_bytes"] = os.path.getsize(out_uai)
    return manifest, st


def _load_v1(uai_path):
    with zipfile.ZipFile(uai_path) as z:
        manifest = json.loads(z.read("manifest.json"))
        st = json.loads(z.read("st.json"))
        base_coef = _load_npy(z, "base_coef.npy")
        bank = _load_npy(z, "residual_bank.npy")
        quad_t = _load_npy(z, "quad_target.npy").astype(float) / 8
        std_t = _load_npy(z, "std_target.npy").astype(float) / 8
        energy = _load_npy(z, "doubt_energy.npy").astype(float)
    return manifest, st, base_coef, bank, quad_t, std_t, energy


# ---------- thought loop: doubt -> direction -> mathematics -> verifier --
def thought_loop(v1_path, original_path=None):
    """No original access. Replica measurements vs representation only."""
    if original_path is not None:
        raise PermissionError(
            "thought loop refuses original access after intake")
    manifest, st, base_coef, bank, quad_t, std_t, energy = _load_v1(v1_path)
    replica = _dct_decode(base_coef, manifest["base_qdiv"])
    nbh, nbw = energy.shape
    n_blocks = nbh * nbw
    tranche = max(1, int(round(n_blocks * TRANCHE_FRAC)))
    selected = np.zeros((nbh, nbw), bool)
    log = []
    before, per_block = verifier_score(replica, quad_t, std_t)
    log.append({"iter": 0, "phase": "eye_replica_before_thought",
                "verifier": before, "selected_blocks": 0,
                "selected_frac": 0.0})
    stall = 0
    stop_reason = "max_iters"
    for it in range(1, MAX_ITERS + 1):
        if before["score"] < STOP_MISMATCH:
            stop_reason = f"verifier score {before['score']} < {STOP_MISMATCH}"
            break
        if selected.all():
            stop_reason = "all blocks corrected; nothing left to doubt"
            break
        # DOUBT: stored residual energy, amplified by current mismatch.
        doubt = energy * (1.0 + per_block)
        doubt = np.where(selected, -np.inf, doubt)
        # DIRECTION: worst tranche of blocks gets correction next.
        order = np.argsort(doubt.ravel())[::-1]
        take = [i for i in order[:tranche] if np.isfinite(doubt.ravel()[i])]
        new_sel = np.zeros((nbh, nbw), bool)
        new_sel.ravel()[take] = True
        selected |= new_sel
        # MATHEMATICS: add residual coefficients for directed blocks.
        corr_coef = (bank.astype(float) * manifest["resid_qstep"]
                     * new_sel[:, :, None, None, None])
        replica = replica + _idct_raw(corr_coef)
        # VERIFIER: re-measure replica vs representation, re-check.
        after, per_block = verifier_score(replica, quad_t, std_t)
        rel = ((before["score"] - after["score"])
               / max(before["score"], 1e-9))
        log.append({
            "iter": it,
            "doubt_worst_block": [int(order[0] // nbw), int(order[0] % nbw)],
            "doubt_mean_selected_energy": round(
                float(energy[new_sel].mean()), 4) if new_sel.any() else None,
            "direction_tranche_blocks": int(new_sel.sum()),
            "selected_blocks": int(selected.sum()),
            "selected_frac": round(float(selected.mean()), 4),
            "verifier_before": before, "verifier_after": after,
            "rel_improvement": round(float(rel), 6),
        })
        stall = stall + 1 if rel < STOP_REL_IMPROVE else 0
        before = after
        if stall >= 2:
            stop_reason = ("verifier improvement <1% for 2 consecutive "
                           "tranches; diff stopped improving")
            break
    else:
        stop_reason = "max_iters reached"
    ow, oh = manifest["meta"].get(
        "orig_size", [replica.shape[1], replica.shape[0]])
    return {
        "replica_before": _dct_decode(base_coef, manifest["base_qdiv"])[:oh, :ow],
        "replica_after": replica[:oh, :ow],
        "selected": selected, "log": log, "stop_reason": stop_reason,
        "manifest": manifest, "st": st,
    }


def write_v2(v1_path, loop_result, out_uai):
    """Final representation: base + selected residual tranches + thought
    log. NPC-reconstructable alone; unselected bank detail dropped."""
    manifest, st, base_coef, bank, quad_t, std_t, energy = _load_v1(v1_path)
    selected = loop_result["selected"]
    idx = np.argwhere(selected).astype(np.int32)
    manifest2 = dict(manifest)
    manifest2["format"] = "uai-panel-thought/2"
    manifest2["thought"] = {
        "organs": ["eye", "doubt", "direction", "mathematics", "verifier"],
        "external_intelligence_in_loop": False,
        "original_accessed_in_loop": False,
        "stop_reason": loop_result["stop_reason"],
        "selected_blocks": int(selected.sum()),
        "selected_frac": round(float(selected.mean()), 4),
        "log": loop_result["log"],
    }
    with zipfile.ZipFile(out_uai, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest2))
        z.writestr("st.json", json.dumps(st))
        _save_npy(z, "base_coef.npy", base_coef)
        _save_npy(z, "residual_selected_idx.npy", idx)
        _save_npy(z, "residual_selected_coef.npy", bank[selected])
        _save_npy(z, "quad_target.npy", np.round(quad_t * 8).astype(np.int16))
        _save_npy(z, "std_target.npy", np.round(std_t * 8).astype(np.int16))
    manifest2["uai_bytes"] = os.path.getsize(out_uai)
    return manifest2


def reconstruct_v2(uai_path, original_path=None):
    if original_path is not None:
        raise PermissionError("NPC verifier: reconstruction refuses "
                              "original access")
    with zipfile.ZipFile(uai_path) as z:
        manifest = json.loads(z.read("manifest.json"))
        st = json.loads(z.read("st.json"))
        base_coef = _load_npy(z, "base_coef.npy")
        idx = _load_npy(z, "residual_selected_idx.npy")
        coef_sel = _load_npy(z, "residual_selected_coef.npy")
    replica = _dct_decode(base_coef, manifest["base_qdiv"])
    nbh, nbw = manifest["blocks"]
    bank = np.zeros((nbh, nbw, 8, 8, 3))
    if len(idx):
        bank[idx[:, 0], idx[:, 1]] = coef_sel.astype(float)
    replica = replica + _idct_raw(bank * manifest["resid_qstep"])
    ow, oh = manifest["meta"].get(
        "orig_size", [replica.shape[1], replica.shape[0]])
    return replica[:oh, :ow], manifest, st

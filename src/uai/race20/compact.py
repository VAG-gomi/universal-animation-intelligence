"""Race20: race19 video-panel gate on all 5 actual avatar loops +
representation size optimisation. Machine thought inside (race18/19),
no external intelligence. Owner gate still NOT RUN (needs his video);
verdicts UNJUDGED; panel learning unlocked only, video LOCKED.

Size problem (race19 idle v2 = 39,623,081 B): residual bank 26.5 MB
compressed, delta 6.8 MB, verifier targets (quad/std/motion) 6.1 MB.
Compact v3, declared:
 1. Verifier targets dropped from replica file (needed only inside
    thought loop v1; v3 keeps their sha256 + final verifier score).
 2. Coefficient planes reordered (freq/channel first) + LZMA preset 1
    (stdlib) instead of zip-deflate on .npy.
 3. Selected-block indices -> packed bit mask.
 4. Budget arm (lossy, declared): residual coefficients with
    |coef| <= budget_drop set to 0 before packing. budget_drop=0 is
    lossless vs race19 v2 replica (verified pixel-exact in tests/run).
Honest bound unchanged: DCT measurement codec-like reconstruction,
not semantic drawing/acting/understanding.
"""
import hashlib, io, json, lzma, os, zipfile
import numpy as np
from ..race19.video import (_load_v1, _base_replica, _idct_raw_frame,
                            RESID_QSTEP)

def _pack(arr):
    return lzma.compress(np.ascontiguousarray(arr).tobytes(), preset=1)

def _unpack(blob, dtype, shape):
    return np.frombuffer(lzma.decompress(blob), dtype).reshape(shape)

def _planes(a):
    """Move coeff axes (...,8,8,3) to front for entropy coding."""
    return np.moveaxis(a, (-3, -2, -1), (0, 1, 2))

def _unplanes(a):
    return np.moveaxis(a, (0, 1, 2), (-3, -2, -1))

def write_v3_compact(v1_path, loop, out_uai, budget_drop=0,
                     budget_topk=None, pack_cache=None):
    m, st, p = _load_v1(v1_path)
    sel = loop["selected"]
    coef = p["residual_bank"][sel].copy()
    dropped = 0
    if budget_drop:
        small = np.abs(coef.astype(int)) <= budget_drop
        dropped = int(small.sum())
        coef[small] = 0
    if budget_topk:
        flat = coef.reshape(len(coef), -1)
        mag = np.abs(flat.astype(int))
        kth = np.partition(mag, -budget_topk, axis=1)[:, -budget_topk]
        keep = mag >= np.maximum(kth, 1)[:, None]
        # ties may keep >k; acceptable, declared
        dropped += int((~keep & (flat != 0)).sum())
        flat[~keep] = 0
        coef = flat.reshape(coef.shape)
    m3 = dict(m)
    m3["format"] = "uai-video-panels-thought/3-compact"
    m3["compact"] = {
        "verifier_targets": "dropped from replica file; sha256 kept",
        "verifier_targets_sha256": hashlib.sha256(
            p["quad_target"].tobytes() + p["std_target"].tobytes()
            + p["block_motion_target"].tobytes()).hexdigest(),
        "entropy": "coeff planes reordered + lzma preset1 (stdlib)",
        "selected_mask": "packed bits",
        "budget_drop_abs_coef_le": int(budget_drop),
        "budget_topk_per_block": budget_topk,
        "budget_dropped_coefs": dropped,
        "lossless_vs_v2": budget_drop == 0 and not budget_topk,
    }
    m3["thought"] = {"organs": ["eye", "doubt", "direction",
                                "mathematics", "verifier"],
                     "external_intelligence_in_loop": False,
                     "original_accessed_in_loop": False,
                     "stop_reason": loop["stop_reason"],
                     "selected_frac": round(float(sel.mean()), 4),
                     "log": loop["log"]}
    shapes = {"base_shape": list(p["base_coef"].shape),
              "delta_shape": list(p["delta_coef"].shape),
              "coef_shape": list(coef.shape),
              "mask_shape": list(sel.shape)}
    m3["compact"]["shapes"] = shapes
    with zipfile.ZipFile(out_uai, "w", zipfile.ZIP_STORED) as z:
        z.writestr("manifest.json", json.dumps(m3),
                   compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("st.json", json.dumps(st),
                   compress_type=zipfile.ZIP_DEFLATED)
        cache = pack_cache if pack_cache is not None else {}
        for key, arr in (("base", _planes(p["base_coef"])),
                         ("delta", _planes(p["delta_coef"])),
                         ("mask", np.packbits(sel))):
            if key not in cache:
                cache[key] = _pack(arr)
        z.writestr("base_coef.lzma", cache["base"])
        z.writestr("delta_coef.lzma", cache["delta"])
        z.writestr("residual_coef.lzma", _pack(_planes(coef)))
        z.writestr("selected_mask.lzma", cache["mask"])
    m3["uai_bytes"] = os.path.getsize(out_uai)
    return m3

def reconstruct_v3(uai_path, original_path=None):
    if original_path is not None:
        raise PermissionError("NPC verifier: reconstruction refuses "
                              "original access")
    with zipfile.ZipFile(uai_path) as z:
        m = json.loads(z.read("manifest.json"))
        st = json.loads(z.read("st.json"))
        sh = m["compact"]["shapes"]
        base = _unplanes(_unpack(z.read("base_coef.lzma"), np.int16,
                                 [sh["base_shape"][2], sh["base_shape"][3],
                                  sh["base_shape"][4], sh["base_shape"][0],
                                  sh["base_shape"][1]]))
        delta = _unplanes(_unpack(
            z.read("delta_coef.lzma"), np.int16,
            [sh["delta_shape"][3], sh["delta_shape"][4],
             sh["delta_shape"][5], sh["delta_shape"][0],
             sh["delta_shape"][1], sh["delta_shape"][2]]))
        coef = _unplanes(_unpack(
            z.read("residual_coef.lzma"), np.int8,
            [sh["coef_shape"][1], sh["coef_shape"][2],
             sh["coef_shape"][3], sh["coef_shape"][0]]))
        mask = np.unpackbits(_unpack(z.read("selected_mask.lzma"),
                                     np.uint8, [-1]))[
            :int(np.prod(sh["mask_shape"]))].reshape(
            sh["mask_shape"]).astype(bool)
    replica = _base_replica(np.ascontiguousarray(base),
                            np.ascontiguousarray(delta))
    nbh, nbw = m["blocks"]
    coef = np.ascontiguousarray(coef)
    pos = 0
    counts = mask.reshape(len(replica), -1).sum(axis=1)
    for t in range(len(replica)):
        k = int(counts[t])
        if k:
            bank = np.zeros((nbh, nbw, 8, 8, 3), np.float32)
            bank[mask[t]] = coef[pos:pos + k].astype(np.float32)
            pos += k
            replica[t] += _idct_raw_frame(bank * m["resid_qstep"])
    ow, oh = m["meta"]["orig_size"]
    return replica[:, :oh, :ow], m, st

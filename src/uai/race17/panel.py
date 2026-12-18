"""Race17 single-panel gate: 1 photo = 1 frame panel.
Photo -> eye S_t -> .uai (NO original stored) -> reconstruct from
representation only -> owner actual eyes -> learning only after PASS.
Detail layer = declared quantized DCT measurement (TinyTunes residual
analogue); semantic S_t is separate and does not claim understanding.
"""
import hashlib, io, json, os, zipfile
import numpy as np
from PIL import Image
from ..race11.eye import region_masks, centroid, fg_mask, REGIONS

VERDICT_FIELDS = ["identity", "composition", "colour", "line", "detail", "no_loss"]
SIZE = 320
# JPEG luminance quantization table, scaled by QDIV
_Q = np.array([[16,11,10,16,24,40,51,61],[12,12,14,19,26,58,60,55],
 [14,13,16,24,40,57,69,56],[14,17,22,29,51,87,80,62],
 [18,22,37,56,68,109,103,77],[24,35,55,64,81,104,113,92],
 [49,64,78,87,103,121,120,101],[72,92,95,98,112,100,103,99]], float)
QDIV = 2.0
def _dct_matrix(n=8):
    M = np.zeros((n, n))
    for k in range(n):
        for i in range(n):
            M[k, i] = np.cos((2*i+1)*k*np.pi/(2*n)) * (np.sqrt(1/n) if k == 0 else np.sqrt(2/n))
    return M
_M = _dct_matrix()

def _hash(b): return hashlib.sha256(b).hexdigest()

def intake(path, size=SIZE):
    """size=int: legacy square resize. size=None: preserve original
    resolution/aspect, edge-pad to multiple of 8 for DCT blocks."""
    if not os.path.exists(path): raise FileNotFoundError(path)
    if os.path.isdir(path): raise ValueError("single panel: photo file required, not dir")
    try:
        im = Image.open(path); im.verify()
        im = Image.open(path).convert("RGB")
    except Exception as e:
        raise ValueError(f"not an image: {path}") from e
    orig_size = im.size
    if size is None:
        a = np.asarray(im, dtype=np.float32)
        ph = (-a.shape[0]) % 8; pw = (-a.shape[1]) % 8
        padded = np.pad(a, ((0, ph), (0, pw), (0, 0)), mode="edge")
        return padded, {"kind": "photo_panel", "source_name": os.path.basename(path),
            "orig_size": list(orig_size), "size": list(orig_size),
            "padded_size": [int(padded.shape[1]), int(padded.shape[0])],
            "pad_right": int(pw), "pad_bottom": int(ph),
            "aspect_preserved": True, "resized": False, "n_frames": 1}
    im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32), {
        "kind": "photo_panel", "source_name": os.path.basename(path),
        "orig_size": list(orig_size), "size": size, "n_frames": 1}

def _palette(a, k=16, iters=12, seed=0):
    px = a.reshape(-1, 3)[::7].astype(float)
    rng = np.random.default_rng(seed)
    cents = px[rng.choice(len(px), k, replace=False)]
    for _ in range(iters):
        d = ((px[:, None, :] - cents[None])**2).sum(2)
        lab = d.argmin(1)
        for j in range(k):
            if (lab == j).any(): cents[j] = px[lab == j].mean(0)
    frac = [(lab == j).mean() for j in range(k)]
    order = np.argsort(frac)[::-1]
    return [{"rgb": [round(float(x), 1) for x in cents[j]],
             "frac": round(float(frac[j]), 4)} for j in order]

def eye_st(a):
    """Single-frame S_t: regions, pose-proxy, anchors, composition,
    colour, lines. Pose is proxy only; landmark accuracy UNKNOWN."""
    h, w = a.shape[:2]
    masks = region_masks(a); regs = {}
    for name in REGIONS:
        c, n = centroid(masks[name])
        regs[name] = {"centroid_norm": [round(c[0]/w, 4), round(c[1]/h, 4)] if c else None,
                      "frac": round(n/(h*w), 4)}
    fg = fg_mask(a); ys, xs = np.nonzero(fg)
    bbox = [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else [0,0,0,0]
    gray = a.mean(2)
    gx = np.abs(np.diff(gray, axis=1)); gy = np.abs(np.diff(gray, axis=0))
    edge = (gx[:-1, :] + gy[:, :-1]) > 40
    ang = np.arctan2(gy[:, :-1], gx[:-1, :] + 1e-6)
    hist, _ = np.histogram(ang[edge], bins=8, range=(-np.pi, np.pi))
    hist = (hist / max(hist.sum(), 1)).round(4).tolist()
    return {
        "t": 0, "panel": True,
        "regions": regs,
        "identity_anchors": {n: regs[n]["frac"] for n in REGIONS},
        "pose_proxy": {"fg_centroid_norm": [round(float(xs.mean()/w),4), round(float(ys.mean()/h),4)] if len(xs) else None,
                       "bbox_norm": [round(bbox[0]/w,4), round(bbox[1]/h,4), round(bbox[2]/w,4), round(bbox[3]/h,4)],
                       "note": "proxy only, landmark pose UNKNOWN"},
        "composition": {"fg_frac": round(float(fg.mean()),4),
                        "bbox": bbox,
                        "thirds_fg": [round(float(fg[:, :w//3].mean()),4),
                                      round(float(fg[:, w//3:2*w//3].mean()),4),
                                      round(float(fg[:, 2*w//3:].mean()),4)]},
        "colour": {"palette16": _palette(a),
                   "mean_rgb": [round(float(x),2) for x in a.reshape(-1,3).mean(0)]},
        "lines": {"edge_frac": round(float(edge.mean()),4),
                  "orientation_hist8": hist}}

def _dct_encode(a, qdiv=QDIV):
    h, w = a.shape[:2]; nb_h, nb_w = h//8, w//8
    coef = np.zeros((nb_h, nb_w, 8, 8, 3), np.int16)
    for c in range(3):
        ch = a[:, :, c] - 128.0
        blocks = ch.reshape(nb_h, 8, nb_w, 8).transpose(0, 2, 1, 3)
        d = _M @ blocks @ _M.T
        coef[:, :, :, :, c] = np.clip(np.round(d / (_Q/qdiv)), -2048, 2047).astype(np.int16)
    return coef

def _dct_decode(coef, qdiv=QDIV):
    nb_h, nb_w = coef.shape[:2]
    out = np.zeros((nb_h*8, nb_w*8, 3), np.float32)
    for c in range(3):
        d = coef[:, :, :, :, c].astype(float) * (_Q/qdiv)
        blocks = _M.T @ d @ _M
        out[:, :, c] = blocks.transpose(0, 2, 1, 3).reshape(nb_h*8, nb_w*8) + 128.0
    return np.clip(out, 0, 255)

def encode(a, meta, out_uai, provenance="owner_photo", qdiv=QDIV):
    ow, oh = meta.get("orig_size", [a.shape[1], a.shape[0]])
    st = eye_st(a[:oh, :ow]); coef = _dct_encode(a, qdiv)
    manifest = {"format": "uai-panel/1", "provenance": provenance, "meta": meta,
        "declared_original_stored": False,
        "declared_detail": f"quantized 8x8 DCT int16, QDIV={qdiv} (measurement layer)",
        "qdiv": qdiv, "nonzero_coefficients": int((coef != 0).sum()),
        "total_coefficients": int(coef.size),
        "original_hash": _hash(a.astype(np.uint8).tobytes()),
        "learning": "LOCKED until owner-eye PASS on all fields"}
    with zipfile.ZipFile(out_uai, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest))
        z.writestr("st.json", json.dumps(st))
        b = io.BytesIO(); np.save(b, coef); z.writestr("dct.npy", b.getvalue())
    manifest["uai_bytes"] = os.path.getsize(out_uai)
    return manifest, st

def reconstruct(uai_path, original_path=None, shuffle_seed=None):
    if original_path is not None:
        raise PermissionError("NPC verifier: reconstruction refuses original access")
    with zipfile.ZipFile(uai_path) as z:
        manifest = json.loads(z.read("manifest.json"))
        st = json.loads(z.read("st.json"))
        coef = np.load(io.BytesIO(z.read("dct.npy")))
    if shuffle_seed is not None:
        rng = np.random.default_rng(shuffle_seed)
        flat = coef.reshape(-1, 8, 8, 3)
        coef = flat[rng.permutation(len(flat))].reshape(coef.shape)
    out = _dct_decode(coef, manifest.get("qdiv", QDIV))
    ow, oh = manifest["meta"].get("orig_size", [out.shape[1], out.shape[0]])
    return out[:oh, :ow], manifest, st

def audit_no_original(uai_path, a):
    bad = []
    orig = {_hash(a.astype(np.uint8).tobytes())}
    buf = io.BytesIO(); Image.fromarray(a.astype(np.uint8)).save(buf, "PNG")
    orig.add(_hash(buf.getvalue()))
    with zipfile.ZipFile(uai_path) as z:
        for name in z.namelist():
            if _hash(z.read(name)) in orig: bad.append(name)
    return {"stored_original_entries": bad, "pass": not bad}

def score(original, replica, st):
    mae = float(np.abs(original-replica).mean())
    mse = float(((original-replica)**2).mean())
    psnr = float(10*np.log10(255**2/mse)) if mse > 0 else float("inf")
    mean_rgb = np.array(st["colour"]["mean_rgb"], np.float32)
    palette_mae = float(np.abs(original-mean_rgb).mean())
    return {"mae": round(mae,4), "psnr_db": round(psnr,3),
            "mean_colour_baseline_mae": round(palette_mae,4)}

def verdict_template(provenance="owner_photo"):
    return {"provenance": provenance, "judge": "owner_actual_eyes",
            "fields": {f: "UNJUDGED" for f in VERDICT_FIELDS},
            "notes": "", "learning_unlocked": False}

def learning_unlocked(verdict):
    return bool(verdict) and all(verdict.get("fields", {}).get(f) == "PASS"
                                  for f in VERDICT_FIELDS)

def learn(verdict=None, *a, **k):
    if not learning_unlocked(verdict):
        raise PermissionError("LEARNING LOCKED: owner-eye PASS on all fields required first")
    return "learning unlocked by owner pass (no learner implemented in harness)"

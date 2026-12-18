"""Race19 video-panel gate: video = sequence of panels (frames).

Owner laws carried in:
- 1 photo = 1 panel (race17); owner PASSed all single-panel fields
  (identity/composition/colour/line/detail/no-loss) 2026-12-17.
  Learning unlocked for THAT PANEL ONLY.
- Machine replicates by itself; Muse/external intelligence help =
  cheating. Thought methods live INSIDE the machine (race18):
  eye -> doubt -> direction -> mathematics -> verifier -> repeat.
- Learning for video stays LOCKED until owner actual eyes PASS
  identity/motion/timing/acting/secondary/world/no-loss.

Pipeline (machine only, no external intelligence):
  intake   : video file -> panels via ffmpeg (declared decode only)
  eye      : per-panel S_t (regions/centroids/mean colour/edge) +
             displacement between panels (block motion energy,
             spacing, holds, centroid displacement)
  represent: .uai v1 = panel0 coarse DCT + coarse panel-to-panel
             delta DCT + declared residual bank + eye measurements
             (quad means, block std, displacement targets, doubt
             energy). Original frames NOT stored.
  thought  : doubt ranks panel-blocks by residual energy x mismatch
             (panel + temporal); direction worst tranche; mathematics
             adds residual coefficients; verifier re-measures replica
             panels AND replica displacement vs stored measurements.
             Original never touched after intake.
  replica  : .uai v2 (base+deltas+selected residual) reconstructs
             alone; NPC refuses original access.

Honest bound: detail is declared DCT measurement (codec-like), not
semantic understanding/drawing/acting. Displacement is block-energy
measurement, not animator-confirmed intention. Numbers never pass
the gate; owner actual eyes do.
"""
import hashlib, io, json, os, subprocess, zipfile
import numpy as np
from ..race17.panel import _dct_encode, _dct_decode, _M
from ..race18.thought import quad_means, block_std, to_blocks
from ..race11.eye import region_masks, centroid, REGIONS

VERDICT_FIELDS = ["identity", "motion", "timing", "acting",
                  "secondary", "world", "no_loss"]
PANEL_VERDICT_FIELDS = ["identity", "composition", "colour",
                        "line", "detail", "no_loss"]
BASE_QDIV = 2.0
DELTA_QSTEP = 8.0     # coarse panel-to-panel delta DCT step
RESID_QSTEP = 2.0     # residual bank step (int8, clipped)
TRANCHE_FRAC = 0.10
STOP_SCORE = 0.10
STOP_REL_IMPROVE = 0.01
MAX_ITERS = 12
_M32 = _M.astype(np.float32)


def _hash(b):
    return hashlib.sha256(b).hexdigest()


# ---------------- intake: video -> panels ----------------
def intake_video(path, max_frames=None):
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    if os.path.isdir(path):
        raise ValueError("video file required, not dir")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
         "-of", "json", path], capture_output=True, text=True)
    try:
        st = json.loads(probe.stdout)["streams"][0]
        w, h = int(st["width"]), int(st["height"])
        num, den = st["r_frame_rate"].split("/")
        fps = float(num) / float(den) if float(den) else 24.0
    except Exception as e:
        raise ValueError(f"not a video: {path}") from e
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if max_frames:
        cmd += ["-frames:v", str(int(max_frames))]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.check_output(cmd)
    n = len(raw) // (w * h * 3)
    if n == 0:
        raise ValueError("video has no frames")
    frames = np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(
        n, h, w, 3).astype(np.float32)
    ph, pw = (-h) % 8, (-w) % 8
    padded = np.pad(frames, ((0, 0), (0, ph), (0, pw), (0, 0)),
                    mode="edge")
    meta = {"kind": "video_panels", "source_name": os.path.basename(path),
            "orig_size": [w, h], "padded_size": [int(padded.shape[2]),
                                                 int(padded.shape[1])],
            "fps": fps, "n_frames": int(n), "aspect_preserved": True,
            "resized": False}
    return padded, meta


# ---------------- eye: per-panel S_t + displacement ----------------
def eye_panel(a):
    h, w = a.shape[:2]
    masks = region_masks(a)
    regs = {}
    for name in REGIONS:
        c, cnt = centroid(masks[name])
        regs[name] = {
            "centroid_norm": [round(c[0] / w, 4), round(c[1] / h, 4)]
            if c else None,
            "frac": round(cnt / (h * w), 4)}
    gray = a.mean(2)
    edge = (np.abs(np.diff(gray, axis=1))[:-1, :]
            + np.abs(np.diff(gray, axis=0))[:, :-1]) > 40
    return {"regions": regs,
            "mean_rgb": [round(float(x), 2)
                         for x in a.reshape(-1, 3).mean(0)],
            "edge_frac": round(float(edge.mean()), 4)}


def displacement(frames):
    """Between-panel displacement measurements (eye, intake only)."""
    d = np.abs(np.diff(frames, axis=0))          # (n-1,H,W,3)
    spacing = d.mean(axis=(1, 2, 3))             # per transition
    # block motion energy per transition: (n-1,nbh,nbw)
    nbh, nbw = frames.shape[1] // 8, frames.shape[2] // 8
    blk = d.reshape(len(d), nbh, 8, nbw, 8, 3).mean(axis=(2, 4, 5))
    # motion-mask centroid displacement (px)
    cents = []
    for t in range(len(d)):
        m = d[t].mean(2) > 12
        ys, xs = np.nonzero(m)
        cents.append([float(xs.mean()), float(ys.mean())]
                     if len(xs) else None)
    cent_disp = []
    for t in range(1, len(cents)):
        if cents[t] and cents[t - 1]:
            cent_disp.append(round(float(np.hypot(
                cents[t][0] - cents[t - 1][0],
                cents[t][1] - cents[t - 1][1])), 3))
        else:
            cent_disp.append(None)
    holds = [bool(s < 0.35) for s in spacing]
    return {"spacing_mae_per_transition": [round(float(s), 4)
                                           for s in spacing],
            "median_spacing": round(float(np.median(spacing)), 4)
            if len(spacing) else 0.0,
            "hold_frac": round(float(np.mean(holds)), 4) if holds else 0.0,
            "motion_centroid_disp_px": cent_disp,
            "block_motion": blk.astype(np.float32)}


# ---------------- DCT helpers (chunked, float32) ----------------
def _dct_raw_frame(x):
    nbh, nbw = x.shape[0] // 8, x.shape[1] // 8
    out = np.empty((nbh, nbw, 8, 8, 3), np.float32)
    for c in range(3):
        blocks = x[:, :, c].reshape(nbh, 8, nbw, 8).transpose(0, 2, 1, 3)
        out[:, :, :, :, c] = _M32 @ blocks @ _M32.T
    return out


def _idct_raw_frame(d):
    nbh, nbw = d.shape[:2]
    out = np.empty((nbh * 8, nbw * 8, 3), np.float32)
    for c in range(3):
        blocks = _M32.T @ d[:, :, :, :, c] @ _M32
        out[:, :, c] = blocks.transpose(0, 2, 1, 3).reshape(nbh * 8,
                                                            nbw * 8)
    return out


def _save(z, name, arr):
    b = io.BytesIO(); np.save(b, arr); z.writestr(name, b.getvalue())


def _load(z, name):
    return np.load(io.BytesIO(z.read(name)))


def _base_replica(base_coef, delta_coef):
    """Panel0 base + cumulative coarse deltas -> before-thought panels."""
    n = len(delta_coef) + 1
    nbh, nbw = base_coef.shape[:2]
    out = np.empty((n, nbh * 8, nbw * 8, 3), np.float32)
    out[0] = _dct_decode(base_coef, BASE_QDIV)
    for t in range(1, n):
        out[t] = out[t - 1] + _idct_raw_frame(
            delta_coef[t - 1].astype(np.float32) * DELTA_QSTEP)
    return out


# ---------------- encode v1 ----------------
def encode_v1(frames, meta, out_uai, provenance="owner_video"):
    n, H, W, _ = frames.shape
    ow, oh = meta["orig_size"]
    st = [dict(eye_panel(frames[t, :oh, :ow]), t=t) for t in range(n)]
    disp = displacement(frames[:, :oh, :ow])
    block_motion = disp.pop("block_motion")
    base_coef = _dct_encode(frames[0], BASE_QDIV)
    delta_coef = np.empty((max(n - 1, 0), H // 8, W // 8, 8, 8, 3),
                          np.int16)
    for t in range(1, n):
        delta_coef[t - 1] = np.clip(
            np.round(_dct_raw_frame(frames[t] - frames[t - 1])
                     / DELTA_QSTEP), -2048, 2047).astype(np.int16)
    before = _base_replica(base_coef, delta_coef)
    resid = frames - before
    bank = np.empty((n, H // 8, W // 8, 8, 8, 3), np.int8)
    energy = np.empty((n, H // 8, W // 8), np.float32)
    quad_t = np.empty((n, H // 8, W // 8, 2, 2, 3), np.int16)
    std_t = np.empty((n, H // 8, W // 8, 3), np.int16)
    for t in range(n):
        bank[t] = np.clip(np.round(_dct_raw_frame(resid[t]) / RESID_QSTEP),
                          -127, 127).astype(np.int8)
        energy[t] = (to_blocks(resid[t]) ** 2).mean(axis=(2, 3, 4))
        q, s = quad_means(np.clip(np.round(frames[t]), 0, 255)), \
            block_std(np.clip(np.round(frames[t]), 0, 255))
        quad_t[t] = np.round(q * 8).astype(np.int16)
        std_t[t] = np.round(s * 8).astype(np.int16)
    manifest = {
        "format": "uai-video-panels-thought/1", "provenance": provenance,
        "meta": meta, "declared_original_stored": False,
        "declared_detail": (
            f"panel0 DCT QDIV={BASE_QDIV} + coarse delta DCT "
            f"step={DELTA_QSTEP} + residual bank step={RESID_QSTEP} "
            "int8 + eye measurements (per-panel S_t, displacement, "
            "quad means, block std, doubt energy); measured at intake"),
        "base_qdiv": BASE_QDIV, "delta_qstep": DELTA_QSTEP,
        "resid_qstep": RESID_QSTEP,
        "blocks": [H // 8, W // 8], "n_frames": int(n),
        "original_hash": _hash(frames.astype(np.uint8).tobytes()),
        "external_intelligence": False,
        "learning": "LOCKED until owner-eye PASS on all video fields",
    }
    with zipfile.ZipFile(out_uai, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest))
        z.writestr("st.json", json.dumps({"panels": st,
                                          "displacement": disp}))
        _save(z, "base_coef.npy", base_coef)
        _save(z, "delta_coef.npy", delta_coef)
        _save(z, "residual_bank.npy", bank)
        _save(z, "quad_target.npy", quad_t)
        _save(z, "std_target.npy", std_t)
        _save(z, "doubt_energy.npy", energy)
        _save(z, "block_motion_target.npy",
              np.round(block_motion * 8).astype(np.int16))
    manifest["uai_bytes"] = os.path.getsize(out_uai)
    return manifest


def _load_v1(path):
    with zipfile.ZipFile(path) as z:
        m = json.loads(z.read("manifest.json"))
        st = json.loads(z.read("st.json"))
        parts = {k: _load(z, k + ".npy") for k in
                 ("base_coef", "delta_coef", "residual_bank",
                  "quad_target", "std_target", "doubt_energy",
                  "block_motion_target")}
    return m, st, parts


# ---------------- verifier (panel + temporal, no original) ----------------
def verifier(replica, quad_t, std_t, motion_t):
    n = len(replica)
    per_block = np.zeros(quad_t.shape[:3], np.float32)
    quad_mis = std_mis = 0.0
    for t in range(n):
        rc = np.clip(np.round(replica[t]), 0, 255)
        q, s = quad_means(rc), block_std(rc)
        dq = np.abs(q - quad_t[t].astype(float) / 8)
        ds = np.abs(s - std_t[t].astype(float) / 8)
        quad_mis += dq.mean(); std_mis += ds.mean()
        per_block[t] = dq.mean(axis=(2, 3, 4)) + ds.mean(axis=2)
    quad_mis /= n; std_mis /= n
    if n > 1:
        d = np.abs(np.diff(np.clip(replica, 0, 255), axis=0))
        nbh, nbw = quad_t.shape[1], quad_t.shape[2]
        blk = d.reshape(n - 1, nbh, 8, nbw, 8, 3).mean(axis=(2, 4, 5))
        dm = np.abs(blk - motion_t.astype(float) / 8)
        temporal_mis = float(dm.mean())
        # spread transition mismatch onto both neighbouring panels
        per_block[:-1] += dm; per_block[1:] += dm
    else:
        temporal_mis = 0.0
    score = (quad_mis + std_mis + temporal_mis) / 3
    return {"score": round(float(score), 6),
            "quad_mismatch": round(float(quad_mis), 6),
            "std_mismatch": round(float(std_mis), 6),
            "temporal_displacement_mismatch": round(temporal_mis, 6)}, \
        per_block


# ---------------- thought loop ----------------
def thought_loop(v1_path, original_path=None):
    if original_path is not None:
        raise PermissionError(
            "thought loop refuses original access after intake")
    m, st, p = _load_v1(v1_path)
    replica = _base_replica(p["base_coef"], p["delta_coef"])
    before_frames = replica.copy()
    energy = p["doubt_energy"].astype(float)
    selected = np.zeros(energy.shape, bool)
    tranche = max(1, int(round(energy.size * TRANCHE_FRAC)))
    log = []
    cur, per_block = verifier(replica, p["quad_target"], p["std_target"],
                              p["block_motion_target"])
    log.append({"iter": 0, "phase": "eye_replica_before_thought",
                "verifier": cur, "selected_frac": 0.0})
    stall, stop = 0, "max_iters"
    for it in range(1, MAX_ITERS + 1):
        if cur["score"] < STOP_SCORE:
            stop = f"verifier score {cur['score']} < {STOP_SCORE}"
            break
        if selected.all():
            stop = "all panel-blocks corrected"
            break
        doubt = np.where(selected, -np.inf, energy * (1.0 + per_block))
        order = np.argsort(doubt.ravel())[::-1]
        take = [i for i in order[:tranche]
                if np.isfinite(doubt.ravel()[i])]
        new_sel = np.zeros(energy.shape, bool)
        new_sel.ravel()[take] = True
        selected |= new_sel
        for t in range(len(replica)):
            if new_sel[t].any():
                coef = (p["residual_bank"][t].astype(np.float32)
                        * RESID_QSTEP * new_sel[t][:, :, None, None, None])
                replica[t] += _idct_raw_frame(coef)
        after, per_block = verifier(replica, p["quad_target"],
                                    p["std_target"],
                                    p["block_motion_target"])
        rel = (cur["score"] - after["score"]) / max(cur["score"], 1e-9)
        log.append({"iter": it,
                    "doubt_mean_selected_energy": round(
                        float(energy[new_sel].mean()), 4),
                    "direction_tranche_panel_blocks": int(new_sel.sum()),
                    "selected_frac": round(float(selected.mean()), 4),
                    "verifier_before": cur, "verifier_after": after,
                    "rel_improvement": round(float(rel), 6)})
        stall = stall + 1 if rel < STOP_REL_IMPROVE else 0
        cur = after
        if stall >= 2:
            stop = "improvement <1% x2; diff stopped improving"
            break
    ow, oh = m["meta"]["orig_size"]
    return {"replica_before": before_frames[:, :oh, :ow],
            "replica_after": replica[:, :oh, :ow],
            "selected": selected, "log": log, "stop_reason": stop,
            "manifest": m, "st": st}


def write_v2(v1_path, loop, out_uai):
    m, st, p = _load_v1(v1_path)
    sel = loop["selected"]
    idx = np.argwhere(sel).astype(np.int32)
    m2 = dict(m); m2["format"] = "uai-video-panels-thought/2"
    m2["thought"] = {"organs": ["eye", "doubt", "direction",
                                "mathematics", "verifier"],
                     "external_intelligence_in_loop": False,
                     "original_accessed_in_loop": False,
                     "stop_reason": loop["stop_reason"],
                     "selected_frac": round(float(sel.mean()), 4),
                     "log": loop["log"]}
    with zipfile.ZipFile(out_uai, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(m2))
        z.writestr("st.json", json.dumps(st))
        _save(z, "base_coef.npy", p["base_coef"])
        _save(z, "delta_coef.npy", p["delta_coef"])
        _save(z, "residual_selected_idx.npy", idx)
        _save(z, "residual_selected_coef.npy",
              p["residual_bank"][sel])
        _save(z, "quad_target.npy", p["quad_target"])
        _save(z, "std_target.npy", p["std_target"])
        _save(z, "block_motion_target.npy", p["block_motion_target"])
    m2["uai_bytes"] = os.path.getsize(out_uai)
    return m2


def reconstruct_v2(uai_path, original_path=None):
    if original_path is not None:
        raise PermissionError("NPC verifier: reconstruction refuses "
                              "original access")
    with zipfile.ZipFile(uai_path) as z:
        m = json.loads(z.read("manifest.json"))
        st = json.loads(z.read("st.json"))
        base = _load(z, "base_coef.npy"); delta = _load(z, "delta_coef.npy")
        idx = _load(z, "residual_selected_idx.npy")
        coef_sel = _load(z, "residual_selected_coef.npy")
    replica = _base_replica(base, delta)
    nbh, nbw = m["blocks"]
    for t in range(len(replica)):
        rows = idx[idx[:, 0] == t]
        if len(rows):
            bank = np.zeros((nbh, nbw, 8, 8, 3), np.float32)
            bank[rows[:, 1], rows[:, 2]] = \
                coef_sel[idx[:, 0] == t].astype(np.float32)
            replica[t] += _idct_raw_frame(bank * m["resid_qstep"])
    ow, oh = m["meta"]["orig_size"]
    return replica[:, :oh, :ow], m, st


def audit_no_original(uai_path, frames):
    orig = {_hash(frames.astype(np.uint8).tobytes())}
    bad = []
    with zipfile.ZipFile(uai_path) as z:
        for name in z.namelist():
            if _hash(z.read(name)) in orig:
                bad.append(name)
    return {"stored_original_entries": bad, "pass": not bad,
            "declared_original_stored": False}


# ---------------- verdict / learning lock ----------------
def verdict_template(provenance="owner_video"):
    return {"provenance": provenance, "judge": "owner_actual_eyes",
            "fields": {f: "UNJUDGED" for f in VERDICT_FIELDS},
            "notes": "", "learning_unlocked": False}


def learning_unlocked(verdict):
    return bool(verdict) and all(
        verdict.get("fields", {}).get(f) == "PASS"
        for f in VERDICT_FIELDS)


def learn(verdict=None, *a, **k):
    if not learning_unlocked(verdict):
        raise PermissionError(
            "LEARNING LOCKED (video): owner-eye PASS on "
            "identity/motion/timing/acting/secondary/world/no-loss "
            "required first. Single-panel PASS unlocks that panel only.")
    return "video learning unlocked by owner pass (no learner in harness)"


def deep_numbers(original, replica):
    d = np.abs(original.astype(float) - replica.astype(float))
    mae = float(d.mean()); mse = float((d ** 2).mean())
    per_frame = d.mean(axis=(1, 2, 3))
    # temporal: spacing (frame-diff MAE) original vs replica
    so = np.abs(np.diff(original.astype(float), axis=0)).mean(axis=(1, 2, 3))
    sr = np.abs(np.diff(np.clip(replica, 0, 255), axis=0)).mean(axis=(1, 2, 3))
    return {
        "mae": round(mae, 4),
        "mae_per_channel": [round(float(d[:, :, :, c].mean()), 4)
                            for c in range(3)],
        "psnr_db": round(float(10 * np.log10(255 ** 2 / mse)), 3)
        if mse > 0 else None,
        "exact_pixel_frac": round(float((d.max(axis=3) == 0).mean()), 4),
        "pct_diff_le_1": round(float((d.max(axis=3) <= 1).mean()), 4),
        "pct_diff_gt_5": round(float((d.max(axis=3) > 5).mean()), 6),
        "max_diff": int(d.max()),
        "per_frame_mae_first_mid_last": [
            round(float(per_frame[0]), 4),
            round(float(per_frame[len(per_frame) // 2]), 4),
            round(float(per_frame[-1]), 4)],
        "per_frame_mae_max": round(float(per_frame.max()), 4),
        "spacing_original_median": round(float(np.median(so)), 4),
        "spacing_replica_median": round(float(np.median(sr)), 4),
        "spacing_abs_error_mean": round(float(np.abs(so - sr).mean()), 4),
        "spacing_corr": round(float(np.corrcoef(so, sr)[0, 1]), 4)
        if len(so) > 2 and so.std() > 0 and sr.std() > 0 else None,
    }

"""Race16 REPLICATION GATE: UAI as TinyTunes.
Owner provides video -> eye S_t -> .uai representation -> replica from
representation only -> owner actual eyes judge -> only then learning.
NPC verifier refuses original access during reconstruction.
"""
import hashlib, io, json, os, shutil, subprocess, tempfile, zipfile
import numpy as np
from PIL import Image
from ..race11.eye import block_flow, warp, region_masks, centroid, fg_mask, REGIONS

VERDICT_FIELDS = ["identity","motion","timing","acting","secondary","world","no_loss"]
BLOCK = 16

def _hash(b): return hashlib.sha256(b).hexdigest()

def intake(path, workdir=None, max_frames=600, size=240):
    """mp4/webm/gif/frames-dir -> (frames list float32, meta)."""
    if not os.path.exists(path): raise FileNotFoundError(path)
    frames, fps, kind = [], 24.0, None
    if os.path.isdir(path):
        kind = "frames_dir"
        files = sorted(f for f in os.listdir(path)
                       if f.lower().endswith((".png",".jpg",".jpeg",".webp")))
        if not files: raise ValueError("empty frames dir")
        for f in files[:max_frames]:
            frames.append(Image.open(os.path.join(path,f)).convert("RGB"))
    elif path.lower().endswith(".gif"):
        kind = "gif"; im = Image.open(path)
        fps = 1000.0 / im.info.get("duration", 42)
        try:
            while len(frames) < max_frames:
                frames.append(im.convert("RGB").copy()); im.seek(im.tell()+1)
        except EOFError: pass
    elif path.lower().endswith((".mp4",".webm",".mov",".mkv")):
        kind = "video"
        probe = subprocess.run(["ffprobe","-v","error","-select_streams","v:0",
            "-show_entries","stream=r_frame_rate","-of","csv=p=0",path],
            capture_output=True, text=True)
        try:
            n,d = probe.stdout.strip().split("/"); fps = float(n)/float(d)
        except Exception: fps = 24.0
        td = workdir or tempfile.mkdtemp(prefix="uai_intake_")
        os.makedirs(td, exist_ok=True)
        subprocess.run(["ffmpeg","-y","-v","error","-i",path,"-frames:v",
            str(max_frames), os.path.join(td,"%04d.png")], check=True)
        files = sorted(os.listdir(td))
        if not files: raise ValueError("video decoded to zero frames")
        frames = [Image.open(os.path.join(td,f)).convert("RGB") for f in files]
    else:
        raise ValueError(f"unsupported intake: {path}")
    if not frames: raise ValueError("zero frames")
    out = []
    for im in frames:
        im = im.resize((size,size)) if im.size != (size,size) else im
        out.append(np.asarray(im, dtype=np.float32))
    return out, {"kind":kind,"fps":fps,"n_frames":len(out),"size":size,
                 "source_name":os.path.basename(path.rstrip("/"))}

def eye_st(frames):
    recs = []
    prev = None
    for i,f in enumerate(frames):
        masks = region_masks(f); regs = {}
        for name in REGIONS:
            c,n = centroid(masks[name]); regs[name] = {"centroid":c,"pixels":n}
        fg = fg_mask(f); ys,xs = np.nonzero(fg)
        bbox = [int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())] if len(xs) else [0,0,0,0]
        spacing = float(np.abs(f-prev).mean()) if prev is not None else 0.0
        recs.append({"t":i,"regions":regs,"fg_area":int(fg.sum()),
                     "bbox":bbox,"spacing_mae":round(spacing,4)})
        prev = f
    return recs

def encode(frames, meta, out_uai, provenance="owner_video",
           keyframe_every=24, residual_thresh=14.0, key_thresh=7.0):
    """Eye extraction -> .uai. Only frame0 stored as image (declared
    reference). Motion = block flow fields. Correction = sparse
    quantized residual blocks (declared), never original frames."""
    H,W = frames[0].shape[:2]; nb = H//BLOCK
    flows = np.zeros((len(frames),nb,nb,2), dtype=np.int8)
    resid_idx, resid_val = [], []   # (frame,by,bx), quantized block/4 int8
    replica = frames[0].copy(); resid_bytes = 0
    for i in range(1,len(frames)):
        vecs = block_flow(frames[i-1], frames[i], BLOCK, 8)
        for v in vecs:
            flows[i, v["y"]//BLOCK, v["x"]//BLOCK] = (v["dx"], v["dy"])
        pred = warp(replica, vecs, BLOCK)
        err = frames[i] - pred
        thresh = key_thresh if i % keyframe_every == 0 else residual_thresh
        for by in range(nb):
            for bx in range(nb):
                blk = err[by*BLOCK:(by+1)*BLOCK, bx*BLOCK:(bx+1)*BLOCK]
                if np.abs(blk).mean() > thresh:
                    q = np.clip(np.round(blk/4), -127, 127).astype(np.int8)
                    resid_idx.append((i,by,bx)); resid_val.append(q)
                    resid_bytes += q.nbytes
        replica = apply_residuals(pred, i, resid_idx, resid_val)
    st = eye_st(frames)
    ref_buf = io.BytesIO(); Image.fromarray(frames[0].astype(np.uint8)).save(ref_buf,"PNG")
    manifest = {"format":"uai-replication/1","provenance":provenance,
        "meta":meta,"block":BLOCK,"keyframe_every":keyframe_every,
        "residual_thresh":residual_thresh,"key_thresh":key_thresh,
        "declared_reference":"reference.png = frame 0 only",
        "declared_residuals":f"{len(resid_idx)} sparse quantized blocks (err/4 int8)",
        "residual_raw_bytes":int(resid_bytes),
        "original_frame_hashes":[_hash(f.astype(np.uint8).tobytes()) for f in frames],
        "learning":"LOCKED until owner-eye PASS recorded"}
    with zipfile.ZipFile(out_uai,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("manifest.json", json.dumps(manifest))
        z.writestr("reference.png", ref_buf.getvalue())
        z.writestr("st.json", json.dumps(st))
        for name, arr in [("flows.npy",flows),
                          ("resid_idx.npy", np.array(resid_idx,dtype=np.int32).reshape(-1,3)),
                          ("resid_val.npy", np.array(resid_val,dtype=np.int8).reshape(-1,BLOCK,BLOCK,3) if resid_val else np.zeros((0,BLOCK,BLOCK,3),np.int8))]:
            b = io.BytesIO(); np.save(b,arr); z.writestr(name,b.getvalue())
    manifest["uai_bytes"] = os.path.getsize(out_uai)
    return manifest

def apply_residuals(pred, i, idx, val):
    out = pred.copy()
    for k,(fi,by,bx) in enumerate(idx):
        if fi == i:
            out[by*BLOCK:(by+1)*BLOCK, bx*BLOCK:(bx+1)*BLOCK] += val[k].astype(np.float32)*4
    return np.clip(out,0,255)

def reconstruct(uai_path, original_path=None, shuffle_seed=None):
    """NPC: representation only. Refuses original access."""
    if original_path is not None:
        raise PermissionError("NPC verifier: reconstruction refuses original access")
    with zipfile.ZipFile(uai_path) as z:
        manifest = json.loads(z.read("manifest.json"))
        ref = np.asarray(Image.open(io.BytesIO(z.read("reference.png"))).convert("RGB"),dtype=np.float32)
        flows = np.load(io.BytesIO(z.read("flows.npy")))
        ridx = np.load(io.BytesIO(z.read("resid_idx.npy")))
        rval = np.load(io.BytesIO(z.read("resid_val.npy")))
    n, nb = flows.shape[0], flows.shape[1]
    order = list(range(n))
    if shuffle_seed is not None:
        rng = np.random.default_rng(shuffle_seed)
        order = [0]+list(rng.permutation(range(1,n)))
    frames = [ref.copy()]; cur = ref.copy()
    resid_by_frame = {}
    for k,(fi,by,bx) in enumerate(ridx): resid_by_frame.setdefault(int(fi),[]).append(k)
    for i in range(1,n):
        src = order[i]
        vecs = [{"x":bx*BLOCK+BLOCK//2,"y":by*BLOCK+BLOCK//2,
                 "dx":int(flows[src,by,bx,0]),"dy":int(flows[src,by,bx,1])}
                for by in range(nb) for bx in range(nb)
                if flows[src,by,bx].any()]
        cur = warp(cur, vecs, BLOCK)
        for k in resid_by_frame.get(src,[]):
            fi,by,bx = ridx[k]
            cur[by*BLOCK:(by+1)*BLOCK, bx*BLOCK:(bx+1)*BLOCK] += rval[k].astype(np.float32)*4
        cur = np.clip(cur,0,255); frames.append(cur.copy())
    return frames, manifest

def audit_no_original_frames(uai_path, frames):
    """No stored entry equals any original frame except declared frame0."""
    orig_png_hashes = set()
    for f in frames[1:]:
        b = io.BytesIO(); Image.fromarray(f.astype(np.uint8)).save(b,"PNG")
        orig_png_hashes.add(_hash(b.getvalue()))
        orig_png_hashes.add(_hash(f.astype(np.uint8).tobytes()))
    bad = []
    with zipfile.ZipFile(uai_path) as z:
        for name in z.namelist():
            if name == "reference.png": continue
            if _hash(z.read(name)) in orig_png_hashes: bad.append(name)
    return {"stored_original_frames_beyond_reference":bad,"pass":not bad}

def score(original, replica):
    mae = float(np.mean([np.abs(o-r).mean() for o,r in zip(original,replica)]))
    mse = float(np.mean([((o-r)**2).mean() for o,r in zip(original,replica)]))
    psnr = float(10*np.log10(255**2/mse)) if mse>0 else float("inf")
    copy_mae = float(np.mean([np.abs(o-original[0]).mean() for o in original]))
    return {"mae":round(mae,4),"psnr_db":round(psnr,3),"copy_first_mae":round(copy_mae,4)}

def verdict_template(provenance="owner_video"):
    return {"provenance":provenance,"judge":"owner_actual_eyes",
            "fields":{f:"UNJUDGED" for f in VERDICT_FIELDS},
            "notes":"","learning_unlocked":False}

def learning_unlocked(verdict):
    return bool(verdict) and all(verdict.get("fields",{}).get(f)=="PASS"
                                  for f in VERDICT_FIELDS)

def learn(verdict=None, *a, **k):
    if not learning_unlocked(verdict):
        raise PermissionError("LEARNING LOCKED: owner-eye PASS on all fields required first")
    return "learning unlocked by owner pass (no learner implemented in harness)"

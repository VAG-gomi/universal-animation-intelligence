"""Full avatar model practise run, protocol frozen before build."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "examples/construction_step6"))
from run import load_library, bars, semantic_signs
from uai.newborn.contracts import Unknown
from uai.newborn import construction as C, rig as R, avatar_model as A
OUT = os.path.dirname(os.path.abspath(__file__))
REF = os.path.expanduser("~/workspace/avatars/avatar-1797025422350540551-1.webp")
WORDS = ["hello", "walk", "bow", "dance", "sit"]
WRONG = {"hello": "bow", "walk": "hello", "bow": "walk"}
SERVING_LAYERS = {"hello": ["hand_screen_right"],
                  "walk": ["plaid_fragment"],
                  "bow": ["head_face_neck", "front_hair", "facial_features"]}
SERVING_BONE = {"hello": "wrist_r_region", "walk": "root", "bow": "head_region"}
RIG_TEAR = {"hello": 4.77, "walk": 3.72, "bow": 2.42}

def traj_ratios(a, b, axis):
    def exc(x): return float(x[:, axis].max() - x[:, axis].min())
    def spc(x): return float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum())
    return {"excursion_ratio": round(exc(b)/exc(a), 3) if exc(a) else 0,
            "spacing_ratio": round(spc(b)/spc(a), 3) if spc(a) else 0}

def cell_lab_fg(fg, masks, serving):
    lab = np.ones(225, int); fgc = np.zeros(225, bool)
    serv = np.logical_or.reduce([masks[n] for n in serving])
    for i in range(225):
        r, c = divmod(i, 15)
        cell_fg = fg[r*32:(r+1)*32, c*32:(c+1)*32]
        cell_sv = serv[r*32:(r+1)*32, c*32:(c+1)*32]
        fgc[i] = cell_fg.mean() > 0.2
        if cell_sv.mean() > 0.08:
            lab[i] = 0
    return lab, fgc

def field_stats(fields, fg):
    # cell mean field, tear p95/p99/max, foldover, area
    cell = fields.reshape(len(fields), 15, 32, 15, 32, 2).mean((2, 4))
    return R.field_melt(cell.reshape(len(fields), -1, 2),
                        fg.reshape(15, 32, 15, 32).mean((1, 3)).ravel() > 0.2), cell

def tear_extra(cell, fg):
    fgm = fg.reshape(15, 32, 15, 32).mean((1, 3)) > 0.2
    vals = []
    for t in range(len(cell)):
        f = cell[t]
        dy = np.linalg.norm(np.diff(f, axis=0), axis=2)
        dx = np.linalg.norm(np.diff(f, axis=1), axis=2)
        vals += [dy[fgm[:-1] & fgm[1:]].ravel(), dx[fgm[:, :-1] & fgm[:, 1:]].ravel()]
    v = np.concatenate(vals)
    return {"tear_p99_px": round(float(np.percentile(v, 99)), 2),
            "tear_max_px": round(float(v.max()), 2)}

def main():
    t0 = time.time()
    img, src_hash, src_size = A.load_reference(REF)
    fg, masks = A.segment(img)
    model = A.manifest(img, fg, masks, src_hash, src_size)
    json.dump(model, open(os.path.join(OUT, "model.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(OUT, "layer_masks.npz"),
                        fg=fg, **{n: masks[n] for n, _ in A.LAYERS})
    # rest recomposite + shuffled order control
    rest, rest_holes, _ = A.render(img, fg, masks,
                                  {n: np.zeros(2) for n, _ in A.LAYERS})
    recomposite_mad = float(np.median(np.abs(
        rest[fg].astype(int) - img[fg].astype(int))))
    # shuffled z: front hair first then back hair over it must differ
    import cv2
    shuffled = np.full_like(img, 255); covered = np.zeros_like(fg)
    for name, _ in reversed(A.LAYERS):
        sel = masks[name] & ~covered
        shuffled[sel] = img[sel]; covered |= masks[name]
    shuffled_diff = float(np.mean(np.abs(
        shuffled[fg].astype(int) - img[fg].astype(int))))
    library = load_library(); rng = np.random.default_rng(20261220)
    res = {"protocol": "docs/FULL_AVATAR_MODEL_PROTOCOL.md",
           "protocol_sha256": hashlib.sha256(open(os.path.join(
               ROOT, "docs/FULL_AVATAR_MODEL_PROTOCOL.md"), "rb").read()).hexdigest(),
           "model_hash": model["model_hash"],
           "claim_ceiling": "PASS-practise-model only; not full body/side/depth/acting/likeness/Step7",
           "material": "same burned sections, 0 fresh clusters",
           "model_bars": {
               "layers_accounted_10of10": len(model["layers"]) >= 10,
               "partition_overlap_0": model["partition_overlap_px"] == 0,
               "unassigned_0": model["unassigned_fg_px"] == 0,
               "recomposite_median_abs_diff_le_1": recomposite_mad <= 1,
               "recomposite_median_abs_diff": recomposite_mad,
               "rest_holes_px": int(rest_holes.sum()),
               "numeric_depth_values": 0,
               "invented_pixels": 0,
               "shuffled_order_mean_abs_diff": round(shuffled_diff, 3),
               "shuffled_order_fails_recomposite": shuffled_diff > 1,
               "layer_areas": {l["name"]: l["area_px"] for l in model["layers"]}},
           "words": {}}
    built = {}
    for word in WORDS:
        packet = C.packet_for(word)
        if isinstance(packet, Unknown):
            res["words"][word] = {"abstain": True, "reason": packet.reason,
                                  "movement_frames_produced": 0}; continue
        plan = C.build_plan(word, packet)
        chunk, sel = C.select_section(word, library)
        family = "wave" if word == "hello" else word
        pos, root = library[sel["clip"]]; s = sel["start_frame_15fps"]
        rig = R.keyframe_section(family, pos[s:s+C.T], root[s:s+C.T],
                                 {**plan, "word": family})
        built[word] = (chunk, sel, rig, plan)
        res["words"][word] = {"abstain": False, "selection": sel,
                              "plan_hash": plan["plan_hash"],
                              "constraint_report": rig["constraint_report"]}
    frames_by = {}
    for word, (chunk, sel, rig, plan) in built.items():
        lab, fgc = cell_lab_fg(fg, masks, SERVING_LAYERS[word])
        intended_bone = R.bone_disp(rig, SERVING_BONE[word])
        # A = recorded serving joint path (same joint as B by construction
        # of adapter; reported, B/A from rig stages known)
        arms = {"true": rig}
        if WRONG[word] in built: arms["wrong"] = built[WRONG[word]][2]
        perm = np.concatenate([[0], rng.permutation(np.arange(1, C.T))])
        sh = json.loads(json.dumps(rig)); sh["keyframes"] = [rig["keyframes"][i] for i in perm]
        arms["shuffled_time"] = sh
        fz = json.loads(json.dumps(rig))
        for f in fz["keyframes"]:
            for b in f.values(): b["disp_px"] = [0.0, 0.0]
        arms["freeze"] = fz
        entry = res["words"][word]; entry["arms"] = {}; frames_by[word] = {}
        # intended path for measurer: serving bone traj as (T,1,2)
        intended = intended_bone[:, None, :]
        for arm, r in arms.items():
            frames, holes, fields, disps = A.render_sequence(img, fg, masks, r)
            frames_by[word][arm] = frames
            m = C.measure(frames, lab, fgc, intended, (0,), C.AXIS[word],
                          warp_path=np.repeat(intended, 2, axis=1))
            melt, cell = field_stats(fields, fg)
            m.update(melt); m.update(tear_extra(cell, fg))
            m["hole_px_mean"] = round(float(np.mean([h.sum() for h in holes])), 1)
            m["hole_px_max"] = int(max(h.sum() for h in holes))
            m["filled_hole_pixels"] = 0
            b = bars(m)
            b["M_background_le_0.5px"] = m["background_flow_median_px"] <= 0.5
            b["M_area_p95_le_0.25"] = m["area_distortion_p95_abs_logdet"] <= 0.25
            b["M_tear_le_rig_baseline"] = m["tear_p95_px"] <= RIG_TEAR[word]
            b["M_tear_p99_le_12"] = m["tear_p99_px"] <= 12
            entry["arms"][arm] = {"measure": m, "bars": b,
                                  "joint_pass": bool(all(b.values()))}
        # stages: B bone, C serving layer field mean over serving mask
        frames, holes, fields, disps = A.render_sequence(img, fg, masks, rig)
        serv = np.logical_or.reduce([masks[n] for n in SERVING_LAYERS[word]])
        Cc = np.array([fields[t][serv].mean(0) for t in range(C.T)])
        D = np.array(entry["arms"]["true"]["measure"]["measured_serving_traj_px"])
        ax = C.AXIS[word]
        entry["stages"] = {"C_over_B": traj_ratios(intended_bone, Cc, ax),
                           "D_over_B": traj_ratios(intended_bone, D, ax),
                           "rig_flat_C_over_B_spacing": {"hello": 0.593, "walk": 1.075, "bow": 0.732}[word]}
        st = entry["stages"]
        entry["stage_bars"] = {
            "C_B_exc_ge_0.85": st["C_over_B"]["excursion_ratio"] >= 0.85,
            "C_B_spc_ge_0.85": st["C_over_B"]["spacing_ratio"] >= 0.85}
        entry["semantic_signs_measured"] = semantic_signs(
            word, entry["arms"]["true"]["measure"])
        controls_fail = all(not entry["arms"][a]["joint_pass"]
                            for a in ("wrong", "shuffled_time", "freeze"))
        entry["controls_joint_fail"] = controls_fail
        model_ok = all(v for k, v in res["model_bars"].items()
                       if isinstance(v, bool))
        entry["verdict_word"] = ("PASS-practise-model" if model_ok and
            entry["arms"]["true"]["joint_pass"] and
            all(entry["stage_bars"].values()) and controls_fail
            else "FAIL kept (culprit in bars/stages)")
    res["headline"] = "; ".join(
        f"{w} {res['words'][w].get('verdict_word', 'ABSTAIN')}"
        for w in WORDS) + "; eye UNJUDGED; likeness UNKNOWN; side/depth UNKNOWN"
    res["runtime_s"] = round(time.time() - t0, 1)
    make_sheets(img, fg, masks, model)
    make_video(img, frames_by, res)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    print(json.dumps(res["model_bars"], indent=1))
    for w in WORDS:
        e = res["words"][w]
        if e["abstain"]: print(w, "ABSTAIN"); continue
        m = e["arms"]["true"]["measure"]
        print(w, e["selection"]["clip"], "cos", m["step_cosine"],
              "exc", m["excursion_ratio"], "spc", m["spacing_ratio"],
              "tear", m["tear_p95_px"], m["tear_p99_px"],
              "holes", m["hole_px_mean"], "stages", e["stages"],
              e["verdict_word"], "controls_fail", e["controls_joint_fail"],
              "failed_bars", [k for k, v in e["arms"]["true"]["bars"].items() if not v])
    print(res["headline"])

def make_sheets(img, fg, masks, model):
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    except Exception: font = ImageFont.load_default()
    names = [n for n, _ in A.LAYERS]
    W, H, T = 960, 1440, 240
    canvas = np.full((H, W, 3), 255, np.uint8)
    tiles = [("reference", img)]
    for n in names:
        tile = np.full_like(img, 255); tile[masks[n]] = img[masks[n]]
        tiles.append((n, tile))
    # ordinal z / side UNKNOWN diagram tile (schematic, not a side render)
    diag = np.full_like(img, 240)
    im = Image.fromarray(diag); d = ImageDraw.Draw(im)
    d.text((20, 20), "SIDE: UNKNOWN", fill=(200, 0, 0), font=font)
    d.text((20, 55), "BACK: UNKNOWN", fill=(200, 0, 0), font=font)
    d.text((20, 90), "DEPTH: null", fill=(200, 0, 0), font=font)
    d.text((20, 140), "z-order only:", fill=(0, 0, 0), font=font)
    for i, n in enumerate(names):
        d.text((20, 175 + i * 24), f"{i} {n}", fill=(0, 0, 0), font=font)
    tiles.append(("side_depth_UNKNOWN", np.array(im)))
    # joints tile
    jt = img.copy(); im = Image.fromarray(jt); d = ImageDraw.Draw(im)
    for k, (x, y, st, u) in A.PIVOTS.items():
        d.ellipse([x-6, y-6, x+6, y+6], outline=(255, 0, 0), width=3)
        d.text((x+8, y-8), k, fill=(255, 0, 0), font=font)
    tiles.append(("joint_pivots_INFERRED", np.array(im)))
    for i, (label, tile) in enumerate(tiles[:16]):
        r, c = divmod(i, 4)
        canvas[r*T:(r+1)*T, c*T:(c+1)*T] = np.array(
            Image.fromarray(tile).resize((T, T)))
        im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
        d.rectangle([c*T, r*T, c*T+238, r*T+26], fill=(0, 0, 0))
        d.text((c*T+6, r*T+3), label[:28], fill=(255, 255, 0), font=font)
        canvas = np.array(im)
    Image.fromarray(canvas).save(os.path.join(OUT, "layer_sheet.png"))

def make_video(img, frames_by, res):
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except Exception: font = ImageFont.load_default()
    W, H, TILE = 960, 1200, 240; seq = []
    card = np.zeros((H, W, 3), np.uint8); im = Image.fromarray(card)
    d = ImageDraw.Draw(im)
    lines = ["Full avatar model", "Layered volumes from", "reference pixels only.",
             "Side/depth UNKNOWN.", "Holes never filled.",
             "Not acting. Eye UNJUDGED.", "", "hello | walk | bow rows",
             "true wrong shuffled freeze"]
    for i, ln in enumerate(lines): d.text((30, 60+i*44), ln, fill=(255,)*3, font=font)
    seq += [np.array(im)] * 20
    sheet = np.array(Image.open(os.path.join(OUT, "layer_sheet.png")).resize((W, H)))
    seq += [sheet] * 30
    for rep in range(2):
        for t in range(C.T):
            canvas = np.full((H, W, 3), 255, np.uint8)
            for r, word in enumerate(["hello", "walk", "bow"]):
                for c, arm in enumerate(["true", "wrong", "shuffled_time", "freeze"]):
                    tile = np.array(Image.fromarray(
                        frames_by[word][arm][t]).resize((TILE, TILE)))
                    canvas[r*TILE:(r+1)*TILE, c*TILE:(c+1)*TILE] = tile
            canvas[720:960, :480] = np.array(Image.fromarray(img).resize((480, 240)))
            im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
            for r, word in enumerate(["hello", "walk", "bow"]):
                d.rectangle([0, r*TILE, 130, r*TILE+34], fill=(0, 0, 0))
                d.text((8, r*TILE+4), word, fill=(255, 255, 0), font=font)
            d.text((8, 730), "reference", fill=(255, 0, 0), font=font)
            seq.append(np.array(im))
    path = os.path.join(OUT, "full_avatar_model.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", "10", "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", path],
                         stdin=subprocess.Popen if False else subprocess.PIPE,
                         stderr=subprocess.DEVNULL)
    for f in seq: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); res["video"] = os.path.basename(path)

if __name__ == "__main__":
    main()

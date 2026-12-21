"""Rig template practise run. Same burned sections as Step6.
Plan BEFORE selection (causal), rig keyframes, smooth skinning,
stage A/B/C/D ratios, controls, dance/sit abstain, video."""
import hashlib, json, os, subprocess, sys, time
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "examples/construction_step6"))
from run import load_library, rig_and_seed, bars, semantic_signs
from uai.newborn.contracts import Unknown
from uai.newborn import construction as C, rig as R
OUT = os.path.dirname(os.path.abspath(__file__))
WORDS = ["hello", "wave", "walk", "bow", "dance", "sit"]
WRONG = {"hello": "bow", "wave": "bow", "bow": "walk", "walk": "wave"}
SERVING_BONE = {"hello": ["wrist_r_region"], "wave": ["wrist_r_region"],
                "bow": ["head_region"],
                "walk": ["lower_l_region", "lower_r_region"]}

def traj_ratios(a, b, axis):
    def exc(x): return float(x[:, axis].max() - x[:, axis].min())
    def spc(x): return float(np.linalg.norm(np.diff(x, axis=0), axis=1).sum())
    return {"excursion_ratio": round(exc(b) / exc(a), 3) if exc(a) else 0,
            "spacing_ratio": round(spc(b) / spc(a), 3) if spc(a) else 0}

def calibration(seed, lab, fg):
    import cv2
    out = {}
    for k in (2, 4, 8, 16):
        shifted = cv2.warpAffine(seed, np.float32([[1, 0, k], [0, 1, 0]]),
                                 (480, 480), borderMode=cv2.BORDER_REPLICATE)
        flow = cv2.calcOpticalFlowFarneback(
            cv2.cvtColor(seed, cv2.COLOR_RGB2GRAY),
            cv2.cvtColor(shifted, cv2.COLOR_RGB2GRAY),
            None, 0.5, 3, 21, 3, 5, 1.2, 0)
        cell = flow.reshape(15, 32, 15, 32, 2).mean((1, 3)).reshape(-1, 2)
        rec = float(np.median(cell[fg], axis=0)[0])
        out[str(k)] = {"recovered_px": round(rec, 3),
                       "recovery": round(rec / k, 3)}
    out["pass_0.90_1.10"] = all(0.90 <= v["recovery"] <= 1.10
                                for v in out.values() if isinstance(v, dict))
    return out

def main():
    t0 = time.time(); seed, lab, fg, centroids = rig_and_seed()
    library = load_library(); rng = np.random.default_rng(20261220)
    tmpl = R.template()
    json.dump(tmpl, open(os.path.join(OUT, "template.json"), "w"), indent=1)
    res = {"protocol": "docs/RIG_TEMPLATE_PROTOCOL.md",
           "protocol_sha256": hashlib.sha256(open(os.path.join(
               ROOT, "docs/RIG_TEMPLATE_PROTOCOL.md"), "rb").read()).hexdigest(),
           "template_hash": tmpl["template_hash"],
           "claim_ceiling": "PASS-practise only; not acting/likeness/fresh/Step7",
           "material": "same burned Step6 sections, 0 fresh clusters",
           "calibration": calibration(seed, lab, fg), "words": {}}
    # causal order: packet -> plan -> select -> rig -> warp
    built = {}
    for word in WORDS:
        packet = C.packet_for(word)
        if isinstance(packet, Unknown):
            res["words"][word] = {"abstain": True, "reason": packet.reason,
                                  "movement_frames_produced": 0}
            continue
        plan = C.build_plan(word, packet)  # before selection, no chunk yet
        chunk, sel = C.select_section(word, library)
        if isinstance(chunk, Unknown):
            res["words"][word] = {"abstain": True, "reason": chunk.reason}
            continue
        pos, root = library[sel["clip"]]
        s = sel["start_frame_15fps"]
        family = "wave" if word == "hello" else word
        rig = R.keyframe_section(family, pos[s:s+C.T], root[s:s+C.T],
                                 {**plan, "word": family})
        # counterfactuals: wrong-word plan / no plan must abstain
        cf_wrong = R.keyframe_section(family, pos[s:s+C.T], root[s:s+C.T],
                                      {**plan, "word": "bow" if family != "bow" else "walk"})
        cf_none = R.keyframe_section(family, pos[s:s+C.T], root[s:s+C.T], None)
        built[word] = (chunk, sel, rig, plan)
        res["words"][word] = {
            "abstain": False, "selection": sel,
            "plan_before_selection": True, "plan_hash": plan["plan_hash"],
            "causation_counterfactuals": {
                "wrong_word_plan_abstains": isinstance(cf_wrong, Unknown),
                "no_plan_abstains": isinstance(cf_none, Unknown)},
            "constraint_report": rig["constraint_report"],
            "keyframes": len(rig["keyframes"]),
            "keyframe_source_frames": [f["root"]["source_frame"]
                                       for f in rig["keyframes"]]}
    frames_by = {}
    for word, (chunk, sel, rig, plan) in built.items():
        family = "wave" if word == "hello" else word
        intended = chunk.path
        arms = {"true": rig}
        if WRONG[word] in built:
            arms["wrong"] = built[WRONG[word]][2]
        perm = np.concatenate([[0], rng.permutation(np.arange(1, C.T))])
        sh = json.loads(json.dumps(rig))
        sh["keyframes"] = [rig["keyframes"][i] for i in perm]
        arms["shuffled_time"] = sh
        fz = json.loads(json.dumps(rig))
        for f in fz["keyframes"]:
            for b in f.values(): b["disp_px"] = [0.0, 0.0]
        arms["freeze"] = fz
        entry = res["words"][word]; entry["arms"] = {}; frames_by[word] = {}
        for arm, r in arms.items():
            frames, cell_fields, Wc = R.warp_rig(seed, r)
            frames_by[word][arm] = frames
            m = C.measure(frames, lab, fg, intended, C.SERVING_PARTS[word],
                          C.AXIS[word], warp_path=chunk.path)
            m.update(R.field_melt(cell_fields, fg))  # rig field, not old
            b = bars(m)
            # protocol stricter bg/area
            b["M_background_le_0.5px"] = m["background_flow_median_px"] <= 0.5
            b["M_area_p95_le_0.25"] = m["area_distortion_p95_abs_logdet"] <= 0.25
            entry["arms"][arm] = {"measure": m, "bars": b,
                                  "joint_pass": bool(all(b.values()))}
        # stage A/B/C/D
        A = intended[:, list(C.SERVING_PARTS[word])].mean(1)
        B = np.mean([R.bone_disp(rig, bn) for bn in SERVING_BONE[word]], 0)
        frames, cell_fields, Wc = R.warp_rig(seed, rig)
        mserv = fg & np.isin(lab, list(C.SERVING_PARTS[word]))
        Cc = cell_fields[:, mserv].mean(1)
        D = np.array(entry["arms"]["true"]["measure"]["measured_serving_traj_px"])
        ax = C.AXIS[word]
        entry["stages"] = {"B_over_A": traj_ratios(A, B, ax),
                           "C_over_B": traj_ratios(B, Cc, ax),
                           "D_over_C": traj_ratios(Cc, D, ax),
                           "D_over_A": traj_ratios(A, D, ax),
                           "weight_sum_max_err": float(np.abs(Wc.sum(1)-1).max())}
        st = entry["stages"]
        entry["stage_bars"] = {
            "B_A_exc_0.90_1.10": 0.90 <= st["B_over_A"]["excursion_ratio"] <= 1.10,
            "B_A_spc_0.90_1.10": 0.90 <= st["B_over_A"]["spacing_ratio"] <= 1.10,
            "C_B_exc_ge_0.85": st["C_over_B"]["excursion_ratio"] >= 0.85,
            "C_B_spc_ge_0.85": st["C_over_B"]["spacing_ratio"] >= 0.85,
            "bone_length_le_2pct": rig["constraint_report"]["bone_length_change_max_frac"] <= 0.02,
            "weights_sum_1": st["weight_sum_max_err"] <= 1e-6,
            "keyframes_30_30": len(rig["keyframes"]) == 30,
            "calibration_pass": res["calibration"]["pass_0.90_1.10"]}
        entry["semantic_signs_measured"] = semantic_signs(
            word, entry["arms"]["true"]["measure"])
        controls_fail = all(not entry["arms"][a]["joint_pass"]
                            for a in ("wrong", "shuffled_time", "freeze")
                            if a in entry["arms"])
        entry["controls_joint_fail"] = controls_fail
        entry["verdict_word"] = ("PASS-practise" if
            entry["arms"]["true"]["joint_pass"] and
            all(entry["stage_bars"].values()) and controls_fail
            else "FAIL kept (culprit stage in stages)")
    answered = [w for w in WORDS if not res["words"][w]["abstain"]]
    res["headline"] = ("; ".join(f"{w} {res['words'][w]['verdict_word']}"
                                 for w in answered)
                       + "; dance/sit abstain; eye UNJUDGED; likeness UNKNOWN")
    res["runtime_s"] = round(time.time() - t0, 1)
    make_video(seed, frames_by, built, res)
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)
    for w in WORDS:
        e = res["words"][w]
        if e["abstain"]: print(w, "ABSTAIN")
        else:
            m = e["arms"]["true"]["measure"]
            print(w, e["selection"]["clip"], "cos", m["step_cosine"],
                  "exc", m["excursion_ratio"], "spc", m["spacing_ratio"],
                  "tear", m["tear_p95_px"], "stages", e["stages"],
                  e["verdict_word"], "controls_fail", e["controls_joint_fail"])
    print("calibration", res["calibration"]); print(res["headline"])

def make_video(seed, frames_by, built, res):
    from PIL import Image, ImageDraw, ImageFont
    try: font = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    except Exception: font = ImageFont.load_default()
    W, H, TILE = 960, 1200, 240; seq = []
    card = np.zeros((H, W, 3), np.uint8)
    im = Image.fromarray(card); d = ImageDraw.Draw(im)
    lines = ["Rig template (Blender-style)", "", "Bones + constraints +",
             "keyframes + smooth weights.", "Same burned sections.",
             "Not acting. Likeness UNKNOWN.", "Owner eye UNJUDGED.", "",
             "Grid: rig | wrong | shuffled | freeze", "Then bones overlay."]
    for i, ln in enumerate(lines): d.text((30, 60+i*44), ln, fill=(255,)*3, font=font)
    seq += [np.array(im)] * 20
    for rep in range(2):
        for t in range(C.T):
            canvas = np.zeros((H, W, 3), np.uint8)
            for r, word in enumerate(["hello", "walk", "bow"]):
                for c, arm in enumerate(["true", "wrong", "shuffled_time", "freeze"]):
                    fr = frames_by[word][arm][t]
                    tile = np.array(Image.fromarray(fr).resize((TILE, TILE)))
                    canvas[r*TILE:(r+1)*TILE, c*TILE:(c+1)*TILE] = tile
            canvas[720:960, :480] = np.array(Image.fromarray(seed).resize((480, 240)))
            im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
            for r, word in enumerate(["hello", "walk", "bow"]):
                d.text((8, r*TILE+8), word, fill=(255, 255, 0), font=font)
            d.text((8, 730), "seed", fill=(255, 255, 0), font=font)
            seq.append(np.array(im))
    # bones overlay hello/walk/bow
    for t in range(C.T):
        canvas = np.zeros((H, W, 3), np.uint8)
        for c, word in enumerate(["hello", "walk", "bow"]):
            fr = frames_by[word]["true"][t].copy()
            im = Image.fromarray(fr); d = ImageDraw.Draw(im)
            rig = built[word][2]
            for b in R.ORDER:
                head = rig["keyframes"][t][b]["head"]
                parent = R.BONES[b][0]
                if parent:
                    ph = rig["keyframes"][t][parent]["head"]
                    d.line([ph[0], ph[1], head[0], head[1]], fill=(0, 255, 255), width=4)
                d.ellipse([head[0]-6, head[1]-6, head[0]+6, head[1]+6], fill=(255, 0, 0))
            tile = np.array(im.resize((320, 320)))
            canvas[100:420, c*320:(c+1)*320] = tile
            d2 = ImageDraw.Draw(Image.fromarray(canvas))
        im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
        for c, word in enumerate(["hello", "walk", "bow"]):
            d.text((c*320+8, 60), word + " bones", fill=(255, 255, 0), font=font)
        seq.append(np.array(im))
    path = os.path.join(OUT, "rig_template.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", "10", "-i", "-",
                          "-c:v", "libx264", "-pix_fmt", "yuv420p", path],
                         stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    for f in seq: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    res["video"] = os.path.basename(path)

if __name__ == "__main__":
    main()

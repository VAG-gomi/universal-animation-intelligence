"""Step 6 construction v0: practise/burned material only.

word -> owner packet -> executive plan (nodes+chunk hash) ->
labelled mocap section selector -> frozen joint->rig adapter ->
warp_servant(seed panel own pixels) -> pixel measurer + controls
(wrong word / shuffled time / freeze) + dance/sit abstain.
Grid video + blind cut (owner eye UNJUDGED). No acting/likeness
claim. Run: PYTHONPATH=src ~/workspace/venvs/uai/bin/python \
  examples/construction_step6/run.py
"""
import hashlib, json, os, subprocess, sys, time
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__),
                                    "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from uai.race21.learn import LOOPS
from uai.race47.run import ANCHORS, CENTRES, K, assign, features, kmeans
from uai.newborn.contracts import Chunk, Unknown
from uai.newborn.core import warp_servant
from uai.newborn import construction as C

OUT = os.path.dirname(os.path.abspath(__file__))
WORDS = ["hello", "wave", "walk", "bow", "dance", "sit"]
WRONG = {"hello": "bow", "wave": "bow", "bow": "walk",
         "walk": "wave"}  # derangement; hello/wave never swapped
SEED = 20261220


def load_library():
    lib = {}
    z = np.load(os.path.join(
        ROOT, "examples/hello_bow_wave/sections_material.npz"))
    for clip in ("141_16", "113_27", "111_37", "111_02", "113_02"):
        lib[clip] = (z[clip + "__pos"].astype(np.float64),
                     z[clip + "__root"].astype(np.float64))
    z2 = np.load(os.path.join(
        ROOT, "examples/clean_data/practise_material.npz"))
    for clip, key in (("Neutral_FW", "100style__Neutral_FW"),
                      ("Waving_FW", "100style__Waving_FW")):
        lib[clip] = (z2[key + "__pos"].astype(np.float64),
                     z2[key + "__root"].astype(np.float64))
    return lib


def rig_and_seed():
    panels = {n: np.load(os.path.join(
        ROOT, "examples/race26", f"cache_panels_{n}.npy"),
        mmap_mode="r") for n in LOOPS}
    X = []
    for n in LOOPS:
        if n == "idle":
            continue
        for a in ANCHORS:
            feat, fg = features(np.array(panels[n][a + 2]))
            X.append(feat[fg])
    cents = kmeans(np.concatenate(X))
    seed = np.array(panels["idle"][2])
    feat, fg = features(seed)
    lab = assign(feat, fg, cents)
    part_centroids = {}
    for j in range(K):
        m = fg & (lab == j)
        part_centroids[j] = [round(float(v), 1) for v in
                             CENTRES[m].mean(0)] if m.any() else None
    return seed, lab, fg, part_centroids


def bars(m):
    """Protocol D/S/M bars, single practise trial per word."""
    return {
        "D_step_cosine_ge_0.70": m["step_cosine"] >= 0.70,
        "D_excursion_ratio_0.70_1.30":
            0.70 <= m["excursion_ratio"] <= 1.30,
        "S_spacing_ratio_0.80_1.25":
            0.80 <= m["spacing_ratio"] <= 1.25,
        "S_spacing_corr_ge_0.70": m["spacing_corr"] >= 0.70,
        "S_freeze_le_0.20": m["freeze_fraction"] <= 0.20,
        "S_overmove_le_0.10": m["overmove_fraction"] <= 0.10,
        "M_foldover_zero": m["foldover_fraction"] == 0,
        "M_area_p95_le_0.70":
            m["area_distortion_p95_abs_logdet"] <= 0.70,
        "M_max_disp_le_24px": m["max_disp_px"] <= 24.0,
        "M_tear_p95_le_8px": m["tear_p95_px"] <= 8.0,
        "M_background_le_1px":
            m["background_flow_median_px"] <= 1.0,
    }


def semantic_signs(word, m):
    """Trajectory signs from measured serving trajectory only."""
    traj = np.array(m["measured_serving_traj_px"])
    if word in ("wave", "hello"):
        x = traj[:, 0] - np.linspace(traj[0, 0], traj[-1, 0],
                                     len(traj))
        return {"measured_lateral_excursion_px":
                round(float(x.max() - x.min()), 2),
                "measured_direction_changes":
                int(np.sum(np.diff(np.sign(np.diff(x))) != 0))}
    if word == "bow":
        y = traj[:, 1]
        return {"measured_down_px": round(float(y.max() - y[0]), 2),
                "measured_return_px":
                round(float(y.max() - y[-1]), 2),
                "lowest_frame": int(y.argmax())}
    if word == "walk":
        return {"measured_travel_x_px":
                round(float(traj[-1, 0] - traj[0, 0]), 2),
                "measured_x_excursion_px":
                round(float(traj[:, 0].max() - traj[:, 0].min()), 2)}
    return {}


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    seed, lab, fg, part_centroids = rig_and_seed()
    library = load_library()
    rng = np.random.default_rng(SEED)
    results = {
        "step": "6 construction v0 (practise/burned only)",
        "protocol": "docs/CONSTRUCTION_STEP6_PROTOCOL.md",
        "protocol_sha256": hashlib.sha256(open(os.path.join(
            ROOT, "docs/CONSTRUCTION_STEP6_PROTOCOL.md"),
            "rb").read()).hexdigest(),
        "claim_ceiling": "plumbing connection on labelled "
            "practise/burned sections; NOT acting, NOT likeness "
            "(UNKNOWN), NOT fresh proof, NOT Step 7",
        "material": "0 fresh clusters for every word; "
            "bow MATERIAL-INSUFFICIENT for fresh claim",
        "adapter": {"px_per_height": C.PX_PER_HEIGHT,
                    "cap_px": 24.0, "frames": C.T,
                    "no_per_chunk_scaling": True,
                    "rig_joint_map": {str(i): C.RIG_JOINT[i]
                                      for i in range(K)},
                    "rig_part_centroids_px": part_centroids,
                    "seed_panel": "idle anchor0 frame2 480x480",
                    "seed_note": "waist-up panel: no legs visible; "
                    "walk legs cannot be seen, only lower-region "
                    "sway + travel. Wave seed hand is not raised; "
                    "recorded raise/side-side displacement is "
                    "applied to the right-side part region."},
        "words": {},
    }
    chunks, frames_by = {}, {}
    for word in WORDS:
        packet = C.packet_for(word)
        if isinstance(packet, Unknown):
            plan = C.build_plan(word, packet)
            results["words"][word] = {
                "packet": None, "abstain": True,
                "reason": packet.reason, "plan": plan,
                "movement_frames_produced": 0}
            continue
        chunk, sel = C.select_section(word, library)
        if isinstance(chunk, Unknown):
            results["words"][word] = {
                "packet": packet, "abstain": True,
                "reason": chunk.reason, "selection": sel,
                "plan": C.build_plan(word, packet),
                "movement_frames_produced": 0}
            continue
        chunks[word] = chunk
        results["words"][word] = {
            "packet": packet, "abstain": False, "selection": sel,
            "plan": C.build_plan(word, packet, sel["chunk_hash"])}
    # hello/wave alias consistency (same family; zero extra credit)
    if "hello" in chunks and "wave" in chunks:
        results["hello_wave_same_chunk"] = bool(
            results["words"]["hello"]["selection"]["chunk_hash"]
            == results["words"]["wave"]["selection"]["chunk_hash"])
    for word, chunk in chunks.items():
        intended = chunk.path
        arms = {"true": chunk}
        wrong_word = WRONG[word]
        if wrong_word in chunks:
            wc = chunks[wrong_word]
            arms["wrong"] = Chunk(wc.source_loop, 0, wc.start_t,
                                  wc.path, wc.end_label)
        perm = np.concatenate([[0], rng.permutation(
            np.arange(1, C.T))])
        arms["shuffled_time"] = Chunk(
            chunk.source_loop, 0, chunk.start_t,
            chunk.path[perm], chunk.end_label)
        arms["freeze"] = Chunk(chunk.source_loop, 0, chunk.start_t,
                               np.zeros_like(chunk.path), "freeze")
        entry = results["words"][word]
        entry["arms"] = {}
        frames_by[word] = {}
        for arm, ch in arms.items():
            frames, rep = warp_servant(seed, lab, fg, ch)
            frames_by[word][arm] = frames
            # controls measured against the TRUE intended path
            m = C.measure(frames, lab, fg, intended,
                          C.SERVING_PARTS[word], C.AXIS[word],
                          warp_path=ch.path)
            entry["arms"][arm] = {
                "measure_vs_true_intended": m,
                "bars": bars(m),
                "joint_DSM_pass": bool(all(bars(m).values())),
                "warp_report": rep}
        entry["semantic_signs_measured"] = semantic_signs(
            word, entry["arms"]["true"]["measure_vs_true_intended"])
        entry["verdict_word"] = (
            "PARTIAL-mechanical-practise (owner UNJUDGED)"
            if entry["arms"]["true"]["joint_DSM_pass"]
            else "FAIL kept (practise trial, bars above)")
    answered = [w for w in WORDS
                if not results["words"][w]["abstain"]]
    any_pass = any(results["words"][w]["arms"]["true"]
                   ["joint_DSM_pass"] for w in answered)
    results["headline"] = (
        ("PARTIAL-words-practise" if any_pass else
         "FAIL kept (practise joint D+S+M, every answered word)")
        + " / bow MATERIAL-INSUFFICIENT-fresh; connection built; "
        "per-word verdicts in words{}; dance/sit abstain; "
        "owner eye UNJUDGED; likeness UNKNOWN")
    results["capacity"] = {"packets": 4, "abstain_words": 2,
                           "labelled_clips": len(C.MATERIAL),
                           "trained_weights": 0,
                           "identity_gate_applied": False}
    src = open(os.path.join(
        ROOT, "src/uai/newborn/construction.py")).read()
    results["grep_audit_construction_path"] = {
        term: (term in src) for term in
        ("paint_pixels", "generate_pixels", "direction_invent",
         "identity_gate")}
    results["answered_words"] = answered
    results["controls_summary"] = {
        w: {a: {"step_cosine":
                results["words"][w]["arms"][a]
                ["measure_vs_true_intended"]["step_cosine"],
                "spacing_ratio":
                results["words"][w]["arms"][a]
                ["measure_vs_true_intended"]["spacing_ratio"],
                "joint_DSM_pass":
                results["words"][w]["arms"][a]["joint_DSM_pass"]}
            for a in results["words"][w]["arms"]}
        for w in answered}
    video_path, blind_key = make_video(seed, frames_by, results)
    results["video"] = os.path.basename(video_path)
    results["blind_cut"] = {
        "clips": len(blind_key), "owner_eye": "UNJUDGED",
        "key_file": "blind_key.json (do not open before judging)",
        "key_sha256": hashlib.sha256(json.dumps(
            blind_key, sort_keys=True).encode()).hexdigest()}
    results["runtime_s"] = round(time.time() - t0, 1)
    json.dump(results, open(os.path.join(OUT, "results.json"), "w"),
              indent=1)
    json.dump(blind_key, open(os.path.join(OUT, "blind_key.json"),
                              "w"), indent=1)
    for w in WORDS:
        e = results["words"][w]
        if e["abstain"]:
            print(w, "ABSTAIN", e["reason"])
        else:
            m = e["arms"]["true"]["measure_vs_true_intended"]
            print(w, e["selection"]["clip"],
                  "@", e["selection"]["start_frame_15fps"],
                  "eligible", e["selection"]["eligible_within_cap"],
                  "/", e["selection"]["candidates"],
                  "cos", m["step_cosine"], "exc_r",
                  m["excursion_ratio"], "spacing_r",
                  m["spacing_ratio"], "corr", m["spacing_corr"],
                  "freeze", m["freeze_fraction"],
                  "fold", m["foldover_fraction"],
                  "joint", e["arms"]["true"]["joint_DSM_pass"],
                  "| wrong cos",
                  e["arms"]["wrong"]["measure_vs_true_intended"]
                  ["step_cosine"],
                  "shuf cos",
                  e["arms"]["shuffled_time"]
                  ["measure_vs_true_intended"]["step_cosine"],
                  "freeze spacing",
                  e["arms"]["freeze"]["measure_vs_true_intended"]
                  ["spacing_ratio"])
    print("video", video_path)
    print(results["headline"])


def _text(img, lines, size=30, y=40, colour=(255, 255, 255)):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            size)
    except Exception:
        font = ImageFont.load_default()
    for line in lines:
        d.text((30, y), line, fill=colour, font=font)
        y += size + 14
    return np.array(im)


def make_video(seed, frames_by, results):
    """Title card + labelled grid (words x true/wrong/shuffled/
    freeze, dance/sit abstain rows) + blind cut. Artefact only,
    local/gitignored (CMU-derived)."""
    W, H, TILE = 960, 1440, 240
    seq = []
    card = np.zeros((H, W, 3), np.uint8)
    card = _text(card, [
        "Step 6 construction v0", "",
        "Practise/burned sections only.",
        "No fresh claim. Not acting proof.",
        "Likeness UNKNOWN. Owner eye UNJUDGED.", "",
        "hello = greeting wave (your ruling)",
        "bow: torso bends, head down, return",
        "wave: hand up, side-to-side",
        "walk: legs alternate, travels",
        "  (panel is waist-up: legs not visible)",
        "dance / sit: abstain, no frames", "",
        "Grid: true | wrong | shuffled | freeze",
        "Then blind clips: which word?",
        "melt yes/no? freeze yes/no?",
        "Stop any time; your stop is final."],
        size=34, y=80)
    seq += [card] * 20
    # grid, sequence looped twice at 10fps
    for rep in range(2):
        for t in range(C.T):
            grid = np.zeros((H, W, 3), np.uint8)
            for r, word in enumerate(WORDS):
                for cidx, arm in enumerate(
                        ("true", "wrong", "shuffled_time",
                         "freeze")):
                    tile = np.zeros((TILE, TILE, 3), np.uint8)
                    if word in frames_by and \
                            arm in frames_by[word]:
                        fr = frames_by[word][arm][t]
                        tile = fr[::2, ::2].copy()
                    label = f"{word} {arm.replace(chr(95)+'time','')}" if arm != "true" \
                        else word
                    if word in ("dance", "sit"):
                        label = f"{word} ABSTAIN" if cidx == 0 \
                            else "no frames"
                    tile[:34] = (0, 0, 0)
                    tile = _text(tile, [label], size=20, y=4)
                    grid[r * TILE:(r + 1) * TILE,
                         cidx * TILE:(cidx + 1) * TILE] = tile
            seq.append(grid)
    # blind cut: true/shuffled/freeze x wave/walk/bow, shuffled
    rng = np.random.default_rng(SEED + 1)
    blind = [(w, a) for w in ("wave", "walk", "bow")
             for a in ("true", "shuffled_time", "freeze")
             if w in frames_by]
    order = rng.permutation(len(blind))
    blind = [blind[i] for i in order]
    card = np.zeros((H, W, 3), np.uint8)
    card = _text(card, ["Blind clips", "",
                        "For each: which word?",
                        "hello/wave, walk, bow, don't know",
                        "Melt yes/no? Freeze yes/no?", "",
                        "No labels. Stop any time."],
                 size=36, y=120)
    seq += [card] * 15
    key = []
    for i, (word, arm) in enumerate(blind):
        key.append({"blind": i + 1, "word": word, "arm": arm})
        for t in range(C.T):
            canvas = np.zeros((H, W, 3), np.uint8)
            fr = frames_by[word][arm][t]
            big = np.repeat(np.repeat(fr, 2, axis=0), 2, axis=1)
            canvas[:960] = big
            canvas = _text(canvas, [f"Blind {i + 1} / {len(blind)}",
                                    "which word? melt? freeze?"],
                           size=40, y=1000)
            seq.append(canvas)
    vid = np.stack(seq)
    path = os.path.join(OUT, "construction_step6_grid_blind.mp4")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo",
         "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "10",
         "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-crf", "20", path], input=vid.tobytes(), check=True)
    from PIL import Image
    Image.fromarray(seq[20 + C.T // 2]).save(
        os.path.join(OUT, "grid_mid.png"))
    return path, key


if __name__ == "__main__":
    main()

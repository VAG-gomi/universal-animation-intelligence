"""Step 6 construction connection (practise/burned material only).

Chain: owner-confirmed purpose packet -> executive plan (nodes +
chunk hash) -> labelled recorded mocap section selector -> frozen
joint->rig adapter -> warp_servant on her own seed-panel pixels ->
independent pixel measurer. Protocol:
docs/CONSTRUCTION_STEP6_PROTOCOL.md. No fresh claim: every section
below is practise/burned labelled material. Dance/sit abstain.
Identity/likeness never gates; anatomy UNKNOWN (rig parts are
screen clusters, mapped to joints by declared nominal region).
"""
import hashlib, json
import numpy as np
from .contracts import Chunk, Unknown, ensures, requires
from .core import SAFE_WARP_PX
from .executive import Engine, Goal, Task, route_task

# --- frozen adapter contract (declared before output) ---
PX_PER_HEIGHT = 48.0   # fixed px per height-normalised mocap unit
T = 30                 # frames at 15fps = 2.0s section
STRIDE = 3
# No per-chunk scaling ever: a section whose mapped displacement
# exceeds SAFE_WARP_PX (24px) at this fixed scale is ineligible;
# if none is eligible the word abstains.
JOINTS = ["hips", "spine", "chest", "neck", "head", "l_shoulder",
          "l_elbow", "l_wrist", "r_shoulder", "r_elbow", "r_wrist",
          "l_hip", "l_knee", "l_ankle", "r_hip", "r_knee", "r_ankle"]
JI = {n: i for i, n in enumerate(JOINTS)}
# Rig part (K=12 screen cluster, idle seed anchor 0) -> joint, by
# nearest declared nominal screen anchor to the part centroid.
# Screen-left arm = l_* by declaration (mirror unknown).
NOMINAL = {"hips": (260, 270), "spine": (260, 220),
           "chest": (260, 170), "neck": (260, 120),
           "head": (260, 70), "l_shoulder": (200, 150),
           "l_elbow": (150, 220), "l_wrist": (120, 290),
           "r_shoulder": (330, 150), "r_elbow": (380, 220),
           "r_wrist": (410, 290), "l_hip": (220, 290),
           "l_knee": (200, 360), "l_ankle": (190, 425),
           "r_hip": (300, 290), "r_knee": (320, 360),
           "r_ankle": (330, 425)}
RIG_JOINT = ["r_wrist", "l_hip", "spine", "r_hip", "head",
             "r_shoulder", "l_wrist", "l_ankle", "chest",
             "r_ankle", "r_shoulder", "l_ankle"]
# Projection plane per packet axis, declared: wave frontal
# (lateral, -y); bow/walk sagittal (forward, -y) where lateral =
# median shoulder line of the section, forward = its horizontal
# perpendicular, sign oriented by head-forward (bow) / root
# travel (walk). Walk adds recorded root travel (forward
# projection) to every part; wave/bow root-relative only.
PLANE = {"hello": "lat", "wave": "lat", "bow": "fwd", "walk": "fwd"}
# Primary serving part(s) only (packet lead): wave wrist region,
# bow head region, walk ankle regions. Shoulder/hip co-motion is
# reported via warp, not diluted into the serving measure.
SERVING_PARTS = {"hello": (0,), "wave": (0,),
                 "bow": (4,), "walk": (7, 9, 11)}
AXIS = {"hello": 0, "wave": 0, "bow": 1, "walk": 0}  # excursion axis

# Owner-confirmed packets (owner ruling relayed 2026-12-20).
PACKETS = {
    "bow": {"target": "torso bends, head down, then return",
            "serving": "head/chest/spine", "stop": "return near start",
            "wrongness": "head rises first, no return, freeze, melt"},
    "wave": {"target": "hand up, side-to-side",
             "serving": "raised wrist/elbow/shoulder",
             "stop": "section ends", "wrongness":
             "hand stays down, no side-to-side, freeze, melt"},
    "walk": {"target": "legs alternate, body travels",
             "serving": "hips/knees/ankles + root travel",
             "stop": "section ends", "wrongness":
             "legs move together, no travel, flight, freeze, melt"},
    "hello": {"target": "greeting wave (= wave, owner ruling)",
              "serving": "raised wrist/elbow/shoulder",
              "stop": "section ends", "wrongness":
              "not a greeting wave, freeze, melt"},
}
ABSTAIN_WORDS = {"dance", "sit"}

# Labelled practise/burned material only; zero fresh clusters.
# clip -> (word family, source file key, licence)
MATERIAL = {
    "141_16": ("wave", "hello_bow_wave",
               "CMU conditional free-use no-resale"),
    "113_27": ("wave", "hello_bow_wave",
               "CMU conditional free-use no-resale"),
    "111_37": ("wave", "hello_bow_wave",
               "CMU conditional free-use no-resale"),
    "Waving_FW": ("wave", "clean_data", "100STYLE CC BY 4.0"),
    "111_02": ("bow", "hello_bow_wave",
               "CMU conditional free-use no-resale"),
    "113_02": ("bow", "hello_bow_wave",
               "CMU conditional free-use no-resale"),
    "Neutral_FW": ("walk", "clean_data", "100STYLE CC BY 4.0"),
}


def packet_for(word):
    """Owner packet or first-class Unknown (dance/sit/unknown)."""
    w = word.strip().lower()
    if w in ABSTAIN_WORDS:
        return Unknown(f"'{w}' has no owner packet: abstain, "
                       "no movement frames")
    if w not in PACKETS:
        return Unknown(f"'{w}' has no owner packet: abstain")
    pkt = {"word": w, "confirmed_by_owner": True, **PACKETS[w],
           "plane": PLANE[w], "serving_parts": list(SERVING_PARTS[w]),
           "px_per_height": PX_PER_HEIGHT, "cap_px": SAFE_WARP_PX,
           "timing_frames": T}
    pkt["packet_hash"] = hashlib.sha256(json.dumps(
        pkt, sort_keys=True).encode()).hexdigest()
    return pkt


def _axes(pos, root, word):
    lat = np.median(pos[:, JI["l_shoulder"]]
                    - pos[:, JI["r_shoulder"]], axis=0)
    lat[1] = 0.0
    lat = lat / (np.linalg.norm(lat) + 1e-9)
    fwd = np.array([-lat[2], 0.0, lat[0]])
    if PLANE[word] == "fwd":
        if word == "walk":
            ref = root[-1] - root[0]
        else:  # bow: head's largest forward excursion is forward
            proj = (pos[:, JI["head"]] - pos[0, JI["head"]]) @ fwd
            ref = pos[int(np.argmax(np.abs(proj))), JI["head"]] \
                - pos[0, JI["head"]]
        if float(ref @ fwd) < 0:
            fwd = -fwd
    return lat if PLANE[word] == "lat" else fwd


def adapt_section(pos, root, word):
    """Recorded section -> rig path (T,K,2) px at fixed scale.
    Returns (path, joint_disp_px (T,17,2), axis_vector)."""
    requires(pos.shape == (T, 17, 3), f"section (T={T},17,3)")
    ax = _axes(pos, root, word)
    disp = np.stack([(pos - pos[0]) @ ax,
                     -(pos[:, :, 1] - pos[0, :, 1])], axis=-1)
    disp_px = disp * PX_PER_HEIGHT
    path = disp_px[:, [JI[j] for j in RIG_JOINT]].copy()
    if word == "walk":
        travel = ((root - root[0]) @ ax) * PX_PER_HEIGHT
        path = path + travel[:, None, None] * np.array([1.0, 0.0])
    ensures(np.allclose(path[0], 0.0), "path starts at start state")
    return path, disp_px, ax


def _smooth(x, k=3):
    return np.convolve(x, np.ones(k) / k, mode="same")


def score_section(word, pos, root):
    """Selector score from packet predicates on the recorded
    section (selector only; grader/measurer below never sees it).
    Returns (score, max_disp_px, info)."""
    path, d, ax = adapt_section(pos, root, word)
    max_disp = float(np.linalg.norm(path, axis=2).max())
    if word in ("wave", "hello"):
        rel = [float(np.mean(pos[:, JI[w], 1] - pos[:, JI[s], 1]))
               for w, s in (("l_wrist", "l_shoulder"),
                            ("r_wrist", "r_shoulder"))]
        side = "l" if rel[0] > rel[1] else "r"
        x = d[:, JI[f"{side}_wrist"], 0]
        xc = _smooth(x - np.linspace(x[0], x[-1], len(x)))
        zc = int(np.sum(np.diff(np.sign(np.diff(xc))) != 0))
        up = float(np.max(pos[:, JI[f"{side}_wrist"], 1]
                          - pos[:, JI[f"{side}_shoulder"], 1]))
        root_px = float(np.linalg.norm(root[-1] - root[0])
                        * PX_PER_HEIGHT)
        score = float(xc.max() - xc.min()) + 1.0 * zc \
            + 20.0 * up - 0.5 * root_px
        info = {"serving_wrist": f"{side}_wrist",
                "wrist_lateral_excursion_px":
                    round(float(xc.max() - xc.min()), 2),
                "lateral_direction_changes": zc,
                "wrist_max_above_shoulder_units": round(up, 3),
                "root_travel_px": round(root_px, 2)}
    elif word == "bow":
        hy = pos[:, JI["head"], 1]
        down = float(hy[0] - hy.min()) * PX_PER_HEIGHT
        ret = float(hy[-1] - hy.min()) * PX_PER_HEIGHT
        chest = float(d[:, JI["chest"], 0].max()
                      - d[:, JI["chest"], 0].min())
        score = min(down, ret) + 0.3 * chest
        info = {"head_down_px": round(down, 2),
                "head_return_px": round(ret, 2),
                "head_lowest_frame": int(hy.argmin()),
                "chest_forward_excursion_px": round(chest, 2)}
    else:  # walk
        la, ra = d[:, JI["l_ankle"], 0], d[:, JI["r_ankle"], 0]
        corr = float(np.corrcoef(la, ra)[0, 1]) \
            if la.std() > 0 and ra.std() > 0 else 0.0
        travel = float(((root[-1] - root[0]) @ ax) * PX_PER_HEIGHT)
        exc = float((la.max() - la.min() + ra.max() - ra.min()) / 2)
        score = exc - 10.0 * corr + 0.3 * travel
        info = {"ankle_forward_excursion_px": round(exc, 2),
                "ankle_alternation_corr": round(corr, 3),
                "root_travel_px": round(travel, 2)}
    return float(score), max_disp, info


def select_section(word, library):
    """library: {clip: (pos, root)}. Labelled practise clips of
    the word family only. Eligible iff max mapped disp <= 24px
    at the fixed scale (never scaled to fit). Best score wins;
    hello selects through the wave family (alias, no extra
    credit). Returns (Chunk, selection dict) or (Unknown, dict)."""
    family = "wave" if word == "hello" else word
    rows, eligible = [], 0
    for clip, (fam, _src, licence) in MATERIAL.items():
        if fam != family or clip not in library:
            continue
        pos, root = library[clip]
        for s in range(0, min(len(pos), 300) - T + 1, STRIDE):
            score, max_disp, info = score_section(
                family, pos[s:s + T], root[s:s + T])
            ok = max_disp <= SAFE_WARP_PX
            eligible += ok
            rows.append((score if ok else -1e9, clip, s,
                         max_disp, info, licence))
    rows.sort(key=lambda r: -r[0])
    meta = {"word": word, "family": family,
            "candidates": len(rows), "eligible_within_cap": eligible,
            "material_status": "practise/burned labelled; "
                               "0 fresh clusters"}
    if not rows or rows[0][0] <= -1e8:
        return Unknown(f"no labelled {family} section within "
                       f"{SAFE_WARP_PX}px cap at fixed scale: "
                       "abstain, never scale"), meta
    score, clip, s, max_disp, info, licence = rows[0]
    pos, root = library[clip]
    path, _d, _ax = adapt_section(pos[s:s + T], root[s:s + T], family)
    chunk = Chunk(source_loop=f"mocap:{clip}", anchor=0, start_t=int(s),
                  path=path, end_label=f"{family}_section")
    chunk_hash = hashlib.sha256(
        np.round(path, 4).tobytes()
        + f"{clip}:{s}".encode()).hexdigest()
    meta.update({"clip": clip, "start_frame_15fps": int(s),
                 "score": round(score, 3),
                 "max_disp_px": round(max_disp, 2),
                 "licence": licence, "chunk_hash": chunk_hash,
                 "selector_info": info})
    ensures(chunk.max_disp <= SAFE_WARP_PX, "chunk within cap")
    return chunk, meta


def build_plan(word, packet, chunk_hash=""):
    """Executive plan: route_task nodes + packet/chunk hashes.
    Abstain words get an ABSTAIN plan with no construction node."""
    if isinstance(packet, Unknown):
        plan = route_task(Task(
            goals=(Goal("g0", "construct_movement", word=word,
                        packet_supplied=False),),
            engines=(Engine("warp_servant",
                            frozenset({"construct_movement"})),)))
        return {"status": plan.status, "reason": packet.reason,
                "nodes": [], "plan_hash": plan.plan_hash,
                "packet_hash": "", "chunk_hash": "",
                "ledger": list(plan.ledger)}
    caps = ["purpose_packet", "select_section", "rig_template",
            "warp_own_pixels", "measure_screen"]
    goals = tuple(Goal(f"g{i}", cap, word=word,
                       depends_on=(f"g{i-1}",) if i else ())
                  for i, cap in enumerate(caps))
    engines = tuple(Engine(f"servant_{cap}", frozenset({cap}))
                    for cap in caps)
    plan = route_task(Task(goals=goals, engines=engines))
    return {"word": word, "status": plan.status,
            "nodes": [{"gid": n.gid, "engine": n.engine,
                       "capability": n.capability,
                       "depends_on": list(n.depends_on),
                       "node_hash": n.node_hash}
                      for n in plan.nodes],
            "plan_hash": plan.plan_hash,
            "construction_plan_hash": hashlib.sha256(
                (plan.plan_hash + packet["packet_hash"]
                 + chunk_hash).encode()).hexdigest(),
            "packet_hash": packet["packet_hash"],
            "chunk_hash": chunk_hash,
            "ledger": list(plan.ledger)}


def measure(frames, lab, fg, intended_path, serving_parts, axis,
            warp_path=None):
    """Independent pixel measurer: Farneback flow between rendered
    frames, median over serving-part cells; intended path revealed
    only for comparison. Melt approx from the warp field grid.
    Never sees packet/label/selector score."""
    import cv2
    G = 15
    steps, bg = [], []
    grays = [cv2.cvtColor(f, cv2.COLOR_RGB2GRAY) for f in frames]
    for t in range(len(frames) - 1):
        flow = cv2.calcOpticalFlowFarneback(
            grays[t], grays[t + 1], None, 0.5, 3, 21, 3, 5, 1.2, 0)
        cell = flow.reshape(G, 32, G, 32, 2).mean((1, 3)) \
            .reshape(-1, 2)
        m = fg & np.isin(lab, list(serving_parts))
        steps.append(np.median(cell[m], axis=0))
        bg.append(float(np.median(
            np.linalg.norm(cell[~fg], axis=1))) if (~fg).any() else 0.0)
    steps = np.array(steps)
    intended_traj = intended_path[:, list(serving_parts)].mean(axis=1)
    intended_steps = np.diff(intended_traj, axis=0)
    # direction: magnitude-weighted step cosine (protocol 5.1)
    im = np.linalg.norm(intended_steps, axis=1)
    mm = np.linalg.norm(steps, axis=1)
    keep = im >= 0.25
    if keep.any() and (mm[keep] > 1e-6).any():
        cos = np.sum(intended_steps[keep] * steps[keep], axis=1) \
            / (im[keep] * np.maximum(mm[keep], 1e-9))
        step_cosine = float(np.average(
            np.clip(cos, -1, 1), weights=im[keep]))
    else:
        step_cosine = 0.0
    measured_traj = np.vstack([np.zeros(2), np.cumsum(steps, axis=0)])
    int_exc = float(intended_traj[:, axis].max()
                    - intended_traj[:, axis].min())
    meas_exc = float(measured_traj[:, axis].max()
                     - measured_traj[:, axis].min())
    # spacing (protocol 5.2)
    s_meas, s_int = mm, im
    spacing_ratio = float(s_meas.sum() / s_int.sum()) \
        if s_int.sum() > 0 else 0.0
    spacing_corr = float(np.corrcoef(s_meas, s_int)[0, 1]) \
        if s_meas.std() > 1e-9 and s_int.std() > 1e-9 else 0.0
    if not np.isfinite(spacing_corr):
        spacing_corr = 0.0
    freeze_frac = float(np.mean((s_meas < 0.10) & (s_int >= 0.50))) \
        if len(s_int) else 0.0
    over_frac = float(np.mean(s_meas > 2 * s_int + 0.50))
    # melt approx: Jacobian of warp field on 15x15 grid (5.3)
    fold, logdet, tear = 0.0, [], []
    wp = intended_path if warp_path is None else warp_path
    for t in range(wp.shape[0]):
        flow = np.zeros((G * G, 2))
        flow[fg] = wp[t][lab[fg]]
        f = flow.reshape(G, G, 2)
        gy, gx = np.gradient(f, 32.0, axis=(0, 1))
        det = (1 + gx[:, :, 0]) * (1 + gy[:, :, 1]) \
            - gx[:, :, 1] * gy[:, :, 0]
        fold = max(fold, float(np.mean(det <= 0)))
        logdet.append(np.abs(np.log(np.maximum(det, 1e-9)))
                      .ravel()[fg])
        fgm = fg.reshape(G, G)
        dy = np.linalg.norm(np.diff(f, axis=0), axis=2)
        dx = np.linalg.norm(np.diff(f, axis=1), axis=2)
        tear.append(dy[fgm[:-1] & fgm[1:]].ravel())
        tear.append(dx[fgm[:, :-1] & fgm[:, 1:]].ravel())
    return {
        "step_cosine": round(step_cosine, 3),
        "excursion_ratio": round(meas_exc / int_exc, 3)
        if int_exc > 0 else 0.0,
        "intended_excursion_px": round(int_exc, 2),
        "measured_excursion_px": round(meas_exc, 2),
        "spacing_ratio": round(spacing_ratio, 3),
        "spacing_corr": round(spacing_corr, 3),
        "freeze_fraction": round(freeze_frac, 3),
        "overmove_fraction": round(over_frac, 3),
        "foldover_fraction": round(fold, 4),
        "area_distortion_p95_abs_logdet":
            round(float(np.percentile(np.concatenate(logdet), 95)), 3),
        "tear_p95_px":
            round(float(np.percentile(np.concatenate(tear), 95)), 2),
        "max_disp_px": round(float(
            np.linalg.norm(wp, axis=2).max()), 2),
        "background_flow_median_px": round(float(np.median(bg)), 3),
        "measured_serving_traj_px":
            [[round(float(a), 2), round(float(b), 2)]
             for a, b in measured_traj],
        "intended_serving_traj_px":
            [[round(float(a), 2), round(float(b), 2)]
             for a, b in intended_traj],
    }

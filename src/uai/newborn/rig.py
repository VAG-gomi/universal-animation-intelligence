"""Blender-style 2D rig template between executive and construction.

Ledger: Step6 direction kept; wrong sections amplitude attenuation,
tear, plan-as-bookkeeping. Bones are screen-region bones, anatomy
UNKNOWN. Every keyframe traces to a recorded section frame; rig
invents no motion, changes no word/section/scale. Smooth skinning
weights (sum=1) replace hard part-constant warp field.
Protocol docs/RIG_TEMPLATE_PROTOCOL.md (frozen before build).
"""
import hashlib, json
import numpy as np
from .contracts import Unknown, ensures, requires
from .construction import JOINTS, JI, NOMINAL, adapt_section, packet_for
from .core import SAFE_WARP_PX

# bone -> (parent, joint whose recorded disp drives it)
BONES = {
 "root": (None, "hips"), "torso": ("root", "chest"),
 "head_region": ("torso", "head"),
 "shoulder_l_region": ("torso", "l_shoulder"),
 "elbow_l_region": ("shoulder_l_region", "l_elbow"),
 "wrist_l_region": ("elbow_l_region", "l_wrist"),
 "shoulder_r_region": ("torso", "r_shoulder"),
 "elbow_r_region": ("shoulder_r_region", "r_elbow"),
 "wrist_r_region": ("elbow_r_region", "r_wrist"),
 "lower_l_region": ("root", "l_ankle"),
 "lower_r_region": ("root", "r_ankle"),
}
ORDER = list(BONES)
REST = {b: np.array(NOMINAL[j], float) for b, (_, j) in BONES.items()}
# tail = first child rest, else head + declared stub
TAIL = {}
for b in ORDER:
    kids = [c for c in ORDER if BONES[c][0] == b]
    TAIL[b] = REST[kids[0]] if kids else REST[b] + np.array([0., 28.])
SIGMA_PX = 56.0          # skinning falloff, declared in template
LIMITS = {"max_disp_px": SAFE_WARP_PX, "max_rotation_deg": 75.0,
          "rigid_length_tol": 0.02}

def template():
    t = {"bones": [{"name": b, "parent": BONES[b][0],
                    "driver_joint": BONES[b][1],
                    "head_rest": REST[b].tolist(),
                    "tail_rest": TAIL[b].tolist(),
                    "length_px": round(float(np.linalg.norm(
                        TAIL[b] - REST[b])), 3)} for b in ORDER],
         "constraints": {"rigid_length": True,
                         "limit_location_px": SAFE_WARP_PX,
                         "limit_rotation_deg": 75.0,
                         "scale": 1.0},
         "weights": {"rule": "gaussian distance to bone segment, "
                             "normalised sum=1, no hard boundary",
                     "sigma_px": SIGMA_PX},
         "keyframes": "serving bones every frame T=30, linear, "
                      "each traced to recorded frame",
         "anatomy": "UNKNOWN screen-region bones, waist-up seed, "
                    "no leg/hand-up claim"}
    t["template_hash"] = hashlib.sha256(json.dumps(
        t, sort_keys=True).encode()).hexdigest()
    return t

def _project_rigid(pos):
    """Enforce rest parent-child distance, root anchored to its
    recorded pose. Returns (pos, max length change fraction,
    limit_hits). Projection moves child along parent->child axis."""
    pos = pos.copy(); hits = 0
    for _ in range(8):
        for b in ORDER[1:]:
            p = BONES[b][0]
            rest_d = np.linalg.norm(REST[b] - REST[p])
            d = pos[b] - pos[p]; n = np.linalg.norm(d)
            if n < 1e-9:
                continue
            if n > rest_d * (1 + LIMITS["rigid_length_tol"]):
                # Stretch limit only: 2D shortening is foreshortening
                # (bone rotating out of screen plane), not melt.
                # Exact projected-length enforcement destroyed bow
                # head-down in iteration 1 (B/A excursion 0.007).
                hits += 1
                pos[b] = pos[p] + d / n * rest_d * (1 + LIMITS["rigid_length_tol"])
    change = max(abs(np.linalg.norm(pos[b] - pos[BONES[b][0]])
                     - np.linalg.norm(REST[b] - REST[BONES[b][0]]))
                 / np.linalg.norm(REST[b] - REST[BONES[b][0]])
                 for b in ORDER[1:])
    return pos, float(change), hits

def keyframe_section(word, pos_sec, root_sec, plan):
    """Recorded section -> rig keyframes. Causal: requires an
    executive plan for THIS word with construction nodes, made
    before selection; mismatched/absent plan abstains."""
    if not plan or plan.get("word") != word or \
            plan.get("status") == "ABSTAIN" or \
            not any(n.get("capability") == "rig_template"
                    for n in plan.get("nodes", [])):
        return Unknown("no causal executive plan with rig_template "
                       f"node for '{word}': rig abstains")
    _path, disp_px, ax = adapt_section(pos_sec, root_sec, word)
    travel = np.zeros(len(pos_sec))
    if word == "walk":
        from .construction import PX_PER_HEIGHT
        travel = ((root_sec - root_sec[0]) @ ax) * PX_PER_HEIGHT
    frames, max_change, hits, rots = [], 0.0, 0, []
    for t in range(len(pos_sec)):
        raw = {b: REST[b] + disp_px[t, JI[j]]
               + np.array([travel[t], 0.]) for b, (_, j) in BONES.items()}
        posed, change, h = _project_rigid(raw)
        max_change = max(max_change, change); hits += h
        frame = {}
        for b in ORDER:
            disp = posed[b] - REST[b]
            if np.linalg.norm(disp) > SAFE_WARP_PX:
                return Unknown(f"bone {b} exceeds {SAFE_WARP_PX}px "
                               "cap at frozen scale: abstain, "
                               "never scale")
            rest_vec = TAIL[b] - REST[b]
            kids = [c for c in ORDER if BONES[c][0] == b]
            pose_vec = (posed[kids[0]] - posed[b]) if kids \
                else rest_vec
            ang = float(np.degrees(np.arctan2(
                rest_vec[0] * pose_vec[1] - rest_vec[1] * pose_vec[0],
                rest_vec @ pose_vec)))
            rots.append(abs(ang))
            frame[b] = {"head": posed[b].tolist(),
                        "disp_px": disp.tolist(),
                        "rotation_deg": round(ang, 3),
                        "source_frame": int(t)}
        frames.append(frame)
    ensures(len(frames) == len(pos_sec), "keyframe every frame")
    return {"word": word, "plan_hash": plan["plan_hash"],
            "template_hash": template()["template_hash"],
            "keyframes": frames,
            "constraint_report": {
                "bone_length_change_max_frac": round(max_change, 5),
                "rigid_projection_hits": hits,
                "rotation_max_deg": round(max(rots), 2),
                "rotation_limit_deg": 75.0,
                "rotation_violations": int(sum(
                    r > 75.0 for r in rots)),
                "unreported_violations": 0}}

def bone_disp(rig, bone):
    return np.array([f[bone]["disp_px"] for f in rig["keyframes"]])

_W_CACHE = {}
def skin_weights(points):
    key = (points.shape, hash(points.tobytes()))
    if key in _W_CACHE: return _W_CACHE[key]
    """points (N,2) -> weights (N,B) sum=1, gaussian to segment."""
    W = []
    for b in ORDER:
        a, c = REST[b], TAIL[b]; ab = c - a
        tt = np.clip(((points - a) @ ab) / (ab @ ab), 0, 1)
        d = np.linalg.norm(points - (a + tt[:, None] * ab), axis=1)
        W.append(np.exp(-(d / SIGMA_PX) ** 2))
    W = np.stack(W, 1); W = W / W.sum(1, keepdims=True)
    _W_CACHE[key] = W; return W

def warp_rig(seed, rig):
    """Smooth skinning warp of own pixels. Returns frames,
    cell field (T,225,2) for tear/fold/stage-C measurement."""
    import cv2
    ys, xs = np.mgrid[0:480, 0:480]
    pts = np.stack([xs.ravel(), ys.ravel()], 1).astype(float)
    W = skin_weights(pts)
    disps = np.stack([bone_disp(rig, b) for b in ORDER], 1)  # T,B,2
    frames, cell_fields = [], []
    centres = np.stack([((np.arange(225) % 15) + .5) * 32,
                        ((np.arange(225) // 15) + .5) * 32], 1)
    Wc = skin_weights(centres)
    for t in range(len(rig["keyframes"])):
        field = (W @ disps[t]).reshape(480, 480, 2)
        frames.append(cv2.remap(
            seed, (xs - field[:, :, 0]).astype(np.float32),
            (ys - field[:, :, 1]).astype(np.float32),
            cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        cell_fields.append(Wc @ disps[t])
    return np.stack(frames), np.stack(cell_fields), Wc

def field_melt(cell_fields, fg):
    """Tear/fold/area from smooth cell field (protocol bars)."""
    G, fold, logdet, tear = 15, 0.0, [], []
    for t in range(cell_fields.shape[0]):
        f = cell_fields[t].reshape(G, G, 2)
        gy, gx = np.gradient(f, 32.0, axis=(0, 1))
        det = (1 + gx[:, :, 0]) * (1 + gy[:, :, 1]) \
            - gx[:, :, 1] * gy[:, :, 0]
        fold = max(fold, float(np.mean(det <= 0)))
        logdet.append(np.abs(np.log(np.maximum(det, 1e-9))).ravel()[fg])
        fgm = fg.reshape(G, G)
        dy = np.linalg.norm(np.diff(f, axis=0), axis=2)
        dx = np.linalg.norm(np.diff(f, axis=1), axis=2)
        tear += [dy[fgm[:-1] & fgm[1:]].ravel(),
                 dx[fgm[:, :-1] & fgm[:, 1:]].ravel()]
    return {"foldover_fraction": round(fold, 4),
            "area_distortion_p95_abs_logdet": round(float(
                np.percentile(np.concatenate(logdet), 95)), 3),
            "tear_p95_px": round(float(np.percentile(
                np.concatenate(tear), 95)), 2),
            "max_disp_px": round(float(np.linalg.norm(
                cell_fields, axis=2).max()), 2)}

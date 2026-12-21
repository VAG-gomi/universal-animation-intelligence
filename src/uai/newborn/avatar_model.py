"""Full layered-volume avatar model from reference pixels only.

Ledger: rig on flat image was wrong section; executive/keyframes kept.
Visible waist-up avatar only. Side/back/metric depth/below-crop are
null+UNKNOWN. Code segments/moves reference pixels; never paints
identity. Protocol docs/FULL_AVATAR_MODEL_PROTOCOL.md.
"""
import hashlib, json
import numpy as np

REF = "workspace/avatars/avatar-1797025422350540551-1.webp"
SIZE = 480
LAYERS = [  # back-to-front z rank
 ("back_hair", "head"), ("plaid_fragment", "root"),
 ("cardigan_torso", "torso"), ("cloth_detail", "torso"),
 ("sleeve_screen_left", "elbow_screen_left"),
 ("sleeve_screen_right", "elbow_screen_right"),
 ("head_face_neck", "head"), ("facial_features", "head"),
 ("hand_screen_left", "wrist_screen_left"),
 ("hand_screen_right", "wrist_screen_right"),
 ("front_hair", "head"),
]
# layer -> rig bone(s) whose recorded displacement drives it
LAYER_BONES = {
 "back_hair": ["head_region", "torso"], "plaid_fragment": ["root"],
 "cardigan_torso": ["torso"], "cloth_detail": ["torso"],
 "sleeve_screen_left": ["elbow_l_region"],
 "sleeve_screen_right": ["elbow_r_region"],
 "head_face_neck": ["head_region"], "facial_features": ["head_region"],
 "hand_screen_left": ["wrist_l_region"],
 "hand_screen_right": ["wrist_r_region"],
 "front_hair": ["head_region"],
}
# front pivots measured/inferred on 480 canvas from reference
PIVOTS = {
 "root": (240, 390, "INFERRED", 30), "waist": (240, 390, "INFERRED", 30),
 "torso": (260, 285, "INFERRED", 35), "neck": (300, 158, "INFERRED", 18),
 "head": (295, 105, "INFERRED", 22),
 "shoulder_screen_left": (205, 205, "INFERRED", 28),
 "elbow_screen_left": (118, 305, "INFERRED", 30),
 "wrist_screen_left": (248, 232, "INFERRED", 20),
 "shoulder_screen_right": (362, 178, "INFERRED", 28),
 "elbow_screen_right": (422, 302, "INFERRED", 30),
 "wrist_screen_right": (372, 142, "INFERRED", 20),
}
LANDMARKS_480 = {  # name: (x,y,status,uncertainty_px_at_480)
 "crown": (300, 4, "VISIBLE", 8), "chin": (292, 168, "VISIBLE", 6),
 "eye_screen_left": (252, 112, "VISIBLE", 5),
 "eye_screen_right": (322, 108, "VISIBLE", 5),
 "ear_visible": (362, 112, "VISIBLE", 6),
 "neck_base": (305, 190, "OCCLUDED", None),
 "shoulder_tip_screen_left": (198, 200, "OCCLUDED", None),
 "shoulder_tip_screen_right": (405, 172, "VISIBLE", 10),
 "elbow_outer_screen_left": (100, 308, "VISIBLE", 10),
 "elbow_outer_screen_right": (448, 300, "VISIBLE", 10),
 "cuff_screen_left": (232, 238, "VISIBLE", 8),
 "cuff_screen_right": (370, 150, "VISIBLE", 8),
 "hand_centroid_screen_left": (270, 200, "VISIBLE", 10),
 "hand_centroid_screen_right": (388, 112, "VISIBLE", 10),
 "fingertip_screen_left": (292, 168, "VISIBLE", 8),
 "fingertip_screen_right": (368, 88, "VISIBLE", 8),
 "hem_corner_screen_left": (92, 428, "VISIBLE", 10),
 "hem_corner_screen_right": (338, 452, "VISIBLE", 12),
 "button_1": (228, 322, "VISIBLE", 5), "button_2": (214, 368, "VISIBLE", 5),
 "button_3": (188, 416, "VISIBLE", 5),
 "pocket_corner_tl": (282, 392, "VISIBLE", 8),
 "pocket_corner_br": (332, 438, "VISIBLE", 8),
 "hair_extreme_screen_left": (14, 300, "VISIBLE", 8),
 "hair_tip_screen_left": (70, 392, "VISIBLE", 10),
 "hair_tip_screen_right": (388, 420, "VISIBLE", 12),
 "plaid_corner_tl": (0, 420, "VISIBLE", 8),
 "plaid_corner_br": (250, 479, "OUT_OF_FRAME", None),
 "knee_screen_left": (None, None, "OUT_OF_FRAME", None),
 "ankle_screen_left": (None, None, "OUT_OF_FRAME", None),
}

def load_reference(path):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    src_hash = hashlib.sha256(open(path, "rb").read()).hexdigest()
    small = np.array(im.resize((SIZE, SIZE), Image.LANCZOS))
    return small, src_hash, im.size

def _poly(shape, pts):
    import cv2
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool)

def segment(img):
    """Partition foreground into visible layers. Colour+spatial
    rules declared here; every fg pixel exactly one layer."""
    import cv2
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    r, g, b = [img[:, :, i].astype(int) for i in range(3)]
    lum = img.mean(2)
    fg = (img.min(2) < 242) | ((r - b) > 18)
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_CLOSE,
                          np.ones((3, 3), np.uint8)).astype(bool)
    dark = fg & (lum < 95)
    beige = fg & (r > 150) & (g > 105) & (b > 70) & ((r - b) > 35) & (lum > 115)
    skinish = fg & (r > 185) & (g > 115) & ((r - b) > 25)
    face = ((xx - 295) / 68) ** 2 + ((yy - 105) / 72) ** 2 < 1
    hand_l = _poly((h, w), [(228, 168), (300, 158), (312, 205), (275, 248), (232, 240)])
    hand_r = _poly((h, w), [(355, 82), (414, 84), (420, 132), (378, 158), (352, 132)])
    neck = _poly((h, w), [(278, 145), (338, 140), (345, 205), (285, 215)])
    plaid_zone = _poly((h, w), [(0, 414), (150, 408), (258, 452), (250, 480), (0, 480)])
    sleeve_l = _poly((h, w), [(92, 268), (205, 205), (268, 232), (258, 330), (170, 382), (98, 360)])
    sleeve_r = _poly((h, w), [(335, 150), (410, 165), (458, 250), (448, 338), (352, 340), (330, 240)])
    fringe = _poly((h, w), [(218, 20), (365, 15), (372, 105), (330, 118), (300, 82), (262, 118), (228, 105)])
    lock_l = _poly((h, w), [(150, 180), (205, 190), (190, 330), (150, 300)])
    lock_c = _poly((h, w), [(272, 175), (318, 180), (322, 300), (292, 335), (272, 280)])
    lock_r = _poly((h, w), [(330, 105), (375, 120), (365, 300), (338, 260)])
    front_zone = fringe | lock_l | lock_c | lock_r
    buttons = np.zeros_like(fg)
    for cx, cy in [(228, 322), (214, 368), (188, 416)]:
        buttons |= (xx - cx) ** 2 + (yy - cy) ** 2 < 49
    detail_zone = buttons | _poly((h, w), [(275, 385), (338, 390), (335, 445), (275, 440)]) \
        | _poly((h, w), [(185, 300), (245, 285), (225, 450), (165, 445)]) \
        | ((yy > 425) & (xx > 80) & (xx < 350))
    masks = {}
    remaining = fg.copy()
    def take(name, m):
        nonlocal remaining
        masks[name] = masks.get(name, np.zeros_like(fg)) | (remaining & m)
        remaining = remaining & ~masks[name]
    # top visible first for partition; z order recorded separately
    take("facial_features", face & ((lum < 120) | ((r > 230) & (g < 160) & ((r - g) > 70))))
    take("front_hair", dark & front_zone)
    take("hand_screen_left", hand_l & skinish)
    take("hand_screen_right", hand_r & skinish)
    take("head_face_neck", (face | neck) & ~dark)
    take("plaid_fragment", plaid_zone & ~beige)
    take("cloth_detail", detail_zone & (beige | buttons))
    take("sleeve_screen_left", sleeve_l & beige)
    take("sleeve_screen_right", sleeve_r & beige)
    take("back_hair", dark)
    take("cardigan_torso", beige)
    # leftovers: nearest declared class by colour, never dropped
    take("head_face_neck", skinish)
    masks["back_hair"] |= remaining & dark
    remaining &= ~dark
    masks["cardigan_torso"] |= remaining
    return fg, masks

def manifest(img, fg, masks, src_hash, src_size):
    layers = []
    for z, (name, parent) in enumerate(LAYERS):
        m = masks[name]; ys, xs = np.where(m)
        layers.append({
            "name": name, "z_rank": z, "parent_joint": parent,
            "area_px": int(m.sum()),
            "bbox_480": [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())] if len(xs) else None,
            "centroid_480": [round(float(xs.mean()), 1), round(float(ys.mean()), 1)] if len(xs) else None,
            "mask_sha256": hashlib.sha256(m.tobytes()).hexdigest(),
            "source_map": "identity: pixel (x,y) <- reference resized 480 (x,y)",
            "depth": None, "depth_status": "UNKNOWN",
            "side": "UNKNOWN", "visibility": "VISIBLE_PARTIAL"})
    landmarks = {}
    for k, (x, y, st, unc) in LANDMARKS_480.items():
        landmarks[k] = {
            "xy_480": [x, y] if x is not None else None,
            "xy_source": [round(x * src_size[0] / SIZE), round(y * src_size[1] / SIZE)] if x is not None else None,
            "normalised": [round(x / SIZE, 4), round(y / SIZE, 4)] if x is not None else None,
            "status": st,
            "uncertainty_px_source": round(unc * src_size[0] / SIZE, 1) if unc else None}
    pivots = {k: {"xy_480": [x, y], "status": st,
                  "uncertainty_px_480": u,
                  "method": "inferred from visible sleeve/torso geometry"}
              for k, (x, y, st, u) in PIVOTS.items()}
    model = {
        "reference": REF, "reference_sha256": src_hash,
        "reference_size": list(src_size), "canvas": SIZE,
        "identity_law": "code never paints identity; reference pixels only",
        "full_meaning": "complete layered-volume model of visible waist-up avatar; not full body",
        "side": "UNKNOWN", "back": "UNKNOWN", "metric_depth": None,
        "below_crop": "UNKNOWN/absent", "layers": layers,
        "landmarks": landmarks, "joint_pivots": pivots,
        "foreground_px": int(fg.sum()),
        "partition_overlap_px": int(sum(masks[n].sum() for n, _ in LAYERS) - fg.sum()),
        "unassigned_fg_px": int(fg.sum() - np.logical_or.reduce(
            [masks[n] for n, _ in LAYERS]).sum()),
    }
    model["model_hash"] = hashlib.sha256(json.dumps(
        model, sort_keys=True).encode()).hexdigest()
    return model

def layer_disps(rig):
    from .rig import bone_disp
    out = {}
    for name, bones in LAYER_BONES.items():
        out[name] = np.mean([bone_disp(rig, b) for b in bones], axis=0)
    return out

def render(img, fg, masks, disps_t):
    """Composite back-to-front, each layer rigidly translated by its
    bone displacement (subpixel resampling of reference pixels).
    Revealed area = hole mask (UNKNOWN), never filled."""
    import cv2
    canvas = np.full_like(img, 255)
    covered = np.zeros(fg.shape, bool)
    field = np.zeros((*fg.shape, 2))
    for name, _ in LAYERS:
        d = disps_t[name]
        layer = np.where(masks[name][:, :, None], img, 255)
        alpha = masks[name].astype(np.float32)
        M = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
        moved = cv2.warpAffine(layer, M, (SIZE, SIZE),
                               borderValue=(255, 255, 255))
        moved_a = cv2.warpAffine(alpha, M, (SIZE, SIZE), borderValue=0)
        sel = moved_a > 0.5
        canvas[sel] = moved[sel]
        covered |= sel
        field[sel] = d
    holes = fg & ~covered
    return canvas, holes, field

def render_sequence(img, fg, masks, rig):
    disps = layer_disps(rig)
    frames, holes, fields = [], [], []
    for t in range(len(rig["keyframes"])):
        f, h, field = render(img, fg, masks,
                             {n: disps[n][t] for n in disps})
        frames.append(f); holes.append(h); fields.append(field)
    return np.stack(frames), holes, np.stack(fields), disps

"""Race-8: continuous articulated 2D character animation engine.

Every frame is a newly computed pose: keyframed channels -> FK skeleton
(+ two-bone IK for foot targets) -> spring secondary motion (hair,
skirt, cardigan hem) -> layered vector shapes attached to bones
(rendered by demo.html canvas; this module is the tested reference).

No crossfade, no morph, no whole-image transform. Code-drawn likeness
UNKNOWN; owner eye gate. Deterministic: pose(act, frame) is pure.
"""
import math

FPS = 60
GROUND_Y = 620.0
ROOT_X0, ROOT_Y0 = 360.0, 424.0  # pelvis centre at rest

# Bone lengths (px)
L = dict(torso=92.0, neck=26.0, head_r=46.0, upper_arm=74.0, forearm=66.0,
         hand=30.0, thigh=94.0, shin=90.0, foot=34.0)
SHOULDER_HALF, HIP_HALF = 40.0, 20.0

# Declared joint limits (degrees, channel space). Bar 1 checks these.
LIMITS = {
    "pelvis_tilt": (-25, 25), "torso": (-15, 75), "neck": (-35, 35),
    "head": (-40, 40),
    "shoulder_l": (-170, 170), "shoulder_r": (-170, 170),
    "elbow_l": (-150, 150), "elbow_r": (-150, 150),
    "wrist_l": (-70, 70), "wrist_r": (-70, 70),
    "hip_l": (-70, 70), "hip_r": (-70, 70),
    "knee_l": (-5, 130), "knee_r": (-130, 5),
    "ankle_l": (-45, 45), "ankle_r": (-45, 45),
}
# Channel conventions: angles in degrees. Torso/neck/head: lean from
# vertical, + = toward facing (+x). Limb segment angle: 0 = straight
# down, + = toward +x. Elbow/knee are relative bends (sign per side so
# flexion is anatomical: right elbow +, left elbow -, right knee -,
# left knee +; mirrored because limbs hang on opposite sides).

BASE = dict(root_x=0.0, root_y=0.0, pelvis_tilt=0.0, torso=2.0, neck=0.0,
            head=0.0, facing=1.0,
            shoulder_l=14.0, elbow_l=-18.0, wrist_l=0.0,
            shoulder_r=-14.0, elbow_r=18.0, wrist_r=0.0,
            hip_l=2.0, knee_l=4.0, ankle_l=0.0,
            hip_r=-2.0, knee_r=-4.0, ankle_r=0.0,
            eye_open=1.0, gaze_x=0.0, gaze_y=0.0, blush=0.35,
            mouth=0.0, brow=0.0, breath=0.0)


def _ease(u, kind):
    u = min(1.0, max(0.0, u))
    if kind == "linear":
        return u
    if kind == "in":
        return u * u
    if kind == "out":
        return 1 - (1 - u) ** 2
    if kind == "back":  # overshoot ease
        c = 1.70158
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    return u * u * (3 - 2 * u)  # smooth


# Keyframes: (frame, {channel: value}, ease_to_next)
# Anticipation = counter-move key before main move; overshoot = key
# past settle value, then settle key. Holds labelled in ACTS meta.
ACTS = {
    "idle": dict(frames=240, loop=True, holds=[], keys=[
        (0, {}, "smooth"),
        (60, dict(torso=5.5, head=4.0, root_y=2.0, shoulder_l=16.0,
                  shoulder_r=-16.0, gaze_x=0.3), "smooth"),
        (120, dict(torso=3.0, head=0.0, root_y=-1.0, gaze_x=-0.2), "smooth"),
        (180, dict(torso=5.0, head=3.0, root_y=2.0, root_x=3.0), "smooth"),
        (240, {}, "smooth"),
    ]),
    "hears_name": dict(frames=210, loop=False, holds=[(96, 132, "frozen shy hold (breath/tremble continue)")], keys=[
        (0, {}, "smooth"),
        (36, dict(gaze_x=0.2, head=3.0), "in"),                     # unaware
        (48, dict(root_y=7.0, torso=10.0, head=8.0, brow=0.4), "out"),   # anticipation crouch
        (60, dict(root_y=-9.0, torso=-4.0, neck=-8.0, head=-10.0,
                  shoulder_l=52.0, shoulder_r=-52.0, elbow_l=-72.0,
                  elbow_r=72.0, brow=1.0, mouth=0.7, blush=0.75,
                  eye_open=1.15), "smooth"),                        # startle overshoot up
        (78, dict(root_y=-2.0, torso=2.0, head=-2.0, shoulder_l=30.0,
                  shoulder_r=-30.0, elbow_l=-128.0, elbow_r=128.0,
                  wrist_l=-20.0, wrist_r=20.0, blush=0.95, mouth=0.25), "smooth"),  # hands to chin
        (96, dict(root_y=1.0, torso=7.0, head=9.0, gaze_x=-0.5,
                  gaze_y=0.5, blush=1.0, mouth=0.1, brow=0.3), "smooth"),
        (132, dict(root_y=1.0, torso=7.5, head=10.0, gaze_x=-0.55,
                   gaze_y=0.55, blush=1.0, mouth=0.12), "smooth"),  # labelled hold
        (168, dict(root_y=0.0, torso=5.0, head=4.0, shoulder_l=22.0,
                   shoulder_r=-22.0, elbow_l=-48.0, elbow_r=48.0,
                   gaze_x=0.35, gaze_y=0.1, blush=0.85, mouth=0.35), "smooth"),  # soft answer
        (210, dict(blush=0.6), "smooth"),
    ]),
    "shy_wave": dict(frames=240, loop=False, holds=[], keys=[
        (0, {}, "smooth"),
        (30, dict(root_y=4.0, torso=8.0, shoulder_r=-6.0, elbow_r=30.0,
                  head=6.0), "out"),                                # anticipation dip
        (54, dict(root_y=-3.0, torso=2.0, shoulder_r=-112.0,
                  elbow_r=-42.0, wrist_r=14.0, head=-4.0, blush=0.7,
                  mouth=0.4, gaze_x=0.5), "smooth"),                # arm up (arc)
        (78, dict(shoulder_r=-122.0, elbow_r=-56.0, wrist_r=-24.0,
                  head=-6.0, root_x=4.0), "smooth"),                # wave swing 1
        (102, dict(shoulder_r=-104.0, elbow_r=-34.0, wrist_r=26.0,
                   head=-2.0, root_x=-2.0), "smooth"),              # wave swing 2
        (126, dict(shoulder_r=-120.0, elbow_r=-52.0, wrist_r=-22.0,
                   head=-5.0, root_x=3.0, blush=0.85), "smooth"),   # wave swing 3, smaller
        (150, dict(shoulder_r=-102.0, elbow_r=-38.0, wrist_r=12.0,
                   root_x=0.0), "smooth"),
        (186, dict(shoulder_r=-44.0, elbow_r=66.0, wrist_r=0.0,
                   torso=6.0, head=7.0, gaze_x=-0.4, gaze_y=0.4,
                   blush=0.95, mouth=0.15), "smooth"),              # retreat shy
        (240, dict(blush=0.6), "smooth"),
    ]),
    "bow": dict(frames=240, loop=False, holds=[(108, 140, "bow hold (breath continues)")], keys=[
        (0, {}, "smooth"),
        (36, dict(root_y=-4.0, torso=0.0, head=-3.0), "in"),        # anticipation rise
        (84, dict(root_y=10.0, torso=52.0, neck=10.0, head=14.0,
                  pelvis_tilt=8.0, shoulder_l=30.0, shoulder_r=-30.0,
                  elbow_l=-8.0, elbow_r=8.0, knee_l=28.0, knee_r=-28.0, hip_l=-16.0, hip_r=16.0, gaze_y=0.7, blush=0.6), "smooth"),  # overshoot deep
        (108, dict(root_y=8.0, torso=46.0, head=12.0), "smooth"),   # settle (overshoot = 52 vs 46)
        (140, dict(root_y=8.5, torso=46.5, head=12.5), "smooth"),   # labelled hold
        (192, dict(root_y=-3.0, torso=1.0, head=-2.0, blush=0.8,
                   mouth=0.3), "smooth"),                           # rise overshoot
        (240, dict(blush=0.55), "smooth"),
    ]),
    "walk": dict(frames=240, loop=True, holds=[], keys=[  # legs via IK foot targets; upper body keyed
        (0, dict(root_x=0.0, root_y=12.0, torso=7.0, shoulder_l=34.0, shoulder_r=-14.0,
                 elbow_l=-26.0, elbow_r=14.0, head=3.0), "smooth"),
        (30, dict(root_x=5.0, root_y=8.0, shoulder_l=10.0, shoulder_r=-18.0), "smooth"),
        (60, dict(root_x=0.0, root_y=12.0, torso=7.0, shoulder_l=-14.0, shoulder_r=-34.0,
                  elbow_l=-14.0, elbow_r=26.0), "smooth"),
        (90, dict(root_x=-5.0, root_y=8.0, shoulder_l=10.0, shoulder_r=-18.0), "smooth"),
        (120, dict(root_x=0.0, root_y=12.0, torso=7.0, shoulder_l=34.0, shoulder_r=-14.0,
                   elbow_l=-26.0, elbow_r=14.0), "smooth"),
        (150, dict(root_x=5.0, root_y=8.0, shoulder_l=10.0, shoulder_r=-18.0), "smooth"),
        (180, dict(root_x=0.0, root_y=12.0, shoulder_l=-14.0, shoulder_r=-34.0,
                   elbow_l=-14.0, elbow_r=26.0), "smooth"),
        (210, dict(root_x=-5.0, root_y=8.0, shoulder_l=10.0, shoulder_r=-18.0), "smooth"),
        (240, dict(root_x=0.0, root_y=12.0, torso=7.0, shoulder_l=34.0, shoulder_r=-14.0,
                   elbow_l=-26.0, elbow_r=14.0), "smooth"),
    ]),
    "turn": dict(frames=210, loop=False, holds=[], keys=[
        (0, {}, "smooth"),
        (36, dict(root_y=5.0, torso=9.0, head=10.0, gaze_x=-0.6), "in"),  # anticipation crouch/look away
        (72, dict(facing=0.12, root_y=-6.0, torso=2.0, head=-4.0,
                  shoulder_l=34.0, shoulder_r=-10.0, hip_l=18.0,
                  hip_r=-14.0, knee_l=22.0, blush=0.55), "smooth"),  # profile mid-turn, hair swings
        (108, dict(facing=-1.0, root_y=0.0, torso=5.0, head=4.0,
                   shoulder_l=14.0, shoulder_r=-14.0, hip_l=2.0,
                   hip_r=-2.0, knee_l=4.0, gaze_x=-0.4, blush=0.7), "smooth"),  # now facing -x
        (144, dict(facing=-0.15, root_y=-5.0, head=-3.0,
                   shoulder_l=30.0, hip_r=-18.0, knee_r=-24.0), "smooth"),  # turn back through profile
        (180, dict(facing=1.0, root_y=2.0, torso=6.0, head=8.0,
                   blush=0.9, gaze_x=-0.5, gaze_y=0.45, mouth=0.2), "back"),  # settle overshoot shy
        (210, dict(blush=0.65), "smooth"),
    ]),
}
APEX = dict(idle=60, hears_name=78, shy_wave=78, bow=108, walk=0, turn=72)


def channels_at(act, frame):
    """Interpolated channel dict at integer frame (pure)."""
    spec = ACTS[act]
    f = frame % spec["frames"] if spec["loop"] else min(frame, spec["frames"])
    keys = spec["keys"]
    # expand partial keys into full poses (carry-forward from BASE)
    full, cur = [], dict(BASE)
    for kf, over, ease in keys:
        cur = {**cur, **over}
        full.append((kf, dict(cur), ease))
    if f <= full[0][0]:
        pose = dict(full[0][1])
    elif f >= full[-1][0]:
        pose = dict(full[-1][1])
    else:
        pose = dict(full[-1][1])
        for (f0, p0, ease), (f1, p1, _) in zip(full, full[1:]):
            if f0 <= f <= f1:
                u = _ease((f - f0) / max(1, f1 - f0), ease)
                pose = {k: p0[k] + (p1[k] - p0[k]) * u for k in p0}
                # arc lift: hands/feet channels get perpendicular lift via
                # root-independent wrist arc handled in FK (arc_amp below)
                pose["_arc_u"] = math.sin(math.pi * u)
                break
    pose.setdefault("_arc_u", 0.0)
    # breathing + micro tremble: guarantees no frozen picture, incl. holds
    t = frame / FPS
    pose["breath"] = math.sin(2 * math.pi * t / 3.6)
    pose["torso"] += 0.7 * pose["breath"]
    pose["root_y"] += 1.1 * pose["breath"]
    pose["shoulder_l"] += 0.8 * pose["breath"]
    pose["shoulder_r"] -= 0.8 * pose["breath"]
    if act == "hears_name" and 60 <= f <= 150:
        pose["head"] += 0.35 * math.sin(2 * math.pi * frame / 7.0)  # tremble
    # blink schedule (deterministic): blink every ~3.4 s, 7 frames
    ph = frame % 204
    if ph < 7 and act != "hears_name":
        pose["eye_open"] *= max(0.05, abs(ph - 3) / 3.0)
    if act == "idle" and 100 <= f <= 106:
        pose["eye_open"] = min(pose["eye_open"], max(0.05, abs(f - 103) / 3.0))
    return pose


def ik_2bone(root, target, l1, l2, bend_sign):
    """Two-bone IK. Returns (mid, end, err). bend_sign: +1 knee/elbow
    toward +x side of root->target line, -1 toward -x."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy)
    maxd = l1 + l2 - 1e-9
    if d > maxd:
        dx, dy = dx / d * maxd, dy / d * maxd
        d = maxd
    if d < 1e-9:
        dx, dy, d = 0.0, 1e-9, 1e-9
    a = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    ux, uy = dx / d, dy / d
    mid = (root[0] + a * ux + bend_sign * h * (-uy),
           root[1] + a * uy + bend_sign * h * ux)
    end = (root[0] + dx, root[1] + dy)
    err = math.hypot(end[0] - target[0], end[1] - target[1])
    return mid, end, err


# Walk gait: cycle 120 frames (2 steps). Treadmill: ground moves left
# at GROUND_SPEED px/frame; stance foot moves left at same speed
# relative to root, so stance foot is stationary relative to ground.
GAIT = dict(cycle=120, stride=72.0, lift=30.0, ground_speed=None)
GAIT["ground_speed"] = 2 * GAIT["stride"] / (GAIT["cycle"] / 2)  # stance duration 60f


def foot_targets(frame):
    """Walk foot targets (world) + stance flags. Phase per foot."""
    out = {}
    for side, phase0 in (("l", 0.0), ("r", 0.5)):
        ph = ((frame / GAIT["cycle"]) + phase0) % 1.0
        hip_x = ROOT_X0 + (HIP_HALF if side == "l" else -HIP_HALF)
        if ph < 0.5:  # stance: front -> back at ground speed
            u = ph / 0.5
            x = hip_x + GAIT["stride"] * (1 - 2 * u)
            y, stance = GROUND_Y, True
        else:         # swing: back -> front with arc lift
            u = (ph - 0.5) / 0.5
            x = hip_x + GAIT["stride"] * (-1 + 2 * u)
            y, stance = GROUND_Y - GAIT["lift"] * math.sin(math.pi * u), False
        out[side] = (x, y, stance)
    return out


def _down(angle_deg, length):
    a = math.radians(angle_deg)
    return (math.sin(a) * length, math.cos(a) * length)


def _up(angle_deg, length):
    a = math.radians(angle_deg)
    return (math.sin(a) * length, -math.cos(a) * length)


def _add(p, v):
    return (p[0] + v[0], p[1] + v[1])


def skeleton(act, frame):
    """FK (+IK legs in walk). Returns dict of joint positions + pose."""
    p = channels_at(act, frame)
    pelvis = (ROOT_X0 + p["root_x"], ROOT_Y0 + p["root_y"])
    chest = _add(pelvis, _up(p["pelvis_tilt"] + p["torso"], L["torso"]))
    neck = _add(chest, _up(p["pelvis_tilt"] + p["torso"] + p["neck"], L["neck"]))
    head_ang = p["pelvis_tilt"] + p["torso"] + p["neck"] + p["head"]
    head = _add(neck, _up(head_ang, L["head_r"] * 0.92))
    # shoulder/hip offsets perpendicular to torso, scaled by facing
    ta = math.radians(p["pelvis_tilt"] + p["torso"])
    perp = (math.cos(ta) * p["facing"], math.sin(ta) * 0.35)
    j = dict(pelvis=pelvis, chest=chest, neck=neck, head=head)
    for side, sgn in (("l", 1), ("r", -1)):
        j[f"shoulder_{side}"] = (chest[0] + sgn * SHOULDER_HALF * perp[0],
                                 chest[1] + sgn * SHOULDER_HALF * perp[1] + 4)
        j[f"hip_{side}"] = (pelvis[0] + sgn * HIP_HALF * perp[0],
                            pelvis[1] + sgn * HIP_HALF * perp[1] + 6)
        # arm FK with arc lift on wrist during transitions
        a1 = p[f"shoulder_{side}"]
        elbow = _add(j[f"shoulder_{side}"], _down(a1, L["upper_arm"]))
        a2 = a1 + p[f"elbow_{side}"]
        wrist = _add(elbow, _down(a2, L["forearm"]))
        wrist = (wrist[0], wrist[1] - 14.0 * p["_arc_u"] *
                 (1 if act in ("shy_wave", "hears_name") else 0.3))
        a3 = a2 + p[f"wrist_{side}"]
        j[f"elbow_{side}"], j[f"wrist_{side}"] = elbow, wrist
        j[f"hand_{side}"] = _add(wrist, _down(a3, L["hand"]))
        if act == "walk":
            tx, ty, stance = foot_targets(frame)[side]
            # root_x weight shift moves pelvis; foot target world-fixed gait
            knee, ankle, _ = ik_2bone(j[f"hip_{side}"], (tx, ty - 10),
                                      L["thigh"], L["shin"], bend_sign=1)
            j[f"knee_{side}"], j[f"ankle_{side}"] = knee, ankle
            j[f"toe_{side}"] = (ankle[0] + L["foot"] * 0.8, ty)
            j[f"stance_{side}"] = stance
        else:
            h1 = p[f"hip_{side}"]
            knee = _add(j[f"hip_{side}"], _down(h1, L["thigh"]))
            h2 = h1 + p[f"knee_{side}"]
            ankle = _add(knee, _down(h2, L["shin"]))
            j[f"knee_{side}"], j[f"ankle_{side}"] = knee, ankle
            j[f"toe_{side}"] = (ankle[0] + L["foot"] * 0.8 * (1 if p["facing"] >= 0 else -1),
                                ankle[1] + 6)
            j[f"stance_{side}"] = ankle[1] + 6 >= GROUND_Y - 14
    j["pose"] = p
    j["head_angle"] = head_ang
    return j


class Springs:
    """Deterministic secondary motion: hair strands, skirt, cardigan.
    Stepped from frame 0 each query (pure function of act+frame)."""

    def __init__(self):
        self.reset()

    def reset(self):
        # 7 hair strands x 4 points, rest offsets from head centre
        self.hair = []
        for i in range(7):
            ox = -54 + i * 18
            pts = [(ROOT_X0 + ox, 248 + s * 52) for s in range(4)]
            self.hair.append([list(q) for q in pts])
        self.hair_v = [[[0.0, 0.0] for _ in range(4)] for _ in range(7)]
        self.skirt = [[ROOT_X0 - 56 + i * 16, 534.0] for i in range(8)]
        self.skirt_v = [[0.0, 0.0] for _ in range(8)]
        self.hem = [[ROOT_X0 - 48, 518.0], [ROOT_X0 + 48, 518.0]]
        self.hem_v = [[0.0, 0.0], [0.0, 0.0]]

    def _step_chain(self, pts, vels, anchor, seg, stiff, damp, gravity=0.55):
        prev = anchor
        for i in range(len(pts)):
            rest = (prev[0], prev[1] + seg)
            for ax in (0, 1):
                f = stiff * (rest[ax] - pts[i][ax])
                vels[i][ax] = (vels[i][ax] + f) * damp
            vels[i][1] += gravity * (0.35 if i == 0 else 0.55)
            pts[i][0] += vels[i][0]
            pts[i][1] += vels[i][1]
            # segment length constraint (verlet-ish projection)
            dx, dy = pts[i][0] - prev[0], pts[i][1] - prev[1]
            d = math.hypot(dx, dy) or 1e-9
            pts[i][0] = prev[0] + dx / d * seg
            pts[i][1] = prev[1] + dy / d * seg
            prev = tuple(pts[i])

    def simulate(self, act, frame):
        self.reset()
        prev_head = None
        for f in range(frame + 1):
            sk = skeleton(act, f)
            head, pelvis, chest = sk["head"], sk["pelvis"], sk["chest"]
            facing = sk["pose"]["facing"]
            for i in range(7):
                ox = (-54 + i * 18) * max(0.25, abs(facing))
                anchor = (head[0] + ox - 10 * facing, head[1] - 26 + abs(i - 3) * 4)
                self._step_chain(self.hair[i], self.hair_v[i], anchor,
                                 seg=52, stiff=0.16, damp=0.86)
            for i in range(8):
                ox = (-56 + i * 16) * max(0.3, abs(facing))
                anchor = (pelvis[0] + ox, pelvis[1] + 88)
                wrap = [self.skirt[i]]
                self._step_chain(wrap, [self.skirt_v[i]], anchor,
                                 seg=30, stiff=0.30, damp=0.80, gravity=0.3)
                self.skirt[i] = wrap[0]
            for i, sgn in enumerate((-1, 1)):
                anchor = (pelvis[0] + sgn * 48 * max(0.3, abs(facing)),
                          pelvis[1] + 40)
                wrap = [self.hem[i]]
                self._step_chain(wrap, [self.hem_v[i]], anchor,
                                 seg=18, stiff=0.26, damp=0.82, gravity=0.3)
                self.hem[i] = wrap[0]
            prev_head = head
        return dict(hair=[[tuple(q) for q in s] for s in self.hair],
                    skirt=[tuple(q) for q in self.skirt],
                    hem=[tuple(q) for q in self.hem])


def pose_vector(act, frame):
    sk = skeleton(act, frame)
    names = ["pelvis", "chest", "head", "shoulder_l", "elbow_l", "wrist_l",
             "shoulder_r", "elbow_r", "wrist_r", "hip_l", "knee_l",
             "ankle_l", "hip_r", "knee_r", "ankle_r"]
    v = []
    for n in names:
        v += [sk[n][0] / 720.0, sk[n][1] / 720.0]
    v += [sk["pose"]["blush"], sk["pose"]["eye_open"]]
    return v

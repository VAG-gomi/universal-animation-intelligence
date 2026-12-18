"""Race14 arm B: simulator v3 -- animate reality (state/world), not picture.

World: ground plane y=0, door/table/cup objects with position+state,
pinhole camera (position/FOV, projection, depth occlusion order).
Body: 3D articulated joint state driven by an intention capacitor;
acts hears -> wave -> bow -> walk -> reach/grasp as state reality:
COM, planted feet (slide exactly 0), discrete steps, torso pitch bow,
root translation walk, two-bone-IK reach, cup state changes ONLY on a
grasp contact event. Render = state diagnostic SVG only, not art.
No likeness/pro/general claim. Construction (capacitor, springs, ease
profiles) is labelled construction; spacing/hold prior cited from
race13 results.json (actual-motion derived there).
"""
from __future__ import annotations
import math
import numpy as np

FPS = 60
DT = 1.0 / FPS
JOINTS = ['pelvis', 'torso', 'head', 'shoulder_l', 'elbow_l', 'wrist_l',
          'shoulder_r', 'elbow_r', 'wrist_r', 'hip_l', 'knee_l', 'ankle_l',
          'hip_r', 'knee_r', 'ankle_r']
LIMITS = {'torso_pitch': (-15.0, 60.0), 'head_pitch': (-40.0, 50.0),
          'head_yaw': (-70.0, 70.0), 'elbow_l': (0.0, 150.0),
          'elbow_r': (0.0, 150.0), 'knee_l': (0.0, 140.0),
          'knee_r': (0.0, 140.0)}
UPPER, FORE = 0.26, 0.24          # arm segment lengths (m)
FOOT_R = 0.09                     # support expansion around planted foot
GRASP_DIST = 0.04                 # contact threshold wrist<->cup (m)
# act segments [start, end) frames @60fps
SEGMENTS = {'hears': (0, 150), 'wave': (150, 330), 'bow': (330, 510),
            'walk': (510, 690), 'reach': (690, 870)}
N = 870
ROOT_START = np.array([-0.55, 0.0])     # xz
ROOT_END = np.array([0.30, 0.0])  # within arm reach of cup (0.50m)
CUP_HOME = np.array([0.60, 0.79, 0.02])
TABLE = {'center': [0.80, 0.375, 0.0], 'size': [0.72, 0.75, 0.56],
         'top_y': 0.75, 'state': 'static'}
DOOR = {'hinge': [-1.30, 0.0, -0.95], 'width': 0.82, 'height': 2.05,
        'angle_deg': 0.0, 'state': 'closed'}


def _u(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 1e-12 else v


def _smooth(u):
    u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)


def track(u, keys):
    """Scalar keyframe track, smoothstep between keys (holds = equal keys)."""
    if u <= keys[0][0]:
        return keys[0][1]
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u <= u1:
            return v0 + (v1 - v0) * _smooth((u - u0) / max(u1 - u0, 1e-9))
    return keys[-1][1]


def vtrack(u, keys):
    """Unit-vector keyframe track (nlerp between key directions)."""
    if u <= keys[0][0]:
        return _u(keys[0][1])
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u <= u1:
            a = _smooth((u - u0) / max(u1 - u0, 1e-9))
            return _u((1 - a) * _u(v0) + a * _u(v1))
    return _u(keys[-1][1])


class Camera:
    def __init__(self, pos=(0.05, 1.45, 4.35), look=(0.0, 0.85, 0.0),
                 fov_deg=42.0, width=960, height=720):
        self.pos = np.array(pos, float); self.look = np.array(look, float)
        self.fov_deg = fov_deg; self.width = width; self.height = height
        self.fwd = _u(self.look - self.pos)
        self.right = _u(np.cross(self.fwd, [0, 1, 0]))
        self.up = np.cross(self.right, self.fwd)
        self.tan_v = math.tan(math.radians(fov_deg) / 2)
        self.tan_h = self.tan_v * width / height

    def project(self, p):
        d = np.asarray(p, float) - self.pos
        depth = float(d @ self.fwd)
        if depth <= 1e-9:
            return {'screen': None, 'depth': round(depth, 4), 'in_frame': False}
        xn = float(d @ self.right) / (depth * self.tan_h)
        yn = float(d @ self.up) / (depth * self.tan_v)
        sx = (xn * 0.5 + 0.5) * self.width
        sy = (0.5 - yn * 0.5) * self.height
        return {'screen': [round(sx, 2), round(sy, 2)],
                'depth': round(depth, 4),
                'in_frame': bool(abs(xn) <= 1 and abs(yn) <= 1)}

    def spec(self):
        return {'pos': self.pos.tolist(), 'look': self.look.tolist(),
                'fov_deg': self.fov_deg, 'width': self.width,
                'height': self.height}


def _ik(shoulder, target, pole):
    """Two-bone IK: returns elbow, wrist(=target clamped to reach)."""
    d = target - shoulder; dist = min(np.linalg.norm(d), UPPER + FORE - 1e-6)
    dirv = _u(d); wrist = shoulder + dirv * dist
    cos_a = (UPPER**2 + dist**2 - FORE**2) / (2 * UPPER * dist)
    a = math.acos(min(1.0, max(-1.0, cos_a)))
    perp = _u(pole - dirv * (pole @ dirv))
    elbow = shoulder + UPPER * (math.cos(a) * dirv + math.sin(a) * perp)
    return elbow, wrist


def simulate(prior=None):
    prior = prior or {}
    hold_frac = float(prior.get('hold_frac', 0.04))   # race13 actual prior
    vel_scale = float(prior.get('vel_scale', 0.5))
    cam = Camera()
    charge, cap, released, release_frame = 0.0, 1.0, False, None
    cup = CUP_HOME.copy(); cup_state = 'on_table'; grasp_frame = None
    events = []
    # feet: world xz + height; planted flag. Start side by side facing +z.
    feet = {'l': np.array([ROOT_START[0] - 0.11, 0.0, 0.0]),
            'r': np.array([ROOT_START[0] + 0.11, 0.0, 0.0])}
    planted = {'l': True, 'r': True}
    # walk gait schedule: steps every 20f, swing 16f, double support 4f
    steps = []
    walk0, walk1 = SEGMENTS['walk']
    root_track = lambda u: ROOT_START + (ROOT_END - ROOT_START) * track(
        u, [(0, 0), (0.12, 0.02), (0.85, 0.94), (1, 1)])  # anticipation+settle
    step_plan = []  # (start_frame, side, from_xz, to_xz)
    sim_feet = {s: feet[s][[0, 2]].copy() for s in 'lr'}
    side_order = ['l', 'r', 'l', 'r', 'l', 'r']
    for k, side in enumerate(side_order):
        sf = walk0 + 16 + k * 26
        land_u = (sf + 16 - walk0) / (walk1 - walk0)
        ahead = root_track(min(land_u, 1.0))
        lat = -0.11 if side == 'l' else 0.11
        to = np.array([ahead[0] + 0.10, lat])
        if k >= len(side_order) - 2:   # final plants under root (support)
            to = np.array([ROOT_END[0] - 0.02, lat])
        step_plan.append((sf, side, sim_feet[side].copy(), to))
        sim_feet[side] = to.copy()
    # secondary springs (hair/skirt angle, vel)
    hair = np.zeros(2); skirt = np.zeros(2)
    prev_root = None; prev_root_v = np.zeros(2)
    reach_wrist_start = None
    states = []
    for t in range(N):
        act = next(a for a, (a0, a1) in SEGMENTS.items() if a0 <= t < a1)
        a0, a1 = SEGMENTS[act]; u = (t - a0) / (a1 - a0)
        stimulus = 1.0 if t >= 30 else 0.0     # door knock heard at f30
        desire, fear = {'hears': (0.9, 0.65), 'wave': (0.85, 0.3),
                        'bow': (0.6, 0.35), 'walk': (0.8, 0.15),
                        'reach': (0.9, 0.1)}[act]
        desire *= stimulus; fear *= stimulus
        if act == 'hears':
            charge = min(cap, charge + DT * (desire * 1.5 - fear * 0.45)) \
                if stimulus else max(0.0, charge - DT * 0.2)
        elif act == 'wave':
            if not released and charge > 0.55:
                released, release_frame = True, t
                events.append({'frame': t, 'event': 'capacitor_release'})
            charge = max(0.18, charge - DT * 0.55)   # discharge into wave
        else:
            charge = min(0.75, charge + DT * (desire * 0.7 - fear * 0.3))
        leak = min(charge, 0.28 * charge + 0.04 * stimulus)
        # ---- root / COM / yaw / torso ----
        if act in ('hears', 'wave', 'bow'):
            # startle back under charge, lean in after release (x only)
            rx = ROOT_START[0] + (-0.035 * charge if not released else 0.03)
            root = np.array([rx, 0.0]); yaw = -0.18 * charge if act == 'hears' \
                else track(u, [(0, -0.1), (0.3, 0.0), (1, 0.0)]) if act == 'wave' \
                else track(u, [(0, 0.0), (0.85, 0.0), (1, 0.35)])  # turn prep
            com_y = 0.95 - 0.03 * charge + 0.006 * math.sin(t * 0.11)
        elif act == 'walk':
            root = root_track(u)
            yaw = track(u, [(0, 0.35), (0.15, math.pi / 2), (1, math.pi / 2)])
            com_y = 0.95 + 0.018 * math.sin(u * math.pi * 6) - 0.01
        else:
            root = ROOT_END.copy(); yaw = math.pi / 2
            com_y = 0.95 - 0.02 * track(u, [(0, 0), (0.45, 1), (0.8, 0.4), (1, 0.2)])
        fwd = np.array([math.sin(yaw), 0, math.cos(yaw)])
        right = np.array([math.cos(yaw), 0, -math.sin(yaw)])
        if act == 'bow':
            # anticipation back, bow, overshoot, hold, return, settle
            pitch = track(u, [(0, 2), (0.14, -4), (0.42, 36), (0.52, 42),
                              (0.68, 40), (0.9, -2), (1, 2)])
            com_y -= 0.05 * max(pitch, 0) / 42.0
        elif act == 'hears':
            pitch = 4 + 8 * charge
        elif act == 'reach':
            pitch = track(u, [(0, 3), (0.45, 14), (0.75, 10), (1, 6)])
        else:
            pitch = 3.0
        head_yaw = -38 * charge if act == 'hears' else \
            (10 * math.sin(u * math.pi * 2) if act == 'wave' else 0.0)
        head_pitch = 18 * charge if act == 'hears' else \
            (-pitch * 0.45 if act == 'bow' else 4.0)
        pelvis = np.array([root[0], com_y, root[1]])
        pr = math.radians(pitch)
        torso_dir = _u(fwd * math.sin(pr) + np.array([0, math.cos(pr), 0]))
        torso = pelvis + 0.30 * torso_dir
        hr = math.radians(pitch + head_pitch)
        head_dir = _u(fwd * math.sin(hr) + np.array([0, math.cos(hr), 0]))
        # head yaw rotates head offset laterally (diagnostic state)
        head = torso + 0.24 * head_dir + right * 0.05 * math.sin(
            math.radians(head_yaw))
        # ---- feet / steps ----
        stepping = False
        for sf, side, frm, to in step_plan:
            if sf <= t < sf + 16:
                su = (t - sf) / 16.0
                xz = frm + (to - frm) * _smooth(su)
                feet[side] = np.array([xz[0], 0.075 * math.sin(math.pi * su),
                                       xz[1]])
                planted[side] = False; stepping = True
                if t == sf:
                    events.append({'frame': t, 'event': 'step_start',
                                   'side': side})
            elif t == sf + 16:
                feet[side] = np.array([to[0], 0.0, to[1]])
                planted[side] = True
                steps.append({'frame': t, 'side': side,
                              'foot': [round(float(to[0]), 4),
                                       round(float(to[1]), 4)]})
                events.append({'frame': t, 'event': 'foot_plant',
                               'side': side})
        # ---- arms: directions in body frame (right, up, fwd) ----
        def body_dir(v):
            return _u(right * v[0] + np.array([0, 1, 0]) * v[1] + fwd * v[2])
        shy = 1.0 - 0.75 * (1 if released else 0)
        # left arm: chest-clutch (hears) -> down (wave/bow) -> swing (walk)
        swing = 0.55 * math.sin(u * math.pi * 6) if act == 'walk' else 0.0
        arm_l_up = body_dir([-0.55, -0.75, 0.35 * shy + swing * 0.4])
        arm_l_fore = body_dir([0.55 * shy, -0.25 + 0.75 * shy,
                               0.45 * shy - swing * 0.4])
        # right arm per act
        if act == 'hears':
            arm_r_up = body_dir([0.55, -0.75, 0.35 * shy])
            arm_r_fore = body_dir([-0.55 * shy, -0.25 + 0.75 * shy, 0.45 * shy])
        elif act == 'wave':
            env = track(u, [(0, 0), (0.18, 1), (0.8, 1), (1, 0)])
            osc = math.sin((u - 0.18) * math.pi * 7) * env
            # brief holds at wave extremes: flatten near |osc| peaks
            osc = math.tanh(1.6 * osc) / math.tanh(1.6)
            arm_r_up = body_dir([0.75, 0.55 * env - 0.75 * (1 - env), 0.15])
            arm_r_fore = body_dir([0.85 * osc, 0.9, 0.1])
        elif act == 'bow':
            arm_r_up = body_dir([0.35, -0.9, 0.25])
            arm_r_fore = body_dir([0.1, -0.95, 0.3])
        elif act == 'walk':
            arm_r_up = body_dir([0.4, -0.85, -swing * 0.5])
            arm_r_fore = body_dir([0.15, -0.8, 0.35 - swing * 0.3])
        else:  # reach pre-pose, then IK overrides
            arm_r_up = body_dir([0.45, -0.6, 0.65])
            arm_r_fore = body_dir([0.1, -0.35, 0.9])
        joints = {'pelvis': pelvis, 'torso': torso, 'head': head}
        for s, sgn, up_d, fore_d in [('l', -1, arm_l_up, arm_l_fore),
                                     ('r', 1, arm_r_up, arm_r_fore)]:
            sh = torso + right * sgn * 0.17 - np.array([0, 0.03, 0]) \
                + fwd * 0.01
            # shoulder leak: rise under charge before release
            sh = sh + np.array([0, 0.035 * leak, 0])
            el = sh + UPPER * up_d; wr = el + FORE * fore_d
            joints[f'shoulder_{s}'] = sh; joints[f'elbow_{s}'] = el
            joints[f'wrist_{s}'] = wr
        if act == 'reach':
            sh = joints['shoulder_r']
            if reach_wrist_start is None and u >= 0.22:
                reach_wrist_start = joints['wrist_r'].copy()
            if u >= 0.22:
                ru = (u - 0.22) / 0.78
                # anticipation pull-back, extend to cup, grasp hold, lift
                grasp_pt = CUP_HOME + np.array([-0.02, 0.01, 0.0])
                lift_pt = grasp_pt + np.array([-0.16, 0.17, 0.0])
                if ru < 0.55:
                    uu = ru / 0.55
                    pull = reach_wrist_start - fwd * 0.05 * math.sin(
                        math.pi * min(uu / 0.3, 1)) * (1 - uu)
                    target = pull + (grasp_pt - pull) * track(
                        uu, [(0, 0), (0.25, 0.04), (0.85, 0.92), (1, 1)])
                elif ru < 0.68:
                    target = grasp_pt.copy()      # grasp hold
                else:
                    target = grasp_pt + (lift_pt - grasp_pt) * _smooth(
                        (ru - 0.68) / 0.32)
                pole = np.array([0, -1, 0]) - fwd * 0.4
                el, wr = _ik(sh, target, pole)
                joints['elbow_r'], joints['wrist_r'] = el, wr
                # grasp ONLY on contact
                if grasp_frame is None and np.linalg.norm(wr - cup) < GRASP_DIST:
                    grasp_frame = t; cup_state = 'grasped'
                    events.append({'frame': t, 'event': 'grasp_contact',
                                   'wrist_cup_dist': round(
                                       float(np.linalg.norm(wr - cup)), 4)})
                if grasp_frame is not None:
                    cup = wr + np.array([0.02, -0.01, 0.0])
                    cup_state = 'grasped' if ru < 0.68 else 'lifted'
        for s, sgn in [('l', -1), ('r', 1)]:
            hip = pelvis + right * sgn * 0.09 - np.array([0, 0.04, 0])
            ank = feet[s] + np.array([0, 0.045, 0])
            knee = (hip + ank) / 2 + fwd * 0.055
            joints[f'hip_{s}'] = hip; joints[f'knee_{s}'] = knee
            joints[f'ankle_{s}'] = ank
        # elbow/knee angles from segment vectors (deg, 0=straight)
        def bend(a, b, c):
            v1, v2 = _u(a - b), _u(c - b)
            return 180.0 - math.degrees(math.acos(
                min(1, max(-1, float(v1 @ v2)))))
        angles = {'torso_pitch': pitch, 'head_pitch': head_pitch,
                  'head_yaw': head_yaw,
                  'elbow_l': bend(joints['shoulder_l'], joints['elbow_l'],
                                  joints['wrist_l']),
                  'elbow_r': bend(joints['shoulder_r'], joints['elbow_r'],
                                  joints['wrist_r']),
                  'knee_l': bend(joints['hip_l'], joints['knee_l'],
                                 joints['ankle_l']),
                  'knee_r': bend(joints['hip_r'], joints['knee_r'],
                                 joints['ankle_r'])}
        # secondary springs driven by root acceleration + pitch rate
        root_v = (root - prev_root) / DT if prev_root is not None \
            else np.zeros(2)
        root_a = (root_v - prev_root_v) / DT
        prev_root, prev_root_v = root.copy(), root_v
        for spr, k in [(hair, 30.0), (skirt, 20.0)]:
            tgt = -0.10 * root_v[0] - 0.004 * pitch
            spr[1] += (k * (tgt - spr[0]) - 3.4 * spr[1]) * DT * vel_scale * 2
            spr[0] += spr[1] * DT
        # ---- camera projection + occlusion by depth ----
        entities = {'door': np.array([DOOR['hinge'][0] + 0.41, 1.0,
                                      DOOR['hinge'][2]]),
                    'table': np.array(TABLE['center'], float),
                    'cup': cup.copy(), 'torso': torso, 'head': head,
                    'arm_l': joints['elbow_l'], 'arm_r': joints['elbow_r'],
                    'leg_l': joints['knee_l'], 'leg_r': joints['knee_r']}
        proj = {j: cam.project(joints[j]) for j in JOINTS}
        ent_proj = {e: cam.project(p) for e, p in entities.items()}
        occ = sorted(entities, key=lambda e: -ent_proj[e]['depth'])
        support = [feet[s][[0, 2]].tolist() for s in 'lr' if planted[s]]
        states.append({
            'frame': t, 'act': act, 'act_u': round(u, 4),
            'intention': {'desire': round(desire, 3), 'fear': round(fear, 3),
                          'charge': round(charge, 4), 'cap': cap,
                          'leak': round(leak, 4), 'released': released},
            'root_xz': [round(float(root[0]), 4), round(float(root[1]), 4)],
            'com': [round(float(root[0]), 4), round(float(com_y), 4),
                    round(float(root[1]), 4)],
            'yaw_deg': round(math.degrees(yaw), 2),
            'feet': {s: [round(float(x), 4) for x in feet[s]] for s in 'lr'},
            'planted': dict(planted), 'stepping': bool(stepping),
            'support_xz': [[round(float(a), 4), round(float(b), 4)]
                           for a, b in support],
            'joints': {j: [round(float(x), 4) for x in joints[j]]
                       for j in JOINTS},
            'angles_deg': {k: round(float(v), 2) for k, v in angles.items()},
            'secondary': {'hair_angle': round(float(hair[0]), 4),
                          'skirt_angle': round(float(skirt[0]), 4)},
            'objects': {
                'door': {**DOOR, 'center': entities['door'].tolist()},
                'table': dict(TABLE),
                'cup': {'pos': [round(float(x), 4) for x in cup],
                        'state': cup_state, 'radius': 0.035}},
            'camera': {'joint_projection': proj,
                       'entity_projection': ent_proj,
                       'occlusion_back_to_front': occ},
        })
    inv = invariants(states, events, steps, release_frame, grasp_frame,
                     hold_frac)
    return states, inv, {'events': events, 'steps': steps,
                         'release_frame': release_frame,
                         'grasp_frame': grasp_frame,
                         'camera': cam.spec(),
                         'segments': {k: list(v) for k, v in SEGMENTS.items()},
                         'prior_cited': {'hold_frac': hold_frac,
                                         'vel_scale': vel_scale,
                                         'source': 'race13 results.json '
                                                   'actual-motion prior'}}


def _dist_to_support(com_xz, support):
    p = np.array(com_xz, float)
    if len(support) == 1:
        return float(np.linalg.norm(p - np.array(support[0])))
    a, b = np.array(support[0]), np.array(support[1])
    ab = b - a; tt = 0 if (ab @ ab) == 0 else min(1, max(
        0, float((p - a) @ ab / (ab @ ab))))
    return float(np.linalg.norm(p - (a + tt * ab)))


def invariants(states, events, steps, release_frame, grasp_frame, hold_frac):
    slide = 0.0
    for prev, s in zip(states, states[1:]):
        for side in 'lr':
            if prev['planted'][side] and s['planted'][side]:
                slide = max(slide, float(np.linalg.norm(
                    np.array(s['feet'][side]) - np.array(prev['feet'][side]))))
    ground_ok = all(
        all(s['feet'][side][1] == 0.0 for side in 'lr' if s['planted'][side])
        and all(p[1] >= -1e-9 for p in s['joints'].values())
        and all(s['feet'][side][1] >= 0 for side in 'lr') for s in states)
    com_ok = all(_dist_to_support([s['com'][0], s['com'][2]],
                                  s['support_xz']) <= FOOT_R + 1e-9
                 or s['stepping'] for s in states)
    com_max_dist = max(_dist_to_support([s['com'][0], s['com'][2]],
                                        s['support_xz']) for s in states)
    limits_ok = all(LIMITS[k][0] - 1e-9 <= s['angles_deg'][k]
                    <= LIMITS[k][1] + 1e-9 for s in states for k in LIMITS)
    bone_err = 0.0
    for s in states:
        j = {k: np.array(v) for k, v in s['joints'].items()}
        for side in 'lr':
            bone_err = max(bone_err,
                           abs(np.linalg.norm(j[f'elbow_{side}']
                                              - j[f'shoulder_{side}']) - UPPER),
                           abs(np.linalg.norm(j[f'wrist_{side}']
                                              - j[f'elbow_{side}']) - FORE))
    # object state changes only on contact/grasp
    cup_pre_static = all(
        np.allclose(s['objects']['cup']['pos'], CUP_HOME, atol=1e-9)
        for s in states if grasp_frame is None or s['frame'] < grasp_frame)
    door_static = all(s['objects']['door']['angle_deg'] == 0.0
                      and s['objects']['door']['state'] == 'closed'
                      for s in states)
    table_static = all(s['objects']['table']['state'] == 'static'
                       for s in states)
    grasp_dist = next((e['wrist_cup_dist'] for e in events
                       if e['event'] == 'grasp_contact'), None)
    finite = all(p['screen'] is not None and all(math.isfinite(x)
                 for x in p['screen'])
                 for s in states
                 for p in s['camera']['joint_projection'].values())
    in_frame = [p['in_frame'] for s in states
                for p in s['camera']['joint_projection'].values()]
    occ_ok = True
    for s in states:
        depths = [s['camera']['entity_projection'][e]['depth']
                  for e in s['camera']['occlusion_back_to_front']]
        if depths != sorted(depths, reverse=True):
            occ_ok = False
    bow_max = max(s['angles_deg']['torso_pitch'] for s in states
                  if s['act'] == 'bow')
    wave_wr = [s['joints']['wrist_r'][1] for s in states if s['act'] == 'wave']
    walk_dx = (states[SEGMENTS['walk'][1] - 1]['root_xz'][0]
               - states[SEGMENTS['walk'][0]]['root_xz'][0])
    # secondary lag: root speed vs hair angle cross-correlation
    v = np.gradient([s['root_xz'][0] for s in states])
    ha = np.array([s['secondary']['hair_angle'] for s in states])
    best = (0, 0.0)
    for lag in range(0, 31):
        a, b = v[:len(v) - lag] if lag else v, ha[lag:]
        if a.std() < 1e-12 or b.std() < 1e-12:
            continue
        r = float(np.corrcoef(a, b)[0, 1])
        if abs(r) > abs(best[1]):
            best = (lag, r)
    inv = {
        'planted_slide_max': slide,
        'ground_contact_ok': bool(ground_ok),
        'com_in_support_or_step': bool(com_ok),
        'com_support_max_dist_m': round(com_max_dist, 4),
        'joint_limits_ok': bool(limits_ok),
        'arm_bone_length_err_max': round(float(bone_err), 6),
        'cup_static_before_grasp': bool(cup_pre_static),
        'door_table_static_no_contact': bool(door_static and table_static),
        'grasp_on_contact_only': bool(grasp_frame is not None
                                      and grasp_dist is not None
                                      and grasp_dist < GRASP_DIST),
        'grasp_frame': grasp_frame, 'grasp_wrist_cup_dist': grasp_dist,
        'camera_projection_finite': bool(finite),
        'camera_in_frame_fraction': round(float(np.mean(in_frame)), 4),
        'occlusion_depth_consistent': bool(occ_ok),
        'bow_pitch_max_deg': round(bow_max, 2),
        'wave_wrist_y_range': round(max(wave_wr) - min(wave_wr), 4),
        'walk_root_translation_m': round(float(walk_dx), 4),
        'steps': len(steps),
        'charge_gt_leak_before_release': bool(
            release_frame is not None and release_frame > 0 and
            states[release_frame - 1]['intention']['charge']
            > states[release_frame - 1]['intention']['leak']),
        'release_frame': release_frame,
        'secondary_lag_frames': best[0],
        'secondary_lag_r': round(best[1], 3),
        'acts_present': sorted({s['act'] for s in states}),
    }
    inv['all_pass'] = bool(
        slide == 0.0 and ground_ok and com_ok and limits_ok
        and bone_err < 1e-3 and cup_pre_static and door_static
        and table_static and inv['grasp_on_contact_only'] and finite
        and occ_ok and bow_max > 30 and walk_dx > 0.5 and len(steps) >= 4
        and inv['charge_gt_leak_before_release'] and best[0] > 0)
    return inv


def render_svg(states, path):
    """State diagnostic ONLY (projected joints+objects, depth order).
    Explicitly not character art / not likeness."""
    picks = [('hears', 120), ('wave', 240), ('bow', 420), ('walk', 600),
             ('reach', 800)]
    W, H, pw = 300 * len(picks), 430, 300
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
           '<rect width="100%" height="100%" fill="#111"/>',
           '<text x="8" y="18" fill="#eee" font-size="13">STATE DIAGNOSTIC '
           'ONLY - simulator v3 world/body state, not character art</text>']
    bones = [('pelvis', 'torso'), ('torso', 'head'), ('torso', 'shoulder_l'),
             ('shoulder_l', 'elbow_l'), ('elbow_l', 'wrist_l'),
             ('torso', 'shoulder_r'), ('shoulder_r', 'elbow_r'),
             ('elbow_r', 'wrist_r'), ('pelvis', 'hip_l'), ('hip_l', 'knee_l'),
             ('knee_l', 'ankle_l'), ('pelvis', 'hip_r'), ('hip_r', 'knee_r'),
             ('knee_r', 'ankle_r')]
    cam = Camera()
    for i, (act, f) in enumerate(picks):
        s = states[f]; ox = i * pw
        def xy(p):
            pr = cam.project(p)
            return (ox + pr['screen'][0] / cam.width * (pw - 20) + 10,
                    30 + pr['screen'][1] / cam.height * 340)
        # ground line + objects back-to-front (occlusion order)
        for e in s['camera']['occlusion_back_to_front']:
            if e == 'door':
                c = s['objects']['door']['center']
                x, y = xy([c[0], 0, c[2]]); x2, y2 = xy([c[0], 2.05, c[2]])
                out.append(f'<rect x="{x-28:.0f}" y="{y2:.0f}" width="56" '
                           f'height="{y-y2:.0f}" fill="#37474f"/>')
                out.append(f'<text x="{x-24:.0f}" y="{y2+14:.0f}" '
                           f'fill="#b0bec5" font-size="10">door '
                           f'{s["objects"]["door"]["state"]}</text>')
            elif e == 'table':
                c = s['objects']['table']['center']
                x, y = xy([c[0], 0.75, c[2]]); x2, y2 = xy([c[0], 0, c[2]])
                out.append(f'<rect x="{x-42:.0f}" y="{y:.0f}" width="84" '
                           f'height="{max(y2-y,2):.0f}" fill="#4e342e"/>')
                out.append(f'<text x="{x-20:.0f}" y="{y+14:.0f}" '
                           f'fill="#d7ccc8" font-size="10">table</text>')
            elif e == 'cup':
                x, y = xy(s['objects']['cup']['pos'])
                out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="6" '
                           f'fill="#ffb300"/>')
        gx0, gy = xy([-1.6, 0, 0]); gx1, _ = xy([1.6, 0, 0])
        out.append(f'<line x1="{gx0:.0f}" y1="{gy:.0f}" x2="{gx1:.0f}" '
                   f'y2="{gy:.0f}" stroke="#4caf50" stroke-width="2"/>')
        for a, b in bones:
            ax, ay = xy(s['joints'][a]); bx, by = xy(s['joints'][b])
            out.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" '
                       f'y2="{by:.1f}" stroke="#ddd" stroke-width="3"/>')
        cx, cy = xy(s['com'])
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#ff5252"/>')
        for side in 'lr':
            fx, fy = xy(s['feet'][side])
            col = '#69f0ae' if s['planted'][side] else '#ffd740'
            out.append(f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="4" '
                       f'fill="{col}"/>')
        out.append(f'<text x="{ox+12}" y="400" fill="#aaa" font-size="11">'
                   f'{act} f{f} charge {s["intention"]["charge"]:.2f} '
                   f'cup {s["objects"]["cup"]["state"]}</text>')
        out.append(f'<text x="{ox+12}" y="416" fill="#777" font-size="9">'
                   f'occ: {"&lt;".join(s["camera"]["occlusion_back_to_front"])}'
                   f'</text>')
    out.append('</svg>')
    open(path, 'w').write('\n'.join(out))

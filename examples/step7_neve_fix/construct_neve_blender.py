"""Step7 Neve construction (Blender): authored motors OR pose-track apply.

Pose parameters only: bone local rotations + armature location. Mesh,
weights, materials, shape keys, bone rest pose never edited; geometry
hash (verts, polys, weights, materials, shape-key coords, UVs, bone head/tail) taken before/after every batch. Neve CC0 VRM
generic model, NOT her; no likeness claim, no form fix, never blocky.
No axis correction (Neve imports upright facing +Y; researcher s2).
Usage: blender -b --python construct_neve_blender.py -- batch.json out.json
Batch clips: {clip_id, motor, params, render_dir?} or
             {clip_id, pose_frames:[{quats:{bone:[w,x,y,z]},arm_loc}], render_dir?}
"""
import bpy, math, os, json, sys, hashlib
from mathutils import Quaternion, Vector, Euler

SRC = "~/workspace/uai/examples/open_source_character/downloads/neve/Neve-Broadside-1833.vrm"
RIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rig_map.json")))
ROLES = RIG["roles"]
argv = sys.argv[sys.argv.index("--") + 1:]
batch = json.load(open(argv[0]))
OUT_JSON = argv[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.context.scene.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o, do_unlink=True)
arm = [o for o in bpy.context.scene.objects if o.type == 'ARMATURE'][0]
mesh = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
BONES = [b.name for b in arm.data.bones]
# rest sanity anchors (researcher s2): fail loud if importer changes
bpy.context.view_layer.update()
_hips = arm.matrix_world @ arm.pose.bones['Hips'].head
_head = arm.matrix_world @ arm.pose.bones['Head'].head
assert abs(_hips.z - 0.952) < 0.02 and abs(_head.z - 1.434) < 0.02, (_hips, _head)


def geometry_hash():
    h = hashlib.sha256()
    md = mesh.data
    for v in md.vertices:
        # vertex normals excluded: Blender recomputes them (parallel, rounding
        # flips observed in calibration run 2); source NORMAL accessor is
        # covered by the extended VRM hash in run_step7_neve.py
        h.update(("%.6f,%.6f,%.6f;" % tuple(v.co)).encode())
    for p in md.polygons:
        h.update((",".join(str(i) for i in p.vertices) + ";").encode())
    for v in md.vertices:
        for g in v.groups:
            h.update(("%d:%.6f;" % (g.group, g.weight)).encode())
    for m in md.materials:
        h.update((m.name if m else "None").encode())
    if md.shape_keys:
        for kb in md.shape_keys.key_blocks:
            h.update(kb.name.encode())
            for pt in kb.data:
                h.update(("%.6f,%.6f,%.6f;" % tuple(pt.co)).encode())
    for uv in md.uv_layers:
        for loop in uv.data:
            h.update(("%.5f,%.5f;" % tuple(loop.uv)).encode())
    for b in arm.data.bones:
        h.update((b.name + "%.6f,%.6f,%.6f|%.6f,%.6f,%.6f;" %
                  (tuple(b.head_local) + tuple(b.tail_local))).encode())
    return h.hexdigest()


def clear_pose():
    for pb in arm.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion((1, 0, 0, 0))
        pb.location = (0, 0, 0)
    arm.location = (0, 0, 0)
    if mesh.data.shape_keys:
        for k in mesh.data.shape_keys.key_blocks:
            k.value = 0


def rot(bone, axis, deg):
    pb = arm.pose.bones[bone]
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Quaternion(axis, math.radians(deg)) @ pb.rotation_quaternion


def neutral():
    clear_pose()
    rot('LeftArm', (0, 0, 1), 72)
    rot('RightArm', (0, 0, 1), -72)


def smooth(a, b, t):
    t = max(0.0, min(1.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


REST = {}
def pose_motor(p, t):
    motor = p["motor"]
    neutral()
    if motor == "hello":
        amt = smooth(0.05, 0.25, t) * (1 - smooth(0.80, 1.0, t))
        rot('RightArm', (0, 0, 1), p["raise_deg"] * amt)
        wave = math.sin((t - 0.30) / 0.50 * math.pi * 2 * p["wave_cycles"]) if 0.30 < t < 0.80 else 0.0
        rot('RightForeArm', (0, 0, 1), (-8 + p["wave_amp_deg"] * wave) * amt)
        rot('LeftForeArm', (0, 0, 1), 10 * amt)
        rot('Head', (0, 0, 1), 6 * amt)
    elif motor == "bow":
        amt = smooth(0.10, 0.42, t) * (1 - smooth(0.58, 0.92, t))
        total = p["bow_total_deg"] * amt
        for bone, frac in (('Spine', 0.33), ('Spine1', 0.27), ('Spine2', 0.18),
                           ('Neck', 0.13), ('Head', 0.09)):
            rot(bone, (1, 0, 0), -total * frac)
        # arms hang near-vertical against torso pitch (compensation, pose only)
        rot('LeftArm', (1, 0, 0), total * 0.8)
        rot('RightArm', (1, 0, 0), total * 0.8)
        rot('LeftForeArm', (0, 0, 1), 10)
        rot('RightForeArm', (0, 0, 1), -10)
    elif motor == "walk":
        # IK gait ported, re-signed facing +Y: stance foot +Y -> -Y linear
        # at ankle-rest height; swing returns lifted. Segment lengths and
        # rest heights read from Neve rest, never edited.
        S, C = p["stride_m"], p["cycles"]
        hip = REST["thigh.L"]; ank = REST["foot.L"]
        L1 = math.dist(REST["thigh.L"], REST["shin.L"])
        L2 = math.dist(REST["shin.L"], REST["foot.L"])
        leg = hip[2] - ank[2]
        drop = leg - math.sqrt(max(0.01, (L1 + L2) ** 2 - (S / 2) ** 2))
        bob = -0.008 - drop * (0.5 + 0.5 * math.cos(t * math.pi * 4 * C))
        arm.location.z = bob
        hip_z = hip[2] + bob
        for side, off in (('L', 0.0), ('R', 0.5)):
            ph = (t * C + off) % 1.0
            if ph < 0.5:  # stance
                u = ph / 0.5
                fy = ank[1] + S / 2 - S * u
                fz = ank[2]
            else:  # swing
                u = (ph - 0.5) / 0.5
                fy = ank[1] - (S / 2) * math.cos(math.pi * u)
                fz = ank[2] + p["clearance_m"] * math.sin(math.pi * u)
            dy, dz = fy - hip[1], fz - hip_z
            d = min(math.hypot(dy, dz), (L1 + L2) * 0.999)
            alpha = math.atan2(dy, -dz)
            beta = math.acos(max(-1, min(1, (L1**2 + d**2 - L2**2) / (2 * L1 * d))))
            interior = math.acos(max(-1, min(1, (L1**2 + L2**2 - d**2) / (2 * L1 * L2))))
            a1 = alpha + beta            # thigh angle from down, +forward
            a2 = a1 - (math.pi - interior)  # shin angle from down
            rot(f'{ "Left" if side=="L" else "Right"}UpLeg', (1, 0, 0), math.degrees(a1))
            rot(f'{"Left" if side=="L" else "Right"}Leg', (1, 0, 0), math.degrees(a2 - a1))
            rot(f'{"Left" if side=="L" else "Right"}Foot', (1, 0, 0), -math.degrees(a2) * 0.9)
        sw = p["arm_swing_deg"] * math.cos(t * math.pi * 2 * C)
        rot('LeftArm', (0, 1, 0), sw)
        rot('RightArm', (0, 1, 0), sw)
        rot('LeftForeArm', (0, 0, 1), 12)
        rot('RightForeArm', (0, 0, 1), -12)
    else:
        raise ValueError(f"unknown motor {motor!r}")


def snapshot_roles():
    bpy.context.view_layer.update()
    return {role: {"head": [round(v, 5) for v in (arm.matrix_world @ arm.pose.bones[bone].head)],
                   "local_quat": [round(v, 6) for v in arm.pose.bones[bone].rotation_quaternion]}
            for role, bone in ROLES.items()}


def snapshot_pose():
    return {"quats": {b: [round(v, 6) for v in arm.pose.bones[b].rotation_quaternion]
                      for b in BONES},
            "arm_loc": [round(v, 6) for v in arm.location]}


def apply_pose(pf):
    clear_pose()
    for bone, q in pf["quats"].items():
        pb = arm.pose.bones[bone]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion(q)
    arm.location = pf["arm_loc"]
    bpy.context.view_layer.update()


geo_pre = geometry_hash()
clear_pose()
REST = {role: [round(v, 5) for v in (arm.matrix_world @ arm.pose.bones[bone].head)]
        for role, bone in ROLES.items()}
neutral()
bpy.context.view_layer.update()
NEUTRAL_POS = {role: [round(v, 5) for v in (arm.matrix_world @ arm.pose.bones[bone].head)]
               for role, bone in ROLES.items()}
NEUTRAL_QUATS = {b: [round(v, 6) for v in arm.pose.bones[b].rotation_quaternion] for b in BONES}
AUDIT_BONES = [b for b in BONES if b not in set(ROLES.values())]

scene = bpy.context.scene
scene.render.fps = 24
need_render = any(c.get("render_dir") for c in batch["clips"]) or batch.get("rest_render_dir")
cam = None
if need_render:
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'FLAT'
    scene.display.shading.color_type = 'TEXTURE'
    scene.display.shading.show_cavity = False
    scene.render.resolution_x = 360
    scene.render.resolution_y = 480
    scene.render.resolution_percentage = 100
    world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.95, 0.95, 0.97, 1)
    cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 55
    cam = bpy.data.objects.new("Cam", cam_data); scene.collection.objects.link(cam)
    scene.camera = cam

    def look(loc, target=(0, 0, 0.85)):
        cam.location = loc
        d = Vector(target) - Vector(loc)
        cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

    if batch.get("rest_render_dir"):
        os.makedirs(batch["rest_render_dir"], exist_ok=True)
        neutral()
        for name, loc in (("rest_front", (0, 3.4, 0.9)),
                          ("rest_side", (3.4, 0, 0.9)),
                          ("rest_three_quarter", (-2.2, 2.6, 1.05))):
            look(loc)
            scene.render.filepath = os.path.join(batch["rest_render_dir"], name + ".png")
            bpy.ops.render.render(write_still=True)

out = {"bones": BONES, "roles": ROLES, "rest": REST, "neutral_pos": NEUTRAL_POS,
       "neutral_quats": NEUTRAL_QUATS, "geometry_hash_pre": geo_pre,
       "vertex_count": len(mesh.data.vertices), "face_count": len(mesh.data.polygons),
       "clips": {}}
for clip in batch["clips"]:
    if "pose_frames" in clip:
        pose_frames = clip["pose_frames"]
        n = len(pose_frames)
    else:
        p = clip["params"]; n = p["n_frames"]
        pose_frames = None
    frames, poses, morph_max, audit_dev = [], [], 0.0, 0.0
    if clip.get("render_dir"):
        os.makedirs(clip["render_dir"], exist_ok=True)
        look((-1.9, 2.9, 1.0), (0, 0, 0.85))
    for f in range(n):
        if pose_frames is not None:
            apply_pose(pose_frames[f])
        else:
            pose_motor(p, f / (n - 1))
            bpy.context.view_layer.update()
        if not batch.get("skip_tracks"):
            frames.append(snapshot_roles())
            poses.append(snapshot_pose())
        if mesh.data.shape_keys:
            morph_max = max(morph_max, max(abs(k.value) for k in mesh.data.shape_keys.key_blocks))
        for b in AUDIT_BONES:
            q = arm.pose.bones[b].rotation_quaternion
            audit_dev = max(audit_dev, 1.0 - abs(q.w))
        if clip.get("render_dir"):
            scene.render.filepath = os.path.join(clip["render_dir"], f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    out["clips"][clip["clip_id"]] = {"fps": 24, "rest": REST, "neutral_pos": NEUTRAL_POS,
                                    "frames": frames, "pose_frames": poses,
                                    "morph_max_abs": morph_max,
                                    "audit_bone_max_dev": round(audit_dev, 6)}
    print("CLIP", clip["clip_id"], flush=True)

clear_pose()
out["geometry_hash_post"] = geometry_hash()
json.dump(out, open(OUT_JSON, "w"))
print("GEOMETRY", geo_pre, out["geometry_hash_post"])
print("DONE")

"""Step7 construction (Blender): pose parameters -> exported bone tracks.

Pose/clip parameters only (protocol V1): rotations of the existing 17
bones + root location. Mesh, weights, materials, bone rest pose are never
edited; a geometry hash is taken before and after every batch to prove it.
The one declared root axis correction (-90 deg about X, standing the
Z-up-in-glTF file upright, as in examples/owner_glb/build.py) is a pose
parameter, not a form fix. No likeness claim: form is given, eye UNJUDGED.

Usage: blender -b --python construct_blender.py -- batch.json tracks_out.json
"""
import bpy, math, os, json, sys, hashlib
from mathutils import Quaternion, Vector, Euler

SRC = "~/workspace/user/files/anime_cardigan_character_rigged_0_7yz3.glb"
argv = sys.argv[sys.argv.index("--") + 1:]
batch = json.load(open(argv[0]))
OUT_JSON = argv[1]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.context.scene.objects):
    if o.name.startswith("Icosphere"):
        bpy.data.objects.remove(o, do_unlink=True)
arm = bpy.data.objects['Character_Rig']
mesh = bpy.data.objects['Character_GEO']
arm.rotation_mode = 'QUATERNION'
arm.rotation_quaternion = Quaternion((1, 0, 0), math.radians(-90))  # declared axis correction
bpy.context.view_layer.update()
BONES = [b.name for b in arm.data.bones]


def geometry_hash():
    h = hashlib.sha256()
    for v in mesh.data.vertices:
        h.update(("%.6f,%.6f,%.6f;" % tuple(v.co)).encode())
    for p in mesh.data.polygons:
        h.update((",".join(str(i) for i in p.vertices) + ";").encode())
    for v in mesh.data.vertices:
        for g in v.groups:
            h.update(("%d:%.6f;" % (g.group, g.weight)).encode())
    for m in mesh.data.materials:
        h.update((m.name if m else "None").encode())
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


def set_rot(bone, axis, deg):
    pb = arm.pose.bones[bone]
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = Quaternion(axis, math.radians(deg))


def smooth(a):
    a = min(1.0, max(0.0, a))
    return a * a * (3 - 2 * a)


def pose(p, t):
    """Apply pose parameters p at normalised time t. Angles scaled by motion_scale."""
    s = p.get("motion_scale", 1.0)
    motor = p["motor"]
    if motor == "hello":
        amt = smooth((t - 0.08) / 0.22) * (1 - smooth((t - 0.86) / 0.14))
        set_rot('upper_arm.R', (0, 1, 0), -p["raise_deg"] * amt * s)
        wave = (math.sin((t - 0.30) / 0.56 * math.pi * 2 * p["wave_cycles"])
                * p["wave_amp_deg"] if 0.30 < t < 0.86 else 0.0)
        pb = arm.pose.bones['lower_arm.R']
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion(
            (0, 1, 0), math.radians((-p["lower_bend_deg"] + wave) * amt * s))
        set_rot('head', (0, 0, 1), 6 * amt * s)
        set_rot('chest', (1, 0, 0), -4 * amt * s)
    elif motor == "bow":
        hs, he = p["hold_start"], p["hold_end"]
        if t < hs:
            a = t / hs
        elif t < he:
            a = 1.0
        elif t < 0.95:
            a = 1 - (t - he) / (0.95 - he)
        else:
            a = 0.0
        a = smooth(a) * s
        total = p["bow_total_deg"]
        for bone, frac in (('spine', 0.32), ('chest', 0.40), ('neck', 0.16), ('head', 0.12)):
            set_rot(bone, (1, 0, 0), total * frac * a)
        set_rot('upper_arm.L', (1, 0, 0), p["arm_deg"] * a)
        set_rot('upper_arm.R', (1, 0, 0), p["arm_deg"] * a)
    elif motor == "walk":
        # Two-link IK gait (pose parameters only): stance foot target travels
        # forward->back linearly at ankle-rest height (planted), swing foot
        # lifts by clearance_m and returns. Hip height drops at double
        # support by the amount leg geometry requires for the stride.
        # Segment lengths/rest heights are read from the given rig, not edited.
        S, C = p["stride_m"] * s, p["cycles"]
        hip_rest = REST["upper_leg.L"]; ank_rest = REST["foot.L"]
        L1 = math.dist(REST["upper_leg.L"], REST["lower_leg.L"])
        L2 = math.dist(REST["lower_leg.L"], REST["foot.L"])
        leg = hip_rest[2] - ank_rest[2]
        drop = leg - math.sqrt(max(0.01, (L1 + L2) ** 2 - (S / 2) ** 2))
        bob = (-0.015 - drop * (0.5 + 0.5 * math.cos(t * math.pi * 4 * C))) * s
        arm.location.z = bob
        hip_z = hip_rest[2] + bob
        for side, off in (('L', 0.0), ('R', 0.5)):
            ph = (t * C + off) % 1.0
            if ph < 0.5:  # stance: linear backward travel, planted height
                u = ph / 0.5
                fy = -S / 2 + S * u
                fz = ank_rest[2]
            else:  # swing: cosine return, lifted
                u = (ph - 0.5) / 0.5
                fy = S / 2 * math.cos(math.pi * u)
                fz = ank_rest[2] + p["clearance_m"] * s * math.sin(math.pi * u)
            dy, dz = fy - 0.0, fz - hip_z
            d = min(math.hypot(dy, dz), (L1 + L2) * 0.999)
            alpha = math.atan2(dy, -dz)
            beta = math.acos(max(-1, min(1, (L1**2 + d**2 - L2**2) / (2 * L1 * d))))
            gamma = math.pi - math.acos(max(-1, min(1, (L1**2 + L2**2 - d**2) / (2 * L1 * L2))))
            hip_deg = math.degrees(alpha - beta)
            knee_deg = math.degrees(gamma)
            set_rot(f'upper_leg.{side}', (1, 0, 0), hip_deg)
            set_rot(f'lower_leg.{side}', (1, 0, 0), knee_deg)
            set_rot(f'foot.{side}', (1, 0, 0), -(hip_deg + knee_deg) * 0.85)
        sw = math.sin(t * math.pi * 2 * C)
        set_rot('upper_arm.L', (1, 0, 0), p["arm_swing_deg"] * sw * s)
        set_rot('upper_arm.R', (1, 0, 0), -p["arm_swing_deg"] * sw * s)
        set_rot('lower_arm.L', (1, 0, 0), -8 * s)
        set_rot('lower_arm.R', (1, 0, 0), -8 * s)
    else:
        raise ValueError(f"unknown motor {motor!r}")


def snapshot():
    bpy.context.view_layer.update()
    return {b: {"head": [round(v, 5) for v in (arm.matrix_world @ arm.pose.bones[b].head)],
                "tail": [round(v, 5) for v in (arm.matrix_world @ arm.pose.bones[b].tail)],
                "local_quat": [round(v, 6) for v in arm.pose.bones[b].rotation_quaternion]}
            for b in BONES}


geo_pre = geometry_hash()
clear_pose()
rest = {b: [round(v, 5) for v in (arm.matrix_world @ arm.pose.bones[b].head)] for b in BONES}
REST = rest

# ---- optional rendering setup (Workbench flat texture, as prior test)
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
        clear_pose()
        for name, loc in (("rest_front", (0, -3.4, 0.9)),
                          ("rest_side", (3.4, 0, 0.9)),
                          ("rest_three_quarter", (-2.2, -2.6, 1.05))):
            look(loc)
            scene.render.filepath = os.path.join(batch["rest_render_dir"], name + ".png")
            bpy.ops.render.render(write_still=True)

out = {"bones": BONES, "rest": rest, "geometry_hash_pre": geo_pre, "clips": {}}
for clip in batch["clips"]:
    p = clip["params"]
    n = p["n_frames"]
    order = p["frame_order"]
    frames = []
    if clip.get("render_dir"):
        os.makedirs(clip["render_dir"], exist_ok=True)
        look((-1.9, -2.9, 1.0), (0, 0, 0.85))
    for f in range(n):
        clear_pose()
        pose(p, order[f] / (n - 1))
        frames.append({} if batch.get("skip_tracks") else snapshot())
        if clip.get("render_dir"):
            scene.render.filepath = os.path.join(clip["render_dir"], f"{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    out["clips"][clip["clip_id"]] = {"fps": 24, "rest": rest, "frames": frames}
    print("CLIP", clip["clip_id"], flush=True)

clear_pose()
out["geometry_hash_post"] = geometry_hash()
json.dump(out, open(OUT_JSON, "w"))
print("GEOMETRY", geo_pre, out["geometry_hash_post"])
print("DONE")

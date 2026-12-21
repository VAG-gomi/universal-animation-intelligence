import bpy, math, os, json
from mathutils import Quaternion, Vector, Euler
SRC="~/workspace/user/files/anime_cardigan_character_rigged_0_7yz3.glb"
OUT="~/workspace/uai/examples/owner_glb/out"
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.context.scene.objects):
    if o.name.startswith("Icosphere"): bpy.data.objects.remove(o,do_unlink=True)
arm=bpy.data.objects['Character_Rig']; mesh=bpy.data.objects['Character_GEO']
# File stores Z-up inside glTF (Y-up spec): Blender lays her along -Y. Rotate upright.
arm.rotation_mode='QUATERNION'
arm.rotation_quaternion=Quaternion((1,0,0),math.radians(-90))
bpy.context.view_layer.update()
# world bbox of mesh
dg=bpy.context.evaluated_depsgraph_get(); ev=mesh.evaluated_get(dg)
pts=[mesh.matrix_world @ Vector(c) for c in ev.bound_box]
bb={k:[min(p[i] for p in pts),max(p[i] for p in pts)] for i,k in enumerate("xyz")}
print("BBOX",bb)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
try: scene.eevee.taa_render_samples=16
except Exception as e: print("eevee samples",e)
scene.render.resolution_x=480; scene.render.resolution_y=640; scene.render.resolution_percentage=100
scene.render.film_transparent=False
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.95,0.95,0.97,1)
world.node_tree.nodes["Background"].inputs[1].default_value=1.0
def add_light(name,loc,energy=800):
    ld=bpy.data.lights.new(name,'SUN'); ld.energy=2.2
    o=bpy.data.objects.new(name,ld); scene.collection.objects.link(o); o.location=loc
    o.rotation_euler=Euler((math.radians(50),0,math.radians(30))); return o
add_light("Sun",(2,-3,4))
cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=55
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def look(cam,loc,target=(0,0,0.85)):
    cam.location=loc
    d=Vector(target)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
# front is -Y after upright rotation
VIEWS={"front":(0,-3.4,0.9),"side":(3.4,0,0.9),"back":(0,3.4,0.9),"three_quarter":(-2.2,-2.6,1.05),"head":(0,-1.15,1.55)}
TARGETS={"head":(0,0,1.52)}
def render(name,view):
    look(cam,VIEWS[view],TARGETS.get(view,(0,0,0.85)))
    scene.render.filepath=os.path.join(OUT,name)
    bpy.ops.render.render(write_still=True)
    print("RENDERED",name)
def set_rot(bone,axis,deg):
    pb=arm.pose.bones[bone]; pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=Quaternion(axis,math.radians(deg))
def clear_pose():
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion((1,0,0,0)); pb.location=(0,0,0)
    arm.location=(0,0,0); bpy.context.view_layer.update()
def eff_world(bone):
    bpy.context.view_layer.update()
    return arm.matrix_world @ arm.pose.bones[bone].head
# ---- stills textured rest
clear_pose()
import os as _os
if not _os.environ.get("SKIP_STILLS"):
    for v in VIEWS: render(f"rest_{v}.png",v)
# ---- untextured control
saved=[m for m in mesh.data.materials]
grey=bpy.data.materials.new("Grey"); grey.use_nodes=True
grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.62,0.62,0.65,1)
for i in range(len(mesh.data.materials)): mesh.data.materials[i]=grey
if not _os.environ.get("SKIP_STILLS"):
    render("rest_front_untextured.png","front"); render("rest_side_untextured.png","side")
for i,m in enumerate(saved): mesh.data.materials[i]=m
# ---- clips
FPS=24; scene.render.fps=FPS
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='FLAT'; scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_cavity=False
scene.render.resolution_x=420; scene.render.resolution_y=560
metrics={}
def make_clip(name,nframes,pose_fn,measure_bones):
    clear_pose()
    if arm.animation_data: arm.animation_data_clear()
    act=bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action=act
    tracks={b:[] for b in measure_bones}; rootz=[]
    frames_dir=os.path.join(OUT,name+"_frames"); os.makedirs(frames_dir,exist_ok=True)
    look(cam,(-1.9,-2.9,1.0),(0,0,0.85))
    for f in range(nframes):
        t=f/(nframes-1)
        clear_pose(); pose_fn(t,f)
        bpy.context.view_layer.update()
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion",frame=f+1)
        arm.keyframe_insert("location",frame=f+1)
        for b in measure_bones: tracks[b].append([round(v,4) for v in eff_world(b)])
        rootz.append(round(arm.location.z,4))
        scene.frame_set(f+1)
        scene.render.filepath=os.path.join(frames_dir,f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    metrics[name]={"frames":nframes,"duration_s":round(nframes/FPS,2),"tracks":tracks,"root_z":rootz}
    print("CLIP",name)
    return act
def hello_pose(t,f):
    # anticipation dip, raise R arm (local -Y), wave lower arm oscillation, settle
    raise_amt=min(1,max(0,(t-0.08)/0.22)); raise_amt=raise_amt*raise_amt*(3-2*raise_amt)
    lower_amt=min(1,max(0,(t-0.86)/0.14)); lower_amt=lower_amt*lower_amt*(3-2*lower_amt)
    amt=raise_amt*(1-lower_amt)
    set_rot('upper_arm.R',(0,1,0),-118*amt)
    wave=math.sin((t-0.30)/0.56*math.pi*2*3)*26 if 0.30<t<0.86 else 0
    # combine lower arm: bend up + wave about Y
    pb=arm.pose.bones['lower_arm.R']; pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=Quaternion((0,1,0),math.radians((-18+wave)*amt))
    set_rot('head',(0,0,1),6*amt)  # slight tilt (local z ~ twist check visually)
    set_rot('chest',(1,0,0),-4*amt)
def walk_pose(t,f):
    ph=t*math.pi*2*2  # 2 cycles
    s=math.sin(ph); c=math.cos(ph)
    set_rot('upper_leg.L',(1,0,0),-26*s)   # -X forward
    set_rot('upper_leg.R',(1,0,0),26*s)
    set_rot('lower_leg.L',(1,0,0),max(0,34*math.sin(ph-0.9)))  # knee bend backward +X
    set_rot('lower_leg.R',(1,0,0),max(0,34*math.sin(ph+math.pi-0.9)))
    set_rot('foot.L',(1,0,0),10*s); set_rot('foot.R',(1,0,0),-10*s)
    set_rot('upper_arm.L',(1,0,0),18*s)    # counter-swing: L arm back when L leg fwd
    set_rot('upper_arm.R',(1,0,0),-18*s)
    set_rot('lower_arm.L',(1,0,0),-8); set_rot('lower_arm.R',(1,0,0),-8)
    arm.location.z=0.018*abs(math.cos(ph))-0.009
def bow_pose(t,f):
    # down 0-0.35, hold 0.35-0.6, return 0.6-0.95
    if t<0.35: a=t/0.35
    elif t<0.60: a=1.0
    elif t<0.95: a=1-(t-0.60)/0.35
    else: a=0.0
    a=a*a*(3-2*a)
    set_rot('spine',(1,0,0),16*a); set_rot('chest',(1,0,0),20*a)
    set_rot('neck',(1,0,0),8*a); set_rot('head',(1,0,0),6*a)
    set_rot('upper_arm.L',(1,0,0),10*a); set_rot('upper_arm.R',(1,0,0),10*a)
make_clip("hello",58,hello_pose,['hand.R','head'])
make_clip("walk",58,walk_pose,['foot.L','foot.R','hand.L','hand.R','hips'])
make_clip("bow",58,bow_pose,['head','hand.R'])
clear_pose()
metrics["bbox_world"]=bb
metrics["bones"]=[b.name for b in arm.data.bones]
metrics["clips"]=["hello","walk","bow"]
json.dump(metrics,open(os.path.join(OUT,"metrics_raw.json"),"w"),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"owner_glb_test.blend"))
print("DONE")

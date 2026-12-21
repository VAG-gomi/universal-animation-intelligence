import bpy, math, os, json, time
from mathutils import Quaternion, Vector, Euler
SRC="~/workspace/uai/examples/open_source_character/downloads/neve/Neve-Broadside-1833.vrm"
OUT="~/workspace/uai/examples/open_source_character/out"
os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.context.scene.objects):
    if o.name.startswith("Icosphere"): bpy.data.objects.remove(o,do_unlink=True)
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
mesh=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
try: scene.eevee.taa_render_samples=16
except Exception: pass
scene.render.resolution_x=480; scene.render.resolution_y=640; scene.render.resolution_percentage=100
world=bpy.data.worlds.new("W"); scene.world=world; world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.95,0.95,0.97,1)
ld=bpy.data.lights.new("Sun",'SUN'); ld.energy=2.5
sun=bpy.data.objects.new("Sun",ld); scene.collection.objects.link(sun)
sun.rotation_euler=Euler((math.radians(50),0,math.radians(30)))
cam_data=bpy.data.cameras.new("Cam"); cam_data.lens=55
cam=bpy.data.objects.new("Cam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def look(loc,target=(0,0,0.88)):
    cam.location=loc; d=Vector(target)-Vector(loc)
    cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def render(name,loc,target=(0,0,0.88)):
    look(loc,target); scene.render.filepath=os.path.join(OUT,name)
    bpy.ops.render.render(write_still=True); print("RENDERED",name)
def clear():
    for pb in arm.pose.bones:
        pb.rotation_mode='QUATERNION'; pb.rotation_quaternion=Quaternion((1,0,0,0)); pb.location=(0,0,0)
    arm.location=(0,0,0)
    if mesh.data.shape_keys:
        for k in mesh.data.shape_keys.key_blocks: k.value=0
    bpy.context.view_layer.update()
def rot(bone,axis,deg):
    pb=arm.pose.bones[bone]; pb.rotation_mode='QUATERNION'
    pb.rotation_quaternion=Quaternion(axis,math.radians(deg)) @ pb.rotation_quaternion
def wpos(bone,tail=False):
    bpy.context.view_layer.update()
    pb=arm.pose.bones[bone]
    return arm.matrix_world @ (pb.tail if tail else pb.head)
import os as _o
CLIPS_ONLY=_o.environ.get('CLIPS_ONLY')
# rest views: front unknown axis, render both Y sides + side
clear()
render("rest_back_minusY.png",(0,-3.4,0.95))
render("rest_front_plusY.png",(0,3.4,0.95))
render("rest_side.png",(3.4,0,0.95))
render("rest_three_quarter.png",(-2.2,2.6,1.05))
render("rest_head.png",(0,1.0,1.5),(0,0,1.45))
# untextured
saved=list(mesh.data.materials)
grey=bpy.data.materials.new("Grey"); grey.use_nodes=True
grey.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.62,0.62,0.65,1)
for i in range(len(mesh.data.materials)): mesh.data.materials[i]=grey
render("rest_front_untextured.png",(0,3.4,0.95))
render("rest_side_untextured.png",(3.4,0,0.95))
for i,m in enumerate(saved): mesh.data.materials[i]=m
# face morphs: shape key order = VRM group order (a,e,i,o,u,Blink,Blink_L,Blink_R,Angry,Sorrow,Joy,Happy,...)
for idx,name in [(5,'blink'),(0,'mouth_a'),(10,'joy'),(8,'angry')]:
    clear(); mesh.data.shape_keys.key_blocks[idx+1].value=1.0
    render(f"face_{name}.png",(0,1.0,1.5),(0,0,1.45))
clear()
# joint bend poses + edge stretch
rest_edges=[]
me=mesh.data
for p in me.polygons:
    vs=list(p.vertices)
    for a,b in zip(vs,vs[1:]+vs[:1]):
        rest_edges.append((a,b,(me.vertices[a].co-me.vertices[b].co).length))
def stretch():
    dg=bpy.context.evaluated_depsgraph_get(); ev=mesh.evaluated_get(dg)
    verts=[mesh.matrix_world @ v.co for v in ev.data.vertices]
    ratios=sorted(((verts[a]-verts[b]).length/max(l,1e-9)) for a,b,l in rest_edges if l>1e-6)
    return {'p95':round(ratios[int(0.95*len(ratios))],3),'max':round(ratios[-1],3)}
bends={}
# axis map from probe: arm raise Z, elbow Z, leg swing X, knee X, spine bow X, neck Z/X
tests={
 'elbow120':[('RightForeArm',(0,0,1),120)],
 'knee120':[('LeftLeg',(1,0,0),-120)],
 'shoulder_overhead':[('RightArm',(0,0,1),160)],
 'hip90':[('LeftUpLeg',(1,0,0),-90)],
 'neck_turn60':[('Head',(0,1,0),60)],
 'wrist60':[('RightHand',(0,0,1),60)],
 'ankle40':[('LeftFoot',(1,0,0),40)],
 'spine40':[('Spine',(1,0,0),40)],
 'forearm_twist90':[('RightForeArm',(1,0,0),90)],
}
for name,ops in tests.items():
    clear()
    for bone,ax,deg in ops: rot(bone,ax,deg)
    bends[name]=stretch()
    render(f"bend_{name}.png",(-2.0,2.9,1.0))
clear()
# clips workbench
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='FLAT'; scene.display.shading.color_type='TEXTURE'
scene.render.resolution_x=420; scene.render.resolution_y=560
FPS=24; scene.render.fps=FPS
metrics={'bends':bends,'clips':{}}
def smooth(a,b,t):
    t=max(0,min(1,(t-a)/(b-a))); return t*t*(3-2*t)
def hello(t):
    raise_amt=smooth(0.05,0.25,t)*(1-smooth(0.8,1.0,t))
    rot('RightArm',(0,0,1),150*raise_amt)
    rot('LeftArm',(0,0,1),75*raise_amt)  # lower left arm from T
    wave=math.sin((t-0.25)/0.55*math.pi*6) if 0.25<t<0.8 else 0
    rot('RightForeArm',(0,0,1),(25+22*wave)*raise_amt)
    rot('Head',(0,0,1),6*raise_amt)
def walk(t):
    ph=t*math.pi*4  # 2 cycles
    s=math.sin(ph)
    rot('LeftUpLeg',(1,0,0),-32*s); rot('RightUpLeg',(1,0,0),32*s)
    rot('LeftLeg',(1,0,0),-(18+28*max(0,math.sin(ph-0.9))))
    rot('RightLeg',(1,0,0),-(18+28*max(0,math.sin(ph+math.pi-0.9))))
    rot('LeftFoot',(1,0,0),10*s); rot('RightFoot',(1,0,0),-10*s)
    # arms down from T then swing
    rot('LeftArm',(0,0,1),72); rot('RightArm',(0,0,1),-72)
    rot('LeftArm',(0,1,0),22*s); rot('RightArm',(0,1,0),22*s)
    rot('LeftForeArm',(0,0,1),12); rot('RightForeArm',(0,0,1),-12)
    arm.location.z=0.02*abs(math.cos(ph))
def bow(t):
    amt=smooth(0.1,0.35,t)*(1-smooth(0.65,0.95,t))
    rot('Spine',(1,0,0),-22*amt); rot('Spine1',(1,0,0),-18*amt); rot('Spine2',(1,0,0),-12*amt)
    rot('Neck',(1,0,0),-8*amt); rot('Head',(1,0,0),-6*amt)
    rot('LeftArm',(0,0,1),72); rot('RightArm',(0,0,1),-72)
for name,fn,nf in [('hello',hello,58),('walk',walk,58),('bow',bow,58)]:
    if arm.animation_data: arm.animation_data_clear()
    act=bpy.data.actions.new(name); arm.animation_data_create(); arm.animation_data.action=act
    tracks={b:[] for b in ['RightHand','LeftHand','LeftFoot','RightFoot','Head','Hips']}
    fdir=os.path.join(OUT,name+"_frames"); os.makedirs(fdir,exist_ok=True)
    look((-1.9,2.9,1.0))
    for f in range(nf):
        clear(); fn(f/(nf-1)); bpy.context.view_layer.update()
        for pb in arm.pose.bones: pb.keyframe_insert("rotation_quaternion",frame=f+1)
        arm.keyframe_insert("location",frame=f+1)
        for b in tracks: tracks[b].append([round(v,4) for v in wpos(b)])
        scene.frame_set(f+1)
        scene.render.filepath=os.path.join(fdir,f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
    metrics['clips'][name]={'frames':nf,'duration_s':round(nf/FPS,2),'tracks':tracks,
        'root_z':[round(0.02*abs(math.cos((f/(nf-1))*math.pi*4)),4) if name=='walk' else 0 for f in range(nf)]}
    print("CLIP",name)
clear()
# abstain: no dance/sit clips authored
metrics['abstain']={'dance_frames':0,'sit_frames':0,'unknown_frames':0}
metrics['actions']=[a.name for a in bpy.data.actions]
json.dump(metrics,open(os.path.join(OUT,'build_metrics.json'),'w'),indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'open_source_character.blend'))
print("DONE")

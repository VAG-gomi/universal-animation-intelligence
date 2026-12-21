import bpy, os, json, math
from mathutils import Vector, Euler
OUT=os.path.expanduser('~/workspace/uai/examples/owner_blender_package/out')
os.makedirs(OUT,exist_ok=True)
scene=bpy.context.scene
# stats
meshes=[o for o in bpy.data.objects if o.type=='MESH']
curves=[o for o in bpy.data.objects if o.type=='CURVE']
arms=[o for o in bpy.data.objects if o.type=='ARMATURE']
arm=arms[0] if arms else None
verts=sum(len(o.data.vertices) for o in meshes)
polys=sum(len(o.data.polygons) for o in meshes)
# weights
rigid=0; multi=0; unweighted=0; total_w=0; maxws=[]
for o in meshes:
    for v in o.data.vertices:
        ws=[g.weight for g in v.groups if g.weight>0.001]
        total_w+=1
        if not ws: unweighted+=1; continue
        m=max(ws); maxws.append(m)
        if m>0.99: rigid+=1
        if len(ws)>1: multi+=1
maxws.sort()
def pct(p): return maxws[min(len(maxws)-1,int(p*len(maxws)))] if maxws else None
# bbox evaluated rest
dg=bpy.context.evaluated_depsgraph_get()
mins=Vector((1e9,)*3); maxs=Vector((-1e9,)*3)
for o in meshes+curves:
    eo=o.evaluated_get(dg)
    try:
        for c in eo.bound_box:
            w=eo.matrix_world @ Vector(c)
            for i in range(3):
                mins[i]=min(mins[i],w[i]); maxs[i]=max(maxs[i],w[i])
    except Exception: pass
bones=[b.name for b in arm.data.bones] if arm else []
ik=[(p.name,c.type,c.subtarget if hasattr(c,'subtarget') else '') for p in arm.pose.bones for c in p.constraints] if arm else []
mats=sorted(set(m.name for o in meshes for m in o.data.materials if m))
images=[(im.name, im.size[0], im.size[1], bool(im.packed_file)) for im in bpy.data.images]
actions=[a.name for a in bpy.data.actions]
stats=dict(objects=len(bpy.data.objects),meshes=len(meshes),curves=len(curves),armatures=len(arms),
 verts=verts,polys=polys,bones=bones,bone_count=len(bones),constraints=ik,materials=mats,images=images,
 actions=actions,bbox_min=list(mins),bbox_max=list(maxs),bbox_size=list(maxs-mins),
 weights=dict(total=total_w,rigid=rigid,rigid_frac=rigid/total_w if total_w else None,multi=multi,multi_frac=multi/total_w if total_w else None,unweighted=unweighted,median_max=pct(0.5),p95_max=pct(0.95)))
with open(os.path.join(OUT,'stats.json'),'w') as f: json.dump(stats,f,indent=2)
print('STATS',json.dumps(stats)[:2000])

# render setup workbench texture fast
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'
scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_cavity=True
scene.render.resolution_x=640; scene.render.resolution_y=800; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
if scene.world is None: scene.world=bpy.data.worlds.new('W')
scene.world.color=(0.92,0.92,0.92)
# hide armature bones in render? armature not rendered anyway; hide stage lights/camera objects irrelevant
cam_data=bpy.data.cameras.new('InspectCam'); cam=bpy.data.objects.new('InspectCam',cam_data); scene.collection.objects.link(cam); scene.camera=cam
cam_data.type='ORTHO'
def look(cam, loc, target):
    cam.location=loc
    cam.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def render(name, loc, target, ortho):
    cam_data.ortho_scale=ortho; look(cam,loc,target)
    scene.render.filepath=os.path.join(OUT,name)
    bpy.ops.render.render(write_still=True)
    print('RENDER',name)
# front is -Y per script
render('front.png',(0,-5,0.88),(0,0,0.88),1.95)
render('side.png',(5,0,0.88),(0,0,0.88),1.95)
render('back.png',(0,5,0.88),(0,0,0.88),1.95)
render('three_quarter.png',(3.2,-4,1.0),(0,0,0.88),2.0)
render('head.png',(0,-2,1.53),(0,0,1.53),0.55)
# untextured control
scene.display.shading.color_type='SINGLE'; scene.display.shading.single_color=(0.75,0.75,0.75)
render('front_untextured.png',(0,-5,0.88),(0,0,0.88),1.95)
scene.display.shading.color_type='TEXTURE'

# Motion: pose bones. Disable IK for FK test? Keep IK targets move for arms/legs where appropriate, FK spine.
# Save rest pose bone matrices
def reset():
    if not arm: return
    for pb in arm.pose.bones:
        pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
    bpy.context.view_layer.update()
def set_rot(name, xyz_deg):
    pb=arm.pose.bones.get(name)
    if pb: pb.rotation_mode='XYZ'; pb.rotation_euler=tuple(math.radians(x) for x in xyz_deg)
def set_loc(name, loc):
    pb=arm.pose.bones.get(name)
    if pb: pb.location=loc
def bone_world(name):
    pb=arm.pose.bones[name]; return list(arm.matrix_world @ pb.head)
motion={}
# Hello: move hand_ik.R up/out + wave oscillation via FK forearm? IK target location is in pose bone local? location offset.
# Test both: raise IK target by offset, record hand bone world.
frames_hello=[]
for i in range(24):
    reset()
    t=i/23
    # envelope raise 0-0.3, hold wave, lower
    env=min(1,t/0.25) if t<0.75 else max(0,1-(t-0.75)/0.25)
    wave=math.sin(t*math.pi*6)*0.18*env
    # hand_ik.R rest at wrist (-0.30,-0.015,0.90); location is local offset - try world-ish offset
    set_loc('hand_ik.R', (-0.25*env+wave, 0, 0.75*env))
    bpy.context.view_layer.update()
    frames_hello.append(bone_world('hand.R'))
    scene.render.filepath=os.path.join(OUT,f'hello_{i:02d}.png'); cam_data.ortho_scale=1.95; look(cam,(0,-5,0.88),(0,0,0.88)); bpy.ops.render.render(write_still=True)
motion['hello_hand_R']=frames_hello
# Walk in place: foot IK targets opposite, arm swing, bob via root/pelvis location z
frames_walk=[]
for i in range(24):
    reset(); t=i/24; ph=2*math.pi*t*2
    set_loc('foot_ik.L',(0, math.sin(ph)*0.22, max(0,math.cos(ph))*0.08))
    set_loc('foot_ik.R',(0, math.sin(ph+math.pi)*0.22, max(0,math.cos(ph+math.pi))*0.08))
    set_loc('hand_ik.L',(0, math.sin(ph+math.pi)*0.15,0))
    set_loc('hand_ik.R',(0, math.sin(ph)*0.15,0))
    set_loc('pelvis',(0,0,abs(math.sin(ph))*0.02))
    bpy.context.view_layer.update()
    frames_walk.append(dict(footL=bone_world('foot.L'),footR=bone_world('foot.R'),handL=bone_world('hand.L'),handR=bone_world('hand.R')))
    scene.render.filepath=os.path.join(OUT,f'walk_{i:02d}.png'); bpy.ops.render.render(write_still=True)
motion['walk']=frames_walk
# Bow FK spine/chest/neck/head pitch about X (front -Y, pitch forward = ? test sign, record head y/z)
frames_bow=[]
for i in range(24):
    reset(); t=i/23
    env=min(1,t/0.35) if t<0.65 else max(0,1-(t-0.65)/0.35)
    # try negative X to lean toward -Y; will verify head y decreases
    set_rot('spine',(-18*env,0,0)); set_rot('chest',(-22*env,0,0)); set_rot('neck',(-8*env,0,0)); set_rot('head',(-6*env,0,0))
    bpy.context.view_layer.update()
    frames_bow.append(bone_world('head'))
    scene.render.filepath=os.path.join(OUT,f'bow_{i:02d}.png'); bpy.ops.render.render(write_still=True)
motion['bow_head']=frames_bow
reset()
with open(os.path.join(OUT,'motion.json'),'w') as f: json.dump(motion,f,indent=2)
print('MOTION hello hand z range',min(p[2] for p in frames_hello),max(p[2] for p in frames_hello))
print('MOTION bow head y/z start-mid-end',frames_bow[0],frames_bow[12],frames_bow[-1])
print('MOTION walk footL y range',min(d['footL'][1] for d in frames_walk),max(d['footL'][1] for d in frames_walk))

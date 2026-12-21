import bpy, os, json, math
from mathutils import Vector, Matrix
OUT=os.path.expanduser('~/workspace/uai/examples/owner_blender_package/out')
scene=bpy.context.scene
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
scene.render.engine='BLENDER_WORKBENCH'; scene.display.shading.light='STUDIO'; scene.display.shading.color_type='TEXTURE'; scene.display.shading.show_cavity=True
scene.render.resolution_x=480; scene.render.resolution_y=600; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
if not scene.world: scene.world=bpy.data.worlds.new('W')
scene.world.color=(0.92,0.92,0.92)
cam_data=bpy.data.cameras.new('C2'); cam=bpy.data.objects.new('C2',cam_data); scene.collection.objects.link(cam); scene.camera=cam; cam_data.type='ORTHO'; cam_data.ortho_scale=1.95
cam.location=(0,-5,0.88); cam.rotation_euler=(Vector((0,0,0.88))-cam.location).to_track_quat('-Z','Y').to_euler()
def reset():
    for pb in arm.pose.bones:
        pb.rotation_mode='XYZ'; pb.rotation_euler=(0,0,0); pb.location=(0,0,0); pb.scale=(1,1,1)
    bpy.context.view_layer.update()
def set_rot(n,deg):
    pb=arm.pose.bones[n]; pb.rotation_mode='XYZ'; pb.rotation_euler=tuple(math.radians(x) for x in deg)
def set_target(n,world):
    # pose bone matrix in armature space; armature at origin identity
    pb=arm.pose.bones[n]
    m=pb.matrix.copy(); m.translation=Vector(world); pb.matrix=m
    bpy.context.view_layer.update()
def bw(n): return list(arm.matrix_world @ arm.pose.bones[n].head)
def render(name):
    scene.render.filepath=os.path.join(OUT,name); bpy.ops.render.render(write_still=True)
motion={}
# Hello IK target world: rest wrist R (-0.30,-0.015,0.90) -> up (-0.48,-0.05,1.55) wave x
hello=[]
for i in range(24):
    reset(); t=i/23
    env=min(1,t/0.25) if t<0.75 else max(0,1-(t-0.75)/0.25)
    wave=math.sin(t*math.pi*6)*0.12*env
    target=(-0.30-0.18*env+wave, -0.05, 0.90+0.65*env)
    set_target('hand_ik.R',target)
    hello.append(dict(target=target,hand=bw('hand.R'),forearm=bw('forearm.R')))
    render(f'hello_{i:02d}.png')
motion['hello']=hello
# Walk IK feet world targets
walk=[]
for i in range(24):
    reset(); t=i/24; ph=2*math.pi*t*2
    for side,phase,x in [('L',ph,0.11),('R',ph+math.pi,-0.11)]:
        y=math.sin(phase)*0.22; z=0.13+max(0,math.cos(phase))*0.09
        set_target(f'foot_ik.{side}',(x,y,z))
    for side,phase,x in [('L',ph+math.pi,0.30),('R',ph,-0.30)]:
        set_target(f'hand_ik.{side}',(x,math.sin(phase)*0.15,0.90))
    bpy.context.view_layer.update()
    walk.append(dict(footL=bw('foot.L'),footR=bw('foot.R'),handL=bw('hand.L'),handR=bw('hand.R')))
    render(f'walk_{i:02d}.png')
motion['walk']=walk
# Bow positive X (front -Y)
bow=[]
for i in range(24):
    reset(); t=i/23
    env=min(1,t/0.35) if t<0.65 else max(0,1-(t-0.65)/0.35)
    set_rot('spine',(18*env,0,0)); set_rot('chest',(22*env,0,0)); set_rot('neck',(8*env,0,0)); set_rot('head',(6*env,0,0))
    bpy.context.view_layer.update(); bow.append(bw('head')); render(f'bow_{i:02d}.png')
motion['bow_head']=bow
# Deformation stills: disable IK, FK poses
for pb in arm.pose.bones:
    for c in pb.constraints: c.influence=0
poses={
 'deform_elbow':[('forearm.R',(0,0,-120))],
 'deform_knee':[('shin.R',(120,0,0))],
 'deform_shoulder':[('upper_arm.R',(0,0,-140))],
 'deform_hip_bow':[('spine',(25,0,0)),('chest',(25,0,0))],
 'deform_neck':[('neck',(0,0,45)),('head',(0,0,20))],
 'deform_finger':[(f'{f}_{s}.R',(60,0,0)) for f in ['index','middle','ring','pinky'] for s in [1,2,3]],
 'deform_hair':[('hair_back_01',(20,0,15)),('hair_back_02',(15,0,10)),('hair_side.R',(0,0,-25))],
}
for name,rots in poses.items():
    reset()
    for bn,deg in rots: set_rot(bn,deg)
    bpy.context.view_layer.update(); render(name+'.png')
reset()
with open(os.path.join(OUT,'motion.json'),'w') as f: json.dump(motion,f,indent=2)
print('HELLO hand z',min(d['hand'][2] for d in hello),max(d['hand'][2] for d in hello),'x range',min(d['hand'][0] for d in hello),max(d['hand'][0] for d in hello))
print('WALK footL y/z',min(d['footL'][1] for d in walk),max(d['footL'][1] for d in walk),min(d['footL'][2] for d in walk),max(d['footL'][2] for d in walk))
print('BOW head',bow[0],bow[12],bow[-1])

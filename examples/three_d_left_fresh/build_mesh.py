import bpy, math, os
from mathutils import Vector
OUT=os.path.expanduser('~/workspace/uai/examples/three_d_left_fresh/out'); os.makedirs(OUT,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene; scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=700; scene.render.resolution_y=1000; scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('W'); scene.world.color=(0.92,0.92,0.92)
scene.view_settings.view_transform='Standard'; scene.view_settings.look='None'
# freestyle outline
scene.render.use_freestyle=False
vl=bpy.context.view_layer; vl.use_freestyle=False
try:
    fs=vl.freestyle_settings; ls=fs.linesets.new('outline'); ls.linestyle.color=(0.08,0.07,0.08); ls.linestyle.thickness=1.4
except Exception as e: print('freestyle',e)

def mat(name,color,rough=0.85):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough
    try: b.inputs['Specular IOR Level'].default_value=0.15
    except: pass
    return m
HAIR=mat('hair',(0.015,0.025,0.045)); HAIR2=mat('hair_shine',(0.03,0.08,0.18))
SKIN=mat('skin',(0.92,0.58,0.44)); CARD=mat('cardigan',(0.48,0.32,0.19)); CARD_D=mat('cardigan_shadow',(0.36,0.22,0.13))
SKIRT=mat('skirt',(0.045,0.09,0.17)); SKIRT_L=mat('skirt_light',(0.45,0.58,0.70)); RED=mat('plaid_red',(0.55,0.12,0.12))
BLACK=mat('black',(0.03,0.025,0.025)); BROWN=mat('eyes',(0.32,0.13,0.07)); PINK=mat('blush',(0.85,0.25,0.22)); WHITE=mat('white',(1,1,1))

def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
    return o
def ellipsoid(name,loc,scale,material,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=32,location=loc,rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material); return smooth(o)
def capsule_between(name,a,b,r1,r2,material):
    a=Vector(a); b=Vector(b); d=b-a; length=d.length; mid=(a+b)/2
    bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=r1,radius2=r2,depth=length,location=mid)
    o=bpy.context.object; o.name=name; o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,0,1)).rotation_difference(d.normalized())
    o.data.materials.append(material); smooth(o)
    ellipsoid(name+'_a',a,(r1,r1,r1),material); ellipsoid(name+'_b',b,(r2,r2,r2),material)
    return o
def lathe(name,profile,material,pleats=0,center_y=0.0):
    # profile: (z, rx, ry, y_offset)
    seg=96; verts=[]; faces=[]
    for z,rx,ry,yo in profile:
        for i in range(seg):
            t=2*math.pi*i/seg; pleat=1+ (0.055*math.cos(12*t) if pleats else 0)
            verts.append((rx*pleat*math.cos(t), center_y+yo+ry*pleat*math.sin(t), z))
    for j in range(len(profile)-1):
        for i in range(seg):
            a=j*seg+i; b=j*seg+(i+1)%seg; c=(j+1)*seg+(i+1)%seg; d=(j+1)*seg+i; faces.append((a,b,c,d))
    # caps as fans to center points
    bottom=len(verts); verts.append((0,center_y+profile[0][3],profile[0][0]-0.01))
    top=len(verts); verts.append((0,center_y+profile[-1][3],profile[-1][0]+0.01))
    for i in range(seg): faces.append((bottom,(i+1)%seg,i))
    base=(len(profile)-1)*seg
    for i in range(seg): faces.append((top,base+i,base+(i+1)%seg))
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.append(material); return smooth(o)
def tube_curve(name,points,radii,material):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=24; cu.bevel_depth=1; cu.bevel_resolution=6; cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(points)-1)
    for bp,p,r in zip(sp.bezier_points,points,radii):
        bp.co=p; bp.radius=r; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(o); cu.materials.append(material); return o

# BACK HAIR mass: lathe behind body, tapered tips approximated by profile narrowing
lathe('back_hair',[(0.78,0.035,0.035,0.16),(0.88,0.15,0.075,0.15),(1.05,0.20,0.09,0.135),(1.28,0.205,0.10,0.11),(1.48,0.17,0.11,0.07),(1.63,0.115,0.10,0.035),(1.69,0.02,0.02,0.01)],HAIR)
# separated back tips
for i,x in enumerate([-0.15,-0.08,0,0.08,0.15]):
    tube_curve(f'back_tip_{i}',[(x,0.16,1.02),(x*1.08,0.17,0.88),(x*0.9,0.16,0.76)],[0.045,0.035,0.006],HAIR)
# HEAD / neck / ears
ellipsoid('neck',(0,0,1.34),(0.045,0.04,0.07),SKIN)
ellipsoid('head',(0,-0.005,1.515),(0.115,0.105,0.145),SKIN)
ellipsoid('chin_jaw',(0,-0.035,1.43),(0.082,0.075,0.075),SKIN)
for s in (-1,1): ellipsoid(f'ear_{s}',(s*0.112,0.005,1.51),(0.018,0.014,0.032),SKIN)
# hair cap + bangs shell (ellipsoids offset back/up, face exposed front-low)
ellipsoid('hair_cap',(0,0.035,1.565),(0.128,0.118,0.135),HAIR)
ellipsoid('bangs',(0,-0.072,1.595),(0.118,0.055,0.085),HAIR)
for i,x in enumerate([-0.085,-0.045,0,0.045,0.085]):
    tube_curve(f'bang_clump_{i}',[(x,-0.105,1.64),(x,-0.118,1.56),(x*0.95,-0.112,1.525)],[0.030,0.027,0.010],HAIR)
# shine band: flattened torus arc approximated by tube across crown front
tube_curve('hair_shine_band',[(-0.105,-0.075,1.625),(-0.05,-0.105,1.655),(0,-0.112,1.66),(0.05,-0.105,1.655),(0.105,-0.075,1.625)],[0.012]*5,HAIR2)
# front hime locks
for s in (-1,1):
    tube_curve(f'front_lock_{s}',[(s*0.115,-0.045,1.58),(s*0.145,-0.085,1.38),(s*0.135,-0.115,1.16),(s*0.115,-0.12,1.02)],[0.038,0.036,0.030,0.008],HAIR)
    tube_curve(f'side_lock_{s}',[(s*0.125,0.02,1.55),(s*0.175,0.02,1.30),(s*0.19,0.03,1.05),(s*0.17,0.04,0.88)],[0.042,0.040,0.032,0.008],HAIR)
# FACE features on front (-Y)
for s in (-1,1):
    ellipsoid(f'eye_{s}',(s*0.047,-0.104,1.505),(0.021,0.008,0.013),BROWN)
    ellipsoid(f'eye_hi_{s}',(s*0.042,-0.112,1.512),(0.006,0.003,0.005),WHITE)
    ellipsoid(f'blush_{s}',(s*0.072,-0.096,1.462),(0.032,0.006,0.014),PINK)
    tube_curve(f'upper_lash_{s}',[(s*0.025,-0.108,1.518),(s*0.047,-0.113,1.523),(s*0.069,-0.106,1.516)],[0.004,0.004,0.003],BLACK)
ellipsoid('mouth',(0,-0.108,1.438),(0.010,0.004,0.004),mat('mouth',(0.55,0.25,0.22)))
ellipsoid('nose',(0,-0.112,1.475),(0.006,0.008,0.012),SKIN)
# CARDIGAN body lathe (front width + side depth from source)
lathe('cardigan',[(0.90,0.205,0.125,0),(0.96,0.215,0.132,0),(1.08,0.205,0.128,0),(1.22,0.185,0.118,0),(1.33,0.165,0.105,0),(1.40,0.115,0.085,0)],CARD)
# V skin inset + cardigan V edges
lathe('v_skin',[(1.18,0.012,0.012,-0.122),(1.30,0.045,0.025,-0.108),(1.40,0.055,0.03,-0.082)],SKIN)
for s in (-1,1):
    tube_curve(f'v_edge_{s}',[(s*0.058,-0.095,1.405),(s*0.035,-0.128,1.30),(0,-0.136,1.185)],[0.014,0.014,0.012],CARD_D)
    # sleeves: shoulder to cuff, rounded tapered
    capsule_between(f'sleeve_{s}',(s*0.165,0,1.34),(s*0.205,-0.01,0.98),0.072,0.058,CARD)
    capsule_between(f'cuff_{s}',(s*0.205,-0.01,1.00),(s*0.21,-0.012,0.925),0.060,0.056,CARD_D)
    ellipsoid(f'hand_{s}',(s*0.21,-0.025,0.905),(0.032,0.028,0.045),SKIN)
    # pocket rounded flattened ellipsoid + top rib
    ellipsoid(f'pocket_{s}',(s*0.115,-0.122,1.02),(0.052,0.018,0.062),CARD)
    capsule_between(f'pocket_rib_{s}',(s*0.068,-0.138,1.075),(s*0.162,-0.138,1.075),0.010,0.010,CARD_D)
# ribbed hem torus-like lathe band + vertical ribs front
lathe('hem_rib',[(0.895,0.208,0.128,0),(0.935,0.212,0.130,0)],CARD_D)
for i in range(-8,9):
    x=i*0.022; y=-math.sqrt(max(0.0001,0.128**2-(x*0.128/0.208)**2))-0.002
    capsule_between(f'hem_rib_{i}',(x,y,0.90),(x,y,0.93),0.0035,0.0035,CARD)
for i,z in enumerate([1.16,1.065,0.97,0.915]):
    ellipsoid(f'button_{i}',(0,-0.137 if z>1 else -0.132,z),(0.014,0.008,0.014),BLACK)
# SKIRT pleated lathe + plaid bands (thin torus-like lathes + vertical stripes front/side)
lathe('skirt',[(0.695,0.205,0.150,0),(0.76,0.19,0.14,0),(0.84,0.17,0.125,0),(0.905,0.155,0.115,0)],SKIRT,pleats=1)
for z,r in [(0.72,0.20),(0.79,0.183),(0.86,0.166)]:
    lathe(f'plaid_h_{z}',[(z,r,r*0.73,0),(z+0.012,r-0.002,(r-0.002)*0.73,0)],SKIRT_L,pleats=1)
for i in range(12):
    t=2*math.pi*i/12; x=0.19*math.cos(t); y=0.14*math.sin(t)
    capsule_between(f'plaid_v_{i}',(x*0.82,y*0.82,0.90),(x,y,0.70),0.004,0.004,SKIRT_L if i%2==0 else RED)
# LEGS + shoes
for s in (-1,1):
    capsule_between(f'thigh_{s}',(s*0.075,0,0.78),(s*0.072,-0.005,0.47),0.055,0.042,SKIN)
    capsule_between(f'calf_{s}',(s*0.072,-0.005,0.47),(s*0.068,0.005,0.10),0.042,0.028,SKIN)
    ellipsoid(f'shoe_{s}',(s*0.068,-0.045,0.045),(0.045,0.095,0.035),BLACK)
    ellipsoid(f'shoe_toe_{s}',(s*0.068,-0.12,0.035),(0.042,0.045,0.028),BLACK)
# lights
for loc,energy in [((-2,-3,3),45),((2,-2,2),22),((0,3,3),30)]:
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.data.energy=energy; l.data.shape='DISK'; l.data.size=2
    l.rotation_euler=((Vector((0,0,0.9))-Vector(loc)).to_track_quat('-Z','Y')).to_euler()
# camera ortho renders same geometry
bpy.ops.object.camera_add(); cam=bpy.context.object; scene.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=1.95
views={'front':(0,-4,0.88),'side':(4,0,0.88),'three_quarter':(2.8,-2.8,0.95)}
for name,loc in views.items():
    cam.location=loc; cam.rotation_euler=((Vector((0,0,0.86))-Vector(loc)).to_track_quat('-Z','Y')).to_euler()
    scene.render.filepath=os.path.join(OUT,f'mesh_{name}.png'); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'left_fresh_mesh.blend'))
# export glb
try: bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'left_fresh_mesh.glb'),export_format='GLB')
except Exception as e: print('glb export failed',e)
print('objects',len(bpy.data.objects))

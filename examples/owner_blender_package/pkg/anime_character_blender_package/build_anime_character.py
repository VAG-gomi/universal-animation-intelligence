"""Anime cardigan character builder for Blender 3.6 LTS / 4.x.
Run with: blender --background --python build_anime_character.py
Or open this script in Blender's Scripting workspace and press Run Script.

Creates an editable stylised character, separate clothing/hair/detail meshes,
image-based materials, a humanoid armature with finger bones and IK controls,
and exports BLEND, GLB and FBX to ./output.
"""
import bpy, math, os, sys
from mathutils import Vector
from math import sin, cos, pi

ROOT = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(ROOT, 'textures')
OUT = os.path.join(ROOT, 'output')
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------
# Scene, collections and utilities
# ---------------------------------------------------------------------------
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
    if c.name != 'Collection':
        bpy.data.collections.remove(c)
base = bpy.context.scene.collection

def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in [x.name for x in base.children]: base.children.link(c)
    return c
COL_BODY=collection('01_BODY')
COL_CLOTH=collection('02_CLOTHING')
COL_HAIR=collection('03_HAIR')
COL_FACE=collection('04_FACE_DETAILS')
COL_RIG=collection('05_RIG_CONTROLS')
COL_STAGE=collection('06_STAGE')

def move_to(obj, col):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    col.objects.link(obj)
    return obj

def smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons: p.use_smooth=True

def principled(name, color, rough=0.65, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough; bs.inputs['Metallic'].default_value=metallic
    return m

def image_material(name, filename, fallback, rough=0.65, bump_strength=0.08):
    m=principled(name, fallback, rough)
    path=os.path.join(TEX, filename)
    if os.path.exists(path):
        img=bpy.data.images.load(path, check_existing=True)
        tex=bpy.data.materials[name].node_tree.nodes.new('ShaderNodeTexImage'); tex.image=img
        tex.interpolation='Linear'
        nodes=m.node_tree.nodes; links=m.node_tree.links
        bs=nodes.get('Principled BSDF'); links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        # A subtle texture bump from the same map; kept deliberately restrained.
        bw=nodes.new('ShaderNodeRGBToBW'); links.new(tex.outputs['Color'],bw.inputs['Color'])
        bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=bump_strength; bump.inputs['Distance'].default_value=0.018
        links.new(bw.outputs['Val'],bump.inputs['Height']); links.new(bump.outputs['Normal'],bs.inputs['Normal'])
        tex.location=(-500,100); bw.location=(-280,-100); bump.location=(-80,-100); bs.location=(160,100)
    return m

MAT_SKIN=image_material('Skin • warm porcelain','skin_soft.png',(0.95,0.76,0.69),0.72,0.025)
MAT_HAIR=image_material('Hair • blue black','hair_blueblack.png',(0.035,0.05,0.075),0.32,0.035)
MAT_HAIR_HI=principled('Hair sheen • cool blue grey',(0.13,0.18,0.25),0.34)
MAT_CARD=image_material('Cardigan • oatmeal knit','cardigan_knit.png',(0.78,0.68,0.55),0.83,0.08)
MAT_RIB=image_material('Rib knit • warm beige','rib_knit.png',(0.68,0.57,0.44),0.87,0.08)
MAT_PLAID=image_material('Skirt • blue grey plaid','plaid_bluegrey_red.png',(0.40,0.47,0.50),0.76,0.04)
MAT_SHOE=image_material('Trainer • canvas','trainer_canvas.png',(0.88,0.88,0.84),0.75,0.04)
MAT_WHITE=principled('Eye whites',(0.99,0.91,0.88),0.35)
MAT_IRIS=principled('Iris • deep brown',(0.12,0.055,0.045),0.28)
MAT_IRIS_HI=principled('Iris • warm inner ring',(0.34,0.13,0.08),0.3)
MAT_PUPIL=principled('Pupil',(0.012,0.014,0.02),0.2)
MAT_GLOSS=principled('Catchlight',(1.0,0.97,0.91),0.18)
MAT_LASH=principled('Lashes and brows',(0.035,0.026,0.03),0.52)
MAT_BLUSH=principled('Soft rose blush',(0.95,0.48,0.48),0.86)
MAT_MOUTH=principled('Mouth',(0.34,0.105,0.11),0.6)
MAT_BUTTON=principled('Dark brown buttons',(0.16,0.095,0.065),0.3)
MAT_SEAM=principled('Cardigan seam',(0.60,0.49,0.38),0.88)
MAT_SKIN_DARK=principled('Skin crease',(0.70,0.40,0.34),0.78)
MAT_SHADOW=principled('Shoe sole',(0.55,0.56,0.54),0.75)

# Generic mesh helpers.
def uv_sphere(name, loc, scale, mat, col, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    smooth(o); move_to(o,col); return o

def curve_obj(name, pts, bevel, mat, col, resolution=12):
    cu=bpy.data.curves.new(name+'Curve','CURVE'); cu.dimensions='3D'; cu.resolution_u=resolution
    cu.bevel_depth=bevel; cu.bevel_resolution=4
    sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp,pt in zip(sp.bezier_points,pts):
        bp.co=pt; bp.handle_left_type='AUTO'; bp.handle_right_type='AUTO'
    ob=bpy.data.objects.new(name,cu); col.objects.link(ob)
    if mat: ob.data.materials.append(mat)
    # Keep tiny decorative curves attached to the body part they belong to.
    if 'arm' in globals():
        bone='head' if col==COL_FACE else 'chest'
        lower=name.lower()
        if 'trainer lace' in lower: bone='foot.'+name.split()[-2]
        elif 'cuff rib' in lower: bone='forearm.'+name.split()[-2]
        elif 'hem rib' in lower: bone='spine'
        bind_bone(ob,arm,bone)
    return ob

def mesh_obj(name, verts, faces, mat, col, uvs=None):
    me=bpy.data.meshes.new(name+'Mesh'); me.from_pydata(verts,[],faces); me.update()
    ob=bpy.data.objects.new(name,me); col.objects.link(ob)
    if mat: me.materials.append(mat)
    if uvs:
        layer=me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi=me.loops[li].vertex_index; layer.data[li].uv=uvs[vi]
    smooth(ob); return ob

def bind_bone(obj, arm, bone_name):
    # Mesh components use a one-bone vertex group; curve details are bone-parented.
    # This is intentionally modular and easy to edit rather than a single merged mesh.
    world=obj.matrix_world.copy()
    if obj.type != 'MESH':
        obj.parent=arm; obj.parent_type='BONE'; obj.parent_bone=bone_name
        obj.matrix_world=world
        return obj
    obj.parent=arm; obj.matrix_world=world
    vg=obj.vertex_groups.new(name=bone_name)
    if len(obj.data.vertices): vg.add(list(range(len(obj.data.vertices))),1.0,'REPLACE')
    mod=obj.modifiers.new('Humanoid deformation','ARMATURE'); mod.object=arm
    mod.use_vertex_groups=True
    return obj

def bind_blended_bones(obj, arm, bone_a, bone_b, start, end, blend_start, blend_end):
    # Smoothly blends a segment mesh across a joint to avoid a completely rigid seam.
    world=obj.matrix_world.copy(); start=Vector(start); axis=Vector(end)-start; length2=max(axis.length_squared,1e-8)
    obj.parent=arm; obj.matrix_world=world
    ga=obj.vertex_groups.new(name=bone_a); gb=obj.vertex_groups.new(name=bone_b)
    for v in obj.data.vertices:
        p=world @ v.co; t=(p-start).dot(axis)/length2
        w=max(0.0,min(1.0,(t-blend_start)/max(blend_end-blend_start,1e-6)))
        # Smoothstep the transition to reduce a hard weighting boundary.
        w=w*w*(3.0-2.0*w)
        if (1.0-w)>0.001: ga.add([v.index],1.0-w,'REPLACE')
        if w>0.001: gb.add([v.index],w,'REPLACE')
    mod=obj.modifiers.new('Joint blended deformation','ARMATURE'); mod.object=arm; mod.use_vertex_groups=True
    return obj

def bind_vertical_hair_chain(obj, arm):
    # Four vertical weight regions let the long rear hair sway in sections.
    world=obj.matrix_world.copy(); obj.parent=arm; obj.matrix_world=world
    names=['head','hair_back_01','hair_back_02','hair_back_03']
    groups=[obj.vertex_groups.new(name=n) for n in names]
    for v in obj.data.vertices:
        z=(world @ v.co).z
        # Blend across the transitions at 1.30, 1.03 and 0.78 metres.
        weights=[0.0,0.0,0.0,0.0]
        def ramp(value,lo,hi):
            q=max(0.0,min(1.0,(value-lo)/(hi-lo)))
            return q*q*(3.0-2.0*q)
        a=ramp(z,1.25,1.35); b=ramp(z,.98,1.08); c=ramp(z,.73,.83)
        if z>=1.30: weights=[1,0,0,0]
        elif z>=1.03: weights=[a,1-a,0,0]
        elif z>=.78: weights=[0,b,1-b,0]
        else: weights=[0,0,c,1-c]
        total=sum(weights) or 1.0
        for g,w in zip(groups,weights):
            w/=total
            if w>0.001: g.add([v.index],w,'REPLACE')
    mod=obj.modifiers.new('Hair chain deformation','ARMATURE'); mod.object=arm; mod.use_vertex_groups=True
    return obj

def tapered_tube(name, points, radii, mat, col, sides=12):
    pts=[Vector(p) for p in points]; verts=[]; faces=[]
    for i,p in enumerate(pts):
        tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        ref=Vector((0,1,0)) if abs(tangent.dot(Vector((0,0,1))))>0.92 else Vector((0,0,1))
        u=tangent.cross(ref).normalized(); v=tangent.cross(u).normalized()
        for j in range(sides):
            a=2*pi*j/sides; q=p+radii[i]*(cos(a)*u+sin(a)*v); verts.append(tuple(q))
    for i in range(len(pts)-1):
        for j in range(sides):
            a=i*sides+j; b=i*sides+(j+1)%sides; c=(i+1)*sides+(j+1)%sides; d=(i+1)*sides+j
            faces.append((a,b,c,d))
    faces.append(tuple(range(sides-1,-1,-1))); faces.append(tuple((len(pts)-1)*sides+j for j in range(sides)))
    ob=mesh_obj(name,verts,faces,mat,col); sub=ob.modifiers.new('Soft tube surface','SUBSURF'); sub.levels=1
    return ob

def ring_loft(name, rings, segments, mat, col, pleats=0, amplitude=0.0, uv_repeat=1.0):
    # rings: (z,rx,ry,cy); front of character is -Y.
    verts=[]; faces=[]; uvs=[]
    for ri,(z,rx,ry,cy) in enumerate(rings):
        v=ri/(len(rings)-1)
        for j in range(segments):
            u=j/segments; a=2*pi*u
            wave=(cos(pleats*a) if pleats else 0.0)*amplitude*v
            rxf=rx+wave; ryf=ry+wave*.65
            x=rxf*cos(a); y=cy+ryf*sin(a)
            verts.append((x,y,z)); uvs.append((u*uv_repeat,v))
    for i in range(len(rings)-1):
        for j in range(segments):
            a=i*segments+j; b=i*segments+(j+1)%segments
            faces.append((a,b,b+segments,a+segments))
    ob=mesh_obj(name,verts,faces,mat,col,uvs)
    sol=ob.modifiers.new('Fabric thickness','SOLIDIFY'); sol.thickness=0.008
    sub=ob.modifiers.new('Fabric smoothing','SUBSURF'); sub.levels=1
    return ob

# ---------------------------------------------------------------------------
# Skeleton first, so every visible part can be assigned to a sensible bone.
# ---------------------------------------------------------------------------
arm_data=bpy.data.armatures.new('Anime humanoid armature'); arm=bpy.data.objects.new('RIG • Anime humanoid',arm_data); COL_RIG.objects.link(arm)
bpy.context.view_layer.objects.active=arm; arm.select_set(True); arm_data.display_type='BBONE'; arm.show_in_front=True
bpy.ops.object.mode_set(mode='EDIT')
created={}
def eb(name,head,tail,parent=None, deform=True):
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail; b.use_deform=deform
    if parent: b.parent=arm_data.edit_bones[parent]
    created[name]=b; return b
# Core
# Core
eb('root',(0,0,0),(0,0,0.88),None)
eb('pelvis',(0,0,0.86),(0,0,1.02),'root')
eb('spine',(0,0,1.00),(0,0,1.22),'pelvis')
eb('chest',(0,0,1.22),(0,0,1.38),'spine')
eb('neck',(0,0,1.37),(0,0,1.45),'chest')
eb('head',(0,0,1.43),(0,0,1.66),'neck')
eb('hair_back_01',(0,.08,1.46),(0,.12,1.16),'head')
eb('hair_back_02',(0,.12,1.16),(0,.14,.90),'hair_back_01')
eb('hair_back_03',(0,.14,.90),(0,.13,.62),'hair_back_02')
eb('hair_side.L',(.08,-.02,1.50),(.13,.05,.62),'head')
eb('hair_side.R',(-.08,-.02,1.50),(-.13,.05,.62),'head')
for s,side in [(1,'L'),(-1,'R')]:
    x=s
    eb('thigh.'+side,(x*.105,0,.88),(x*.11,0,.47),'pelvis')
    eb('shin.'+side,(x*.11,0,.47),(x*.11,-.015,.13),'thigh.'+side)
    eb('foot.'+side,(x*.11,-.015,.13),(x*.11,-.15,.075),'shin.'+side)
    eb('toe.'+side,(x*.11,-.14,.075),(x*.11,-.22,.07),'foot.'+side)
    shoulder=(x*.205,0,1.30); elbow=(x*.285,-.005,1.08); wrist=(x*.30,-.015,.90)
    eb('upper_arm.'+side,shoulder,elbow,'chest')
    eb('forearm.'+side,elbow,wrist,'upper_arm.'+side)
    eb('hand.'+side,wrist,(x*.30,-.03,.82),'forearm.'+side)
    # Finger skeleton, stylised but fully poseable.
    finger_specs=[('thumb',-.42,-.045),('index',-.24,-.03),('middle',-.04,-.02),('ring',.15,-.025),('pinky',.32,-.035)]
    for fname,offset,down in finger_specs:
        start=(x*.30+offset*.05,-.04,.84+down)
        p1=(start[0]+x*.012,-.045,.81+down)
        p2=(p1[0]+x*.012,-.045,.79+down)
        p3=(p2[0]+x*.008,-.045,.775+down)
        eb(f'{fname}_1.{side}',start,p1,'hand.'+side)
        eb(f'{fname}_2.{side}',p1,p2,f'{fname}_1.{side}')
        eb(f'{fname}_3.{side}',p2,p3,f'{fname}_2.{side}')
    # IK control bones are non-deforming handles.
    eb('hand_ik.'+side,wrist,(wrist[0],wrist[1]-.02,wrist[2]-.10),'root',False)
    ank=(x*.11,-.015,.13)
    eb('foot_ik.'+side,ank,(ank[0],ank[1]-.14,ank[2]-.02),'root',False)
bpy.ops.object.mode_set(mode='OBJECT')

# Add IK constraints; the pole target bones are optional, keeping the basic rig compact.
for side in ('L','R'):
    fore=arm.pose.bones['forearm.'+side]
    ik=fore.constraints.new('IK'); ik.name='Arm IK • '+side; ik.target=arm; ik.subtarget='hand_ik.'+side; ik.chain_count=2; ik.use_stretch=False
    shin=arm.pose.bones['shin.'+side]
    ik2=shin.constraints.new('IK'); ik2.name='Leg IK • '+side; ik2.target=arm; ik2.subtarget='foot_ik.'+side; ik2.chain_count=2; ik2.use_stretch=False

# ---------------------------------------------------------------------------
# Body base. Geometry is stylised and intentionally separated by body region.
# ---------------------------------------------------------------------------
# Head loft: a soft anime jawline, wider around the cheeks and narrow at chin.
head_rings=[(1.385,.012,.018,0),(1.405,.045,.052,0),(1.445,.073,.073,0),(1.495,.096,.094,0),(1.545,.099,.096,0),(1.595,.087,.087,0),(1.635,.060,.067,0),(1.657,.018,.028,0)]
head=ring_loft('Head • tapered anime face',head_rings,48,MAT_SKIN,COL_BODY)
bind_bone(head,arm,'head')
# Neck, torso and limbs under the clothes.
neck=uv_sphere('Neck',(0,0,1.385),(.052,.055,.083),MAT_SKIN,COL_BODY); bind_bone(neck,arm,'neck')
torso=ring_loft('Body • torso base',[(.91,.145,.095,0),(1.02,.17,.10,0),(1.18,.185,.105,0),(1.30,.17,.10,0),(1.37,.105,.075,0)],40,MAT_SKIN,COL_BODY)
bind_bone(torso,arm,'chest')
for s,side in [(1,'L'),(-1,'R')]:
    # Legs
    thigh=tapered_tube('Leg • thigh '+side,[(s*.105,0,.88),(s*.11,0,.70),(s*.11,0,.48)],[.066,.060,.048],MAT_SKIN,COL_BODY,18)
    bind_blended_bones(thigh,arm,'thigh.'+side,'shin.'+side,(s*.105,0,.88),(s*.11,0,.47),.78,1.05)
    shin=tapered_tube('Leg • shin '+side,[(s*.11,0,.48),(s*.11,-.005,.31),(s*.11,-.01,.13)],[.047,.041,.032],MAT_SKIN,COL_BODY,18)
    bind_blended_bones(shin,arm,'thigh.'+side,'shin.'+side,(s*.11,0,.48),(s*.11,-.01,.13),-.10,.22)
    foot=uv_sphere('Foot • '+side,(s*.11,-.065,.09),(.046,.105,.034),MAT_SKIN,COL_BODY); bind_bone(foot,arm,'foot.'+side)
    # Arms beneath cardigan
    upper=tapered_tube('Arm • upper '+side,[(s*.205,0,1.30),(s*.25,-.005,1.19),(s*.285,-.01,1.08)],[.052,.045,.035],MAT_SKIN,COL_BODY,16)
    bind_blended_bones(upper,arm,'upper_arm.'+side,'forearm.'+side,(s*.205,0,1.30),(s*.285,-.01,1.08),.78,1.08)
    forearm=tapered_tube('Arm • forearm '+side,[(s*.285,-.01,1.08),(s*.30,-.015,.98),(s*.30,-.02,.90)],[.035,.030,.027],MAT_SKIN,COL_BODY,16)
    bind_blended_bones(forearm,arm,'upper_arm.'+side,'forearm.'+side,(s*.285,-.01,1.08),(s*.30,-.02,.90),-.10,.25)
    hand=uv_sphere('Hand • '+side,(s*.30,-.025,.86),(.034,.026,.050),MAT_SKIN,COL_BODY); bind_bone(hand,arm,'hand.'+side)
    # Individual fingers are independent small capsule-like meshes.
    finger_offsets=[('thumb',-.42,-.045),('index',-.24,-.03),('middle',-.04,-.02),('ring',.15,-.025),('pinky',.32,-.035)]
    for fname,offset,down in finger_offsets:
        x0=s*.30+offset*.05; z0=.84+down
        p1=(x0+s*.012,-.045,z0-.018); p2=(p1[0]+s*.012,-.045,z0-.038); p3=(p2[0]+s*.008,-.045,z0-.053)
        for seg,(a,b,r0,r1) in enumerate([( (x0,-.043,z0),p1,.010,.008),(p1,p2,.008,.006),(p2,p3,.006,.004)],start=1):
            f=tapered_tube('Finger • '+fname+' '+side+' phalanx '+str(seg),[a,b],[r0,r1],MAT_SKIN,COL_BODY,8)
            bind_bone(f,arm,f'{fname}_{seg}.{side}')

# ---------------------------------------------------------------------------
# Cardigan: soft oversized body, open V styling, sleeves, ribbing and pockets.
# ---------------------------------------------------------------------------
card=ring_loft('Cardigan • oversized body',[(.91,.225,.135,0),(.98,.235,.14,0),(1.12,.235,.14,0),(1.25,.255,.14,0),(1.34,.25,.13,0),(1.40,.15,.10,0)],48,MAT_CARD,COL_CLOTH)
bind_bone(card,arm,'chest')
# Inner shirt wedge visible through the V opening.
shirt_verts=[(-.073,-.145,1.375),(.073,-.145,1.375),(0,-.153,1.195),(-.055,-.15,1.28),(.055,-.15,1.28)]
shirt=mesh_obj('Inner shirt • V inset',shirt_verts,[(0,3,2),(3,4,2),(4,1,2)],MAT_SKIN,COL_CLOTH)
sol=shirt.modifiers.new('Inset thickness','SOLIDIFY'); sol.thickness=.004; bind_bone(shirt,arm,'chest')
# V lapel lines and centre button placket.
for s in (-1,1):
    curve_obj('V neckline seam '+str(s),[(s*.082,-.148,1.385),(s*.060,-.154,1.32),(s*.035,-.157,1.26),(0,-.158,1.205)],.008,MAT_RIB,COL_CLOTH)
curve_obj('Button placket seam',[(0,-.157,1.205),(0,-.158,1.39)],.004,MAT_SEAM,COL_CLOTH)
for z in (1.30,1.245,1.19,1.135,1.08):
    b=uv_sphere('Cardigan button',(0,-.164,z),(.012,.006,.012),MAT_BUTTON,COL_CLOTH,20,12); bind_bone(b,arm,'chest')
# Patch pockets on lower front, left and right, with tiny top seam.
for s,side in [(1,'L'),(-1,'R')]:
    x=s*.145; y=-.139
    v=[(x-.052,y,.965),(x+.052,y,.965),(x+.047,y,.885),(x-.047,y,.885)]
    pocket=mesh_obj('Patch pocket '+side,v,[(0,1,2,3)],MAT_RIB,COL_CLOTH)
    thick=pocket.modifiers.new('Pocket fabric','SOLIDIFY'); thick.thickness=.006
    bevel=pocket.modifiers.new('Pocket softened corners','BEVEL'); bevel.width=.008; bevel.segments=3
    bind_bone(pocket,arm,'chest')
    curve_obj('Pocket top stitch '+side,[(x-.045,y-.004,.952),(x+.045,y-.004,.952)],.0017,MAT_SEAM,COL_CLOTH)
# Sleeves (oversized, sloping and slightly ballooned).
for s,side in [(1,'L'),(-1,'R')]:
    sleeve=tapered_tube('Cardigan sleeve • upper '+side,[(s*.205,0,1.31),(s*.255,-.005,1.22),(s*.29,-.01,1.10),(s*.305,-.012,.98)],[.088,.089,.078,.064],MAT_CARD,COL_CLOTH,20)
    sub=sleeve.modifiers.new('Sleeve softness','SUBSURF'); sub.levels=1
    bind_blended_bones(sleeve,arm,'upper_arm.'+side,'forearm.'+side,(s*.205,0,1.31),(s*.30,-.01,.98),.72,1.06)
    lower=tapered_tube('Cardigan sleeve • cuff '+side,[(s*.305,-.012,.99),(s*.31,-.014,.94),(s*.31,-.016,.90)],[.064,.060,.054],MAT_RIB,COL_CLOTH,20)
    bind_bone(lower,arm,'forearm.'+side)
    # Cuff rib lines around the lower sleeve.
    for k in range(4):
        z=.914+k*.012; curve_obj('Cuff rib '+side+' '+str(k),[(s*.255,-.035,z),(s*.31,-.070,z),(s*.36,-.035,z)],.0016,MAT_SEAM,COL_CLOTH)
# Hem band and subtle ribs.
hem=ring_loft('Cardigan • ribbed hem',[(.905,.229,.139,0),(.945,.233,.142,0)],48,MAT_RIB,COL_CLOTH)
bind_bone(hem,arm,'spine')
for k in range(4):
    z=.912+k*.008
    curve_obj('Hem rib '+str(k),[(-.20,-.08,z),(0,-.143,z),(.20,-.08,z)],.0015,MAT_SEAM,COL_CLOTH)

# ---------------------------------------------------------------------------
# Pleated skirt: real flared mesh with repeating plaid UVs.
# ---------------------------------------------------------------------------
skirt=ring_loft('Skirt • pleated plaid',[(.925,.17,.115,0),(.88,.205,.135,0),(.82,.245,.165,0),(.735,.285,.195,0)],96,MAT_PLAID,COL_CLOTH,pleats=12,amplitude=.012,uv_repeat=2.0)
bind_bone(skirt,arm,'pelvis')
waist=ring_loft('Skirt • waistband',[(.918,.176,.12,0),(.944,.178,.122,0)],96,MAT_RIB,COL_CLOTH)
bind_bone(waist,arm,'pelvis')

# ---------------------------------------------------------------------------
# Trainers: layered sole, upper, toe cap and laces.
# ---------------------------------------------------------------------------
for s,side in [(1,'L'),(-1,'R')]:
    x=s*.11
    sole=uv_sphere('Trainer sole '+side,(x,-.075,.043),(.055,.135,.018),MAT_SHADOW,COL_CLOTH); bind_bone(sole,arm,'foot.'+side)
    upper=uv_sphere('Trainer upper '+side,(x,-.073,.073),(.052,.125,.037),MAT_SHOE,COL_CLOTH); bind_bone(upper,arm,'foot.'+side)
    toe=uv_sphere('Trainer toe cap '+side,(x,-.16,.077),(.048,.052,.027),MAT_SHOE,COL_CLOTH); bind_bone(toe,arm,'toe.'+side)
    for k in range(4):
        yy=-.11+k*.020
        curve_obj('Trainer lace '+side+' '+str(k),[(x-.025,yy,.101),(x,yy-.005,.108),(x+.025,yy,.101)],.0026,MAT_WHITE,COL_CLOTH)

# ---------------------------------------------------------------------------
# Hair: scalp cap, waist+ back curtain, separated tapered locks and bangs.
# ---------------------------------------------------------------------------
# Upper scalp cap, cut at a low forehead line so the face stays exposed.
verts=[]; faces=[]; N=48; R=14
for i in range(R+1):
    th=(1.62*i/R)
    for j in range(N):
        ph=2*pi*j/N
        x=.112*sin(th)*cos(ph); y=.116*sin(th)*sin(ph)
        z=1.555+.123*cos(th)
        verts.append((x,y,z))
for i in range(R):
    for j in range(N):
        a=i*N+j; b=i*N+(j+1)%N; faces.append((a,b,b+N,a+N))
cap=mesh_obj('Hair • scalp cap',verts,faces,MAT_HAIR,COL_HAIR)
sol=cap.modifiers.new('Hair cap thickness','SOLIDIFY'); sol.thickness=.008
sub=cap.modifiers.new('Hair cap smooth','SUBSURF'); sub.levels=1
bind_bone(cap,arm,'head')
# Back hair curtain as a soft thick sheet running to the waist and a little below.
rows=13; cols=17; verts=[]; faces=[]
for i in range(rows):
    t=i/(rows-1); z=1.57-.92*t
    width=.085+.12*sin(min(1,t*1.5)*pi/2)
    if t>.82: width*=1-(t-.82)*2.8
    for j in range(cols):
        u=j/(cols-1)*2-1; x=u*width
        y=.082+.035*(abs(u)**1.5)+.018*sin(t*9+u*3)
        zz=z+.012*cos(u*pi/2)*t
        verts.append((x,y,zz))
for i in range(rows-1):
    for j in range(cols-1):
        a=i*cols+j; faces.append((a,a+1,a+1+cols,a+cols))
back=mesh_obj('Hair • long back curtain',verts,faces,MAT_HAIR,COL_HAIR)
sol=back.modifiers.new('Hair body thickness','SOLIDIFY'); sol.thickness=.065
sub=back.modifiers.new('Silken silhouette','SUBSURF'); sub.levels=2
bind_vertical_hair_chain(back,arm)
# Main side locks frame the face and extend below waist.
for s,side in [(1,'L'),(-1,'R')]:
    lock=tapered_tube('Hair • long side lock '+side,[(s*.075,-.045,1.60),(s*.105,-.075,1.48),(s*.13,-.045,1.22),(s*.17,.005,.97),(s*.14,.055,.72),(s*.105,.07,.61)],[.036,.032,.029,.025,.018,.0015],MAT_HAIR,COL_HAIR,14)
    bind_bone(lock,arm,'hair_side.'+side)
    face_lock=tapered_tube('Hair • face framing lock '+side,[(s*.088,-.075,1.59),(s*.105,-.108,1.49),(s*.095,-.12,1.38),(s*.13,-.085,1.26)],[.023,.020,.014,.001],MAT_HAIR,COL_HAIR,12)
    bind_bone(face_lock,arm,'head')
    # Long back highlights as fine curved strands.
    for k in range(3):
        xx=s*(.04+k*.045)
        strand=tapered_tube('Hair sheen strand '+side+' '+str(k),[(xx,.105,1.52),(xx+s*.012,.145,1.25),(xx+s*.022,.16,.98),(xx+s*.012,.13,.72)],[.0035,.003,.0025,.0005],MAT_HAIR_HI,COL_HAIR,6)
        bind_bone(strand,arm,'hair_back_02')
# Separate bangs, slightly staggered to create the small gaps shown in the sheet.
bang_specs=[(-.074,-.020,1.565,1.495),(-.047,-.020,1.59,1.485),(-.018,-.018,1.605,1.49),(.016,-.018,1.602,1.50),(.047,-.02,1.58,1.485),(.075,-.02,1.55,1.505)]
for idx,(x,y,z0,z1) in enumerate(bang_specs):
    mid=x*.55
    bang=tapered_tube('Hair • bang %02d'%(idx+1),[(x*.50,-.085,z0),(mid,-.112,(z0+z1)*.5),(x,-.105,z1)],[.030,.023,.001],MAT_HAIR,COL_HAIR,12)
    bind_bone(bang,arm,'head')

# ---------------------------------------------------------------------------
# Face details: large soft anime eyes, iris layers, brows, blush, mouth and nose.
# ---------------------------------------------------------------------------
for s,side in [(1,'L'),(-1,'R')]:
    x=s*.045; y=-.088; z=1.525
    outer=uv_sphere('Eye socket lash rim '+side,(x,y-.003,z),(.027,.009,.034),MAT_LASH,COL_FACE); bind_bone(outer,arm,'head')
    white=uv_sphere('Eye sclera '+side,(x,y-.010,z),(.023,.008,.029),MAT_WHITE,COL_FACE); bind_bone(white,arm,'head')
    iris=uv_sphere('Eye iris '+side,(x,y-.017,z-.002),(.014,.006,.021),MAT_IRIS,COL_FACE); bind_bone(iris,arm,'head')
    iris2=uv_sphere('Eye iris inner '+side,(x,y-.022,z-.009),(.010,.003,.009),MAT_IRIS_HI,COL_FACE); bind_bone(iris2,arm,'head')
    pupil=uv_sphere('Eye pupil '+side,(x,y-.025,z-.002),(.007,.003,.013),MAT_PUPIL,COL_FACE); bind_bone(pupil,arm,'head')
    glint=uv_sphere('Eye catchlight '+side,(x-.005,y-.029,z+.010),(.005,.003,.007),MAT_GLOSS,COL_FACE,16,10); bind_bone(glint,arm,'head')
    glint2=uv_sphere('Eye small glint '+side,(x+.006,y-.029,z-.010),(.0025,.002,.0035),MAT_GLOSS,COL_FACE,12,8); bind_bone(glint2,arm,'head')
    curve_obj('Upper eyelashes '+side,[(x-s*.026,y-.022,z+.006),(x-s*.012,y-.025,z+.028),(x+s*.006,y-.023,z+.030),(x+s*.024,y-.018,z+.012)],.0035,MAT_LASH,COL_FACE)
    curve_obj('Eyebrow '+side,[(x-s*.021,-.090,1.572),(x,-.101,1.578),(x+s*.020,-.091,1.571)],.003,MAT_LASH,COL_FACE)
    blush=uv_sphere('Blush '+side,(s*.071,-.083,1.478),(.023,.003,.009),MAT_BLUSH,COL_FACE,20,10); bind_bone(blush,arm,'head')
# Tiny nose highlight, soft mouth and lower lip accent.
nose=uv_sphere('Nose soft highlight',(0,-.096,1.485),(.004,.003,.006),MAT_GLOSS,COL_FACE,12,8); bind_bone(nose,arm,'head')
curve_obj('Mouth • gentle neutral smile',[(-.012,-.100,1.455),(0,-.103,1.451),(.012,-.100,1.455)],.0022,MAT_MOUTH,COL_FACE)
curve_obj('Lower lip tint',[(-.007,-.098,1.446),(0,-.099,1.444),(.007,-.098,1.446)],.0012,MAT_BLUSH,COL_FACE)
# Ears are subtle and mostly hidden by side locks.
for s,side in [(1,'L'),(-1,'R')]:
    ear=uv_sphere('Ear '+side,(s*.099,-.002,1.50),(.018,.024,.033),MAT_SKIN,COL_BODY); bind_bone(ear,arm,'head')

# Rig controls and viewport display settings.
arm.data.display_type='BBONE'
arm.show_in_front=True
for bone in arm.data.bones:
    if 'ik.' in bone.name: bone.hide=False
# Basic custom properties make it explicit where animators should grab controls.
arm['Rig Notes']='Move hand_ik.L/R and foot_ik.L/R for IK. Rotate spine/chest/head for FK. Finger chains are separate bones. hair_back_01/02/03 and hair_side.L/R provide simple hair sway controls.'
arm['Character Reference']='character_sheet_primary.webp'
arm['Build Status']='Generated by build_anime_character.py; inspect weights and pose before production use.'

# Stage: neutral A-pose, orthographic preview camera and lights.
# Camera is optional in animation and may be removed by the user.
bpy.ops.object.camera_add(location=(3.25,-5.4,2.25)); cam=bpy.context.object; cam.name='Preview Camera'; move_to(cam,COL_STAGE)
cam.data.type='ORTHO'; cam.data.ortho_scale=2.05
cam.rotation_euler=(Vector((0,0.86,0.93))-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.context.scene.camera=cam
for name,loc,power,size in [('Key Light',(-3,-4,4.5),520,4.0),('Fill Light',(3,-2,2.8),260,3.0),('Rim Light',(0,3,3.3),420,3.0)]:
    bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.shape='DISK'; l.data.size=size
    l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler(); move_to(l,COL_STAGE)

scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
scene.render.resolution_x=900; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.world.color=(0.12,0.12,0.12)
# Set origin cursor and object selection to the rig.
bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); bpy.context.view_layer.objects.active=arm
# Pack linked texture images into the .blend so it remains portable.
try: bpy.ops.file.pack_all()
except Exception as e: print('Texture packing warning:',e)

# Save native scene and export interoperable copies.
blend_path=os.path.join(OUT,'anime_cardigan_character.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend_path)
# GLB export includes meshes, materials, armature and animation-ready skeleton.
try:
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'anime_cardigan_character.glb'),export_format='GLB',use_selection=True,export_apply=False,export_skins=True,export_morph=True)
except Exception as e: print('GLB export failed:',repr(e))
try:
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,'anime_cardigan_character.fbx'),use_selection=True,object_types={'ARMATURE','MESH','EMPTY'},add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=True)
except Exception as e: print('FBX export failed:',repr(e))
# Write an objective build report from the running Blender session.
mesh_count=sum(1 for o in bpy.data.objects if o.type=='MESH')
curve_count=sum(1 for o in bpy.data.objects if o.type=='CURVE')
bone_count=len(arm.data.bones)
ik_count=sum(1 for p in arm.pose.bones for c in p.constraints if c.type=='IK')
checks={
    'armature_present': arm.name in bpy.data.objects,
    'head_mesh_present': bpy.data.objects.get('Head • tapered anime face') is not None,
    'plaid_skirt_present': bpy.data.objects.get('Skirt • pleated plaid') is not None,
    'cardigan_present': bpy.data.objects.get('Cardigan • oversized body') is not None,
    'hair_back_present': bpy.data.objects.get('Hair • long back curtain') is not None,
    'IK_constraints_created': ik_count >= 4,
    'hair_sway_bones_created': all(n in arm.data.bones for n in ['hair_back_01','hair_back_02','hair_back_03','hair_side.L','hair_side.R']),
    'plaid_image_loaded': bpy.data.images.get('plaid_bluegrey_red.png') is not None,
}
report=[
    'ANIME CARDIGAN CHARACTER • BUILD REPORT',
    'Generated by build_anime_character.py',
    'Blender version: '+bpy.app.version_string,
    'Mesh objects: '+str(mesh_count),
    'Curve detail objects: '+str(curve_count),
    'Armature bones: '+str(bone_count),
    'IK constraints: '+str(ik_count),
    '', 'AUTOMATED STRUCTURAL CHECKS:'
]
report += [f'{k}: {"PASS" if v else "FAIL"}' for k,v in checks.items()]
report += ['', 'This report checks scene structure only. It does NOT certify deformation quality, visual similarity, topology suitability, or successful animation. Review the model in Blender.']
with open(os.path.join(OUT,'build_report.txt'),'w',encoding='utf-8') as f: f.write('\n'.join(report))
print('\nBUILD COMPLETE. Inspect rig weights, silhouette, and face in Blender before production use.')
print('Output folder:',OUT)

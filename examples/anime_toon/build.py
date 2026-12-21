import bpy, math, os
from mathutils import Vector
OUT=os.path.expanduser('~/workspace/uai/examples/anime_toon/out')
os.makedirs(OUT,exist_ok=True)
# --- textures painted in anime style (not sketch photo-plane) ---
from PIL import Image, ImageDraw, ImageFilter
def save(im,n): p=os.path.join(OUT,n); im.save(p); return p
# face 1024
im=Image.new('RGB',(1024,1024),(255,232,218)); d=ImageDraw.Draw(im,'RGBA')
for cx in (250,774):
    for r in range(150,0,-10): d.ellipse([cx-r,560-r//2,cx+r,560+r//2],fill=(255,130,150,18))
for cx in (330,694): # eyes large brown half-lidded
    d.ellipse([cx-95,360,cx+95,610],fill=(255,255,255))
    d.ellipse([cx-72,390,cx+72,600],fill=(105,55,25))
    d.ellipse([cx-38,440,cx+38,575],fill=(35,15,8))
    d.ellipse([cx-30,420,cx+8,470],fill=(255,255,255))
    d.ellipse([cx+18,520,cx+48,555],fill=(255,210,180))
    d.pieslice([cx-105,330,cx+105,620],180,360,fill=(255,232,218)) # lid cover top
    d.arc([cx-100,345,cx+100,625],185,355,fill=(25,15,15),width=22) # lash
    d.arc([cx-85,300,cx+85,430],200,340,fill=(60,40,35),width=10) # brow
d.line([512,610,505,645],fill=(220,160,140),width=6)
d.arc([485,660,540,700],15,165,fill=(190,90,90),width=8)
face_tex=save(im,'face_anime.png')
# hair
im=Image.new('RGB',(512,512),(18,20,34)); d=ImageDraw.Draw(im)
d.rectangle([0,90,512,150],fill=(70,85,120)); d.rectangle([0,150,512,168],fill=(35,45,75))
for x in range(0,512,32): d.line([x,0,x-40,512],fill=(8,10,20),width=5)
hair_tex=save(im,'hair_anime.png')
# cardigan
im=Image.new('RGB',(512,512),(222,199,165)); d=ImageDraw.Draw(im)
for x in range(0,512,16): d.line([x,430,x,512],fill=(190,165,130),width=4)
d.rectangle([0,425,512,435],fill=(180,155,120))
card_tex=save(im,'cardigan_anime.png')
# plaid
im=Image.new('RGB',(512,512),(235,238,242)); d=ImageDraw.Draw(im)
for i in range(-1,6):
    d.rectangle([i*96,0,i*96+48,512],fill=(95,115,140)); d.rectangle([0,i*96,512,i*96+48],fill=(95,115,140))
    d.line([i*96+72,0,i*96+72,512],fill=(180,50,55),width=5); d.line([0,i*96+72,512,i*96+72],fill=(180,50,55),width=5)
skirt_tex=save(im,'skirt_plaid.png')

obj=bpy.data.objects['settei_template']
# material index -> family
fam={}
for i,s in enumerate(obj.material_slots):
    n=s.material.name.split('.')[0]; fam[i]=n
# vertex family by first polygon
vfamily={}
for p in obj.data.polygons:
    for v in p.vertices: vfamily.setdefault(v,fam[p.material_index])
# --- proportions: widen hair/face, taper chin, shorten legs, widen cardigan ---
for idx,v in enumerate(obj.data.vertices):
    f=vfamily.get(idx,''); x,y,z=v.co
    if f=='hair':
        x*=1.28
        if z>1.62: x*=max(0.55,1-(z-1.62)*3.5)  # round crown, not slab
        z-=0.035
    if f=='face':
        x*=1.18
        if z<1.48: x*=0.72+0.28*((z-1.397)/0.083)  # pointed chin
        z=1.35+(z-1.35)*1.08-0.035
    if f=='cardigan': x*=1.07
    if z<0.62 and f in ('skin','shoe'): z*=0.86  # shorter legs, anime proportion
    v.co=(x,y,z)
# face UV planar
uv=obj.data.uv_layers.active.data
for p in obj.data.polygons:
    if fam[p.material_index]=='face':
        for li in p.loop_indices:
            co=obj.data.vertices[obj.data.loops[li].vertex_index].co
            uv[li].uv=((co.x/0.30)+0.5,(co.z-1.38)/0.32)
for p in obj.data.polygons:
    if fam[p.material_index]=='skirt':
        for li in p.loop_indices: uv[li].uv=(uv[li].uv[0]*3,uv[li].uv[1]*2)
# --- toon materials ---
texmap={'face':face_tex,'hair':hair_tex,'cardigan':card_tex,'skirt':skirt_tex}
base={'skin':(1,.87,.78,1),'shoe':(.16,.12,.11,1)}
def toon(mat,family):
    mat.use_nodes=True; nt=mat.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); out.location=(600,0)
    diff=nt.nodes.new('ShaderNodeBsdfDiffuse'); diff.location=(-300,0)
    rgb=nt.nodes.new('ShaderNodeShaderToRGB'); rgb.location=(-100,0)
    ramp=nt.nodes.new('ShaderNodeValToRGB'); ramp.location=(100,0)
    ramp.color_ramp.interpolation='CONSTANT'
    ramp.color_ramp.elements[0].position=0.0; ramp.color_ramp.elements[0].color=(0.55,0.55,0.62,1)
    ramp.color_ramp.elements[1].position=0.45; ramp.color_ramp.elements[1].color=(0.85,0.85,0.88,1)
    e=ramp.color_ramp.elements.new(0.75); e.color=(1,1,1,1)
    mix=nt.nodes.new('ShaderNodeMixRGB'); mix.blend_type='MULTIPLY'; mix.inputs[0].default_value=1; mix.location=(350,0)
    if family in texmap:
        tex=nt.nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(texmap[family]); tex.location=(-550,200)
        nt.links.new(tex.outputs['Color'],mix.inputs[1])
    else: mix.inputs[1].default_value=base.get(family,(.8,.8,.8,1))
    nt.links.new(diff.outputs[0],rgb.inputs[0]); nt.links.new(rgb.outputs['Color'],ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'],mix.inputs[2]); nt.links.new(mix.outputs['Color'],out.inputs['Surface'])
for s in obj.material_slots: toon(s.material,s.material.name.split('.')[0])
dec=obj.modifiers.new('anime_decimate','DECIMATE'); dec.ratio=0.15
bpy.context.view_layer.objects.active=obj
bpy.ops.object.modifier_move_to_index(modifier='anime_decimate',index=0)
bpy.ops.object.modifier_apply(modifier='anime_decimate')
# outline material + inverted hull via solidify
om=bpy.data.materials.new('outline_black'); om.use_nodes=True
om.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.02,0.02,0.04,1)
om.use_backface_culling=True
obj.data.materials.append(om)
sol=obj.modifiers.new('anime_outline','SOLIDIFY'); sol.thickness=-0.0035; sol.offset=1.0
sol.use_flip_normals=True; sol.material_offset=len(obj.material_slots)-1; sol.use_rim=False
# buttons + pockets geometry, chest-weighted
arm=bpy.data.objects['Armature']
def add_part(name,loc,scale,matname,kind='sphere'):
    if kind=='sphere': bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc)
    else: bpy.ops.mesh.primitive_cube_add(location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    m=bpy.data.materials.new(matname); m.use_nodes=True
    col=(0.12,0.08,0.06,1) if 'button' in matname else (0.72,0.60,0.44,1)
    # toon-ish flat emission-ish principled rough
    nt=m.node_tree; nt.nodes.clear(); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=col; out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],out.inputs[0])
    o.data.materials.append(m)
    vg=o.vertex_groups.new(name='chest'); vg.add(list(range(len(o.data.vertices))),1.0,'REPLACE')
    mod=o.modifiers.new('Armature','ARMATURE'); mod.object=arm
    return o
for i,z in enumerate([1.22,1.10,0.98,0.86]): add_part(f'button_{i}',(0,-0.125,z),(0.016,0.008,0.016),'button_dark')
for sx in (-1,1): add_part(f'pocket_{sx}',(sx*0.105,-0.122,0.94),(0.045,0.008,0.055),'pocket_beige','cube')
bpy.ops.mesh.primitive_cone_add(vertices=3,radius1=0.075,depth=0.01,location=(0,-0.128,1.27),rotation=(math.pi/2,0,0))
vneck=bpy.context.object; vneck.name='vneck_skin'; vneck.scale=(1,1,1.6)
m=bpy.data.materials.new('vneck'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); em=nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(1,.87,.78,1); out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],out.inputs[0])
vneck.data.materials.append(m); vg=vneck.vertex_groups.new(name='chest'); vg.add(list(range(len(vneck.data.vertices))),1,'REPLACE')
mod=vneck.modifiers.new('Armature','ARMATURE'); mod.object=arm
# scene render setup Eevee freestyle off (hull is outline)
sc=bpy.context.scene; sc.render.engine='BLENDER_EEVEE'
sc.eevee.use_soft_shadows=False; sc.eevee.shadow_cube_size='512'
sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'
world=bpy.data.worlds.new('World') if not bpy.data.worlds else bpy.data.worlds[0]
sc.world=world; world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(0.93,0.93,0.95,1)
world.node_tree.nodes['Background'].inputs[1].default_value=1.0
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.object.light_add(type='SUN',location=(2,-3,4)); sun=bpy.context.object; sun.data.energy=3; sun.rotation_euler=(math.radians(50),0,math.radians(30))
bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam; cam.data.type='ORTHO'
for o in bpy.data.objects:
    if o.name.startswith('ref_'): o.hide_render=True
arm.hide_render=True
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'anime_toon.blend'))
print('BUILT',obj.dimensions[:])

import bpy,math,os,json
OUT=os.path.expanduser('~/workspace/uai/examples/anime_full/out');os.makedirs(OUT,exist_ok=True)
obj=bpy.data.objects['settei_template'];arm=bpy.data.objects['Armature']
fam={}
for i,s in enumerate(obj.material_slots):fam[i]=s.material.name.split('.')[0]
vf={}
for p in obj.data.polygons:
 for v in p.vertices:vf.setdefault(v,fam[p.material_index])
# C1 proportions: elongate below neck, shrink head/hair slightly, taper chin
for idx,v in enumerate(obj.data.vertices):
 f=vf.get(idx,'');x,y,z=v.co
 if z<1.32:z*=1.09
 elif z<1.42:z=1.32*1.09+(z-1.32)*0.75
 else:z=1.32*1.09+0.075+(z-1.42)*0.88
 if f in('face','hair') and z>1.45:x*=0.94
 if f=='face' and z<1.62:x*=0.78
 v.co=(x,y,z)
# armature bones scale z similarly (edit bones)
bpy.context.view_layer.objects.active=arm;bpy.ops.object.mode_set(mode='EDIT')
for b in arm.data.edit_bones:
 for attr in('head','tail'):
  p=getattr(b,attr);z=p.z
  if z<1.32:z*=1.09
  elif z<1.42:z=1.32*1.09+(z-1.32)*0.75
  else:z=1.32*1.09+0.075+(z-1.42)*0.88
  p.z=z
bpy.ops.object.mode_set(mode='OBJECT')
for name in['button_0','button_1','button_2','button_3','pocket_-1','pocket_1','vneck_skin']:
 o=bpy.data.objects.get(name)
 if o:o.location.z*=1.09
# C3 plaid larger: divide skirt UV, pleat geometry radial zigzag
uv=obj.data.uv_layers.active.data
for p in obj.data.polygons:
 if fam[p.material_index]=='skirt':
  for li in p.loop_indices:uv[li].uv=(uv[li].uv[0]/4.5,uv[li].uv[1]/3.5)
for idx,v in enumerate(obj.data.vertices):
 if vf.get(idx)=='skirt':
  ang=math.atan2(v.co.y,v.co.x);r=math.hypot(v.co.x,v.co.y)
  if r>0.01:
   s=1+0.055*math.sin(ang*14);v.co.x*=s;v.co.y*=s
# C2 hair: flat material remove strand tex, add tapered clump cones front/back/side
for s in obj.material_slots:
 if s.material.name.startswith('hair'):
  nt=s.material.node_tree
  for n in list(nt.nodes):
   if n.type=='TEX_IMAGE':nt.nodes.remove(n)
  # mix node first input dark
  for n in nt.nodes:
   if n.type=='MIX_RGB':n.inputs[1].default_value=(0.025,0.03,0.06,1)
hairmat=bpy.data.materials.new('hair_clump');hairmat.use_nodes=True
nt=hairmat.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(0.03,0.035,0.07,1);out=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],out.inputs[0])
def clump(name,loc,scale,rot=(0,0,0),bone='head'):
 bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=1,radius2=0.08,depth=1,location=loc,rotation=rot)
 o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(hairmat)
 vg=o.vertex_groups.new(name=bone);vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
 m=o.modifiers.new('Armature','ARMATURE');m.object=arm;return o
# back tips varied lengths (cone point down via rot x pi)
for i,x in enumerate([-0.24,-0.12,0,0.12,0.24]):
 length=[0.55,0.72,0.62,0.78,0.58][i]
 clump(f'hair_back_tip_{i}',(x,0.16,1.50-length*0.4),(0.045,0.035,length*0.8),(math.pi,0,0),'hair_b2')
for sx in(-1,1):
 clump(f'hair_side_lock_{sx}',(sx*0.20,-0.07,1.38),(0.035,0.03,0.5),(math.pi,0,sx*0.08),'head')
 clump(f'hair_bang_gap_{sx}',(sx*0.09,-0.13,1.78),(0.07,0.03,0.22),(math.pi,0,sx*0.15),'head')
clump('hair_bang_center',(0,-0.135,1.80),(0.06,0.03,0.18),(math.pi,0,0),'head')
# C4 weights: skirt verts -> skirt bones by x, face/hair -> head rigid-ish
groups={g.name:g.index for g in obj.vertex_groups}
for idx,v in enumerate(obj.data.vertices):
 f=vf.get(idx,'')
 if f=='skirt':
  # remove leg groups
  for gn in('hip_l','hip_r','knee_l','knee_r','ankle_l','ankle_r','pelvis'):
   if gn in groups:
    try:obj.vertex_groups[gn].remove([idx])
    except:pass
  target='skirt_l' if v.co.x<-0.05 else 'skirt_r' if v.co.x>0.05 else 'skirt_b'
  obj.vertex_groups[target].add([idx],1.0,'REPLACE')
 if f=='face':
  for g in obj.vertex_groups:
   if g.name!='head':
    try:g.remove([idx])
    except:pass
  obj.vertex_groups['head'].add([idx],1.0,'REPLACE')
# normalize weights via bpy ops needs active
bpy.context.view_layer.objects.active=obj
try:bpy.ops.object.vertex_group_normalize_all(lock_active=False)
except Exception as e:print('normalize',e)
# corrective shape key bow placeholder (basis copy, slight head forward stored)
if not obj.data.shape_keys:obj.shape_key_add(name='Basis')
sk=obj.shape_key_add(name='bow_corrective')
for i,v in enumerate(obj.data.vertices):
 if v.co.z>1.45:sk.data[i].co.y-=0.02
# abstain evidence
open(os.path.join(OUT,'abstain.txt'),'w').write('dance: ABSTAIN no material\nsit: ABSTAIN no material\n')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'anime_full.blend'))
print('BUILT dims',tuple(obj.dimensions))

import bpy, math, os
OUT=os.path.expanduser('~/workspace/uai/examples/anime_toon/out')
sc=bpy.context.scene; cam=sc.camera
# solidify hull on 75k mesh too slow headless: freestyle outline instead (ledger: outline section)
obj=bpy.data.objects['settei_template']
outline=[m for m in obj.modifiers if m.name=='anime_outline']
for m in outline: m.show_render=False
sc.render.use_freestyle=True
vl=bpy.context.view_layer; vl.use_freestyle=True
fs=vl.freestyle_settings; fs.mode='EDITOR'
if not fs.linesets: fs.linesets.new('outline')
ls=fs.linesets[0]; ls.select_silhouette=True; ls.select_border=True; ls.select_crease=True
if ls.linestyle is None: ls.linestyle=bpy.data.linestyles.new('anime_outline_style')
ls.linestyle.color=(0.03,0.03,0.06); ls.linestyle.thickness=2.2
sc.render.resolution_x=640; sc.render.resolution_y=1024; sc.render.resolution_percentage=100; sc.eevee.taa_render_samples=1
arm=bpy.data.objects['Armature']
if arm.animation_data: arm.animation_data.action=None
bpy.context.view_layer.update()
views={'front':((0,-4,0.85),(math.pi/2,0,0),1.95),'side':((4,0,0.85),(math.pi/2,0,math.pi/2),1.95),
'back':((0,4,0.85),(math.pi/2,0,math.pi),1.95),'threeq':((2.4,-2.4,0.85),(math.pi/2,0,math.radians(45)),1.95),
'head':((0,-2,1.52),(math.pi/2,0,0),0.55)}
for n,(loc,rot,ortho) in views.items():
    cam.location=loc; cam.rotation_euler=rot; cam.data.ortho_scale=ortho
    sc.render.filepath=os.path.join(OUT,f'{n}.png'); bpy.ops.render.render(write_still=True)
# clips front: hull outline, freestyle off for speed
sc.render.use_freestyle=False
for m in outline: m.show_render=False
cam.location=(0,-4,0.85); cam.rotation_euler=(math.pi/2,0,0); cam.data.ortho_scale=1.95
sc.render.resolution_x=320; sc.render.resolution_y=512; sc.eevee.taa_render_samples=1
for act in ['hello_Armature','walk_Armature','bow_Armature']:
    arm.animation_data_create(); arm.animation_data.action=bpy.data.actions[act]
    name=act.split('_')[0]
    for f in range(0,49,6):
        sc.frame_set(f); sc.render.filepath=os.path.join(OUT,'frames',f'{name}_{f:03d}.png')
        os.makedirs(os.path.dirname(sc.render.filepath),exist_ok=True)
        bpy.ops.render.render(write_still=True)
print('RENDERED')

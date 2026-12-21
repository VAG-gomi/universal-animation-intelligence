import bpy, math, os
OUT='~/workspace/uai/examples/final_model/out'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/final_model.blend')
for ob in list(bpy.data.objects):
    if ob.type=='EMPTY': bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/final_model.glb', export_format='GLB', export_animations=True)
print('EXPORTED GLB')
scene=bpy.context.scene
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO'; scene.display.shading.color_type='TEXTURE'
scene.display.shading.show_cavity=True
scene.render.resolution_x=300; scene.render.resolution_y=440
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('W'); scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(0.93,0.92,0.90,1)
cam=bpy.data.cameras.new('cam'); cam.type='ORTHO'; cam.ortho_scale=1.95
co=bpy.data.objects.new('cam',cam); scene.collection.objects.link(co); scene.camera=co
co.location=(0,-4,0.85); co.rotation_euler=(math.radians(90),0,0)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
os.makedirs(f'{OUT}/clipframes',exist_ok=True)
for clip in ['walk','bow']:
    act=bpy.data.actions[f'{clip}_Armature']
    arm.animation_data.action=act
    for t in arm.animation_data.nla_tracks: t.mute=True
    for f in range(0,49,3):
        scene.frame_set(f)
        scene.render.filepath=f'{OUT}/clipframes/{clip}_{f:03d}.png'
        bpy.ops.render.render(write_still=True)
    print('CLIP',clip)
# rest pose views workbench
arm.animation_data.action=None
for name,loc,rot in [('front',(0,-4,0.85),(90,0,0)),('side',(4,0,0.85),(90,0,90)),('back',(0,4,0.85),(90,0,180)),('threeq',(-2.6,-3.2,0.95),(85,0,-39))]:
    co.location=loc; co.rotation_euler=tuple(math.radians(a) for a in rot)
    scene.render.filepath=f'{OUT}/final_{name}.png'
    bpy.ops.render.render(write_still=True)
    print('VIEW',name)
cam.ortho_scale=0.62; co.location=(0,-4,1.50); co.rotation_euler=(math.radians(90),0,0)
scene.render.resolution_x=520; scene.render.resolution_y=520
scene.render.filepath=f'{OUT}/final_head.png'
bpy.ops.render.render(write_still=True)
print('VIEW head')

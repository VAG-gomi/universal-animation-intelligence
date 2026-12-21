import bpy, math, sys, os
argv=sys.argv[sys.argv.index('--')+1:]
blend_or_glb, outdir, tag = argv[0], argv[1], argv[2]
if blend_or_glb.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=blend_or_glb)
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=blend_or_glb)
for ob in list(bpy.data.objects):
    if ob.name=='Icosphere': bpy.data.objects.remove(ob, do_unlink=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
try: pass
except: pass
scene.render.resolution_x=420; scene.render.resolution_y=620
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('W'); scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(0.93,0.92,0.90,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=1.0
# sun
ld=bpy.data.lights.new('sun','SUN'); ld.energy=2.2
lo=bpy.data.objects.new('sun',ld); scene.collection.objects.link(lo)
lo.rotation_euler=(math.radians(50),0,math.radians(-30))
cam=bpy.data.cameras.new('cam'); cam.type='ORTHO'; cam.ortho_scale=1.95
co=bpy.data.objects.new('cam',cam); scene.collection.objects.link(co); scene.camera=co
views={'front':(0,-4,0.85,90,0,0),'side':(4,0,0.85,90,0,90),'back':(0,4,0.85,90,0,180),'threeq':(-2.6,-3.2,1.0,82,0,-39)}
only=argv[3].split(',') if len(argv)>3 else list(views)
for name,(x,y,z,rx,ry,rz) in views.items():
    if name not in only: continue
    co.location=(x,y,z); co.rotation_euler=(math.radians(rx),math.radians(ry),math.radians(rz))
    scene.render.filepath=os.path.join(outdir,f'{tag}_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED',name)
# head closeup front
cam.ortho_scale=0.62; co.location=(0,-4,1.47); co.rotation_euler=(math.radians(90),0,0)
scene.render.resolution_x=520; scene.render.resolution_y=520
scene.render.filepath=os.path.join(outdir,f'{tag}_head.png')
bpy.ops.render.render(write_still=True)
print('RENDERED head')

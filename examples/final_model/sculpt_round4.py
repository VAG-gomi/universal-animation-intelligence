import bpy, json
OUT='~/workspace/uai/examples/final_model/out'
LOG=json.load(open(f'{OUT}/stroke_log.json'))
def main():
    try:
        win=bpy.context.window_manager.windows[0]
        bpy.ops.wm.open_mainfile(filepath=f'{OUT}/final_model.blend')
        win=bpy.context.window_manager.windows[0]
        area=[a for a in win.screen.areas if a.type=='VIEW_3D'][0]
        region=[r for r in area.regions if r.type=='WINDOW'][0]
        with bpy.context.temp_override(window=win, area=area, region=region):
            mesh=[o for o in bpy.data.objects if o.type=='MESH'][0]
            bpy.context.view_layer.objects.active=mesh; mesh.select_set(True)
            bpy.ops.object.mode_set(mode='SCULPT')
            ts=bpy.context.tool_settings.sculpt; ts.use_symmetry_x=False
            rv=area.spaces.active.region_3d
            bpy.ops.view3d.view_axis(type='FRONT'); rv.view_location=(0,0,0.85); rv.view_distance=3.2
            bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
            def stroke(tool,pts,size=80,strength=0.6,label=''):
                ts.brush.sculpt_tool=tool; ts.brush.strength=1.0 if tool=='GRAB' else strength; ts.brush.size=size
                st=[]; d0=pts[0]
                for i,p in enumerate(pts):
                    mx=600+int((p[0]-d0[0])*260); my=400+int((p[2]-d0[2])*260)
                    st.append({"name":"s","mouse":(mx,my),"mouse_event":(mx,my),"is_start":i==0,
                        "location":p,"size":size,"pen_flip":False,"pressure":1.0,"time":i*0.08,"x_tilt":0.0,"y_tilt":0.0})
                before=[v.co.copy() for v in mesh.data.vertices]
                with bpy.context.temp_override(window=win,area=area,region=region,active_object=mesh,object=mesh):
                    bpy.ops.sculpt.brush_stroke(stroke=st,mode='NORMAL')
                d=max((v.co-b).length for v,b in zip(mesh.data.vertices,before))
                LOG.append({'label':label,'tool':tool,'pts':[list(p) for p in pts],'size':size,'strength':strength,'maxdiff':round(d,4),'round':5})
                print('STROKE',label,round(d,4),flush=True)
            def path(a,b,n=7): return [tuple(a[i]+(b[i]-a[i])*t/(n-1) for i in range(3)) for t in range(n)]
            for x in [-0.10,-0.05,0.0,0.05,0.10]:
                stroke('GRAB',path((x,-0.115,1.665),(x,-0.12,1.605)),size=42,label=f'bang_restore_{x}')
            for s in (-1,1):
                stroke('INFLATE',path((s*0.20,-0.02,1.32),(s*0.21,-0.02,1.30)),size=75,strength=0.5,label=f'shoulder_cap_{s}')
                stroke('SMOOTH',path((s*0.20,-0.05,1.34),(s*0.24,-0.05,1.24)),size=75,strength=0.5,label=f'shoulder_smooth_{s}')
            bpy.ops.object.mode_set(mode='OBJECT')
            bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/final_model.blend')
            json.dump(LOG,open(f'{OUT}/stroke_log.json','w'),indent=1)
            print('SAVED',len(LOG),flush=True)
    except Exception:
        import traceback; traceback.print_exc()
    bpy.ops.wm.quit_blender(); return None
bpy.app.timers.register(main,first_interval=1.0)

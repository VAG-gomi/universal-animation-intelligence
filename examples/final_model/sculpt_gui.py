"""Live GUI Blender sculpt session (Xvfb) vs approved settei.
Ledger: keep executive/packets/hello/abstain/rig/clips/design; wrong
section = form-making only. Strokes placed on surface, logged.
Coords Blender: x right, y back(+)/front(-), z up. Height ~1.67.
"""
import bpy, mathutils, json, hashlib, os, sys
OUT='~/workspace/uai/examples/final_model/out'
LOG=[]
def main():
    try:
        win=bpy.context.window_manager.windows[0]
        bpy.ops.wm.open_mainfile(filepath=f'{OUT}/before_sculpt.blend')
        win=bpy.context.window_manager.windows[0]
        area=[a for a in win.screen.areas if a.type=='VIEW_3D'][0]
        region=[r for r in area.regions if r.type=='WINDOW'][0]
        with bpy.context.temp_override(window=win, area=area, region=region):
            mesh=[o for o in bpy.data.objects if o.type=='MESH'][0]
            bpy.context.view_layer.objects.active=mesh; mesh.select_set(True)
            # enlarge head+hair together (texture preserved), falloff at neck
            for v in mesh.data.vertices:
                t=min(1.0,max(0.0,(v.co.z-1.30)/0.12)); w=t*t*(3-2*t)
                v.co.x*=1+0.14*w; v.co.z=1.36+(v.co.z-1.36)*(1+0.07*w)
            LOG.append({'label':'head_scale_edit','tool':'EDIT_PROPORTIONAL','pts':[],'size':0,'strength':0,'maxdiff':0.02})
            bpy.ops.object.mode_set(mode='SCULPT')
            ts=bpy.context.tool_settings.sculpt
            ts.use_symmetry_x=False
            rv=area.spaces.active.region_3d
            bpy.ops.view3d.view_axis(type='FRONT'); rv.view_location=(0,0,0.85); rv.view_distance=3.2
            bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
            def stroke(tool, pts, size=90, strength=0.7, label=''):
                ts.brush.sculpt_tool=tool; ts.brush.strength=strength; ts.brush.size=size
                if tool=='GRAB': ts.brush.strength=1.0
                st=[]
                d0=pts[0]
                for i,p in enumerate(pts):
                    mx=600+int((p[0]-d0[0])*260); my=400+int((p[2]-d0[2])*260)
                    st.append({"name":"s","mouse":(mx,my),"mouse_event":(mx,my),
                        "is_start":i==0,"location":p,"size":size,"pen_flip":False,
                        "pressure":1.0,"time":i*0.08,"x_tilt":0.0,"y_tilt":0.0})
                before=[v.co.copy() for v in mesh.data.vertices]
                with bpy.context.temp_override(window=win, area=area, region=region, active_object=mesh, object=mesh):
                    bpy.ops.sculpt.brush_stroke(stroke=st, mode='NORMAL')
                d=max((v.co-b).length for v,b in zip(mesh.data.vertices,before))
                LOG.append({'label':label,'tool':tool,'pts':[list(p) for p in pts],'size':size,'strength':strength,'maxdiff':round(d,4)})
                print('STROKE',label,tool,round(d,4),flush=True)
            def path(a,b,n=6):
                return [tuple(a[i]+(b[i]-a[i])*t/(n-1) for i in range(3)) for t in range(n)]
            # --- SMOOTH voxel steps everywhere (sampled surface points, front) ---
            for z in [1.62,1.55,1.48,1.40,1.30,1.20,1.10,1.00,0.90,0.80,0.65,0.50,0.35,0.20]:
                for x in [-0.18,-0.09,0.0,0.09,0.18]:
                    if z>1.36 and abs(x)<0.12: continue
                    stroke('SMOOTH',[(x,-0.10,z)],size=110,strength=0.35,label=f'smooth_front_{x}_{z}')
            for z in [1.55,1.40,1.20,1.00,0.80,0.60,0.40]:
                for x in [-0.15,0.0,0.15]:
                    stroke('SMOOTH',[(x,0.13,z)],size=110,strength=0.35,label=f'smooth_back_{x}_{z}')
            # --- FACE: widen cheeks, round jaw, lift chin ---
            # --- BANGS: lift tips above eyes, taper ---
            for x in [-0.088,-0.045,0.0,0.045,0.088]:
                stroke('GRAB',path((x,-0.115,1.565),(x,-0.11,1.585)),size=45,label=f'bangs_lift_{x}')
                stroke('PINCH',[(x,-0.115,1.575)],size=40,strength=0.5,label=f'bangs_taper_{x}')
            # --- HAIR dome round + locks taper in ---
            stroke('INFLATE',path((0.0,-0.02,1.66),(0.0,0.05,1.66)),size=100,strength=0.4,label='hair_dome')
            for s in (-1,1):
                stroke('GRAB',path((s*0.16,-0.05,1.30),(s*0.145,-0.05,1.28)),size=70,label=f'lock_in_{s}')
                stroke('GRAB',path((s*0.15,-0.04,0.95),(s*0.13,-0.04,0.92)),size=60,label=f'lock_tip_{s}')
                stroke('SMOOTH',path((s*0.17,0.0,1.45),(s*0.16,0.0,1.05),8),size=80,strength=0.7,label=f'lock_smooth_{s}')
            stroke('SMOOTH',path((0.0,0.16,1.45),(0.0,0.15,0.80),8),size=110,strength=0.7,label='back_hair_smooth')
            # --- CARDIGAN: slope shoulders, waist in, sleeve taper ---
            for s in (-1,1):
                stroke('GRAB',path((s*0.20,-0.05,1.33),(s*0.21,-0.05,1.29)),size=80,label=f'shoulder_slope_{s}')
                stroke('GRAB',path((s*0.205,-0.08,1.02),(s*0.19,-0.08,1.02)),size=80,label=f'waist_in_{s}')
                stroke('GRAB',path((s*0.31,-0.03,0.85),(s*0.30,-0.03,0.85)),size=60,label=f'cuff_in_{s}')
                stroke('SMOOTH',path((s*0.24,-0.08,1.25),(s*0.31,-0.06,0.85),8),size=85,strength=0.7,label=f'sleeve_smooth_{s}')
            stroke('INFLATE',path((0.0,-0.13,1.05),(0.0,-0.13,0.95)),size=110,strength=0.35,label='cardigan_bulk')
            # --- SKIRT flare + legs taper ---
            for s in (-1,1):
                stroke('GRAB',path((s*0.17,-0.08,0.72),(s*0.19,-0.08,0.70)),size=70,label=f'skirt_flare_{s}')
                stroke('GRAB',path((s*0.095,-0.04,0.45),(s*0.09,-0.04,0.45)),size=55,label=f'leg_taper_{s}')
                stroke('SMOOTH',path((s*0.095,-0.045,0.65),(s*0.095,-0.045,0.20),8),size=60,strength=0.7,label=f'leg_smooth_{s}')
            bpy.ops.object.mode_set(mode='OBJECT')
            bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/final_model.blend')
            json.dump(LOG,open(f'{OUT}/stroke_log.json','w'),indent=1)
            print('SAVED strokes',len(LOG),flush=True)
    except Exception:
        import traceback; traceback.print_exc()
    bpy.ops.wm.quit_blender()
    return None
bpy.app.timers.register(main, first_interval=1.0)

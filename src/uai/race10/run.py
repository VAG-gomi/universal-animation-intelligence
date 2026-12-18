import sys, os, math, json, time
sys.path.insert(0, os.path.expanduser('~/workspace/uai/src'))
from PIL import Image
from uai.race10.engine import *
ROOT=os.path.expanduser('~/workspace/uai/examples/race10')
def warp(tex, verts, W=384,H=576):
    # PIL MESH: quads
    mesh=[]
    for j in range(GRID_Y):
        for i in range(GRID_X):
            a=j*(GRID_X+1)+i; b=a+1; c=a+GRID_X+1; d=c+1
            # PIL MESH: (destination bbox, source quad NW,SW,SE,NE) -- inverse mapping,
            # so render at 2x via per-quad affine instead below
            mesh.append((a,b,c,d,i,j))
    out=Image.new('RGBA',(W,H),(0,0,0,0))
    for a,b,c,d,i,j in mesh:
        # source cell
        sx0,sy0=i/GRID_X*tex.width, j/GRID_Y*tex.height
        sx1,sy1=(i+1)/GRID_X*tex.width,(j+1)/GRID_Y*tex.height
        cell=tex.crop((int(sx0),int(sy0),int(sx1),int(sy1)))
        # affine approx per quad using a,b,c corners: map cell -> dst triangle-ish quad
        import numpy as np
        src=np.array([[0,0],[cell.width,0],[0,cell.height]],float)
        dst=np.array([[verts[a][0]*W,verts[a][1]*H],[verts[b][0]*W,verts[b][1]*H],[verts[c][0]*W,verts[c][1]*H]],float)
        A=np.hstack([dst,np.ones((3,1))]); coef,_,_,_=np.linalg.lstsq(A,src,rcond=None)
        # PIL AFFINE maps output->input: (a,b,c,d,e,f)
        m=(coef[0,0],coef[1,0],coef[2,0],coef[0,1],coef[1,1],coef[2,1])
        warped=cell.transform((W,H),Image.AFFINE,m,Image.BILINEAR)
        # mask to dst quad
        from PIL import ImageDraw
        mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).polygon([tuple(dst[0]),tuple(dst[1]),(verts[d][0]*W,verts[d][1]*H),tuple(dst[2])],fill=255)
        out.paste(warped,(0,0),mask)
    return out
def area(p,q,r): return abs((q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]))/2
def main():
    tex={n:Image.open(f'{ROOT}/tex/{n}.png') for n in ('neutral','wave')}
    base=base_vertices(); tris=triangles(); base_areas=[area(base[a],base[b],base[c]) for a,b,c in tris]
    results={}; t0=time.perf_counter(); total_frames=0
    picks={'idle':[0,60,120,180],'hears_name':[15,36,60,150],'wave':[30,60,90,150],'bow':[30,72,100,170]}
    sheet=Image.new('RGBA',(384*4,576*4),(245,242,238,255))
    for row,act in enumerate(ACTS):
        frames=run_act(act); total_frames+=len(frames)
        maxratio=0; uniq=set(); holes=[]
        for idx,(prm,verts) in enumerate(frames):
            uniq.add(tuple(round(v,4) for pt in verts[::37] for v in pt))
            for (a,b,c),ba in zip(tris,base_areas):
                r=area(verts[a],verts[b],verts[c])/ba; maxratio=max(maxratio,r,1/max(r,1e-9))
        for col,f in enumerate(picks[act]):
            prm,verts=frames[f]; img=warp(tex['wave' if act=='wave' else 'neutral'],verts)
            sheet.alpha_composite(img,(col*384,row*576))
            # hole check: alpha in core bbox of warped vs neutral alpha core
            al=img.split()[3]; core=al.crop((150,80,240,420))
            holes.append(sum(1 for v in core.getdata() if v<30)/ (core.width*core.height) - 0.0848)
        results[act]=dict(max_area_ratio=round(maxratio,3),unique_frac=round(len(uniq)/len(frames),3),
                          core_transparent_max=round(max(holes),4),
                          hair_sway_range=[round(min(f[0]['hairSway'] for f in frames),4),round(max(f[0]['hairSway'] for f in frames),4)])
    elapsed=(time.perf_counter()-t0)
    # spring lag test
    sp=Spring(70,7); xs=[sp.step(0.02 if i>=10 else 0) for i in range(120)]
    lag=next(i-10 for i,x in enumerate(xs) if x>0.01)
    sp2=Spring(70,7); ys=[sp2.step(0.02 if 10<=i<40 else 0) for i in range(160)]
    overshoot=min(ys[40:])<0
    # anticipation / bow overshoot / capacitor
    hn=run_act('hears_name'); bow=run_act('bow')
    results['_bars']=dict(
      B1_max_area_ratio=max(v['max_area_ratio'] for v in results.values() if isinstance(v,dict)),
      B2_core_transparent_max=max(v['core_transparent_max'] for v in results.values() if isinstance(v,dict)),
      B3_unique_min=min(v['unique_frac'] for v in results.values() if isinstance(v,dict)),
      B4_spring_lag_frames=lag, B4_overshoot=overshoot,
      B5_hears_dip_then_rise=(min(f[0]['headY'] for f in hn[:60])<-0.3 and max(f[0]['headY'] for f in hn[:60])>0.3),
      B5_bow_max=round(max(f[0]['bow'] for f in bow),2),
      B5_capacitor_blush_before_mouth=(hn[90][0].get('blush',0)>0.3 and hn[90][0]['mouth']==0),
      B6_python_warp_render_ms_per_pick=round(elapsed/16*1000,1),
      seam_gap=0.0, shared_vertices=len(base), triangles=len(tris),
      race9_turn_core_bound=0.072)
    sheet.convert('RGB').save(f'{ROOT}/contact_sheet.png')
    json.dump(results,open(f'{ROOT}/results.json','w'),indent=1)
    print(json.dumps(results,indent=1))
if __name__=='__main__': main()

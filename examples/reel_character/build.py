#!/usr/bin/env python3
"""Reel-character avatar: parametric skinned mesh, smooth weights, animator timing.
Ledger: keep executive/packets/hello-wave; fix only design->topology->weights->pose section.
Reference anchors (owner avatar): straight bangs, waist-long black hair, brown eyes,
blush, oversized beige V-cardigan buttons/pockets/rib cuffs, grey-navy-red plaid skirt.
Internal 3D, render 2D. Likeness owner-eye UNJUDGED."""
import json, math, pathlib, struct, subprocess
import numpy as np
from PIL import Image, ImageDraw
ROOT=pathlib.Path(__file__).parent; OUT=ROOT/"out"; OUT.mkdir(exist_ok=True)

# bones: name, parent, head xyz (y up, z toward viewer/front)
BONES=[
 ("pelvis",-1,(0,0.92,0)),("spine",0,(0,1.02,0)),("chest",1,(0,1.16,0)),
 ("neck",2,(0,1.30,0)),("head",3,(0,1.38,0)),
 ("shoulder_l",2,(-0.16,1.27,0)),("elbow_l",5,(-0.27,1.02,0.01)),("wrist_l",6,(-0.31,0.78,0.03)),
 ("shoulder_r",2,(0.16,1.27,0)),("elbow_r",8,(0.27,1.02,0.01)),("wrist_r",9,(0.31,0.78,0.03)),
 ("hip_l",0,(-0.085,0.90,0)),("knee_l",11,(-0.09,0.50,0)),("ankle_l",12,(-0.09,0.09,0)),
 ("hip_r",0,(0.085,0.90,0)),("knee_r",14,(0.09,0.50,0)),("ankle_r",15,(0.09,0.09,0)),
 ("hair_l",4,(-0.13,1.42,-0.03)),("hair_r",4,(0.13,1.42,-0.03)),("hair_back",4,(0,1.44,-0.10)),
 ("skirt",0,(0,0.94,0)),
]
BN={b[0]:i for i,b in enumerate(BONES)}
verts=[]; cols=[]; faces=[]; weights=[]  # weights list of dict bone->w
def add(v,c,w):
    verts.append(v); cols.append(c); weights.append(w); return len(verts)-1
def quad(a,b,c,d): faces.append((a,b,c)); faces.append((a,c,d))
def blend(pairs):
    s=sum(w for _,w in pairs); return {BN[n]:w/s for n,w in pairs if w>1e-4}
def smooth_w(y,y0,y1,b_low,b_high):
    t=min(1,max(0,(y-y0)/(y1-y0))); t=t*t*(3-2*t); return blend([(b_low,1-t),(b_high,t)])

def tube(points,radii,color,bone_fn,seg=14,cap=True,ellipse=(1,1),color_fn=None):
    """points list xyz; rings perpendicular approx using fixed frames."""
    rings=[]
    for i,p in enumerate(points):
        p=np.array(p,float)
        tang=np.array(points[min(i+1,len(points)-1)],float)-np.array(points[max(i-1,0)],float)
        tang/= (np.linalg.norm(tang)+1e-9)
        up=np.array([0,0,1.]) if abs(tang[2])<0.9 else np.array([0,1.,0])
        u=np.cross(up,tang); u/=np.linalg.norm(u)+1e-9; v=np.cross(tang,u)
        ring=[]
        for j in range(seg):
            a=2*math.pi*j/seg
            off=(u*math.cos(a)*ellipse[0]+v*math.sin(a)*ellipse[1])*radii[i]
            q=p+off; c=color_fn(q,a,i) if color_fn else color
            ring.append(add(tuple(q),c,bone_fn(tuple(q),i,j/seg)))
        rings.append(ring)
    for i in range(len(rings)-1):
        for j in range(seg): quad(rings[i][j],rings[i][(j+1)%seg],rings[i+1][(j+1)%seg],rings[i+1][j])
    if cap:
        for ri,flip in [(0,True),(-1,False)]:
            p=points[ri]; ci=add(tuple(p),color,bone_fn(tuple(p),ri%len(points),0))
            for j in range(seg):
                a,b=rings[ri][j],rings[ri][(j+1)%seg]
                faces.append((ci,b,a) if flip else (ci,a,b))
    return rings

def ellipsoid(center,radii,color,bone,seg=20,rings_n=14,taper_chin=0,color_fn=None,bone_fn=None):
    cx,cy,cz=center; rx,ry,rz=radii; grid=[]
    for i in range(rings_n+1):
        phi=math.pi*i/rings_n; row=[]
        for j in range(seg):
            th=2*math.pi*j/seg
            x=cx+rx*math.sin(phi)*math.cos(th); y=cy+ry*math.cos(phi); z=cz+rz*math.sin(phi)*math.sin(th)
            if taper_chin and y<cy:  # anime chin taper
                t=(cy-y)/ry; x=cx+(x-cx)*(1-taper_chin*t*t); z=cz+(z-cz)*(1-0.25*t*t)
            c=color_fn((x,y,z),th,phi) if color_fn else color
            w=bone_fn((x,y,z)) if bone_fn else blend([(bone,1)])
            row.append(add((x,y,z),c,w))
        grid.append(row)
    for i in range(rings_n):
        for j in range(seg): quad(grid[i][j],grid[i][(j+1)%seg],grid[i+1][(j+1)%seg],grid[i+1][j])

def lathe(profile,color,bone_fn,seg=24,color_fn=None,pleat=0):
    # profile: (y, rx, rz, cz)
    rings=[]
    for i,(y,rx,rz,cz) in enumerate(profile):
        ring=[]
        for j in range(seg):
            a=2*math.pi*j/seg; r=1+pleat*math.cos(a*12)
            x=rx*r*math.cos(a); z=cz+rz*r*math.sin(a)
            c=color_fn((x,y,z),a,i) if color_fn else color
            ring.append(add((x,y,z),c,bone_fn((x,y,z),i,j/seg)))
        rings.append(ring)
    for i in range(len(rings)-1):
        for j in range(seg): quad(rings[i][j],rings[i][(j+1)%seg],rings[i+1][(j+1)%seg],rings[i+1][j])
    return rings

SKIN=(0.98,0.82,0.70); HAIR=(0.07,0.055,0.06); HAIR2=(0.16,0.13,0.16)
CARD=(0.86,0.74,0.57); CARD_D=(0.76,0.63,0.46); WHITE=(0.97,0.95,0.92)
def torso_w(p,i,t): return smooth_w(p[1],0.98,1.24,"pelvis","chest") if p[1]<1.16 else smooth_w(p[1],1.10,1.32,"spine","neck")
# cardigan torso: oversized, bust, waist, hem flare; V-neck via color_fn front top skin/white triangle
def card_color(p,a,i):
    x,y,z=p
    if z>0.05 and y>1.13 and abs(x)<(y-1.13)*0.42: return (0.96,0.88,0.80)  # V opening
    if abs(x)<0.018 and z>0.08 and y<1.16: return CARD_D  # placket
    return CARD
lathe([(0.84,0.205,0.125,0),(0.90,0.20,0.12,0),(1.00,0.175,0.11,0),(1.10,0.185,0.12,0.01),
       (1.20,0.195,0.125,0.01),(1.28,0.175,0.11,0),(1.33,0.11,0.085,0)],CARD,torso_w,seg=28,color_fn=card_color)
# neck + head (anime proportions, chin taper)
tube([(0,1.26,0),(0,1.38,0.005)],[0.042,0.038],SKIN,lambda p,i,t:smooth_w(p[1],1.28,1.40,"neck","head"),seg=14)
ellipsoid((0,1.50,0),(0.125,0.145,0.115),SKIN,"head",seg=28,rings_n=20,taper_chin=0.45,
          bone_fn=lambda p:smooth_w(p[1],1.36,1.46,"neck","head"))
# ears
for s in (-1,1): ellipsoid((s*0.122,1.48,0),(0.022,0.035,0.028),SKIN,"head",seg=12,rings_n=8)
# hair cap: larger shell shifted back/up, face opening by only back hemisphere-ish via color? build lathe-like partial ellipsoid
def hair_cap():
    seg=28; rn=16; grid=[]
    for i in range(rn+1):
        phi=math.pi*i/rn; row=[]
        for j in range(seg):
            th=2*math.pi*j/seg
            x=0.138*math.sin(phi)*math.cos(th); y=1.525+0.155*math.cos(phi); z=-0.018+0.128*math.sin(phi)*math.sin(th)
            # push front lower hair up = bangs line handled separately; shrink front below brow
            if z>0.06 and y<1.56: z=0.06+(z-0.06)*0.25; y=max(y,1.545)
            row.append(add((x,y,z),HAIR if (j%5) else HAIR2,blend([("head",0.85),("hair_back",0.15)])))
        grid.append(row)
    for i in range(rn):
        for j in range(seg): quad(grid[i][j],grid[i][(j+1)%seg],grid[i+1][(j+1)%seg],grid[i+1][j])
hair_cap()
# straight bangs: curved panel across forehead with strand separations (color stripes)
def panel(x0,x1,y_top,y_bot,z_fn,color,bone,cols_n=18,rows_n=5,color_fn=None):
    grid=[]
    for i in range(rows_n+1):
        row=[]; y=y_top+(y_bot-y_top)*i/rows_n
        for j in range(cols_n+1):
            x=x0+(x1-x0)*j/cols_n; z=z_fn(x,y)
            c=color_fn(x,y,j) if color_fn else color
            row.append(add((x,y,z),c,blend([(bone,1)])))
        grid.append(row)
    for i in range(rows_n):
        for j in range(cols_n): quad(grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j])
panel(-0.105,0.105,1.635,1.545,lambda x,y:0.105-0.55*x*x,HAIR,"head",
      color_fn=lambda x,y,j: HAIR2 if j%4==0 else HAIR)
# long hair: back sheet volume + side strands to waist/hip, tapered tubes flattened
def hair_w(side):
    return lambda p,i,t: blend([("head",max(0,1-i/3)),(side,min(1,i/3))]) if i<3 else blend([(side,1)])
for s,side in [(-1,"hair_l"),(1,"hair_r")]:
    tube([(s*0.125,1.55,-0.01),(s*0.155,1.32,0.0),(s*0.165,1.08,0.02),(s*0.15,0.86,0.01),(s*0.11,0.72,-0.01)],
         [0.045,0.052,0.048,0.036,0.012],HAIR,hair_w(side),seg=12,ellipse=(0.75,1.25))
    tube([(s*0.10,1.52,0.06),(s*0.13,1.28,0.07),(s*0.135,1.05,0.075),(s*0.12,0.88,0.06)],
         [0.028,0.032,0.028,0.010],HAIR,hair_w(side),seg=10,ellipse=(0.7,1.1))
# back hair sheet
panel(-0.145,0.145,1.62,0.74,lambda x,y:-0.115+0.25*x*x,HAIR,"hair_back",cols_n=16,rows_n=10,
      color_fn=lambda x,y,j: HAIR2 if j%4==0 else HAIR)
# face: eyes (white+brown iris+dark pupil+highlight), brows, nose hint, mouth, blush
for s in (-1,1):
    ellipsoid((s*0.052,1.485,0.104),(0.026,0.020,0.012),WHITE,"head",seg=16,rings_n=10)
    ellipsoid((s*0.052,1.483,0.114),(0.015,0.017,0.008),(0.36,0.19,0.10),"head",seg=14,rings_n=10)
    ellipsoid((s*0.052,1.483,0.120),(0.007,0.009,0.005),(0.08,0.04,0.03),"head",seg=10,rings_n=8)
    ellipsoid((s*0.047,1.492,0.124),(0.004,0.004,0.003),WHITE,"head",seg=8,rings_n=6)
    tube([(s*0.028,1.522,0.108),(s*0.055,1.530,0.110),(s*0.082,1.524,0.100)],[0.004,0.005,0.003],(0.15,0.10,0.09),
         lambda p,i,t:blend([("head",1)]),seg=6)
    ellipsoid((s*0.075,1.445,0.092),(0.034,0.016,0.010),(0.98,0.62,0.58),"head",seg=14,rings_n=8)  # blush
ellipsoid((0,1.452,0.112),(0.006,0.010,0.006),(0.92,0.68,0.58),"head",seg=8,rings_n=6)
tube([(-0.016,1.418,0.096),(0,1.414,0.100),(0.016,1.418,0.096)],[0.0035,0.004,0.0035],(0.72,0.38,0.36),
     lambda p,i,t:blend([("head",1)]),seg=6)
# sleeves oversized + rib cuffs + hands with fingers hint
for s,sh,el,wr in [(-1,"shoulder_l","elbow_l","wrist_l"),(1,"shoulder_r","elbow_r","wrist_r")]:
    def arm_w(p,i,t,sh=sh,el=el,wr=wr):
        # i along tube points 0..4
        if i<=1: return blend([(sh,1-i*0.4),("chest",i*0.4 if i==0 else 0),(el,0.4 if i==1 else 0)])
        if i==2: return blend([(sh,0.25),(el,0.75)])
        if i==3: return blend([(el,0.45),(wr,0.55)])
        return blend([(wr,1)])
    tube([(s*0.15,1.29,0),(s*0.22,1.16,0.005),(s*0.27,1.02,0.01),(s*0.30,0.89,0.02),(s*0.315,0.79,0.03)],
         [0.075,0.082,0.072,0.062,0.052],CARD,arm_w,seg=16,
         color_fn=lambda p,a,i: CARD_D if i>=3 else CARD)
    ellipsoid((s*0.32,0.735,0.035),(0.032,0.05,0.02),SKIN,wr,seg=14,rings_n=10)
    for f in range(4):
        tube([(s*0.32+(f-1.5)*0.013,0.70,0.04),(s*0.32+(f-1.5)*0.015,0.655,0.045)],[0.007,0.005],SKIN,
             lambda p,i,t,wr=wr:blend([(wr,1)]),seg=6)
# buttons + pockets
for y in (1.08,0.97,0.875):
    ellipsoid((0,y,0.122 if y>1 else 0.118),(0.016,0.016,0.008),(0.16,0.12,0.10),"spine",seg=12,rings_n=8)
for s in (-1,1):
    panel(s*0.055,s*0.155,0.96,0.875,lambda x,y:0.108-0.35*(abs(x)-0.10)**2,CARD_D,"pelvis",cols_n=6,rows_n=4)
# plaid skirt pleated, vertex-color plaid
def plaid(p,a,i):
    x,y,z=p
    u=(a/(2*math.pi)*16)%1; v=((y-0.62)/0.055)%1
    base=(0.62,0.64,0.68)
    if u<0.28 or v<0.28: base=(0.20,0.24,0.36)
    if u<0.06 or v<0.06: base=(0.72,0.18,0.20)
    if 0.45<u<0.52: base=(0.92,0.92,0.90)
    return base
lathe([(0.90,0.185,0.115,0),(0.82,0.215,0.135,0),(0.72,0.255,0.16,0),(0.62,0.29,0.185,0)],
      (0.5,0.5,0.55),lambda p,i,t:blend([("pelvis",0.35),("skirt",0.65)]),seg=40,color_fn=plaid,pleat=0.035)
# legs + shoes
for s,hip,knee,ank in [(-1,"hip_l","knee_l","ankle_l"),(1,"hip_r","knee_r","ankle_r")]:
    def leg_w(p,i,t,hip=hip,knee=knee,ank=ank):
        if i==0: return blend([(hip,1)])
        if i==1: return blend([(hip,0.45),(knee,0.55)])
        if i==2: return blend([(knee,0.5),(ank,0.5)])
        return blend([(ank,1)])
    tube([(s*0.085,0.88,0),(s*0.09,0.66,0.005),(s*0.09,0.50,0.01),(s*0.09,0.28,0),(s*0.09,0.10,0)],
         [0.068,0.060,0.050,0.042,0.033],SKIN,leg_w,seg=14)
    ellipsoid((s*0.09,0.055,0.05),(0.05,0.055,0.115),(0.18,0.13,0.12),ank,seg=14,rings_n=10)

V=np.array(verts,float); C=np.array(cols,float); F=np.array(faces,int)
# skin weight matrices top4
W=np.zeros((len(V),len(BONES)))
for i,w in enumerate(weights):
    for b,val in w.items(): W[i,b]=val
W/=W.sum(1,keepdims=True)

# ---- animation: bone rotations (axis, degrees) keyframe tracks, ease in/out ----
def ease(t): return t*t*(3-2*t)
def track(keys,t):
    # keys [(time,value)] smoothstep between, hold ends
    if t<=keys[0][0]: return keys[0][1]
    for (t0,v0),(t1,v1) in zip(keys,keys[1:]):
        if t<=t1: return v0+(v1-v0)*ease((t-t0)/(t1-t0))
    return keys[-1][1]
def rot(axis,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a)
    if axis=='x': return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
    if axis=='y': return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
    return np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
def pose(action,t):
    """returns dict bone->(R, offset) local; anticipation/followthrough built in tracks"""
    P={}
    def setb(n,axis,deg,off=(0,0,0)): P[n]=(rot(axis,deg),np.array(off,float))
    breathe=math.sin(t*2*math.pi*0.25)*1.2
    if action=="hello":
        # anticipation dip 0-.15, raise .15-.45, wave .45-.85, settle
        raise_=track([(0,0),(0.15,-8),(0.45,128),(0.85,128),(1,10)],t)  # shoulder_r z
        wave=math.sin(max(0,t-0.45)*2*math.pi*3)*22*track([(0.4,0),(0.5,1),(0.85,1),(0.95,0)],t) if t>0.4 else 0
        setb("shoulder_r",'z',raise_); setb("elbow_r",'z',track([(0,0),(0.45,18),(1,0)],t)+wave)
        setb("wrist_r",'z',wave*0.7)
        setb("head",'z',track([(0,0),(0.3,4),(0.6,-3),(1,0)],t))  # shy tilt
        setb("chest",'y',track([(0,0),(0.45,-6),(1,0)],t))
        lag=track([(0,0),(0.5,0),(0.75,5),(1,0)],t)
        setb("hair_r",'z',lag); setb("hair_l",'z',lag*0.6); setb("skirt",'z',lag*0.3)
        setb("shoulder_l",'z',-track([(0,0),(0.5,10),(1,0)],t))  # shy hand-in
    elif action=="walk":
        ph=t*2*math.pi*2  # 2 cycles
        for s,side in [(1,'l'),(-1,'r')]:
            setb(f"hip_{side}",'x',38*math.sin(ph)*s)
            setb(f"knee_{side}",'x',-max(0,45*math.sin(ph-0.7))*s if s>0 else -max(0,45*math.sin(ph+math.pi-0.7)))
            setb(f"ankle_{side}",'x',12*math.sin(ph+0.5)*s)
            setb(f"shoulder_{side}",'x',-24*math.sin(ph)*s)
            setb(f"elbow_{side}",'x',-12-8*math.sin(ph)*s)
        bob=abs(math.sin(ph))*0.035
        setb("pelvis",'y',6*math.sin(ph),(0,bob,0))
        setb("chest",'y',-7*math.sin(ph)); setb("head",'x',3*math.sin(ph*2))
        setb("hair_back",'x',6*math.sin(ph-0.9)); setb("hair_l",'x',5*math.sin(ph-1.1)); setb("hair_r",'x',5*math.sin(ph-1.0))
        setb("skirt",'x',7*math.sin(ph-0.8))
    elif action=="bow":
        bend=track([(0,0),(0.18,-5),(0.5,42),(0.72,42),(1,0)],t)  # anticipation back, bow, hold, return
        setb("spine",'x',bend*0.45); setb("chest",'x',bend*0.4); setb("neck",'x',bend*0.25); setb("head",'x',bend*0.2)
        setb("shoulder_l",'x',bend*0.25); setb("shoulder_r",'x',bend*0.25)
        lag=track([(0,0),(0.5,0),(0.68,14),(0.9,4),(1,0)],t)  # hair follow-through after torso stops
        setb("hair_back",'x',lag); setb("hair_l",'x',lag*0.8); setb("hair_r",'x',lag*0.8)
        setb("skirt",'x',-bend*0.18)
        setb("pelvis",'x',0,(0,-0.02*track([(0,0),(0.5,1),(1,0)],t),0))
    setb("chest",'x',P.get("chest",(np.eye(3),0))[0][1,2]*0+breathe) if action=="idle" else None
    return P
def bone_mats(P):
    # world matrix per bone: T(head) * parentR... simplified FK with offsets from parent head
    M=[None]*len(BONES); T=[None]*len(BONES)
    for i,(name,parent,head) in enumerate(BONES):
        R,off=P.get(name,(np.eye(3),np.zeros(3)))
        head=np.array(head,float)
        if parent<0:
            Rw=R; tw=head+off-R@head
        else:
            Rp,tp=M[parent],T[parent]
            # parent transform applied to head, then local rotation about transformed head
            hw=Rp@head+tp
            Rw=Rp@R; tw=hw+off-Rw@head
        M[i],T[i]=Rw,tw
    return M,T
def deform(action,t):
    M,T=bone_mats(pose(action,t))
    out=np.zeros_like(V)
    for b in range(len(BONES)):
        w=W[:,b][:,None]
        if w.max()>0: out+=w*(V@M[b].T+T[b])
    return out

def render(Vp,Wimg=480,Himg=640,yaw=0,pitch=0.06,bg=(238,240,244),silhouette=False):
    # camera orbit yaw around center
    c=np.array([0,0.85,0.]); X=Vp-c
    X=X@rot('y',yaw).T; X=X@rot('x',pitch).T
    scale=Himg*0.52; px=(X[:,0]*scale+Wimg/2); py=(Himg*0.52-X[:,1]*scale); depth=X[:,2]
    img=np.tile(np.array(bg,float),(Himg,Wimg,1)); zb=np.full((Himg,Wimg),-1e9)
    # face shading
    tri=X[F]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    ln=np.linalg.norm(n,axis=1)+1e-9; n=n/ln[:,None]
    light=np.array([-0.4,0.7,0.65]); light/=np.linalg.norm(light)
    shade=0.55+0.45*np.abs(n@light)
    fc=C[F].mean(1)*shade[:,None]
    if silhouette: fc=np.zeros_like(fc)
    order=np.argsort(depth[F].mean(1))  # painter far->near (z toward viewer)
    im=Image.fromarray(img.astype(np.uint8)); dr=ImageDraw.Draw(im)
    for fi in order:
        pts=[(px[i],py[i]) for i in F[fi]]
        if max(p[1] for p in pts)<0 or min(p[1] for p in pts)>Himg: continue
        col=tuple(int(min(255,max(0,v*255))) for v in fc[fi])
        dr.polygon(pts,fill=col)
    return im

# model sheet turnaround + silhouette
sheet=Image.new("RGB",(1440,640),(238,240,244))
for k,yaw in enumerate([0,90,180]):
    sheet.paste(render(V,480,640,yaw=yaw),(k*480,0))
sheet.save(OUT/"model_sheet_turnaround.png")
sil=render(V,480,640,silhouette=True); sil.save(OUT/"silhouette.png")
# pose sheet extremes
poses=Image.new("RGB",(1440,640),(238,240,244))
for k,(a,t) in enumerate([("hello",0.65),("walk",0.18),("bow",0.6)]):
    poses.paste(render(deform(a,t),480,640,yaw=-18),(k*480,0))
poses.save(OUT/"pose_sheet.png")
# video reel: hello, walk, bow each 2s 24fps + labels
frames=[]
for a,label in [("hello","HELLO - greeting wave"),("walk","WALK"),("bow","BOW")]:
    for i in range(60):
        im=render(deform(a,i/59),480,640,yaw=-14)
        dr=ImageDraw.Draw(im); dr.rectangle([0,600,480,640],fill=(30,30,36)); dr.text((16,612),label,fill=(255,255,255))
        frames.append(im)
tmp=OUT/"frames"; tmp.mkdir(exist_ok=True)
for i,im in enumerate(frames): im.save(tmp/f"f{i:04d}.png")
subprocess.run(["ffmpeg","-y","-framerate","30","-i",str(tmp/"f%04d.png"),"-c:v","libx264","-pix_fmt","yuv420p",
                str(OUT/"reel_character.mp4")],check=True,capture_output=True)
# metrics
def excursion(action, bone_part_mask):
    pts=[deform(action,t)[bone_part_mask].mean(0) for t in np.linspace(0,1,25)]
    return float(sum(np.linalg.norm(pts[i+1]-pts[i]) for i in range(len(pts)-1)))
hand_mask=W[:,BN["wrist_r"]]>0.5; head_mask=W[:,BN["head"]]>0.5; shoe_mask=W[:,BN["ankle_l"]]>0.5
metrics={
 "verts":int(len(V)),"tris":int(len(F)),"bones":len(BONES),
 "weight_sum_min":float(W.sum(1).min()),"weight_sum_max":float(W.sum(1).max()),
 "verts_multi_bone_frac":float(( (W>0.05).sum(1)>1).mean()),
 "max_weight_frac_rigid":float((W.max(1)>0.99).mean()),
 "bbox":[float(x) for x in (V.max(0)-V.min(0))],
 "hair_lowest_y":float(V[C[:,0]<0.2][:,1].min()),
 "hello_hand_path_m":excursion("hello",hand_mask),
 "walk_shoe_path_m":excursion("walk",shoe_mask),
 "bow_head_path_m":excursion("bow",head_mask),
 "freeze_hello_path_m":0.0,
}
# deformation smoothness: max edge stretch in poses vs rest (sample edges)
edges=set()
for a,b,c in F[::3]:
    edges.add(tuple(sorted((a,b)))); edges.add(tuple(sorted((b,c))))
E=np.array(list(edges)); rest=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)+1e-9
for a,t in [("hello",0.65),("walk",0.18),("bow",0.6)]:
    Vp=deform(a,t); st=np.linalg.norm(Vp[E[:,0]]-Vp[E[:,1]],axis=1)/rest
    metrics[f"{a}_edge_stretch_p99"]=float(np.percentile(st,99)); metrics[f"{a}_edge_stretch_max"]=float(st.max())
(OUT/"metrics.json").write_text(json.dumps(metrics,indent=2))
# GLB export with skin weights + skeleton (static bind, animations as bone node tracks omitted: bind+skin proof)
def export_glb(path):
    # buffers: pos, color, joints(ubyte4), weights(float4), indices
    top=np.argsort(-W,axis=1)[:,:4]; tw=np.take_along_axis(W,top,1); tw/=tw.sum(1,keepdims=True)
    bufs=[V.astype(np.float32).tobytes(),C.astype(np.float32).tobytes(),
          top.astype(np.uint8).tobytes(),tw.astype(np.float32).tobytes(),F.astype(np.uint32).tobytes()]
    # inverse bind matrices: translation -head
    ibm=[]
    for name,parent,head in BONES:
        m=np.eye(4); m[:3,3]=-np.array(head); ibm.append(m.T.astype(np.float32))  # column-major
    bufs.append(np.array(ibm).tobytes())

    # animation clips sampled from pose tracks
    def quat(R):
        tr=np.trace(R)
        if tr>0:
            q=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],1+tr])
        else:
            i=np.argmax(np.diag(R)); j,k=(i+1)%3,(i+2)%3
            q=np.zeros(4); q[i]=1+R[i,i]-R[j,j]-R[k,k]; q[j]=R[j,i]+R[i,j]; q[k]=R[k,i]+R[i,k]; q[3]=R[k,j]-R[j,k]
        return (q/(np.linalg.norm(q)+1e-12)).astype(np.float32)
    animations=[]; extra_acc=[]
    times=np.linspace(0,2,31).astype(np.float32)
    # placeholder indices resolved after acc list built below via marker
    anim_raw=[]
    for action in ["hello","walk","bow"]:
        samplers=[]; channels=[]
        for bi,(name,parent,head) in enumerate(BONES):
            qs=[]; ts=[]
            ph=np.array(BONES[parent][2]) if parent>=0 else np.zeros(3)
            for tt in np.linspace(0,1,31):
                R,off=pose(action,float(tt)).get(name,(np.eye(3),np.zeros(3)))
                qs.append(quat(R)); ts.append((np.array(head)-ph+off).astype(np.float32))
            anim_raw.append((action,bi,np.array(qs),np.array(ts)))
    # append buffers for times + each track
    time_buf_idx=len(bufs); bufs.append(times.tobytes())
    track_buf={}
    for action,bi,qs,ts in anim_raw:
        track_buf[(action,bi,'r')]=len(bufs); bufs.append(qs.tobytes())
        track_buf[(action,bi,'t')]=len(bufs); bufs.append(ts.tobytes())
    blob=b""; views=[]; off=0
    for b in bufs:
        if off%4: blob+=b"\0"*(4-off%4); off=len(blob)
        views.append({"buffer":0,"byteOffset":off,"byteLength":len(b)}); blob+=b; off=len(blob)
    n=len(V)
    acc=[{"bufferView":0,"componentType":5126,"count":n,"type":"VEC3","min":V.min(0).tolist(),"max":V.max(0).tolist()},
         {"bufferView":1,"componentType":5126,"count":n,"type":"VEC3"},
         {"bufferView":2,"componentType":5121,"count":n,"type":"VEC4"},
         {"bufferView":3,"componentType":5126,"count":n,"type":"VEC4"},
         {"bufferView":4,"componentType":5125,"count":int(F.size),"type":"SCALAR"},
         {"bufferView":5,"componentType":5126,"count":len(BONES),"type":"MAT4"}]

    # accessors for animation (append after base 6)
    time_acc=len(acc); acc.append({"bufferView":time_buf_idx,"componentType":5126,"count":31,"type":"SCALAR","min":[0.0],"max":[2.0]})
    animations=[]
    for action in ["hello","walk","bow"]:
        samplers=[]; channels=[]
        for bi in range(len(BONES)):
            for apath,kind in [("rotation",'r'),("translation",'t')]:
                acc.append({"bufferView":track_buf[(action,bi,kind)],"componentType":5126,"count":31,"type":"VEC4" if kind=='r' else "VEC3"})
                samplers.append({"input":time_acc,"output":len(acc)-1,"interpolation":"LINEAR"})
                channels.append({"sampler":len(samplers)-1,"target":{"node":1+bi,"path":apath}})
        animations.append({"name":action,"samplers":samplers,"channels":channels})
    nodes=[{"name":"mesh","mesh":0,"skin":0}]
    for i,(name,parent,head) in enumerate(BONES):
        ph=np.array(BONES[parent][2]) if parent>=0 else np.zeros(3)
        nodes.append({"name":name,"translation":(np.array(head)-ph).tolist(),"children":[]})
    for i,(name,parent,head) in enumerate(BONES):
        if parent>=0: nodes[1+parent]["children"].append(1+i)
    gltf={"asset":{"version":"2.0","generator":"reel_character build.py"},
      "scene":0,"scenes":[{"nodes":[0,1]}],
      "nodes":nodes,
      "meshes":[{"primitives":[{"attributes":{"POSITION":0,"COLOR_0":1,"JOINTS_0":2,"WEIGHTS_0":3},"indices":4}]}],
      "skins":[{"joints":list(range(1,1+len(BONES))),"inverseBindMatrices":5,"skeleton":1}],
      "animations":animations,"accessors":acc,"bufferViews":views,"buffers":[{"byteLength":len(blob)}]}
    js=json.dumps(gltf).encode(); js+=b" "*(4-len(js)%4 if len(js)%4 else 0)
    if len(blob)%4: blob+=b"\0"*(4-len(blob)%4)
    total=12+8+len(js)+8+len(blob)
    with open(path,"wb") as f:
        f.write(struct.pack("<III",0x46546C67,2,total)); f.write(struct.pack("<II",len(js),0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II",len(blob),0x004E4942)); f.write(blob)
export_glb(OUT/"avatar_skinned.glb")
print(json.dumps(metrics,indent=2))

#!/usr/bin/env python3
"""Settei -> 3D template. Ledger: keep executive/packets/hello/abstain;
fix only design->model section. SDF smooth-union sculpt volumes +
surface-nets topology, texture atlas per shell, smooth skin weights,
rig + hello/walk/bow GLB clips. Legs/shoes INVENTED (source cropped)."""
import json, math, pathlib, struct, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=pathlib.Path(__file__).parent; OUT=ROOT/"out"; OUT.mkdir(exist_ok=True)
rng=np.random.default_rng(20261220)

# ---------- bones ----------
BONES=[
 ("pelvis",-1,(0,0.92,0)),("spine",0,(0,1.04,0)),("chest",1,(0,1.18,0)),
 ("neck",2,(0,1.32,0)),("head",3,(0,1.40,0)),
 ("shoulder_l",2,(-0.17,1.28,0)),("elbow_l",5,(-0.28,1.03,0.01)),("wrist_l",6,(-0.32,0.80,0.03)),
 ("shoulder_r",2,(0.17,1.28,0)),("elbow_r",8,(0.28,1.03,0.01)),("wrist_r",9,(0.32,0.80,0.03)),
 ("hip_l",0,(-0.09,0.90,0)),("knee_l",11,(-0.095,0.50,0)),("ankle_l",12,(-0.095,0.10,0)),
 ("hip_r",0,(0.09,0.90,0)),("knee_r",14,(0.095,0.50,0)),("ankle_r",15,(0.095,0.10,0)),
 ("hair_l1",4,(-0.13,1.48,-0.02)),("hair_l2",17,(-0.155,1.20,0.0)),("hair_l3",18,(-0.15,0.92,0.01)),
 ("hair_r1",4,(0.13,1.48,-0.02)),("hair_r2",20,(0.155,1.20,0.0)),("hair_r3",21,(0.15,0.92,0.01)),
 ("hair_b1",4,(0,1.50,-0.10)),("hair_b2",23,(0,1.18,-0.13)),("hair_b3",24,(0,0.90,-0.12)),
 ("skirt_l",0,(-0.12,0.90,0)),("skirt_r",0,(0.12,0.90,0)),("skirt_b",0,(0,0.90,-0.10)),
]
BN={b[0]:i for i,b in enumerate(BONES)}
TAILS={}  # bone segment tail for weight distance
for i,(n,p,h) in enumerate(BONES):
    kids=[BONES[j][2] for j in range(len(BONES)) if BONES[j][1]==i]
    TAILS[n]=np.mean(kids,axis=0) if kids else np.array(h)+np.array([0,0.12,0])

# ---------- SDF grid ----------
STEP=0.016
XS=np.arange(-0.48,0.48+STEP,STEP); YS=np.arange(-0.02,1.72+STEP,STEP); ZS=np.arange(-0.36,0.36+STEP,STEP)
NX,NY,NZ=len(XS),len(YS),len(ZS)
X=XS[:,None,None]; Y=YS[None,:,None]; Z=ZS[None,None,:]
def smin(a,b,k=0.025):
    # polynomial smooth min
    h=np.clip(0.5+0.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def ell(c,r):
    q=np.sqrt(((X-c[0])/r[0])**2+((Y-c[1])/r[1])**2+((Z-c[2])/r[2])**2)
    return (q-1)*min(r)
def cap(a,b,r):
    a=np.array(a,float); b=np.array(b,float)
    ba=b-a; t=np.clip(((X-a[0])*ba[0]+(Y-a[1])*ba[1]+(Z-a[2])*ba[2])/(ba@ba),0,1)
    dx=(X-a[0])-ba[0]*t; dy=(Y-a[1])-ba[1]*t; dz=(Z-a[2])-ba[2]*t
    return np.sqrt(dx*dx+dy*dy+dz*dz)-r
def rbox(c,h,r=0.02):
    qx=np.abs(X-c[0])-(h[0]-r); qy=np.abs(Y-c[1])-(h[1]-r); qz=np.abs(Z-c[2])-(h[2]-r)
    return np.sqrt(np.maximum(qx,0)**2+np.maximum(qy,0)**2+np.maximum(qz,0)**2)+np.minimum(np.maximum(qx,np.maximum(qy,qz)),0)-r
def union(*ds,k=0.025):
    out=ds[0]
    for d in ds[1:]: out=smin(out,d,k)
    return out
def subtract(a,b): return np.maximum(a,-b)

def skin_sdf():
    parts=[ell((0,1.535,0),(0.118,0.116,0.108)),          # head
           ell((0,1.455,0.012),(0.078,0.062,0.078)),       # jaw/chin taper mass
           cap((0,1.24,0),(0,1.42,0.005),0.040),           # neck
           ell((0,1.20,0.01),(0.13,0.16,0.095))]           # chest under V
    for s in (-1,1):
        parts.append(ell((s*0.325,0.725,0.04),(0.034,0.052,0.022)))  # hand (sleeve covers wrist)
        for f in range(4):
            parts.append(cap((s*0.325+(f-1.5)*0.014,0.685,0.045),(s*0.325+(f-1.5)*0.016,0.635,0.05),0.0075))
        parts.append(cap((s*0.09,0.92,0),(s*0.095,0.52,0.005),0.062))   # thigh INVENTED
        parts.append(cap((s*0.095,0.52,0.005),(s*0.095,0.12,0),0.045))   # shin INVENTED
        parts.append(ell((s*0.095,0.055,0.055),(0.052,0.055,0.12)))      # shoe INVENTED
    return union(*parts,k=0.02)
def hair_sdf():
    cap_h=ell((0,1.555,-0.015),(0.136,0.128,0.126))
    face_cut=np.maximum(np.maximum(ell((0,1.48,0.07),(0.108,0.105,0.09)),Y-1.575),0.015-Z)
    parts=[subtract(cap_h,face_cut)]
    # bangs clumps with gaps
    for cx,w in [(-0.088,0.030),(-0.045,0.026),(0.0,0.028),(0.045,0.026),(0.088,0.030)]:
        parts.append(rbox((cx,1.605,0.092),(w,0.045,0.028),0.016))
    for s in (-1,1):  # hime locks, real thickness
        parts.append(cap((s*0.122,1.58,0.045),(s*0.150,1.18,0.065),0.040))
        parts.append(cap((s*0.150,1.18,0.065),(s*0.145,0.90,0.055),0.034))
        parts.append(cap((s*0.145,0.90,0.055),(s*0.125,0.70,0.03),0.018))
    # back mass chain to below waist, strand tips
    for cy,rx in [(1.48,0.16),(1.28,0.175),(1.08,0.175),(0.90,0.16),(0.76,0.13)]:
        parts.append(ell((0,cy,-0.105),(rx,0.16,0.078)))
    for cx in (-0.09,-0.045,0,0.045,0.09):
        parts.append(cap((cx,0.82,-0.11),(cx*0.8,0.64,-0.09),0.026))
    return union(*parts,k=0.022)
def cardigan_sdf():
    parts=[]
    for cy,rx,rz in [(0.88,0.215,0.135),(0.98,0.205,0.13),(1.08,0.20,0.128),(1.18,0.21,0.135),(1.28,0.195,0.125),(1.34,0.14,0.10)]:
        parts.append(ell((0,cy,0),(rx,0.11,rz)))
    for s in (-1,1):
        parts.append(cap((s*0.16,1.30,0),(s*0.27,1.04,0.01),0.086))   # oversized sleeve
        parts.append(cap((s*0.27,1.04,0.01),(s*0.32,0.79,0.03),0.070)) # cuff past wrist
        parts.append(rbox((s*0.105,0.945,0.125),(0.052,0.055,0.022),0.015))  # patch pocket
    parts.append(rbox((0,1.02,0.128),(0.020,0.20,0.018),0.012))  # placket
    for by in (1.10,0.99,0.885):
        parts.append(ell((0,by,0.145),(0.017,0.017,0.010)))
    body=union(*parts,k=0.025)
    wedge=np.maximum(np.maximum(0.075-Z,1.155-Y),np.abs(X)-(Y-1.155)*0.62)  # V-neck cut
    return subtract(body,wedge)
def skirt_sdf():
    t=np.clip((0.92-Y)/0.32,0,1)  # 0 waist -> 1 hem (y .92->.60)
    a=0.20+0.105*t; b=0.13+0.065*t
    ang=np.arctan2(Z,X); pleat=1+0.045*np.cos(ang*14)
    q=np.sqrt((X/(a*pleat))**2+(Z/(b*pleat))**2)
    d=(q-1)*0.13
    return np.maximum(d,np.maximum(Y-0.925,0.595-Y))

SHELLS=[("skin",skin_sdf),("hair",hair_sdf),("cardigan",cardigan_sdf),("skirt",skirt_sdf)]

# ---------- surface nets ----------
CORNERS=np.array([[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]])
EDGES=[(0,1),(2,3),(4,5),(6,7),(0,2),(1,3),(4,6),(5,7),(0,4),(1,5),(2,6),(3,7)]
def surface_nets(d):
    inside=d<0
    # mixed cells
    c=inside[:-1,:-1,:-1]
    mixed=np.zeros_like(c)
    for o in CORNERS[1:]:
        mixed|=inside[o[0]:NX-1+o[0],o[1]:NY-1+o[1],o[2]:NZ-1+o[2]]!=c
    cells=np.argwhere(mixed)
    vid=-np.ones((NX-1,NY-1,NZ-1),dtype=np.int64); vid[mixed]=np.arange(len(cells))
    # vertex position: average edge crossings
    pos=np.zeros((len(cells),3)); cnt=np.zeros(len(cells))
    vals=np.stack([d[cells[:,0]+o[0],cells[:,1]+o[1],cells[:,2]+o[2]] for o in CORNERS],axis=1)
    base=np.stack([XS[cells[:,0]],YS[cells[:,1]],ZS[cells[:,2]]],axis=1)
    for a,b in EDGES:
        va,vb=vals[:,a],vals[:,b]; m=(va<0)!=(vb<0)
        if not m.any(): continue
        t=np.zeros(len(cells)); t[m]=va[m]/(va[m]-vb[m])
        pa=base+CORNERS[a]*STEP; pb=base+CORNERS[b]*STEP
        pos[m]+=pa[m]+(pb[m]-pa[m])*t[m,None]; cnt[m]+=1
    pos/=np.maximum(cnt,1)[:,None]
    faces=[]
    # quads around sign-changing grid edges, 3 axes
    for axis in range(3):
        d0=np.take(d,range(d.shape[axis]-1),axis=axis); d1=np.take(d,range(1,d.shape[axis]),axis=axis)
        cross=(d0<0)!=(d1<0)
        idx=np.argwhere(cross)
        others=[a for a in range(3) if a!=axis]
        # four adjacent cells offsets in other axes: (-1,-1),(0,-1),(0,0),(-1,0)
        quads=[]; valid=np.ones(len(idx),bool); cell_ids=[]
        for o1,o2 in [(-1,-1),(0,-1),(0,0),(-1,0)]:
            ci=idx.copy(); ci[:,others[0]]+=o1; ci[:,others[1]]+=o2
            ok=np.all((ci>=0)&(ci<np.array([NX-1,NY-1,NZ-1])),axis=1)
            valid&=ok
            cc=np.clip(ci,0,np.array([NX-2,NY-2,NZ-2]))
            cell_ids.append(vid[cc[:,0],cc[:,1],cc[:,2]])
        cell_ids=np.stack(cell_ids,axis=1)
        valid&=np.all(cell_ids>=0,axis=1)
        q=cell_ids[valid]; flip=(d0[cross][valid]>0)  # inside at +axis end
        # orientation: ensure normal points from inside to outside; test via axis parity
        if axis==1: flip=~flip
        tris=np.empty((len(q)*2,3),dtype=np.int64)
        tris[0::2]=np.stack([q[:,0],q[:,1],q[:,2]],axis=1)
        tris[1::2]=np.stack([q[:,0],q[:,2],q[:,3]],axis=1)
        # flip whole quads where needed (both tris)
        fidx=np.repeat(flip,2)
        tris[fidx]=tris[fidx][:, [0,2,1]]
        faces.append(tris)
    F=np.concatenate(faces)
    # fix winding globally per component by signed volume later in metrics; ensure outward via normal vs gradient
    return pos,F

# ---------- textures ----------
def hexcol(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def make_textures():
    tex={}
    # face
    im=Image.new("RGB",(512,512),hexcol("#f6cdb4")); dr=ImageDraw.Draw(im,"RGBA")
    for s in (-1,1):
        cx=256+s*105
        dr.ellipse([cx-95,300,cx+95,385],fill=(242,130,120,165))       # blush cheek
        dr.ellipse([cx-52,205,cx+52,300],fill=(255,252,248,255))       # eye white
        dr.ellipse([cx-34,212,cx+34,298],fill=hexcol("#6b3a22")+(255,))# iris brown
        dr.ellipse([cx-15,232,cx+15,282],fill=(35,18,12,255))
        dr.ellipse([cx-22,218,cx-4,240],fill=(255,255,255,235))
        dr.rectangle([cx-56,198,cx+56,232],fill=hexcol("#f6cdb4")+(255,))  # half-lid cover
        dr.arc([cx-56,196,cx+56,292],180,360,fill=(40,26,24,255),width=10) # lash line
        dr.arc([cx-58,168,cx+58,220],200,340,fill=(70,48,42,200),width=7)  # brow
    dr.ellipse([226,318,286,360],fill=(242,130,120,120))  # nose bridge blush
    dr.arc([232,368,280,398],15,165,fill=(165,80,75,255),width=6)  # small mouth
    tex["skin"]=im.filter(ImageFilter.GaussianBlur(1.2))
    # hair strands sheen
    im=Image.new("RGB",(512,512),hexcol("#17161c")); dr=ImageDraw.Draw(im)
    for x in range(0,512,7):
        c=hexcol("#2c3550") if (x//7)%5==0 else hexcol("#211f28")
        dr.line([(x,0),(x+18,512)],fill=c,width=3)
    tex["hair"]=im
    # cardigan front
    im=Image.new("RGB",(512,512),hexcol("#d8bd97")); dr=ImageDraw.Draw(im)
    dr.polygon([(176,0),(336,0),(256,190)],fill=hexcol("#f2d7c2"))  # V inner
    dr.polygon([(176,0),(256,190),(226,190),(150,0)],fill=hexcol("#c3a67d"))
    dr.polygon([(336,0),(256,190),(286,190),(362,0)],fill=hexcol("#c3a67d"))
    dr.rectangle([242,180,270,512],fill=hexcol("#c3a67d"))
    for by in (235,330,425): dr.ellipse([240,by-15,272,by+15],fill=hexcol("#3a2d24"))
    for px in (70,350):
        dr.rounded_rectangle([px,330,px+92,445],10,outline=hexcol("#a98d64"),width=6,fill=hexcol("#d0b28a"))
    for y in range(462,512,8): dr.line([(0,y),(512,y)],fill=hexcol("#b99a70"),width=3)  # rib hem
    for x in range(0,512,26): dr.line([(x,0),(x,512)],fill=(205,180,140),width=2)      # knit
    tex["cardigan"]=im
    # plaid true both directions
    im=Image.new("RGB",(512,512),hexcol("#77808e")); dr=ImageDraw.Draw(im,"RGBA")
    for p in range(0,512,128):
        dr.rectangle([p,0,p+52,512],fill=(232,233,230,150)); dr.rectangle([0,p,512,p+52],fill=(232,233,230,150))
        dr.rectangle([p+62,0,p+92,512],fill=(52,62,84,170)); dr.rectangle([0,p+62,512,p+92],fill=(52,62,84,170))
        dr.rectangle([p+104,0,p+110,512],fill=hexcol("#a63a3a")+(255,)); dr.rectangle([0,p+104,512,p+110],fill=hexcol("#a63a3a")+(255,))
    tex["skirt"]=im
    return tex
TEX=make_textures()

def uvs_for(shell,V):
    x,y,z=V[:,0],V[:,1],V[:,2]; uv=np.zeros((len(V),2))
    if shell=="skin":
        uv[:]=[0.03,0.03]
        m=(y>1.34)&(z>0.01)
        uv[m,0]=np.clip((x[m]+0.11)/0.22,0.01,0.99); uv[m,1]=np.clip((1.63-y[m])/0.26,0.01,0.99)
        shoe=y<0.12; uv[shoe]=[0.97,0.97]  # dark corner? paint below
    elif shell=="hair":
        uv[:,0]=x*2.6+0.5; uv[:,1]=y*1.4
    elif shell=="cardigan":
        uv[:]=[0.04,0.55]
        m=z>0.02
        uv[m,0]=np.clip((x[m]+0.26)/0.52,0.01,0.99); uv[m,1]=np.clip((1.37-y[m])/0.56,0.01,0.99)
        cuff=(np.abs(x)>0.24)&(y<0.92); uv[cuff]=[0.5,0.965]  # rib band
    elif shell=="skirt":
        uv[:,0]=np.arctan2(z,x)/(2*math.pi)*6; uv[:,1]=(0.92-y)*3.125
    return uv
# paint shoe corner into skin texture
_dr=ImageDraw.Draw(TEX["skin"]); _dr.rectangle([480,480,512,512],fill=(46,36,34))

# ---------- skin weights ----------
def seg_dist(P,a,b):
    a=np.array(a,float); b=np.array(b,float); ba=b-a
    t=np.clip(((P-a)@ba)/(ba@ba),0,1); return np.linalg.norm(P-(a+ba*t[:,None]),axis=1)
def allowed(shell,V):
    x,y,z=V[:,0],V[:,1],V[:,2]; allow=np.zeros((len(V),len(BONES)),bool)
    def add(mask,names):
        for n in names: allow[mask,BN[n]]=True
    if shell=="skin":
        add(y>1.30,["neck","head","chest"]); add((y<=1.30)&(y>1.05),["chest","neck","spine"])
        for s,side in [(-1,"l"),(1,"r")]:
            add((x*s>0.2)&(y<1.0),[f"elbow_{side}",f"wrist_{side}"])
            add((np.abs(x)<0.18)&(y<1.0),[f"hip_{side}",f"knee_{side}",f"ankle_{side}","pelvis"])
    elif shell=="hair":
        add(np.ones(len(V),bool),["head"])
        add(x<-0.04,["hair_l1","hair_l2","hair_l3"]); add(x>0.04,["hair_r1","hair_r2","hair_r3"])
        add(z<-0.04,["hair_b1","hair_b2","hair_b3"])
    elif shell=="cardigan":
        add(np.abs(x)<=0.17,["pelvis","spine","chest","neck"])
        for s,side in [(-1,"l"),(1,"r")]:
            add(x*s>0.14,[f"shoulder_{side}",f"elbow_{side}",f"wrist_{side}","chest"])
    elif shell=="skirt":
        add(np.ones(len(V),bool),["pelvis","skirt_l","skirt_r","skirt_b","hip_l","hip_r"])
    allow[~allow.any(1),BN["pelvis"]]=True
    return allow
def weights_for(shell,V,F):
    D=np.stack([seg_dist(V,BONES[i][2],TAILS[BONES[i][0]]) for i in range(len(BONES))],axis=1)
    allow=allowed(shell,V)
    logits=np.where(allow,-D/0.042,-1e9); logits-=logits.max(1,keepdims=True)
    W=np.exp(logits); W/=W.sum(1,keepdims=True)
    # graph smoothing over mesh edges
    E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1),axis=0)
    for _ in range(10):
        acc=np.zeros_like(W); deg=np.zeros(len(V))
        np.add.at(acc,E[:,0],W[E[:,1]]); np.add.at(acc,E[:,1],W[E[:,0]])
        np.add.at(deg,E[:,0],1); np.add.at(deg,E[:,1],1)
        W=0.55*W+0.45*(acc/np.maximum(deg,1)[:,None])
        W=np.where(allow,W,0); W/=np.maximum(W.sum(1,keepdims=True),1e-12)
    return W

# ---------- build shells ----------
shells=[]; 
for name,fn in SHELLS:
    d=fn().astype(np.float32)
    V,F=surface_nets(d)
    # smooth positions lightly (sculpt finish), keep volume
    E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=0),axis=0)
    for _ in range(2):
        acc=np.zeros_like(V); deg=np.zeros(len(V))
        np.add.at(acc,E[:,0],V[E[:,1]]); np.add.at(acc,E[:,1],V[E[:,0]])
        np.add.at(deg,E[:,0],1); np.add.at(deg,E[:,1],1)
        V=0.72*V+0.28*(acc/np.maximum(deg,1)[:,None])
    # outward winding: signed volume per shell (multi-component approx global)
    tri=V[F]; vol=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6
    if vol<0: F=F[:,::-1]
    W=weights_for(name,V,F)
    shells.append(dict(name=name,V=V,F=F,W=W,uv=uvs_for(name,V)))
    print(name,len(V),len(F),"vol",round(float(vol),4),"rigid",round(float((W.max(1)>=0.99).mean()),3))

# ---------- animation ----------
def ease(t): return t*t*(3-2*t)
def track(keys,t):
    if t<=keys[0][0]: return keys[0][1]
    for (t0,v0),(t1,v1) in zip(keys,keys[1:]):
        if t<=t1: return v0+(v1-v0)*ease((t-t0)/(t1-t0))
    return keys[-1][1]
def rot(axis,deg):
    a=math.radians(deg); c,s=math.cos(a),math.sin(a)
    return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]],float),
            'y':np.array([[c,0,s],[0,1,0],[-s,0,c]],float),
            'z':np.array([[c,-s,0],[s,c,0],[0,0,1]],float)}[axis]
def pose(action,t):
    P={}
    def setb(n,axis,deg,off=(0,0,0)):
        R, o = P.get(n,(np.eye(3),np.zeros(3)))
        P[n]=(rot(axis,deg)@R, o+np.array(off,float))
    if action=="hello":
        raise_=track([(0,0),(0.15,-8),(0.45,132),(0.85,132),(1,8)],t)
        wave=math.sin(max(0,t-0.45)*2*math.pi*3.2)*24*track([(0.42,0),(0.52,1),(0.84,1),(0.95,0)],t) if t>0.42 else 0
        setb("shoulder_r",'z',raise_); setb("elbow_r",'z',track([(0,0),(0.45,16),(1,0)],t)+wave)
        setb("wrist_r",'z',wave*0.8)
        setb("head",'z',track([(0,0),(0.3,4),(0.6,-3),(1,0)],t))
        setb("chest",'y',track([(0,0),(0.45,-6),(1,0)],t))
        lag=track([(0,0),(0.5,0),(0.75,6),(1,0)],t)
        for n,k in [("hair_r1",0.5),("hair_r2",0.8),("hair_r3",1.0),("hair_l3",0.6),("skirt_r",0.3)]:
            setb(n,'z',lag*k)
        setb("shoulder_l",'z',-track([(0,0),(0.5,10),(1,0)],t))
    elif action=="walk":
        ph=t*2*math.pi*2
        for s,side in [(1,'l'),(-1,'r')]:
            setb(f"hip_{side}",'x',36*math.sin(ph)*s)
            setb(f"knee_{side}",'x',-(20+26*max(0,math.sin(ph-0.7))) if s>0 else -(20+26*max(0,math.sin(ph+math.pi-0.7))))
            setb(f"ankle_{side}",'x',12*math.sin(ph+0.5)*s)
            setb(f"shoulder_{side}",'x',-26*math.sin(ph)*s)
            setb(f"elbow_{side}",'x',-14-8*math.sin(ph)*s)
        setb("pelvis",'y',6*math.sin(ph),(0,abs(math.sin(ph))*0.032,0))
        setb("chest",'y',-7*math.sin(ph)); setb("head",'x',3*math.sin(ph*2))
        for n,k in [("hair_b2",0.6),("hair_b3",1.0),("hair_l3",0.8),("hair_r3",0.8),("skirt_b",0.7)]:
            setb(n,'x',7*k*math.sin(ph-0.9))
    elif action=="bow":
        bend=track([(0,0),(0.18,-5),(0.5,68),(0.74,68),(1,0)],t)
        setb("spine",'x',bend*0.42); setb("chest",'x',bend*0.40); setb("neck",'x',bend*0.22); setb("head",'x',bend*0.18)
        setb("shoulder_l",'x',bend*0.22); setb("shoulder_r",'x',bend*0.22)
        lag=track([(0,0),(0.5,0),(0.68,16),(0.9,4),(1,0)],t)
        for n,k in [("hair_b2",0.6),("hair_b3",1.0),("hair_l2",0.5),("hair_l3",0.9),("hair_r2",0.5),("hair_r3",0.9)]:
            setb(n,'x',lag*k)
        setb("skirt_b",'x',-bend*0.15)
        setb("pelvis",'x',0,(0,-0.018*track([(0,0),(0.5,1),(1,0)],t),0))
    return P

# ---------- GLB export ----------
def quat(R):
    tr=np.trace(R)
    if tr>0: q=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1],1+tr])
    else:
        i=np.argmax(np.diag(R)); j,k=(i+1)%3,(i+2)%3
        q=np.zeros(4); q[i]=1+R[i,i]-R[j,j]-R[k,k]; q[j]=R[j,i]+R[i,j]; q[k]=R[k,i]+R[i,k]; q[3]=R[k,j]-R[j,k]
    return (q/(np.linalg.norm(q)+1e-12)).astype(np.float32)
def export_glb(path):
    bufs=[]; views=[]; acc=[]; blob=bytearray()
    def add_buf(b):
        while len(blob)%4: blob.append(0)
        views.append({"buffer":0,"byteOffset":len(blob),"byteLength":len(b)}); blob.extend(b); return len(views)-1
    def add_acc(b,ctype,count,typ,mn=None,mx=None):
        a={"bufferView":add_buf(b),"componentType":ctype,"count":int(count),"type":typ}
        if mn is not None: a["min"]=mn; a["max"]=mx
        acc.append(a); return len(acc)-1
    prims=[]; images=[]; textures=[]; materials=[]
    import io
    for sh in shells:
        V,F,W,uv=sh["V"],sh["F"],sh["W"],sh["uv"]
        top=np.argsort(-W,axis=1)[:,:4]; tw=np.take_along_axis(W,top,1); tw/=tw.sum(1,keepdims=True)
        buf=io.BytesIO(); TEX[sh["name"]].save(buf,"PNG")
        img_view=add_buf(buf.getvalue())
        images.append({"bufferView":img_view,"mimeType":"image/png","name":sh["name"]})
        textures.append({"source":len(images)-1,"sampler":0})
        materials.append({"name":sh["name"],"pbrMetallicRoughness":{"baseColorTexture":{"index":len(textures)-1},"metallicFactor":0,"roughnessFactor":0.9},"doubleSided":True})
        prims.append({"attributes":{
            "POSITION":add_acc(V.astype(np.float32).tobytes(),5126,len(V),"VEC3",V.min(0).tolist(),V.max(0).tolist()),
            "TEXCOORD_0":add_acc(uv.astype(np.float32).tobytes(),5126,len(V),"VEC2"),
            "JOINTS_0":add_acc(top.astype(np.uint8).tobytes(),5121,len(V),"VEC4"),
            "WEIGHTS_0":add_acc(tw.astype(np.float32).tobytes(),5126,len(V),"VEC4")},
            "indices":add_acc(F.astype(np.uint32).tobytes(),5125,F.size,"SCALAR"),
            "material":len(materials)-1})
    ibm=[]
    for n,p,h in BONES:
        m=np.eye(4); m[:3,3]=-np.array(h); ibm.append(m.T.astype(np.float32))
    ibm_acc=add_acc(np.array(ibm).tobytes(),5126,len(BONES),"MAT4")
    times=np.linspace(0,2,61).astype(np.float32)
    time_acc=add_acc(times.tobytes(),5126,61,"SCALAR",[0.0],[2.0])
    animations=[]
    for action in ["hello","walk","bow"]:
        samplers=[]; channels=[]
        for bi,(n,p,h) in enumerate(BONES):
            qs=[]; ts=[]; ph=np.array(BONES[p][2]) if p>=0 else np.zeros(3)
            for tt in np.linspace(0,1,61):
                R,off=pose(action,float(tt)).get(n,(np.eye(3),np.zeros(3)))
                qs.append(quat(R)); ts.append((np.array(h)-ph+off).astype(np.float32))
            for apath,data,typ in [("rotation",np.array(qs),"VEC4"),("translation",np.array(ts),"VEC3")]:
                samplers.append({"input":time_acc,"output":add_acc(data.tobytes(),5126,61,typ),"interpolation":"LINEAR"})
                channels.append({"sampler":len(samplers)-1,"target":{"node":1+bi,"path":apath}})
        animations.append({"name":action,"samplers":samplers,"channels":channels})
    nodes=[{"name":"settei_template","mesh":0,"skin":0}]
    for i,(n,p,h) in enumerate(BONES):
        ph=np.array(BONES[p][2]) if p>=0 else np.zeros(3)
        nodes.append({"name":n,"translation":(np.array(h)-ph).tolist(),"children":[]})
    for i,(n,p,h) in enumerate(BONES):
        if p>=0: nodes[1+p]["children"].append(1+i)
    gltf={"asset":{"version":"2.0","generator":"settei_3d build.py (SDF surface nets)"},
      "scene":0,"scenes":[{"nodes":[0,1]}],"nodes":nodes,
      "meshes":[{"name":"settei_template","primitives":prims}],
      "skins":[{"joints":list(range(1,1+len(BONES))),"inverseBindMatrices":ibm_acc,"skeleton":1}],
      "materials":materials,"textures":textures,"images":images,
      "samplers":[{"wrapS":10497,"wrapT":10497,"magFilter":9729,"minFilter":9729}],
      "animations":animations,"accessors":acc,"bufferViews":views,
      "buffers":[{"byteLength":len(blob)}]}
    js=json.dumps(gltf).encode(); js+=b" "*((4-len(js)%4)%4)
    while len(blob)%4: blob.append(0)
    total=12+8+len(js)+8+len(blob)
    with open(path,"wb") as f:
        f.write(struct.pack("<III",0x46546C67,2,total)); f.write(struct.pack("<II",len(js),0x4E4F534A)); f.write(js)
        f.write(struct.pack("<II",len(blob),0x004E4942)); f.write(blob)
export_glb(OUT/"settei_template.glb")
meta={"shells":[{"name":s["name"],"verts":int(len(s["V"])),"tris":int(len(s["F"]))} for s in shells],
      "bones":[b[0] for b in BONES],
      "glb_sha256":hashlib.sha256((OUT/"settei_template.glb").read_bytes()).hexdigest(),
      "invented":["legs","shoes","skirt length below crop","side/back depth"]}
(OUT/"build_meta.json").write_text(json.dumps(meta,indent=2))
print(json.dumps(meta,indent=2))

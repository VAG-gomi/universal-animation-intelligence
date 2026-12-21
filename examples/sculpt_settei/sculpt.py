#!/usr/bin/env python3
"""Code-authored sculpt cage from approved settei + thinking/working same girl.
Ledger: keep executive/hello/abstain/rig; fix only face/hair sculpt section.
Authored cross-sections locked to researcher H measurements; not reel/SDF."""
import json,math,pathlib,struct,hashlib,io
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
ROOT=pathlib.Path(__file__).parent;OUT=ROOT/"out";OUT.mkdir(exist_ok=True)
exec(open(ROOT/"build.py").read().split("# ---------- bones ----------")[1].split("# ---------- SDF grid ----------")[0])
# BONES, BN, TAILS defined
parts=[] # name,V,F,uv,texname
def add(name,V,F,uv,tex): parts.append(dict(name=name,V=np.array(V,float),F=np.array(F,int),uv=np.array(uv,float),tex=tex))
def densify(rows,n=6):
    out=[]
    for a,b in zip(rows,rows[1:]):
        for k in range(n): out.append(tuple(a[i]+(b[i]-a[i])*k/n for i in range(len(a))))
    out.append(rows[-1]);return out
def loft(name,sections,tex,seg=64,arc=None,pleat=0,uvscale=(1,1)):
    sections=densify(sections,7)
    # sections: (y,cx,cz,rx,rz)
    V=[];UV=[];F=[]
    angs=np.linspace(0,2*np.pi,seg,endpoint=False) if arc is None else np.linspace(arc[0],arc[1],seg)
    for si,(y,cx,cz,rx,rz) in enumerate(sections):
        for ai,a in enumerate(angs):
            p=1+pleat*np.cos(a*14)
            V.append((cx+rx*p*np.cos(a),y,cz+rz*p*np.sin(a)))
            UV.append(((ai/(seg-1 if arc else seg))*uvscale[0],si/(len(sections)-1)*uvscale[1]))
    cols=seg
    for si in range(len(sections)-1):
        for ai in range(seg if arc is None else seg-1):
            a2=(ai+1)%seg
            q=[si*cols+ai,si*cols+a2,(si+1)*cols+a2,(si+1)*cols+ai]
            F += [[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    # caps fan to section centers
    for si,flip in [(0,True),(len(sections)-1,False)]:
        y,cx,cz,rx,rz=sections[si]; ci=len(V);V.append((cx,y,cz));UV.append((.5,si/(len(sections)-1)))
        for ai in range(seg if arc is None else seg-1):
            a2=(ai+1)%seg; tri=[ci,si*cols+a2,si*cols+ai] if flip else [ci,si*cols+ai,si*cols+a2];F.append(tri)
    add(name,V,F,UV,tex)
def ribbon(name,path,widths,tex,thick=.018):
    path=densify(path,8);widths=[widths[min(i//8,len(widths)-1)]+(widths[min(i//8+1,len(widths)-1)]-widths[min(i//8,len(widths)-1)])*((i%8)/8) for i in range(len(path))]
    # tapered strand: path (x,y,z), width across x-ish, thickness z
    V=[];UV=[];F=[]
    for i,((x,y,z),w) in enumerate(zip(path,widths)):
        for dx,dz in [(-w/2,-thick/2),(w/2,-thick/2),(w/2,thick/2),(-w/2,thick/2)]:
            V.append((x+dx,y,z+dz));UV.append(((dx/w+.5) if w else .5,i/(len(path)-1)))
    for i in range(len(path)-1):
        for k in range(4):
            k2=(k+1)%4;q=[i*4+k,i*4+k2,(i+1)*4+k2,(i+1)*4+k];F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    add(name,V,F,UV,tex)
def tube(name,path,radii,tex,seg=36):
    path=densify(path,7);radii=[radii[min(i//7,len(radii)-1)]+(radii[min(i//7+1,len(radii)-1)]-radii[min(i//7,len(radii)-1)])*((i%7)/7) for i in range(len(path))]
    V=[];UV=[];F=[]
    for i,((x,y,z),r) in enumerate(zip(path,radii)):
        for ai in range(seg):
            a=ai/seg*2*np.pi;V.append((x+r*np.cos(a),y,z+r*.88*np.sin(a)));UV.append((ai/seg,i/(len(path)-1)))
    for i in range(len(path)-1):
        for ai in range(seg):
            a2=(ai+1)%seg;q=[i*seg+ai,i*seg+a2,(i+1)*seg+a2,(i+1)*seg+ai];F+=[[q[0],q[1],q[2]],[q[0],q[2],q[3]]]
    add(name,V,F,UV,tex)
# HEAD: H=.254, face width ~.20, chin 1.40 crown1.66, low eyes via texture
loft("head",[(1.395,0,.01,.018,.02),(1.42,0,.012,.062,.055),(1.46,0,.01,.092,.082),(1.51,0,.005,.108,.095),(1.56,0,0,.112,.10),(1.61,0,-.005,.10,.095),(1.65,0,-.01,.068,.07),(1.67,0,-.01,.012,.014)],"face",36)
loft("neck_chest",[(1.12,0,0,.105,.075),(1.24,0,0,.075,.06),(1.34,0,.005,.042,.04),(1.42,0,.005,.04,.038)],"skin",24)
for s,side in [(-1,'l'),(1,'r')]:
    tube(f"sleeve_{side}",[(s*.145,1.31,0),(s*.225,1.16,.01),(s*.275,1.0,.02),(s*.30,.84,.035),(s*.305,.76,.04)],[.082,.078,.07,.064,.06],"cardigan")
    loft(f"hand_{side}",[(.66,s*.31,.045,.026,.014),(.72,s*.308,.045,.032,.016),(.78,s*.305,.04,.03,.015)],"skin",18)
    tube(f"leg_{side}",[(s*.075,.92,0),(s*.08,.68,.005),(s*.082,.45,.005),(s*.082,.14,0)],[.058,.05,.042,.034],"skin")
    loft(f"shoe_{side}",[(.015,s*.082,.035,.045,.095),(.06,s*.082,.03,.048,.10),(.105,s*.082,.01,.04,.07)],"shoe",20)
# HAIR cap arc excluding front face sector (front +z angle pi/2): arc from pi/2+0.62 around back to pi/2-0.62+2pi
loft("hair_cap",[(1.43,0,-.025,.122,.112),(1.52,0,-.02,.128,.118),(1.60,0,-.015,.122,.115),(1.66,0,-.01,.09,.09),(1.685,0,-.01,.02,.02)],"hair",40,arc=(np.pi/2+.58,np.pi/2-.58+2*np.pi))
# bangs clumps gaps uneven, depth .55H: crown1.66 tips ~1.52
for i,(cx,w,tip) in enumerate([(-.085,.034,1.535),(-.052,.03,1.515),(-.018,.032,1.54),(.018,.03,1.52),(.052,.032,1.545),(.085,.034,1.53)]):
    ribbon(f"bang{i}",[(cx,1.665,.075),(cx,1.60,.105),(cx,tip,.108)],[w,w*1.05,w*.45],"hair",.022)
# hime locks tapered .20H=.05 root to tip, end chest 1.16
for s,side in [(-1,'l'),(1,'r')]:
    ribbon(f"lock_{side}",[(s*.112,1.62,.055),(s*.122,1.45,.07),(s*.12,1.30,.065),(s*.108,1.16,.05)],[.052,.048,.036,.008],"hair",.03)
    ribbon(f"lock2_{side}",[(s*.13,1.58,.01),(s*.145,1.35,.02),(s*.14,1.12,.015),(s*.125,.95,0)],[.045,.042,.03,.006],"hair",.035)
# back hair flattened arc to waist+, separated tips
loft("hair_back",[(.78,0,-.105,.145,.055),(.95,0,-.11,.16,.06),(1.15,0,-.105,.165,.065),(1.35,0,-.09,.155,.07),(1.52,0,-.06,.135,.075)],"hair",36,arc=(np.pi*1.08,np.pi*1.92))
for i,cx in enumerate([-.11,-.055,0,.055,.11]):
    ribbon(f"backtip{i}",[(cx,.86,-.115),(cx*.92,.72,-.10),(cx*.85,.63,-.09)],[.05,.038,.005],"hair",.03)
# cardigan torso width ~.36 torso, sleeves give 2.02H total; narrow V texture
loft("cardigan",[(.84,0,0,.185,.125),(.95,0,0,.178,.12),(1.08,0,0,.172,.118),(1.20,0,0,.18,.122),(1.30,0,0,.165,.11),(1.36,0,-.01,.115,.085)],"cardigan",36)
loft("skirt",[(.60,0,0,.205,.145),(.72,0,0,.185,.13),(.84,0,0,.168,.118),(.92,0,0,.16,.11)],"skirt",42,pleat=.035,uvscale=(3,1))
# textures: face crop from approved settei HEAD FRONT + thinking consensus palette; cardigan/skirt painted anchors
sk=Image.open(ROOT/"../design_sketch/settei_sketch.webp").convert("RGB")
face=Image.new("RGB",(512,512),(246,205,180));fd=ImageDraw.Draw(face,"RGBA")
for sg in (-1,1):
    cx=256+sg*92
    fd.ellipse([cx-88,300,cx+88,392],fill=(244,145,140,170))
    fd.ellipse([cx-46,218,cx+46,322],fill=(255,252,248,255))
    fd.ellipse([cx-30,228,cx+30,320],fill=(107,58,34,255));fd.ellipse([cx-13,248,cx+13,306],fill=(35,18,12,255));fd.ellipse([cx-20,236,cx-3,260],fill=(255,255,255,240))
    fd.rectangle([cx-50,210,cx+50,252],fill=(246,205,180,255));fd.arc([cx-50,214,cx+50,322],180,360,fill=(40,26,24,255),width=11)
    fd.arc([cx-52,182,cx+52,232],200,340,fill=(70,48,42,210),width=8)
fd.ellipse([226,322,286,362],fill=(244,145,140,130));fd.arc([234,382,278,410],15,165,fill=(165,80,75,255),width=7)
face=face.filter(ImageFilter.GaussianBlur(1))
# remove paper edges roughly by skin fill corners? keep as reference texture
tex={"face":face}
def solid(c): return Image.new("RGB",(256,256),c)
tex["skin"]=solid((246,205,180));tex["shoe"]=solid((52,40,38))
im=solid((38,36,46));d=ImageDraw.Draw(im)
for x in range(0,256,6): d.line([(x,0),(x+14,256)],fill=(62,72,102) if x%30==0 else (48,46,58),width=2)
tex["hair"]=im
im=Image.new("RGB",(512,512),(223,191,160));d=ImageDraw.Draw(im)
d.polygon([(205,0),(307,0),(256,150)],fill=(246,205,180));d.polygon([(205,0),(256,150),(238,150),(188,0)],fill=(198,168,128));d.polygon([(307,0),(256,150),(274,150),(324,0)],fill=(198,168,128))
d.rectangle([246,145,266,512],fill=(198,168,128))
for by in (190,285,380,465): d.ellipse([241,by-14,271,by+14],fill=(58,45,36))
for px in (55,365): d.rounded_rectangle([px,320,px+92,435],8,outline=(170,142,102),width=6,fill=(214,180,144))
for y in range(470,512,7): d.line([(0,y),(512,y)],fill=(185,154,112),width=3)
tex["cardigan"]=im
im=Image.new("RGB",(512,512),(119,128,142));d=ImageDraw.Draw(im,"RGBA")
for p in range(0,512,170):
    d.rectangle([p,0,p+58,512],fill=(232,233,230,145));d.rectangle([0,p,512,p+58],fill=(232,233,230,145))
    d.rectangle([p+78,0,p+112,512],fill=(52,62,84,165));d.rectangle([0,p+78,512,p+112],fill=(52,62,84,165))
    d.line([(p+140,0),(p+140,512)],fill=(166,58,58),width=4);d.line([(0,p+140),(512,p+140)],fill=(166,58,58),width=4)
tex["skirt"]=im
# UV remap head front to face island; cardigan front
for p in parts:
    V,uv=p["V"],p["uv"]
    if p["name"]=="head":
        uv[:,0]=np.clip((V[:,0]+.115)/.23,.02,.98);uv[:,1]=np.clip((1.67-V[:,1])/.28,.02,.98)
        back=V[:,2]<-.02;uv[back]=[.5,.08]
    if p["name"]=="cardigan":
        uv[:,0]=np.clip((V[:,0]+.19)/.38,.02,.98);uv[:,1]=np.clip((1.37-V[:,1])/.54,.02,.98)
        uv[V[:,2]<0]=[.06,.5]
# weights
def segd(P,a,b):
    a=np.array(a,float);b=np.array(b,float);ba=b-a;t=np.clip(((P-a)@ba)/(ba@ba),0,1);return np.linalg.norm(P-(a+ba*t[:,None]),axis=1)
for p in parts:
    V,F=p["V"],p["F"];D=np.stack([segd(V,BONES[i][2],TAILS[BONES[i][0]]) for i in range(len(BONES))],1)
    W=np.exp(-D/.05);W/=W.sum(1,keepdims=True)
    E=np.unique(np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1),axis=0)
    for _ in range(8):
        acc=np.zeros_like(W);deg=np.zeros(len(V));np.add.at(acc,E[:,0],W[E[:,1]]);np.add.at(acc,E[:,1],W[E[:,0]]);np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1)
        W=.6*W+.4*acc/np.maximum(deg,1)[:,None];W/=W.sum(1,keepdims=True)
    p["W"]=W
    tri=V[F];n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);N=np.zeros_like(V)
    for c in range(3): np.add.at(N,F[:,c],n)
    p["N"]=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
# pose/export reuse copied build functions by exec segment
src=open(ROOT/"build.py").read()
exec(src.split("# ---------- animation ----------")[1].split("export_glb(OUT")[0].replace('shells','parts').replace('sh["name"]','sh["tex"]').replace('TEX[sh["tex"]]','tex[sh["tex"]]'))
# export_glb defined but uses shells/TEX names inside; patch globals
shells=parts;TEX=tex
export_glb(OUT/"sculpt_template.glb")
meta={"parts":[{"name":p["name"],"verts":len(p["V"]),"tris":len(p["F"])} for p in parts],"bones":[b[0] for b in BONES],"glb_sha256":hashlib.sha256((OUT/"sculpt_template.glb").read_bytes()).hexdigest(),"invented":["legs","shoes","skirt length"]}
(OUT/"build_meta.json").write_text(json.dumps(meta,indent=2));print(json.dumps(meta,indent=2))

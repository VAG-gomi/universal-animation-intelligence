#!/usr/bin/env python3
"""Independent GLB verifier + perspective software renderer.
Parses BoneDry-exported GLB (node TRS animation), recomputes world
vertices, renders with painter's-algorithm depth sort + perspective.
No builder code paths reused."""
import json, struct, math, subprocess, pathlib
import numpy as np
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "out"

def load_glb(path):
    data = pathlib.Path(path).read_bytes()
    assert data[:4] == b"glTF"
    ln = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20:20+ln])
    off = 20 + ln
    bln = struct.unpack("<I", data[off:off+4])[0]
    binbuf = data[off+8:off+8+bln]
    return gltf, binbuf

DT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}
NC = {"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def accessor(g, b, i):
    a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
    dt = DT[a["componentType"]]; n = NC[a["type"]]
    start = bv.get("byteOffset",0) + a.get("byteOffset",0)
    stride = bv.get("byteStride", np.dtype(dt).itemsize*n)
    raw = np.frombuffer(b, dtype=np.uint8, count=a["count"]*stride, offset=start)
    arr = raw.reshape(a["count"], stride)[:, :np.dtype(dt).itemsize*n]
    return arr.copy().view(dt).reshape(a["count"], n)

def quat_mat(q):
    x,y,z,w = q; n = math.sqrt(x*x+y*y+z*z+w*w) or 1; x,y,z,w = x/n,y/n,z/n,w/n
    return np.array([
        [1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),0],
        [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),0],
        [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y),0],[0,0,0,1]],float)

def trs(t,r,s):
    m = quat_mat(r); m[:3,:3] *= np.array(s)[None,:]; m[:3,3] = t; return m

def slerp(a,b,u):
    a=np.array(a,float); b=np.array(b,float); d=np.dot(a,b)
    if d<0: b=-b; d=-d
    if d>0.9995:
        q=a+u*(b-a); return q/np.linalg.norm(q)
    th=math.acos(min(1,d)); return (math.sin((1-u)*th)*a+math.sin(u*th)*b)/math.sin(th)

class Scene:
    def __init__(self,path):
        self.g,self.b = load_glb(path)
        self.nodes=self.g["nodes"]; self.names=[n.get("name",str(i)) for i,n in enumerate(self.nodes)]
        self.parent={}
        for i,n in enumerate(self.nodes):
            for c in n.get("children",[]): self.parent[c]=i
        self.anim = self.g.get("animations",[None])[0]
        self.channels=[]
        if self.anim:
            for ch in self.anim["channels"]:
                s=self.anim["samplers"][ch["sampler"]]
                self.channels.append((ch["target"]["node"],ch["target"]["path"],
                    accessor(self.g,self.b,s["input"]).ravel(),
                    accessor(self.g,self.b,s["output"])))
    def local(self,i,time):
        n=self.nodes[i]
        t=np.array(n.get("translation",[0,0,0]),float)
        r=np.array(n.get("rotation",[0,0,0,1]),float)
        s=np.array(n.get("scale",[1,1,1]),float)
        if "matrix" in n:
            return np.array(n["matrix"],float).reshape(4,4).T
        for node,path,times,vals in self.channels:
            if node!=i: continue
            if time<=times[0]: v=vals[0]
            elif time>=times[-1]: v=vals[-1]
            else:
                k=int(np.searchsorted(times,time)-1)
                u=(time-times[k])/(times[k+1]-times[k])
                v=slerp(vals[k],vals[k+1],u) if path=="rotation" else vals[k]*(1-u)+vals[k+1]*u
            if path=="translation": t=np.array(v,float)
            elif path=="rotation": r=np.array(v,float)
            elif path=="scale": s=np.array(v,float)
        return trs(t,r,s)
    def world(self,time=0.0):
        mats={}
        def rec(i):
            if i in mats: return mats[i]
            m=self.local(i,time)
            if i in self.parent: m=rec(self.parent[i])@m
            mats[i]=m; return m
        for i in range(len(self.nodes)): rec(i)
        return mats
    def triangles(self,time=0.0):
        mats=self.world(time); tris=[]; cols=[]; parts=[]
        for i,n in enumerate(self.nodes):
            if "mesh" not in n: continue
            for prim in self.g["meshes"][n["mesh"]]["primitives"]:
                pos=accessor(self.g,self.b,prim["attributes"]["POSITION"]).astype(float)
                idx=accessor(self.g,self.b,prim["indices"]).ravel().astype(int)
                hom=np.c_[pos,np.ones(len(pos))]
                wp=(mats[i]@hom.T).T[:,:3]
                mat=self.g.get("materials",[{}])[prim.get("material",0)] if self.g.get("materials") else {}
                col=mat.get("pbrMetallicRoughness",{}).get("baseColorFactor",[0.7,0.7,0.7,1])[:3]
                tri=wp[idx.reshape(-1,3)]
                tris.append(tri); cols += [col]*len(tri); parts += [self.names[i]]*len(tri)
        return np.concatenate(tris), np.array(cols), parts
    def part_centroid(self,name,time):
        tris,_,parts=self.triangles(time)
        sel=np.array([p==name for p in parts])
        return tris[sel].reshape(-1,3).mean(axis=0)

def render(scene,time=0.0,size=480,yaw_deg=25.0,dist=3.4):
    tris,cols,parts=scene.triangles(time)
    yaw=math.radians(yaw_deg)
    # glTF Y-up; camera orbit around Y, looking at (0,0.82,0)
    eye=np.array([dist*math.sin(yaw),1.05,dist*math.cos(yaw)])
    target=np.array([0,0.82,0.]); fwd=target-eye; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,[0,1,0]); right/=np.linalg.norm(right)
    up=np.cross(right,fwd)
    rel=tris-eye
    cx=rel@right; cy=rel@up; cz=rel@fwd
    focal=size*1.15
    u=size/2+focal*cx/cz; v=size/2-focal*cy/cz
    depth=cz.mean(axis=1)
    order=np.argsort(-depth)
    img=Image.new("RGB",(size,size),(238,242,246)); dr=ImageDraw.Draw(img)
    light=np.array([-0.4,0.8,0.45]); light/=np.linalg.norm(light)
    nrm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    ln=np.linalg.norm(nrm,axis=1); ln[ln==0]=1; nrm=nrm/ln[:,None]
    shade=0.55+0.45*np.abs(nrm@light)
    for k in order:
        if np.any(cz[k]<=0.1): continue
        c=tuple(int(min(255,max(0,255*cols[k][j]*shade[k]))) for j in range(3))
        dr.polygon([(u[k,0],v[k,0]),(u[k,1],v[k,1]),(u[k,2],v[k,2])],fill=c)
    return img

def mask_width_iou(scene):
    masks={}
    for yaw in (0,90,180):
        im=np.array(render(scene,0,360,yaw_deg=yaw))
        masks[yaw]=np.any(np.abs(im.astype(int)-np.array([238,242,246]))>8,axis=2)
    def width(m):
        ys,xs=np.where(m); return int(xs.max()-xs.min()+1) if len(xs) else 0
    def iou(a,b):
        # align centroids
        def shift(m):
            ys,xs=np.where(m); cy,cx=int(ys.mean()),int(xs.mean())
            out=np.zeros_like(m); dy,dx=180-cy,180-cx
            y0,y1=max(0,dy),min(360,360+dy); x0,x1=max(0,dx),min(360,360+dx)
            out[y0:y1,x0:x1]=m[y0-dy:y1-dy,x0-dx:x1-dx]; return out
        a,b=shift(a),shift(b); return float((a&b).sum()/max(1,(a|b).sum()))
    return {"width_front":width(masks[0]),"width_side":width(masks[90]),
            "side_front_ratio":width(masks[90])/max(1,width(masks[0])),
            "iou_front_side":iou(masks[0],masks[90]),"iou_front_back":iou(masks[0],masks[180])}

def main():
    results={}
    avatar=Scene(OUT/"avatar.glb")
    tris,_,parts=avatar.triangles(0)
    verts=tris.reshape(-1,3)
    results["avatar"]={"nodes":avatar.names,"triangles":int(len(tris)),
        "bbox_min":verts.min(axis=0).round(4).tolist(),"bbox_max":verts.max(axis=0).round(4).tolist(),
        "bbox_size":(verts.max(axis=0)-verts.min(axis=0)).round(4).tolist(),
        "parts":sorted(set(parts)),"yaw":mask_width_iou(avatar)}
    # signed volume per part (divergence theorem)
    vols={}
    for p in sorted(set(parts)):
        sel=np.array([x==p for x in parts]); t=tris[sel]
        vols[p]=float(abs(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6))
    results["avatar"]["part_volumes_m3"]={k:round(v,6) for k,v in vols.items()}
    results["avatar"]["total_volume_m3"]=round(sum(vols.values()),6)
    clips={"hello":"hand_r","walk":"shoe_l","bow":"head"}
    frames_dir=OUT/"frames"; frames_dir.mkdir(exist_ok=True)
    for word,part in clips.items():
        sc=Scene(OUT/f"{word}.glb")
        times=np.linspace(0,2.0,61)
        cents=np.array([sc.part_centroid(part,float(t)) for t in times])
        steps=np.linalg.norm(np.diff(cents,axis=0),axis=1)
        results[word]={"serving_part":part,"nodes":len(sc.nodes),
            "animations":len(sc.g.get("animations",[])),
            "channels":len(sc.channels),
            "centroid_start":cents[0].round(4).tolist(),
            "centroid_mid":cents[30].round(4).tolist(),
            "max_excursion_m":round(float(np.linalg.norm(cents-cents[0],axis=1).max()),4),
            "path_length_m":round(float(steps.sum()),4),
            "freeze_fraction":round(float((steps<1e-4).mean()),3)}
        for fi,t in enumerate(np.linspace(0,2.0,60,endpoint=False)):
            render(sc,float(t),480,yaw_deg=25).save(frames_dir/f"{word}_{fi:03d}.png")
    # grid video hello|walk|bow with labels
    for fi in range(60):
        grid=Image.new("RGB",(1440,520),(238,242,246)); dr=ImageDraw.Draw(grid)
        for j,word in enumerate(clips):
            grid.paste(Image.open(frames_dir/f"{word}_{fi:03d}.png"),(j*480,40))
            dr.text((j*480+16,12),word.upper(),fill=(20,20,20))
        grid.save(frames_dir/f"grid_{fi:03d}.png")
    subprocess.run(["ffmpeg","-y","-framerate","30","-i",str(frames_dir/"grid_%03d.png"),
        "-c:v","libx264","-pix_fmt","yuv420p",str(OUT/"traditional_3d_hello_walk_bow.mp4")],
        check=True,capture_output=True)
    # turntable stills
    tt=Image.new("RGB",(1440,480),(238,242,246))
    for j,yaw in enumerate((0,90,180)):
        tt.paste(render(avatar,0,480,yaw_deg=yaw),(j*480,0))
    tt.save(OUT/"turntable_front_side_back.png")
    (OUT/"verify_results.json").write_text(json.dumps(results,indent=1))
    print(json.dumps(results,indent=1))

if __name__=="__main__":
    main()

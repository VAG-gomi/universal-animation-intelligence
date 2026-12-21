#!/usr/bin/env python3
"""Independent GLB playback: parses shipped GLB only (no builder code),
FK + LBS skinning, perspective z-buffer rasterizer (C compiled at runtime).
Renders turntable, model sheet, clip strips, video, weight viz."""
import ctypes, io, json, math, pathlib, struct, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
ROOT=pathlib.Path(__file__).parent; OUT=ROOT/"out"
GLB=OUT/"sculpt_template.glb"

def load_glb(path):
    data=path.read_bytes(); magic,ver,total=struct.unpack_from("<III",data,0)
    assert magic==0x46546C67
    jlen,jtype=struct.unpack_from("<II",data,12)
    gltf=json.loads(data[20:20+jlen])
    off=20+jlen; blen,btype=struct.unpack_from("<II",data,off)
    blob=data[off+8:off+8+blen]
    return gltf,blob
DT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
NC={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
def accessor(gltf,blob,i):
    a=gltf["accessors"][i]; v=gltf["bufferViews"][a["bufferView"]]
    arr=np.frombuffer(blob,dtype=DT[a["componentType"]],count=a["count"]*NC[a["type"]],
                      offset=v.get("byteOffset",0)+a.get("byteOffset",0))
    return arr.reshape(a["count"],NC[a["type"]]).copy()
def quat_R(q):
    x,y,z,w=q; n=np.linalg.norm(q); x,y,z,w=x/n,y/n,z/n,w/n
    return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
                     [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
                     [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
class Model:
    def __init__(self,path=GLB):
        self.g,self.blob=load_glb(path)
        self.prims=[]; self.textures=[]
        for img in self.g["images"]:
            v=self.g["bufferViews"][img["bufferView"]]
            raw=self.blob[v.get("byteOffset",0):v.get("byteOffset",0)+v["byteLength"]]
            self.textures.append(np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"),float)/255)
        for prim in self.g["meshes"][0]["primitives"]:
            at=prim["attributes"]
            self.prims.append(dict(
                V=accessor(self.g,self.blob,at["POSITION"]).astype(float),
                uv=accessor(self.g,self.blob,at["TEXCOORD_0"]).astype(float),
                J=accessor(self.g,self.blob,at["JOINTS_0"]).astype(int),
                W=accessor(self.g,self.blob,at["WEIGHTS_0"]).astype(float),
                F=accessor(self.g,self.blob,prim["indices"]).reshape(-1,3).astype(int),
                mat=prim["material"]))
        self.joints=self.g["skins"][0]["joints"]
        ibm=accessor(self.g,self.blob,self.g["skins"][0]["inverseBindMatrices"])
        self.ibm=[m.reshape(4,4).T for m in ibm]  # column-major -> row
        self.names={self.g["nodes"][j]["name"]:k for k,j in enumerate(self.joints)}
        self.anims={a["name"]:a for a in self.g.get("animations",[])}
    def node_local(self,node,t,anim):
        tr=np.array(self.g["nodes"][node].get("translation",[0,0,0]),float)
        R=np.eye(3)
        if anim:
            for ch in anim["channels"]:
                if ch["target"]["node"]!=node: continue
                s=anim["samplers"][ch["sampler"]]
                times=accessor(self.g,self.blob,s["input"]).ravel()
                vals=accessor(self.g,self.blob,s["output"]).astype(float)
                k=np.searchsorted(times,t)-1; k=min(max(k,0),len(times)-2)
                f=0 if times[k+1]==times[k] else (t-times[k])/(times[k+1]-times[k])
                f=min(max(f,0),1)
                if ch["target"]["path"]=="translation":
                    tr=vals[k]*(1-f)+vals[k+1]*f
                elif ch["target"]["path"]=="rotation":
                    q=vals[k]*(1-f)+vals[k+1]*f; R=quat_R(q)
        M=np.eye(4); M[:3,:3]=R; M[:3,3]=tr; return M
    def joint_worlds(self,clip=None,t=0.0):
        anim=self.anims.get(clip) if clip else None
        world={}
        def rec(node,parent_M):
            M=parent_M@self.node_local(node,t,anim); world[node]=M
            for c in self.g["nodes"][node].get("children",[]): rec(c,M)
        for n in self.g["scenes"][0]["nodes"]: rec(n,np.eye(4))
        return [world[j]@self.ibm[k] for k,j in enumerate(self.joints)], world
    def deform(self,clip=None,t=0.0):
        skins,world=self.joint_worlds(clip,t)
        out=[]
        for p in self.prims:
            Vh=np.concatenate([p["V"],np.ones((len(p["V"]),1))],axis=1)
            acc=np.zeros((len(p["V"]),3))
            for c in range(4):
                M=np.array([skins[j] for j in p["J"][:,c]])
                acc+=p["W"][:,c:c+1]*np.einsum('nij,nj->ni',M,Vh)[:,:3]
            out.append(acc)
        joints_pos=np.array([world[j][:3,3] for j in self.joints])
        return out,joints_pos

# ---- z-buffer rasterizer in C ----
C_SRC=r"""
#include <stdlib.h>
#include <string.h>
#include <math.h>
void raster(float* xy, float* depth, float* rgb, int* tris, int ntri, int W, int H,
            unsigned char* img, float* zbuf){
  for(int i=0;i<W*H;i++){ zbuf[i]=-1e9f; }
  for(int t=0;t<ntri;t++){
    int i0=tris[t*3],i1=tris[t*3+1],i2=tris[t*3+2];
    float x0=xy[i0*2],y0=xy[i0*2+1],x1=xy[i1*2],y1=xy[i1*2+1],x2=xy[i2*2],y2=xy[i2*2+1];
    float d0=depth[i0],d1=depth[i1],d2=depth[i2];
    int minx=(int)floorf(fminf(x0,fminf(x1,x2))), maxx=(int)ceilf(fmaxf(x0,fmaxf(x1,x2)));
    int miny=(int)floorf(fminf(y0,fminf(y1,y2))), maxy=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));
    if(maxx<0||maxy<0||minx>=W||miny>=H) continue;
    if(minx<0)minx=0; if(miny<0)miny=0; if(maxx>=W)maxx=W-1; if(maxy>=H)maxy=H-1;
    float den=(y1-y2)*(x0-x2)+(x2-x1)*(y0-y2);
    if(fabsf(den)<1e-9f) continue;
    for(int y=miny;y<=maxy;y++) for(int x=minx;x<=maxx;x++){
      float px=x+0.5f, py=y+0.5f;
      float a=((y1-y2)*(px-x2)+(x2-x1)*(py-y2))/den;
      float b=((y2-y0)*(px-x2)+(x0-x2)*(py-y2))/den;
      float c=1-a-b;
      if(a<-0.001f||b<-0.001f||c<-0.001f) continue;
      float d=a*d0+b*d1+c*d2; int idx=y*W+x;
      if(d>zbuf[idx]){ zbuf[idx]=d;
        for(int k=0;k<3;k++){
          float col=a*rgb[i0*3+k]+b*rgb[i1*3+k]+c*rgb[i2*3+k];
          img[idx*3+k]=(unsigned char)(col<0?0:col>255?255:col);
        }
      }
    }
  }
}
"""
_lib=None
def raster_lib():
    global _lib
    if _lib is None:
        src=OUT/"raster.c"; so=OUT/"raster.so"; src.write_text(C_SRC)
        subprocess.run(["gcc","-O3","-shared","-fPIC",str(src),"-o",str(so),"-lm"],check=True)
        _lib=ctypes.CDLL(str(so))
        _lib.raster.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]*3+[ctypes.c_void_p]*2
    return _lib

def render(model,clip=None,t=0.0,yaw=0,W=420,H=560,bg=(238,240,244),weight_bone=None,silhouette=False):
    Vs,joints=model.deform(clip,t)
    # camera: perspective fov32 at z=3.4 look at y .84; yaw orbit
    a=math.radians(yaw); Ry=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]])
    all_xy=[]; all_d=[]; all_rgb=[]; all_F=[]; offset=0
    f=(H/2)/math.tan(math.radians(16))
    for pi,p in enumerate(model.prims):
        V=(Vs[pi]-np.array([0,0.84,0]))@Ry.T
        zc=3.4-V[:,2]
        xy=np.stack([W/2+f*V[:,0]/zc, H/2-f*V[:,1]/zc],axis=1)
        # texture sample per-vertex (wrap repeat), face shading per-vertex approx via normals
        tex=model.textures[model.g["materials"][p["mat"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
        th,tw=tex.shape[:2]
        u=(p["uv"][:,0]%1.0)*(tw-1); v=(p["uv"][:,1]%1.0)*(th-1)
        col=tex[v.astype(int),u.astype(int)]
        # smooth normals
        tri=V[p["F"]]; n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
        N=np.zeros_like(V)
        for c in range(3): np.add.at(N,p["F"][:,c],n)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        # orient normals toward camera hemisphere for shading only
        light=np.array([-0.35,0.65,0.67]); light/=np.linalg.norm(light)
        shade=0.62+0.38*np.abs(N@light)
        rgb=col*shade[:,None]*255
        if silhouette: rgb=np.zeros_like(rgb)
        if weight_bone is not None:
            w=np.zeros(len(V))
            for c in range(4): w+=np.where(p["J"][:,c]==weight_bone,p["W"][:,c],0)
            rgb=np.stack([w*255,(1-w)*120,80*np.ones(len(V))],axis=1)
        all_xy.append(xy); all_d.append(-zc); all_rgb.append(rgb); all_F.append(p["F"]+offset)
        offset+=len(V)
    xy=np.concatenate(all_xy).astype(np.float32); depth=np.concatenate(all_d).astype(np.float32)
    rgb=np.concatenate(all_rgb).astype(np.float32); F=np.concatenate(all_F).astype(np.int32)
    img=np.tile(np.array(bg,np.uint8),(H,W,1)); zbuf=np.zeros((H,W),np.float32)
    raster_lib().raster(xy.ctypes.data,depth.ctypes.data,rgb.ctypes.data,F.ctypes.data,
                       len(F),W,H,img.ctypes.data,zbuf.ctypes.data)
    return Image.fromarray(img),zbuf,joints

def main():
    model=Model()
    # turntable 8 azimuths
    sheet=Image.new("RGB",(420*4,560*2),(238,240,244)); dr=ImageDraw.Draw(sheet)
    for k in range(8):
        im,_,_=render(model,yaw=k*45)
        x,y=(k%4)*420,(k//4)*560; sheet.paste(im,(x,y)); dr.text((x+12,y+10),f"{k*45}deg",fill=(20,20,20))
    sheet.save(OUT/"turntable.png")
    # model sheet front/side/back + head-unit grid + invented label
    sheet=Image.new("RGB",(420*3,600),(238,240,244)); dr=ImageDraw.Draw(sheet)
    for k,(yaw,label) in enumerate([(0,"FRONT"),(90,"SIDE"),(180,"BACK")]):
        im,_,_=render(model,yaw=yaw); sheet.paste(im,(k*420,0)); dr.text((k*420+12,10),label,fill=(20,20,20))
    dr.text((12,570),"legs/shoes/skirt-length INVENTED (source cropped) | internal 3D, 2D render",fill=(160,30,30))
    sheet.save(OUT/"model_sheet.png")
    # clip strips
    strip=Image.new("RGB",(420*4,560*3),(238,240,244)); dr=ImageDraw.Draw(strip)
    for r,clip in enumerate(["hello","walk","bow"]):
        for k,t in enumerate([0,0.66,1.3,2.0]):
            im,_,_=render(model,clip,t,yaw=-16); strip.paste(im,(k*420,r*560))
            dr.text((k*420+12,r*560+10),f"{clip} t={t}",fill=(20,20,20))
    strip.save(OUT/"clip_strips.png")
    # weight viz
    wsheet=Image.new("RGB",(420*3,560),(238,240,244)); dr=ImageDraw.Draw(wsheet)
    for k,bn in enumerate(["shoulder_r","elbow_r","knee_l"]):
        im,_,_=render(model,"hello",1.3,yaw=-16,weight_bone=model.names[bn])
        wsheet.paste(im,(k*420,0)); dr.text((k*420+12,10),f"weight {bn}",fill=(20,20,20))
    wsheet.save(OUT/"weights.png")
    # video from GLB playback
    frames=OUT/"frames"; frames.mkdir(exist_ok=True)
    i=0
    for clip,label in [("hello","HELLO - greeting wave"),("walk","WALK"),("bow","BOW")]:
        for k in range(60):
            im,_,_=render(model,clip,k/59*2,yaw=-16,W=420,H=560)
            dr=ImageDraw.Draw(im); dr.rectangle([0,524,420,560],fill=(28,28,34)); dr.text((14,536),label,fill=(255,255,255))
            im.save(frames/f"f{i:04d}.png"); i+=1
    subprocess.run(["ffmpeg","-y","-framerate","30","-i",str(frames/"f%04d.png"),
                    "-c:v","libx264","-pix_fmt","yuv420p",str(OUT/"sculpt_settei.mp4")],check=True,capture_output=True)
    print("playback renders done",i,"frames")
if __name__=="__main__": main()

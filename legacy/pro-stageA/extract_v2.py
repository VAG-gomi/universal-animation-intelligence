#!/usr/bin/env python3
"""DECLARED: chroma-key/crop only. No painting by code."""
from PIL import Image
import numpy as np, os, shutil, glob
BASE=os.path.expanduser("~/workspace/your_files/uai-pro-stageA")
SRC=f"{BASE}/source-sheets-v2"; OUT=f"{BASE}/layers-v2"; os.makedirs(OUT,exist_ok=True)
# friendly source copies
mapping={
 "media-generation-animation-production-layer-she-0-5cb41133-e3de-43aa-877d-3a96b6c9cad0.webp":"sheetA-cardigan-body-torso-top.webp",
 "media-generation-animation-production-layer-she-0-237d5075-0dfb-4295-ad35-8e7a69bb12c3.webp":"sheetB-sleeves.webp",
 "media-generation-animation-production-facial-fe-0-891a451b-1b60-45a3-8b5d-b804ff74ce22.webp":"sheetC-face-features.webp",
 "media-generation-animation-production-front-hai-0-2423d519-54e0-4911-a315-a3697831e56c.webp":"sheetD-front-hair.webp",
}
for k,v in mapping.items(): shutil.copy(f"{SRC}/{k}",f"{SRC}/{v}")

def key(path):
    im=np.array(Image.open(path).convert("RGB")).astype(np.int16)
    r,g,b=im[:,:,0],im[:,:,1],im[:,:,2]
    dom=g-np.maximum(r,b)  # green dominance
    alpha=np.clip(255-(dom-18)*6,0,255).astype(np.uint8)
    alpha[dom<=18]=255
    out=np.dstack([im.astype(np.uint8),alpha])
    # despill edge pixels: cap green
    edge=(alpha>0)&(alpha<255)
    out[:,:,1]=np.where(edge,np.minimum(out[:,:,1],np.maximum(out[:,:,0],out[:,:,2])+20),out[:,:,1])
    return Image.fromarray(out,"RGBA")

def crop_save(im,box,name,pad=6):
    c=im.crop(box); bbox=c.getchannel("A").getbbox()
    if bbox:
        bbox=(max(0,bbox[0]-pad),max(0,bbox[1]-pad),min(c.width,bbox[2]+pad),min(c.height,bbox[3]+pad))
        c=c.crop(bbox)
    c.save(f"{OUT}/{name}"); print(name,c.size)

A=key(f"{SRC}/sheetA-cardigan-body-torso-top.webp")
crop_save(A,(0,0,A.width//2,A.height),"05-cardigan-body.png")
crop_save(A,(A.width//2,0,A.width,A.height),"04-torso-top.png")
B=key(f"{SRC}/sheetB-sleeves.webp")
crop_save(B,(0,0,B.width//2+80,B.height),"06-arm-right-sleeve.png")   # viewer-left = character right
crop_save(B,(B.width//2+80,0,B.width,B.height),"07-arm-left-sleeve.png")
C=key(f"{SRC}/sheetC-face-features.webp"); crop_save(C,(0,0,C.width,C.height),"09-face-features.png")
D=key(f"{SRC}/sheetD-front-hair.webp"); crop_save(D,(0,0,D.width,D.height),"10-front-hair.png")
# salvageable copies
for n in ["01-back-hair.png","02-legs.png","03-skirt.png","08-head.png","11-hand-right.png","12-hand-left.png","13-contact-shadow.png"]:
    shutil.copy(f"{BASE}/layers/{n}",f"{OUT}/{n}"); print("copy",n,Image.open(f"{OUT}/{n}").size)

# --- Face re-key with background unmixing (standard chroma-key spill removal):
# translucent pink hatch strokes were painted over green, so plain key left
# olive pixels. alpha = 1-(g-min(r,b))/(bg_g-bg_min), fg=(src-(1-a)*bg)/a.
def key_unmix(path):
    im=np.array(Image.open(path).convert("RGB")).astype(float)
    bg=np.array([5.,200.,21.])
    r,g,b=im[:,:,0],im[:,:,1],im[:,:,2]
    a=np.clip(1-(g-np.minimum(r,b))/(bg[1]-bg[0]),0,1)
    a[g-np.minimum(r,b)<=0]=1.0
    a[a<0.08]=0.0
    fg=np.zeros_like(im)
    for i in range(3):
        fg[:,:,i]=np.where(a>0.02,(im[:,:,i]-(1-a)*bg[i])/np.maximum(a,0.02),0)
    out=np.dstack([np.clip(fg,0,255).astype(np.uint8),(a*255).astype(np.uint8)])
    return Image.fromarray(out,"RGBA")
C2=key_unmix(f"{SRC}/sheetC-face-features.webp")
crop_save(C2,(0,0,C2.width,C2.height),"09-face-features.png")

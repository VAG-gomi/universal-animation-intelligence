#!/usr/bin/env python3
"""DECLARED: code does NOT paint the character. It only chroma-keys/crops
artist-painted (image-model) sheets + approved turnaround regions, and
composites those painted layers. No shapes/colors of her are drawn here
except the plain composite background canvas."""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import os
BASE=os.path.expanduser("~/workspace/your_files/uai-pro-stageA")
LAY=os.path.join(BASE,"layers"); os.makedirs(LAY,exist_ok=True)

def chroma(path):
    im=Image.open(path).convert("RGB"); a=np.asarray(im).astype(np.int16)
    r,g,b=a[...,0],a[...,1],a[...,2]
    # green dominance -> alpha (soft edge)
    dom=g-np.maximum(r,b)
    alpha=np.clip((90-dom)/70.0,0,1)
    # despill: cap green at max(r,b)+20 where semi
    out=np.asarray(im).copy().astype(np.int16)
    cap=np.maximum(r,b)+25
    out[...,1]=np.minimum(out[...,1],cap)
    rgba=np.dstack([out.astype(np.uint8),(alpha*255).astype(np.uint8)])
    return Image.fromarray(rgba,"RGBA")

def components(rgba,min_px=5000):
    a=np.asarray(rgba)[...,3]>40
    lab,n=ndimage.label(a)
    objs=ndimage.find_objects(lab); res=[]
    for i,sl in enumerate(objs,1):
        px=int((lab[sl]==i).sum())
        if px>=min_px: res.append((px,sl,i,lab))
    return sorted(res,key=lambda t:-t[0])

def save_part(rgba,sl,lab,i,name,pad=6):
    y,x=sl; H,W=lab.shape
    y0,y1=max(0,y.start-pad),min(H,y.stop+pad); x0,x1=max(0,x.start-pad),min(W,x.stop+pad)
    crop=np.asarray(rgba)[y0:y1,x0:x1].copy()
    mask=(lab[y0:y1,x0:x1]==i)
    # keep soft alpha only inside dilated component
    dil=ndimage.binary_dilation(mask,iterations=3)
    crop[...,3]=np.where(dil,crop[...,3],0)
    if "shadow" in name:  # declared processing: neutralise chroma spill in shadow only
        lum=(crop[...,:3].astype(float).mean(axis=2)).astype(np.uint8)
        crop[...,:3]=np.dstack([lum,lum,lum])
        crop[...,3]=(crop[...,3].astype(float)*0.75).astype(np.uint8)
    Image.fromarray(crop,"RGBA").save(os.path.join(LAY,name))
    print(name,crop.shape[1],crop.shape[0])

def by_position(rgba,names):
    """names in reading order assigned by centroid quadrant sort manually via callback order list of (yband,x)"""
    comps=components(rgba)
    print("components",[(p,(s[1].start,s[0].start)) for p,s,i,l in comps])
    return comps

# Sheet1: back-hair TL, legs TR, skirt BL, shadow BR (shadow soft: low alpha ok)
s1=chroma(f"{BASE}/source-sheets/sheet1-backhair-legs-skirt-shadow.webp")
c=by_position(s1,None)
# identify by centroid
def cent(sl): return ((sl[0].start+sl[0].stop)/2,(sl[1].start+sl[1].stop)/2)
H,W=s1.size[1],s1.size[0]
for px,sl,i,lab in c:
    cy,cx=cent(sl)
    if cy<H/2 and cx<W/2: name="01-back-hair.png"
    elif cy<H/2: name="02-legs.png"
    elif cx<W/2: name="03-skirt.png"
    else: name="13-contact-shadow.png"
    save_part(s1,sl,lab,i,name)

# Sheet3: head TL, face TC, front-hair TR, hand-right BL, hand-left BR-ish
s3=chroma(f"{BASE}/source-sheets/sheet3-head-face-fronthair-hands.webp")
c=by_position(s3,None); H,W=s3.size[1],s3.size[0]
for px,sl,i,lab in c:
    cy,cx=cent(sl)
    if cy<H*0.55:
        name="08-head.png" if cx<W*0.33 else ("09-face-eyes-blush.png" if cx<W*0.62 else "10-front-hair-strands.png")
    else:
        name="11-hand-right.png" if cx<W*0.45 else "12-hand-left.png"
    save_part(s3,sl,lab,i,name)

# --- Region crops from approved turnaround FRONT figure (sheet regions, NOT
# complete-underneath separate layers; sheet2 painting was safety-blocked) ---
ta=Image.open(os.path.expanduser("~/workspace/your_files/uai-pro-a0/turnaround-v2.webp")).convert("RGB")
# front figure approx x 40..420, y 30..980 of 2048x1024
def white_alpha(im):
    a=np.asarray(im).astype(np.int16); mn=a.min(axis=2)
    alpha=np.clip((240-mn)/20.0,0,1)
    return Image.fromarray(np.dstack([np.asarray(im),(alpha*255).astype(np.uint8)]),"RGBA")
regions={
 # torso: neck/chest V skin region only (incomplete underneath - bound)
 "04-torso-REGION.png":(205,150,285,300),
 # cardigan body region incl. both sleeves as painted (arms overlap inside)
 "05-cardigan-REGION.png":(105,175,365,492),
 # arm-right (viewer left, clutching): sleeve region
 "06-arm-right-REGION.png":(105,220,225,390),
 # arm-left (viewer right, raised to ear): sleeve region
 "07-arm-left-REGION.png":(255,150,370,370),
}
for name,box in regions.items():
    crop=white_alpha(ta.crop(box)); a=crop.split()[3].filter(ImageFilter.MinFilter(5)); crop.putalpha(a); crop.save(os.path.join(LAY,name)); print(name,crop.size)
print("extract done")

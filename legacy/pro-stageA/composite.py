#!/usr/bin/env python3
"""DECLARED: compositing only - places/scales artist-painted layer PNGs.
No part of the character is drawn by code; only plain background canvas."""
from PIL import Image
import os
B=os.path.expanduser("~/workspace/your_files/uai-pro-stageA/layers")
canvas=Image.new("RGBA",(1100,1850),(246,241,235,255))
def place(name,w,x,y):
    im=Image.open(f"{B}/{name}"); h=round(im.height*w/im.width)
    canvas.alpha_composite(im.resize((w,h),Image.LANCZOS),(x,y)); print(name,w,h,x,y)
place("13-contact-shadow.png",520,290,1630)
place("01-back-hair.png",610,245,40)
place("02-legs.png",275,412,1115)
place("03-skirt.png",415,342,935)
place("04-torso-REGION.png",90,505,460)
place("05-cardigan-REGION.png",430,335,465)
place("06-arm-right-REGION.png",198,335,539)
place("07-arm-left-REGION.png",190,583,424)
place("08-head.png",225,460,98)
place("09-face-eyes-blush.png",198,452,228)
place("10-front-hair-strands.png",465,318,28)
place("11-hand-right.png",88,462,600)
place("12-hand-left.png",80,645,238)
out=os.path.expanduser("~/workspace/your_files/uai-pro-stageA/composite-proof.png")
canvas.convert("RGB").save(out); print(out)

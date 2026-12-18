#!/usr/bin/env python3
"""DECLARED: compositing only - places/scales/rotates painted layers. No code painting."""
from PIL import Image
import os,sys
B=os.path.expanduser("~/workspace/your_files/uai-pro-stageA/layers-v2")
canvas=Image.new("RGBA",(1100,1850),(246,241,235,255))
def place(name,w,x,y,rot=0):
    im=Image.open(f"{B}/{name}"); h=round(im.height*w/im.width)
    im=im.resize((w,h),Image.LANCZOS)
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    canvas.alpha_composite(im,(x,y)); print(name,w,h,x,y,rot)
place("13-contact-shadow.png",520,290,1630)
place("01-back-hair.png",610,245,40)
place("02-legs.png",275,412,1115)
place("03-skirt.png",415,342,915)
place("04-torso-top.png",340,380,445)
place("05-cardigan-body.png",400,350,430)
place("06-arm-right-sleeve.png",285,300,450)
place("07-arm-left-sleeve.png",200,565,335)
place("08-head.png",225,460,112)
im=Image.open(f"{B}/09-face-features.png").resize((178,112),Image.LANCZOS); canvas.alpha_composite(im,(461,192)); print("09-face-features squashed 178x112 @461,192")
place("10-front-hair.png",270,415,34)
place("11-hand-right.png",88,505,528)
place("12-hand-left.png",80,690,212)
out=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser("~/workspace/your_files/uai-pro-stageA/composite-proof-v2.png")
canvas.convert("RGB").save(out); print(out)

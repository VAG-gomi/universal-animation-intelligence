"""Race9 rig: painted raster parts on race8 FK/IK skeleton.
Code draws NO character shapes; only transforms painted parts."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from race8 import engine
from PIL import Image
PARTS = os.path.join(os.path.dirname(__file__), '..','..','..','examples','race9','parts')
# name: (draw_w, draw_h, pivot_x_frac, pivot_y_frac)
SPEC = {
 'back_hair': (252,250,0.55,0.04), 'head': (158,147,0.52,0.94),
 'torso': (142,196,0.50,0.05), 'skirt': (166,134,0.50,0.03),
 'leg': (52,212,0.50,0.02), 'upper_arm': (44,100,0.50,0.07),
 'forearm': (42,80,0.50,0.04), 'hand_open': (34,56,0.50,0.88),
 'hand_fist': (32,54,0.50,0.88)}
_cache={}
def part(name):
    if name not in _cache: _cache[name]=Image.open(os.path.join(PARTS,name+'.png')).convert('RGBA')
    return _cache[name]
def _ang(p,q):  # rotation deg for a part drawn pointing down (+y) to align p->q
    return math.degrees(math.atan2(q[1]-p[1], q[0]-p[0]))-90
def placements(act, frame, hair_lag=0.0, skirt_lag=0.0):
    """Return list of (part, anchor_xy, angle_deg, scale_x, flip) back->front.
    Exactly 2 hand placements always."""
    sk=engine.skeleton(act,frame); p=sk['pose']; facing=p['facing']
    sx=max(0.35,abs(facing)); flip=facing<0
    torso_ang=p['pelvis_tilt']+p['torso']
    out=[]
    head_top=(sk['head'][0], sk['head'][1]-40)
    out.append(('back_hair',head_top,torso_ang*0.6+hair_lag,sx,flip))
    for side in ('r','l'):
        out.append(('leg',sk[f'hip_{side}'],_ang(sk[f'hip_{side}'],sk[f'ankle_{side}']),sx,side=='r'))
    out.append(('skirt',(sk['pelvis'][0],sk['pelvis'][1]+2),p['pelvis_tilt']+skirt_lag,sx,flip))
    out.append(('torso',(sk['chest'][0],sk['chest'][1]-14),torso_ang,sx,flip))
    for side in ('r','l'):
        out.append(('upper_arm',sk[f'shoulder_{side}'],_ang(sk[f'shoulder_{side}'],sk[f'elbow_{side}']),1,side=='r'))
        out.append(('forearm',sk[f'elbow_{side}'],_ang(sk[f'elbow_{side}'],sk[f'wrist_{side}']),1,side=='r'))
    out.append(('head',sk['neck'],sk['head_angle'],sx,flip))
    wave = act=='shy_wave' and 40<=frame<=170
    for side in ('r','l'):
        name='hand_open' if (wave and side=='r') else 'hand_fist'
        # hand part points up (fingers up); anchor wrist, rotate so fingers along wrist->hand
        a=_ang(sk[f'wrist_{side}'],sk[f'hand_{side}'])+180
        out.append((name,sk[f'wrist_{side}'],a,1,side=='l'))
    return out, sk
def render(act, frame, size=(720,720), bg=(250,247,242,255)):
    # spring lag approximated from head/pelvis velocity (deterministic)
    sk0=engine.skeleton(act,max(0,frame-6)); sk1=engine.skeleton(act,frame)
    hair_lag=max(-14,min(14,(sk0['head'][0]-sk1['head'][0])*0.55))
    skirt_lag=max(-8,min(8,(sk0['pelvis'][0]-sk1['pelvis'][0])*0.4))
    pl,sk=placements(act,frame,hair_lag,skirt_lag)
    img=Image.new('RGBA',size,bg)
    for name,(ax,ay),ang,sx,flip in pl:
        w,h,px,py=SPEC[name]; im=part(name).resize((max(1,int(w*sx)),h),Image.LANCZOS)
        if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
        # rotate about pivot: expand canvas
        diag=int(2*max(math.hypot(px*im.width,py*im.height),math.hypot((1-px)*im.width,py*im.height),math.hypot(px*im.width,(1-py)*im.height),math.hypot((1-px)*im.width,(1-py)*im.height)))+4
        canv=Image.new('RGBA',(diag,diag),(0,0,0,0))
        canv.paste(im,(int(diag/2-px*im.width),int(diag/2-py*im.height)),im)
        rot=canv.rotate(-ang,resample=Image.BICUBIC,center=(diag/2,diag/2))
        img.alpha_composite(rot,(int(ax-diag/2),int(ay-diag/2)))
    return img, pl, sk

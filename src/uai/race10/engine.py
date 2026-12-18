"""Race10 Live2D-style mesh deformation. Code warps painted art only."""
import math
GRID_X, GRID_Y = 20, 30
def clamp(v,a,b): return max(a,min(b,v))
def smooth(a,b,x):
    t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t)
def gauss(x,c,s): return math.exp(-((x-c)/s)**2)
class Spring:
    def __init__(self,k=90,d=9): self.x=0.;self.v=0.;self.k=k;self.d=d
    def step(self,target,dt=1/60):
        self.v += ((target-self.x)*self.k - self.v*self.d)*dt; self.x += self.v*dt; return self.x
def base_vertices():
    return [(i/GRID_X,j/GRID_Y) for j in range(GRID_Y+1) for i in range(GRID_X+1)]
def triangles():
    t=[]
    for j in range(GRID_Y):
        for i in range(GRID_X):
            a=j*(GRID_X+1)+i; b=a+1; c=a+GRID_X+1; d=c+1; t+= [(a,c,b),(b,c,d)]
    return t
def deform(p, prm):
    x,y=p; dx=dy=0.
    # weights
    w_upper = 1-smooth(0.30,0.58,y)          # above hips
    w_head = gauss(y,0.13,0.11)
    w_chest = gauss(y,0.38,0.13)
    w_hair = smooth(0.30,0.16,abs(x-0.5)) * gauss(y,0.34,0.30)  # sides
    # hair also long strands: side regions
    w_hair = clamp((abs(x-0.5)-0.13)/0.18,0,1)*clamp((0.62-y)/0.4,0,1)*smooth(0.02,0.12,y)
    w_skirt = gauss(y,0.61,0.09)*clamp((abs(x-0.5))/0.22,0,1)
    # breath: chest expansion + shoulder rise
    dx += (x-0.5)*0.018*prm.get('breath',0)*w_chest
    dy -= 0.004*prm.get('breath',0)*gauss(y,0.28,0.08)
    # body lean + bow: rotate upper body about hips (0.5,0.56), progressive
    ang = math.radians(prm.get('bodyLean',0))
    w = w_upper*(0.35+0.65*w_upper)
    if ang:
        rx,ry = x-0.5, y-0.56; ca,sa=math.cos(ang*w),math.sin(ang*w)
        dx += rx*ca-ry*sa-rx; dy += rx*sa+ry*ca-ry
    # front-view bow: vertical compression toward hips + head down + widen
    bw=math.sin(math.radians(prm.get('bow',0)))
    dy += (0.56-y)*0.42*bw*w_upper + 0.03*bw*w_head
    dx += (x-0.5)*0.10*bw*w_chest
    # head Z tilt about neck
    ang=math.radians(prm.get('headZ',0))
    if ang:
        rx,ry=x-0.5,y-0.24; ca,sa=math.cos(ang*w_head),math.sin(ang*w_head)
        dx += rx*ca-ry*sa-rx; dy += rx*sa+ry*ca-ry
    # head X/Y pseudo-3D: shift + squash
    hx=prm.get('headX',0); hy=prm.get('headY',0)
    dx += 0.022*hx*w_head - (x-0.5)*0.10*abs(hx)*w_head
    dy += 0.016*hy*w_head - (y-0.13)*0.08*abs(hy)*w_head
    # shoulder shrug (capacitor leak)
    dy -= 0.012*prm.get('shoulder',0)*gauss(y,0.28,0.07)*clamp(abs(x-0.5)/0.18,0,1)
    # hair / skirt spring sway (lagging secondary)
    dx += prm.get('hairSway',0)*w_hair*clamp((y-0.08)/0.45,0,1)
    dx += prm.get('skirtSway',0)*w_skirt
    dy += abs(prm.get('skirtSway',0))*0.25*w_skirt
    # eye blink: squash eye band; mouth: stretch mouth band
    eo=prm.get('eyeOpen',1)
    dy += (0.122-y)*(1-eo)*0.85*gauss(y,0.122,0.016)*gauss(x,0.515,0.09)
    mo=prm.get('mouth',0)
    dy += (y-0.163)*mo*0.9*gauss(y,0.163,0.012)*gauss(x,0.51,0.05)
    # wave arm oscillation about elbow (wave variant texture)
    wa=prm.get('waveArm',0)
    if wa:
        w_arm=gauss(x,0.34,0.13)*gauss(y,0.20,0.17)
        ang=math.radians(wa)*w_arm; rx,ry=x-0.32,y-0.35
        ca,sa=math.cos(ang),math.sin(ang); dx+=rx*ca-ry*sa-rx; dy+=rx*sa+ry*ca-ry
    # whole root bob
    dy += prm.get('rootY',0); dx += prm.get('rootX',0)
    return (x+dx,y+dy)
def ease(t): return t*t*(3-2*t)
def seg(t,a,b): return ease(clamp((t-a)/(b-a),0,1))
def act_params(act, frame, springs):
    t=frame/60; prm=dict(breath=math.sin(t*2*math.pi/3.6), eyeOpen=1, mouth=0)
    # blink every ~3.4s, 7 frames
    ph=(frame%204)
    if ph<7: prm['eyeOpen']=abs(ph-3)/3
    drive=0.
    if act=='idle':
        prm.update(headZ=3.4*math.sin(t*0.7), headX=0.55*math.sin(t*0.45), bodyLean=2.0*math.sin(t*0.5), rootY=0.002*math.sin(t*2*math.pi/3.6))
        drive=prm['bodyLean']*0.004
    elif act=='hears_name':  # 4s capacitor: charge, cap, leak, delay, release
        dip=seg(t,0.25,0.45)-seg(t,0.45,0.8); rise=seg(t,0.5,0.95)
        prm.update(headY=dip*0.9-rise*0.55, headZ=-3*dip+4.5*rise-seg(t,2.6,3.6)*2,
                   headX=-0.5*rise, shoulder=seg(t,0.4,0.9)*(1-seg(t,2.8,3.8)),
                   bodyLean=-2*dip+1.5*rise, mouth=0.55*seg(t,2.2,2.5)*(1-seg(t,3.1,3.6)),
                   eyeOpen=1 if not (0.5<t<0.75) else 1.0, rootY=0.006*dip-0.004*rise)
        prm['blush']=seg(t,0.6,1.6)  # leak rises while mouth capped till 2.2s
        drive=(rise-dip)*0.05
    elif act=='wave':
        env=seg(t,0.2,0.7)*(1-seg(t,2.9,3.6))
        prm.update(waveArm=env*13*math.sin(t*2*math.pi*1.7), headZ=4*env+1.5*math.sin(t*2),
                   headX=0.4*env, bodyLean=2*env, shoulder=0.35*env, mouth=0.3*env)
        drive=env*0.03*math.sin(t*2*math.pi*1.7)
    elif act=='bow':
        down=seg(t,0.4,1.2); up=seg(t,2.2,3.0)
        bow=(down-up)*34; over=6*math.sin(clamp((t-1.2)/0.5,0,1)*math.pi)*(1-up) if t>1.2 else 0
        prm.update(bow=bow+over, headY=0.7*(down-up), shoulder=0.5*(down-up), eyeOpen=0.15 if 1.3<t<2.2 else prm['eyeOpen'])
        drive=(down-up)*0.06
    prm['hairSway']=springs[0].step(drive*0.35); prm['skirtSway']=springs[1].step(drive*0.25)
    prm['drive']=drive
    return prm
ACTS={'idle':240,'hears_name':240,'wave':240,'bow':240}
def run_act(act):
    springs=[Spring(70,7),Spring(55,6)]; frames=[]
    for f in range(ACTS[act]):
        prm=act_params(act,f,springs); verts=deform_all(prm)
        frames.append((prm,verts))
    return frames

import numpy as _np
_BV=_np.array(base_vertices()); _X,_Y=_BV[:,0],_BV[:,1]
def _g(x,c,s): return _np.exp(-((x-c)/s)**2)
def _sm(a,b,x):
    t=_np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
_WU=1-_sm(0.30,0.58,_Y); _WH=_g(_Y,0.13,0.11); _WC=_g(_Y,0.38,0.13)
_WHAIR=_np.clip((_np.abs(_X-0.5)-0.13)/0.18,0,1)*_np.clip((0.62-_Y)/0.4,0,1)*_sm(0.02,0.12,_Y)
_WSK=_g(_Y,0.61,0.09)*_np.clip(_np.abs(_X-0.5)/0.22,0,1)
def deform_all(prm):
    x,y=_X.copy(),_Y.copy(); dx=_np.zeros_like(x); dy=_np.zeros_like(y)
    dx+=(x-0.5)*0.018*prm.get('breath',0)*_WC; dy-=0.004*prm.get('breath',0)*_g(y,0.28,0.08)
    ang=math.radians(prm.get('bodyLean',0)); w=_WU*(0.35+0.65*_WU)
    if ang:
        rx,ry=x-0.5,y-0.56; ca,sa=_np.cos(ang*w),_np.sin(ang*w)
        dx+=rx*ca-ry*sa-rx; dy+=rx*sa+ry*ca-ry
    bw=math.sin(math.radians(prm.get('bow',0)))
    dy+=(0.56-y)*0.42*bw*_WU+0.03*bw*_WH; dx+=(x-0.5)*0.10*bw*_WC
    ang=math.radians(prm.get('headZ',0))
    if ang:
        rx,ry=x-0.5,y-0.24; ca,sa=_np.cos(ang*_WH),_np.sin(ang*_WH)
        dx+=rx*ca-ry*sa-rx; dy+=rx*sa+ry*ca-ry
    hx,hy=prm.get('headX',0),prm.get('headY',0)
    dx+=0.022*hx*_WH-(x-0.5)*0.10*abs(hx)*_WH; dy+=0.016*hy*_WH-(y-0.13)*0.08*abs(hy)*_WH
    dy-=0.012*prm.get('shoulder',0)*_g(y,0.28,0.07)*_np.clip(_np.abs(x-0.5)/0.18,0,1)
    dx+=prm.get('hairSway',0)*_WHAIR*_np.clip((y-0.08)/0.45,0,1)
    dx+=prm.get('skirtSway',0)*_WSK; dy+=abs(prm.get('skirtSway',0))*0.25*_WSK
    dy+=(0.122-y)*(1-prm.get('eyeOpen',1))*0.85*_g(y,0.122,0.016)*_g(x,0.515,0.09)
    dy+=(y-0.163)*prm.get('mouth',0)*0.9*_g(y,0.163,0.012)*_g(x,0.51,0.05)
    wa=prm.get('waveArm',0)
    if wa:
        wgt=_g(x,0.34,0.13)*_g(y,0.20,0.17); a=math.radians(wa)*wgt
        rx,ry=x-0.32,y-0.35; ca,sa=_np.cos(a),_np.sin(a); dx+=rx*ca-ry*sa-rx; dy+=rx*sa+ry*ca-ry
    return list(zip((x+dx+prm.get('rootX',0)).tolist(),(y+dy+prm.get('rootY',0)).tolist()))

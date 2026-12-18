"""Race-2 core. Protocol docs/RACE2_PROTOCOL.md sha256
1ffc0f4c609d1db6372f12174865a332464ab5b478e29c59c4c676f433a6d533
pre-registered before scoring; no tuning after."""
from __future__ import annotations
import math
import numpy as np

# GT joints in MediaPipe index order subset
GT_NAMES = ["nose","left_shoulder","right_shoulder","left_elbow","right_elbow",
 "left_wrist","right_wrist","left_hip","right_hip","left_knee","right_knee",
 "left_ankle","right_ankle"]
GT_IDX = [0,11,12,13,14,15,16,23,24,25,26,27,28]
# bones as GT-name pairs
BONES = [("left_shoulder","right_shoulder"),("left_shoulder","left_elbow"),
 ("left_elbow","left_wrist"),("right_shoulder","right_elbow"),
 ("right_elbow","right_wrist"),("left_shoulder","left_hip"),
 ("right_shoulder","right_hip"),("left_hip","right_hip"),
 ("left_hip","left_knee"),("left_knee","left_ankle"),
 ("right_hip","right_knee"),("right_knee","right_ankle")]

def _pose(nose,ls,rs,le,re,lw,rw,lh,rh,lk,rk,la,ra):
    return dict(zip(GT_NAMES,[nose,ls,rs,le,re,lw,rw,lh,rh,lk,rk,la,ra]))

POSES = {
 "stand": _pose((.50,.14),(.42,.24),(.58,.24),(.38,.40),(.62,.40),(.37,.56),(.63,.56),
   (.45,.50),(.55,.50),(.44,.70),(.56,.70),(.44,.90),(.56,.90)),
 "wave": _pose((.50,.14),(.42,.24),(.58,.24),(.38,.40),(.70,.18),(.37,.56),(.66,.04),
   (.45,.50),(.55,.50),(.44,.70),(.56,.70),(.44,.90),(.56,.90)),
 "walk_step": _pose((.50,.13),(.43,.23),(.57,.23),(.36,.38),(.64,.36),(.40,.53),(.60,.52),
   (.45,.49),(.55,.49),(.38,.66),(.60,.68),(.33,.86),(.64,.88)),
 "shy_clutch": _pose((.50,.16),(.43,.26),(.57,.26),(.40,.42),(.60,.42),(.47,.38),(.53,.38),
   (.45,.52),(.55,.52),(.46,.72),(.54,.72),(.45,.91),(.55,.91)),
}

def render_pose(pose, style, size=512):
    """Render known-joint figure. Styles per protocol; GT = pose coords."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB",(size,size),(238,240,245)); d=ImageDraw.Draw(img)
    P={k:(x*size,y*size) for k,(x,y) in pose.items()}
    if style=="stick":
        for a,b in BONES: d.line([P[a],P[b]],fill=(30,30,30),width=4)
        r=0.045*size; nx,ny=P["nose"]
        d.ellipse([nx-r,ny-r,nx+r,ny+r],outline=(30,30,30),width=4)
        for p in P.values(): d.ellipse([p[0]-3,p[1]-3,p[0]+3,p[1]+3],fill=(200,40,40))
    elif style=="capsule":
        # legs then torso then arms then head; clothing/skin colours
        for a,b in BONES[8:]: d.line([P[a],P[b]],fill=(60,70,110),width=int(.055*size))
        torso=[P["left_shoulder"],P["right_shoulder"],P["right_hip"],P["left_hip"]]
        d.polygon(torso,fill=(90,140,190))
        for a,b in BONES[1:5]: d.line([P[a],P[b]],fill=(90,140,190),width=int(.05*size))
        for w in ("left_wrist","right_wrist"):
            x,y=P[w]; r=.022*size; d.ellipse([x-r,y-r,x+r,y+r],fill=(235,190,160))
        nx,ny=P["nose"]; r=.055*size
        d.ellipse([nx-r,ny-r*1.15,nx+r,ny+r*1.15],fill=(235,190,160))
        d.pieslice([nx-r,ny-r*1.25,nx+r,ny+r*.4],180,360,fill=(70,50,35))
        for ax in ("left_ankle","right_ankle"):
            x,y=P[ax]; d.ellipse([x-.03*size,y-.012*size,x+.03*size,y+.018*size],fill=(40,40,40))
    elif style=="anime":
        # long hair mass behind, skirt, cardigan, large head, thin limbs
        nx,ny=P["nose"]; hr=.085*size
        d.rounded_rectangle([nx-hr*1.15,ny-hr, nx+hr*1.15, P["left_hip"][1]+.06*size],
                            radius=int(hr*.7),fill=(35,32,48))
        for a,b in BONES[8:]: d.line([P[a],P[b]],fill=(240,205,180),width=int(.032*size))
        lh,rh=P["left_hip"],P["right_hip"]
        skirt=[(lh[0]-.02*size,lh[1]-.03*size),(rh[0]+.02*size,rh[1]-.03*size),
               (rh[0]+.07*size,rh[1]+.13*size),(lh[0]-.07*size,lh[1]+.13*size)]
        d.polygon(skirt,fill=(110,60,80))
        torso=[P["left_shoulder"],P["right_shoulder"],P["right_hip"],P["left_hip"]]
        d.polygon(torso,fill=(215,195,165))  # beige cardigan
        for a,b in BONES[1:5]: d.line([P[a],P[b]],fill=(215,195,165),width=int(.038*size))
        for w in ("left_wrist","right_wrist"):
            x,y=P[w]; r=.018*size; d.ellipse([x-r,y-r,x+r,y+r],fill=(240,205,180))
        d.ellipse([nx-hr,ny-hr*1.05,nx+hr,ny+hr*1.05],fill=(248,220,200))
        d.pieslice([nx-hr,ny-hr*1.15,nx+hr,ny+hr*.55],180,360,fill=(35,32,48))  # bangs
        for s in (-1,1):  # eyes + blush
            ex=nx+s*hr*.38; ey=ny+hr*.05
            d.ellipse([ex-hr*.10,ey-hr*.16,ex+hr*.10,ey+hr*.16],fill=(80,50,40))
            bx=nx+s*hr*.55; by=ny+hr*.42
            d.ellipse([bx-hr*.22,by-hr*.10,bx+hr*.22,by+hr*.10],fill=(245,150,160))
        for ax in ("left_ankle","right_ankle"):
            x,y=P[ax]; d.ellipse([x-.025*size,y-.01*size,x+.025*size,y+.015*size],fill=(60,45,40))
    else: raise ValueError(style)
    return img

def torso_len(pose):
    sm=((pose["left_shoulder"][0]+pose["right_shoulder"][0])/2,
        (pose["left_shoulder"][1]+pose["right_shoulder"][1])/2)
    hm=((pose["left_hip"][0]+pose["right_hip"][0])/2,
        (pose["left_hip"][1]+pose["right_hip"][1])/2)
    return math.hypot(sm[0]-hm[0],sm[1]-hm[1])

def score_landmarks(pose, landmarks):
    """landmarks: list of dicts x/y or None. Returns protocol metrics."""
    if not landmarks:
        return {"detected":False}
    errs={}
    for name,idx in zip(GT_NAMES,GT_IDX):
        lm=landmarks[idx]
        errs[name]=math.hypot(lm["x"]-pose[name][0],lm["y"]-pose[name][1])
    vals=np.array(list(errs.values())); tl=torso_len(pose)
    return {"detected":True,"mpjpe_norm":float(vals.mean()),
      "mpjpe_over_torso":float(vals.mean()/tl),
      "pck_0.2_torso":float(np.mean(vals<=0.2*tl)),
      "pck_0.5_torso":float(np.mean(vals<=0.5*tl)),
      "max_err_norm":float(vals.max()),
      "per_joint_err":{k:float(v) for k,v in errs.items()}}

# ---- predictors (protocol section 3) ----
def kalman_cv_series(series,q=1e-4,r=1e-2):
    """One-step predictions for t>=2, per-coordinate CV Kalman.
    series (T,D). State [pos,vel] per coord, init first two points."""
    T,D=series.shape; preds=np.zeros_like(series)
    x=series[1].copy(); v=series[1]-series[0]
    P=np.tile(np.eye(2),(D,1,1))*r
    F=np.array([[1.,1.],[0.,1.]]); Q=q*np.array([[.25,.5],[.5,1.]]); H=np.array([1.,0.])
    for t in range(2,T):
        # predict t from filtered t-1
        preds[t]=x+v
        # update with observation series[t] for next step, via predict-update
        xp=x+v; Pp=F@P@F.T+Q
        S=Pp[:,0,0]+r; K=Pp[:,:,0]/S[:,None]
        innov=series[t]-xp
        x=xp+K[:,0]*innov; v=v+K[:,1]*innov
        P=Pp-K[:,:,None]*(H@Pp)[:,None,:]
    return preds

def ridge_small_fit(series_train,lam=1.0):
    """Pooled dx = a*v + b*a_prev over all coords. Returns (a,b)."""
    # predict dx at t (t>=2): v = x[t-1]-x[t-2], a = v - v_prev
    X=[];Y=[]
    for t in range(2,len(series_train)):
        vt=series_train[t-1]-series_train[t-2]
        at=vt-(series_train[t-2]-series_train[t-3]) if t>=3 else np.zeros_like(vt)
        X.append(np.stack([vt,at],axis=1)); Y.append(series_train[t]-series_train[t-1])
    X=np.concatenate(X); Y=np.concatenate(Y)
    w=np.linalg.solve(X.T@X+lam*np.eye(2),X.T@Y)
    return float(w[0]),float(w[1])

def predict_all(series,split):
    """MSE per method on t in [max(split,4),T). series (T,D)."""
    from ..real_motion.run_experiment import design,ridge_fit
    T=len(series); idx=list(range(max(split,4),T))
    kal=kalman_cv_series(series)
    a,b=ridge_small_fit(series[:split])
    X,Y=design(series[:split]); W=ridge_fit(X,Y)
    def mse(pred_fn):
        return float(np.mean([np.mean((pred_fn(t)-series[t])**2) for t in idx]))
    out={}
    out["persistence"]=mse(lambda t:series[t-1])
    out["linear"]=mse(lambda t:2*series[t-1]-series[t-2])
    out["accel_damped"]=mse(lambda t:series[t-1]+(series[t-1]-series[t-2])
        +0.25*((series[t-1]-series[t-2])-(series[t-2]-series[t-3])))
    out["kalman_cv"]=mse(lambda t:kal[t])
    out["ridge_small"]=mse(lambda t:series[t-1]+a*(series[t-1]-series[t-2])
        +b*((series[t-1]-series[t-2])-(series[t-2]-series[t-3])))
    out["ridge_large"]=mse(lambda t:np.concatenate([[1.],series[t-4:t].ravel()])@W)
    return out,{"ridge_small_params":2,"ridge_small_ab":[a,b],
                "ridge_large_params":int(W.size),"split":split,"n_test":len(idx)}

# ---- filters (protocol section 6) ----
def ema(series,alpha=0.5):
    out=np.zeros_like(series,dtype=float); out[0]=series[0]
    for t in range(1,len(series)): out[t]=alpha*series[t]+(1-alpha)*out[t-1]
    return out

def _alpha(cutoff,fps):
    tau=1/(2*math.pi*cutoff); te=1/fps; return 1/(1+tau/te)

def one_euro(series,fps=24,mincutoff=1.0,beta=0.05,dcutoff=1.0):
    x=np.asarray(series,float); out=np.zeros_like(x); dx=np.zeros_like(x)
    out[0]=x[0]
    for t in range(1,len(x)):
        d=(x[t]-out[t-1])*fps
        ad=_alpha(dcutoff,fps); dx[t]=ad*d+(1-ad)*dx[t-1]
        cutoff=mincutoff+beta*np.abs(dx[t])
        a=np.array([_alpha(c,fps) for c in cutoff]) if np.ndim(cutoff) else _alpha(cutoff,fps)
        out[t]=a*x[t]+(1-a)*out[t-1]
    return out

def kalman_filter(series,q=1e-6,r=1e-4):
    """Filtered (not predicted) CV Kalman estimates."""
    T,D=series.shape; out=np.zeros_like(series,dtype=float)
    x=series[0].astype(float).copy(); v=np.zeros(D)
    P=np.tile(np.eye(2),(D,1,1))*r
    F=np.array([[1.,1.],[0.,1.]]); Q=q*np.array([[.25,.5],[.5,1.]]); H=np.array([1.,0.])
    out[0]=x
    for t in range(1,T):
        xp=x+v; Pp=F@P@F.T+Q; S=Pp[:,0,0]+r; K=Pp[:,:,0]/S[:,None]
        innov=series[t]-xp; x=xp+K[:,0]*innov; v=v+K[:,1]*innov
        P=Pp-K[:,:,None]*(H@Pp)[:,None,:]; out[t]=x
    return out

def jitter(series):
    if len(series)<3: return 0.0
    return float(np.mean(np.abs(np.diff(series,axis=0,n=2))))

def lag_x(gt,est,max_shift=5):
    best=(None,-1e18)
    g=gt[:,0]-gt[:,0].mean(); e=est[:,0]-est[:,0].mean()
    for s in range(-max_shift,max_shift+1):
        if s>=0: a,b=g[s:],e[:len(e)-s] if s else e
        else: a,b=g[:s],e[-s:]
        c=float(np.dot(a,b))
        if c>best[1]: best=(s,c)
    return best[0]

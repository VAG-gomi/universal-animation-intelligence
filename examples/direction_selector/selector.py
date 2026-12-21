"""Direction selector: dynamics only. No grader imports, no labels."""
import numpy as np
WORDS=["bow-arrive","bow-return","wave-while-walking","walk-gait","crouch-down","raise-right-arm","jump","crouch-up"]
def slope(y): return float(np.polyfit(np.arange(len(y))/15.0,y,1)[0])
def feats(pos,root,ground):
    # pos root-relative [15,17,3], root [15,3] height units
    ank_abs=pos[:,[13,16],1]+root[:,None,1]
    flight=float(np.mean(np.min(ank_abs,axis=1)>ground+0.02))
    ds=float(np.mean(np.max(ank_abs,axis=1)<=ground+0.02))
    speed=float(np.median(np.linalg.norm(np.diff(root[:,[0,2]],axis=0),axis=1))*15)
    d=pos[:,13,1]-pos[:,16,1]; d=d-d.mean(); s=np.sign(d); s=s[s!=0]
    cad=float((np.diff(s)!=0).sum()/ (14/15)) if len(s)>1 else 0.0
    vl=np.diff(pos[:,13,1]); vr=np.diff(pos[:,16,1])
    phase=float(-np.corrcoef(vl,vr)[0,1]) if vl.std()>1e-9 and vr.std()>1e-9 else 0.0
    def flex(hip,knee,ank):
        a=pos[:,hip]-pos[:,knee]; b=pos[:,ank]-pos[:,knee]
        c=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-9)
        return 180-np.degrees(np.arccos(np.clip(c,-1,1)))
    knee=(flex(11,12,13)+flex(14,15,16))/2
    torso=pos[:,2]-pos[:,0]
    pitch=np.degrees(np.arctan2(np.hypot(torso[:,0],torso[:,2]),torso[:,1]))
    hip_axis=pos[:,14]-pos[:,11]; hip_axis[:,1]=0
    hip_axis=hip_axis/(np.linalg.norm(hip_axis,axis=1,keepdims=True)+1e-9)
    osc=0
    for w,sh in [(7,5),(10,8)]:
        lat=np.sum((pos[:,w]-pos[:,sh])*hip_axis,axis=1); lat=lat-lat.mean()
        ss=np.sign(lat); ss=ss[ss!=0]; osc=max(osc,int((np.diff(ss)!=0).sum()) if len(ss)>1 else 0)
    def spd(j): return float(np.linalg.norm(np.diff(pos[:,j],axis=0),axis=1).mean()*15)
    return dict(root_speed=speed,flight_frac=flight,double_support_frac=ds,cadence=cad,
      ankle_phase=phase,root_y_slope=slope(root[:,1]),knee_flex_slope=slope(knee),
      torso_pitch_slope=slope(pitch),head_y_slope=slope(pos[:,4,1]),chest_y_slope=slope(pos[:,2,1]),
      wrist_osc=float(osc),rwrist_h_slope=slope(pos[:,10,1]-pos[:,8,1]),
      wrist_h_slope=max(slope(pos[:,7,1]-pos[:,5,1]),slope(pos[:,10,1]-pos[:,8,1])),
      ankle_h_slope=slope(np.min(ank_abs,axis=1)),ankle_speed=(spd(13)+spd(16))/2,
      wrist_speed=max(spd(7),spd(10)))
# margins: (value, scale) positive = gate satisfied direction
def margins(w,f):
    if w=="walk-gait": return [(1/14-f['flight_frac'],1/14),(1.25-f['root_speed'],0.5),(2.4-f['cadence'],0.8),(f['ankle_phase']-0.3,0.5),(f['root_speed']-0.15,0.5)]
    if w=="crouch-down": return [(-0.05-f['root_y_slope'],0.05),(f['knee_flex_slope']-10,10),(0.6-f['ankle_speed'],0.3)]
    if w=="crouch-up": return [(f['root_y_slope']-0.05,0.05),(-10-f['knee_flex_slope'],10),(0.6-f['ankle_speed'],0.3)]
    if w=="bow-arrive": return [(f['torso_pitch_slope']-8,8),(-f['head_y_slope'],0.05),(0.3-f['ankle_speed'],0.3)]
    if w=="bow-return": return [(-8-f['torso_pitch_slope'],8),(f['head_y_slope'],0.05),(0.3-f['ankle_speed'],0.3)]
    if w=="wave-while-walking": return [(f['wrist_osc']-2,1),(1/14-f['flight_frac'],1/14),(1.25-f['root_speed'],0.5),(f['root_speed']-0.15,0.5)]
    if w=="raise-right-arm": return [(f['rwrist_h_slope']-0.10,0.10),(0.6-f['ankle_speed'],0.3)]
    if w=="jump": return [(f['flight_frac']-2/14,1/14)]
    raise KeyError(w)
def score(w,f): return float(min(min(m/s,1.0) for m,s in margins(w,f)))
def gate(w,f): return all(m>0 for m,s in margins(w,f))

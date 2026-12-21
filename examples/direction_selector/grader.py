"""Independent grader: level contrasts only. No selector imports, no slopes."""
import numpy as np
JOINTS=['hips','spine','chest','neck','head','l_shoulder','l_elbow','l_wrist','r_shoulder','r_elbow','r_wrist','l_hip','l_knee','l_ankle','r_hip','r_knee','r_ankle']
def _flex(pos,hip,knee,ank):
    a=pos[:,hip]-pos[:,knee]; b=pos[:,ank]-pos[:,knee]
    c=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-9)
    return 180-np.degrees(np.arccos(np.clip(c,-1,1)))
def levels(pos,root):
    first=slice(0,5); last=slice(10,15)
    med=lambda y,s: float(np.median(y[s]))
    knee=(_flex(pos,11,12,13)+_flex(pos,14,15,16))/2
    torso=pos[:,2]-pos[:,0]
    pitch=np.degrees(np.arctan2(np.hypot(torso[:,0],torso[:,2]),torso[:,1]))
    rw=pos[:,10,1]-pos[:,8,1]
    wrist_max=np.maximum(pos[:,7,1]-pos[:,5,1],pos[:,10,1]-pos[:,8,1])
    exc=lambda js: float(np.mean([np.linalg.norm(pos[-1,j]-pos[0,j])+np.std(pos[:,j]) for j in js]))
    return dict(root_level_delta=med(root[:,1],last)-med(root[:,1],first),
      knee_flex_level_delta=med(knee,last)-med(knee,first),
      pitch_level_delta=med(pitch,last)-med(pitch,first),pitch_level_last=med(pitch,last),
      head_level_delta=med(pos[:,4,1],last)-med(pos[:,4,1],first),
      head_level_last=med(pos[:,4,1],last),
      rwrist_level_delta=med(rw,last)-med(rw,first),rwrist_level_last=med(rw,last),
      wrist_level_max_last=med(wrist_max,last),
      leg_motion=exc([11,12,13,14,15,16]),arm_motion=exc([5,6,7,8,9,10]),
      ankle_level_delta=med(np.min(pos[:,[13,16],1]+root[:,None,1],axis=1),last)-med(np.min(pos[:,[13,16],1]+root[:,None,1],axis=1),first))
def check(word,pos,root,packet):
    # packet serving/forbidden read (grep audit): ratio uses those joint names
    serving=[JOINTS.index(j) for j in packet.get('serving',[]) if j in JOINTS]
    forbidden=[JOINTS.index(j) for j in packet.get('forbidden',[]) if j in JOINTS]
    exc=lambda js: float(np.mean([np.std(pos[:,j]) for j in js])) if js else 0.0
    ratio=exc(serving)/(exc(forbidden)+1e-9) if forbidden else 1.0
    L=levels(pos,root); L['serving_forbidden_ratio']=ratio
    if word=="crouch-down": ok=L['root_level_delta']<=-0.04 and L['knee_flex_level_delta']>=10 and L['head_level_last']>=-0.10
    elif word=="crouch-up": ok=L['root_level_delta']>=0.04 and L['knee_flex_level_delta']<=-10
    elif word=="bow-arrive": ok=L['pitch_level_delta']>=8 and L['head_level_delta']<0 and L['pitch_level_last']<=80
    elif word=="bow-return": ok=L['pitch_level_delta']<=-8 and L['head_level_delta']>0
    elif word=="raise-right-arm": ok=L['rwrist_level_delta']>=0.10 and L['rwrist_level_last']>0
    elif word=="wave-while-walking": ok=L['wrist_level_max_last']>0 and ratio>=1
    elif word=="walk-gait": ok=L['leg_motion']/(L['arm_motion']+1e-9)>=1 and abs(L['root_level_delta'])<=0.06
    elif word=="jump": ok=abs(L['ankle_level_delta'])<=0.12
    else: ok=False
    return bool(ok),{k:round(float(v),4) for k,v in L.items()}

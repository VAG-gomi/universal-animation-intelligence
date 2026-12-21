"""Independent end-check measurer. Imports nothing from selector."""
import numpy as np
def end_feats(a):
    a=np.asarray(a,float); exc=np.linalg.norm(np.diff(a,axis=0),axis=2).sum(0)
    horiz=np.sqrt(a[:,:,0]**2+a[:,:,2]**2)
    def osc(j):
        v=a[:,j,0]-a[:,j,0].mean(); w=a[:,j,2]-a[:,j,2].mean()
        u=v if v.std()>=w.std() else w; s=np.sign(u); s=s[s!=0]
        return int((np.diff(s)!=0).sum()) if len(s)>1 else 0
    return dict(head_y_disp=float(a[-1,4,1]-a[0,4,1]),chest_y_disp=float(a[-1,2,1]-a[0,2,1]),
      head_horiz_disp=float(horiz[-1,4]-horiz[0,4]),head_y_end=float(a[-1,4,1]),
      head_y_mean=float(a[:,4,1].mean()),head_exc=float(exc[4]),
      ankle_exc=float(exc[[13,16]].mean()),ankle_exc_min=float(exc[[13,16]].min()),
      wrist_exc_max=float(exc[[7,10]].max()),
      r_wrist_y_rel_mean=float((a[:,10,1]-a[:,8,1]).mean()),
      r_wrist_y_rel_max=float((a[:,10,1]-a[:,8,1]).max()),
      l_wrist_y_rel_max=float((a[:,7,1]-a[:,5,1]).max()),
      wrist_y_rel_max=float(max((a[:,10,1]-a[:,8,1]).max(),(a[:,7,1]-a[:,5,1]).max())),
      r_wrist_sh_dist=float(np.linalg.norm(a[:,10]-a[:,8],axis=1).mean()),
      ankle_y_rise=float(min(a[:,13,1].max()-a[0,13,1],a[:,16,1].max()-a[0,16,1])),
      ankle_y_disp=float(np.abs(a[-1,[13,16],1]-a[0,[13,16],1]).mean()),
      total_exc=float(exc.mean()),osc_r=osc(10),osc_l=osc(7),osc_max=max(osc(10),osc(7)),
      knee_y_mean=float(a[:,[12,15],1].mean()))
def check(a,preds):
    f=end_feats(a); rows=[]
    for feat,op,thr in preds:
        v=f[feat]; rows.append(dict(feature=feat,op=op,threshold=thr,value=round(v,4),passed=bool(v>=thr if op=='>=' else v<=thr)))
    return all(r['passed'] for r in rows),rows

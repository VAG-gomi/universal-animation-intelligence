"""Supplementary delta-motion arm (disclosed amendment). Predict change, not position."""
import json, os, numpy as np
from learn import load, ridge_fit, ridge_pred, windows, train_jepa, jepa_pred, CLIPS, ROOT
def delta_windows(X,h):
    Xw,Yw,idx=windows(X,h); last=np.array([X[t] for t in idx])
    return Xw,Yw-last,idx,last
def run():
    data,_=load(); out={'loco_delta':{},'within_frame_holdout_delta':{}}
    for h in [1,4,8,15]:
        agg={m:[] for m in ['persistence','linear','ridge','jepa']}
        aggw={m:[] for m in agg}
        for test in CLIPS:
            tr=[c for c in CLIPS if c!=test]
            mu=np.vstack([data[c]['X'] for c in tr]).mean(0); sd=np.vstack([data[c]['X'] for c in tr]).std(0)+1e-9
            Z={c:(data[c]['X']-mu)/sd for c in CLIPS}
            # JEPA on delta: train_jepa expects series; give cumulative? Instead train on
            # velocity series V[t]=Z[t]-Z[t-1], predict V[t+h], integrate approx delta=h*Vpred
            V={c:np.vstack([np.zeros((1,Z[c].shape[1])),np.diff(Z[c],axis=0)]) for c in CLIPS}
            Xtr=np.vstack([delta_windows(Z[c],h)[0] for c in tr]); Dtr=np.vstack([delta_windows(Z[c],h)[1] for c in tr])
            Xte,Dte,idx,last=delta_windows(Z[test],h)
            W=ridge_fit(Xtr,Dtr,10.0)
            enc,pred,dec,info=train_jepa([V[c] for c in tr],h,epochs=200)
            vp,vidx=jepa_pred(enc,pred,dec,V[test],h)
            # align vidx with idx (both start 3)
            jdelta=h*vp[:len(idx)]
            preds={'persistence':np.zeros_like(Dte),
                   'linear':np.array([h*(Z[test][t]-Z[test][t-1]) for t in idx]),
                   'ridge':ridge_pred(W,Xte),'jepa':jdelta}
            for m,p in preds.items(): agg[m].append(float(np.mean((p-Dte)**2)))
            # within-clip frame holdout: train all clips truncated <96, test clip frames >=96
            Xtr2=[];Dtr2=[]
            for c in CLIPS:
                x,d,ii,_=delta_windows(Z[c],h); keep=[i for i,t in enumerate(ii) if t<96-h]
                Xtr2.append(x[keep]); Dtr2.append(d[keep])
            W2=ridge_fit(np.vstack(Xtr2),np.vstack(Dtr2),10.0)
            keep=[i for i,t in enumerate(idx) if t>=96]
            if keep:
                pw={'persistence':np.zeros_like(Dte[keep]),'linear':preds['linear'][keep],
                    'ridge':ridge_pred(W2,Xte[keep]),'jepa':jdelta[keep]}
                for m,p in pw.items(): aggw[m].append(float(np.mean((p-Dte[keep])**2)))
        out['loco_delta'][str(h)]={m:round(float(np.mean(v)),5) for m,v in agg.items()}
        out['within_frame_holdout_delta'][str(h)]={m:round(float(np.mean(v)),5) for m,v in aggw.items()}
    json.dump(out,open(f'{ROOT}/examples/race12/results_delta.json','w'),indent=1)
    print(json.dumps(out,indent=1)); return out
if __name__=='__main__': run()

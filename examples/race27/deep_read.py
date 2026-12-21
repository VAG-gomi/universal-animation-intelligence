import subprocess, numpy as np, json
def load(p,w):
    raw=subprocess.check_output(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','rgb24','-'])
    return np.frombuffer(raw,np.uint8).reshape(-1,480,w,3).astype(np.int16)
v2=load('~/workspace/uai/examples/race27/actual_vs_learned_helper_K480_idle.mp4',960)
act,help_=v2[:,:,:480],v2[:,:,480:]
v1=load('~/workspace/uai/examples/race27/actual_vs_main_vs_helper_idle.mp4',1440)
act1,main320,help320=v1[:,:,:480],v1[:,:,480:960],v1[:,:,960:]
def stats(a,b,name):
    d=np.abs(a-b); per=d.mean(axis=(1,2,3))
    sp_a=np.abs(np.diff(a.astype(float),axis=0)).mean(axis=(1,2,3)); sp_b=np.abs(np.diff(b.astype(float),axis=0)).mean(axis=(1,2,3))
    regions={'face_box':(slice(70,215),slice(185,325)),'hair_top':(slice(0,170),slice(140,390)),'cardigan':(slice(215,465),slice(70,435)),'skirt_bottom':(slice(425,480),slice(0,260)),'left_bg':(slice(0,480),slice(0,70)),'right_bg':(slice(0,480),slice(435,480))}
    out={'name':name,'mae':round(float(d.mean()),4),'mae_rgb':[round(float(x),3) for x in d.mean(axis=(0,1,2))],
    'exact_all3_pct':round(float((d.max(axis=3)==0).mean()*100),2),'le1_pct':round(float((d<=1).mean()*100),2),'le2_pct':round(float((d<=2).mean()*100),2),
    'gt5_pct':round(float((d>5).mean()*100),3),'gt10_pct':round(float((d>10).mean()*100),3),'max':int(d.max()),
    'p95':float(np.percentile(d,95)),'p99':float(np.percentile(d,99)),'p999':float(np.percentile(d,99.9)),
    'per_panel_mae':{'first':round(float(per[0]),3),'mid30':round(float(per[29]),3),'last':round(float(per[-1]),3),'min':round(float(per.min()),3),'min_panel':int(per.argmin()+1),'max':round(float(per.max()),3),'max_panel':int(per.argmax()+1),'mean_first10':round(float(per[:10].mean()),3),'mean_mid10':round(float(per[25:35].mean()),3),'mean_last10':round(float(per[-10:].mean()),3)},
    'spacing':{'actual_median':round(float(np.median(sp_a)),3),'replica_median':round(float(np.median(sp_b)),3),'corr':round(float(np.corrcoef(sp_a,sp_b)[0,1]),4),'mean_abs_err':round(float(np.abs(sp_a-sp_b).mean()),4)},
    'regions_mae':{k:round(float(d[:,ys,xs].mean()),3) for k,(ys,xs) in regions.items()}}
    def proxies(x):
        r,g,bl=x[...,0],x[...,1],x[...,2]
        return {'blush_px':((r>200)&(g>110)&(g<190)&(bl>110)&(r-g>45)).sum(axis=(1,2)),
                'dark_hair_px':((r<70)&(g<70)&(bl<90)).sum(axis=(1,2)),
                'beige_px':((r>170)&(g>135)&(bl>95)&(r>bl+25)).sum(axis=(1,2))}
    pa,pb=proxies(a),proxies(b)
    out['identity_proxies']={k:{'actual_mean':int(pa[k].mean()),'replica_mean':int(pb[k].mean()),'corr':round(float(np.corrcoef(pa[k],pb[k])[0,1]),4) if pa[k].std()>0 else None} for k in pa}
    idx=np.unravel_index(d.max(),d.shape); out['max_at_panel_y_x_ch']=[int(idx[0]+1),int(idx[1]),int(idx[2]),int(idx[3])]
    return out
res=[stats(act,help_,'video2_main+helperK480_vs_actual_mp4'),stats(act1,main320,'video1_mainK320_vs_actual_mp4'),stats(act1,help320,'video1_main+helperK320_vs_actual_mp4')]
print(json.dumps(res,indent=1))
json.dump(res,open('~/workspace/uai/examples/race27/deep_read_video2.json','w'),indent=1)

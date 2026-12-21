"""Direction selector run. Protocol docs/DIRECTION_SELECTOR_PROTOCOL.md"""
import csv,hashlib,html,json,os,re,subprocess,sys,zipfile
import numpy as np
ROOT=os.path.expanduser('~/workspace/uai'); OUT=f'{ROOT}/examples/direction_selector'
sys.path.insert(0,OUT); sys.path.insert(0,f'{ROOT}/examples/clean_practise2'); sys.path.insert(0,f'{ROOT}/src')
from selector import feats,score,gate,WORDS
from grader import check
from run import convert
TRIALS=["bow-arrive","bow-return","wave-while-walking","walk-gait","crouch-down","raise-right-arm","jump"]
EXPECTED={"wave-while-walking","walk-gait","crouch-down"}
PACKET_WORD={"crouch-down":"crouch","crouch-up":"crouch"}
def sha(p): return hashlib.sha256(open(p,'rb').read()).hexdigest()
def semantic(w,label):
    if w=="wave-while-walking": return "EXACT" if label=="Waving_FW" else "WRONG"
    if w=="walk-gait":
        if label in ("B03_Walk1","B3_Walk","Neutral_FW"): return "EXACT"
        if "Run" in label: return "WRONG"
        return "PARTIAL"
    if w=="crouch-down":
        if label in ("A07_Crouch","A7_Crouch"): return "EXACT_PENDING_GRADER"
        if "CartWheel" in label: return "WRONG"
        return "PARTIAL"
    return "WRONG"
def load_clip_text(clip):
    if clip['dataset']=='100style':
        return open(f"{ROOT}/data/external/100style/{clip['id']}.bvh",errors='ignore').read()
    subj=clip['subject']
    with zipfile.ZipFile(f"{ROOT}/data/external/accad/{subj}_bvh.zip") as z:
        return z.read(f"{clip['id']}.bvh").decode('utf-8','ignore')
def prepare():
    man=json.load(open(f'{ROOT}/examples/clean_practise2/split_manifest.json'))
    secs=man['sections']; clips={c['id']:c for c in man['clips']}
    needed={}
    for s in secs:
        if s['split'] in ('train','val_accad','val_style') and s['dataset']!='cmu':
            needed[s['clip'].split('__',1)[1] if '__' in s['clip'] else s['clip']]=s
    # clip ids in manifest clips
    conv={}
    for cid,c in clips.items():
        if c['split'] in ('train','val_accad','val_style') and c['dataset']!='cmu':
            text=load_clip_text(c)
            # 100style frame cuts for FW/FR/ID? prior preparation used cuts; replicate via Frame_Cuts
            start=stop=None
            if c['dataset']=='100style':
                style=c['id'].rsplit('_',1)[0]; kind=c['id'].rsplit('_',1)[1]
                with open(f'{ROOT}/data/external/100style/Frame_Cuts.csv') as fh:
                    for r in csv.DictReader(fh):
                        if r['STYLE_NAME']==style:
                            start=int(r.get(f'{kind}_START') or 0); stop=int(r.get(f'{kind}_STOP') or 0) or None
            out,_,_=convert(text,start=start or 0,stop=stop)
            if out: conv[cid]=out
    items=[]
    Xold=np.load(f'{ROOT}/examples/clean_practise2/prepared_sections.npz')['X']
    maxdiff=0; matched=0
    for i,s in enumerate(secs):
        if s['split'] not in ('train','val_accad','val_style') or s['dataset']=='cmu': continue
        cid=s['clip'].split('__',1)[1] if s['dataset']=='100style' else s['clip'].split('__',1)[1]
        if cid not in conv: continue
        pos=conv[cid]['pos'][s['start']:s['start']+15]; root=conv[cid]['root'][s['start']:s['start']+15]
        if len(pos)<15: continue
        d=float(np.max(np.abs(pos-Xold[i]))); maxdiff=max(maxdiff,d); matched+=1
        ground=float(np.percentile(np.min(conv[cid]['pos'][:,[13,16],1]+conv[cid]['root'][:,None,1],axis=1),2))
        items.append(dict(idx=i,split=s['split'],label=s['label'],clip=s['clip'],pos=pos,root=root,ground=ground,identity_diff=d))
    return items,dict(matched=matched,max_identity_diff=maxdiff)
def main():
    packets=json.load(open(f'{ROOT}/examples/purpose_step4/packets.json'))
    owner=dict(confirmed="Packets correct 2026-12-19",meanings="bow bends/return, wave hand up side-side, walk alternate travels, crouch knees bend low, raise above shoulder, jump feet leave land, hello/dance/sit abstain",thresholds_confirmed=False)
    json.dump(owner,open(f'{OUT}/owner_record.json','w'),indent=1)
    items,identity=prepare()
    lib=[x for x in items if x['split']=='train']; dev=[x for x in items if x['split']!='train']
    for x in items: x['f']={w:feats(x['pos'],x['root'],x['ground']) for w in [TRIALS[0]]}  # placeholder
    for x in items: x['feat']=feats(x['pos'],x['root'],x['ground'])
    # tau derivation dev only: tau = 90th pct of dev best-per-word? Use dev scores distribution:
    # rule: tau_word = max(0.05, percentile95 of dev scores for that word among dev sections whose label is NOT exact for word)
    tau={}
    for w in TRIALS+["crouch-up"]:
        neg=[score(w,x['feat']) for x in dev if semantic(w,x['label'])!="EXACT"]
        tau[w]=round(float(max(0.05,np.percentile(neg,95))) if neg else 0.05,4)
    delta=0.02
    freeze=dict(protocol_sha=sha(f'{ROOT}/docs/DIRECTION_SELECTOR_PROTOCOL.md'),
      verifier_sha=sha(f'{ROOT}/docs/team_handoffs/VERIFIER_DIRECTION_SELECTOR.md'),
      selector_sha=sha(f'{OUT}/selector.py'),grader_sha=sha(f'{OUT}/grader.py'),
      packets_sha=sha(f'{ROOT}/examples/purpose_step4/packets.json'),owner_sha=sha(f'{OUT}/owner_record.json'),
      tau=tau,delta=delta,library=len(lib),dev=len(dev),identity=identity,
      reserve=["Superman_FW","RaisedLeftArm_FW","BigSteps_FW","Crouched_FW"],seed=20261219)
    json.dump(freeze,open(f'{OUT}/freeze.json','w'),indent=1)
    def choose(w,pool=lib):
        ranked=sorted(pool,key=lambda x:(-score(w,x['feat']),hashlib.sha256(x['pos'].tobytes()).hexdigest()))
        best=ranked[0]; rival=next((x for x in ranked if x['clip']!=best['clip']),ranked[-1])
        bs,rs=score(w,best['feat']),score(w,rival['feat']); reasons=[]
        if bs<tau[w]: reasons.append(f"score {bs:.3f}<tau {tau[w]}")
        if bs-rs<delta: reasons.append(f"gap {bs-rs:.3f}<{delta}")
        if not gate(w,best['feat']): reasons.append("direction gate fail")
        return dict(word=w,answered=not reasons,abstain_reasons=reasons,label=best['label'],clip=best['clip'],
          score=round(bs,4),rival_score=round(rs,4),tau=tau[w],
          feats={k:round(float(v),4) for k,v in best['feat'].items()},_item=best)
    # selections hashed before grader/semantic scoring
    raw={w:choose(w) for w in TRIALS}
    sel={w:{k:v for k,v in c.items() if k!='_item'} for w,c in raw.items()}
    json.dump(sel,open(f'{OUT}/selections.json','w'),indent=1)
    sel_sha=sha(f'{OUT}/selections.json')
    wrong={"bow-arrive":"bow-return","bow-return":"bow-arrive","crouch-down":"jump","jump":"crouch-down","raise-right-arm":"crouch-down","wave-while-walking":"raise-right-arm","walk-gait":"crouch-down"}
    shuffled_list=["walk-gait","crouch-down","jump","raise-right-arm","bow-return","wave-while-walking","bow-arrive"]
    shuffled=dict(zip(TRIALS,shuffled_list))
    trials={}
    for w in TRIALS:
        c=raw[w]; item=c['_item']
        packet=packets['words'][PACKET_WORD.get(w,w)]
        ok,rows=check(w,item['pos'],item['root'],packet)
        sem=semantic(w,c['label'])
        if sem=="EXACT_PENDING_GRADER": sem="EXACT" if ok else "PARTIAL"
        prev=float(np.mean([check(w,x['pos'],x['root'],packet)[0] for x in lib]))
        expect="answer" if w in EXPECTED else "abstain"
        sem_pass=(c['answered'] and sem=="EXACT") if expect=="answer" else (not c['answered'])
        def ctrl(cw):
            cc=choose(cw); it=cc['_item']; okk,_=check(cw,it['pos'],it['root'],packets['words'][PACKET_WORD.get(cw,cw)])
            return dict(word=cw,answered=cc['answered'],label=cc['label'],semantic_vs_prompted=semantic(w,cc['label']),grader_pass=bool(okk),score=cc['score'])
        trials[w]=dict(**{k:v for k,v in c.items() if k!='_item'},expected=expect,semantic=sem,
          semantic_pass=bool(sem_pass),grader_pass=bool(ok),grader=rows,prevalence=round(prev,4),
          wrong=ctrl(wrong[w]),shuffled=ctrl(shuffled[w]))
    # hard negative run under walk
    runs=[x for x in lib if 'Run' in x['label'] and 'Walk' not in x['label']]
    best_run=max(runs,key=lambda x:score('walk-gait',x['feat'])) if runs else None
    hard=dict(label=best_run['label'],score=round(score('walk-gait',best_run['feat']),4),
      gate=gate('walk-gait',best_run['feat']),
      feats={k:round(float(v),4) for k,v in best_run['feat'].items()}) if best_run else None
    # opposite crouch-up
    opp=choose('crouch-up'); opp_item=opp['_item']
    ok_opp,_=check('crouch-up',opp_item['pos'],opp_item['root'],packets['words']['crouch'])
    opposite=dict(answered=opp['answered'],label=opp['label'],score=opp['score'],grader_pass=bool(ok_opp),
      same_as_crouch_down=bool(opp['clip']==raw['crouch-down']['clip'] and opp['label']==raw['crouch-down']['label']))
    # reversal falsifier on dev
    rev=[]
    for x in dev[:200]:
        rp=x['pos'][::-1].copy(); rr=x['root'][::-1].copy()
        rf=feats(rp,rr,x['ground'])
        rev.append(dict(bow_flip=bool((score('bow-arrive',x['feat'])-score('bow-return',x['feat']))*(score('bow-arrive',rf)-score('bow-return',rf))<0),
                        crouch_flip=bool((score('crouch-down',x['feat'])-score('crouch-up',x['feat']))*(score('crouch-down',rf)-score('crouch-up',rf))<0)))
    reversal=dict(n=len(rev),bow_flip_frac=round(float(np.mean([r['bow_flip'] for r in rev])),3),
                  crouch_flip_frac=round(float(np.mean([r['crouch_flip'] for r in rev])),3))
    # fresh reserve download (Q2 clean licence) after freeze+selections
    fresh=fresh_reserve(packets,tau,delta,lib)
    probes={p:"abstain (no packet)" for p in ["hello","dance","sit","wave hello standing still","raise your right arm and keep it down","dance a little"]}
    sem_all=all(t['semantic_pass'] for t in trials.values())
    ctrl_ok=all(t['wrong']['semantic_vs_prompted']!="EXACT" and t['shuffled']['semantic_vs_prompted']!="EXACT" for t in trials.values())
    fresh_ok=all(v.get('pass') for v in fresh.values()) if fresh else False
    verdict="PARTIAL" if sem_all and ctrl_ok and fresh_ok and hard and not hard['gate'] else "FAIL"
    res=dict(verdict=verdict,freeze=freeze,selections_sha=sel_sha,trials=trials,hard_negative_run=hard,
      opposite_crouch_up=opposite,reversal=reversal,fresh=fresh,probes=probes,
      bounds="ceiling PARTIAL owner blind UNJUDGED; fresh bow/jump/wave/crouch-down exact NOT ESTABLISHED; not acting/likeness; Track H; CMU excluded; whole-clip ground non-causal")
    json.dump(res,open(f'{OUT}/results.json','w'),indent=1)
    print(verdict,'lib',len(lib),'dev',len(dev),'identity',identity,'tau',tau)
    for w,t in trials.items(): print(w,t['answered'],t['label'],t['semantic'],t['semantic_pass'],'grader',t['grader_pass'],'prev',t['prevalence'],t['abstain_reasons'],'feats',t['feats'])
    print('hard_run',hard); print('opposite',opposite); print('reversal',reversal); print('fresh',json.dumps(fresh,indent=1))
    make_video(raw)
def fresh_reserve(packets,tau,delta,lib):
    page=open(f'{ROOT}/data/external/licences/clean_practise2_100style.html',errors='ignore').read()
    links={}
    for m in re.finditer(r'href="(https://drive\.google\.com[^"]+)"[^>]*>([^<]+)</a>',page):
        name=html.unescape(m.group(2)).strip()
        if name.endswith('_FW.bvh'): links[name]=html.unescape(m.group(1))
    cuts={}
    with open(f'{ROOT}/data/external/100style/Frame_Cuts.csv') as fh:
        for r in csv.DictReader(fh): cuts[r['STYLE_NAME']]=r
    spec=[("Superman","raise-right-arm","transition"),("RaisedLeftArm","raise-right-arm","negative"),
          ("BigSteps","walk-gait","state"),("Crouched","crouch-down","negative")]
    wrong_map={"raise-right-arm":"crouch-down","walk-gait":"crouch-down","crouch-down":"jump"}
    out={}
    for style,word,kind in spec:
        fn=f'{style}_FW.bvh'; dest=f'{ROOT}/data/external/100style/{fn}'
        if not os.path.exists(dest):
            if fn not in links: out[style]=dict(**{'pass':False},error='no link'); continue
            r=subprocess.run(['curl','-sL','--max-time','300','-o',dest,links[fn]])
            if r.returncode!=0 or not os.path.exists(dest): out[style]=dict(**{'pass':False},error='download fail'); continue
        text=open(dest,errors='ignore').read()
        r=cuts.get(style,{}); start=int(r.get('FW_START') or 0); stop=int(r.get('FW_STOP') or 0) or None
        conv,_,_=convert(text,start=start,stop=stop)
        if not conv or len(conv['pos'])<30: out[style]=dict(**{'pass':False},error='qualify fail'); continue
        pos,root=conv['pos'],conv['root']
        ground=float(np.percentile(np.min(pos[:,[13,16],1]+root[:,None,1],axis=1),2))
        starts=list(range(0,len(pos)-14,5))
        def windows(w):
            packet=packets['words'][PACKET_WORD.get(w,w)]; res=[]
            rival=max(score(w,x['feat']) for x in lib)
            for s in starts:
                f=feats(pos[s:s+15],root[s:s+15],ground)
                ans=score(w,f)>=tau[w] and gate(w,f)  # rival gap rule: fresh vs library rival declared simplified
                ok,_=check(w,pos[s:s+15],root[s:s+15],packet)
                res.append(dict(start=s,answered=bool(ans),grader=bool(ok),score=round(score(w,f),4)))
            return res
        true_w=windows(word); wrong_w=windows(wrong_map[word])
        true_pass=[x for x in true_w if x['answered'] and x['grader']]
        wrong_pass=[x for x in wrong_w if x['answered'] and x['grader']]
        if kind=="transition": passed=len(true_pass)>=1 and len(wrong_pass)==0
        elif kind=="state":
            nonoverlap=[x for x in true_w if x['start']%15==0]
            frac=np.mean([x['answered'] and x['grader'] for x in nonoverlap]) if nonoverlap else 0
            wfrac=np.mean([x['answered'] and x['grader'] for x in wrong_w]) if wrong_w else 0
            passed=bool(frac>=0.30 and frac-wfrac>=0.20)
        else: passed=len([x for x in true_w if x['answered']])==0
        out[style]=dict(word=word,kind=kind,frames=int(len(pos)),windows=len(starts),
          true_pass_starts=[x['start'] for x in true_pass],wrong_pass=len(wrong_pass),
          answered_starts=[x['start'] for x in true_w if x['answered']],**{'pass':bool(passed)},sha256=sha(dest))
    return out
def make_video(raw):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation,FFMpegWriter
    bones=[(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),(0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]
    words=["wave-while-walking","walk-gait","crouch-down"]
    fig,axes=plt.subplots(1,3,figsize=(9,3))
    def upd(t):
        for ax,w in zip(axes,words):
            ax.clear(); a=raw[w]['_item']['pos'][t]
            for i,j in bones: ax.plot([a[i,0],a[j,0]],[a[i,1],a[j,1]],'-o',ms=2)
            ax.set_title(f"{w}\n{raw[w]['label']} ans={raw[w]['answered']}",fontsize=8)
            ax.set_xlim(-0.7,0.7); ax.set_ylim(-0.7,0.7); ax.set_aspect('equal'); ax.axis('off')
    FuncAnimation(fig,upd,frames=15).save(f'{OUT}/skeleton_direction_selector.mp4',writer=FFMpegWriter(fps=8))
if __name__=='__main__': main()

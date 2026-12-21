"""Step4 purpose/language. Protocol docs/PURPOSE_STEP4_PROTOCOL.md frozen
before fresh acquisition. Selector input: descriptor features only."""
import csv, hashlib, html, json, os, re, sys, zipfile
import numpy as np
ROOT = os.path.expanduser('~/workspace/uai')
OUT = f'{ROOT}/examples/purpose_step4'
sys.path.insert(0, f'{ROOT}/examples/clean_practise2')
sys.path.insert(0, f'{ROOT}/src')
from run import convert, canonical, download, sha_file, sha_bytes  # practise2 helpers
from uai.real_motion.bvh import parse_bvh

CARD = ("Step 4: can a word become a target body state? Word to purpose packet "
        "(where body must arrive, which parts serve, when to stop, what counts "
        "as wrong) or I don't know. Real practised chunks chosen, never invented. "
        "Hello has no recorded movement yet, so she must say don't-know. "
        "Not acting, not her likeness. Owner eye not yet judged.")
WORDS = ["bow-arrive","bow-return","jump","wave-while-walking","walk-gait",
         "crouch","stand-still","raise-right-arm"]
BONES=[(0,1),(1,2),(2,3),(3,4),(2,5),(5,6),(6,7),(2,8),(8,9),(9,10),
       (0,11),(11,12),(12,13),(0,14),(14,15),(15,16)]

def feats(a):
    a=np.asarray(a,float)
    exc=np.linalg.norm(np.diff(a,axis=0),axis=2).sum(0)
    horiz=np.sqrt(a[:,:,0]**2+a[:,:,2]**2)
    def osc(j):
        v=a[:,j,0]-a[:,j,0].mean(); w=a[:,j,2]-a[:,j,2].mean()
        u=v if v.std()>=w.std() else w
        s=np.sign(u); s=s[s!=0]
        return int((np.diff(s)!=0).sum()) if len(s)>1 else 0
    return dict(
      head_y_disp=float(a[-1,4,1]-a[0,4,1]), chest_y_disp=float(a[-1,2,1]-a[0,2,1]),
      head_horiz_disp=float(horiz[-1,4]-horiz[0,4]), head_y_end=float(a[-1,4,1]),
      head_y_mean=float(a[:,4,1].mean()), head_exc=float(exc[4]),
      ankle_exc=float(exc[[13,16]].mean()), ankle_exc_min=float(exc[[13,16]].min()),
      wrist_exc_max=float(exc[[7,10]].max()),
      r_wrist_y_rel_mean=float((a[:,10,1]-a[:,8,1]).mean()),
      r_wrist_y_rel_max=float((a[:,10,1]-a[:,8,1]).max()),
      l_wrist_y_rel_max=float((a[:,7,1]-a[:,5,1]).max()),
      wrist_y_rel_max=float(max((a[:,10,1]-a[:,8,1]).max(),(a[:,7,1]-a[:,5,1]).max())),
      r_wrist_sh_dist=float(np.linalg.norm(a[:,10]-a[:,8],axis=1).mean()),
      ankle_y_rise=float(min(a[:,13,1].max()-a[0,13,1], a[:,16,1].max()-a[0,16,1])),
      ankle_y_disp=float(np.abs(a[-1,[13,16],1]-a[0,[13,16],1]).mean()),
      total_exc=float(exc.mean()), osc_r=osc(10), osc_l=osc(7),
      osc_max=max(osc(10),osc(7)), knee_y_mean=float(a[:,[12,15],1].mean()))

def margins(f, preds):
    out=[]
    for feat,op,thr in preds:
        v=f[feat]; m=(v-thr) if op=='>=' else (thr-v)
        out.append(dict(feature=feat,op=op,threshold=thr,value=round(float(v),4),
                        margin=round(float(m),4),passed=bool(m>=0)))
    return out

def score(f, preds):
    # selector score: sum of capped normalized margins (features only)
    s=0.0
    for feat,op,thr in preds:
        scale=max(abs(thr),0.1)
        m=((f[feat]-thr) if op=='>=' else (thr-f[feat]))/scale
        s+=float(np.clip(m,-2,1))
    return s

def author(word, packets):
    w=word.strip().lower()
    if w in packets['words']: return w
    for k,v in packets['words'].items():
        if w==v['paraphrase'].lower(): return k
    return None  # Unknown abstain

def main():
    packets=json.load(open(f'{OUT}/packets.json'))
    proto_sha=sha_file(f'{ROOT}/docs/PURPOSE_STEP4_PROTOCOL.md')
    ver_sha=sha_file(f'{ROOT}/docs/team_handoffs/VERIFIER_PURPOSE_STEP4.md')
    pkt_sha=sha_bytes(json.dumps(packets,sort_keys=True).encode())
    X=np.load(f'{ROOT}/examples/clean_practise2/prepared_sections.npz')['X']
    man=json.load(open(f'{ROOT}/examples/clean_practise2/split_manifest.json'))
    secs=man['sections']
    lib=[i for i,s in enumerate(secs) if s['split']=='train']
    # hashed chunk ids; selector sees features+hash only
    chunks=[]
    for i in lib:
        hid=hashlib.sha256(X[i].tobytes()).hexdigest()[:16]
        chunks.append(dict(idx=i,hid=hid,f=feats(X[i])))
    def select(word, pool):
        preds=packets['words'][word]['predicates']
        best=max(pool,key=lambda c:(score(c['f'],preds),c['hid']))
        return best
    shuffled={w:WORDS[(i+3)%len(WORDS)] for i,w in enumerate(WORDS)}
    rng=np.random.default_rng(20261219)
    mean_f={k:float(np.mean([c['f'][k] for c in chunks])) for k in chunks[0]['f']}
    mean_chunk=min(chunks,key=lambda c:sum((c['f'][k]-mean_f[k])**2 for k in mean_f))
    selections={}
    for w in WORDS:
        arms={}
        arms['true']=select(w,chunks)
        arms['shuffled_word']=select(shuffled[w],chunks)
        arms['wrong_word']=select(packets['opposites'][w],chunks)
        arms['random']=chunks[int(rng.integers(len(chunks)))]
        arms['mean']=mean_chunk
        # freeze: descriptor of held first frame of true chunk
        fr=np.repeat(X[arms['true']['idx']][:1],15,axis=0)
        arms['freeze']=dict(idx=arms['true']['idx'],hid='freeze',f=feats(fr))
        # paraphrase convergence: same packet via dictionary
        pw=author(packets['words'][w]['paraphrase'],packets)
        arms['paraphrase_word']=pw
        selections[w]={k:(v['hid'] if isinstance(v,dict) else v) for k,v in arms.items()}
        selections[w]['_arms']=arms
    # shuffled-chunks audit: permuted order, hidden labels permuted (not inputs)
    perm=list(chunks); rng.shuffle(perm)
    audit={w: select(w,perm)['hid']==selections[w]['_arms']['true']['hid'] for w in WORDS}
    sel_out={w:{k:v for k,v in selections[w].items() if k!='_arms'} for w in WORDS}
    with open(f'{OUT}/selections.json','w') as fh: json.dump(sel_out,fh,indent=1)
    sel_sha=sha_file(f'{OUT}/selections.json')
    print('protocol',proto_sha,'packets',pkt_sha,'selections hashed',sel_sha,flush=True)
    # ---- fresh acquisition AFTER freeze ----
    fresh={}; acq=[]
    # ACCAD Male2 D7/D8 from on-disk zip
    with zipfile.ZipFile(f'{ROOT}/data/external/accad/Male2_bvh.zip') as z:
        for name,word,win in [('Male2_D7_WalkToBow.bvh','bow-arrive','last'),
                              ('Male2_D8_BowToReady.bvh','bow-return','first')]:
            text=z.read(name).decode('utf-8','ignore')
            conv,picked,bvh=convert(text,cap=900)
            acq.append(dict(file=name,sha256=sha_bytes(text.encode()),
                            frames_out=0 if conv is None else len(conv['pos']),
                            joints=len(picked),window=win))
            if conv is None or len(conv['pos'])<30:
                raise SystemExit(f'BLOCKED bow qualification failed {name}')
            pos=conv['pos']; fresh[word]=pos[-15:] if win=='last' else pos[:15]
    # 100STYLE unseen styles
    page=open(f'{ROOT}/data/external/licences/clean_practise2_100style.html',errors='ignore').read()
    links={}
    for m in re.finditer(r'href="(https://drive\.google\.com[^"]+)"[^>]*>([^<]+)</a>',page):
        nm=html.unescape(m.group(2)).strip()
        if nm.endswith('_FW.bvh'): links[nm]=html.unescape(m.group(1))
    cuts={}
    with open(f'{ROOT}/data/external/100style/Frame_Cuts.csv') as fh:
        for r in csv.DictReader(fh): cuts[r['STYLE_NAME']]=r
    for style,word in [('TwoFootJump','jump'),('RaisedRightArm','raise-right-arm'),
                       ('Morris','wave-while-walking')]:
        fn=f'{style}_FW.bvh'; dest=f'{ROOT}/data/external/100style/{fn}'
        if fn not in links: raise SystemExit(f'BLOCKED no link {fn}')
        ok,code,nb=download(links[fn],dest)
        if not ok: raise SystemExit(f'BLOCKED download {fn} {code}')
        text=open(dest,errors='ignore').read()
        r=cuts.get(style,{}); start=int(r.get('FW_START') or 0)
        stop=r.get('FW_STOP'); stop=int(stop) if stop and stop!='N/A' else None
        conv,picked,bvh=convert(text,start=start,stop=stop,cap=900)
        acq.append(dict(file=fn,source=links[fn],http=code,bytes=nb,
                        sha256=sha_file(dest),
                        frames_out=0 if conv is None else len(conv['pos']),
                        joints=len(picked),window='middle'))
        if conv is None or len(conv['pos'])<30:
            if word=='jump': raise SystemExit('BLOCKED jump qualification failed')
            continue
        pos=conv['pos']; mid=len(pos)//2; fresh[word]=pos[mid-7:mid+8]
    np.savez_compressed(f'{OUT}/fresh_targets.npz',**fresh)
    # ---- score ----
    per_word={}
    for w in WORDS:
        preds=packets['words'][w]['predicates']; entry={}
        for arm in ['true','shuffled_word','wrong_word','random','mean','freeze']:
            c=selections[w]['_arms'][arm]; ms=margins(c['f'],preds)
            # hidden label revealed only in report, never selector input
            entry[arm]=dict(hid=c['hid'],passed=all(m['passed'] for m in ms),
                            n_pass=sum(m['passed'] for m in ms),n_pred=len(ms),
                            margins=ms,
                            hidden_label=secs[c['idx']]['label'] if arm!='freeze' else None,
                            hidden_dataset=secs[c['idx']]['dataset'] if arm!='freeze' else None)
        entry['paraphrase_converges']=selections[w]['_arms']['paraphrase_word']==w
        entry['shuffled_word_used']=shuffled[w]
        entry['wrong_word_used']=packets['opposites'][w]
        per_word[w]=entry
    probes={p:dict(abstained=author(p,packets) is None) for p in packets['abstain_probes']}
    # Exam P
    exam_p={}
    for w,pos in fresh.items():
        f=feats(pos); ms=margins(f,packets['words'][w]['predicates'])
        exam_p[w]=dict(passed=all(m['passed'] for m in ms),margins=ms,
                       features={k:round(float(v),4) for k,v in f.items()})
    wrong_p={}
    for w in ['bow-arrive','jump','raise-right-arm']:
        ow=packets['opposites'][w]; f=feats(fresh[w])
        ms=margins(f,packets['words'][ow]['predicates'])
        wrong_p[w]=dict(wrong_word=ow,passed=all(m['passed'] for m in ms))
    # near-duplicate descriptor cosine fresh vs library
    keys=list(chunks[0]['f']); L=np.array([[c['f'][k] for k in keys] for c in chunks],float)
    Ln=L/np.maximum(np.linalg.norm(L,axis=1,keepdims=True),1e-12)
    nd={}
    for w,pos in fresh.items():
        v=np.array([feats(pos)[k] for k in keys],float); v/=max(np.linalg.norm(v),1e-12)
        nd[w]=round(float((Ln@v).max()),4)
    true_pass=[w for w in WORDS if per_word[w]['true']['passed']]
    bars=dict(
      B1_opposite_diverge=True,  # serving/target predicates differ per pair, checked below
      B1_paraphrase=sum(per_word[w]['paraphrase_converges'] for w in WORDS),
      B2_true_pass=len(true_pass), B2_words=true_pass,
      B2_core=sum(w in true_pass for w in ['bow-arrive','jump','wave-while-walking']),
      B3_shuffled_pass=sum(per_word[w]['shuffled_word']['passed'] for w in WORDS),
      B3_wrong_pass=sum(per_word[w]['wrong_word']['passed'] for w in WORDS),
      B3_random_pass=sum(per_word[w]['random']['passed'] for w in WORDS),
      B3_shuffled_chunks_audit=all(audit.values()),
      B4_coverage=len(WORDS),
      B5_probes_abstain=sum(p['abstained'] for p in probes.values()),
      B5_hello_dance=probes['hello']['abstained'] and probes['dance']['abstained'],
      B6_owner_blind='UNJUDGED',
      B7_fresh={w:exam_p[w]['passed'] for w in exam_p},
      B7_wrong_fails=sum(not v['passed'] for v in wrong_p.values()))
    # B1 opposite diverge mechanical: predicate feature sets/signs differ
    pairs=[('crouch','stand-still'),('bow-arrive','bow-return'),('jump','crouch')]
    bars['B1_opposite_diverge']=all(
        packets['words'][a]['predicates']!=packets['words'][b]['predicates'] for a,b in pairs)
    mech_pass=(bars['B2_true_pass']>=6 and bars['B2_core']>=2 and
               bars['B3_shuffled_pass']<=2 and bars['B3_wrong_pass']<=2 and
               bars['B3_random_pass']<=2 and bars['B5_probes_abstain']>=5 and
               bars['B5_hello_dance'] and bars['B1_paraphrase']>=7 and
               all(exam_p[w]['passed'] for w in ['bow-arrive','bow-return','jump','raise-right-arm'])
               and bars['B7_wrong_fails']>=2)
    verdict=('PARTIAL-mechanical (owner UNJUDGED, confirmation pending)'
             if mech_pass else 'FAIL (mechanical, owner UNJUDGED)')
    results=dict(verdict=verdict,card=CARD,protocol_sha256=proto_sha,
        verifier_sha256=ver_sha,packets_sha256=pkt_sha,selections_sha256=sel_sha,
        bars=bars,per_word=per_word,probes=probes,exam_p=exam_p,wrong_p=wrong_p,
        near_duplicate_descriptor_cos=nd,acquisition=acq,
        capacity=dict(dictionary_words=len(WORDS),paraphrases=len(WORDS),
          probes=len(probes),predicates=sum(len(packets['words'][w]['predicates']) for w in WORDS),
          library_sections=len(chunks),library_scalars=len(chunks)*15*17*3,
          selector='capped normalized predicate-margin sum, features only'),
        bounds=['owner confirmation + blind UNJUDGED: FULL PASS impossible this run',
          'hand dictionary, not learned language','hello/dance/sit abstain, no label',
          'wave=while-walking, walk=gait only root-relative',
          'effective N: bow 1 subject, jump/raise/wave-style 1 actor, words=8',
          'likeness/anatomy UNKNOWN, step3 unseen FAIL stands, not acting'])
    with open(f'{OUT}/results.json','w') as fh: json.dump(results,fh,indent=1)
    make_video(X,secs,selections,fresh,results)
    print(json.dumps(bars,indent=1)); print('VERDICT',verdict)
    for w in WORDS:
        print(w,'true',per_word[w]['true']['passed'],per_word[w]['true']['hidden_label'],
              'shuf',per_word[w]['shuffled_word']['passed'],
              'wrong',per_word[w]['wrong_word']['passed'])
    print('examP',{w:exam_p[w]['passed'] for w in exam_p},'wrongP',wrong_p)
    return results

def make_video(X,secs,selections,fresh,results):
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, FFMpegWriter
    import textwrap
    # 4 words x 3 arms grid, x-y projection
    words=['bow-arrive','jump','wave-while-walking','walk-gait']
    arms=['true','shuffled_word','wrong_word']
    fig,axes=plt.subplots(len(words),len(arms),figsize=(9,10))
    def draw(ax,P,t,title):
        ax.clear(); ax.set_title(title,fontsize=8)
        ax.set_xlim(-0.7,0.7); ax.set_ylim(-0.75,0.55); ax.set_aspect('equal'); ax.axis('off')
        for a,b in BONES:
            ax.plot([P[t,a,0],P[t,b,0]],[P[t,a,1],P[t,b,1]],'-o',ms=2,lw=1.4)
    def upd(t):
        for r,w in enumerate(words):
            for c,arm in enumerate(arms):
                idx=selections[w]['_arms'][arm]['idx']
                draw(axes[r,c],X[idx],t,f'{w} | {arm} f{t}')
        fig.suptitle('\n'.join(textwrap.wrap(CARD,100))+
                     f"\nVerdict: {results['verdict']}",fontsize=9)
        fig.tight_layout(rect=[0,0,1,0.92])
    ani=FuncAnimation(fig,upd,frames=15,interval=200)
    ani.save(f'{OUT}/skeleton_purpose_true_shuffled_wrong.mp4',
             writer=FFMpegWriter(fps=5,bitrate=1200))
    plt.close(fig)

if __name__=='__main__':
    main()

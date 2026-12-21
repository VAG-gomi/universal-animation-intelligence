"""Prepare clean practise material from downloaded BVH (no training).
Canonical 17 joints, FK, root-relative, height-normalised, 15fps.
Splits by clip/style/subject, never random frames. AIST excluded.
"""
import csv, hashlib, io, json, os, re, sys, zipfile
import numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/uai/src'))
from uai.real_motion.bvh import parse_bvh, forward_kinematics

ROOT = os.path.expanduser('~/workspace/uai')
EXT = f'{ROOT}/data/external'
OUT = f'{ROOT}/examples/clean_data'
CANON = ['hips','spine','chest','neck','head','l_shoulder','l_elbow','l_wrist',
         'r_shoulder','r_elbow','r_wrist','l_hip','l_knee','l_ankle','r_hip','r_knee','r_ankle']
SYN = {
 'hips':['hips','hip','pelvis','root'],
 'spine':['lowerback','tospine','spine','chest','abdomen'],
 'chest':['chest3','spine1','chest2','chest','spine2','upperback','thorax'],
 'neck':['neck','neck1'],
 'head':['head'],
 'l_shoulder':['leftarm','leftshoulder','lshoulder','leftupperarm','lupperarm'],
 'l_elbow':['leftelbow','leftforearm','lelbow','leftlowerarm'],
 'l_wrist':['leftwrist','lefthand','lwrist','lhand'],
 'r_shoulder':['rightarm','rightshoulder','rshoulder','rightupperarm','rupperarm'],
 'r_elbow':['rightelbow','rightforearm','relbow','rightlowerarm'],
 'r_wrist':['rightwrist','righthand','rwrist','rhand'],
 'l_hip':['leftupleg','lefthip','lhip','leftthigh','lthigh','leftupperleg'],
 'l_knee':['leftknee','leftleg','lknee','leftshin','leftlowerleg'],
 'l_ankle':['leftankle','leftfoot','lankle','lfoot'],
 'r_hip':['rightupleg','righthip','rhip','rightthigh','rthigh','rightupperleg'],
 'r_knee':['rightknee','rightleg','rknee','rightshin','rightlowerleg'],
 'r_ankle':['rightankle','rightfoot','rankle','rfoot'],
}
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def sha(b): return hashlib.sha256(b).hexdigest()

def canonical(bvh):
    names={norm(n):n for n in bvh.joint_names}
    picked={}
    for c in CANON:
        for s in SYN[c]:
            if s in names and names[s] not in picked.values():
                picked[c]=names[s]; break
    return picked

def convert(text, start=0, stop=None, target_fps=15.0):
    bvh=parse_bvh(text); picked=canonical(bvh)
    if len(picked)<len(CANON): return None, picked, bvh
    stop=min(stop or len(bvh.frames), len(bvh.frames))
    step=max(1, round(bvh.fps/target_fps))
    idx=list(range(start, stop, step))
    # cap 900 frames/clip (60s @15fps) for practise material v1
    idx=idx[:900]
    pos=np.empty((len(idx),len(CANON),3))
    for i,fi in enumerate(idx):
        fk=forward_kinematics(bvh,fi)
        for j,c in enumerate(CANON): pos[i,j]=fk[picked[c]]
    root=pos[:,0:1,:].copy()
    rel=pos-root
    height=np.median(np.linalg.norm(pos[:,4]-pos[:,0],axis=1)+
                     np.linalg.norm(pos[:,0]-pos[:,13],axis=1))
    if not np.isfinite(height) or height<=0: height=1.0
    return {'pos':(rel/height).astype(np.float32),
            'root':(root[:,0]/height).astype(np.float32),
            'fps':bvh.fps/step,'frames_raw':int(stop-start),
            'height_units':float(height)}, picked, bvh

clips=[]; arrays={}
def add(dataset, clip_id, label, subject, split, text, source, licence, start=0, stop=None):
    try:
        conv,picked,bvh=convert(text,start,stop)
    except Exception as e:
        clips.append({'dataset':dataset,'id':clip_id,'error':f'{type(e).__name__}: {e}'})
        return
    if conv is None:
        clips.append({'dataset':dataset,'id':clip_id,'error':'canonical joints <15',
                      'picked':picked,'joint_names':bvh.joint_names}); return
    key=f'{dataset}__{clip_id}'
    arrays[key+'__pos']=conv['pos']; arrays[key+'__root']=conv['root']
    clips.append({'dataset':dataset,'id':clip_id,'label':label,'subject':subject,
        'split':split,'source':source,'licence':licence,'fps_out':conv['fps'],
        'frames_out':int(len(conv['pos'])),'frames_raw':conv['frames_raw'],
        'joints':picked,'sha256_text':sha(text.encode()),'burned':dataset=='cmu' and clip_id.split('_')[0] not in ('14','15','54','60')})

# 100STYLE: holdout styles Proud/Depressed/Old = test, Elated/Waving = val
cuts={}
with open(f'{EXT}/100style/Frame_Cuts.csv') as f:
    for r in csv.DictReader(f): cuts[r['STYLE_NAME']]=r
for fn in sorted(os.listdir(f'{EXT}/100style')):
    if not fn.endswith('.bvh'): continue
    style,move=fn[:-4].rsplit('_',1)
    r=cuts.get(style,{}); start=int(r.get(move+'_START') or 0)
    stop=r.get(move+'_STOP'); stop=int(stop) if stop and stop!='N/A' else None
    split='test' if style in ('Proud','Depressed','Old') else ('val' if style in ('Elated','Waving') else 'train')
    add('100style',fn[:-4],f'{style}_{move}','actor1',split,
        open(f'{EXT}/100style/{fn}').read(),
        'https://www.ianxmason.com/100style/ (individual BVH)','CC BY 4.0',start,stop)

# ACCAD: Female1 train, Male1 test (subject split); all labelled clips
for bundle,split in [('Female1_bvh.zip','train'),('Male1_bvh.zip','test')]:
    with zipfile.ZipFile(f'{EXT}/accad/{bundle}') as z:
        for name in sorted(z.namelist()):
            if not name.lower().endswith('.bvh'): continue
            label=re.sub(r'^(Female1|Male1)_','',name[:-4])
            add('accad',name[:-4],label,bundle.split('_')[0],split,
                z.read(name).decode('utf-8','ignore'),
                f'https://accad.osu.edu/sites/accad.osu.edu/files/{bundle}','CC BY 3.0')

# CMU existing+new: subjects split, action label unknown unless 35 walk
for fn in sorted(os.listdir(f'{EXT}/cmu')):
    if not fn.endswith('.bvh'): continue
    subj=fn.split('_')[0]
    split='test' if subj in ('54','60') else ('val' if subj in ('14','15') else 'train')  # burned subjects train/dev only
    add('cmu',fn[:-4],'walk' if fn=='35_01.bvh' else 'unknown',subj,split,
        open(f'{EXT}/cmu/{fn}').read(),
        'CMU mocap.cs.cmu.edu via Bruce Hahne BVH conversion mirror una-dinosauria/cmu-mocap',
        'CMU free-use, no resale of data',start=1)

ok=[c for c in clips if 'error' not in c]
sections=[]
for c in ok:
    for start in range(0, c['frames_out']-14, 15):
        sections.append({'clip':f"{c['dataset']}__{c['id']}",'start':start,'T':15,
                         'split':c['split'],'label':c['label'],'subject':c['subject']})
json.dump(sections,open(f'{OUT}/sections.json','w'))
np.savez_compressed(f'{OUT}/practise_material.npz',**arrays)
manifest={'canon_joints':CANON,'target_fps':15,'max_frames_per_clip':900,
 'normalisation':'root-relative, divided by median head-hips + hips-ankle length',
 'splits':'by style/subject/clip, never random frames',
 'aist':'EXCLUDED from clean practise (quarantine metadata only)',
 'clips':clips,
 'summary':{d:{s:sum(1 for c in ok if c['dataset']==d and c['split']==s)
               for s in ('train','val','test')} for d in ('100style','accad','cmu')},
 'frames_out_total':sum(c['frames_out'] for c in ok),'sections_W15_nonoverlap':len(sections),
 'errors':[c for c in clips if 'error' in c]}
json.dump(manifest,open(f'{OUT}/manifest.json','w'),indent=1)
print(json.dumps(manifest['summary'],indent=1))
print('ok',len(ok),'errors',len(manifest['errors']),'frames',manifest['frames_out_total'])
for e in manifest['errors'][:10]: print(e)

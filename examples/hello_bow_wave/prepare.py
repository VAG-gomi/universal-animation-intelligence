"""Prepare hello/bow/wave sections from clean CMU clips + ACCAD bow on disk.
CMU conditional free-use no-resale; ACCAD CC BY 3.0. No training.
Canonical 17 joints, FK, root-relative, height-normalised, 15fps, W=15.
Hello is NOT separate class: Wave Hello clips labelled wave_hello, hello abstain.
111 pregnant + 113 post-pregnant = one person-cluster (researcher).
106_16 byte-identical to 141_16: duplicate excluded.
ACCAD Male2 D7/D8 burned in step4 exam: included labelled burned, never fresh.
"""
import hashlib, json, os, re, sys, zipfile
import numpy as np
sys.path.insert(0, os.path.expanduser('~/workspace/uai/src'))
sys.path.insert(0, os.path.expanduser('~/workspace/uai/examples/clean_data'))
from uai.real_motion.bvh import parse_bvh, forward_kinematics

ROOT=os.path.expanduser('~/workspace/uai'); OUT=f'{ROOT}/examples/hello_bow_wave'
CANON=['hips','spine','chest','neck','head','l_shoulder','l_elbow','l_wrist','r_shoulder','r_elbow','r_wrist','l_hip','l_knee','l_ankle','r_hip','r_knee','r_ankle']
SYN={'hips':['hips','hip','pelvis','root'],'spine':['lowerback','tospine','spine','chest','abdomen'],'chest':['chest3','spine1','chest2','chest','spine2','upperback','thorax'],'neck':['neck','neck1'],'head':['head'],'l_shoulder':['leftarm','leftshoulder','lshoulder','leftupperarm','lupperarm'],'l_elbow':['leftelbow','leftforearm','lelbow','leftlowerarm'],'l_wrist':['leftwrist','lefthand','lwrist','lhand'],'r_shoulder':['rightarm','rightshoulder','rshoulder','rightupperarm','rupperarm'],'r_elbow':['rightelbow','rightforearm','relbow','rightlowerarm'],'r_wrist':['rightwrist','righthand','rwrist','rhand'],'l_hip':['leftupleg','lefthip','lhip','leftthigh','lthigh','leftupperleg'],'l_knee':['leftknee','leftleg','lknee','leftshin','leftlowerleg'],'l_ankle':['leftankle','leftfoot','lankle','lfoot'],'r_hip':['rightupleg','righthip','rhip','rightthigh','rthigh','rightupperleg'],'r_knee':['rightknee','rightleg','rknee','rightshin','rightlowerleg'],'r_ankle':['rightankle','rightfoot','rankle','rfoot']}
def norm(s): return re.sub(r'[^a-z0-9]','',s.lower())
def convert(text):
    bvh=parse_bvh(text); names={norm(n):n for n in bvh.joint_names}; picked={}
    for c in CANON:
        for s in SYN[c]:
            if s in names and names[s] not in picked.values(): picked[c]=names[s]; break
    assert len(picked)==len(CANON), picked
    step=max(1,round(bvh.fps/15.0)); idx=list(range(1,len(bvh.frames),step))
    pos=np.empty((len(idx),len(CANON),3))
    for i,fi in enumerate(idx):
        fk=forward_kinematics(bvh,fi)
        for j,c in enumerate(CANON): pos[i,j]=fk[picked[c]]
    root=pos[:,0:1,:].copy(); rel=pos-root
    h=np.median(np.linalg.norm(pos[:,4]-pos[:,0],axis=1)+np.linalg.norm(pos[:,0]-pos[:,13],axis=1))
    return (rel/h).astype(np.float32),(root[:,0]/h).astype(np.float32),bvh.fps/step,len(bvh.frames)

CLIPS=[
 # id,label,cluster,split,burned,source,licence,path_or_zipmember
 ('141_16','wave_hello','cmu141','train',False,'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/141/141_16.bvh','CMU free-use no-resale conditional','cmu_hello_bow_wave/141_16.bvh'),
 ('111_02','bow','cmu111_113','train',False,'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/111/111_02.bvh','CMU free-use no-resale conditional','cmu_hello_bow_wave/111_02.bvh'),
 ('113_02','bow','cmu111_113','train',False,'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/113/113_02.bvh','CMU free-use no-resale conditional','cmu_hello_bow_wave/113_02.bvh'),
 ('113_27','wave','cmu111_113','train',False,'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/113/113_27.bvh','CMU free-use no-resale conditional','cmu_hello_bow_wave/113_27.bvh'),
 ('111_37','wave','cmu111_113','train',False,'https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/111/111_37.bvh','CMU free-use no-resale conditional','cmu_hello_bow_wave/111_37.bvh'),
 ('Male2_D7_WalkToBow','bow_transition','accadMale2','burned',True,'ACCAD Male2_bvh.zip on disk','CC BY 3.0','zip:Male2_D7_WalkToBow.bvh'),
 ('Male2_D8_BowToReady','bow_transition','accadMale2','burned',True,'ACCAD Male2_bvh.zip on disk','CC BY 3.0','zip:Male2_D8_BowToReady.bvh'),
]
arrays={}; clips=[]; sections=[]
for cid,label,cluster,split,burned,source,lic,path in CLIPS:
    if path.startswith('zip:'):
        with zipfile.ZipFile(f'{ROOT}/data/external/accad/Male2_bvh.zip') as z:
            raw=z.read(path[4:])
    else:
        raw=open(f'{ROOT}/data/external/{path}','rb').read()
    pos,root,fps,rawframes=convert(raw.decode('utf-8','ignore'))
    key=cid; arrays[key+'__pos']=pos; arrays[key+'__root']=root
    nsec=max(0,(len(pos)-15)//15+1) if len(pos)>=15 else 0
    clips.append({'id':cid,'label':label,'person_cluster':cluster,'split':split,'burned':burned,
      'source':source,'licence':lic,'sha256_raw':hashlib.sha256(raw).hexdigest(),'bytes_raw':len(raw),
      'frames_raw':rawframes,'frames_15fps':int(len(pos)),'fps_out':fps,'sections_W15':int(nsec)})
    for s in range(0,len(pos)-14,15):
        sections.append({'clip':cid,'start':int(s),'T':15,'label':label,'person_cluster':cluster,'split':split,'burned':burned})
np.savez_compressed(f'{OUT}/sections_material.npz',**arrays)
manifest={'canon_joints':CANON,'target_fps':15,'hello':'ABSTAIN - wave_hello is wave motor form, not separate hello class',
 'duplicate_excluded':'106_16 byte-identical sha256 to 141_16, excluded',
 'clips':clips,'sections':sections,
 'summary':{lab:{'clips':sum(1 for c in clips if c['label']==lab),'sections':sum(c['sections_W15'] for c in clips if c['label']==lab),
   'clusters':sorted({c['person_cluster'] for c in clips if c['label']==lab})} for lab in sorted({c['label'] for c in clips})},
 'attribution':'The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. ACCAD Open Motion Project CC BY 3.0.'}
json.dump(manifest,open(f'{OUT}/manifest.json','w'),indent=1)
print(json.dumps(manifest['summary'],indent=1)); print('clips',len(clips),'sections',len(sections))
for c in clips: print(c['id'],c['label'],c['frames_15fps'],c['sections_W15'])

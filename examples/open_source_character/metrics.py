import struct, json, math, collections, hashlib, os
P=os.path.join(os.path.dirname(__file__),'downloads/neve/Neve-Broadside-1833.vrm')
d=open(P,'rb').read()
clen=struct.unpack('<I',d[12:16])[0]; g=json.loads(d[20:20+clen])
off=20+clen; blen=struct.unpack('<I',d[off:off+4])[0]; buf=d[off+8:off+8+blen]
CT={5120:('b',1),5121:('B',1),5122:('h',2),5123:('H',2),5125:('I',4),5126:('f',4)}
NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(i):
    a=g['accessors'][i]; bv=g['bufferViews'][a['bufferView']]
    fmt,sz=CT[a['componentType']]; n=NC[a['type']]; stride=bv.get('byteStride',sz*n)
    base=bv.get('byteOffset',0)+a.get('byteOffset',0); out=[]
    for k in range(a['count']):
        out.append(struct.unpack_from('<'+fmt*n,buf,base+k*stride))
    return out
prims=g['meshes'][0]['primitives']
pos=acc(prims[0]['attributes']['POSITION']); joints=acc(prims[0]['attributes']['JOINTS_0']); weights=acc(prims[0]['attributes']['WEIGHTS_0'])
normals=acc(prims[0]['attributes']['NORMAL'])
# weights
rigid=sum(1 for w in weights if max(w)>=0.99); unweighted=sum(1 for w in weights if sum(w)<1e-6)
maxdev=max(abs(sum(w)-1) for w in weights); maxinf=max(sum(1 for x in w if x>1e-6) for w in weights)
joint_names=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
# joint zones: verts whose dominant bone in zone set
zones={'shoulder':['LeftShoulder','RightShoulder','LeftArm','RightArm'],'elbow':['LeftForeArm','RightForeArm'],
'wrist':['LeftHand','RightHand'],'hip':['LeftUpLeg','RightUpLeg'],'knee':['LeftLeg','RightLeg'],
'ankle':['LeftFoot','RightFoot'],'neck':['Neck','Head']}
zone_rigid={}
for zn,bones in zones.items():
    idx=[i for i,(j,w) in enumerate(zip(joints,weights)) if joint_names[j[w.index(max(w))]] in bones]
    zone_rigid[zn]={'verts':len(idx),'rigid_pct':round(100*sum(1 for i in idx if max(weights[i])>=0.99)/max(1,len(idx)),1)}
# topology across prims (shared verts)
edges=collections.Counter(); degen=0; tris=0; used=set()
for pr in prims:
    idx=[x[0] for x in acc(pr['indices'])]
    for t in range(0,len(idx),3):
        a,b,c=idx[t:t+3]; tris+=1; used.update([a,b,c])
        if len({a,b,c})<3: degen+=1; continue
        # area
        pa,pb,pc=pos[a],pos[b],pos[c]
        u=[pb[i]-pa[i] for i in range(3)]; v=[pc[i]-pa[i] for i in range(3)]
        cr=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
        if math.sqrt(sum(x*x for x in cr))<1e-10: degen+=1
        for e in [(a,b),(b,c),(c,a)]: edges[tuple(sorted(e))]+=1
nonmanifold=sum(1 for v in edges.values() if v!=2)
nan=sum(1 for p in pos if any(math.isnan(x) or math.isinf(x) for x in p))
unit_dev=max(abs(math.sqrt(sum(x*x for x in n))-1) for n in normals)
# morphs
vrm=g['extensions']['VRM']; groups=vrm['blendShapeMaster']['blendShapeGroups']
height=max(p[1] for p in pos)-min(p[1] for p in pos)
morphs=[]
for gi,grp in enumerate(groups):
    # bind tells mesh/index
    binds=grp.get('binds',[])
    moved=0; maxd=0
    for bind in binds:
        pr=prims[0]; tgt=pr['targets'][bind['index']]
        disp=acc(tgt['POSITION'])
        for dv in disp:
            dd=math.sqrt(sum(x*x for x in dv))
            if dd>0.001: moved+=1
            maxd=max(maxd,dd)
    morphs.append({'name':grp['name'],'preset':grp.get('presetName'),'moved_verts':moved,'max_disp_m':round(maxd,5),'max_disp_pct_height':round(100*maxd/height,3)})
# images dims PNG
imgs=[]
for im in g.get('images',[]):
    bv=g['bufferViews'][im['bufferView']]; base=bv.get('byteOffset',0)
    w,h=struct.unpack_from('>II',buf,base+16)
    imgs.append({'name':im.get('name'),'mime':im.get('mimeType'),'w':w,'h':h,'bytes':bv['byteLength']})
bbox={ax:[round(min(p[i] for p in pos),4),round(max(p[i] for p in pos),4)] for i,ax in enumerate('xyz')}
out={'file':os.path.basename(P),'sha256':hashlib.sha256(d).hexdigest(),'bytes':len(d),
'generator':g['asset'],'vrm_meta':vrm['meta'],'tris':tris,'verts_unique':len(pos),'prims':len(prims),
'materials':[m.get('name') for m in g['materials']],'images':imgs,'bbox_gltf_yup':bbox,'height_m':round(height,4),
'skin_joints':len(g['skins'][0]['joints']),'joint_names':joint_names,
'humanoid_bones':[b['bone'] for b in vrm['humanoid']['humanBones']],
'weights':{'rigid_pct':round(100*rigid/len(weights),2),'unweighted':unweighted,'max_sum_dev':maxdev,'max_influences':maxinf,'zones':zone_rigid},
'topology':{'degenerate':degen,'isolated_verts':len(pos)-len(used),'nan':nan,'nonmanifold_edges':nonmanifold,'normal_unit_max_dev':round(unit_dev,6)},
'morphs':morphs,'animations':len(g.get('animations',[]))}
json.dump(out,open(os.path.join(os.path.dirname(__file__),'out/metrics.json'),'w'),indent=1)
print(json.dumps({k:out[k] for k in ['tris','verts_unique','height_m','skin_joints','weights','topology','animations']},indent=1))
print('morphs',[(m['name'],m['moved_verts'],m['max_disp_m']) for m in morphs])
print('images',imgs)

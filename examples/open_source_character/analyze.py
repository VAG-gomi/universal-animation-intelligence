import json, math, random, os
OUT=os.path.join(os.path.dirname(__file__),'out')
m=json.load(open(os.path.join(OUT,'build_metrics.json')))
def reversals(xs):
    return sum(1 for i in range(1,len(xs)-1) if (xs[i]-xs[i-1])*(xs[i+1]-xs[i])<0 and abs(xs[i]-xs[i-1])>0.002)
def hello_score(tr):
    rh=tr['RightHand']; xs=[p[0] for p in rh]; zs=[p[2] for p in rh]
    return {'hand_max_z':round(max(zs),3),'above_shoulder_1.35':max(zs)>1.45,'reversals':reversals(xs),
            'pass':max(zs)>1.45 and reversals(xs)>=3}
def walk_score(tr,rootz):
    lf=[p[1] for p in tr['LeftFoot']]; rf=[p[1] for p in tr['RightFoot']]
    # correlation
    def corr(a,b):
        ma=sum(a)/len(a); mb=sum(b)/len(b)
        num=sum((x-ma)*(y-mb) for x,y in zip(a,b)); den=math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b)) or 1
        return num/den
    bob=max(rootz)-min(rootz)
    return {'foot_corr':round(corr(lf,rf),3),'foot_y_range_L':round(max(lf)-min(lf),3),'bob_m':round(bob,4),
            'pass':corr(lf,rf)<-0.8 and max(lf)-min(lf)>0.3 and bob>0.01}
def bow_score(tr):
    hd=tr['Head']; ys=[p[1] for p in hd]; zs=[p[2] for p in hd]
    fwd=max(ys)-ys[0]; drop=zs[0]-min(zs)
    hold=sum(1 for y in ys if y>ys[0]+0.8*fwd)/24
    return {'head_forward_m':round(fwd,3),'head_drop_m':round(drop,3),'hold_s':round(hold,2),
            'pass':fwd>0.15 and drop>0.05 and hold>=0.4}
scorers={'hello':lambda c:hello_score(c['tracks']),'walk':lambda c:walk_score(c['tracks'],c['root_z']),'bow':lambda c:bow_score(c['tracks'])}
res={}
for name,c in m['clips'].items(): res[name]=scorers[name](c)
# controls
random.seed(7); controls={}
for name,c in m['clips'].items():
    n=c['frames']; idx=list(range(n)); random.shuffle(idx)
    sh={'tracks':{b:[c['tracks'][b][i] for i in idx] for b in c['tracks']},'root_z':[c['root_z'][i] for i in idx]}
    fr={'tracks':{b:[c['tracks'][b][n//2]]*n for b in c['tracks']},'root_z':[0]*n}
    controls[name]={'shuffled':scorers[name](sh),'freeze':scorers[name](fr)}
# wrong word: walk as bow, bow as walk, hello as walk
controls['wrong_word']={
 'walk_as_bow':bow_score(m['clips']['walk']['tracks']),
 'bow_as_walk':walk_score(m['clips']['bow']['tracks'],m['clips']['bow']['root_z']),
 'hello_as_walk':walk_score(m['clips']['hello']['tracks'],m['clips']['hello']['root_z'])}
out={'scores':res,'controls':controls,'bends':m['bends'],'abstain':m['abstain'],'actions':m['actions']}
json.dump(out,open(os.path.join(OUT,'analysis.json'),'w'),indent=1)
print(json.dumps(out,indent=1))

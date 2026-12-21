#!/usr/bin/env python3
import sys, json, hashlib, statistics
sys.path.insert(0,'~/workspace/uai/src')
sys.path.insert(0,'~/workspace/uai/examples/executive_proof')
import checker as C
from uai.newborn.executive import route_task, edit_plan

seed=open('~/workspace/uai/examples/executive_proof/sealed_seed.txt').read().strip()
# seed may be hex/int text
try: seed_val=int(seed,0)
except: seed_val=int(hashlib.sha256(seed.encode()).hexdigest()[:16],16)
cases=C.generate(seed_val,40)
routers={'true':route_task,'C1_wrong':C.wrong_route,'C2_fixed':C.fixed_pipeline,'C3_always_max':C.always_max,'C4_always_min':C.always_min,'C6_priority_shuffled':C.priority_shuffled,'C7_unknown_as_known':C.unknown_as_known,'C8_no_stop':C.no_stop}
results={}; summary={}
for name,fn in routers.items():
    plans=[]; crashes=0
    for c in cases:
        try: plans.append(fn(c.task))
        except Exception as e:
            crashes+=1; plans.append(C.CPlan('ABSTAIN',(),(f'crash {type(e).__name__}',),0.0))
    edits=None
    if name=='true':
        edits=[]
        for c in cases:
            if c.family!='F3': continue
            try:
                old=route_task(c.meta['base_task'])
                new,recomputed,cost=edit_plan(c.task,old,c.meta['changed'])
                edits.append(C.check_edit(c,old,new,recomputed,cost))
            except Exception as e:
                edits.append(C.Verdict(False,(f'edit crash {e}',),(),{'unaffected_identical':0,'unaffected':1,'invalidation_recall':0,'invalidation_precision':0,'recompute_ratio':9}))
    results[name]=(cases,plans,edits)
    agg=C.aggregate(cases,plans)
    summary[name]={'ok':agg['ok_total'],'n':agg['n'],'hard':agg['hard_total'],'crashes':crashes,'families':agg['families'],'median_cost':agg['median_cost'],'easy_median':agg['easy_median_cost'],'hard_median':agg['hard_median_cost'],'abstain_p':agg['abstain_precision'],'abstain_r':agg['abstain_recall'],'deescalation':agg['deescalation_rate']}
    if edits: summary[name]['edit']={'n':len(edits),'ok':sum(v.ok for v in edits),'median_ratio':statistics.median([v.metrics.get('recompute_ratio',9) for v in edits]),'mean_precision':statistics.mean([v.metrics.get('invalidation_precision',0) for v in edits]),'recall_all':all(v.metrics.get('invalidation_recall')==1 for v in edits)}
bars=C.evaluate_bars(results)
paired={k:C.paired_counts(cases,results['true'][1],results[k][1]) for k in routers if k!='true'}
out={'seed_sha256':hashlib.sha256(seed.encode()).hexdigest(),'bars':{k:str(v) for k,v in bars.items()},'summary':summary,'paired':paired}
open('~/workspace/uai/examples/executive_proof/results.json','w').write(json.dumps(out,indent=1,default=str))
print(json.dumps({'bars':out['bars'],'true':summary['true'],'paired':paired},indent=1,default=str))
for k in routers: print(k,summary[k]['ok'],'/',summary[k]['n'],'hard',summary[k]['hard'],'crash',summary[k]['crashes'],'medcost',summary[k]['median_cost'])

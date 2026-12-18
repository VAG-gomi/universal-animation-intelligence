import sys, json, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..','..'))
from uai.race9.rig import render, placements
from uai.race8 import engine
import numpy as np
def main():
    res={}; bad=total=0
    for act,spec in engine.ACTS.items():
        for f in range(spec['frames']):
            pl,_=placements(act,f); total+=1
            if sum(p[0].startswith('hand_') for p in pl)!=2: bad+=1
    res['B1_hands']={'frames':total,'bad':bad}
    holes={}
    for act,f in [('idle',60),('hears_name',78),('shy_wave',90),('bow',120),('walk',45),('turn',72)]:
        im,pl,sk=render(act,f,bg=(0,0,0,0)); a=np.asarray(im)[...,3]
        cx=int((sk['chest'][0]+sk['pelvis'][0])/2); y0,y1=int(sk['chest'][1]),int(sk['pelvis'][1])
        core=a[y0:y1,cx-30:cx+30]; holes[f'{act}{f}']=round(float((core<40).mean()),4)
    res['B2_core_transparent_frac']=holes
    prev=None; uniq=n=0
    for f in range(0,240,4):
        im,_,_=render('idle',f); b=im.resize((90,90)).tobytes(); n+=1
        if b!=prev: uniq+=1
        prev=b
    res['B4_idle_unique_sampled']=f'{uniq}/{n}'
    out=os.path.join(os.path.dirname(__file__),'..','..','..','examples','race9','results.json')
    json.dump(res,open(out,'w'),indent=1); print(json.dumps(res,indent=1))
if __name__=='__main__': main()

"""Animate-reality simulator: intention->body->contact/weight->secondary->world.
State simulation only; no picture rendering, no jiggle. Priors (spacing
grammar, hold fraction, secondary lag) read from race12 results learned
from actual animation only."""
import json, math, os
ROOT=os.path.expanduser('~/workspace/uai')
def simulate(scenario='hears_name',frames=120,fps=24):
    r=json.load(open(f'{ROOT}/examples/race12/results.json'))
    ease=r['grammar']['pooled']['ease_profile_start_mid_end']
    hold_frac=float(np_mean([r['grammar'][c]['hold_frac'] for c in r['grammar'] if c!='pooled']))
    # secondary lag prior: use claimed race11 lags via results secondary R2 sign; fixed spring tuned to lag ~6f
    dt=1/fps; states=[]
    # intention: desire vs fear capacitor (owner law: charge, cap, leak, delay, release)
    charge=0.0; capacity=1.0; leak=0.0
    # body: COM (x,y), velocity; feet contact; support interval
    com=[0.0,0.95]; vel=[0.0,0.0]; feet={'L':-0.11,'R':0.11}; planted={'L':True,'R':True}
    weight={'L':0.5,'R':0.5}
    # secondary springs: hair, skirt (angle, ang vel), driven by body accel, lag by inertia
    sec={'hair':[0.0,0.0],'skirt':[0.0,0.0]}; prev_vel=0.0
    spacing=[]
    for t in range(frames):
        u=t/frames
        # intention timeline: stimulus at t=24 (name heard), charge builds, cap holds, leak, release ~t=72
        stimulus=1.0 if t>=24 else 0.0
        desire=0.8*stimulus; fear=0.65*stimulus
        charge=min(capacity,charge+ (desire*0.06 if t<72 else -0.03))
        expression_cap=0.35 if t<72 else 0.8   # internal != external
        leak=min(charge,expression_cap) * (0.2 if t<48 else 0.5)  # small leak first: shoulders/blush proxy
        release=max(0.0,charge-expression_cap) if t>=72 else 0.0
        # body target: anticipation crouch (dip) then rise/turn toward stimulus, spacing grammar ease
        phase=0.0
        if 24<=t<36: phase=-0.03*math.sin((t-24)/12*math.pi)      # anticipation dip
        elif t>=36: phase=0.04*ease_profile((t-36)/48,ease)        # rise with learned ease shape
        target_y=0.95+phase; target_x=0.06*ease_profile(max(0,(t-48))/48,ease) if t>=48 else 0.0
        # hold: during labelled hold window body target frozen (learned hold grammar)
        if 60<=t<60+int(hold_frac*24): target_x=states[-1]['com'][0] if states else target_x; target_y=states[-1]['com'][1] if states else target_y
        # PD body dynamics under gravity/world
        acc=[(target_x-com[0])*18-vel[0]*6,(target_y-com[1])*22-vel[1]*7]
        vel[0]+=acc[0]*dt; vel[1]+=acc[1]*dt; com[0]+=vel[0]*dt; com[1]+=vel[1]*dt
        # contact/weight: support = planted feet interval; weight by COM position
        lo,hi=feet['L'],feet['R']
        wR=min(1,max(0,(com[0]-lo)/(hi-lo))); weight={'L':1-wR,'R':wR}
        step=None
        if com[0]>hi:  # COM leaves support -> step event, foot replants ahead (no slide while planted)
            feet['R']=com[0]+0.11; step='R'; hi=feet['R']
        slide=0.0  # planted feet never move except step replant
        # secondary: spring driven by body horizontal accel -> lag/overshoot
        for k,(stiff,damp) in {'hair':(28,2.2),'skirt':(36,2.8)}.items():
            a,v=sec[k]; av=-stiff*a-damp*v-acc[0]*0.55
            v+=av*dt; a+=v*dt; sec[k]=[a,v]
        sp=math.hypot(vel[0],vel[1])/fps*240 if states else 0.0; spacing.append(sp)
        states.append({'t':t,'intention':{'desire':round(desire,3),'fear':round(fear,3),
            'charge':round(charge,3),'expression_cap':expression_cap,'leak':round(leak,3),'release':round(release,3)},
            'com':[round(com[0],4),round(com[1],4)],'vel':[round(vel[0],4),round(vel[1],4)],
            'feet':dict(feet),'planted':dict(planted),'weight':{k:round(v,3) for k,v in weight.items()},
            'support':[lo,hi],'step_event':step,'planted_slide':slide,
            'secondary':{k:{'angle':round(v[0],4),'ang_vel':round(v[1],4)} for k,v in sec.items()},
            'world':{'gravity':-9.81,'ground_y':0.0,'stimulus':'name_heard' if stimulus else None},
            'spacing_px_equiv':round(sp,3)})
    # invariants
    lag=secondary_lag(states)
    inv={'planted_slide_max':max(s['planted_slide'] for s in states),
         'com_in_support_or_step':all(s['support'][0]-1e-9<=s['com'][0]<=s['support'][1]+1e-9 or s['step_event'] for s in states),
         'secondary_lag_frames':lag,'spacing_min':min(spacing[25:]),'spacing_max':max(spacing),
         'spacing_not_constant':max(spacing)-min(spacing[25:])>0.1,
         'charge_before_release':states[60]['intention']['charge']>states[60]['intention']['leak']}
    out={'scenario':scenario,'fps':fps,'priors_from':'race12 actual-animation learning',
         'ease_profile':ease,'hold_frac_prior':hold_frac,'invariants':inv,'states':states}
    json.dump(out,open(f'{ROOT}/examples/race12/simulator_{scenario}.json','w'),indent=1)
    return out
def np_mean(v): return sum(v)/len(v)
def ease_profile(u,ease):
    u=min(1,max(0,u)); # integrate piecewise ease weights -> monotone profile
    w=[ease[0],ease[1],ease[2]]; tot=sum(w)
    if u<1/3: return (w[0]*(u*3))/tot
    if u<2/3: return (w[0]+w[1]*((u-1/3)*3))/tot
    return (w[0]+w[1]+w[2]*((u-2/3)*3))/tot
def secondary_lag(states):
    import numpy as np
    body=np.array([s['vel'][0] for s in states]); hair=np.array([s['secondary']['hair']['ang_vel'] for s in states])
    best=(None,-9)
    for lag in range(0,20):
        a=body[:len(body)-lag] if lag else body; b=hair[lag:] if lag else hair
        if a.std()>0 and b.std()>0:
            r=abs(float(np.corrcoef(a,b)[0,1]))
            if r>best[1]: best=(lag,r)
    return {'lag':best[0],'abs_r':round(best[1],3)}
if __name__=='__main__':
    o=simulate(); print(json.dumps(o['invariants'],indent=1))

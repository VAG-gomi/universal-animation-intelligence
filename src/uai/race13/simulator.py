"""Animate-reality simulator v2: articulated body state, not picture.
Intention capacitor -> COM dynamics -> contact/weight/step ->
occlusion layers -> secondary springs. Render = state diagnostic."""
import math, json
JOINTS=['pelvis','torso','head','shoulder_l','elbow_l','wrist_l',
 'shoulder_r','elbow_r','wrist_r','hip_l','knee_l','ankle_l',
 'hip_r','knee_r','ankle_r']
LIMITS={'elbow_l':(0,150),'elbow_r':(0,150),'knee_l':(0,140),'knee_r':(0,140),
 'torso':(-50,50),'head':(-60,60)}
def simulate(n=180,dt=1/60,prior=None):
    prior=prior or {}
    hold_frac=float(prior.get('hold_frac',0.1)); vel_scale=float(prior.get('vel_scale',1.0))
    # capacitor: desire to answer vs fear of being seen
    charge=0.0; cap=1.0; leak=0.0; released=False; release_frame=None
    com=[0.0,0.95]; com_v=[0.0,0.0]
    feet={'l':[-0.14,0.0],'r':[0.14,0.0]}; planted={'l':True,'r':True}
    support=[-0.14,0.14]; steps=[]; states=[]
    hair=[0.0,0.0]; skirt=[0.0,0.0]  # angle, vel (spring, lagged)
    facing=0.3  # radians yaw-ish; sign decides occlusion order
    prev_spacing=None; spacings=[]
    for t in range(n):
        stimulus=1.0 if t>=30 else 0.0  # hears her name at f30
        desire=0.9*stimulus; fear=0.65*stimulus
        charge=min(cap,charge+dt*(desire*1.4-fear*0.5)) if stimulus else max(0,charge-dt*0.2)
        leak=min(charge,0.25*charge+0.05*stimulus)  # small leak: shoulders/blush
        if stimulus and not released and charge>0.85:
            released=True; release_frame=t
        # target COM: startle back, then lean toward stimulus after release
        if t<30: tx=0.0
        elif not released: tx=-0.05*charge
        else: tx=0.10
        # hold grammar: on hold frames target frozen (spacing profile)
        hold=(t%20)<int(hold_frac*20)
        if not hold:
            ax=28*(tx-com[0])-7*com_v[0]; com_v[0]+=ax*dt*vel_scale; com[0]+=com_v[0]*dt
            com[1]=0.95-0.03*charge+0.01*math.sin(t*0.11)  # crouch under charge, breath
        # contact/weight: COM outside support -> step (planted foot never slides)
        stepped=False
        if com[0]<support[0]-0.02 or com[0]>support[1]+0.02:
            side='l' if com[0]<support[0] else 'r'
            feet[side][0]=com[0]+(-0.14 if side=='l' else 0.14)
            support=[min(feet['l'][0],feet['r'][0]),max(feet['l'][0],feet['r'][0])]
            steps.append({'frame':t,'side':side,'foot_x':round(feet[side][0],4)}); stepped=True
        # articulated joints from COM + capacitor (angles deg)
        lean=math.degrees(math.atan2(com[0],com[1]))*0.6+(18 if released else 6*charge)
        shy=1.0-0.4*(1 if released else 0)
        ang={'torso':max(-50,min(50,lean)),'head':max(-60,min(60,25*shy-10*(1 if released else 0))),
             'elbow_l':95*shy,'elbow_r':95*shy,'knee_l':8+10*charge,'knee_r':8+10*charge}
        # FK-ish joint positions (2D state plane, metres)
        def pt(x,y): return [round(x,4),round(y,4)]
        pelvis=pt(com[0],com[1]); torso=pt(com[0]+0.28*math.sin(math.radians(lean)),
                                           com[1]+0.28*math.cos(math.radians(lean)))
        head=pt(torso[0]+0.22*math.sin(math.radians(lean+ang['head']*0.4)),
                torso[1]+0.22*math.cos(math.radians(lean+ang['head']*0.4)))
        joints={'pelvis':pelvis,'torso':torso,'head':head}
        for s,sgn in [('l',-1),('r',1)]:
            sh=pt(torso[0]+sgn*0.16,torso[1]-0.03); joints[f'shoulder_{s}']=sh
            el=pt(sh[0]+sgn*0.10,sh[1]-0.24); joints[f'elbow_{s}']=el
            # wrist pulled to chest by shyness (capacitor leak channel)
            wr=pt(el[0]-sgn*0.16*shy,el[1]+0.16*shy-0.05*(1-shy)); joints[f'wrist_{s}']=wr
            hip=pt(com[0]+sgn*0.09,com[1]-0.05); joints[f'hip_{s}']=hip
            ank=pt(feet[s][0],0.03); joints[f'ankle_{s}']=ank
            knee=pt((hip[0]+ank[0])/2+0.04,(hip[1]+ank[1])/2); joints[f'knee_{s}']=knee
        # occlusion layers: depth order flips with facing sign
        near='l' if facing>=0 else 'r'; far='r' if near=='l' else 'l'
        layers=[f'arm_{far}',f'leg_{far}','back_hair','torso','skirt','head',
                f'leg_{near}',f'arm_{near}','front_hair']
        # secondary springs driven by COM accel proxy -> lag
        for spr,k in [(hair,26.0),(skirt,18.0)]:
            target=-com_v[0]*0.8
            spr[1]+=(k*(target-spr[0])-3.2*spr[1])*dt; spr[0]+=spr[1]*dt
        spacing=abs(com_v[0])*dt; spacings.append(spacing)
        states.append({'frame':t,'intention':{'desire':round(desire,3),'fear':round(fear,3),
          'charge':round(charge,4),'cap':cap,'leak':round(leak,4),'released':released},
          'com':[round(com[0],4),round(com[1],4)],'com_v':[round(com_v[0],4),round(com_v[1],4)],
          'feet':{s:[round(feet[s][0],4),0.0] for s in feet},'planted':dict(planted),
          'support':[round(support[0],4),round(support[1],4)],'step':stepped,
          'joints':joints,'angles_deg':{k:round(v,2) for k,v in ang.items()},
          'occlusion_layers_back_to_front':layers,'facing':facing,
          'secondary':{'hair_angle':round(hair[0],4),'skirt_angle':round(skirt[0],4)},
          'spacing':round(spacing,6),'hold':bool(hold)})
    # invariants
    slide=0.0; prev=None
    for s in states:
        if prev:
            for side in 'lr':
                if not s['step']: slide=max(slide,abs(s['feet'][side][0]-prev['feet'][side][0]))
        prev=s
    com_ok=all(s['support'][0]-0.021<=s['com'][0]<=s['support'][1]+0.021 or s['step'] for s in states)
    limits_ok=all(LIMITS[k][0]<=s['angles_deg'][k]<=LIMITS[k][1] for s in states for k in LIMITS)
    occ_ok=all((s['occlusion_layers_back_to_front'].index('arm_r')<
                s['occlusion_layers_back_to_front'].index('arm_l'))==(s['facing']>=0) for s in states)
    # secondary lag: cross-corr com_v vs hair_angle
    import numpy as np
    v=np.array([s['com_v'][0] for s in states]); ha=np.array([s['secondary']['hair_angle'] for s in states])
    best=(None,0.0)
    for lag in range(0,31):
        if v[:-lag or None].std()<1e-9 or ha[lag:].std()<1e-9: continue
        r=float(np.corrcoef(v[:len(v)-lag] if lag else v,ha[lag:] if lag else ha)[0,1])
        if abs(r)>abs(best[1]): best=(lag,r)
    inv={'planted_slide_max':slide,'com_in_support_or_step':bool(com_ok),
         'joint_limits_ok':bool(limits_ok),'occlusion_consistent':bool(occ_ok),
         'secondary_lag_frames':best[0],'secondary_lag_r':round(best[1],3),
         'spacing_nonconstant':bool(np.std(spacings)>1e-6),
         'charge_gt_leak_before_release':bool(release_frame is not None and
            states[release_frame-1]['intention']['charge']>states[release_frame-1]['intention']['leak']),
         'release_frame':release_frame,'steps':steps}
    inv['all_pass']=bool(slide==0 and com_ok and limits_ok and occ_ok and
        best[0] and best[0]>0 and inv['spacing_nonconstant'] and inv['charge_gt_leak_before_release'])
    return states,inv
def render_svg(states,path,frames=(0,45,75,110,160)):
    """State/silhouette diagnostic ONLY - not her picture."""
    W=180*len(frames); out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="340">',
      '<rect width="100%" height="100%" fill="#111"/>',
      '<text x="8" y="18" fill="#eee" font-size="12">STATE DIAGNOSTIC - not character art</text>']
    bones=[('pelvis','torso'),('torso','head'),('torso','shoulder_l'),('shoulder_l','elbow_l'),
     ('elbow_l','wrist_l'),('torso','shoulder_r'),('shoulder_r','elbow_r'),('elbow_r','wrist_r'),
     ('pelvis','hip_l'),('hip_l','knee_l'),('knee_l','ankle_l'),('pelvis','hip_r'),
     ('hip_r','knee_r'),('knee_r','ankle_r')]
    for i,f in enumerate(frames):
        s=states[f]; ox=i*180+90
        def xy(p): return (ox+p[0]*150,300-p[1]*170)
        x0,y0=xy([s['support'][0],0]); x1,_=xy([s['support'][1],0])
        out.append(f'<line x1="{x0}" y1="300" x2="{x1}" y2="300" stroke="#4caf50" stroke-width="4"/>')
        for a,b in bones:
            ax,ay=xy(s['joints'][a]); bx,by=xy(s['joints'][b])
            out.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#ddd" stroke-width="3"/>')
        cx,cy=xy(s['com']); out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="#ff5252"/>')
        out.append(f'<text x="{ox-40}" y="325" fill="#aaa" font-size="11">f{f} charge {s["intention"]["charge"]:.2f}</text>')
    out.append('</svg>'); open(path,'w').write('\n'.join(out))

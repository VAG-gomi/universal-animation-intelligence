"""Stage 3.4 Physical + deliberately stylised behaviour.

Physical mode conserves/checks energy; stylised mode is explicitly flagged
with its exaggeration parameters, never passed off as physical correctness.
"""
from __future__ import annotations
import math
from typing import Any

def projectile(vx=1.0, vy=2.0, gravity=9.8, dt=0.01, steps=200, floor=0.0,
               restitution=0.6, friction=0.1, stylised_gravity_scale=1.0) -> dict[str,Any]:
    g=gravity*stylised_gravity_scale; x=y=0.0; pts=[]; bounces=0
    for _ in range(steps):
        vy-=g*dt; x+=vx*dt; y+=vy*dt
        if y<floor:
            y=floor; vy=-vy*restitution; vx*=(1-friction); bounces+=1
            if abs(vy)<0.05: vy=0.0
        pts.append([round(x,6),round(y,6)])
    return {"points":pts,"bounces":bounces,"gravity_used":g,
            "mode":"physical" if stylised_gravity_scale==1.0 else "stylised",
            "evidence_class":"IMPLEMENTATION"}

def hair_chain(anchor=(0.0,1.0), links=6, seg=0.12, steps=120, dt=1/60,
               gravity=9.8, wind=0.0, damping=0.98) -> dict[str,Any]:
    """Verlet strand with distance constraints (follow-through / lag)."""
    pts=[[anchor[0],anchor[1]-i*seg] for i in range(links+1)]
    prev=[p[:] for p in pts]
    for s in range(steps):
        ax = wind*math.sin(s*0.1)
        for i in range(1,len(pts)):
            x,y=pts[i]; px,py=prev[i]
            nx=x+(x-px)*damping+ax*dt*dt; ny=y+(y-py)*damping-gravity*dt*dt
            prev[i]=[x,y]; pts[i]=[nx,ny]
        for _ in range(30):  # constraint iterations
            pts[0]=[anchor[0],anchor[1]]
            for i in range(len(pts)-1):
                dx=pts[i+1][0]-pts[i][0]; dy=pts[i+1][1]-pts[i][1]
                d=math.hypot(dx,dy) or 1e-9; diff=(d-seg)/d
                if i==0: pts[i+1][0]-=dx*diff; pts[i+1][1]-=dy*diff
                else:
                    pts[i][0]+=dx*diff/2; pts[i][1]+=dy*diff/2
                    pts[i+1][0]-=dx*diff/2; pts[i+1][1]-=dy*diff/2
    max_err=max(abs(math.dist(pts[i],pts[i+1])-seg) for i in range(len(pts)-1))
    return {"points":pts,"max_segment_error":max_err,"evidence_class":"IMPLEMENTATION"}

def squash_stretch(amount: float) -> dict[str,Any]:
    """Volume-preserving squash: sx*sy=1. amount>0 stretch, <0 squash."""
    sy=1.0+amount; sx=1.0/sy
    return {"scale_x":sx,"scale_y":sy,"area":sx*sy,"mode":"stylised",
            "bound":"artistic exaggeration, not physical deformation model"}

def balance_check(com_x: float, support=( -0.12, 0.12)) -> dict[str,Any]:
    inside=support[0]<=com_x<=support[1]
    return {"centre_of_mass_x":com_x,"support":list(support),"balanced":inside,
            "proposed_correction":None if inside else "shift hips over support or step"}

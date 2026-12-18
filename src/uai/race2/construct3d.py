"""3D construction + editable roundtrip (protocol sections 4-5)."""
from __future__ import annotations
import json, math
from pathlib import Path
import numpy as np
from ..real_motion.bvh import parse_bvh, forward_kinematics

def bvh_to_project(bvh, source=""):
    def joint_dict(j):
        return {"name":j.name,"offset":[float(v) for v in j.offset],
          "channels":list(j.channels),"channel_start":j.channel_start,
          "end_site_offset":([float(v) for v in j.end_site_offset]
                             if j.end_site_offset is not None else None),
          "children":[joint_dict(c) for c in j.children]}
    return {"format":"uai-project-3d","version":"1.0","editable":True,
      "source":source,"fps":float(bvh.fps),"frame_time":float(bvh.frame_time),
      "units":"bvh_file_units","root":joint_dict(bvh.root),
      "frames":[[float(v) for v in row] for row in bvh.frames],
      "notes":"Edit frames/root and re-export BVH; capsule OBJ is derived."}

def project_to_bvh_text(project):
    lines=["HIERARCHY"]
    def emit(j,depth,kind):
        pad="  "*depth
        lines.append(f"{pad}{kind} {j['name']}"); lines.append(f"{pad}{{")
        o=j["offset"]; lines.append(f"{pad}  OFFSET {o[0]:.6f} {o[1]:.6f} {o[2]:.6f}")
        if j["channels"]:
            lines.append(f"{pad}  CHANNELS {len(j['channels'])} "+" ".join(j["channels"]))
        for c in j["children"]: emit(c,depth+1,"JOINT")
        if j.get("end_site_offset"):
            e=j["end_site_offset"]
            lines.append(f"{pad}  End Site"); lines.append(f"{pad}  {{")
            lines.append(f"{pad}    OFFSET {e[0]:.6f} {e[1]:.6f} {e[2]:.6f}")
            lines.append(f"{pad}  }}")
        lines.append(f"{pad}}}")
    emit(project["root"],0,"ROOT")
    lines.append("MOTION"); lines.append(f"Frames: {len(project['frames'])}")
    lines.append(f"Frame Time: {project['frame_time']:.8f}")
    for row in project["frames"]:
        lines.append(" ".join(f"{v:.6f}" for v in row))
    return "\n".join(lines)+"\n"

def capsule_obj(positions, parents, radius=1.2, sides=8):
    """8-sided prism per bone. positions dict name->vec3 (one frame),
    parents dict name->parent name or None. Returns OBJ text + stats."""
    verts=[]; faces=[]
    for name,parent in parents.items():
        if parent is None: continue
        a=np.asarray(positions[parent],float); b=np.asarray(positions[name],float)
        axis=b-a; L=np.linalg.norm(axis)
        if L==0: continue
        axis/=L
        ref=np.array([0.,0.,1.]) if abs(axis[2])<0.9 else np.array([0.,1.,0.])
        u=np.cross(axis,ref); u/=np.linalg.norm(u); v=np.cross(axis,u)
        base=len(verts)
        for c in (a,b):
            for i in range(sides):
                th=2*math.pi*i/sides
                verts.append(c+radius*(math.cos(th)*u+math.sin(th)*v))
        for i in range(sides):
            j=(i+1)%sides
            faces.append((base+i,base+j,base+sides+j))
            faces.append((base+i,base+sides+j,base+sides+i))
    lines=["# UAI capsule-proxy mesh (derived, not final art)"]
    lines+=["v "+" ".join(f"{c:.6f}" for c in v) for v in verts]
    lines+=["f "+" ".join(str(i+1) for i in f) for f in faces]
    finite=all(np.all(np.isfinite(v)) for v in verts)
    idx_ok=all(0<=i<len(verts) for f in faces for i in f)
    return "\n".join(lines)+"\n",{"vertices":len(verts),"faces":len(faces),
      "finite":bool(finite),"face_indices_in_range":bool(idx_ok),
      "bones":len(faces)//(2*sides)}

def bone_constancy(bvh):
    """Max bone-length deviation across frames (FK), parent-child pairs."""
    parents={j.name:j.parent for j in bvh.joints}
    lengths={}
    maxdev=0.0
    for fi in range(len(bvh.frames)):
        pos=forward_kinematics(bvh,fi)
        for name,parent in parents.items():
            if parent is None: continue
            L=float(np.linalg.norm(pos[name]-pos[parent]))
            if name not in lengths: lengths[name]=L
            maxdev=max(maxdev,abs(L-lengths[name]))
    return maxdev,parents

"""Race30 step2 identity/anatomy. Protocol d583ffb3 pre-registered."""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path.home()/"workspace/uai/src"))
from uai.race6.identity_hand import (descriptor_v2, descriptor_v2_distance,
                                     synthetic_gt_hands, evaluate_hand_v2)
ROOT = Path.home()/"workspace/uai"; HOME = Path.home()
CLIPS = ["idle","making_something","milestone_level_up","waking","working"]

def auroc(gen, dec):
    wins = sum(1 for g in gen for d in dec if g < d) + 0.5*sum(1 for g in gen for d in dec if g == d)
    return wins/(len(gen)*len(dec))

def main():
    ref = descriptor_v2(Image.open(HOME/"workspace/user/files/1002039962_0_qw60.jpg"))
    genuine, decoy, items = [], [], []
    def add(img, kind, name):
        dist = descriptor_v2_distance(ref, descriptor_v2(img))["combined"]
        (genuine if kind=="genuine" else decoy).append(dist)
        items.append({"name":name,"kind":kind,"distance":dist})
        return img
    sheet = []
    for c in CLIPS:
        frames = sorted((ROOT/f"examples/race11/frames/{c}").glob("*.png"))[::10][:12]
        for i,fp in enumerate(frames):
            img = Image.open(fp).convert("RGB")
            add(img,"genuine",f"{c}_{i}")
            if i==0: sheet.append((c,img.copy()))
    for name,path in [("model_sheet",HOME/"workspace/your_files/uai-model-sheet/model-sheet-v1.webp"),
                      ("turnaround_v1",HOME/"workspace/your_files/uai-pro-a0/turnaround-v1.webp"),
                      ("turnaround_v2",HOME/"workspace/your_files/uai-pro-a0/turnaround-v2.webp")]:
        add(Image.open(path).convert("RGB"),"genuine",name)
    panel = Image.open(HOME/"workspace/user/files/1002040594_0_relx.jpg").convert("RGB")
    add(panel,"decoy","owner_panel_different_girl"); sheet.append(("decoy_panel",panel.copy()))
    w,h = panel.size
    for i,(x,y) in enumerate([(0,0),(w//2,0),(0,h//2),(w//2,h//2)]):
        add(panel.crop((x,y,x+w//2,y+h//2)),"decoy",f"panel_crop{i}")
    base = [sorted((ROOT/f"examples/race11/frames/{c}").glob("*.png"))[0] for c in CLIPS]
    for i in range(12):
        img = Image.open(base[i%5]).convert("HSV")
        arr = np.asarray(img).astype(int); arr[...,0] = (arr[...,0]+85)%256
        add(Image.fromarray(arr.astype(np.uint8),"HSV").convert("RGB"),"decoy",f"hue_rot{i}")
        rgb = np.asarray(Image.open(base[i%5]).convert("RGB"))[...,[2,0,1]]
        add(Image.fromarray(rgb),"decoy",f"chan_perm{i}")
    # anatomy GT hand gate
    gt = synthetic_gt_hands(); hand = {}
    for name,hd in gt.items():
        hand[name] = evaluate_hand_v2(hd)
    valid_ok = all(hand[k].get("verdict",hand[k].get("status","")).upper().startswith("PASS")
                   for k in ("valid_right","valid_left"))
    defects = [k for k in gt if k.startswith("defect")]
    defect_ok = all(not hand[k].get("verdict",hand[k].get("status","")).upper().startswith("PASS")
                    for k in defects)
    # contact sheet
    canvas = Image.new("RGB",(180*len(sheet),210),(20,20,20)); d=ImageDraw.Draw(canvas)
    for i,(name,img) in enumerate(sheet):
        canvas.paste(img.resize((170,170)),(i*180+5,5)); d.text((i*180+8,182),name,fill=(255,255,255))
    canvas.save(ROOT/"examples/race30/identity_contact.png")
    res = {"bars":{"B1_auroc>=0.90":bool(auroc(genuine,decoy)>=0.90),
                   "B2_margin>0":bool(min(decoy)-max(genuine)>0),
                   "B3_median_genuine<decoy":bool(np.median(genuine)<np.median(decoy)),
                   "B4_hand_gt":bool(valid_ok and defect_ok)},
           "auroc":auroc(genuine,decoy),"margin":float(min(decoy)-max(genuine)),
           "genuine":{"n":len(genuine),"median":float(np.median(genuine)),"max":float(max(genuine))},
           "decoy":{"n":len(decoy),"median":float(np.median(decoy)),"min":float(min(decoy))},
           "hand_gate":{k:{kk:vv for kk,vv in v.items() if kk in ("verdict","status","findings")} for k,v in hand.items()},
           "items":items,
           "bound":"descriptor 0 learned params; synthetic decoys labelled; likeness UNKNOWN owner-eye; painted hand accuracy in separate mediapipe run"}
    json.dump(res,open(ROOT/"examples/race30/results.json","w"),indent=1,default=str)
    print(json.dumps({k:res[k] for k in ("bars","auroc","margin","genuine","decoy")},indent=1))
    print("hand:",{k:v.get("verdict",v.get("status")) for k,v in hand.items()})

if __name__=="__main__": main()

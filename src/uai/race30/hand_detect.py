"""B5 painted-frame hand detection, MediaPipe imported model."""
import json
from pathlib import Path
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
ROOT=Path.home()/"workspace/uai"
opts=vision.HandLandmarkerOptions(
 base_options=python.BaseOptions(model_asset_path=str(ROOT/"data/external/mediapipe/hand_landmarker.task")),
 num_hands=2)
det=vision.HandLandmarker.create_from_options(opts)
out={}
for clip in ["idle","making_something","milestone_level_up","waking","working"]:
    frames=sorted((ROOT/f"examples/race11/frames/{clip}").glob("*.png"))[::10][:12]
    counts=[]
    for fp in frames:
        img=mp.Image.create_from_file(str(fp))
        res=det.detect(img)
        counts.append(len(res.hand_landmarks) if res.hand_landmarks else 0)
    out[clip]={"frames":len(frames),"hands_per_frame":counts,
               "detection_rate":sum(c>0 for c in counts)/len(counts)}
res={"B5_painted_hand_detection":out,
     "verdict":"NOT_ESTABLISHED" if sum(v["detection_rate"] for v in out.values())/5<0.5 else "DETECTED_accuracy_UNKNOWN",
     "bound":"imported MediaPipe Apache-2.0, params not claimed, accuracy UNKNOWN no GT"}
json.dump(res,open(ROOT/"examples/race30/hand_detect.json","w"),indent=1)
print(json.dumps(res,indent=1))

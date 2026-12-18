import sys; sys.path.insert(0,'src')
from uai.executive import route
from uai.huar import SceneState,predict_future
from uai.verify import verify
import numpy as np
task="animate hand wave"
print("route",route(task))
s=SceneState(pose=np.zeros((1,2)),motion=np.array([[0.1,0.0]]))
print("future",predict_future(s,3))
print(verify(task,{"identity":True,"camera_fixed":True,"timing":False}))

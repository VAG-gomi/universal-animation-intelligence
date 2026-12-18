import sys, os, math, time, unittest, json
sys.path.insert(0, os.path.expanduser('~/workspace/uai/src'))
from uai.race10.engine import *
class T(unittest.TestCase):
 def test_mesh_shared(self):
  self.assertEqual(len(base_vertices()),651); self.assertEqual(len(triangles()),1200)
 def test_identity_deform(self):
  for p in base_vertices()[::50]:
   d=deform(p,{}); self.assertAlmostEqual(d[0],p[0],6)
 def test_spring_lag_overshoot(self):
  sp=Spring(70,7); xs=[sp.step(0.02 if i>=10 else 0) for i in range(120)]
  self.assertGreaterEqual(next(i-10 for i,x in enumerate(xs) if x>0.01),3)
 def test_acts_unique(self):
  for a in ACTS:
   f=run_act(a); u={tuple(round(v,4) for pt in fr[1][::37] for v in pt) for fr in f}
   self.assertGreater(len(u)/len(f),0.95,a)
 def test_area_ratio(self):
  base=base_vertices()
  def area(p,q,r): return abs((q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]))/2
  for a in ACTS:
   for prm,verts in run_act(a):
    for x,y,z in triangles():
     r=area(verts[x],verts[y],verts[z])/area(base[x],base[y],base[z])
     self.assertLess(max(r,1/max(r,1e-9)),2.6,a)
 def test_budget(self):
  t0=time.perf_counter()
  for a in ACTS: run_act(a)
  ms=(time.perf_counter()-t0)/(240*4)*1000; print('pose+mesh ms/frame',round(ms,3)); self.assertLess(ms,1.0)
 def test_demo_no_crossfade(self):
  s=open(os.path.expanduser('~/workspace/uai/examples/race10/demo.html')).read()
  self.assertNotIn('globalAlpha',s); self.assertIn('drawElements',s)
 def test_results_exist(self):
  r=json.load(open(os.path.expanduser('~/workspace/uai/examples/race10/results.json')))
  self.assertEqual(r['_bars']['seam_gap'],0.0)
if __name__=='__main__': unittest.main()

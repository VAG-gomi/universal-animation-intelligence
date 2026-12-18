import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..','src'))
from uai.race9.rig import placements, render, SPEC
from uai.race8 import engine
class Race9(unittest.TestCase):
    def test_exactly_two_hands_every_frame(self):
        for act,spec in engine.ACTS.items():
            for f in range(0,spec['frames'],7):
                pl,_=placements(act,f)
                hands=[p for p in pl if p[0].startswith('hand_')]
                self.assertEqual(len(hands),2,(act,f))
    def test_parts_exist_painted(self):
        for n in SPEC:
            p=os.path.join(os.path.dirname(__file__),'..','examples','race9','parts',n+'.png')
            self.assertTrue(os.path.getsize(p)>5000,n)
    def test_render_nonempty_and_unique(self):
        a,_,_=render('idle',10); b,_,_=render('idle',40)
        self.assertNotEqual(a.tobytes(),b.tobytes())
    def test_demo_no_crossfade_no_vector_girl(self):
        h=open(os.path.join(os.path.dirname(__file__),'..','examples','race9','demo.html')).read()
        self.assertNotIn('globalAlpha',h)
        self.assertIn('drawImage',h)
        # only canvas shape calls: ground ellipse + skeleton lines
        self.assertEqual(h.count('ellipse'),1)
if __name__=='__main__': unittest.main()

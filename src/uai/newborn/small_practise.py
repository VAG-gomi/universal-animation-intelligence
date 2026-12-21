"""Tiny practise substrate P3: 3 learned scalars, no test label."""
import numpy as np
K=12; TAU=np.arange(1,12)
PHI=4*(1-np.exp(-TAU/4)); PSI=1-np.exp(-TAU/10)
BOX=np.array([1.5,1.5,1.0])

def features(path):
    """path (15,K,2) rel start -> F (11,K,2,3), base (K,2), abstain"""
    p=path[:4]; v=(p[3]-p[0])/3.0; vbar=v.mean(0); w=v-vbar
    F=np.empty((11,K,2,3))
    F[...,0]=PHI[:,None,None]*vbar[None,None,:]
    F[...,1]=PHI[:,None,None]*w[None,:,:]
    F[...,2]=-PSI[:,None,None]*p[3][None,:,:]
    abstain=float(np.linalg.norm(v,axis=1).mean())<0.05
    return F,p[3].copy(),abstain

def predict(theta,path):
    F,base,ab=features(path)
    if ab: return np.repeat(base[None],11,0),True
    return base[None]+F@theta,False

class Tiny:
    def __init__(self,eta=0.3):
        self.theta=np.zeros(3); self.eta=eta; self.presentations=0
    def present(self,path):
        F,base,ab=features(path); self.presentations+=1
        if ab: return
        pred=base[None]+F@self.theta; err=pred-path[4:]
        # Huber grad wrt theta: mean over scalars
        g=np.clip(err,-3,3)
        grad=np.einsum('tki,tkij->j',g,F)/err.size
        denom=4.0+float((F**2).sum(axis=(0,1,2)).mean())
        d=-self.eta*grad/denom*264.0  # NLMS: undo mean over scalars
        n=np.linalg.norm(d)
        if n>0.02: d*=0.02/n
        self.theta=np.clip(self.theta+d,0,BOX)
    def train(self,paths,epochs,mode="spaced",seed=0,checkpoints=()):
        rng=np.random.default_rng(seed); snaps={}
        start=self.presentations; total=epochs*len(paths)
        for e in range(epochs):
            if mode=="massed" and e==0:
                order=np.repeat(np.arange(len(paths)),epochs)
                for i in order:
                    self.present(paths[i])
                    if self.presentations in checkpoints: snaps[self.presentations]=self.theta.copy()
                break
            order=rng.permutation(len(paths)) if mode=="spaced" else np.arange(len(paths))
            for i in order:
                self.present(paths[i])
                if self.presentations in checkpoints: snaps[self.presentations]=self.theta.copy()
        assert self.presentations-start==total
        return snaps

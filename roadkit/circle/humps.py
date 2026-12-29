# humps.py : takes false humps (leftover bushes or roofs in the height data) out of data/ground.npz; ground.py runs it at the end.  FLAT=(from s, to s, from l, to l)
import sys; sys.path.insert(0,'circle'); from world import *; from scipy.interpolate import LinearNDInterpolator as LI
from fixes import FLAT
z=dict(np.load('data/ground.npz')); P=z['P']; T=z['T']; g=np.isin(z['cl'],['road','side','grav']); fix=np.zeros(len(P),bool); fix[T[g].ravel()]=True
for a,b,l0,l1 in FLAT:
    c=XP[(a+b)//2]; k=np.where(np.hypot(P[:,0]-c[0],P[:,2]-c[1])<70)[0]; s,l,d=proj(P[k][:,[0,2]].astype(float),4); i=(s>a)&(s<b)&(l>l0)&(l<l1)&~fix[k]; rim=(s>a-4)&(s<b+4)&(l>l0-2.5)&(l<l1+4)&~i; f=LI(np.c_[s,l][rim],P[k][rim,1]); y=f(np.c_[s,l][i]); ok=np.isfinite(y); o=P[k[i],1].copy(); P[k[i][ok],1]=np.minimum(y,o+.3)[ok]; print(a,b,'points',int(ok.sum()),'lowered up to %.1f m'%float((o-P[k[i],1]).max()))
nn=np.zeros_like(P); t=P[T]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); [np.add.at(nn,T[:,a],g) for a in range(3)]; z['nn']=nn/np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; z['P']=P; np.savez('data/ground.npz',**z)

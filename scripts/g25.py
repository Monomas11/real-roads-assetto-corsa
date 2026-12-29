# grows blocks of trees in parallel (no heavy imports), and helpers shared by both halves
import sys; sys.path.insert(0,'scripts'); import numpy as np; import tree25 as T
def yes(p,s): return np.ones(len(p),bool)
def grow(job):
    key,rows,seed=job; r=np.random.default_rng(seed); ml,mb=T.M(),T.M()
    for x,y,z,H,W,k,nq in rows: T.tree(ml,mb,(x,y,z),H,W,int(k),int(nq),r,yes,True)
    return key,np.vstack(ml.v),np.vstack(ml.i).astype('i4'),np.vstack(mb.v),np.vstack(mb.i).astype('i4')
def keep(V,ok):       # quads (4 corners, 4 triangles) that stay
    q=V.reshape(-1,4,11)[ok]; I=(np.arange(len(q))[:,None,None]*4+np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]])).reshape(-1,3); return q.reshape(-1,11),I
def quad(V): q=V[:,:3].reshape(-1,4,3).astype(float); c=q.mean(1); return c,np.linalg.norm(q-c[:,None],axis=2).max(1)
KM=np.array([0,1,2,3,3,0])
def remap(V):         # leaf cards made for the old picture sheet -> the new sheet
    q=V.reshape(-1,4,11).copy(); uo=q[:,:,6]; vo=q[:,:,7]; B=(uo.mean(1)>.5).astype(int); u=(uo-.5*B[:,None])*8; c=np.floor(u.mean(1)).astype(int); fu=u-c[:,None]; w=vo*4; rr=np.floor(w.mean(1)).astype(int); fv=w-rr[:,None]; cell=(rr%2)*4+c; k=KM[np.clip(cell,0,5)]; q[:,:,6]=(k[:,None]+fu)/8; q[:,:,7]=((rr//2)*2+B)[:,None]/4+fv/4; return q.reshape(-1,11)

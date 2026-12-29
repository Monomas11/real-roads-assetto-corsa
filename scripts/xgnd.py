# height of the finished extension ground at any point
import x0; from x0 import *; _dense=x0._dense
_g=np.load('scratchpad/xground.npz'); _P,_T,_cl=_g['P'],_g['T'],_g['cl']
_c=_P[_T][:,:,[0,2]].mean(1); _m=tr.query(_c,workers=8)[0]<172; GT=_T[_m]; GC=_cl[_m]; _k=cKDTree(_c[_m]); GN=_g['nn']
def gnd(q,full=False):
    q=np.atleast_2d(np.asarray(q,float)); y=np.full(len(q),np.nan); idx=np.full(len(q),-1); todo=np.arange(len(q))
    for K in(8,40,160):
        j=_k.query(q[todo],k=K,workers=8)[1]
        for a in range(0,len(todo),200000):
            t=todo[a:a+200000]; J=j[a:a+200000]; V=_P[GT[J]]; A,B,C=V[:,:,0],V[:,:,1],V[:,:,2]; x=q[t][:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-5)&(v>-1e-5)&(u+v<1.00001); h=ok.any(1); w=ok.argmax(1); r=np.arange(len(t)); Y=u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1]; y[t[h]]=Y[r,w][h]; idx[t[h]]=J[r,w][h]
        todo=todo[np.isnan(y[todo])]
        if not len(todo): break
    return (y,idx) if full else y
def gnorm(idx): t=_P[GT[idx]]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); return g/np.linalg.norm(g,axis=1)[:,None]

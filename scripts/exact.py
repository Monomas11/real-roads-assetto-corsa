import numpy as np; from scipy.spatial import cKDTree
def surfx(R,q,top=True):     # exact highest surface at each point: every triangle that can cover the point is tested
    R=np.asarray(R,float); q=np.asarray(q,float); out=np.full(len(q),np.nan); lo_,hi_=q.min(0)-.01,q.max(0)+.01; X=R[:,:,[0,2]]; k=((X.max(1)>=lo_)&(X.min(1)<=hi_)).all(1); R=R[k]; X=X[k]; c=(X.max(1)+X.min(1))/2; r=np.linalg.norm(X-c[:,None],axis=2).max(1); qt=cKDTree(q)
    for a in range(0,len(R),20000):
        L=qt.query_ball_point(c[a:a+20000],r[a:a+20000]+1e-6); m=np.fromiter(map(len,L),int,len(L))
        if not m.sum(): continue
        j=np.concatenate([np.asarray(x,int) for x in L if len(x)]); t=np.repeat(np.arange(a,a+len(L)),m); T=R[t]; p=q[j]; A,B,C=T[:,0],T[:,1],T[:,2]; e=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]); ok=abs(e)>1e-9; e=np.where(ok,e,1); u=((B[:,2]-C[:,2])*(p[:,0]-C[:,0])+(C[:,0]-B[:,0])*(p[:,1]-C[:,2]))/e; v=((C[:,2]-A[:,2])*(p[:,0]-C[:,0])+(A[:,0]-C[:,0])*(p[:,1]-C[:,2]))/e; ok&=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); y=u*A[:,1]+v*B[:,1]+(1-u-v)*C[:,1]; z=np.full(len(q),-1e9); np.maximum.at(z,j[ok],y[ok]); z[z<-1e8]=np.nan; out=np.fmax(out,z)
    return out

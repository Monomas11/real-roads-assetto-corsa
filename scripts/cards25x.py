import numpy as np
from kw import v11
def boxes(A,nc):
    a=A[...,3]>90; w=a.shape[1]//nc; o=[]
    for i in range(nc): B=a[:,i*w:(i+1)*w]; y=np.where(B.any(1))[0]; x=np.where(B.any(0))[0]; o.append(((i*w+x[0])/a.shape[1],(i*w+x[-1]+1)/a.shape[1],y[0]/a.shape[0],(y[-1]+1)/a.shape[0],(x[-1]-x[0])/(y[-1]-y[0])))
    return np.array(o)
def xcards(p,H,cell,bx,ang,r):      # two crossed pictures per tree, turned towards the road
    b=bx[cell]; w=H*b[:,4]; Vs=[];Is=[];n=len(p); at=0
    for e in(-1,1):
        fl=r.random(n)<.5; th=ang+np.pi/2+e*np.radians(38)+r.normal(0,.1,n); x=np.c_[np.cos(th),0*th,np.sin(th)]*w[:,None]*.5; h=np.c_[0*H,H,0*H]; Q=np.stack([p-x,p+x,p+x+h,p-x+h],1); nv=np.array([0,.8,0])+np.stack([-x,x,x,-x],1)/np.maximum(w,.1)[:,None,None]*1.2; u0,u1=np.where(fl,b[:,1],b[:,0]),np.where(fl,b[:,0],b[:,1]); uv=np.stack([np.c_[u0,b[:,3]],np.c_[u1,b[:,3]],np.c_[u1,b[:,2]],np.c_[u0,b[:,2]]],1); Vs.append(v11(Q.reshape(-1,3),nv.reshape(-1,3),uv.reshape(-1,2))); Is.append((np.arange(n)[:,None,None]*4+np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]])).reshape(-1,3)+at); at+=4*n
    return np.vstack(Vs),np.vstack(Is)

# across.py : large triangles (longest side over 2.5 m) that cut through the driving space (0.4-3.6 m over the road, within 2.6 m of the middle), and cards of plants with an impossible size.  All files
import sys,glob,os; sys.path[:0]=['circle','scripts']; import numpy as np; from concurrent.futures import ProcessPoolExecutor
def one(f):
    from kn5full import read,walk; from world import XP,RY as H,tr; O=[]
    for o,_,_ in walk(read(f,False).root):
        if o.type!=2 or not len(o.i): continue
        T=np.asarray(o.v)[np.asarray(o.i).reshape(-1,3)][:,:,:3].astype(float) if np.ndim(o.i)==1 or np.shape(o.i)[-1]!=3 else np.asarray(o.v)[o.i][:,:,:3].astype(float)
        E=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1); k=E>2.5
        if not k.any(): continue
        T=T[k]; E=E[k]; c=T[:,:,[0,2]].mean(1); d,_=tr.query(c); k=d<E+3
        for t,e in zip(T[k],E[k]):
            n=min(60,int(e/.6)+2); a,b=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,n)); m=a+b<=1; a,b=a[m][:,None],b[m][:,None]; q=t[0]*(1-a-b)+t[1]*a+t[2]*b; d,i=tr.query(q[:,[0,2]]); h=q[:,1]-H[i]; w=(d<2.6)&(h>.4)&(h<3.6)
            if w.any(): O.append((round(float(np.median(i[w]))/1000,3),os.path.basename(f),o.name,round(float(e),1)))
    return O
if __name__=='__main__':
    R=[]
    with ProcessPoolExecutor(12) as ex:
        for x in ex.map(one,sorted(glob.glob('out/track/*.kn5'),key=lambda f:-os.path.getsize(f))): R+=x
    from collections import Counter; C=Counter((round(a,2),b,c) for a,b,c,_ in R); print('large faces across the lane',len(R)); [print(k,n,max(e for a,b,c,e in R if (round(a,2),b,c)==k)) for k,n in sorted(C.items())[:60]]

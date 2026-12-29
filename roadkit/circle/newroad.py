# newroad.py : the height data is older than some rebuilt stretches.  A second search starts from the map line instead of the heights; where the paint in the photo clearly fits it better, it wins -> data/line.npz.  Order: line, newroad, fixline
import sys; sys.path.insert(0,'circle'); from line import *; from scipy.spatial import cKDTree
from fixes import NEWROAD_OK; OK=NEWROAD_OK or []
def piece2(a):
    Q=smooth(resample(np.load('data/route0.npy'),DS),14); n=len(Q); p,q=max(0,a-300),min(n,a+10300); Q=Q[p:q]; l=np.arange(-7.5,7.51,.125)
    for cw,sg in((3.,16),(1.2,10),(.7,8)): S=photo(Q[:,None]+right(Q,6)[:,None]*l[None,:,None]); C,L,H,tc,tL,tH=detect(S,l,cw); t=uf(np.clip((tc-.03)/.05,0,1),61); m=g1(C*t,sg)/np.maximum(g1(t+.15,sg),1e-6); Q=Q+right(Q,6)*m[:,None]
    i=slice(a-p,min(n,a+10000)-p); return Q[i],C[i],L[i],H[i],tc[i],tL[i],tH[i]
if __name__=='__main__':
    z=dict(np.load('data/line.npz')); 
    if 'newroad' in z or 'fixed' in z: sys.exit('run line.py first')
    n=len(z['Q'])
    with ProcessPoolExecutor(8) as ex: P=list(ex.map(piece2,range(0,n,10000)))
    B=dict(zip(('Q','C','L','H','tc','tL','tH'),[np.concatenate([p[k] for p in P]) for k in range(7)])); sc=lambda a:uf(np.clip(a['tc'],0,.15)*1.4+np.clip(a['tL'],0,.15)+np.clip(a['tH'],0,.15),101); d=np.hypot(*(B['Q']-z['Q']).T); a,b=sc(z),sc(B); w=(uf(d,41)>1.)&(b>a*1.12+.012)&(uf(B['tc'],101)>.035); w=mf(w.astype(int),61)>0; w=uf(w.astype(float),61)>.01
    g=np.where(w)[0]; G=[q for q in np.split(g,np.where(np.diff(g)>1)[0]+1) if len(q) and d[q].max()>1.]; no=[round(float(q.mean())/2000,2) for q in G if not any(q[0]/2000-.03<=k<=q[-1]/2000+.03 for k in OK)]; G=[q for q in G if any(q[0]/2000-.03<=k<=q[-1]/2000+.03 for k in OK)]; print('not taken',no)
    for q in G: print('km %.2f-%.2f apart up to %.1f m, paint score %.3f -> %.3f'%(q[0]/2000,q[-1]/2000,d[q].max(),a[q].mean(),b[q].mean()))
    m=np.zeros(n); 
    for q in G: m[q]=1
    m=g1(m,12); z['Q']=z['Q']*(1-m[:,None])+B['Q']*m[:,None]; k=m>.5; 
    for c in('C','L','H','tc','tL','tH'): z[c]=np.where(k,B[c],z[c])
    z['newroad']=m; np.savez('data/line.npz',**z); print('changed %.2f km'%(k.sum()/2000))

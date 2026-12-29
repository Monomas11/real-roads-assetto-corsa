# edges.py : asphalt edges without paint: from colour (grey against green) and from the end of the flat strip in the heights -> data/edges.npz ; compares with the painted lines
import sys; sys.path.insert(0,'circle'); from line import *; from scipy.ndimage import percentile_filter as pf
l=np.arange(-7.5,7.51,.125); K=len(l); c0=K//2
def piece(a):
    Q=np.load('data/line.npz')['Q']; n=len(Q); p,q=max(0,a-200),min(n,a+10200); Q=Q[p:q]; r=right(Q,6); X=Q[:,None]+r[:,None]*l[None,:,None]; S=uf(photo(X),7,axis=0); m=S.mean(2); g=(S[:,:,1]-(S[:,:,0]+S[:,:,2])/2)/(m+12); t=np.abs(np.gradient(m,axis=1)); mid=abs(l)<1.5; ref=uf(np.median(g[:,mid],1),31)
    D=g-ref[:,None]; ok=S[:,mid].mean((1,2))>3
    H=dem(X); H=H-H[:,mid].mean(1,keepdims=True); cf=(H[:,mid]*l[mid]).sum(1)/(l[mid]**2).sum(); H=uf(H-cf[:,None]*l,9,axis=0); out=[]
    for sg in(-1,1):
        J=c0+sg*np.arange(int(1.5/.125),c0); cv=D[:,J]; far=np.percentile(cv,85,axis=1); th=np.clip(far*.5,.035,.12); hit=uf((cv>th[:,None]).astype(float),5,axis=1)>.55; e=np.where(hit.any(1),hit.argmax(1),len(J)-1)*.125+1.5; hh=abs(H[:,J])>.09; f=np.where(hh.any(1),hh.argmax(1),len(J)-1)*.125+1.5
        e=np.where(ok,e,np.nan); out+=[e,f]
    i=slice(a-p,min(n,a+10000)-p); return [o[i] for o in out]
if __name__=='__main__':
    z=np.load('data/line.npz'); n=len(z['Q'])
    with ProcessPoolExecutor(8) as ex: P=list(ex.map(piece,range(0,n,10000)))
    cL,hL,cR,hR=[np.concatenate([p[k] for p in P]) for k in range(4)]; out={}
    for nm,c,h,w,t in(('L',cL,hL,z['L'],z['tL']),('R',cR,hR,z['H'],z['tH'])):
        ok=np.isfinite(c); c=np.where(ok,c,h); hs=pf(h,60,61); e=np.minimum(pf(c,62,61),hs+.4); e=g1(mf(e,41),8); s=ok&(uf(t,81)>.09); s2=ok&(uf(t,81)<=.03); d=(e-w)[s]; print(nm,'asphalt edge minus painted line: median %.2f, middle half %.2f..%.2f, 5-95%% %.2f..%.2f'%(np.median(d),*np.percentile(d,[25,75,5,95])),'points',s.sum(),'| unpainted width median',np.median(e[s2]).round(2)); out[nm]=e
    np.savez('data/edges.npz',**out)

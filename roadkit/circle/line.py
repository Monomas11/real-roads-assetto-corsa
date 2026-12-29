# line.py : exact road middle and edge lines.  1) flat strip in the height data, 2) painted lines in the aerial photo -> data/line.npz (per 0.5 m, with a trust value)
import sys; sys.path.insert(0,'circle'); from base import *; from scipy.ndimage import uniform_filter1d as uf,median_filter as mf; from concurrent.futures import ProcessPoolExecutor
DS=.5
def dp(Sc,pen):      # best path, one cell sideways per step at most
    n,K=Sc.shape; p=Sc[0].copy(); bk=np.zeros((n,K),'i1'); lo=np.full(K,-9e9); hi=np.full(K,-9e9)
    for r in range(1,n):
        lo[1:]=p[:-1]-pen; hi[:-1]=p[1:]-pen; m=np.maximum(p,np.maximum(lo,hi)); bk[r]=np.where(m==p,0,np.where(m==lo,-1,1)); p=m+Sc[r]
    k=int(p.argmax()); o=np.zeros(n,int)
    for r in range(n-1,-1,-1): o[r]=k; k+=bk[r][k]
    return o
def flat(Q,hw):      # sideways place of the smooth strip, 5 m wide
    l=np.arange(-hw-3,hw+3.01,.25); H=dem(Q[:,None]+right(Q,6)[:,None]*l[None,:,None]); H=np.where(np.isfinite(H),H,0); w=10; n=2*w+1; x=np.arange(-w,w+1)*.25; cs=lambda A:np.cumsum(np.pad(A,((0,0),(1,0))),1); f=lambda A:cs(A)[:,n:]-cs(A)[:,:-n]
    m=H.mean(1,keepdims=True); H=H-m; a=f(H)/n; lc=l[w:-w]; b=(f(H*l)-lc*f(H))/(x*x).sum(); v=f(H*H)/n-a*a-b*b*(x*x).mean(); r=np.sqrt(np.maximum(v,0)); r=uf(np.minimum(r,.5)+.6*np.maximum(0,abs(b)-.09),21,axis=0)
    return lc,r
def resp(S):
    v=S.mean(2).astype(float); col=S[:,:,1]-(S[:,:,0]+S[:,:,2])/2; sh=lambda k:np.roll(v,k,1); a=(sh(4)+sh(5)+sh(6))/3; b=(sh(-4)+sh(-5)+sh(-6))/3; m=(sh(1)+2*v+sh(-1))/4
    q=(m-.5*(a+b)-.35*abs(a-b)-np.maximum(0,col-3)*.5)/(.5*(a+b)+12); q=np.clip(q,-.05,.35); q[:,:8]=q[:,-8:]=-.05; return q
def detect(S,l,cw,w0=2.2,w1=4.4):
    R=resp(S); Rc=uf(R,25,0); Rs=uf(R,9,0); c=np.where(abs(l)<=cw)[0]; dl=l[1]-l[0]; h0,h1=int(w0/dl),int(w1/dl)
    mL=np.max([np.roll(Rs,h,1) for h in range(h0,h1)],0); mR=np.max([np.roll(Rs,-h,1) for h in range(h0,h1)],0)
    C=c[0]+dp((1.3*Rc+.6*mL+.6*mR-.024*np.maximum(0,abs(l)-.4))[:,c],.06); r=np.arange(len(S))
    def side(g): H=np.arange(h0,h1); J=np.clip(C[:,None]+g*H,0,len(l)-1); W=Rs[r[:,None],J]; k=dp(W-.004*(H-h0)*dl,.07); return h0*dl+k*dl,W[r,k]
    L,tL=side(-1); H_,tH=side(1); return l[C],L,H_,Rc[r,C],tL,tH
def piece(a):
    R=np.load('data/route0.npy'); Q=smooth(resample(R,DS),14); n=len(Q); p,q=max(0,a-300),min(n,a+10000+300); Q=Q[p:q]
    for hw,pen in((8,.10),(3,.06)):
        lc,r=flat(Q,hw); k=dp(-r*4-.012*abs(lc),pen); off=g1(lc[k],12); Q=Q+right(Q,6)[:,:]*off[:,None]
    F=r[np.arange(len(r)),k]; Z=Q.copy(); Q=smooth(Q,6); l=np.arange(-7.5,7.51,.125)
    for cw,sg in((1.8,16),(1.,10),(.7,8)):
        S=photo(Q[:,None]+right(Q,6)[:,None]*l[None,:,None]); C,L,H,tc,tL,tH=detect(S,l,cw); t=uf(np.clip((tc-.03)/.05,0,1),61); m=g1(C*t,sg)/np.maximum(g1(t+.15,sg),1e-6); Q=Q+right(Q,6)*m[:,None]
    i=slice(a-p,min(n,a+10000)-p); return Q[i],Z[i],C[i],L[i],H[i],tc[i],tL[i],tH[i],F[i]
if __name__=='__main__':
    R=np.load('data/route0.npy'); n=len(resample(R,DS)); A=list(range(0,n,10000))
    with ProcessPoolExecutor(8) as ex: P=list(ex.map(piece,A))
    Z=[np.concatenate([p[k] for p in P]) for k in range(9)]; np.savez('data/line.npz',**dict(zip(('Q','flat','C','L','H','tc','tL','tH','rough'),Z))); Q,F_,C,L,H,tc,tL,tH,F=Z
    print('points',len(Q)); km=np.arange(len(Q))*DS/1000
    for k in range(0,int(km[-1])+1,2): m=(km>=k)&(km<k+2); print('km %d'%k,'middle line seen %.2f'%(tc[m]>.04).mean(),'edges seen %.2f %.2f'%((tL[m]>.04).mean(),(tH[m]>.04).mean()),'lanes %.2f %.2f'%(np.median(L[m]),np.median(H[m])),'photo-height apart %.2f'%np.median(np.hypot(*(Q-F_)[m].T)),'road roughness cm %.1f'%(100*np.median(F[m])))

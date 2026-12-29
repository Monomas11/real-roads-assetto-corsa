# retilt.py [dry] : short places where the built road leans otherwise than the height scan (by more than 1.5 %) are turned to the scanned tilt, together with everything that stands beside them.  Runs once after join.py / roadclear.py and feeldata.py; run feeldata.py again afterwards
# Only where the scan is clear, not on bridges, not within 40 m of another road of the map; at most 4 %, fading out over 6 m beside the road.  The finished piece from v33 agrees with the scan (99 % within 1 %) and is not touched
import sys,os,glob,json,warnings; sys.path[:0]=['circle','scripts']; from feellib import *; import base; from base import w2d,dem; from scipy.spatial import cKDTree; from concurrent.futures import ProcessPoolExecutor
warnings.simplefilter('ignore'); DEM={'c':'.','o':'../idrija_road_osojnica','d':'../idrija_road_dole'}
def tilt(r):      # built and scanned cross tilt every metre, both as the median over 25 m
    base._D=(np.load(DEM[r.k]+'/dem/G.npy',mmap_mode='r'),np.load(DEM[r.k]+'/dem/Go.npy')); base.FARDEM={}
    s=np.arange(r.n)*1.; L=np.array([-2.,-1.4,-.8,0,.8,1.4,2.]); m=(r.lo+r.hi)/2; q=np.stack([r.at(s,m+l) for l in L],1); y=tops(TRI['road'],q.reshape(-1,2))[0].reshape(r.n,-1); h=dem(w2d(q))-441.09; f=lambda v:(v*L).sum(1)/(L*L).sum()
    tb=f(y); td=np.where(np.ptp(h,1)<.6,f(h),np.nan); td[(r.br>.05)|(abs(np.nanmedian(h-y,1))>.5)]=np.nan; ok=np.isfinite(td)&np.isfinite(tb); W=lambda a:np.lib.stride_tricks.sliding_window_view(np.pad(np.where(ok,a,np.nan),12,constant_values=np.nan),25)
    a,b=W(tb),W(td); return np.nanmedian(a,1),np.nanmedian(b,1),np.nanpercentile(b,75,1)-np.nanpercentile(b,25,1),np.isfinite(b).sum(1)
def plan():
    R={k:Road(k) for k in NM}; Q=[]
    for k in[x for x in 'cod' if x in NM]:
        r=R[k]; a,b,sp,n=tilt(r); d=b-a; ok=(n>15)&(sp<.026)&np.isfinite(d); ok&=np.min([cKDTree(R[x].P).query(r.P)[0] for x in R if x!=k] or [np.full(r.n,99)],0)>40; ok[:40]=ok[-40:]=False; f=ok&(abs(d)>.015); D=np.zeros(r.n); i=np.flatnonzero(f); T=0
        for g in(np.split(i,np.flatnonzero(np.diff(i)>10)+1) if len(i) else []):
            if len(g)>=8: D[g[0]:g[-1]+1]=np.where(ok,np.clip(np.nan_to_num(d),-.04,.04),0)[g[0]:g[-1]+1]; T+=1
        D=g1(D,6.); m=abs(D)>5e-4; print(NM[k],'places',T,'metres %d'%(abs(D)>.01).sum(),'largest %.1f %%'%(abs(D).max()*100)); Q.append(np.c_[r.P,r.rt,(r.lo+r.hi)/2,(r.hi-r.lo)/2,D][m])
    return np.vstack(Q) if sum(map(len,Q)) else np.zeros((0,7))
def bend(x,Q,t):      # height change at the points x (n,3)
    d,i=t.query(x[:,[0,2]],distance_upper_bound=12.); y=np.zeros(len(x)); m=np.isfinite(d)
    if m.any():
        i=i[m]; e=x[m][:,[0,2]]-Q[i,:2]; l=(e*Q[i,2:4]).sum(1)-Q[i,4]; w=Q[i,5]; u=np.clip(1-(abs(l)-w)/6,0,1); al=abs(e[:,0]*-Q[i,3]+e[:,1]*Q[i,2]); y[m]=Q[i,6]*np.clip(l,-w,w)*u*u*(3-2*u)*(al<1.5)
    return y
def one(a):
    f,Q=a; from kn5full import read,walk; from feellib import save; t=cKDTree(Q[:,:2]); k=read(f); n=0
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.v): continue
        assert np.allclose(M[:3,:3],np.eye(3),atol=1e-6) or not n
        v=np.asarray(o.v); x=v[:,:3].astype(float)@M[:3,:3]+M[3,:3]; y=bend(x,Q,t)
        if abs(y).max()<1e-4: continue
        if not np.allclose(M[:3,:3],np.eye(3),atol=1e-6): continue
        v=v.copy(); v[:,1]+=y; o.v=v; p=v[:,:3]; c=(p.min(0)+p.max(0))/2; o.sphere=(*map(float,c),float(np.linalg.norm(p-c,axis=1).max())); n+=1
    if n: save(f,k)
    return os.path.basename(f),n
if __name__=='__main__':
    Q=plan(); np.save('out/feel/tilt.npy',Q); len(Q) or (print('nothing to turn'),sys.exit(0)); print('height change at the edge at most %.0f mm'%(abs(Q[:,6]*Q[:,5]).max()*1000))
    if 'dry' not in sys.argv:
        with ProcessPoolExecutor(int(os.environ.get('WORK','6'))) as e: L=[x for x in e.map(one,[(f,Q) for f in sorted([f for f in glob.glob(F+'*.kn5') if 'feel_' not in f],key=os.path.getsize,reverse=True)]) if x[1]]
        print('files changed',len(L),'meshes',sum(x[1] for x in L))

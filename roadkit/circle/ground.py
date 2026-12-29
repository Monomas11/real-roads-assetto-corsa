# ground.py : one ground mesh without gaps along the new road (points: road grid, asphalt edges, coarser with distance) -> data/ground.npz.  python circle/ground.py [first_km last_km]
import sys,time; sys.path.insert(0,'circle'); from world import *; from scipy.spatial import Delaunay; from contourpy import contour_generator; from concurrent.futures import ProcessPoolExecutor
import d0,lay; import gzip,warnings,glob,os; TL=100; RES=.5; NEAR=200
def srtm(e):      # coarse public heights for places without LiDAR
    from tm3794 import tm
    global _S
    try: _S
    except NameError:
        T_={os.path.basename(f)[:7]:np.frombuffer(gzip.open(f).read(),'>i2').reshape(3601,3601).astype('f4') for f in glob.glob('dem/srtm/*.hgt.gz')}; la0,lo0=ROAD['centre']
        la,lo_=[a.ravel() for a in np.meshgrid(np.linspace(la0-.35,la0+.35,30),np.linspace(lo0-.5,lo0+.5,30),indexing='ij')]; X=np.c_[tm(la,lo_)]; m0=X.mean(0); B=lambda e:(lambda x,y:np.stack([np.ones_like(x),x,y,x*x,x*y,y*y,x**3,x*x*y,x*y*y,y**3],1))(*(((e-m0)/1e4).T)); _S=(T_,B,np.linalg.lstsq(B(X),la,rcond=None)[0],np.linalg.lstsq(B(X),lo_,rcond=None)[0])
    T_,B,a,b=_S; b_=B(e); la,lo_=b_@a,b_@b; o=np.zeros(len(e)); K=np.char.add(np.char.mod('N%02d',np.floor(la).astype(int)),np.char.mod('E%03d',np.floor(lo_).astype(int)))
    for k in np.unique(K): m=K==k; o[m]=mc(T_[str(k)],[(np.floor(la[m])+1-la[m])*3600,(lo_[m]-np.floor(lo_[m]))*3600],order=1,mode='nearest')
    return o
def tile_(k):
    a=np.array(k,float)*TL; g=np.arange(-6,TL+6.01,RES); X,Z=np.meshgrid(a[0]+g,a[1]+g); q=np.c_[X.ravel(),Z.ravel()]; m8=len(g); ci=np.minimum(np.arange(0,m8+7,8),m8-1); cq=np.c_[X[np.ix_(ci,ci)].ravel(),Z[np.ix_(ci,ci)].ravel()]; cA,cG=[v.reshape(len(ci),-1) for v in fields(cq,1)[:2]]; out=[]
    if min(abs(cA).min(),abs(cG).min())>8 and cA.min()>0 and cG.min()>0: return np.zeros((0,3))
    w=[np.arange(m8)/8]*2; W_=np.meshgrid(*w,indexing='ij'); A,G=[mc(v,W_,order=1,mode='nearest').ravel() for v in(cA,cG)]; near=np.minimum(abs(A),abs(G))<7; A[near],G[near]=fields(q[near],1)[:2]      # exact only close to an edge
    for c_,V in enumerate((A,G)):
        if not (V.min()<0<V.max()): continue
        for c in contour_generator(X,Z,V.reshape(X.shape)).lines(0.):
            L=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
            if L[-1]<3: continue
            st=1. if np.median(tr.query(c)[0])<14 else 1.6; t=np.linspace(0,L[-1],max(3,int(L[-1]/st))+1); p=np.c_[np.interp(t,L,c[:,0]),np.interp(t,L,c[:,1])]; i=((p>=a)&(p<a+TL)).all(1); out.append(np.c_[p[i],np.full(i.sum(),c_)])
    return np.vstack(out) if out else np.zeros((0,3))
def despike(P2,y,d):      # small steep heaps in the height data (parked trucks, house corners) : higher than everything 4-8 m around them -> cut down to that height
    k=np.where((d<120)&(d>4.5))[0]; q=P2[k]; b=np.floor(q/1.5).astype(int); T=cKDTree(P2); a=np.arange(16)/16*2*np.pi; R=np.stack([T.query(q+np.c_[np.cos(x),np.sin(x)]*w,workers=8)[1] for x in a for w in(4.5,6.5)],1); m=y[R].reshape(len(k),16,2).max(2); top=np.sort(m,1)[:,-3]; hi_=y[k]-top>.75; y=y.copy(); print('heaps cut',int(hi_.sum()),'highest %.1f'%(y[k]-top).max(),sorted(set((proj(q[hi_],4)[0]//50*50).astype(int).tolist()))[:60]); y[k[hi_]]=top[hi_]; return y
if __name__=='__main__':
    t0=time.time(); warnings.filterwarnings('ignore'); part=len(sys.argv)>2; s0,s1=(float(sys.argv[1])*1000,float(sys.argv[2])*1000) if part else (0,n); LOC=XP[int(s0):int(s1)]; FAR=700 if part else 2200
    g=np.floor(np.vstack([LOC[::8]+[a,b] for a in(-90,0,90) for b in(-90,0,90)])/TL).astype(int); K=[tuple(k) for k in np.unique(g,axis=0)]
    with ProcessPoolExecutor(12) as ex: C=np.vstack(list(ex.map(tile_,K,chunksize=6)))
    C=C[keep(C[:,:2],8)>-2.4]; C=C[np.argsort(C[:,2],kind='stable')]; dead=np.zeros(len(C),bool); pr=cKDTree(C[:,:2]).query_pairs(.45,output_type='ndarray'); pr=pr[~((C[pr[:,0],2]==C[pr[:,1],2])&(abs(pr[:,0]-pr[:,1])==1))]; dead[pr.max(1)]=1; C=C[~dead]; i_=np.where((C[1:,2]==C[:-1,2])&(np.hypot(*(C[1:,:2]-C[:-1,:2]).T)<2.2))[0]; MH=np.hypot(*(C[i_+1,:2]-C[i_,:2]).T)/2; TM=cKDTree((C[i_+1,:2]+C[i_,:2])/2)
    def clear(q): d_,j_=TM.query(q,k=3,workers=8); return ~(d_<MH[np.minimum(j_,len(MH)-1)]+.03).any(1)      # a point inside the circle over a piece of edge would cut a tooth into it
    EX=np.vstack([d0.extra(),lay.extra(C[:,:2])]); EX=EX[(cKDTree(C[:,:2]).query(EX)[0]>.4)&clear(EX)]; TC=cKDTree(np.vstack([C[:,:2],EX])); print('extra points km 0-2',len(EX)); print('tiles',len(K),'edge points',len(C),'%.0fs'%(time.time()-t0),flush=True)
    s=np.arange(s0,min(s1,n-1),1.); w=it(hi,s)-it(lo,s); m=np.maximum(3,np.round((w-1.12)/1.12).astype(int)); R=np.vstack([at(s[m==k],it(lo,s[m==k])+.56+(w[m==k]-1.12)*j/k) for k in np.unique(m) for j in range(k+1)]); ex_=[] if 1 else [np.c_[np.linspace(*a_,9),np.linspace(*b_,9)] for e_,q_ in((0,OLD[0]),(n-1,OLD[1][::-1])) for j_ in(1,2) for c_ in[XP[e_]+(q_[3]-q_[0])/np.linalg.norm(q_[3]-q_[0])*j_] for w_ in[(rt[e_]*(lo[e_]+.45),rt[e_]*(hi[e_]-.45))] for a_,b_ in[((c_[0]+w_[0][0],c_[0]+w_[1][0]),(c_[1]+w_[0][1],c_[1]+w_[1][1]))]]; R=np.vstack([R]+ex_); R=R[(TC.query(R,workers=8)[0]>.36)&clear(R)]
    TL_=cKDTree(LOC)
    def grid(h,a,b,seed):
        c=np.unique(np.floor(LOC[::max(1,int(min(h,b/8)))]/(8*h)).astype(int),axis=0); r=int(np.ceil(b/(8*h)))+1; o=np.stack(np.meshgrid(np.arange(-r,r+1),np.arange(-r,r+1)),-1).reshape(-1,2); c=np.unique((c[:,None]+o[None]).reshape(-1,2),axis=0); o=np.stack(np.meshgrid(np.arange(8),np.arange(8)),-1).reshape(-1,2); q=((c[:,None]*8+o[None]).reshape(-1,2))*h; q=q+np.random.default_rng(seed).uniform(-.17,.17,q.shape)*h; d=TL_.query(q,workers=8,distance_upper_bound=b)[0]; q=q[(d>=a)&(d<b)]; return q
    G=[]
    for i,(h,a,b) in enumerate([(1.5,0,12),(3,12,34),(6,34,90),(11,90,NEAR),(24,NEAR,600),(60,600,2000),(160,2000,7000)]):
        if a>=FAR: break
        q=grid(h,a,min(b,FAR),i); q=q[TC.query(q,workers=8)[0]>.5*min(h,2.6)]; q=q[clear(q)]
        if i<2: q=q[np.minimum(proj(q,8)[2]-3,fields(q,8)[5])>.25]
        q=q[keep(q,8)>-max(2.2,h*.75)]; G.append(q)
    P2=np.vstack([C[:,:2],R,EX]+G); P2=P2[np.unique(np.round(P2,2),axis=0,return_index=True)[1]]; dv=TL_.query(P2,workers=8)[0]
    for it_ in range(2):      # mesh lines that still cross the edge of the asphalt get a point exactly on it (tried on the strip beside the road only, it is much faster)
        i_=np.where(dv<24)[0]; L2=P2[i_]; Av=fields(L2,8)[0]; T=Delaunay(L2-L2.mean(0)).simplices; T=T[(dv[i_]<16)[T].all(1)]; e_=np.unique(np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1),axis=0); u_,v_=Av[e_[:,0]],Av[e_[:,1]]; k_=(u_*v_<0)&(np.minimum(abs(u_),abs(v_))>.07); a_,b_=L2[e_[k_,0]],L2[e_[k_,1]]; s_=u_[k_]<0; a_,b_=np.where(s_[:,None],a_,b_),np.where(s_[:,None],b_,a_)
        for _ in range(9): m_=(a_+b_)/2; w_=fields(m_,8)[0]<0; a_=np.where(w_[:,None],m_,a_); b_=np.where(w_[:,None],b_,m_)
        q_=(a_+b_)/2; q_=q_[cKDTree(P2).query(q_,workers=8)[0]>.12]; q_=q_[np.unique(np.round(q_/.2),axis=0,return_index=True)[1]]; print('edge points added',len(q_),'%.0fs'%(time.time()-t0),flush=True); P2=np.vstack([P2,q_]); dv=np.r_[dv,np.zeros(len(q_))]
    T=Delaunay(P2-P2.mean(0)).simplices
    c=P2[T].mean(1); dc=TL_.query(c,workers=8)[0]; e=np.max([np.hypot(*(P2[T[:,a]]-P2[T[:,b]]).T) for a,b in((0,1),(1,2),(2,0))],0); lim=np.where(dc<14,7,np.where(dc<34,14,np.where(dc<190,40,np.where(dc<580,110,np.where(dc<1900,280,900))))); T=T[(e<lim)&(keep(c,8)>-np.where(dc<34,1.6,np.where(dc<190,8,60)))]; print('points',len(P2),'triangles',len(T),'%.0fs'%(time.time()-t0),flush=True)
    # heights
    y=dem(w2d(P2))-Y0; bad=np.isnan(y); d=tr.query(P2,workers=8)[0]
    if bad.any():
        q=w2d(P2[bad]); z=srtm(q)-Y0; g_=np.where(~bad&(d>150))[0][::5]; df=y[g_]-(srtm(w2d(P2[g_]))-Y0); print('coarse heights for',int(bad.sum()),'points; difference to LiDAR median %.1f spread %.1f'%(np.median(df),df.std())); e_,j=cKDTree(P2[g_]).query(P2[bad],k=10,workers=8); w_=1/(e_+30)**2; y[bad]=z+(df[j]*w_).sum(1)/w_.sum(1)*np.clip(1-(e_[:,0]-300)/2500,0,1)
    nr=d<110; F=fields(P2[nr],8); ys,out=surface(P2[nr],8,F); onb=it(BR.astype(float),F[2])>.5; w_=1-step(np.maximum(out,0)/3.2); w_=np.where(onb&(F[5]<6)&(np.minimum(F[6][0],F[6][2])>0),0,w_); yn=ys*w_+y[nr]*(1-w_); yn=np.where(onb&(F[5]<=.05),np.minimum(y[nr],roady(F[2],F[3])-.6),yn); y[nr]=yn; y=lay.shape(P2,d0.shape(P2,y)); y=despike(P2,y,d)      # under bridges the real ground stays, the deck is its own piece
    P3=np.c_[P2[:,0],y,P2[:,1]]; t=P3[T]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); fl=g[:,1]<0; T[fl]=T[fl][:,::-1]; g[fl]*=-1; nn=np.zeros_like(P3); [np.add.at(nn,T[:,a],g) for a in range(3)]; nn/=np.linalg.norm(nn,axis=1)[:,None]
    c=P2[T].mean(1); dc=tr.query(c,workers=8)[0]; cl=np.where(dc<210,'grass','far').astype('U6'); k=dc<110; F=fields(c[k],8); K=cl[k]; K[(g[k,1]/np.linalg.norm(g[k],axis=1)<.5)&(np.minimum(F[0],F[1])>.5)]='rock'; K[F[1]<0]='grav'; K[F[0]<0]='side'; K[(F[5]<0)&(it(BR.astype(float),F[2])<=.5)]='road'; K[(F[5]<0)&(it(BR.astype(float),F[2])>.5)]='under'; cl[k]=K; cl=lay.classes(c,d0.classes(c,cl))
    import collections; print(collections.Counter(cl.tolist()),'heights',np.nanmin(y).round(),np.nanmax(y).round(),'not finite',int((~np.isfinite(y)).sum()),'%.0fs'%(time.time()-t0)); np.savez('data/ground%s.npz'%('_part' if part else ''),P=P3,T=T,cl=cl,nn=nn)

if __name__=='__main__' and not part: import subprocess,sys; subprocess.run([sys.executable,'-W','ignore','circle/humps.py'],check=True)

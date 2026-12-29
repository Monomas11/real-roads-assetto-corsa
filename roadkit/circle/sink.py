# sink.py : SEC=NAME ; the ground of a section goes down under its pavements and roundabout rings, so that no grass or gravel comes through them.  Runs after things.py / rails.py, may run again.  "dry" = count only
import sys,re; sys.path[:0]=['circle','scripts']; from sec import *; from kn5full import read as _read; import importlib.util as _iu
_s=open('circle/hard.py',encoding='utf-8').read(); G_=globals(); DO='dry' not in sys.argv; C=.12; WIDE=40.; ORG=XS.min(0)-WIDE-5; W_=((XS.max(0)+WIDE+5-ORG)/C).astype(int)+2
import struct; from v33part import ser; from knlib import st
exec(_s[_s.index('def ras(T):'):_s.index('NO,NP=')],G_); exec(_s[_s.index('def save(p,k):'):_s.index('def cut(')],G_)
PT=[]
for w in('near','more','special','BRIDGES'):
    p=OUT+NAME+'_%s.kn5'%w if w!='BRIDGES' else 'out/track/circle_road.kn5'
    if not os.path.exists(p): continue
    k=_read(p,False)
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i) or not(re.search('KTPAVE|C0W|1KERB_C0|KT_DRAIN|1ROAD_BSIDE',o.name) or(o.name.startswith('KT_PATCH') and k.mats[o.mat].name in('KT_CONCMID','RS_GRASS','KT_ASPH','VG_ASPH'))): continue
        t=(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[o.i]; t=t[trs.query(t.mean(1)[:,[0,2]],distance_upper_bound=WIDE)[0]<WIDE]
        if k.mats[o.mat].name in('KT_ASPH','VG_ASPH') and o.name.startswith('KT_PATCH'): t=t+np.array([0,.04,0])
        if len(t): g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); PT.append(t[abs(g[:,1])>.8*np.linalg.norm(g,axis=1)])
if not PT: print(NAME,'no pavements'); sys.exit()
HP=ras(np.vstack(PT)); p=OUT+NAME+'_ground.kn5'; k=_read(p,True); U=np.array([(i/8,j/8) for i in range(9) for j in range(9-i)]); GAP=.05
ME=[(o,M) for o,M,_ in walk(k.root) if o.type==2 and len(o.i) and re.match(r'1(GRASS_S|GRAVEL_S|ROAD_SY)',o.name) and 'FAR' not in o.name]; X=[(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]) for o,M in ME]; off=np.r_[0,np.cumsum([len(x) for x in X])]; V_=np.vstack(X); F=np.vstack([np.asarray(o.i).reshape(-1,3)+a for (o,M),a in zip(ME,off)]); near_=trs.query(V_[F].mean(1)[:,[0,2]],distance_upper_bound=WIDE)[0]<WIDE; F=F[near_]
key=np.unique(np.round(V_*200).astype(np.int64),axis=0,return_inverse=True)[1].ravel(); nk=key.max()+1; Q=V_[:,[0,2]]; A_,B_=np.zeros(nk),np.zeros(nk); a_,g_f=fields(Q,16)[:2]; e_=np.minimum(a_,g_f); hold=np.zeros(nk,bool); np.logical_or.at(hold,key,e_<.03)      # corners shared with the road stay
Y=V_[:,1].copy()
def over():
    ex=np.zeros(len(F)); ar=0
    for a in range(0,len(F),100000):
        t=V_[F[a:a+100000]].copy(); t[:,:,1]=Y[F[a:a+100000]]; q=(t[:,None,0]*(1-U.sum(1))[None,:,None]+t[:,None,1]*U[None,:,:1]+t[:,None,2]*U[None,:,1:]); c=((q[...,[0,2]]-ORG)/C).astype(int); ok=(c>=0).all(-1)&(c<W_).all(-1); h=np.where(ok,HP[np.where(ok,c[...,0],0),np.where(ok,c[...,1],0)],-1e4); d=q[...,1]-h; d=np.where((h>-9e3)&(d<1.),d,-1.); ex[a:a+100000]=d.max(1); ar+=((d>0).mean(1)*np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2).sum()
    return ex,ar
e0,a0=over()
for r_ in range(4):
    ex,_=over(); m=ex>-GAP+.005; dr=np.zeros(nk); np.maximum.at(dr,key[F[m]].ravel(),np.repeat(ex[m]+GAP,3)); dr[hold]=0; Y=np.maximum(Y-dr[key],V_[:,1]-1.05)
e1,a1=over(); print(NAME,'ground above pavements m2 %.1f -> %.1f, corners lowered %d, most %.2f m'%(a0,a1,len(np.unique(key[Y<V_[:,1]-1e-4])),(V_[:,1]-Y).max()))
# faces that hang on the road edge cannot go down as a whole: they are split into 64 small ones, and only the part below the pavement goes down
def split_():
    from copy import copy
    ex,_=over(); bad=(ex>.01)&hold[key[F]].any(1); g0=np.flatnonzero(near_)[bad]; nf=np.cumsum([0]+[len(np.asarray(o.i).reshape(-1,3)) for o,_ in ME]); n_=8
    hv=np.where(HP>-9e3,-HP,-1e4); from scipy.ndimage import maximum_filter; LOW=-maximum_filter(hv,5)      # lowest pavement within a quarter of a metre
    ij=[(a,b) for a in range(n_+1) for b in range(n_+1-a)]; ix={q:z for z,q in enumerate(ij)}; W=np.array([(1-(a+b)/n_,a/n_,b/n_) for a,b in ij]); T=np.array([(ix[a,b],ix[a+1,b],ix[a,b+1]) for a,b in ij if a+b<n_]+[(ix[a+1,b],ix[a+1,b+1],ix[a,b+1]) for a,b in ij if a+b<n_-1]); cnt=0
    for (o,M),a,b in zip(ME,nf[:-1],nf[1:]):
        z=g0[(g0>=a)&(g0<b)]-a
        if not len(z): continue
        fi=np.asarray(o.i).reshape(-1,3); v=np.asarray(o.v)[fi[z]]; par=next(p_ for p_,_,_ in walk(k.root) if any(c is o for c in p_.ch))
        for c0 in range(0,len(z),1000):
            w=np.einsum('pc,fcd->fpd',W,v[c0:c0+1000]).astype('<f4'); c=((w[...,[0,2]]-ORG)/C).astype(int); ok=(c>=0).all(-1)&(c<W_).all(-1); h=np.where(ok,LOW[np.where(ok,c[...,0],0),np.where(ok,c[...,1],0)],1e4); d=w[...,1]-h
            down=np.where((h<9e3)&(d>-GAP)&(d<1.),np.minimum(d+GAP,1.05),0.); corner=(W.max(1)>.999); down[:,corner]=0; w[...,1]-=down
            o2=copy(o); o2.ch=[]; o2.name=re.sub(r'_\d+$','',o.name)+'_9%03d'%(split_.n%1000); split_.n+=1; o2.v=w.reshape(-1,w.shape[2]); o2.i=(T[None]+np.arange(len(w))[:,None,None]*len(W)).reshape(-1,3); par.ch.append(o2); cnt+=len(w)
        i_=np.delete(fi,z,0); o.i=i_ if len(i_) else np.zeros((1,3),int)
    print(NAME,'ground faces at the road edge split',cnt)
split_.n=0
if DO and a0>0:
    for (o,M),a,b in zip(ME,off[:-1],off[1:]): o.v=np.array(o.v); o.v[:,1]-=(V_[a:b,1]-Y[a:b]).astype(o.v.dtype)
    split_(); save(p,k)

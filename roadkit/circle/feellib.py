# feellib.py : roads and heights for the driving feel (feel.py, feelcheck.py)
import numpy as np,ctypes,os; from scipy.ndimage import gaussian_filter1d as g1,median_filter
O='out/feel/'; KIT=os.path.exists('road.json'); F='out/track/' if KIT else 'out/idrija_circle/'; NM={'c':'road'} if KIT else {'c':'circle','vi':'v33 Idrija','vk':'v33 Kalce','o':'Osojnica','d':'Dole'}      # KIT: a single road made with roadkit/
class Tri(dict):      # triangles by kind; a kind that this road does not have is empty
    def __missing__(s,k): return np.zeros((0,3,3),'f4') if k not in('crackuv','roadmat') else np.zeros((0,2),'f4') if k=='crackuv' else np.zeros(0,int)
Z=np.load(O+'roads.npz') if os.path.exists(O+'roads.npz') else None; TRI=Tri({k:v for k,v in np.load(O+'tri.npz').items()}) if os.path.exists(O+'tri.npz') else Tri(); P_=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def _lib():      # the fast C part; without it and without gcc the same in numpy, about 10 times slower
    import subprocess,shutil
    if not os.path.exists('circle/top.dll') and shutil.which('gcc'): subprocess.run(['gcc','-O2','-shared','-static','-o','circle/top.dll','circle/top.c'],check=False)
    if not os.path.exists('circle/top.dll'): return None
    d=ctypes.CDLL(os.path.abspath('circle/top.dll')); d.top.argtypes=[ctypes.c_longlong,ctypes.c_void_p,ctypes.c_longlong,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_double,ctypes.c_void_p,ctypes.c_void_p]; return d
_d=_lib()
def slow(T,q,lim,cell=1.):
    T=T.reshape(-1,3,3).astype(float); y=np.full(len(q),-np.inf); I=np.full(len(q),-1,'i4'); o=q.min(0)-.01; W=int((q[:,0].max()-o[0])//cell)+2; H=int((q[:,1].max()-o[1])//cell)+2; c=((q-o)//cell).astype(np.int64); C=c[:,0]*H+c[:,1]; Q=np.argsort(C,kind='stable'); C=C[Q]
    a=np.floor((T[...,[0,2]].min(1)-o-1e-6)/cell).clip(0).astype(np.int64); b=np.floor((T[...,[0,2]].max(1)-o+1e-6)/cell).astype(np.int64); b=np.minimum(b,[W-1,H-1]); w=(b-a+1).clip(0); n=w.prod(1); S=np.flatnonzero(n>0); cut=np.searchsorted(np.cumsum(n[S]),np.arange(4000000,n.sum()+4000000,4000000)); k0=0
    for k1 in list(cut)+[len(S)]:
        J=S[k0:max(k1,k0+1)]; k0=max(k1,k0+1)
        if not len(J): continue
        m=n[J]; r=np.repeat(np.arange(len(J)),m); u=np.arange(m.sum())-np.repeat(np.cumsum(m)-m,m); h=w[J][r,1]; z=(a[J][r,0]+u//h)*H+a[J][r,1]+u%h; f,g=np.searchsorted(C,z),np.searchsorted(C,z,'right'); e=g-f; r=np.repeat(J[r],e); v=np.repeat(f,e)+np.arange(e.sum())-np.repeat(np.cumsum(e)-e,e); v=Q[v]
        A,B,D=T[r,0],T[r,1],T[r,2]; x=q[v]; den=(B[:,2]-D[:,2])*(A[:,0]-D[:,0])+(D[:,0]-B[:,0])*(A[:,2]-D[:,2]); den=np.where(abs(den)<1e-12,np.nan,den); s=((B[:,2]-D[:,2])*(x[:,0]-D[:,0])+(D[:,0]-B[:,0])*(x[:,1]-D[:,2]))/den; t=((D[:,2]-A[:,2])*(x[:,0]-D[:,0])+(A[:,0]-D[:,0])*(x[:,1]-D[:,2]))/den
        hh=s*A[:,1]+t*B[:,1]+(1-s-t)*D[:,1]; ok=(s>=-1e-6)&(t>=-1e-6)&(s+t<=1.000001)&(hh<=lim[v]); v,hh,r=v[ok],hh[ok],r[ok]; o_=np.lexsort((hh,v)); v,hh,r=v[o_],hh[o_],r[o_]; l=np.r_[v[1:]!=v[:-1],True][:len(v)]; v,hh,r=v[l],hh[l],r[l]; up=hh>y[v]; y[v[up]]=hh[up]; I[v[up]]=r[up]
    return np.where(I>=0,y,np.nan),I
def top(T,q,lim=None,cell=1.):      # highest surface of the triangles T (n,3,3) under the points q (n,2), not above lim -> y (nan: nothing), number of the triangle
    q=np.ascontiguousarray(q,float); T=np.ascontiguousarray(T.reshape(-1,9),float); y=np.empty(len(q)); i=np.empty(len(q),'i4'); lim=np.full(len(q),1e9) if lim is None else np.ascontiguousarray(np.broadcast_to(lim,len(q)),float)
    if _d is None: return slow(T,q,lim,cell)
    assert _d.top(len(T),P_(T),len(q),P_(q),P_(lim),cell,P_(y),P_(i))==0; y[i<0]=np.nan; return y,i
def tops(T,q,lim=None,parts=8):      # the same in pieces along the road at the same time (the C part lets the others run)
    from concurrent.futures import ThreadPoolExecutor as E
    if not len(q) or not len(T): return np.full(len(q),np.nan),np.full(len(q),-1)
    c=T[...,[0,2]]; a,b=c.min(1),c.max(1); J=np.array_split(np.arange(len(q)),max(1,len(q)//400000)); y=np.empty(len(q)); I=np.empty(len(q),'i4'); lim=np.full(len(q),1e9) if lim is None else np.broadcast_to(lim,len(q))
    def f(j): u,v=q[j].min(0)-.1,q[j].max(0)+.1; m=np.where(((a<v)&(b>u)).all(1))[0]; h,i=(top(T[m],q[j],lim[j]) if len(m) else (np.full(len(j),np.nan),np.full(len(j),-1))); y[j]=h; I[j]=np.where(i>=0,m[np.maximum(i,0)],-1) if len(m) else -1
    with E(parts) as e: list(e.map(f,J))
    return y,I
class Road:
    def __init__(s,k): s.k=k; s.P=Z['P_'+k].astype(float); s.rt=Z['rt_'+k].astype(float); s.n=len(s.P); s.lo,s.hi=(Z['lo_'+k].astype(float),Z['hi_'+k].astype(float)) if 'lo_'+k in Z.files else (None,None); s.br=Z['br_'+k].astype(float) if 'br_'+k in Z.files else np.zeros(s.n); s.I=np.arange(s.n)
    def it(s,a,x): return np.interp(x,s.I,a)
    def at(s,x,l): return np.stack([s.it(s.P[:,0],x)+s.it(s.rt[:,0],x)*l,s.it(s.P[:,1],x)+s.it(s.rt[:,1],x)*l],-1)

def save(f,k):      # writes a changed kn5 as a new file: other names (hard links) keep the old one
    import struct; from kn5full import read; from knlib import st; from v33part import ser
    def go(o): o.ch=[go(c) for c in o.ch if not hasattr(c,'dead')]; return o
    raw=open(f,'rb').read(6+4+(4 if k.ver>5 else 0)); open(f+'.new','wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(x)+struct.pack('<i',len(y))+y for x,(a,y) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(go(k.root))); read(f+'.new',False); os.replace(f+'.new',f)

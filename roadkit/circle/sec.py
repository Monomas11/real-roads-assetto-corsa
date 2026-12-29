# sec.py : base for the details of one section: axis, ground, land cover, materials of v33.  Everything uses loop metres s and sideways l (right +)
import sys,os; sys.path.insert(0,'scripts'); sys.path.insert(0,'circle'); from world import *; from sections import *; import functools
from kn5full import read as _read,walk; from kw import Kn,v11,weld,subdiv,noise3; from knlib import dds
XS=XP[S0:S1+1]; trs=cKDTree(XS); V='kit/v33_'
def owned(q): s=tr.query(q,workers=8)[1]; return (s>=S0)&(s<S1)
# ---------------------------------------------------------------- ground of the section
_c=OUT+'ground.npz'
if not os.path.exists(_c) or os.path.getmtime(_c)<os.path.getmtime('data/ground.npz'):
    _g=np.load('data/ground.npz'); _P,_T,_cl,_nn=[_g[k] for k in('P','T','cl','nn')]; _x=_P[_T].mean(1)[:,[0,2]]; _d,_j=trs.query(_x,workers=16); _m=(_d<2600)&(_cl!='under'); _u,_i=np.unique(_T[_m],return_inverse=True); np.savez(_c,P=_P[_u],T=_i.reshape(-1,3).astype('i4'),cl=_cl[_m],nn=_nn[_u],s=proj(_x[_m],16)[0],d=_d[_m])
_g=np.load(_c); P,T,cl,nn,TS,TD=[_g[k] for k in('P','T','cl','nn','s','d')]
_near=np.where(TD<460)[0]; GT=T[_near]; GC=cl[_near]; _k=cKDTree(P[GT].mean(1)[:,[0,2]])
def gnd(q,full=False):      # height of the ground at x,z (nan outside)
    q=np.atleast_2d(np.asarray(q,float)); y=np.full(len(q),np.nan); idx=np.full(len(q),-1); todo=np.arange(len(q))
    for K in(8,40,160):
        if not len(todo): break
        j=_k.query(q[todo],k=K,workers=16)[1]
        for a in range(0,len(todo),200000):
            t=todo[a:a+200000]; J=j[a:a+200000]; V_=P[GT[J]]; A,B,C=V_[:,:,0],V_[:,:,1],V_[:,:,2]; x=q[t][:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-5)&(v>-1e-5)&(u+v<1.00001); h=ok.any(1); w=ok.argmax(1); r=np.arange(len(t)); Y=u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1]; y[t[h]]=Y[r,w][h]; idx[t[h]]=J[r,w][h]
        todo=todo[np.isnan(y[todo])]
    b=it(BR.astype(float),proj(q,16)[0])>.5
    if b.any(): s,l,d=proj(q[b],16); o=(l>it(lo,s)-.1)&(l<it(hi,s)+.1); yy=y[b]; yy[o]=np.fmax(np.where(np.isnan(yy[o]),-1e9,yy[o]),roady(s[o],l[o])); y[b]=yy
    return (y,idx) if full else y
def gnorm(idx): t=P[GT[idx]]; g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); g/=np.linalg.norm(g,axis=1)[:,None]; return g*np.sign(g[:,1])[:,None]
# ---------------------------------------------------------------- land cover (cover.py)
CO=dict(np.load(OUT+'cover.npz')) if os.path.exists(OUT+'cover.npz') else None
def _landspec():      # LAND=[(kind,[(s,l),..]),..] in circle/spec_NAME.py: what the ground really is there (Street View): 'lawn' cut grass, 'rough' high grass, 'grav' gravel or bare yard, 'open' only: no wood here
    import ast; from PIL import Image,ImageDraw; from scipy.ndimage import gaussian_filter; f='circle/spec_%s.py'%NAME
    if CO is None or not os.path.exists(f): return
    L=[x.value for x in ast.parse(open(f,encoding='utf-8').read()).body if isinstance(x,ast.Assign) and getattr(x.targets[0],'id','')=='LAND']; H_,W_=CO['yard'].shape
    CO['hgrav']=np.zeros((H_,W_),'f4')
    for kind,p in (ast.literal_eval(L[-1]) if L else []):
        p=np.asarray(p,float); e=w2d(at(p[:,0],p[:,1]))-CO['org']; im=Image.new('L',(W_,H_)); ImageDraw.Draw(im).polygon([tuple(v) for v in e.tolist()],fill=1); m=gaussian_filter(np.asarray(im).astype('f4'),.6)
        if kind=='grav': CO['hgrav']=np.maximum(CO['hgrav'],m)
        for k,v in dict(lawn=dict(yard=0,mown=1,tree=0),rough=dict(yard=0,mown=0,tree=0),grav=dict(yard=1,mown=0,tree=0),open=dict(tree=0))[kind].items(): CO[k]=CO[k]*(1-m)+m*v
if CO is not None: CO['hgrav']=np.zeros(CO['yard'].shape,'f4')
_landspec()
if CO is not None:      # calm outlines: the photo gave yards and lawns a ragged edge
    from scipy.ndimage import gaussian_filter as _calm
    for _cv in('yard','mown'): CO[_cv]=_calm(CO[_cv],1.7)
import lmzones as LMZ      # no trees on the ski jumps, at the flag, around the churches
def land(nm,q,order=1): e=w2d(q)-CO['org']; v=mc(CO[nm],[e[:,1]-.5,e[:,0]-.5],order=order,mode='nearest'); return np.where(LMZ.clear(q),0,v) if nm=='tree' else v
def landfar(nm,q): e=(w2d(q)-CO['forg'])/4; return mc(CO[nm],[e[:,1]-.5,e[:,0]-.5],order=1,mode='nearest')*(~LMZ.clear(q) if nm=='far' else 1)
# ---------------------------------------------------------------- materials and pictures of v33, unchanged
read=functools.lru_cache(None)(lambda f,want=True:_read(f,want)); TEX={}; MT={}
def use(f,*names):
    k=read(V+f+'.kn5')
    for nm in names or [m.name for m in k.mats]:
        m=[m for m in k.mats if m.name==nm][0]; t=m.samp['txDiffuse']; p=m.props; MT[nm]=(nm,m.shader,m.blend,p['ksAmbient'],p['ksDiffuse'],p['ksSpecular'],p['ksSpecularEXP'],t); TEX[t]=k.tex[t][1]
def own(nm,like,im,fmt='DXT1',cov=None): t='c_'+nm.lower()+'.dds'; a=MT[like]; MT[nm]=(nm,)+a[1:7]+(t,); TEX[t]=dds(im,fmt,cov)
def write(K,out,root):
    u={k[1] for k in K.d}; mt=[MT[m] for m in MT if m in u]; K.write(out,root,{t:TEX[t] for t in {m[7] for m in mt}},mt)
# ---------------------------------------------------------------- room taken by built things: 0.5 m grid, distance to the nearest one
OG=XS.min(0)-200; _OC=None
def taken(q):
    global _OC
    if _OC is None:
        from scipy.ndimage import distance_transform_edt as edt; b=np.load(OUT+'taken.npy') if os.path.exists(OUT+'taken.npy') else np.zeros((9,9),bool); _OC=(edt(~b)*.5).astype('f4') if b.any() else np.full(b.shape,99.,'f4')
    c=((np.asarray(q)-OG)/.5).astype(int); ok=((c>=0)&(c<_OC.shape)).all(1); c=np.where(ok[:,None],c,0); return np.where(ok,_OC[c[:,0],c[:,1]],99.)
def mark(files,skip=None):      # foot prints of everything in the files up to 5 m over the ground -> taken.npy
    import re; nx=((XS.max(0)+200-OG)/.5).astype(int)+1; O=np.zeros(nx,bool); r=np.random.default_rng(3)
    for f in files:
        k=_read(f)
        for o,_,_ in walk(k.root):
            if o.type!=2 or not len(o.i) or re.search(skip or 'WIRE|DECAL|PLANT|PATCH|^1ROAD(?!_KTPAVE|_C0W|_C0B)|^1GRASS',o.name): continue
            t=o.v[:,:3].astype(float)[o.i]; A=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2; m=np.minimum(np.ceil(A/.08).astype(int)+1,8000); i=np.repeat(np.arange(len(t)),m); a,b=r.random((2,len(i))); s=a+b>1; a[s]=1-a[s]; b[s]=1-b[s]; p=t[i,0]+(t[i,1]-t[i,0])*a[:,None]+(t[i,2]-t[i,0])*b[:,None]; p=p[trs.query(p[:,[0,2]],distance_upper_bound=250)[0]<250]; y=gnd(p[:,[0,2]]); p=p[~(p[:,1]>y+5)]; c=((p[:,[0,2]]-OG)/.5).astype(int); c=c[((c>=0)&(c<nx)).all(1)]; O[c[:,0],c[:,1]]=1
    np.save(OUT+'taken.npy',O); print('taken ground m2',int(O.sum()/4))

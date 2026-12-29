# shim.py : lets the v33 scripts (scripts/x*.py, things32, more32) run on the circle.  import it first.  Half letter for the kit functions is 'C', s = loop metres
import sys,types,os,json,io; sys.path.insert(0,'scripts'); sys.path.insert(0,'circle'); import sec; from sec import *; import numpy as np
from scipy.spatial import cKDTree
def _mod(nm,**k): m=types.ModuleType(nm); m.__dict__.update(k); sys.modules[nm]=m; return m
_f7=sec.fields; _dm=sec.dem
def fields(q,W=8): return _f7(q,W)[:6]
def dem(q,order=1): return _dm(w2d(q))
_pub={k:v for k,v in sec.__dict__.items() if not k.startswith('__')}; _pub.update(fields=fields,dem=dem)
_FM={'streetview':'idrija_streetview','main':'idrija_main','details':'idrija_details','edges':'idrija_edges','forest':'idrija_forest','fields':'idrija_fields','under':'idrija_undergrowth','trees':'idrija_trees','hills':'idrija_hills','houses':'idrija_houses','village':'idrija_village','roadside':'idrija_roadside','blend':'idrija_blend','start':'idrija_start'}
def xuse(f,*names): return use(_FM.get(f,f),*names)
def src(f): return read(V+_FM.get(f,f)+'.kn5')
def _dense(p,k=4): t=np.arange(0,len(p)-1+1e-9,1/k); i=np.arange(len(p)); return np.c_[np.interp(t,i,p[:,0]),np.interp(t,i,p[:,1])]
_read=sec._read
_mod('ex0',**{k:_pub[k] for k in('w2d','d2w','dem','np','cKDTree','mc','g1') if k in _pub})
_mod('xgnd',**{**_pub,'_dense':_dense,'_m':slice(None),'x0':sec}); _mod('x0',**{**_pub,'_dense':_dense}); _mod('xm',**{**{k:_pub[k] for k in('read','Kn','v11','weld','subdiv','noise3','dds','np','TEX','MT','own','write')},'use':xuse,'src':src})
# which v33 file holds a material
_i='scratchpad/matindex.json'
if not os.path.exists(_i):
    import glob; D={}
    for f in sorted(glob.glob(V+'*.kn5')):
        for m in _read(f,False).mats: D.setdefault(m.name,os.path.basename(f)[4:-4])
    json.dump(D,open(_i,'w'))
IX=json.load(open(_i))
def kit():      # the v33 building kit on this road; returns the module more32
    os.environ['SIGF']=OUT+'signs.png'; os.environ['SEC']=NAME; import kit32 as k3; ax=XP; k3.S32=V; k3.AX={'C':ax}; k3.TR={'C':tr}; k3.NR={'C':rt}; k3.gnd=lambda q,cap=None:gnd(q)
    k3.onroad=lambda q,tol=.22:(lambda f:np.minimum(f[0],f[1])<tol)(fields(np.atleast_2d(np.asarray(q,float)),8)); k3.MT,k3.TEX=MT,TEX
    def mat(nm,pic,sh='ksPerPixel',bl=0,am=.15,di=.2,sp=.02,ex=8,fmt='DXT1',cov=None):
        if pic=='signs': from PIL import Image; t='c_signs_%s.dds'%NAME; MT[nm]=(nm,sh,bl,am,di,sp,ex,t); TEX[t]=dds(Image.open(os.environ['SIGF']),fmt,cov); return
        k3.borrow(nm,IX[nm]+'.kn5')
    k3.mat=mat; _g=k3.gnd
    import things32 as t3; w=np.arange(0,len(XP)-1,.25); t3._W={'CL':-it(lo,w),'CR':it(hi,w)}; import more32 as m3
    def save(k,f,root): write(k,OUT+f,root)
    _q=k3.Kit.quad
    def quad(k,g,m,q,sc=1.,uv=None,*a,**kw): return _q(k,g,m,q,sc,np.tile((.875,.875),(4,1)) if m=='VG_GLASS' and uv is None else uv,*a,**kw)      # that picture is a colour chart
    k3.Kit.quad=quad; k3.Kit.save=save; return m3

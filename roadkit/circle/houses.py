# houses.py : houses, yards, cars, hedges of a section, from OpenStreetMap outlines and the section's spec (what Street View shows) -> out/sec/NAME/NAME_houses.kn5
import sys; sys.path.insert(0,'circle'); from shim import *; import re,math,json,os; from collections import Counter,defaultdict; from tm3794 import tm
use=xuse; UP=np.array([0,1.,0]); LOD=(0,900); K=Kn(140); r=np.random.default_rng(161); gnd0=gnd; BOX=[]
[use(IX[m],m) for m in IX if m.startswith(('HX_','XB_','VG_CAR','VG_GLASS'))]; MT.setdefault('XB_GREEN',('XB_GREEN',)+tuple(MT['XB_MINTD'])[1:])
def gnd(p,R=None): p=np.atleast_2d(np.asarray(p,float)); y=np.array(gnd0(p),float); b=~np.isfinite(y); y[b]=dem(p[b])-Y0 if b.any() else 0; return y
def road(p): return fields(np.atleast_2d(p),6)[5]
class Q0:
    def query(s,q,k=1): return np.full(len(np.atleast_2d(q)),99.),None
class Q1:
    def query(s,q,k=1): A,G,*_=fields(np.atleast_2d(q),6); return np.minimum(A,G),None
class Ground:
    def __init__(s,*a): pass
    def y(s,x,z): return gnd([[x,z]])[0]
JR=Q1(); exist=Q0(); GG=ALLG=None; G_=globals(); rd=lambda f:open('scripts/%s.py'%f,encoding='utf-8').read(); H_,V_,X_,Y_=rd('houses'),rd('village'),rd('xspec'),rd('xhouse'); cut=lambda t,a,b:t[t.index(a):t.index(b)]
exec(cut(H_,'class House:','AX={}'),G_); exec(cut(V_,'CARS=[','nm=nf=nh=0'),G_); exec(cut(V_,'def minrect','B=[]; roadn'),G_); exec(cut(X_,'import xdl as D','HS={21'),G_)
_t=X_[X_.index('HS={21'):X_.index('def do_yards')]; _t=_t[_t.index('def gP('):] if 'def gP(' in _t else _t; exec(_t,G_)
# The user wants no simple vehicles.  The calls in the specs stay (they note what Street View shows, and everything else keeps its place), but nothing is drawn and nothing can be hit
def _unseen(f):
    def g(*a,**k):
        K.add=lambda *a,**k:None
        try: return f(*a,**k)
        finally: del K.add
    return g
if not globals().get('VEHICLES',False): car,van,tractor,trailer=map(_unseen,(car,van,tractor,trailer))
osm=json.load(open('data/osm.json')); B=[]; ID=[]; e0=CO['org']
for w in osm:
    t=w.get('tags',{})
    if w['type']!='way' or 'building' not in t or 'geometry' not in w or len(w['geometry'])<4 or t['building'] in('ruins','greenhouse'): continue
    g=np.array([(p['lat'],p['lon']) for p in w['geometry']]); p=d2w(np.c_[tm(g[:,0],g[:,1])]); c=p.mean(0); d,s=tr.query(c)
    if d>430 or not S0<=s<S1: continue
    m=minrect(p)
    if m is None or m[1].min()<2.2: continue
    B.append((d,t['building'],*m,s,float((c-XP[s])@rt[s]),np.array([90,82,74.]),t)); ID.append(w['id'])
o=np.argsort([b[0] for b in B]); B=[B[i] for i in o]; ID=[ID[i] for i in o]; print('buildings',len(B),dict(Counter(b[1] for b in B)))
# roof colour from the photo
import base
def rcol(c): E=w2d(c[None])[0]; x=E[0]+np.arange(-1.5,1.6,.5); y=E[1]+np.arange(-1.5,1.6,.5); X,Y=np.meshgrid(x,y); return photo(np.stack([X,Y],-1)).reshape(-1,3).astype(float).mean(0)
B=[b[:7]+(rcol(b[4]),b[8]) for b in B]
exec(open('circle/spec_%s.py'%NAME,encoding='utf-8').read(),G_); HS0=houses(); skip_=(tuple(SKIP) if 'SKIP' in G_ else ())+tuple(LMZ.SKIPB)+tuple(json.load(open('data/special_%s.json'%NAME)) if os.path.exists('data/special_%s.json'%NAME) else ()); FIX={}; HS={1000+i:HS0[k] for i,k in enumerate(ID) if k in HS0}; print('described houses found',len(HS),'of',len(HS0)); SPEC=[]
_l=cut(Y_,"WALLS=['HX_WHITE']*6","do_yards(); np.save").replace('enumerate(B):','enumerate(B,1000):',1).replace("    ax=e if","    if ID[i-1000] in skip_: continue\n    ax=e if",1); _l=_l.replace("for o in SR for a,b","for o in SR_ for a,b"); SR_=[dict(p=o['p']) for o in SR]; exec(_l,G_)
yards(); _q=cut(Y_,"sp_={id(x[1]) for x in SPEC}","# parked cars on the real car parks"); exec(_q,G_)
print('cars',ncar,'fences',nf,'hedges',nh,'woodpiles',nw,'yard',dict(YC)); np.save(OUT+'smoke.npy',np.array(SMK)); write(K,OUT+NAME+'_houses.kn5',NAME+'_houses')

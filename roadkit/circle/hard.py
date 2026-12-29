# hard.py : SEC=NAME ; nothing soft on hard ground: grass tufts and weeds that stand on asphalt or pavement go, and so do crumbling edges and gravel shoulders where the asphalt simply continues (bus lanes, widenings), and gravel borders that lie over a pavement.  Runs after wear.py, may run again at any time.  "dry" = count only
import sys,re,struct; sys.path[:0]=['circle','scripts']; from sec import *; from v33part import ser; from knlib import st; from kn5full import read as _read
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc; from scipy.ndimage import binary_erosion,binary_dilation,label
DO='dry' not in sys.argv; C=.15; WIDE=40.; ORG=XS.min(0)-WIDE-5; W_=((XS.max(0)+WIDE+5-ORG)/C).astype(int)+2
HM=re.compile(r'asphalt|ASPH|CONC|WALK|PATH|X_TAR|paint|SV_PANEL|SV_STONE|KT_FLAT'); PV=re.compile('KTPAVE|C0W|PAVE|WALK')
def ras(T):      # highest surface per cell
    H=np.full(W_,-1e4,'f4')
    if not len(T): return H
    e=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)
    for a,b,k in((0,.6,6),(.6,2,20),(2,6,60),(6,20,190),(20,60,560)):
        g=T[(e>=a)&(e<b)]; u=np.array([(i/k,j/k) for i in range(k+1) for j in range(k+1-i)]); m=max(1,4000000//len(u))
        for j in range(0,len(g),m):
            t=g[j:j+m]; q=(t[:,None,0]*(1-u.sum(1))[None,:,None]+t[:,None,1]*u[None,:,:1]+t[:,None,2]*u[None,:,1:]).reshape(-1,3); c=((q[:,[0,2]]-ORG)/C).astype(int); o=(c>=0).all(1)&(c<W_).all(1); np.maximum.at(H,(c[o,0],c[o,1]),q[o,1])
    return H
NO,NP=[],[]      # from the spec file: NOCRACK=[(from,to)] no cracks there, NOPLANT=[(from,to,left,right)] no weeds there
for l_ in open('circle/spec_%s.py'%NAME,encoding='utf-8'):
    if l_.startswith('NOCRACK'): NO=eval(l_.split('=',1)[1].split('#')[0])
    if l_.startswith('NOPLANT'): NP=eval(l_.split('=',1)[1].split('#')[0])
HT,PT,ST=[],[],[]
for f in ['out/track/circle_road.kn5']+[OUT+NAME+'_%s.kn5'%w for w in('ground','near','more','special','houses')]:
    if not os.path.exists(f): continue
    k=_read(f,False)
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i): continue
        mt=k.mats[o.mat].name; road=o.name.startswith('1ROAD') or 'PAVE' in o.name; soft=re.search(r'grass|GRASS|GRAV|gravel|SOIL|LUSH|MOWN|FLOOR|HAY',mt)
        if not soft and not(road and HM.search(mt)): continue
        t=(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[o.i]; t=t[trs.query(t.mean(1)[:,[0,2]],distance_upper_bound=WIDE)[0]<WIDE]
        if not len(t): continue
        n_=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); t=t[abs(n_[:,1])>.8*np.linalg.norm(n_,axis=1)]; (ST if soft else HT).append(t)
        if not soft and PV.search(o.name): PT.append(t)
V3=lambda L:np.vstack(L) if L else np.zeros((0,3,3)); HH,HS,HP=ras(V3(HT)),ras(V3(ST)),ras(V3(PT)); G=(HH>-9e3)&(HH>HS-.01); _lb,_n=label(~G); _sz=np.bincount(_lb.ravel()); FILL=(~G)&(_sz[_lb]*C*C<2.); HH[FILL]=np.where(HS[FILL]>-9e3,HS[FILL],HH[FILL]); G|=FILL; FILL=binary_dilation(FILL,iterations=8);      # specks of soil under 2 m2 inside the asphalt count as asphalt
DEEP=binary_erosion(G,iterations=3); GP=(HP>-9e3)&(HP>HS-.03)
def cell(q): c=((np.asarray(q)-ORG)/C).astype(int); o=(c>=0).all(1)&(c<W_).all(1); return np.where(o,c[:,0],0),np.where(o,c[:,1],0),o
def on(M,q,H=None,y=None,lo_=-.35,up=.3):
    a,b,o=cell(q); r=M[a,b]&o
    return r if y is None else r&(y-H[a,b]>lo_)&(y-H[a,b]<up)
def save(p,k): raw=open(p,'rb').read(6+4+(4 if k.ver>5 else 0)); open(p,'wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(q)+struct.pack('<i',len(b))+b for q,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(k.root)); _read(p,False)
def cut(o,bad): i=np.asarray(o.i)[~bad]; o.i=i if len(i) else np.zeros((1,3),int)
for w in('grass','slope','near','under'):      # plants: judged by the foot of each card
    p=OUT+NAME+'_%s.kn5'%w
    if not os.path.exists(p): continue
    k=_read(p,True); cnt=0; at_=[]
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i) or k.mats[o.mat].name not in('DET_TUFT','FD_WEED','RE_PLANT','UG_SHRUB','DET_BUSH'): continue
        v=np.asarray(o.v)[:,:3].astype(float); i=np.asarray(o.i); nv=len(v); n_,lab=cc(coo_matrix((np.ones(2*len(i),'i1'),(i[:,[0,1]].ravel(),i[:,[1,2]].ravel())),shape=(nv,nv)),directed=False)
        lo_=np.full(n_,1e9); hi_=np.full(n_,-1e9); np.minimum.at(lo_,lab,v[:,1]); np.maximum.at(hi_,lab,v[:,1]); foot=v[:,1]<=lo_[lab]+.12*(hi_-lo_)[lab]+.01; c=np.maximum(np.bincount(lab[foot],minlength=n_),1); q=np.c_[np.bincount(lab[foot],v[foot,0],n_)/c,np.bincount(lab[foot],v[foot,2],n_)/c]
        bad=on(DEEP,q,HH,lo_)
        if NP: s_,l_,_=proj(q,8); bad|=np.any([(s_>a)&(s_<b)&(l_>c)&(l_<e) for a,b,c,e in NP],0)
        if not bad.any(): continue
        z=bad[lab[i[:,0]]]
        if not z.any(): continue
        at_+=[float(x) for x in np.round(proj(q[np.unique(lab[i[z][:,0]])],8)[0]/1000,2)]; cnt+=int(z.sum()); cut(o,z)
    print(NAME,w,'plant faces on hard ground',cnt,'at km',sorted(set(at_))[:25])
    if cnt and DO: save(p,k)
p=OUT+NAME+'_wear.kn5'; k=_read(p,True); N={}; KM={}
for o,M,_ in walk(k.root):
    if o.type!=2 or not len(o.i): continue
    kd=o.name.split('_')[1]
    if kd not in('EDGE','SHOULDER','SPILL','GRAVEL','CRACK'): continue
    c=np.asarray(o.v)[o.i][:,:,:3].astype(float).mean(1); s,l,d=proj(c[:,[0,2]],8)
    if kd=='CRACK': bad=np.any([(s>a)&(s<b) for a,b in NO],0) if NO else np.zeros(len(s),bool)
    elif kd=='GRAVEL': bad=on(GP,c[:,[0,2]],HP,c[:,1])|on(FILL,c[:,[0,2]])
    else:
        sg=np.where(l>(it(lo,s)+it(hi,s))/2,1,-1); e=np.where(sg>0,it(hi,s),it(lo,s)); y=c[:,1]; bad=on(G,at(s,e+sg*.5),HH,y)&on(G,at(s,e+sg*.95),HH,y)
    if bad.any(): N[kd]=N.get(kd,0)+int(bad.sum()); KM.setdefault(kd,set()).update(np.round(s[bad]/1000,1)); cut(o,bad)
print(NAME,'wear faces taken',N,{a:sorted(float(x) for x in b)[:12] for a,b in KM.items()})
if N and DO: save(p,k)

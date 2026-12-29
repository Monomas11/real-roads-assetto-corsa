# join.py : joins the extra roads (Osojnica, Dole; built in their own folders ../idrija_road_NAME with the same tools) to the finished circle in out/idrija_circle.  After publish.sh and fix33.py, before life.py.  May run again.
# Everything has one owner: whoever is nearer, the circle or the new road.  What the other one built there goes.  Asphalt is cut exactly along the line of the joint.
import sys,os,re,json,glob,struct,time; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from concurrent.futures import ProcessPoolExecutor
from kn5full import read,walk; from v33part import ser; from knlib import st
O='out/idrija_circle/'; ROADS={'osojnica':'c100','dole':'c200'}; LIM=2120.; HR=430.      # the new ground reaches 2200 m, the new houses 430 m
GROUND=re.compile('^1GRASS|^1ROCK|GRASS_C|UL_BASE|TERRAIN|X_FAR|X_BACK|BACKGROUND|GRSKIN|SKIN'); FLAT=re.compile('^1ROAD|^1GRAVEL|^1SAND|LINES|PAINT|WEAR|TONE|XR_|DECAL|PATCH|SPILL|CRACK|EDGE'); STOP=re.compile('^BARRIER|^1WALL_SIDE')
class Road:
    def __init__(s,nm):
        s.nm=nm; D='../idrija_road_%s/'%nm; z=np.load(D+'data/axis.npz'); s.P=z['P'].astype(float); s.rt=z['rt'].astype(float); s.lo,s.hi,s.ry,s.cf=[z[k].astype(float) for k in('lo','hi','ry','cf')]; s.TN=cKDTree(s.P); s.TT=cKDTree(np.load(D+'data/told.npy')); s.n=len(s.P)
        s.e=[(p,(g/np.linalg.norm(g))) for p,g in((s.P[0],s.P[3]-s.P[0]),(s.P[-1],s.P[-4]-s.P[-1]))]; s.H=None
    def keep(s,q):      # >0: the new road's; the same rule as world.keep there
        dn=s.TN.query(q)[0]; dt=s.TT.query(q)[0]; k=dt-dn
        for p,g in s.e: v=(q-p)@g; m=np.hypot(*(q-p).T)<400; k=np.where(m&(abs(k)<1.5),v,k)
        return k,dn,dt
    def lane(s,q):      # metre, metres outside the asphalt edge (negative = on it), height of the road there
        d,i=s.TN.query(q); l=((q-s.P[i])*s.rt[i]).sum(1); a=abs(((q-s.P[i])*np.c_[s.rt[i,1],-s.rt[i,0]]).sum(1)); o=np.maximum(s.lo[i]-l,l-s.hi[i]); return i,np.where(a>1.5,99.,o),s.ry[i]+s.cf[i]*np.clip(l,s.lo[i],s.hi[i])
    def houses(s):      # outlines of the houses near both roads: middle, outline tree, owner
        if s.H is None:
            from base import d2w; from tm3794 import tm; R=[]
            for w in json.load(open('../idrija_road_%s/data/osm.json'%s.nm,encoding='utf-8')):
                if w['type']=='way' and 'building' in w.get('tags',{}) and len(w.get('geometry',[]))>3: g=np.array([(p['lat'],p['lon']) for p in w['geometry']]); R.append(d2w(np.c_[tm(g[:,0],g[:,1])]))
            c=np.array([r.mean(0) for r in R]); rad=np.array([np.hypot(*(r-m).T).max() for r,m in zip(R,c)]); k,dn,dt=s.keep(c); s.H=(cKDTree(c),rad,k>0,dn,dt)
        return s.H
R_=None
def roads():
    global R_
    if R_ is None: R_=[Road(k) for k in ROADS]
    return R_
def comps(I,n):      # parts that hang together
    c=connected_components(coo_matrix((np.ones(2*len(I)),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),shape=(n,n)),False)[1]; return c[I[:,0]]
def whole(k,c,w):      # one value for each part: middle weighted by triangles
    return (np.bincount(c,k*w)/np.maximum(np.bincount(c,w),1e-12))[c]
def cut_line(o,M,p,g,sgn):      # triangles across the joint: exactly cut along the line through p, the part on the side of sgn*g goes
    v=np.asarray(o.v,float); q=(np.c_[v[:,:3],np.ones(len(v))]@M)[:,[0,2]]; h=(q-p)@g*sgn; t=np.array([g[1],-g[0]]); near=np.abs((q-p)@t)<9; I=np.asarray(o.i).reshape(-1,3); x=(h[I]>1e-4).any(1)&(h[I]<-1e-4).any(1)&near[I].all(1)&(abs(h[I]).max(1)<40)
    if not x.any(): return o.v,I
    V=[v]; N=len(v); T=[I[~x]]
    for a in I[x]:
        poly=[]
        for j in range(3):
            A,B=a[j],a[(j+1)%3]; hA,hB=h[A],h[B]
            if hA<=0: poly.append(v[A])
            if (hA<=0)!=(hB<=0): f=hA/(hA-hB); poly.append(v[A]+(v[B]-v[A])*f)
        if len(poly)>=3: V.append(np.array(poly)); m=len(poly); T.append(np.array([(N,N+j,N+j+1) for j in range(1,m-1)])); N+=m
    return np.vstack(V).astype('<f4'),np.vstack(T)
L_=np.arange(-9,9.01,.5); A_=np.arange(0,5.01,.25)
def lift():      # height difference between circle and new road along the line of each joint: the new road is brought to the circle's height over 20 m -> data/joint_lift.json
    from posts import Top; J={}
    def surf(fs,q,cap):
        t=[]
        for f in fs:
            for o,M,_ in walk(read(f,False).root):
                if o.type==2 and len(o.i) and o.name.startswith('1ROAD'): x=(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[np.asarray(o.i).reshape(-1,3)]; k=np.hypot(*(x[:,:,[0,2]].mean(1)-q.mean(0)).T)<25; k.any() and t.append(x[k])
        return Top(np.vstack(t))(q,cap)
    for r in roads():
        for e,i in((0,0),(1,-1)):
            p,g=r.e[e]; rt=r.rt[i]; U,V=np.meshgrid(A_,L_,indexing='ij'); q=(p+rt*V[...,None]+g*np.maximum(U,.02)[...,None]).reshape(-1,2); ref=(r.ry[i]+r.cf[i]*np.clip(V,r.lo[i],r.hi[i])).ravel(); a,b=[surf([f],q,ref+1.5).reshape(U.shape) for f in('out/base14/circle_road.kn5','../idrija_road_%s/out/idrija_circle/circle_road.kn5'%r.nm)]; ok=(abs(a-b)<.6); D=np.full(U.shape,np.nan)
            for k in range(len(A_)):
                if ok[k].sum()>3: D[k]=np.interp(L_,L_[ok[k]],(a-b)[k][ok[k]])
                elif k: D[k]=D[k-1]
            if r.nm+str(e)!='dole1': D[:]=D[0]      # only there the slope itself is different at the end
            J['%s%d'%(r.nm,e)]=D.tolist(); print('  joint',r.nm,'end' if e else 'start','heights to make equal %.3f .. %.3f m'%(np.nanmin(D[0]),np.nanmax(D[0])),'and 5 m in %.3f .. %.3f'%(D[-1].min(),D[-1].max()))
    json.dump(J,open('data/joint_lift.json','w'))
LIFT=None
def raise_(o,M,w,r):      # vertices of a new road's file near its joints
    global LIFT
    if LIFT is None: LIFT=json.load(open('data/joint_lift.json'))
    for e,i in((0,0),(1,-1)):
        p,g=r.e[e]; v=w[:,[0,2]]-p; a=v@g; l=v@r.rt[i]; m=(a>-2)&(a<20)&(abs(l)<14)
        if m.any(): u=np.clip(a[m]/20,0,1); o.v=np.array(o.v); D=np.array(LIFT['%s%d'%(r.nm,e)]); x=np.clip(a[m],0,5)*4; z=np.clip((l[m]+9)*2,0,len(L_)-1.001); c=x.astype(int).clip(0,len(A_)-2); f=z.astype(int); x=x-c; z=z-f; o.v[m,1]+=((D[c,f]*(1-x)+D[c+1,f]*x)*(1-z)+(D[c,f+1]*(1-x)+D[c+1,f+1]*x)*z)*(1-u*u*(3-2*u)); o.touched=1
WAY=None
def smooth_(o,M,w):      # the way in from the main road at the Dole joint had a sharp foot of the slope: heights along it made round (data/way_lift.npz from jointcheck.py save)
    global WAY
    if WAY is None: z=np.load('data/way_lift.npz'); WAY=(cKDTree(z['P']),z['y'],z['d'])
    d,i=WAY[0].query(w[:,[0,2]],distance_upper_bound=9.); m=np.isfinite(d)
    if m.any(): m[m]=abs(w[m,1]-WAY[1][i[m]])<1.5
    if m.any(): o.v=np.array(o.v); o.v[m,1]+=WAY[2][i[m]]*np.clip((9-d[m])/5,0,1); o.touched=1
def one(a):
    src,dst,mine=a      # mine=None: a file of the circle, else the name of the new road it belongs to
    k=read(src); f=os.path.basename(dst); hs=bool(re.search('house|near|more|special|village|yard|streetview|roadside|details|main',f)); cnt=[0,0]; RR=[r for r in roads() if mine is None or r.nm==mine]
    for o,M,_ in list(walk(k.root)):
        if o.type!=2 or not len(o.i): continue
        I=np.asarray(o.i).reshape(-1,3); w=(np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3]; cnt[0]+=len(I); lo_,hi_=w[:,[0,2]].min(0),w[:,[0,2]].max(0)
        if os.path.exists('data/way_lift.npz') and np.hypot(*np.maximum(np.maximum(lo_-roads()[1].P[0],roads()[1].P[0]-hi_),0))<45: smooth_(o,M,w)
        w=(np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3]
        drop=np.zeros(len(I),bool); mid=(lo_+hi_)/2; rad=np.hypot(*(hi_-lo_))/2
        for r in RR:
            if mine is None and r.TN.query(mid)[0]-rad>LIM: continue
            if mine and r.TT.query(mid)[0]-rad>3200: continue
            if re.match('^1ROAD|^1GRAVEL|XR_|UL_BASE|1GRASS|ROADLINES',o.name):
                for p,g in r.e:
                    if np.hypot(*np.maximum(np.maximum(lo_-p,p-hi_),0))<9 and not re.match('1GRASS|UL_BASE',o.name):
                        v2,I2=cut_line(o,M,p,g,1. if mine is None else -1.)
                        if len(v2)!=len(o.v): o.v,I=v2,I2; o.i=I2; drop=np.r_[drop[:0],np.zeros(len(I2),bool)]; w=(np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3]; o.touched=1
            if mine: raise_(o,M,w,r); w=(np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3]      # after the cut, so that the new edge gets the right height too
            t=w[I]; c=t[:,:,[0,2]].mean(1); K,dn,dt=r.keep(c)
            if GROUND.search(o.name): d=(K>np.where(dt>250,25.,np.where(dt>40,3.,.05)))&(dn<LIM) if mine is None else (K<-1)&(dt<3200)&bool(re.search('UL_BASE',o.name))
            elif FLAT.search(o.name) and not hs or o.name[:5] in('1ROAD','1GRAV'): d=(K>0)&(dn<LIM) if mine is None else K<0
            elif STOP.match(o.name): i_,out,_=r.lane(c); cp=comps(I,len(o.v)); d=whole(((out<1.)&(dn<14)|(K>0)&(dn<HR)).astype(float),cp,np.ones(len(I)))>.01 if mine is None else (K<0)|(whole((out<1.).astype(float),cp,np.ones(len(I)))>.01)
            else:
                ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)+1e-9; cp=comps(I,len(o.v)); cc=np.c_[whole(c[:,0],cp,ar),whole(c[:,1],cp,ar)]; K,dn,dt=r.keep(cc); reach=HR if hs else LIM; d=(K>0)&(dn<reach) if mine is None else (K<0)&(dt<reach)
                if hs:      # houses go to one owner as a whole, with roof and balconies
                    T,rh,own,hn,ht=r.houses(); D,j=T.query(cc,k=min(4,len(rh))); D=D-rh[j]-1.8; b=D.argmin(1); u=np.arange(len(cc)); ins=D[u,b]<0; h=j[u,b]; d=np.where(ins,own[h]&(hn[h]<HR) if mine is None else (~own[h])&(ht[h]<HR),d)
                if mine is None:      # nothing of the circle stands in the new lane
                    n_=dn<16
                    if n_.any(): i_,out,y=r.lane(c); low=w[I][:,:,1].min(1)<y+4.6; d|=whole(((out<.35)&n_&low).astype(float),cp,np.ones(len(I)))>.0
            drop|=d
        if not drop.any() and not getattr(o,'touched',0): continue
        i=I[~drop]; cnt[1]+=int(drop.sum())
        if not len(i): o.dead=1; continue
        u,inv=np.unique(i,return_inverse=True); o.v=np.asarray(o.v)[u]; o.i=inv.reshape(-1,3).astype('<u2'); assert len(u)<65536; q=np.asarray(o.v)[:,:3]; m=(q.min(0)+q.max(0))/2; o.sphere=(*map(float,m),float(np.linalg.norm(q-m,axis=1).max())); o.touched=1
    ch=cnt[1] or any(getattr(o,'touched',0) for o,_,_ in walk(k.root))
    if not ch:
        if mine:
            if os.path.exists(dst): os.remove(dst)
            os.link(src,dst)
        return f,cnt,'same'
    def go(o): o.ch=[go(c) for c in o.ch if not hasattr(c,'dead')]; return o
    if not any(o.type==2 and len(o.i) and not hasattr(o,'dead') for o,_,_ in walk(k.root)) and mine: return f,cnt,'empty'
    root=ser(go(k.root)); raw=open(src,'rb').read(6+4+(4 if k.ver>5 else 0)); q=dst+'.new'; open(q,'wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(q_)+struct.pack('<i',len(b))+b for q_,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+root); read(q,False); os.replace(q,dst); return f,cnt,'cut'
def reach(f):      # does this file of the circle come near a new road at all?
    try: k=read(f,False)
    except Exception: return f,False
    for o,M,_ in walk(k.root):
        if o.type==2 and len(o.i):
            q=(np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,[0,2]]; m=(q.min(0)+q.max(0))/2; h=np.hypot(*(q.max(0)-q.min(0)))/2
            for r in roads():
                if r.TN.query(m)[0]-h<LIM:
                    x=q[::max(1,len(q)//400)]; K,dn,_=r.keep(x)
                    if ((K>0)&(dn<LIM)).any() or (dn<16).any(): return f,True
    return f,False
if __name__=='__main__':
    t0=time.time(); W=int(os.environ.get('WORK','8')); ONLY=[x for x in sys.argv[1:] if x[0]!='-']; [os.remove(f) for f in glob.glob(O+'c[12]*.kn5') if not ONLY]; J=[]      # names of files: only those again
    for f in [] if ONLY else glob.glob('out/base14/*.kn5'):      # always from the finished circle as it was before
        q=O+os.path.basename(f)
        if not (os.path.exists(q) and os.path.samefile(f,q)): os.path.exists(q) and os.remove(q); os.link(f,q)
    lift()
    with ProcessPoolExecutor(W) as ex:
        C=[f for f in sorted(glob.glob(O+'*.kn5')) if not os.path.basename(f).startswith('start_')]; hit=[] if ONLY else [f for f,h in ex.map(reach,C,chunksize=4) if h]; print('files of the circle near the new roads',len(hit),'of',len(C),'%.0fs'%(time.time()-t0),flush=True); J=[(f,f,None) for f in hit]
        for nm,b in ROADS.items():
            D='../idrija_road_%s/out/'%nm; J+=[(D+'idrija_circle/circle_%s.kn5'%x,O+'%s_m%s.kn5'%(b,x),nm) for x in('road','ground','paint')]; J+=[(f,O+os.path.basename(f),nm) for f in sorted(glob.glob(D+'sec/c[12]??/c[12]??_*.kn5'))]
        J=[x for x in J if not ONLY or any(o in x[1] for o in ONLY)]; J.sort(key=lambda a:-os.path.getsize(a[0])); S={}
        for (src,dst,mine),(f,c,w) in zip(J,ex.map(one,J)):
            x=S.setdefault(mine or 'circle',[0,0,0]); x[0]+=1; x[1]+=c[0]; x[2]+=c[1]
            if w=='cut' and '-v' in sys.argv: print(' ',f,'triangles',c[0],'left out',c[1])
    for a,x in S.items(): print(a,'files',x[0],'triangles',x[1],'left out',x[2])
    p=O+'extension/ext_config.ini'; s=open(p,encoding='utf-8').read(); L=re.search(r'^ROUGH_MATERIALS=.*$',s,re.M)[0]; add=[k for k in sorted({os.path.basename(f)[:4].upper()+'_FAR' for f in glob.glob(O+'c[12]??_*.kn5')}) if k not in L]
    if add: open(p,'w',encoding='utf-8').write(s.replace(L,L+', '+', '.join(add)))
    print('JOINED %.0fs'%(time.time()-t0))

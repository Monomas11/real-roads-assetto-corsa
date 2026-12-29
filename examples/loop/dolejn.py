# dolejn.py [dry] : the crossroads in Idrija where the Dole road leaves the circle (circle km 1.38), built anew as one clean surface after the aerial photo: rounded kerbs, pavements, two lanes in, one out, stop lines, crossings, arrows.
# Runs after join.py, oneground.py and roadclear.py (join starts from clean files, so it always runs exactly once per build).  What the sections had laid there (side road stubs, loose gravel, grass islands, old kerbs and paint) is cut out exactly along the outline Z.
# Result: out/idrija_circle/c200_junction.kn5; heights: smooth sheet that meets the old surfaces all round.  All coordinates are map x, z in metres; east is +x, north is -z
import sys,os,re,glob,copy,struct; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree; from scipy.sparse import lil_matrix,vstack as sv,csr_matrix; from scipy.sparse.linalg import lsqr,spsolve
from kn5full import read,walk; from streamlib import head,root; from knlib import st; from roadclear import cover,save,put; from world import at,it,hi,lo
from join import roads,comps,whole
O='out/idrija_circle/'; DRY='dry' in sys.argv; A_=lambda *p:np.array(p,float)
s_=np.arange(1356.5,1391.6,1.); WEST=at(s_,it(hi,s_)+.05)      # edge of the main road from south to north
KN=np.vstack([WEST[-1],A_((-1777.0,-3219.6),(-1775.4,-3217),(-1773.4,-3214.7),(-1771.1,-3213),(-1768.3,-3211.9),(-1765,-3211.4),(-1761,-3211.3),(-1757,-3211.8),(-1752,-3212.9),(-1747,-3213.9),(-1743,-3214.6),(-1740.5,-3215.6),(-1738.8,-3217.2),(-1737.9,-3219.5),(-1737.3,-3222.4))])
KS=np.vstack([WEST[1],A_((-1785.1,-3193.8),(-1783.8,-3195.1),(-1782.1,-3196),(-1780,-3196.7),(-1777,-3197.2),(-1773,-3197.5),(-1770,-3197.2),(-1768.1,-3196.1),(-1767,-3194.4),(-1766.3,-3192),(-1765.7,-3189.5),(-1765.1,-3187.2))])
KH=A_((-1759.3,-3187.2),(-1760.4,-3191.5),(-1761.3,-3195.5),(-1761.1,-3198.4),(-1759.3,-3200.2),(-1756,-3201.3),(-1752,-3202.2),(-1749,-3202.9),(-1746.6,-3202.5),(-1743.6,-3200.4),(-1740.2,-3197.3),(-1737.4,-3194.4))
KE=A_((-1731.6,-3222.4),(-1731.2,-3219.6),(-1730.2,-3217.6),(-1728.4,-3216.75),(-1726.2,-3217.2))
def fine(p,d=.8,r=3):      # rounded line with even points, ends stay
    for _ in range(r): q=np.empty((2*len(p)-2,2)); q[0::2]=p[:-1]*.75+p[1:]*.25; q[1::2]=p[:-1]*.25+p[1:]*.75; p=np.vstack([p[0],q,p[-1]])
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,L[-1],int(L[-1]/d)+1); return np.c_[np.interp(u,L,p[:,0]),np.interp(u,L,p[:,1])]
KN,KS,KH,KE=[fine(p) for p in(KN,KS,KH,KE)]
NORTH=A_((-1737.3,-3222.4),(-1743,-3224.6),(-1751.3,-3225),(-1757.3,-3216.2),(-1773,-3226.6),(-1777.4,-3223.9))
Z=np.vstack([WEST,NORTH[::-1][:-1],KN[-1],KE[0],KE[-1:],A_((-1724.6,-3210.4),(-1726.6,-3206),(-1729,-3202),(-1733,-3196.8),(-1737.4,-3194.4),(-1740.6,-3195.1),(-1750.05,-3199.3),(-1754.2,-3190.9),(-1757,-3187.6),(-1759.3,-3187.2),(-1765.1,-3187.2),(-1772,-3188.2),(-1784,-3190.2))])
area=lambda p:.5*float((p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1]).sum())
def ears(p):      # simple outline -> triangles, all turning the same way
    p=np.asarray(p,float); p=p[np.hypot(*(p-np.roll(p,1,0)).T)>1e-6]; p=p if area(p)>0 else p[::-1]; I=list(range(len(p))); T=[]; X=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(I)>3:
        best=None
        for k in range(len(I)):
            a,b,c=p[I[k-1]],p[I[k]],p[I[(k+1)%len(I)]]
            if X(a,b,c)<=1e-9: continue
            if any(X(a,b,p[j])>=0 and X(b,c,p[j])>=0 and X(c,a,p[j])>=0 for j in I if j not in(I[k-1],I[k],I[(k+1)%len(I)])): continue
            q=X(a,b,c)/max(((a-b)**2).sum(),((b-c)**2).sum(),((c-a)**2).sum())
            if best is None or q>best[0]: best=(q,k)
        if best is None: raise Exception('outline crosses itself near %s'%p[I[0]])
        k=best[1]; T.append(p[[I[k-1],I[k],I[(k+1)%len(I)]]]); I.pop(k)
    T.append(p[I]); return T
def split(poly,a,b):      # polygon (n x columns, x and z are columns 0,2) -> part left of a->b, part right of it
    h=(b[0]-a[0])*(poly[:,2]-a[1])-(b[1]-a[1])*(poly[:,0]-a[0]); n=np.hypot(*(b-a)); h=h/max(n,1e-9); h[abs(h)<1e-5]=0
    if (h>=0).all(): return poly,None
    if (h<=0).all(): return None,poly
    L,R=[],[]
    for j in range(len(poly)):
        k=(j+1)%len(poly); P,Q=poly[j],poly[k]
        if h[j]>=0: L.append(P)
        if h[j]<=0: R.append(P)
        if h[j]*h[k]<0: m=P+(Q-P)*(h[j]/(h[j]-h[k])); L.append(m); R.append(m)
    return np.array(L),np.array(R)
def cut(polys,K):      # polygons against the convex pieces K -> inside, outside
    IN=[]
    for k in K:
        out=[]; lo_,hi_=k.min(0),k.max(0)
        for p in polys:
            if (p[:,0].max()<=lo_[0] or p[:,0].min()>=hi_[0] or p[:,2].max()<=lo_[1] or p[:,2].min()>=hi_[1]): out.append(p); continue
            for j in range(len(k)):
                p,r=split(p,k[j],k[(j+1)%len(k)])
                if r is not None and len(r)>2: out.append(r)
                if p is None or len(p)<3: p=None; break
            if p is not None: IN.append(p)
        polys=out
    return IN,polys
fan=lambda P:[p[[0,j,j+1]] for p in P for j in range(1,len(p)-1)]
def band(K,w):      # convex pieces of a strip of width w beside K, away from the asphalt
    t=np.gradient(K,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.c_[t[:,1],-t[:,0]]; return n
def inside(q,T):
    m=np.zeros(len(q),bool)
    for a,b,c in T: X=lambda u,v:(v[0]-u[0])*(q[:,1]-u[1])-(v[1]-u[1])*(q[:,0]-u[0]); m|=(X(a,b)>=0)&(X(b,c)>=0)&(X(c,a)>=0)
    return m
ZT=ears(Z)
def side(K,m):      # unit vectors from the kerb line towards the point m (behind the kerb)
    t=np.gradient(K,axis=0); t/=np.hypot(*t.T)[:,None]; n=np.c_[t[:,1],-t[:,0]]; i=np.hypot(*(K-m).T).argmin(); return n*np.sign(n[i]@(m-K[i]))
G_N=np.vstack([KN,NORTH[1:]]); G_S=np.vstack([KS,A_((-1772,-3188.2),(-1784,-3190.2)),WEST[:1]]); G_H=np.vstack([KH,A_((-1740.6,-3195.1),(-1750.05,-3199.3),(-1754.2,-3190.9),(-1757,-3187.6))]); G_E=KE
KERB=[(KN,side(KN,A_(-1762,-3214.5)),2.1),(KS,side(KS,A_(-1777,-3192)),1.8),(KH,side(KH,A_(-1753,-3200.9)),1.),(KE,side(KE,A_(-1729.4,-3219.5)),0.)]; GREEN=[ears(g) for g in(G_N,G_S,G_H,G_E)]
WALK=[]
for K,n,w in KERB:
    if w: E=K+n*w; WALK+=[q if area(q)>0 else q[::-1] for q in(np.array([K[i],K[i+1],E[i+1],E[i]]) for i in range(len(K)-1)) if abs(area(q))>1e-4]
PAVED=lambda q:inside(q,ZT)&~np.any([inside(q,g) for g in GREEN],0)
# where the kerb goes down to the road: crossings and ends
C_E=(A_(-1772.9,-3212.9),A_(-1777.6,-3197.6)); DROP=A_(WEST[-1],WEST[1],(-1772.6,-3213.9),(-1777.9,-3196.9),KN[-1],KS[-1],KH[0],KH[-1],KE[0],KE[-1])
def lift(q):      # height of pavement and grass over the sheet
    d=np.min([np.hypot(*(q-p).T) for p in DROP],0); E=np.vstack([Z,Z[:1]])[len(WEST)-1:]; z=np.full(len(q),99.)
    for a,b in zip(E[:-1],E[1:]): u=np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1); z=np.minimum(z,np.hypot(*(q-a-u[:,None]*(b-a)).T))
    f=np.clip((d-1.3)/1.2,0,1); f=f*f*(3-2*f); g=np.clip(z/1.2,0,1); return .10*np.minimum(f,g*g*(3-2*g))+.004
def load():
    F=[f for f in glob.glob(O+'*.kn5') if re.match(r'(c000|c200|circle)_(?!far|hills|mfar|houses|landmarks|junction)',os.path.basename(f))]; return {f:read(f) for f in F}
FLAT=re.compile('^1ROAD|^1GRAVEL|^1GRASS|^1ROCK|^UL_|^1KERB|^XR_|LINES|KT_DECAL|KT_PATCH|KT_DRAIN|KT_LID|GRSK|^RS_|^BL_|^KT_KERB'); SOLID=re.compile('^1(ROAD|GRAVEL|GRASS|ROCK|KERB)')
if __name__=='__main__':
    D=load(); old=[]; paved=[]; bb=(Z.min(0)-3,Z.max(0)+3)
    for k in D.values():
        for o,M,_ in walk(k.root):
            if o.type==2 and len(o.i) and o.rend and SOLID.match(o.name) and o.lod[0]<5:
                T=((np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3])[np.asarray(o.i).reshape(-1,3)]; q=T[:,:,[0,2]]; m=((q.max(1)>bb[0]-18)&(q.min(1)<bb[1]+18)).all(1); old.append(T[m]); re.match('1ROAD(?!_C0W|_KTPAVE)',o.name) and paved.append(T[m])
    old=np.vstack(old); paved=np.vstack(paved)
    # the sheet: heights on a 0.8 m grid, as smooth as possible, equal to the old surfaces on the outline and close to them inside
    d=.8; o0=bb[0]; nx,nz=((bb[1]-o0)/d).astype(int)+2; X,Y=np.meshgrid(np.arange(nx),np.arange(nz),indexing='ij'); q=o0+np.c_[X.ravel(),Y.ravel()]*d; id_=lambda i,j:i*nz+j
    rows,cols,vals,rhs=[],[],[],[]; n=0
    def eq(c,v,b,w):
        global n; rows.extend([n]*len(c)); cols.extend(c); vals.extend(np.asarray(v,float)*w); rhs.append(b*w); n+=1
    def data(P,y,w):
        for (x,z),b in zip((P-o0)/d,y): i,j=int(x),int(z); u,v=x-i,z-j; eq([id_(i,j),id_(i+1,j),id_(i,j+1),id_(i+1,j+1)],[(1-u)*(1-v),u*(1-v),(1-u)*v,u*v],b,w)
    for i in range(nx):
        for j in range(nz):
            if 0<i<nx-1: eq([id_(i-1,j),id_(i,j),id_(i+1,j)],[1,-2,1],0,1.)
            if 0<j<nz-1: eq([id_(i,j-1),id_(i,j),id_(i,j+1)],[1,-2,1],0,1.)
            if i<nx-1 and j<nz-1: eq([id_(i,j),id_(i+1,j),id_(i,j+1),id_(i+1,j+1)],[1,-1,-1,1],0,1.4)
    E=np.vstack([np.linspace(a,b,max(2,int(np.hypot(*(b-a))/.4)+1))[:-1] for a,b in zip(Z,np.roll(Z,-1,0))]); near=lambda P:cover(old,P); y=near(E); yp=cover(paved,E); y=np.where((yp>-1e8)&(abs(yp-y)<.35),yp,y); ok=y>-1e8; ok&=abs(y-np.median(np.stack([np.roll(np.where(ok,y,np.nan),k) for k in range(-3,4)]),0))<.12; data(E[ok],y[ok],6.); print('outline points',len(E),'used',int(ok.sum()))
    q=q[(X.ravel()<nx-1)&(Y.ravel()<nz-1)]; m=inside(q,ZT); yi=np.where(cover(paved,q)>-1e8,cover(paved,q),near(q)); g=m&(yi>-1e8); data(q[g],yi[g],.035); g=(~m)&(yi>-1e8); data(q[g],yi[g],.25)
    A=csr_matrix((vals,(rows,cols)),shape=(n,nx*nz)); H=spsolve((A.T@A).tocsc(),A.T@np.array(rhs)).reshape(nx,nz)
    def sheet(P):      # linear on the two triangles of each cell
        x,z=((P-o0)/d).T; i=np.clip(np.floor(x+1e-9).astype(int),0,nx-2); j=np.clip(np.floor(z+1e-9).astype(int),0,nz-2); u,v=x-i,z-j; a,b,c,e=H[i,j],H[i+1,j],H[i,j+1],H[i+1,j+1]; return np.where(u>=v,a+(b-a)*u+(e-b)*v,a+(e-c)*u+(c-a)*v)
    print('sheet against the old outline mm: middle %.0f, 95%% %.0f, most %.0f'%tuple(np.percentile(abs(sheet(E[ok])-y[ok])*1000,[50,95,100]))); e_=abs(sheet(E[ok])-y[ok]); print('   over 3 cm at',E[ok][e_>.03].round(1).tolist()[:12]); r=roads()[1]
    P=np.vstack([np.linspace(at(np.array([1380.]),np.array([0.]))[0],r.P[0],25),r.P[1:40]]); h=sheet(P); print('drive in, height every 4 m',np.round(h[::4]-h[0],2).tolist())
    # materials and pictures
    want={'asphalt':'c200_mroad','C0_WALK':'c000_near','KT_CONCMID':'c000_near','grass':'c200_ground','FD_LUSH':'c200_ground','paint':'c000_paint'}; ML,TX,NM=[],{},{}
    for a,f in want.items():
        k=D[[x for x in D if os.path.basename(x)==f+'.kn5'][0]]; mt=next(x for x in k.mats if x.name==a); NM[a]=len(ML); ML.append(mt.raw)
        for t in mt.samp.values(): TX[t]=k.tex[t]
    MESH=[]
    def mesh(name,mt,V,I,lod,fl=(0,1,0),smooth=True):      # V: x y z u v per corner of triangles
        V=np.asarray(V,float).reshape(-1,3,5); n_=np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]); a=np.linalg.norm(n_,axis=1); V,n_=V[a>2e-6],n_[a>2e-6]
        if smooth: f=n_[:,1]<0; V[f]=V[f][:,::-1]; n_[f]*=-1
        P=V.reshape(-1,5); N=np.repeat(n_,3,0)
        if smooth: _,w=np.unique(P[:,:3].round(3),axis=0,return_inverse=True); w=np.ravel(w); S=np.stack([np.bincount(w,N[:,c]) for c in range(3)],1); N=S[w]
        N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; C=np.c_[P,N].round(5); U,w=np.unique(C,axis=0,return_inverse=True); w=np.ravel(w); assert len(U)<65536; t=np.cross(U[:,5:8],[0,1,0]); l=np.linalg.norm(t,axis=1); t[l<1e-3]=[1,0,0]; t/=np.linalg.norm(t,axis=1)[:,None]; v=np.c_[U[:,:3],U[:,5:8],U[:,3:5],t].astype('<f4'); c=(v[:,:3].min(0)+v[:,:3].max(0))/2
        MESH.append(struct.pack('<i',2)+st(name)+struct.pack('<ib',0,1)+struct.pack('<3b',*fl)+struct.pack('<i',len(v))+v.tobytes()+struct.pack('<i',len(w))+w.astype('<u2').tobytes()+struct.pack('<2i2f4fb',NM[mt],0,0.,lod,*c,float(np.linalg.norm(v[:,:3]-c,axis=1).max()),1)); print('  %-22s %-10s corners %d triangles %d'%(name,mt,len(v),len(w)//3))
    # areas: every grid triangle is cut exactly along kerbs
    cell=[]
    for i in range(nx-1):
        for j in range(nz-1):
            c=[o0+d*np.array(v,float) for v in((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            for t in((0,1,2),(0,2,3)): p=np.array([c[x] for x in t]); cell.append(np.c_[p[:,0],np.zeros(3),p[:,1]])
    inZ,_=cut(cell,ZT); wk,rest=cut(inZ,WALK); gr,road=cut(rest,[t for g in GREEN for t in g]); m2=lambda P:sum(abs(area(p[:,[0,2]])) for p in P); print('m2: asphalt %.0f, pavement %.0f, grass %.0f, outline %.0f'%(m2(road),m2(wk),m2(gr),abs(area(Z))))
    def lay(P,up,uv): T=np.array(fan(P)); q=T[:,:,[0,2]].reshape(-1,2); y=sheet(q)+(lift(q) if up else 0); return np.c_[q[:,0],y,q[:,1],uv(q)]
    mesh('1ROAD_DJ_0','asphalt',lay(road,0,lambda q:q/7.),None,3000.); mesh('1ROAD_C0W_DJ_0','C0_WALK',lay(wk,1,lambda q:q*.13),None,900.); mesh('1GRASS_S_DJ_0','grass',lay(gr,1,lambda q:q*.25),None,3000.)
    kv=[]
    for K,n_,w in KERB:
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(K,axis=0).T))]/1.5; a=np.c_[K[:,0],sheet(K)-.03,K[:,1]]; b=np.c_[K[:,0],sheet(K)+lift(K)+.004,K[:,1]]; J=K+n_*.15; c=np.c_[J[:,0],sheet(J)+lift(J)+.004,J[:,1]]
        for (p,u),(q_,v) in(((a,0.),(b,.12)),((b,0.),(c,.1))):
            for i in range(len(K)-1): A,B,C,E_=[np.r_[x,y_] for x,y_ in((p[i],(u,L[i])),(p[i+1],(u,L[i+1])),(q_[i+1],(v,L[i+1])),(q_[i],(v,L[i])))]; kv+=[A,B,C,A,C,E_]
    kv=np.array(kv).reshape(-1,3,5); fn=np.cross(kv[:,1,:3]-kv[:,0,:3],kv[:,2,:3]-kv[:,0,:3]); mid=kv[:,:,[0,2]].mean(1); away=np.zeros((len(kv),3)); 
    for K,n_,w in KERB: t=cKDTree(K); dd,i=t.query(mid); m=dd<.6; away[m]=np.c_[-n_[i[m],0],np.full(m.sum(),1.),-n_[i[m],1]]
    f=(fn*away).sum(1)<0; kv[f]=kv[f][:,::-1]; mesh('1KERB_DJ_0','KT_CONCMID',kv,None,900.,smooth=False)
    # paint
    PA=[]; UP=.013; allroad=cover
    def paint(poly):      # any outline, cut along the grid so that it lies on the road
        poly=np.asarray(poly,float); lo_,hi_=poly.min(0),poly.max(0); C=[c for c in cell if c[:,0].max()>lo_[0] and c[:,0].min()<hi_[0] and c[:,2].max()>lo_[1] and c[:,2].min()<hi_[1]]
        if inside(poly.mean(0)[None],ZT)[0]: P,_=cut(C,ears(poly)); T=np.array(fan(P)).reshape(-1,3); y=sheet(T[:,[0,2]])
        else:      # outside the sheet: on whatever asphalt there is
            T=np.array([np.c_[t[:,0],np.zeros(3),t[:,1]] for t in ears(poly)]); T=T.reshape(-1,3); y=cover(paved,T[:,[0,2]]); 
            if (y<-1e8).any(): return
        PA.append(np.c_[T[:,0],y+UP,T[:,2],T[:,[0,2]]*.5])
    def line(K,w=.12,dash=None):
        K=fine(np.asarray(K,float),.4); t=np.gradient(K,axis=0); t/=np.hypot(*t.T)[:,None]; n_=np.c_[-t[:,1],t[:,0]]*w/2; L=np.arange(len(K))*np.hypot(*(K[1]-K[0]))
        for i in range(len(K)-1):
            if dash is None or (L[i]%sum(dash))<dash[0]: paint([K[i]-n_[i],K[i+1]-n_[i+1],K[i+1]+n_[i+1],K[i]+n_[i]])
    def zebra(a,b,L,skip=.25):      # bars of 0.5 m, 0.5 m apart, from kerb to kerb
        u=(b-a)/np.hypot(*(b-a)); v=np.array([u[1],-u[0]]); t=skip
        while t<np.hypot(*(b-a))-.4: c=[a+u*(t+x)+v*y_ for x,y_ in((0,-L/2),(.5,-L/2),(.5,L/2),(0,L/2))]; t+=1.; (PAVED(np.array(c)).all() if inside(np.mean(c,0)[None],ZT)[0] else 1) and paint(c)
    def arrow(p,ang,kind):      # p tip side middle, driving direction ang; outline in metres forward / right
        f=np.array([np.cos(ang),np.sin(ang)]); r_=np.array([-f[1],f[0]]); W=lambda L:np.array([p+f*a+r_*b for a,b in L])
        if 's' in kind: paint(W([(-2.2,-.08),(1.,-.08),(1.,.08),(-2.2,.08)])); paint(W([(1.,-.3),(2.2,0),(1.,.3)]))
        for k,s in(('l',-1),('r',1)):
            if k in kind:
                if 's' not in kind: paint(W([(-2.2,-.08),(.5,-.08),(.5,.08),(-2.2,.08)]))
                b=.5 if 's' not in kind else -.6; paint(W([(b-.16,s*.0),(b,s*.0),(b,s*.75),(b-.16,s*.75)])); paint(W([(b-.42,s*.75),(b-.08,s*1.45),(b+.26,s*.75)]))
    CEN=A_((-1770.7,-3203.75),(-1765,-3203.4),(-1756,-3204.5),(-1748,-3206.7),(-1740,-3209.4),(-1732,-3212.)); DIV=A_((-1770.0,-3207.8),(-1765,-3207.4),(-1757.5,-3208.1),(-1750,-3210.1),(-1744,-3211.6))
    i=np.hypot(*(CEN-A_(-1756,-3204.5)).T).argmin(); line(CEN[:i+1]); line(CEN[i:],dash=(3.,3.)); line(DIV[:3]); line(DIV[2:],dash=(2.,2.))
    paint(A_((-1769.35,-3211.75),(-1768.85,-3211.6),(-1770.75,-3203.9),(-1771.25,-3204.05))); zebra(*C_E,3.4); zebra(A_(-1792.6,-3218.6),A_(-1795.9,-3203.4),3.4); paint(A_((-1796.6,-3215),(-1796.1,-3214.85),(-1798.1,-3208.6),(-1798.6,-3208.75)))
    line(A_((-1780.4,-3217.2),(-1780.3,-3213.5),(-1779.3,-3209.5),(-1777.6,-3206.1)),dash=(1.,1.)); line(A_((-1783.4,-3203.6),(-1781,-3204.8),(-1778,-3205.4)),dash=(1.,1.))      # turning guides, as on the main road
    hd=lambda a,b:float(np.arctan2(b[1]-a[1],b[0]-a[0])); arrow(A_(-1763.5,-3209.4),hd((-1757,-3209.9),(-1765,-3209.3)),'sr'); arrow(A_(-1763.5,-3205.4),hd((-1757,-3206.3),(-1765,-3205.4)),'l'); arrow(A_(-1748,-3212.2),hd((-1744,-3213.2),(-1752,-3211.4)),'sr'); arrow(A_(-1749.5,-3208.3),hd((-1744,-3209.8),(-1752,-3207.6)),'l')
    mesh('ROADLINES_DJ_0','paint',np.vstack(PA),None,900.)
    # what was there before goes
    gone={}; near_=lambda q:np.min([np.hypot(*(q-p).T) for p in Z],0)
    for f,k in D.items():
        ch=0
        for o,M,_ in list(walk(k.root)):
            if o.type!=2 or not len(o.i): continue
            v=np.asarray(o.v,float); w=(np.c_[v[:,:3],np.ones(len(v))]@M)[:,:3]
            if (w[:,[0,2]].max(0)<Z.min(0)).any() or (w[:,[0,2]].min(0)>Z.max(0)).any(): continue
            I=np.asarray(o.i).reshape(-1,3); q=w[I][:,:,[0,2]]; hit=((q.max(1)>Z.min(0))&(q.min(1)<Z.max(0))).all(1)
            if not hit.any(): continue
            assert np.abs(np.asarray(M)-np.eye(4)).max()<1e-5,o.name
            if FLAT.search(o.name):
                keep=[]; bad=np.zeros(len(I),bool)
                for t in np.flatnonzero(hit):
                    a,b=cut([v[I[t]]],ZT)
                    if a: bad[t]=1; keep+=fan(b)
                if bad.any(): keep=[t for t in keep if np.linalg.norm(np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3]))>4e-5]; put(o,np.array(keep).reshape(-1,3,v.shape[1]),bad); ch+=1; gone[re.sub(r'[_\d]+$','',o.name)]=gone.get(re.sub(r'[_\d]+$','',o.name),0)+int(bad.sum())
            else:
                c=comps(I,len(v)); dead=np.zeros(len(I),bool); mv=0
                for j in np.unique(c[hit]):
                    t=c==j; p=w[I[t]].reshape(-1,3); b=p[p[:,1]<p[:,1].min()+.15][:,[0,2]].mean(0)[None]
                    if not inside(b,ZT)[0]: continue
                    base=p[:,1].min()-sheet(b)[0]; kerbd=min(np.hypot(*(K-b).T).min() for K,_,_ in KERB); bad=(PAVED(b)[0] or kerbd<.35) and base<2.5; plant=bool(re.match('SG_|KP_|SU_|KT_STONES|GRASS',o.name))
                    if plant and not bad: bad=min(np.hypot(*(K+n_*w_/2-b).T).min()-w_/2 for K,n_,w_ in KERB if w_)<.15
                    if not plant and not o.name.startswith('ST_L'): print('   ',os.path.basename(f),o.name,'at',b[0].round(1).tolist(),'%.1f..%.1f m over the sheet'%(base,p[:,1].max()-sheet(b)[0]),'GOES' if bad else 'stays')
                    if bad: dead|=t
                if dead.any(): ch+=1; put(o,np.zeros((0,3,v.shape[1])),dead); gone[re.sub(r'[_\d]+$','',o.name)]=gone.get(re.sub(r'[_\d]+$','',o.name),0)+int(dead.sum())
        if ch and not DRY: save(f,k)
    print('taken away (triangles)',gone); out='scratchpad/dj/c200_junction.kn5' if DRY else O+'c200_junction.kn5'
    open(out,'wb').write(head(5,list(TX.items()),ML)+root('c200_junction',len(MESH))+b''.join(MESH)); read(out,False); print('JUNCTION',out)

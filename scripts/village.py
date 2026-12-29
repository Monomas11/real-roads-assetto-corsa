# Godovic behind the roundabout (OSM outlines), streets, fences, hedges, parked cars, mailboxes, bins, garden trees -> out/f/village.kn5
import sys,re; sys.path.insert(0,'scripts'); src=open('scripts/houses.py',encoding='utf-8').read(); cut=src.index("BOX=[]    # footprints"); pre=src[:cut].replace("out/k_main.kn5","out/f/main.kn5").replace("Kn(120)","Kn(160)"); exec(pre)
import osmrast as OS; from exact import surfx; from _prof import hi as HI,lo as LO; r=np.random.default_rng(161); CR=np.array([2565.5,972.5]); BOX=[]
exec(src[src.index("def foot("):].split('\n')[0])
KH=read('out/f/houses.kn5'); KJ=read('out/f/junctions.kn5')
tri_=lambda k,rx:np.vstack([o.v[o.i][:,:,:3] for o,_,_ in walk(k.root) if o.type==2 and re.match(rx,o.name) and len(o.i)]).astype(float)
near=lambda R,c,d:R[np.linalg.norm(R[:,:,[0,2]].mean(1)-c,axis=1)<d]
ALLG=np.vstack([near(tri_(km,r'1GRASS|1ROCK|1ROAD|BACKGROUND'),np.array([2300.,800.]),1700),near(tri_(KJ,r'1GRASS|1ROAD'),np.array([2300.,800.]),1700)]); ALLR=np.vstack([tri_(km,r'1ROAD_|1GRASS_GRAVEL'),tri_(KJ,'1ROAD')]); GG=np.vstack([tri_(km,r'1GRASS|1ROCK|1ROAD'),tri_(KJ,'1GRASS|1ROAD')])
def gnd(p,R=None): p=np.atleast_2d(np.asarray(p,float)); R=ALLG if R is None else R; return surfx(R[(np.abs(R[:,:,[0,2]].mean(1)-p.mean(0))<np.ptp(p,axis=0).max()/2+70).all(1)],p)
def road(p): p=np.atleast_2d(p); d,s=tr.query(p); l=((p-P[s][:,[0,2]])*rt[s]).sum(1); return np.where(d<30,np.maximum(LO[s]-l,l-HI[s]),d)     # distance outside the main asphalt
JR=cKDTree(tri_(KJ,'1ROAD').reshape(-1,3)[:,[0,2]])
exist=cKDTree(np.vstack([o.v[:,[0,2]] for k in(km,KH) for o,_,_ in walk(k.root) if o.type==2 and re.match(r'(1WALL_)?(AUTO_|D\d_HOUSE|D\d_GAR|HX_WALL|HX_BODY)',o.name)]).astype(float))
# ---------- buildings
def minrect(p):
    best=None
    for i in range(len(p)-1):
        e=p[i+1]-p[i]; L=np.linalg.norm(e)
        if L<1.5: continue
        e/=L; q=np.c_[p@e,p@np.array([-e[1],e[0]])]; a=np.ptp(q,axis=0); 
        if best is None or a.prod()<best[0]: c=(q.max(0)+q.min(0))/2; best=(a.prod(),e,a,c[0]*e+c[1]*np.array([-e[1],e[0]]))
    return best[1:] if best else None
B=[]; roadn=cKDTree(np.vstack([(lambda q:np.vstack([q[i]+(q[i+1]-q[i])*t for i in range(len(q)-1) for t in(0,.25,.5,.75)]))(OS.xy(q)) for t,q in OS.W.values() if t.get('highway') in('primary','secondary','residential','unclassified','service') and len(q)>1]))
for t,q in OS.W.values():
    if 'building' not in t or len(q)<4 or t['building'] in('ruins','roof','greenhouse'): continue
    p=OS.xy(q); c=p.mean(0); d=np.linalg.norm(c-CR); m=minrect(p)
    if m is None or d>720: continue
    e,a,c=m
    if a.min()<2.2 or exist.query(c)[0]<13+a.max()*.3 or road(c)[0]<a.max()/2+3 or JR.query(c)[0]<a.max()/2+2.5: continue
    B.append((d,t['building'],e,a,c))
B.sort(key=lambda x:x[0]); print('village buildings',len(B)); WALLS=['HX_WHITE']*5+['HX_CREAM']*3+['HX_YELLOW']*2+['HX_PALE']*3+['HX_OLD']; ROOFS=['HX_TILE']*5+['HX_ROOFBR']*4+['HX_ROOFGR']*2+['HX_TILEOLD']*2; HO=[]; used=set(); nlit=0
for d,kind,e,a,c in B:
    ax=e if a[0]>=a[1] else np.array([-e[1],e[0]]); L,W=max(a),min(a); f=np.array([-ax[1],ax[0]]); f=f if f@(CR-c)>0 else -f
    cor=np.array([c+ax*x*L/2+f*z*W/2 for x in(-1,1) for z in(-1,1)]+[c]); y=gnd(cor)
    if np.isnan(y).any(): continue
    y0=float(np.median(y)+.15); h=House('V',c[0],c[1],y0,f); area=L*W; low=y0-y.min()+1.; x0,x1,z0,z1=-L/2,L/2,-W/2,W/2; wall=WALLS[r.integers(len(WALLS))]; rf=ROOFS[r.integers(len(ROOFS))]; far=d>330
    HO.append((d,h,L,W,area,kind))
    if kind=='church':
        h.body('HX_WHITE',x0,x1,z0,z1,8.5,14.,'HX_TILE',over=.5,y0=-low); tx=x0-2.2; h.dim=(tx-2.6,tx+2.6,-2.6,2.6); h.box('HX_WHITE',(tx-2.6,-low,-2.6),(tx+2.6,19,2.6),3.,name='HX_BODY',lod=(0,1500)); 
        for q in(((-1,1),(1,1)),((1,1),(1,-1)),((1,-1),(-1,-1)),((-1,-1),(-1,1))): h.poly('HX_ROOFGR',[(tx+q[0][0]*2.9,19,q[0][1]*2.9),(tx+q[1][0]*2.9,19,q[1][1]*2.9),(tx,28.5,0)],out=(q[0][0]+q[1][0],.6,q[0][1]+q[1][1]),name='HX_ROOF',lod=(0,1500))
        for sd in'flr': h.op(12,0 if sd!='f' else tx,14.8,1.2,2.2,sd,frame=None,sill=False)
        [h.op(12,x,3.,1.1,3.2,frame=None,sill=False) for x in np.linspace(x0+3,x1-3,3)]; continue
    if area>1300 or kind in('industrial','commercial'):
        h.body('HX_PALE',x0,x1,z0,z1,7.5,8.6,'HX_CORR',over=.3,y0=-low); [h.op(7,x,.2,3.8,3.8,frame=None,sill=False) for x in np.arange(x0+5,x1-4,9.)]; [h.op(12,x,5.2,3.,1.1,frame=None,sill=False) for x in np.arange(x0+4,x1-3,5.)]; continue
    if kind in('garage','shed','hayrack','barn','transformer_tower','service') or area<62:
        big=kind in('hayrack','barn') or area>90; ev=4.2 if big else 2.4; h.body('HX_WOOD' if big or r.random()<.5 else wall,x0,x1,z0,z1,ev,ev+min(W*.36,3.6),rf,over=.4,y0=-low); h.op(8 if big else 7,0,.1,min(2.6,L*.5),min(2.2,ev-.3),frame=None,sill=False); continue
    st_=2 if area>95 or r.random()<.6 else 1; ev=2.95*st_+.4+(0 if st_==2 else .2); rg=ev+W/2*r.uniform(.62,.82); h.body(wall,x0,x1,z0,z1,ev,rg,rf,over=.8,gable='HX_WOOD' if r.random()<.28 else None,plinth=None if far else('HX_GREY',.45),y0=-low); fr_=None if far else('HX_TRIMW' if r.random()<.5 else 'HX_RAIL'); nx=max(2,int(L/3.1)); xs=(np.arange(nx)+.5)/nx*L+x0; dr=int(r.integers(nx)); 
    for fl_ in range(st_):
        for i,x in enumerate(xs):
            if fl_==0 and i==dr: h.op(4 if r.random()<.5 else 10,x,.1,1.05,2.1,sill=False,frame=fr_); continue
            lit=r.random()<.30; nlit+=lit; h.op(14 if lit else int(r.choice([1,1,0,3])),x,.95+2.95*fl_,1.15,1.3,lit=lit,frame=fr_,sill=not far)
        for sd in'lr':
            for z_ in(-W*.23,W*.23): lit=r.random()<.25; nlit+=lit; h.op(14 if lit else 1,z_,.95+2.95*fl_,1.05,1.25,sd,lit=lit,frame=None,sill=False)
    if W>7: [h.op(1,0,ev+.5,.95,1.05,sd,frame=None,sill=False) for sd in'lr']
    if st_==2 and r.random()<.55 and not far: xa=xs[0]-1.; xb=min(xa+L*r.uniform(.4,.75),x1-.2); h.balcony(max(xa,x0+.2),xb,3.05)
    if L>8: h.chimney(r.uniform(-.25,.25)*L,-W*.12,rg-1.2,rg+1.0,.6)
print('houses',len(HO),'lit windows',nlit)
# ---------- streets of the village on the ground
rk=cKDTree(P[:,[0,2]]); L_=0
def strip(C,w,mt,name,uv,dy):
    t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; m=int(t[-1]/2)+2; u=np.linspace(0,t[-1],m); c=np.c_[np.interp(u,t,C[:,0]),np.interp(u,t,C[:,1])]; k=np.ones(5)/5; c=np.c_[np.convolve(np.pad(c[:,0],2,'edge'),k,'valid'),np.convolve(np.pad(c[:,1],2,'edge'),k,'valid')]; e=np.gradient(c,axis=0); e/=np.linalg.norm(e,axis=1)[:,None]+1e-9; N=np.c_[-e[:,1],e[:,0]]; off=np.array([-w/2,-w/6,w/6,w/2]); Q=np.stack([c+N*o for o in off],1); y=gnd(Q.reshape(-1,2)).reshape(m,4); keep=np.isfinite(y).all(1)&(road(c)>9)&(JR.query(c)[0]>1.6); y=np.nan_to_num(y); y=y+dy+.0016*np.minimum(tr.query(c)[0],430)[:,None]; V=np.c_[Q[:,:,0].ravel(),y.ravel(),Q[:,:,1].ravel()]; I=[]
    for i in range(m-1):
        if keep[i] and keep[i+1]:
            for j in range(3): a=i*4+j; I+=[[a,a+1,a+4],[a+1,a+5,a+4]]
    if not I: return 0
    I=np.array(I); T=V[I]; fn=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); I[fn[:,1]<0]=I[fn[:,1]<0][:,::-1]; K.add(name,mt,v11(V,np.tile(UP,(len(V),1)),V[:,[0,2]]*uv),I,(0,0),(0,1,0)); return t[-1]
for t,q in OS.W.values():
    hw=t.get('highway')
    if hw not in('primary','secondary','secondary_link','residential','unclassified','service','track') or len(q)<2: continue
    C=OS.xy(q); 
    if np.linalg.norm(C-CR,axis=1).min()>600: continue
    g=hw=='track'; w={'primary':6.4,'secondary':6.,'secondary_link':4.5,'residential':4.6,'unclassified':4.4,'service':3.2,'track':2.4}[hw]; L_+=strip(C,w,'VG_GRAV' if g else 'VG_ASPH','VG_TRACK' if g else 'VG_STREET',.25 if g else 1/7.,.07)
print('streets %.0f m'%L_)
KF=read('out/f/fields.kn5'); FILL=[(o.v[o.i]).astype(float) for o,_,_ in walk(KJ.root) if o.type==2 and o.name.startswith('1GRASS_JN_FILL')]; F=np.vstack(FILL)[:,:,:6]
old_f=np.vstack([o.v[o.i][:,:,[0,2]].mean(1) for o,_,_ in walk(KF.root) if o.type==2 and o.name.startswith('FD_FIELD') and len(o.i)]).astype(float); BR=[7440,7560,7640,7760,7870,7985,8110,8215,8330,8440,9000]
F=subdiv(F,3.)[0]; c=F[:,:,[0,2]].mean(1); d_,s_=tr.query(c); side=np.einsum('ab,ab->a',c-P[s_][:,[0,2]],rt[s_])>0; seg=np.digitize(s_,BR); par=seg*2+side; RB_=cKDTree(tri_(KJ,'1ROAD').reshape(-1,3)[:,[0,2]]); sk=RB_.query(c)[0]>1.8+.8*noise3(np.c_[c[:,0],0*c[:,0],c[:,1]],3.,5); sk&=exist.query(c)[0]>4; F,par,c=F[sk],par[sk],c[sk]; sl_=np.cross(F[:,1,:3]-F[:,0,:3],F[:,2,:3]-F[:,0,:3]); sl_=abs(sl_[:,1])/np.maximum(np.linalg.norm(sl_,axis=1),1e-9)
for p_ in np.unique(par):
    a=max(7440,BR[p_//2-1]); b=min(n-1,BR[p_//2]-1); q=P[b][[0,2]]-P[a][[0,2]]; q/=np.linalg.norm(q); nr=np.array([-q[1],q[0]])
    for t_,m_ in(('FD_MOWN',sl_>=.925),('FD_LUSH',sl_<.925)):
        f=F[(par==p_)&m_]
        if not len(f): continue
        X=f.reshape(-1,6); uv=np.c_[X[:,[0,2]]@nr/14.4+p_*.37,X[:,[0,2]]@q/28.8]; V,I=weld(np.c_[X,uv].reshape(-1,3,8)); V=V.copy(); V[:,1]+=.03+.0014*tr.query(V[:,[0,2]])[0]; K.add('FD_FIELD',t_,v11(V[:,:3],V[:,3:6],V[:,6:8]),I,(0,0),(0,1,0))
print('field over the filled ground',len(F))
# ---------- things around the houses
CARS=[(168,30,28),(214,214,212),(38,42,48),(120,126,132),(30,58,104),(70,84,66),(196,190,176),(96,24,32)]; ncar=0; occ=[]
def car(p,ang,ci,est=False):
    global ncar
    p=np.array(p,float); f=np.array([math.cos(ang),0,math.sin(ang)]); s=np.array([-f[2],0,f[0]]); wh=np.array([[x,z] for x in(-1.28,1.28) for z in(-.72,.72)]); q=p+wh[:,:1]*f[[0,2]]+wh[:,1:]*s[[0,2]]; y=gnd(q,GG)
    if np.isnan(y).any() or np.ptp(y)>.7 or (road(q)<1.2).any() or (len(occ) and np.linalg.norm(np.array(occ)-p,axis=1).min()<2.3): return False
    A=np.c_[wh,np.ones(4)]; co=np.linalg.lstsq(A,y,rcond=None)[0]; f3=f+UP*co[0]; f3/=np.linalg.norm(f3); s3=s+UP*co[1]; s3-=f3*(s3@f3); s3/=np.linalg.norm(s3); u3=np.cross(s3,f3); u3=u3 if u3[1]>0 else -u3; o=np.array([p[0],co[2],p[1]]); W=lambda a:o+np.outer(a[:,0],f3)+np.outer(a[:,1],u3)+np.outer(a[:,2],s3); uvc=((ci%4+.5)/4,(ci//4+.5)/4); uvk=(.125,.875); uvl=(.375,.875); uvr=(.625,.875); uvg=(.875,.875)
    pr=[(-2.02,.32,.80),(-2.08,.58,.84),(-2.0,.90,.80),(-1.93 if est else -1.60,.96,.78),(-1.70 if est else -1.0,1.40,.60),(.15,1.46,.60),(.95,.98,.76),(1.85,.80,.76),(2.08,.56,.80),(2.04,.30,.78)]     # outline: x, y, half width
    def quad(a,uv,m='VG_CAR',o_=None): a=np.array(a,float); g=np.cross(a[1]-a[0],a[2]-a[0]); a=a[::-1] if g@np.array(o_,float)<0 else a; q_=W(a); n_=np.cross(q_[1]-q_[0],q_[2]-q_[0]); K.add('VG_CAR',m,v11(q_,np.repeat(n_[None],len(q_),0),np.tile(uv,(len(q_),1))),[[0,i,i+1] for i in range(1,len(q_)-1)],(0,420),(1,1,0))
    for i in range(len(pr)-1):
        (a,b,w),(c_,d,v)=pr[i],pr[i+1]; gl=i in(3,5); quad([(a,b,-w),(a,b,w),(c_,d,v),(c_,d,-v)],uvg if gl else uvc,'VG_GLASS' if gl else 'VG_CAR',(-(d-b)*1.,(c_-a),0) if (c_-a)**2+(d-b)**2>0 else UP)
    for sg in(-1,1):
        L1=[(x,y_,sg*w) for x,y_,w in pr]; lowp=[L1[0],L1[1],L1[2],L1[3],L1[6],L1[7],L1[8],L1[9]]; quad([lowp[0],lowp[1],lowp[2],lowp[3],lowp[4],lowp[5],lowp[6],lowp[7]],uvc,o_=(0,0,sg)); quad([L1[3],L1[4],L1[5],L1[6]],uvc,o_=(0,0,sg)); sh=lambda q_,k:tuple(np.array(q_)*(1-k)+np.array(((L1[3][0]+L1[6][0])/2,1.2,sg*.69))*k); quad([tuple(np.array(sh(L1[j],.16))+[0,0,sg*.015]) for j in(3,4,5,6)],uvg,'VG_GLASS',(0,0,sg)); quad([(-.12,.99,sg*.79),(-.02,.99,sg*.79),(-.02,1.41,sg*.655),(-.12,1.41,sg*.655)],uvc,o_=(0,0,sg))
        for x in(-1.28,1.28):
            for rad,col,dz in((.33,uvk,.815),(.20,(.375,.625),.825)): quad([(x+rad*math.cos(t),.33+rad*math.sin(t),sg*dz) for t in np.linspace(0,2*np.pi,13)[:-1]],col,o_=(0,0,sg))
        quad([(2.075,.58,sg*.45),(2.075,.58,sg*.76),(1.95,.75,sg*.74),(1.95,.75,sg*.45)],uvl,o_=(1,0,0)); quad([(-2.09,.62,sg*.5),(-2.09,.62,sg*.80),(-2.03,.86,sg*.78),(-2.03,.86,sg*.5)],uvr,o_=(-1,0,0))
    quad([(-2.0,.31,-.78),(-2.0,.31,.78),(2.0,.29,.78),(2.0,.29,-.78)],uvk,o_=(0,-1,0))
    q_=W(np.array([[x,y_,z] for x in(-2.05,2.05) for z in(-.82,.82) for y_ in(.1,1.4)])); bf_=[[0,1,3],[0,3,2],[4,7,5],[4,6,7],[0,5,1],[0,4,5],[2,3,7],[2,7,6],[1,5,7],[1,7,3]]; bc_=q_.mean(0); bf_=[t if np.dot(np.cross(q_[t[1]]-q_[t[0]],q_[t[2]]-q_[t[0]]),q_[t].mean(0)-bc_)>0 else t[::-1] for t in bf_]; K.add('1WALL_VG_CAR','VG_CAR',v11(q_,q_-bc_,np.zeros((8,2))),bf_,(0,0),(0,0,0)); occ.append(p); ncar+=1; return True
def wbox(p,ang,x0,x1,y0,y1,z0,z1,m,uv=None,lod=(0,260),name='VG_BITS'):
    c,s=math.cos(ang),math.sin(ang); X=np.array([[x,y,z] for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)],float); Q=np.c_[p[0]+X[:,0]*c-X[:,2]*s,p[2]+X[:,1] if len(p)>2 else X[:,1],p[1]+X[:,0]*s+X[:,2]*c]; ctr=Q.mean(0)
    for f in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)): q=Q[list(f)]; n_=np.cross(q[1]-q[0],q[2]-q[0]); q,n_=(q,n_) if n_@(q.mean(0)-ctr)>0 else (q[::-1],-n_); a=np.linalg.norm(q[1]-q[0]); b=np.linalg.norm(q[2]-q[1]); K.add(name,m,v11(q,np.repeat(n_[None],4,0),np.tile(uv,(4,1)) if uv else np.array([(0,0),(a,0),(a,b),(0,b)])*.6),[[0,1,2],[0,2,3]],lod,(1,1,0))
def fence(a,b,kind,G=GG,lev=None):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); m=max(2,int(L/2.2)+1); T=np.linspace(0,1,m); p=a+(b-a)*T[:,None]; y=gnd(p,G); ang=math.atan2(b[1]-a[1],b[0]-a[0]); k=np.isfinite(y)&(road(p)>1.3)&(JR.query(p)[0]>1.2)&(exist.query(p)[0]>.5); k&=(abs(y-lev)<.9) if lev is not None else True; n_=0; h=1.05
    for i in range(m-1):
        if not(k[i] and k[i+1]) or abs(y[i+1]-y[i])>1.2: continue
        d=np.linalg.norm(p[i+1]-p[i]); wbox((p[i][0],p[i][1],y[i]),ang,-.05,.05,-.3,h+.05,-.05,.05,'HX_RAIL'); n_+=1; c,s=math.cos(ang),math.sin(ang)
        for lv in((.38,.86) if kind=='rail' else (.25,.85)): 
            q=np.array([[p[i][0],y[i]+lv,p[i][1]],[p[i+1][0],y[i+1]+lv,p[i+1][1]],[p[i+1][0],y[i+1]+lv+.11,p[i+1][1]],[p[i][0],y[i]+lv+.11,p[i][1]]]); N=np.array([-s,0,c]); [K.add('VG_BITS','HX_RAIL',v11((q if sg>0 else q[::-1])+N*sg*.03,np.repeat((N*sg)[None],4,0),np.array([(0,0),(d,0),(d,.1),(0,.1)])),[[0,1,2],[0,2,3]] if np.cross(q[1]-q[0],q[2]-q[0])@N>0 else [[0,2,1],[0,3,2]],(0,260),(1,1,0)) for sg in(1,-1)]
        if kind=='picket':
            for t in np.arange(.12,d-.05,.16): qx=p[i]+(p[i+1]-p[i])*t/d; yy=y[i]+(y[i+1]-y[i])*t/d; N=np.array([-s,0,c]); D=np.array([c,0,s])*.045; b_=np.array([qx[0],yy,qx[1]]); q=np.array([b_-D+[0,.1,0],b_+D+[0,.1,0],b_+D+[0,1.0,0],b_-D+[0,1.0,0]])+N*.045; K.add('VG_BITS','HX_RAIL',v11(q,np.repeat(N[None],4,0),np.array([(0,0),(.08,0),(.08,.9),(0,.9)])),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(0,110),(0,1,0))
    return n_
def mailbox(p,ang):
    y=gnd(p,GG)[0]
    if not np.isfinite(y) or road(p)[0]<.9: return 0
    P_=(p[0],p[1],y); wbox(P_,ang,-.03,.03,-.2,1.05,-.03,.03,'VG_CAR',(.125,.875)); wbox(P_,ang,-.20,.20,1.05,1.40,-.12,.12,'VG_CAR',(.375,.125) if r.random()<.5 else(.125,.875)); return 1
def bins(p,ang):
    y=gnd(p,GG)[0]
    if np.isfinite(y) and road(p)[0]>.9: [wbox((p[0]+math.cos(ang)*.72*i,p[1]+math.sin(ang)*.72*i,y),ang,-.28,.28,0.05,.95,-.33,.33,'VG_CAR',(.375,.375) if i else(.625,.125)) or wbox((p[0]+math.cos(ang)*.72*i,p[1]+math.sin(ang)*.72*i,y),ang,-.31,.31,.95,1.03,-.37,.36,'VG_CAR',(.125,.875)) for i in range(2)]
def wood(p,ang,L=3.2):
    y=gnd(p,GG)[0]
    if np.isfinite(y): wbox((p[0],p[1],y),ang,-L/2,L/2,-.1,1.25,-.45,.45,'HX_WOOD'); wbox((p[0],p[1],y),ang,-L/2-.15,L/2+.15,1.45,1.52,-.65,.65,'HX_CORR'); [wbox((p[0],p[1],y),ang,x-.05,x+.05,-.2,1.46,z-.05,z+.05,'HX_RAIL') for x in(-L/2,L/2) for z in(-.5,.5)]
nm=nf=nh=0
# houses that were already beside the road: centre, height, front, (cars, fence, hedge ...) in house coordinates
RH=[('H04',1776.40,341.97,137.19,fr(3.5,(0,1)),12.2,4.7),('H10',1854.76,397.31,141.4,fr(86,(0,1)),11.5,4.4),('H11',1891.90,408.94,146.50,fr(3,(0,1)),10.2,4.9),('H12',2054.07,417.27,149.85,fr(44,(0,1)),15.2,4.6),('H14',2022.35,440.76,148.47,fr(56.5,(0,-1)),12.3,6.5),('H15',2073.54,480.49,149.83,fr(37.5,(0,-1)),8.3,5.3),('H51',345.26,-187.65,9.8,fr(75.5,(-1,0)),6.7,5.8),('H52',437.43,-237.78,11.4,fr(27,(0,1)),7.5,6.1),('H2',-1738.63,-2036.17,-98.85,fr(88,(0,1)),8.85,8.3)]
for nm_,x,z,y0,f,hx_,hz in RH:
    h=House(nm_,x,z,y0,f); w=lambda a,b:h.w(np.array([a,0.,b]))[[0,2]]; af=math.atan2(h.r[2],h.r[0]); done=0
    for tr_ in range(40):
        if done>=2+(nm_ in('H2','H14')): break
        a=r.uniform(-hx_-3.5,hx_+3.5); b=hz+r.uniform(2.6,9.5) if abs(a)<hx_+1.5 or r.random()<.5 else r.uniform(-hz,hz); sl_=abs(a)>hx_+2.2
        if b<hz+2.4 and not sl_: continue
        q=w(a,b); g=gnd(q,GG)[0]
        if not np.isfinite(g) or abs(g-y0)>1.3 or road(q)[0]<3.0 or exist.query(q)[0]<2.6: continue
        done+=car(q,af+math.pi/2+r.choice([0,math.pi])+r.normal(0,.08) if r.random()<.7 else af+r.normal(0,.1),int(r.integers(8)),r.random()<.45)
    # front garden border: along the road side, 2.2 m from the asphalt
    q0=w(0,hz+1); d,s0=tr.query(q0); sd=1 if ((q0-P[s0][[0,2]])@rt[s0])>0 else -1; E=(lambda s:P[s][[0,2]]+rt[s]*((HI[s] if sd>0 else LO[s])+sd*2.3))
    if d<32 and nm_ not in('H11','H2'):
        gapc=int(r.choice([-1,1]))*4; FB=[]
        for a in range(int(s0-hx_),int(s0+hx_)-2,3):
            if abs(a+1.5-s0-gapc)<4.2: continue
            FB.append((a,E(a),E(a+3)))
        lvl=lambda q_:(lambda g_:np.isfinite(g_) and abs(g_-y0)<1.0 and abs(g_-P[tr.query(q_)[1]][1]+.35)<1.0)(gnd(q_,GG)[0]); good=[f_ for f_ in FB if lvl(f_[1]) and lvl(f_[2])]
        for f_ in good:
            if any(abs(f_[0]-g_[0])==3 for g_ in good): nf+=fence(f_[1],f_[2],'picket' if nm_ in('H10','H52','H15') else 'rail')
        q=E(s0+gapc-5); e_=E(s0+gapc-4)-q
        if not lvl(q): continue
        nm+=mailbox(q-e_*0,math.atan2(e_[1],e_[0])); q=E(s0+gapc+5); bins(q,math.atan2(e_[1],e_[0]))
    q=w(-hx_-1.6 if r.random()<.5 else hx_+1.6,-hz*.3); 
    if road(q)[0]>4 and exist.query(q)[0]>.9: wood(q,af+math.pi/2)
# village houses: hedge or fence round the garden, cars by the door
for d,h,L,W,area,kind in HO:
    if d>430 or area<75 or area>600 or kind in('church','industrial','hayrack','barn','shed','garage'): continue
    w=lambda a,b:h.w(np.array([a,0.,b]))[[0,2]]; af=math.atan2(h.r[2],h.r[0]); m=r.uniform(3.5,6.5); x_,z_=L/2+m,W/2+m; nb=[np.linalg.norm((k[1].o-h.o)[[0,2]]) for k in HO if k[1] is not h]; ok=min(nb)>x_+6 if nb else True; GT_=ALLG
    cs=[(-x_,z_),(x_,z_),(x_,-z_),(-x_,-z_),(-x_,z_)]; kd=r.random(); gp=int(r.integers(2))
    if ok and d<330:
        for i in range(3 if gp else 2):
            a,b=np.array(cs[i]),np.array(cs[i+1]); 
            if i==0: a=a+(b-a)*.38
            if (road(w(*a))[0]<3) or JR.query(w(*((a+b)/2)))[0]<4: continue
            if kd<.45: G_=Ground(h.o[[0,2]],60); G_.t=near(ALLG,h.o[[0,2]],60); h.hedge(tuple(a),tuple(b),r.uniform(.9,1.5),.7,G_); nh+=1
            elif kd<.8: nf+=fence(w(*a),w(*b),'rail',ALLG)
    for q in range(int(r.integers(0,3))):
        a=-L/2+1.5+q*2.7; b=W/2+3.2; pq=w(a,b); g_=gnd(pq)[0]
        if np.isfinite(g_) and abs(g_-h.o[1])<1.2: GG_=GG; GG=ALLG; car(pq,af+math.pi/2+r.normal(0,.06),int(r.integers(8)),r.random()<.4); GG=GG_
print('cars',ncar,'fence bays',nf,'hedges',nh,'mailboxes',nm)
# ---------- single trees: orchards and gardens (three crossed pictures)
BR,SP=np.load('scratchpad/trees.npy'),np.load('scratchpad/spruce.npy'); pic=[(lambda a:a[np.where((a[...,3]>90).any(1))[0][0]:np.where((a[...,3]>90).any(1))[0][-1]+1,np.where((a[...,3]>90).any(0))[0][0]:np.where((a[...,3]>90).any(0))[0][-1]+1])(A[:,i*512:(i+1)*512]) for A,i in((BR,0),(BR,1),(BR,2),(BR,3),(SP,0))]; AT=Image.new('RGBA',(1280,512)); [AT.paste(Image.fromarray(p,'RGBA').resize((250,508),Image.LANCZOS),(i*256+3,3)) for i,p in enumerate(pic)]
FO=cKDTree(np.load('scratchpad/hcards3.npy')[:,:2]); hs=np.array([h.o[[0,2]] for _,h,*_ in HO]); hr=np.array([max(L,W)/2 for _,_,L,W,*_ in HO]); ht=cKDTree(hs); cand=[]
orch=OS.polys(lambda t:t.get('landuse')=='orchard'); gx=np.arange(1900,3300,5.); gz=np.arange(300,1700,5.); OM=OS.mask(orch,gx,gz)|OS.mask(OS.polys(lambda t:t.get('landuse')=='residential'),gx,gz)*0; X,Z=np.meshgrid(gx,gz); q=np.c_[X.ravel(),Z.ravel()][OM.ravel()]; q=q[(np.floor(q/5).astype(int).sum(1)%2==0)&(r.random(len(q))<.62)]; cand.append(q+r.normal(0,.7,q.shape))
for (d,h,L,W,area,kind) in HO:
    if area>70: 
        for _ in range(int(r.integers(1,5))): a=r.uniform(0,6.28); cand.append((h.o[[0,2]]+np.array([math.cos(a),math.sin(a)])*(L/2+r.uniform(4,13)))[None])
pts=np.vstack(cand); dd=np.linalg.norm(pts-CR,axis=1); k=(dd<720)&(road(pts)>7)&(JR.query(pts)[0]>4.5)&(roadn.query(pts)[0]>4)&(exist.query(pts)[0]>6)&(tr.query(pts)[0]>14); d_,j=ht.query(pts,k=2); k&=(d_>hr[j]+2.).all(1); pts=pts[k]; _,u=np.unique(np.floor(pts/3.5).astype(int),axis=0,return_index=True); pts=pts[u]; y=gnd(pts); k=np.isfinite(y); pts,y=pts[k],y[k]
for (x,z),yy in zip(pts,y):
    c=int(r.choice(5,p=[.27,.27,.2,.16,.1])); hh=r.uniform(4.,9.)*(1.35 if c==4 else 1); w_=hh*r.uniform(.6,.8)*(.6 if c==4 else 1); th=r.uniform(0,3.14)
    for e in range(3): a=th+e*np.pi/3; ax=np.array([math.cos(a),0,math.sin(a)])*w_/2; b=np.array([x,yy-.15,z]); q=np.array([b-ax,b+ax,b+ax+[0,hh,0],b-ax+[0,hh,0]]); K.add('VG_TREE','VG_TREE',v11(q,np.array([UP*.8-ax/w_*.8,UP*.8+ax/w_*.8,UP*1.2+ax/w_*.6,UP*1.2-ax/w_*.6]),np.array([((c+.012)/5,.992),((c+.985)/5,.992),((c+.985)/5,.008),((c+.012)/5,.008)])),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(0,1500),(1,1,0))
print('garden and orchard trees',len(pts))
if __name__=='__main__':
    used=sorted({m for (_,m,*_),_ in s_.items()} if 0 else {k_[1] for k_ in K.d}); H={m.name:m for m in KH.mats}; TEX={}; MT=[]
    for m in KF.mats:
        if m.name in used: t=m.samp['txDiffuse']; TEX[t]=KF.tex[t][1]; p=m.props; MT.append((m.name,m.shader,m.blend,p['ksAmbient'],p['ksDiffuse'],p['ksSpecular'],p['ksSpecularEXP'],t))
    fromk=lambda k,nm:[m for m in k.mats if m.name==nm][0]
    for u in used:
        if u in H: m=H[u]; t=m.samp['txDiffuse']; TEX[t]=KH.tex[t][1]; p=m.props; MT.append((u,m.shader,0,p['ksAmbient'],p['ksDiffuse'],p['ksSpecular'],p['ksSpecularEXP'],t)+((1,) if 0 else ()))
    a=fromk(KJ,'JN_ASPH'); g=fromk(KJ,'JN_GRAV'); TEX['vg_asph.dds']=KJ.tex[a.samp['txDiffuse']][1]; TEX['vg_grav.dds']=KJ.tex[g.samp['txDiffuse']][1]; pal=Image.new('RGB',(256,256)); d=ImageDraw.Draw(pal) if 'ImageDraw' in globals() else __import__('PIL.ImageDraw',fromlist=['x']).Draw(pal); C16=CARS+[(168,168,170),(150,152,155),(40,46,50),(60,66,72),(18,18,19),(222,222,214),(140,16,16),(22,26,30)]
    for i,c in enumerate(C16): d.rectangle((i%4*64,i//4*64,i%4*64+63,i//4*64+63),fill=c)
    # bins and mailboxes borrow car colours: dark grey, green, yellow would need own cells -> cell 5 is dark green, 6 light
    TEX['vg_car.dds']=dds(pal,'DXT1'); TEX['vg_tree.dds']=dds(AT.resize((2560,1024)) if 0 else AT.resize((1024,512),Image.LANCZOS),'DXT5',1); q=a.props; MT+=[('VG_ASPH','ksPerPixel',0,q['ksAmbient'],q['ksDiffuse'],q['ksSpecular'],q['ksSpecularEXP'],'vg_asph.dds'),('VG_GRAV','ksPerPixel',0,g.props['ksAmbient'],g.props['ksDiffuse'],0,10,'vg_grav.dds'),('VG_CAR','ksPerPixel',0,.18,.24,.25,60,'vg_car.dds'),('VG_GLASS','ksPerPixel',0,.10,.10,.6,120,'vg_car.dds'),('VG_TREE','ksTree',0,.30,.11,0,10,'vg_tree.dds')]
    MT=[m for m in MT if m[0] in used]; K.write('out/f/village.kn5','idrija_village',TEX,MT)

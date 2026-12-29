# houses, yards, cars, hedges of the extension -> out/x/x_houses.kn5
import sys,json,re,math; sys.path.insert(0,'scripts'); from xgnd import *; from xgnd import _dense; from xm import *; from tm3794 import tm; from PIL import Image; from collections import Counter
UP=np.array([0,1.,0]); LOD=(0,900); K=Kn(140); r=np.random.default_rng(161); gnd0=gnd; BOX=[]
use('houses',*[m.name for m in src('houses').mats]); use('village',*[m.name for m in src('village').mats if m.name in('VG_CAR','VG_GLASS')])
for m in src('village').mats:
    if m.name.startswith('HX_') and m.name not in MT: use('village',m.name)
import io
def tint(nm,like,col):
    im=np.asarray(Image.open(io.BytesIO(TEX[MT[like][7]])).convert('RGB'),float); im=im/im.mean((0,1))*np.array(col,float); own(nm,like,Image.fromarray(im.clip(0,255).astype('u1')))
tint('XB_PINK','HX_WHITE',(178,128,116)); tint('XB_GREEN','HX_WHITE',(128,146,104)); tint('XB_YEL','HX_WHITE',(186,158,92)); tint('XB_STONE','HX_OLD',(128,124,114))
def gnd(p,R=None):
    p=np.atleast_2d(np.asarray(p,float)); y=gnd0(p); b=~np.isfinite(y); y=np.array(y,float); y[b]=dem(p[b])-441.09 if b.any() else 0; return y
def road(p): p=np.atleast_2d(p); A,G,s,l,d,f=fields(p,6); return f
class Q0:
    def query(s,q,k=1): return np.full(len(np.atleast_2d(q)),99.),None
class Q1:
    def query(s,q,k=1): A,G,*_=fields(np.atleast_2d(q),6); return np.minimum(A,G),None
JR=Q1(); exist=Q0(); GG=ALLG=None
class Ground:
    def __init__(s,*a): pass
    def y(s,x,z): return gnd([[x,z]])[0]
H_=open('scripts/houses.py',encoding='utf-8').read(); V_=open('scripts/village.py',encoding='utf-8').read(); exec(H_[H_.index('class House:'):H_.index('AX={}')],globals()); exec(V_[V_.index('CARS=['):V_.index('nm=nf=nh=0')],globals()); exec(V_[V_.index('def minrect'):V_.index('B=[]; roadn')],globals())
N,W=json.load(open('scratchpad/osm/ext.json')); ids=list(N); a=np.array([N[i][:2] for i in ids],float); EN=dict(zip(ids,np.array(tm(a[:,0],a[:,1])).T)); rgb=np.load('scratchpad/xcov.npz')['rgb']
B=[]; KD_=Counter()
for i,(t,q) in W.items():
    if 'building' not in t or len(q)<4 or t['building'] in('ruins','greenhouse'): continue
    try: p=e2=np.array([EN[str(j)] for j in q])
    except KeyError: continue
    p=d2w(p); c=p.mean(0); d,s=tr.query(c)
    if d>430 or min(owned(c[None])[0],np.linalg.norm(c-CR)-48)<=0: continue
    m=minrect(p)
    if m is None or m[1].min()<2.2: continue
    x,y=np.round(e2.mean(0)-[428000,82000]).astype(int); col=rgb[y-1:y+2,x-1:x+2].reshape(-1,3).astype(float).mean(0) if 2<x<10997 and 2<y<10997 else np.zeros(3); l=float((c-XP[s])@rt[s]); B.append((d,t['building'],*m,s,l,col,t)); KD_[t['building']]+=1
B.sort(key=lambda x:x[0]); print('buildings',len(B),dict(KD_))
def nearest(u,l): return min(range(len(B)),key=lambda i:np.hypot(B[i][5]-u,B[i][6]-l))
FIX={}; use('streetview','SV_SHEET'); exec(open('scripts/xspec.py',encoding='utf-8').read(),globals()); SPEC=[]
for u,l,wl in((4810,-30,'HX_WHITE'),(5180,18,'XB_GREEN'),(5385,-14,'BARN'),(5405,14,'HX_WHITE'),(5440,-14,'STONE'),(5122,12,'STONE'),(5485,14,'STONE'),(5135,-25,'HX_CREAM'),(6160,14,'XB_PINK'),(11150,-22,'XB_YEL'),(11190,24,'BARN')):
    i=nearest(u,l); 
    if np.hypot(B[i][5]-u,B[i][6]-l)<32: FIX[i]=wl; print('photo match',u,l,'->',B[i][5],round(B[i][6],1),B[i][1],wl)
WALLS=['HX_WHITE']*6+['HX_CREAM']*3+['HX_YELLOW']*1+['HX_PALE']*3+['HX_OLD']; HO=[]; moved=0
for i,(d,kind,e,a,c,s,l,col,t) in enumerate(B):
    ax=e if a[0]>=a[1] else np.array([-e[1],e[0]]); L,Wd=max(a),min(a); f=np.array([-ax[1],ax[0]]); f=f if f@(XP[s]-c)>0 else -f
    cor=lambda c:np.array([c+ax*x*L/2+f*z*Wd/2 for x in np.linspace(-1,1,5) for z in(-1,0,1)]); q=cor(c); g=fields(q,6)[5].min()
    if g<.9:
        n_=(c-XP[s])/max(d,.1); c=c+n_*(1.-g); moved+=1
        if fields(cor(c),6)[5].min()<.5 and L<14: continue
    y=gnd(np.vstack([cor(c)[[0,2,12,14]],c[None]])); y0=float(np.median(y)+.12); h=House('X',c[0],c[1],y0,f); area=L*Wd; low=y0-y.min()+1.2; x0,x1,z0,z1=-L/2,L/2,-Wd/2,Wd/2; wall=WALLS[r.integers(len(WALLS))]; wall=FIX.get(i,wall); far=d>170; red=col[0]-col[2]; lum=col.mean(); rf='HX_ROOFGR' if red<12 else 'HX_TILE' if red>32 and lum>75 else 'HX_TILEOLD' if red>32 else 'HX_ROOFBR'; HO.append((d,h,L,Wd,area,kind)); lv=t.get('building:levels','')
    if i==13:      # timber pergola of the inn
        h.dim=(x0,x1,z0,z1); [h.box('XB_DKW',(x-.09,-low,z-.09),(x+.09,2.5,z+.09),1.,lod=LOD) for x in np.linspace(x0+.1,x1-.1,4) for z in(z0+.1,z1-.1)]; [h.box('XB_DKW',(x0-.3,2.5,z-.07),(x1+.3,2.68,z+.07),1.,lod=LOD) for z in(z0+.1,z1-.1)]; [h.box('XB_DKW',(x-.04,2.68,z0-.4),(x+.04,2.82,z1+.4),1.) for x in np.arange(x0,x1+.1,.6)]; [h.cards((a,-.05,z1-.1),(a+2.2,-.05,z1-.1),1.,0) for a in np.arange(x0+.2,x1-2.3,2.7)]; [h.cards((x0,2.6,z),(x1,2.6,z),.5,1) for z in(z0+.4,z1-.3)]; continue
    if i==32 or kind=='hayrack': toplar(h,L,Wd,low,i==32); continue
    if i==45:      # petrol station roof with its coloured band, pumps
        h.box('HX_TRIMW',(x0,4.5,z0),(x1,5.3,z1),3.,name='HX_ROOF',lod=LOD); [h.box(m_,(x0-.03,a_,z0-.03),(x1+.03,b_,z1+.03),1.,'HX_ROOF',LOD,skip='td') for m_,a_,b_ in(('XB_RED',4.86,5.32),('XB_ORAN',4.72,4.86),('XB_BLUE',4.58,4.72))]; [h.box('HX_METAL',(x-.16,-low,-.16),(x+.16,4.5,.16),1.,name='1WALL_HX_YARD',lod=LOD) for x in(x0*.55,x1*.55)]
        for x in(x0*.55+1.5,x1*.55-1.5): h.box('HX_CONC',(x-.9,-low,-.5),(x+.9,.16,.5),2.,'HX_BODY',LOD); h.box('HX_TRIMW',(x-.45,.1,-.26),(x+.45,1.75,.26),1.,'1WALL_HX_YARD',LOD); h.box('XB_RED',(x-.47,1.4,-.28),(x+.47,1.78,.28),1.); h.box('HX_GREY',(x-.3,.95,-.29),(x+.3,1.3,.29),1.)
        continue
    if i in HS: SPEC.append((i,h,L,Wd)); dwell(h,L,Wd,low,HS[i]); continue
    if kind=='roof' or t.get('amenity')=='fuel' and area>150 and kind!='yes':
        h.box('HX_TRIMW',(x0,4.6,z0),(x1,5.3,z1),3.,name='HX_ROOF',lod=LOD); [h.box('HX_METAL',(x-.15,-low,z-.15),(x+.15,4.6,z+.15),1.,name='HX_BODY',lod=LOD) for x in((x0+1.2,x1-1.2) if L>6 else (x0+.3,x1-.3)) for z in((z0+1,z1-1) if Wd>8 else (0,))]; continue
    if kind in('church','chapel','cathedral') and area>90:
        h.body('HX_WHITE',x0,x1,z0,z1,8.5,14.,'HX_TILE',over=.5,y0=-low); tx=x0-2.2; h.dim=(tx-2.6,tx+2.6,-2.6,2.6); h.box('HX_WHITE',(tx-2.6,-low,-2.6),(tx+2.6,19,2.6),3.,name='HX_BODY',lod=(0,1800))
        if i==85: onion(h,x0,z0,z1,L,Wd)
        for q in(() if i==85 else (((-1,1),(1,1)),((1,1),(1,-1)),((1,-1),(-1,-1)),((-1,-1),(-1,1)))): h.poly('HX_ROOFGR',[(tx+q[0][0]*2.9,19,q[0][1]*2.9),(tx+q[1][0]*2.9,19,q[1][1]*2.9),(tx,28.5,0)],out=(q[0][0]+q[1][0],.6,q[0][1]+q[1][1]),name='HX_ROOF',lod=(0,1800))
        for sd in'flr': h.op(12,0 if sd!='f' else tx,14.8,1.2,2.2,sd,frame=None,sill=False)
        h.dim=(x0,x1,z0,z1); [h.op(12,x,3.,1.1,3.2,frame=None,sill=False) for x in np.linspace(x0+3,x1-3,3)]; continue
    if area>900 or kind in('industrial','commercial','retail','warehouse') and area>250:
        h.body('HX_PALE',x0,x1,z0,z1,6.5,7.6,'HX_CORR',over=.3,y0=-low); [h.op(7,x,.2,3.8,3.8,frame=None,sill=False) for x in np.arange(x0+5,x1-4,9.)]; [h.op(12,x,4.9,3.,1.,frame=None,sill=False) for x in np.arange(x0+4,x1-3,5.)]; continue
    if wall in('BARN','STONE') or kind in('garage','garages','shed','hayrack','barn','farm_auxiliary','hut','cabin','transformer_tower','service','carport') or area<62:
        big=wall in('BARN','STONE') or kind in('hayrack','barn','farm_auxiliary') or area>90; ev=4.4 if big else 2.4; wl='XB_STONE' if wall=='STONE' else 'HX_WOOD' if big or r.random()<.5 else wall; h.body(wl,x0,x1,z0,z1,ev,ev+min(Wd*.38,4.2),rf,over=.45,y0=-low,gable='HX_WOOD' if wall=='STONE' else None); h.op(8 if big else 7,0,.1,min(2.8,L*.5),min(2.5,ev-.3),frame=None,sill=False); 
        if big and L>9: [h.op(11,x,2.6,.8,.8,frame='HX_RAIL',sill=False) for x in(x0+2,x1-2)]
        continue
    st_=int(float(lv)) if lv.replace('.','').isdigit() and 0<float(lv)<4 else 2 if area>95 or r.random()<.6 else 1; ev=2.95*st_+.4+(0 if st_>=2 else .2); rg=ev+Wd/2*r.uniform(.66,.88); h.body(wall,x0,x1,z0,z1,ev,rg,rf,over=.8,gable='HX_WOOD' if r.random()<.25 else None,plinth=None if far else('HX_GREY',.45),y0=-low); fr_=None if far else('HX_TRIMW' if r.random()<.5 else 'HX_RAIL'); nx=max(2,int(L/3.1)); xs=(np.arange(nx)+.5)/nx*L+x0; dr=int(r.integers(nx))
    for fl_ in range(st_):
        for j,x in enumerate(xs):
            if fl_==0 and j==dr: h.op(4 if r.random()<.5 else 10,x,.1,1.05,2.1,sill=False,frame=fr_); continue
            lit=r.random()<.12; h.op(14 if lit else int(r.choice([1,1,0,3])),x,.95+2.95*fl_,1.15,1.3,lit=lit,frame=fr_,sill=not far,flowers=(not far and fl_==1 and r.random()<.25))
        for sd in'lr':
            for z_ in(-Wd*.23,Wd*.23): h.op(1,z_,.95+2.95*fl_,1.05,1.25,sd,frame=None if far else fr_,sill=False)
        if not far: [h.op(1,x,.95+2.95*fl_,1.05,1.25,'b',frame=fr_,sill=False) for x in xs[::2]]      # back wall
    if Wd>7: [h.op(1,0,ev+.5,.95,1.05,sd,frame=None,sill=False) for sd in'lr']
    if st_>=2 and r.random()<.5 and not far: xa=max(xs[0]-1.,x0+.2); xb=min(xa+L*r.uniform(.4,.75),x1-.2); fields(cor(c),6)[5].min()>3.2 and h.balcony(xa,xb,3.05)
    if L>8: cx_=r.uniform(-.25,.25)*L; h.chimney(cx_,-Wd*.12,rg-1.2,rg+1.0,.6); d<200 and SMK.append(h.w(np.array([cx_,rg+1.15,-Wd*.12])))
print('built',len(HO),'moved off a road',moved)
nh=nf=nw=0; ce=np.array([h.o[[0,2]] for _,h,*_ in HO]+[[1e7,1e7]]); ra=np.array([np.hypot(L,w)/2 for _,_,L,w,*_ in HO]+[0.]); ct=cKDTree(ce)
class Q2:
    def query(s,q,k=1): q=np.atleast_2d(q); d,j=ct.query(q,k=np.arange(1,min(3,ct.n)+1)); return (d-ra[j]*.86).min(1),None
class Q3:      # exact distance to the house rectangles
    def query(s,q,k=1):
        q=np.atleast_2d(q); _,J=ct.query(q,k=np.arange(1,min(6,ct.n)+1)); o=np.full(len(q),99.)
        for k_ in range(J.shape[1]):
            j=J[:,k_]; v=q-ce[j]; a=np.abs((v*HR[j]).sum(1))-HL[j]; b=np.abs((v*HF[j]).sum(1))-HW[j]; o=np.minimum(o,np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0))
        return o,None
HR=np.array([h.r[[0,2]] for _,h,*_ in HO]); HF=np.array([h.f[[0,2]] for _,h,*_ in HO]); HL=np.array([x[2]/2 for x in HO]); HW=np.array([x[3]/2 for x in HO]); exist=exist2=Q3()
def clearseg(a,b,m=1.): t=np.linspace(0,1,9)[:,None]; q=a+(b-a)*t; return road(q).min()>m and exist.query(q)[0].min()>.6 and land('yard',q).max()<.3
_sl=cKDTree(np.vstack([a+(b-a)*t for o in SR for a,b in zip(np.asarray(o['p'],float)[:-1],np.asarray(o['p'],float)[1:]) for t in np.linspace(0,1,8)]+[np.array([1e7,1e7])]))      # side road centre lines
do_yards(); np.save('scratchpad/xsmoke.npy',np.array(SMK)); sp_={id(x[1]) for x in SPEC}
for d,h,L,Wd,area,kind in HO:
    if d>260 or area<75 or area>600 or kind in('church','industrial','hayrack','barn','shed','garage','roof','farm_auxiliary'): continue
    w=lambda a,b:h.w(np.array([a,0.,b]))[[0,2]]; af=math.atan2(h.r[2],h.r[0]); m=r.uniform(3.5,6.5); x_,z_=L/2+m,Wd/2+m; cs=[(-x_,z_),(x_,z_),(x_,-z_),(-x_,-z_)]; kd=r.random(); gp=int(r.integers(2))
    for i in range(3 if gp else 2):
        a,b=np.array(cs[i]),np.array(cs[i+1]); a=a+(b-a)*.38 if i==0 else a
        if not clearseg(w(*a),w(*b)) or id(h) in sp_ and i==0: continue
        if kd<.45: h.hedge(tuple(a),tuple(b),r.uniform(.9,1.5),.7,Ground()); nh+=1
        elif kd<.8: nf+=fence(w(*a),w(*b),'picket' if kd>.68 and d<70 else 'rail')
    for q in range(int(r.integers(0,3))):
        pq=w(-L/2+1.5+q*2.7,Wd/2+3.2)
        if abs(gnd(pq)[0]-h.o[1])<1.2 and road(pq)[0]>2.6 and _sl.query(pq)[0]>3.4 and exist.query(pq)[0]>1.2: car(pq,af+math.pi/2+r.normal(0,.06),int(r.integers(8)),r.random()<.4)
    if d<120 and r.random()<.35:
        pq=w(-L/2-1.6,-Wd*.2)
        if road(pq)[0]>4 and exist.query(pq)[0]>.8: wood(pq,af+math.pi/2); nw+=1
    if d<60 and r.random()<.6:
        s,l,_=proj(h.o[None,[0,2]]); sd=np.sign(l[0]); u=float(s[0])+r.uniform(3,7); q=at([u],np.array([(it(hi,u) if sd>0 else it(lo,u))+sd*2.4]))[0]
        if fields(q[None],6)[1][0]>1 and fields(q[None],6)[0][0]>.8 and land('yard',q[None])[0]<.4: e_=at([u+1.],np.array([0.]))[0]-at([u],np.array([0.]))[0]; mailbox(q,math.atan2(e_[1],e_[0])) if r.random()<.5 else bins(q,math.atan2(e_[1],e_[0]))
# parked cars on the real car parks (rows on the paved yards)
Y=[]
for u0,u1,sd,l0,l1,k in((395,455,-1,9,30,4),(5085,5165,-1,7,34,13),(5640,5695,-1,6,26,8),(5150,5180,-1,8,20,4),(11180,11225,1,9,26,3)):
    c_=0
    for q in range(300):
        if c_>=k: break
        u=r.uniform(u0,u1); p=at([u],np.array([sd*r.uniform(l0,l1)]))[0]; A,G,*_=fields(p[None],6)
        if land('yard',p[None])[0]<.6 or min(A[0],G[0])<2.4 or _sl.query(p)[0]<3.6 or exist.query(p)[0]<1.6: continue
        f=XP[min(int(u)+1,n-1)]-XP[int(u)]; c_+=car(p,math.atan2(f[1],f[0])+math.pi/2+r.choice([0,math.pi])+r.normal(0,.05),int(r.integers(8)),r.random()<.4)
    Y.append(c_)
print('cars',ncar,'on car parks',Y,'fences',nf,'hedges',nh,'woodpiles',nw); np.save('scratchpad/xhouses.npy',np.c_[ce,ra]); write(K,'out/x/x_houses.kn5','idrija_x_houses')

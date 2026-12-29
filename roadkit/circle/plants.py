# plants.py trees|under|grass|hills : plants of a section with the v33 generators -> out/sec/NAME/NAME_<what>.kn5
import sys; sys.path.insert(0,'circle')
from shim import *; from concurrent.futures import ProcessPoolExecutor; from scipy.ndimage import gaussian_filter as g2,distance_transform_edt as edt; import re,math,json
use=xuse; WHAT=sys.argv[1] if len(sys.argv)>1 else ''; up=np.array([0,1.,0]); _src=open('scripts/xplant.py',encoding='utf-8').read(); _cut=lambda a,b:_src[_src.index(a):_src.index(b)]
_BD=(edt(CO['build']<.5)).astype('f4') if CO is not None else None
def bdist(q): e=w2d(q)-CO['org']; return mc(_BD,[e[:,1]-.5,e[:,0]-.5],order=1,mode='nearest')
exec(_cut('def thin(','def con(q)').replace('XP','XS').replace('tr.query','trs.query'),globals()); exec(_cut('def cardq(','# ----------------------------------------------------------------'+'-- trees'),globals())
OPEN_,BU,EX=[],[],[]; exec(open('circle/spec_%s.py'%NAME,encoding='utf-8').read(),globals()) if os.path.exists('circle/spec_%s.py'%NAME) else None      # OPEN_ (from,to,side,metres free of trees), BU bush rows, EX single trees (s,l,height,conifer)
def room(q,rad,gap,full=True):
    A,G,s,l,d,f=fields(q,16)[:6]; ra=np.minimum(A,G); rad=np.broadcast_to(np.asarray(rad,float),len(q)); k=(ra>rad+gap)&(land('yard',q)<.45)&(bdist(q)>rad+1.2)&(s>=S0)&(s<S1)&(taken(q)>rad*.6+.15); return k,s,l,d,np.where(d<30,np.where(l<0,it(lo,s)-l,l-it(hi,s)),d)
def opened(s,l,e,m=0.): return np.any([(s>a)&(s<b)&(l*c>0)&(e<w-m) for a,b,c,w in OPEN_],0) if OPEN_ else np.zeros(len(s),bool)
def con(q): return np.clip(landfar('fcon',q),0,1)
def clear(p,rad): s,l,d=proj(p[:,[0,2]],1); y=p[:,1]-roady(s,np.clip(l,it(lo,s),it(hi,s))); return ~((d<14)&(l>it(lo,s)-.35-rad*.6)&(l<it(hi,s)+.35+rad*.6)&(y-rad*.6<4.7)&(y>-1.5))
def pic(t): import io; return np.asarray(Image.open(io.BytesIO(TEX[t])).convert('RGBA'))
def treelist():
    r=np.random.default_rng(41); out=[]
    for a,b,sp in((0,24,3.9),(24,42,5.6),(42,170,7.4),(170,330,10.5)):
        q=scatter(sp,a,b,int(b)); t=land('tree',q); q=q[t>.45]; rad=np.full(len(q),.9 if b<43 else 1.2); ok,s,l,d,e=room(q,rad,.9); ok&=(e>3.4+.8*r.random(len(q)))&~opened(s,l,e); q,d,e=q[ok],d[ok],e[ok]; j=thin(q,np.full(len(q),sp*.72)); q,d,e=q[j],d[j],e[j]
        cn=con(q)+.18*nz2(q,22.,8); isc=r.random(len(q))<np.clip((cn-.5)*1.7+.5,.03,.97); inn=np.clip((e-4)/16,0,1); st=land('stand',q)>.5; H=np.where(isc,r.uniform(14,22,len(q)),r.uniform(10.5,17,len(q)))*(1+.32*inn)*(1+.12*nz2(q,40.,9)); H=np.where(st,H,np.minimum(H*.72,13*r.uniform(.7,1.1,len(q)))); isc&=st|(r.random(len(q))<.15); small=(e<10)&(r.random(len(q))<.45); H=np.where(small,H*r.uniform(.42,.7,len(q)),H); W=np.where(isc,H*r.uniform(.30,.42,len(q)),H*r.uniform(.52,.75,len(q))); y=gnd(q); f=np.isfinite(y); out.append(np.c_[q[:,0],y,q[:,1],H,W,isc,0*H,d][f]); print('trees %d-%d m'%(a,b),f.sum(),'conifers %.2f'%isc.mean(),flush=True)
    out=np.vstack(out)
    if EX:
        E=np.array(EX,float); q=at(E[:,0],E[:,1]); y=gnd(q); A,G,s,l,d,f=fields(q,8)[:6]; ok=np.isfinite(y)&(np.minimum(A,G)>.7); out=out[cKDTree(q[ok]).query(out[:,[0,2]])[0]>3.2]; E,q,y,d=E[ok],q[ok],y[ok],d[ok]; ns=E[:,3]>0; print('noted trees',ok.sum(),'of',len(EX)); out=np.vstack([out,np.c_[q[:,0],y,q[:,1],E[:,2],np.where(ns,E[:,2]*.42,E[:,2]*np.where(E[:,2]>17,.42,.72)),ns,0*y,d]])
    if os.path.exists('data/treesoff.json'):      # trees that stood on asphalt, a pavement or in water: moved beside it, or left out (circle/treecheck.py write)
        import json; B=json.load(open('data/treesoff.json')); dd,j=cKDTree(np.array([b[:2] for b in B])).query(out[:,[0,2]]); keep=np.ones(len(out),bool)
        for i in np.flatnonzero(dd<.4):
            v=B[j[i]][2]
            if v is None: keep[i]=False
            else: out[i,:3]=v
        out=out[keep]; print('trees moved or left out',(dd<.4).sum())
    return out
def trees():
    import g25,species25 as SP; from cards25x import boxes,xcards; use('trees','T3_LEAF','T3_BARK','T3_CARDB','T3_CARDS'); L=treelist(); r=np.random.default_rng(43); K=SP.assign(L[:,[0,2]],L[:,3],L[:,5]>0,seed=15); con_=K>=5; was=L[:,5]>0; G=Kn(90)
    L[:,4]=np.where(con_,np.where(was,L[:,4],L[:,3]*.36),np.where(was,L[:,3]*.58,L[:,4])); L[:,5]=con_; L[:,6]=K; np.save(OUT+'trees.npy',L); near=L[L[:,7]<42]; d=near[:,7]
    nq=np.where(near[:,5]>0,np.where(d<13,190,np.where(d<24,110,55)),np.where(d<13,400,np.where(d<24,205,90))); key=np.floor(near[:,0]/45).astype(int)*100000+np.floor(near[:,2]/45).astype(int); J=[(int(k),np.c_[near[:,:5],near[:,6],nq][key==k],i+100) for i,k in enumerate(np.unique(key))]; J.sort(key=lambda a:-len(a[1]))
    with ProcessPoolExecutor(12) as ex:
        for c_,lv,li,bv,bi in ex.map(g25.grow,J,chunksize=2):
            c,ra=g25.quad(lv); lv,li=g25.keep(lv,clear(c,ra*.85))
            for nm,mt,v,i in(('ST_L','T3_LEAF',lv,li),('ST_B','T3_BARK',bv,bi)): e=G.d[nm,mt,(0,150),(1,1,0),c_]; e[0].append(v.astype('f4')); e[1].append(i+e[2]); e[2]+=len(v)
    s=proj(L[:,[0,2]])[0]; T_=np.arctan2(rt[s.astype(int),1],rt[s.astype(int),0])+np.pi/2
    for tag,lod,m in(('N',(146,700),L[:,7]<42),('F',(0,900),L[:,7]>=42)):
        for sp,mt,nc in((0,'T3_CARDB',8),(1,'T3_CARDS',4)): j=m&(L[:,5]==sp); q=L[j]; cell=(SP.cells if sp else SP.cellb)(K[j],r); G.cell=45 if tag=='N' else 110; Vv,I=xcards(q[:,:3]-[0,.15,0],q[:,3],cell,boxes(pic(MT[mt][7]),nc),T_[j],r); G.add('ST_C%s%d'%(tag,sp),mt,Vv,I,lod,(0,1,0))
    write(G,OUT+NAME+'_trees.kn5',NAME+'_trees')
def under():
    use('under','UG_SHRUB'); use('forest','FF_BUSH'); use('trees','T3_LEAF'); K=Kn(80); r=np.random.default_rng(51)
    for nm,a,b,sp,smin,smax,lod,vs,planes,mt,ke in(('SU_SHRUB',2.5,13,1.15,1.1,2.3,380,[.32,.30,.16,.22],3,'UG_SHRUB',.62),('SU_THICKET',10,34,1.9,1.7,3.3,520,[.40,.20,.30,.10],2,'UG_SHRUB',.62),('SU_BUSH',30,75,3.0,1.8,3.6,420,[.36,.24,.24,.16],2,'FF_BUSH',.7),('SU_FAR',75,150,5.2,2.4,4.4,450,[.36,.24,.24,.16],2,'FF_BUSH',.8)):
        q=scatter(sp,a,b,int(b)+7); q=q[land('tree',q)>.42]; sz=r.uniform(smin,smax,len(q))*(1+.2*nz2(q,7.,3)); ok,s,l,d,e=room(q,sz*.5,.42)
        if a<20: ok&=(e>1.25+sz*.47)&(nz2(q,11.,5)>-.62)
        ok&=~opened(s,l,e,1.5); q,sz=q[ok],sz[ok]; j=thin(q,sz*ke); q,sz=q[j],sz[j]; y,ix=gnd(q,True); f=np.isfinite(y)&(ix>=0); q,sz,y,ix=q[f],sz[f],y[f],ix[f]; N=gnorm(ix); sl_=np.hypot(N[:,0],N[:,2])/np.maximum(N[:,1],.3)
        add_cards(K,nm,mt,np.c_[q[:,0],y-sz*(.07+.2*np.clip(sl_-.3,0,1)),q[:,1]],sz,sz*r.uniform(.85,1.15,len(q)),r.choice(4,len(q),p=vs),4,planes,(0,lod),r,nrm=N*.5+up*.45,cast=int(a<20)); print(nm,len(q),flush=True)
    if BU:
        q=[];sz=[]
        for a_,b_,c_,e0,e1,hh in BU: m=int((b_-a_)*(e1-e0)/2.6)+1; u_=r.uniform(a_,b_,m); e_=r.uniform(e0,e1,m); q.append(at(u_,it(hi if c_>0 else lo,u_)+c_*e_)); sz.append(hh*r.uniform(.6,1.15,m))
        q,sz=np.vstack(q),np.concatenate(sz); ok=room(q,sz*.45,.4)[0]; q,sz=q[ok],sz[ok]; j=thin(q,sz*.6); q,sz=q[j],sz[j]; y=gnd(q); f=np.isfinite(y); q,sz,y=q[f],sz[f],y[f]; add_cards(K,'SU_ROW','UG_SHRUB',np.c_[q[:,0],y-sz*.08,q[:,1]],sz*1.1,sz,r.choice(4,len(q),p=[.36,.32,.14,.18]),4,3,(0,420),r,cast=1); print('bushes in noted rows',len(q))
    write(K,OUT+NAME+'_under.kn5',NAME+'_under')
def grass():
    use('details','DET_TUFT'); use('edges','RE_PLANT'); use('fields','FD_WEED'); K=Kn(70); r=np.random.default_rng(61); m=int((S1-S0)*80); u=r.uniform(S0,S1-1,m); sg=r.choice([-1,1],m); e=.22+r.gamma(1.5,.8,m); q=at(u,np.where(sg>0,it(hi,u)+e,it(lo,u)-e)); ln=nz2(q,18.,21); w=.32+r.random(m)**2*.42; k=(e<5)&(r.random(m)<np.clip(.42+.5*ln,.10,1)*np.where(e<1.,1,.8)); q,w=q[k],w[k]; ok,s,l,d,e=room(q,w*.35,.06); ok&=e>.14+w*.42; q,w,e=q[ok],w[ok],e[ok]; wd=land('tree',q)>.45; op_=~wd&(land('mown',q)>.15); k=~op_|(r.random(len(q))<.28); q,w,wd,op_=q[k],w[k],wd[k],op_[k]; y=gnd(q); f=np.isfinite(y); q,w,wd,op_,y=q[f],w[f],wd[f],op_[f],y[f]; w=w*np.where(op_,.5,np.where(wd,1.,.8)); P_=np.c_[q[:,0],y-.03,q[:,1]]; m=r.random(len(q))
    for a,nm,mt,p in(((~wd)&(m<.62),'SG_TUFT','DET_TUFT',[.36,.18,.24,.22]),((~wd)&(m>=.62),'SG_WEED','FD_WEED',[.36,.22,.22,.20]),(wd,'SG_FERN','RE_PLANT',[.25,.35,.2,.2])): add_cards(K,nm,mt,P_[a],w[a]*1.3,w[a]*r.uniform(1.1,1.8,a.sum()),r.choice(4,a.sum(),p=p),4,2,(0,120),r)
    print('tufts',(~wd).sum(),'forest',wd.sum()); q=scatter(2.3,7,46,71); ok,s,l,d,e=room(q,np.full(len(q),.3),.4); ok&=(land('mown',q)<.15)&(land('tree',q)<.4)&(nz2(q,16.,23)>.12); q=q[ok]; y,ix=gnd(q,True); f=np.isfinite(y)&(ix>=0); q,y,ix=q[f],y[f],ix[f]; w=r.uniform(.5,1.05,len(q)); add_cards(K,'SG_FIELD','FD_WEED',np.c_[q[:,0],y-.04,q[:,1]],w*1.3,w,r.choice(4,len(q),p=[.4,.15,.25,.2]),4,2,(0,150),r,nrm=gnorm(ix)*.8+up*.2); print('field weeds',len(q)); write(K,OUT+NAME+'_grass.kn5',NAME+'_grass')
def hills():
    use('hills','HILL_TREES'); K=Kn(700); r=np.random.default_rng(81); k_=TD>150; tf=T[k_]; kt=cKDTree(P[tf].mean(1)[:,[0,2]])
    def hy(q):
        y=np.full(len(q),np.nan); j=kt.query(q,k=16,workers=16)[1]; V_=P[tf[j]]; A,B,C=V_[:,:,0],V_[:,:,1],V_[:,:,2]; x=q[:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-3)&(v>-1e-3)&(u+v<1.001); w=ok.argmax(1); i=np.arange(len(q)); Y=u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1]; h=ok.any(1); y[h]=Y[i,w][h]; return y
    for a,b,sp,w in((325,430,13,20),(430,700,19,29),(700,1100,28,39),(1100,2250,46,58)):
        q=scatter(sp,a,b,int(a)); s=tr.query(q,workers=16)[1]; q=q[(s>=S0)&(s<S1)&(landfar('far',q)>.5)]
        if a<400: q=q[bdist(q)>w*.45]
        y=hy(q); f=np.isfinite(y); q,y=q[f],y[f]; cn=con(q)+.2*nz2(q,90.,33); cell=np.clip(((1-cn)*4+r.normal(0,.5,len(q))).astype(int),0,3); g=q-XP[tr.query(q)[1]]; th=np.arctan2(g[:,1],g[:,0])+np.pi/2+r.normal(0,.28,len(q)); W=w*r.uniform(.85,1.2,len(q)); h=np.clip(W*.74*np.where(a<430,1.,.62+.38*300/max(a,300))*r.uniform(.85,1.12,len(q)),12,30); K.cell=300 if a<430 else 700
        for t in((0,1.35) if a<700 else (0,)): add_cards(K,'SH_TREES','HILL_TREES',np.c_[q[:,0],y-2.2,q[:,1]],W,h,cell,4,1,(0,0),r,nrm=np.tile([0,.8,0],(len(q),1)),face=th+t)
        print(a,b,len(q),flush=True)
    write(K,OUT+NAME+'_hills.kn5',NAME+'_hills')
if __name__=='__main__': globals()[WHAT]()

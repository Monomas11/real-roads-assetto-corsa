# plants of the extension: xplant.py trees|under|grass|hills
import sys,re,math; sys.path.insert(0,'scripts'); from xgnd import *; from xgnd import _m; from xm import *; from concurrent.futures import ProcessPoolExecutor; from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as g2; import os
WHAT=sys.argv[1] if len(sys.argv)>1 else ''; up=np.array([0,1.,0]); UN=[(80,484),(5085,5860),(6280,6420),(11130,11478)]
BD=None; SPR=[(740,900,-1),(1040,1100,-1),(2150,2520,1),(3150,3700,-1),(8760,8850,-1),(10220,10310,-1),(10800,10890,-1),(10500,10920,1)]; OPEN_=[(955,1060,-1,9.),(2240,2420,1,5.),(10480,10900,1,3.),(700,795,-1,20.),(700,800,1,20.),(815,955,1,45.),(958,1290,1,14.),(1060,1290,-1,12.),(2480,2640,-1,9.),(2480,2640,1,9.),(2640,2800,-1,14.),(2640,2800,1,18.),(2800,3000,1,28.),(2800,2920,-1,25.),(3285,3460,1,11.),(3460,3600,1,9.),(3955,4060,1,14.),(4090,4700,-1,16.),(4090,4700,1,18.),(6470,6780,1,7.),(6470,6745,-1,11.),(7290,7470,1,5.),(7800,7925,-1,22.),(7960,8095,-1,11.),(7960,8095,1,11.),(8280,8335,-1,12.),(9040,9420,1,18.),(9180,9620,-1,18.),(9420,9610,1,18.),(9620,9920,-1,20.),(10010,10240,1,11.),(10240,10400,1,14.),(10940,11060,-1,9.),(10940,11120,1,12.)]
SCR=[(6780,6885,-1,6.),(6780,6885,1,6.),(6885,7030,-1,4.),(6885,7030,1,4.),(7030,7205,-1,5.),(7030,7205,1,5.),(7800,7925,1,5.),(8280,8405,1,6.),(8555,8700,-1,4.),(8555,8700,1,4.5),(8700,8985,-1,3.8),(8700,8985,1,3.8),(9030,9170,-1,6.),(9620,9730,1,4.),(2920,3000,-1,6.),(7510,7630,-1,6.),(7510,7630,1,6.),(3620,3730,1,8.)]      # young growth, not tall forest
EX=[(256,-12,13,0),(268,-10.5,14,0),(280,-12.5,13,0),(292,-11.5,12,0),(1000,-8.6,13,1),(1066,13,5,0),(1069,15,4.5,0),(870,24,4.5,0),(1235,20,6,0),(2521,-9,17,1),(4360,58,8,0),(5252,-9.,6,0),(5257.5,-9.6,6.5,0),(5263,-9.2,5.5,0),(5296,-15,3.6,0),(5301,-15,3.4,0),(5306,-15,3.8,0),(5298.5,-20,3.6,0),(5304,-20,3.5,0),(5576,-9.5,4,0),(5583,-10.5,4.2,0),(5591,-9.6,3.8,0),(5970,-9.5,15,1),(6184,13,8.5,0),(6263,13,11,1),(5072,22,13,1),(5047,-10.5,8,0),(5041,-11.5,7,0),(8642,8.5,19,0),(8472,9.5,13,0),(9951,-8.,20,0),(9956,-9.5,12,0),(10100,-9.5,16,0),(10107,-10.5,14,0),(11000,9.5,11,1),(11186,-12,2.6,1),(11196,-11.5,3,1),(11206,-12,2.3,1),(3115,15,9,1),(3130,18,11,1),(3152,14,8,1),(3440,15,10,1),(3505,16,12,1),(3522,13,9,1),(4075,-22,9,0),(9330,24,3.5,0),(5374,12,7,0)]+[(2484+17*k,13+3.5*((k*7)%3),12+(k*5)%4,1) for k in range(7)]+[(2802+9*k,34+(k%2)*5,13+(k*3)%5,1) for k in range(7)]+[(9226+5*k,-41-(k%3)*4,9+(k%4),0) for k in range(6)]+[(9204+11*k,41+(k%2)*6,14+(k%3),1) for k in range(6)]+[(10070+16*k,18+(k%3)*5,13+(k%4),1) for k in range(6)]+[(10246+13*k,-21-(k%2)*4,14+(k%3),1) for k in range(5)]
BU=[(1395,1510,-1,2.5,7,2.2),(1885,1960,1,1.5,6,2.4),(2290,2420,1,1.5,6,2.4),(2480,2600,1,5,9,1.8),(2935,3010,-1,2.5,8,2.6),(3630,3720,1,1.6,6,2.4),(3835,3905,1,1.5,6,2.2),(6885,7000,-1,1.6,7,2.2),(6885,7000,1,1.6,7,1.6),(7010,7205,-1,1.5,6,1.7),(7010,7205,1,1.5,6,1.7),(7225,7290,-1,1.6,6,2.4),(7515,7620,-1,1.6,6,2.2),(7515,7620,1,1.6,6,2.2),(7665,7745,-1,1.6,6,2.4),(8590,8700,1,1.6,6,2.),(8700,8990,-1,1.5,7,2.7),(8700,8990,1,1.5,7,2.5),(9030,9150,-1,1.8,8,2.8),(9620,9730,1,2.5,9,2.8),(9935,9968,-1,2,5,2.6),(10245,10330,1,4,10,2.4),(10682,10722,-1,3,8,3.),(10700,10900,1,1.6,5,2.),(10975,11025,1,3,7,2.2),(5244,5262,1,6,11,1.3),(5024,5054,-1,5,9,1.8),(6234,6260,1,6.5,9,1.6),(440,470,1,14,20,2.4)]      # bush rows of the photos: from, to, side, distance, height
def bdist(q):
    global BD
    if BD is None:
        B=np.load('scratchpad/xcov.npz')['build']; BD=np.minimum(edt(~B[::1,::1]),30).astype('f4') if not os.path.exists('scratchpad/bd.npy') else np.load('scratchpad/bd.npy')
        if not os.path.exists('scratchpad/bd.npy'): np.save('scratchpad/bd.npy',BD)
    e=w2d(q)-[428000,82000]; return mc(BD,[e[:,1],e[:,0]],order=1,mode='nearest')
import pickle
_oc=np.load('scratchpad/xocc.npy') if os.path.exists('scratchpad/xocc.npy') else np.zeros((1,3)); _ot=cKDTree(_oc[:,:2])
_rp=[]
for a_,b_,c_ in pickle.load(open('scratchpad/xrails.pkl','rb'))+[(-1,5925,6158),(-1,6166,6276),(-1,1674,1746)]: s_=np.arange(b_,c_,.5); _rp.append(at(s_,it(hi if a_>0 else lo,s_)+a_*.65))
RT_=cKDTree(np.vstack(_rp))
def room(q,rad,gap,full=True):       # stays off roads, yards, houses, rails, posts
    A,G,s,l,d,f=fields(q,8); k=(np.minimum(A,G)>rad+gap)&(land('yard',q)<.45)&(bdist(q)>rad+1.2)&(np.minimum(owned(q),np.linalg.norm(q-CR,axis=1)-48)>0); j,i=_ot.query(q,k=min(4,len(_oc))); k&=(j>_oc[np.minimum(i,len(_oc)-1),2]*.75+np.asarray(rad)[:,None]*.75).all(1); k&=RT_.query(q)[0]>rad*.8+.3; return k,s,l,d,np.where(d<30,np.where(l<0,it(lo,s)-l,l-it(hi,s)),d)
def thin(q,r):        # keep first ones, spacing r (array)
    if len(q)<2: return np.arange(len(q))
    o=np.argsort(np.random.default_rng(1).random(len(q))); q,r=q[o],r[o]; dead=np.zeros(len(q),bool); R=r.max(); pr=cKDTree(q).query_pairs(R,output_type='ndarray')
    if len(pr):
        dd=np.hypot(*(q[pr[:,0]]-q[pr[:,1]]).T); pr=pr[dd<np.maximum(r[pr[:,0]],r[pr[:,1]])*.5+.5*np.minimum(r[pr[:,0]],r[pr[:,1]])]; a=np.minimum(pr[:,0],pr[:,1]); b=np.maximum(pr[:,0],pr[:,1]); od=np.lexsort((b,a)); 
        for x,y in zip(a[od].tolist(),b[od].tolist()):
            if not dead[x]: dead[y]=True
    return np.sort(o[~dead])
def scatter(sp,a,b,seed):     # jittered grid between distances a and b
    r=np.random.default_rng(seed); st=max(1,int(sp*2)); off=np.arange(-b-sp,b+sp,sp*.9); c=np.floor((XP[::max(1,int(sp))][:,None,None]+np.stack(np.meshgrid(off,off),-1).reshape(1,-1,2)[:, :,None,:].reshape(1,1,-1,2)).reshape(-1,2)/sp).astype(np.int64) if b<12 else None
    if c is None:
        lo_=XP.min(0)-b; hi_=XP.max(0)+b; X,Z=np.meshgrid(np.arange(lo_[0],hi_[0],sp),np.arange(lo_[1],hi_[1],sp)); q=np.c_[X.ravel(),Z.ravel()]
    else: q=np.unique(c,axis=0)*sp
    d=tr.query(q,workers=8,distance_upper_bound=b+sp)[0]; q=q[(d>a-sp)&(d<b+sp)]; q=q+r.uniform(-.48,.48,q.shape)*sp; d=tr.query(q,workers=8)[0]; return q[(d>=a)&(d<b)]
nz2=lambda q,sc,sd:noise3(np.c_[q[:,0],0*q[:,0],q[:,1]],sc,sd)
def con(q): return np.clip(mc(CO_,[(w2d(q)[:,1]-82000)/2,(w2d(q)[:,0]-428000)/2],order=1,mode='nearest'),0,1)
if WHAT in('trees','hills'): CO_=g2(np.load('scratchpad/xtree.npz')['con'].astype('f4')/200.,3)
def cardq(p,sz,h,th,u0,u1,v0,v1,nrm,both=True,lift_=.35):      # upright cards: vertices n*4
    x=np.c_[np.cos(th),0*th,np.sin(th)]*sz[:,None]*.5; H=np.c_[0*h,h,0*h]; Q=np.stack([p-x,p+x,p+x+H,p-x+H],1); nv=nrm[:,None]+np.stack([-x,x,x,-x],1)/sz[:,None,None]*1.2; uv=np.stack([np.c_[u0,v0],np.c_[u1,v0],np.c_[u1,v1],np.c_[u0,v1]],1); m=len(p); F=np.array([[0,1,2],[0,2,3]]+([[0,2,1],[0,3,2]] if both else [])); return v11(Q.reshape(-1,3),nv.reshape(-1,3),uv.reshape(-1,2)),(np.arange(m)[:,None,None]*4+F).reshape(-1,3)
def add_cards(K,name,mt,p,sz,h,cell,ncell,planes,lod,r,nrm=None,cast=0,vtop=.004,face=None):
    nrm=np.tile([0,.8,0],(len(p),1)) if nrm is None else nrm; fl=r.random(len(p))<.5; a,b=(cell+.012)/ncell,(cell+.988)/ncell; u0,u1=np.where(fl,b,a),np.where(fl,a,b); th=r.uniform(0,np.pi,len(p)) if face is None else face
    for e in range(planes): V,I=cardq(p,sz,h,th+e*np.pi/planes,u0,u1,0*u0+.994,0*u0+vtop,nrm); K.add(name,mt,V,I,lod,(cast,1,0))
# ------------------------------------------------------------------ trees
src3=open('scripts/trees3d.py',encoding='utf-8').read(); G3={'np':np,'math':math}; exec(src3[src3.index('class M:'):src3.index('MS=defaultdict')]+src3[src3.index('def V11'):src3.index("_e=np.load")]+src3[src3.index('def rnd('):src3.index("if __name__")],G3)
def clear(p,rad):
    s,l,d=proj(p[:,[0,2]],1); y=p[:,1]-roady(s,np.clip(l,it(lo,s),it(hi,s)),p[:,[0,2]]); return ~((d<14)&(l>it(lo,s)-.35-rad*.6)&(l<it(hi,s)+.35+rad*.6)&(y-rad*.6<4.7)&(y>-1.5))
G3['clear']=clear
def grow(job):
    c,rows,seed=job; r=np.random.default_rng(seed); G3['r']=r; ml,mb=G3['M'](),G3['M']()
    for x,y,z,H,W,sp,cell,nq in rows:
        b=np.array([x,y,z]); (G3['spruce'] if sp else G3['broad'])(*((ml,mb,b,H,W,int(nq)) if sp else (ml,mb,b,H,W,int(cell),int(nq))))
    v=np.vstack(ml.v); q=v.reshape(-1,4,11); ce=q[:,:,:3].mean(1).astype(float); hh=lambda a,s:(np.sin(np.floor(ce[:,0]/a+s)*127.1+np.floor(ce[:,2]/a+s)*311.7+np.floor(ce[:,1]/a)*74.7+s)*43758.5453)%1; B=r.random(len(ce))<.10+.50*hh(6.,.3)+.35*hh(2.2,.7); q[:,:,6]=q[:,:,6]*.5+.5*B[:,None]; return c,v.astype('f4'),np.vstack(ml.i).astype('i4'),np.vstack(mb.v).astype('f4'),np.vstack(mb.i).astype('i4')
def treelist():
    r=np.random.default_rng(41); out=[]
    for a,b,sp in((0,24,3.9),(24,42,5.6),(42,170,7.4),(170,330,10.5)):
        q=scatter(sp,a,b,int(b)); t=land('tree',q); edge_=nz2(q,14.,6); k=t>.45; q,t=q[k],t[k]; rad=np.full(len(q),1.4 if b<43 else 2.); ok,s,l,d,e=room(q,rad*.6,.9); ok&=e>3.7+.8*r.random(len(q)); 
        for a_,b_,c_,m_ in OPEN_: ok&=~((s>a_)&(s<b_)&(l*c_>0)&(e<m_))
        for u0,u1 in UN: ok&=~((s>u0)&(s<u1)&(d<9))
        q,t,d,e=q[ok],t[ok],d[ok],e[ok]; j=thin(q,np.full(len(q),sp*.72)); q,d,e=q[j],d[j],e[j]; cn=con(q)+.18*nz2(q,22.,8); s_,l_,_=proj(q); cn=cn+.55*np.any([(s_>a_)&(s_<b_)&(l_*c_>0)&(d<45) for a_,b_,c_ in SPR],0); isc=r.random(len(q))<np.clip((cn-.5)*1.7+.5,.03,.97); inn=np.clip((e-4)/16,0,1); H=np.where(isc,r.uniform(13,21,len(q)),r.uniform(9.5,16,len(q)))*(1+.32*inn)*(1+.12*nz2(q,40.,9)); small=(e<10)&(r.random(len(q))<.45); H=np.where(small,H*r.uniform(.42,.7,len(q)),H); W=np.where(isc,H*r.uniform(.30,.42,len(q)),H*r.uniform(.52,.75,len(q)))
        for a_,b_,c_,cap in SCR: z=(s_>a_)&(s_<b_)&(l_*c_>0)&(e<26)&(r.random(len(q))>.05); hh=cap*r.uniform(.6,1.25,len(q)); W=np.where(z&(H>hh),np.minimum(W*(hh/H)**.7,hh*.95),W); H=np.where(z&(H>hh),hh,H)
        cell=np.where(isc,r.choice(4,len(q),p=[.4,.2,.2,.2]),np.where(r.random(len(q))<.6,(np.abs(nz2(q,30.,10))*9).astype(int)%8,r.integers(0,8,len(q)))); y=gnd(q) if b<171 else dem(q)-441.09; f=np.isfinite(y); out.append(np.c_[q[:,0],y,q[:,1],H,W,isc,cell,d][f]); print('trees %d-%d m'%(a,b),f.sum(),'conifers %.2f'%isc.mean(),flush=True)
    out=np.vstack(out); E=[]
    import json; from tm3794 import tm; from matplotlib.path import Path; N_,W_=json.load(open('scratchpad/osm/ext.json')); J_=[i for i in N_]; ab=np.array([N_[i][:2] for i in J_],float); C_=dict(zip(J_,d2w(np.array(tm(ab[:,0],ab[:,1])).T)))
    for i in J_:
        if len(N_[i])>2 and isinstance(N_[i][2],dict) and N_[i][2].get('natural')=='tree': E.append((C_[i][0],C_[i][1],r.uniform(8,12),0))
    for t_,q_ in W_.values():
        if t_.get('landuse')=='orchard':
            p=np.array([C_[str(j)] for j in q_ if str(j) in C_]); a_,b_=p.min(0),p.max(0)
            if len(p)>3 and tr.query(p)[0].min()<150: g_=np.stack(np.meshgrid(np.arange(a_[0]+2,b_[0],7.),np.arange(a_[1]+2,b_[1],7.)),-1).reshape(-1,2); g_=g_[Path(p).contains_points(g_)] if len(g_) else g_; g_=g_+r.normal(0,.4,g_.shape); E+=[(x,z_,r.uniform(3.6,5.4),0) for x,z_ in g_]
    n1=len(E); E+=[(*at([u_],np.array([float(l_)]))[0],h_,k_) for u_,l_,h_,k_ in EX]; E=np.array(E); y=gnd(E[:,:2]); A,G,s_,l_,d,f_=fields(E[:,:2],4); ok=np.isfinite(y)&(np.minimum(A,G)>.9)&(d<168)&(bdist(E[:,:2])>1.1)&(np.minimum(owned(E[:,:2]),np.linalg.norm(E[:,:2]-CR,axis=1)-48)>0); print('trees at noted places',int(ok[n1:].sum()),'of',len(EX),'mapped single trees and orchards',int(ok[:n1].sum()),'left out',[EX[i][:2] for i in np.where(~ok[n1:])[0]]); E,y,d=E[ok],y[ok],d[ok]
    out=out[cKDTree(E[:,:2]).query(out[:,[0,2]])[0]>3.2]; ns=E[:,3]>0; return np.vstack([out,np.c_[E[:,0],y,E[:,1],E[:,2],np.where(ns,E[:,2]*.42,E[:,2]*np.where(E[:,2]>17,.42,.78)),ns,np.where(ns,r.integers(0,4,len(E)),r.integers(0,8,len(E))),d]])
CB=[]     # picture boxes of the flat trees
def boxes(t,nc):
    import io; from PIL import Image; A=np.asarray(Image.open(io.BytesIO(TEX[t])).convert('RGBA'))[...,3]>90; w=A.shape[1]//nc; o=[]
    for i in range(nc): B=A[:,i*w:(i+1)*w]; y=np.where(B.any(1))[0]; x=np.where(B.any(0))[0]; o.append(((i*w+x[0])/A.shape[1],(i*w+x[-1]+1)/A.shape[1],y[0]/A.shape[0],(y[-1]+1)/A.shape[0],(x[-1]-x[0])/(y[-1]-y[0])))
    return np.array(o)
def trees():
    import g25,species25 as SP; from cards25x import boxes as bx_,xcards
    use('trees','T3_LEAF','T3_BARK','T3_CARDB','T3_CARDS'); L=treelist(); r=np.random.default_rng(43); K=SP.assign(L[:,[0,2]],L[:,3],L[:,5]>0,seed=15); con=K>=5; was=L[:,5]>0
    L[:,4]=np.where(con,np.where(was,L[:,4],L[:,3]*.36),np.where(was,L[:,3]*.58,L[:,4])); L[:,5]=con; L[:,6]=K; np.save('scratchpad/xtrees.npy',L); G=Kn(90); near=L[L[:,7]<42]; d=near[:,7]
    nq=np.where(near[:,5]>0,np.where(d<13,190,np.where(d<24,110,55)),np.where(d<13,400,np.where(d<24,205,90))); key=np.floor(near[:,0]/45).astype(int)*100000+np.floor(near[:,2]/45).astype(int); J=[(int(k),np.c_[near[:,:5],near[:,6],nq][key==k],i+100) for i,k in enumerate(np.unique(key))]; J.sort(key=lambda a:-len(a[1]))
    with ProcessPoolExecutor(12) as ex:
        for c_,lv,li,bv,bi in ex.map(g25.grow,J,chunksize=2):
            c,ra=g25.quad(lv); lv,li=g25.keep(lv,clear(c,ra*.85))
            for nm,mt,v,i in(('XT_L','T3_LEAF',lv,li),('XT_B','T3_BARK',bv,bi)): e=G.d[nm,mt,(0,150),(1,1,0),c_]; e[0].append(v.astype('f4')); e[1].append(i+e[2]); e[2]+=len(v)
    A={0:np.load('scratchpad/c25_b.npy'),1:np.load('scratchpad/c25_s.npy')}; s,_,_=proj(L[:,[0,2]]); T_=np.arctan2(rt[s.astype(int),1],rt[s.astype(int),0])+np.pi/2
    for tag,lod,m in(('N',(146,700),L[:,7]<42),('F',(0,900),L[:,7]>=42)):
        for sp,mt,nc in((0,'T3_CARDB',8),(1,'T3_CARDS',4)):
            j=m&(L[:,5]==sp); q=L[j]; cell=(SP.cells if sp else SP.cellb)(K[j],r); G.cell=45 if tag=='N' else 110; V,I=xcards(q[:,:3]-[0,.15,0],q[:,3],cell,bx_(A[sp],nc),T_[j],r); G.add('XT_C%s%d'%(tag,sp),mt,V,I,lod,(0,1,0))
    write(G,'out/x/x_trees.kn5','idrija_x_trees')
# ------------------------------------------------------------------ bushes and undergrowth
def under():
    use('under','UG_SHRUB'); use('forest','FF_BUSH'); use('trees','T3_LEAF'); K=Kn(80); r=np.random.default_rng(51); TL=np.load('scratchpad/xtrees.npy') if os.path.exists('scratchpad/xtrees.npy') else None
    for nm,a,b,sp,smin,smax,gap,lod,vs,planes,mt,ke in(('XU_SHRUB',2.5,13,1.15,1.1,2.3,.55,380,[.32,.30,.16,.22],3,'UG_SHRUB',.62),('XU_THICKET',10,34,1.9,1.7,3.3,1.2,520,[.40,.20,.30,.10],2,'UG_SHRUB',.62),('XU_BUSH',30,75,3.0,1.8,3.6,1.2,420,[.36,.24,.24,.16],2,'FF_BUSH',.7),('XU_FAR',75,150,5.2,2.4,4.4,1.5,450,[.36,.24,.24,.16],2,'FF_BUSH',.8)):
        q=scatter(sp,a,b,int(b)+7); k=land('tree',q)>.42; q=q[k]; sz=r.uniform(smin,smax,len(q))*(1+.2*nz2(q,7.,3)); 
        ok,s,l,d,e=room(q,sz*.5,.42); ok&=(e>1.25+sz*.47) if a<20 else True; ok&=~np.any([(s>a_)&(s<b_)&(l*c_>0)&(e<m_-1.5) for a_,b_,c_,m_ in OPEN_],0); ok&=~((d<9)&((s>5085)&(s<5860))); ok&=nz2(q,11.,5)>-.62 if a<20 else True; q,sz,e=q[ok],sz[ok],e[ok]; j=thin(q,sz*ke); q,sz,e=q[j],sz[j],e[j]; y,ix=gnd(q,True); f=np.isfinite(y); q,sz,y,ix=q[f],sz[f],y[f],ix[f]; N=gnorm(ix); N*=np.sign(N[:,1])[:,None]; sl_=np.hypot(N[:,0],N[:,2])/np.maximum(N[:,1],.3)
        add_cards(K,nm,mt,np.c_[q[:,0],y-sz*(.07+.2*np.clip(sl_-.3,0,1)),q[:,1]],sz,sz*r.uniform(.85,1.15,len(q)),r.choice(4,len(q),p=vs),4,planes,(0,lod),r,nrm=N*.5+up*.45,cast=int(a<20)); print(nm,len(q),flush=True)
    q=[];sz=[]
    for a_,b_,c_,e0,e1,hh in BU: m=int((b_-a_)*(e1-e0)/2.6); u_=r.uniform(a_,b_,m); e_=r.uniform(e0,e1,m); q.append(at(u_,it(hi if c_>0 else lo,u_)+c_*e_)); sz.append(hh*r.uniform(.6,1.15,m))
    q,sz=np.vstack(q),np.concatenate(sz); ok,s,l,d,e=room(q,sz*.45,.4); q,sz=q[ok],sz[ok]; j=thin(q,sz*.6); q,sz=q[j],sz[j]; y=gnd(q); f=np.isfinite(y); q,sz,y=q[f],sz[f],y[f]; add_cards(K,'XU_ROW','UG_SHRUB',np.c_[q[:,0],y-sz*.08,q[:,1]],sz*1.1,sz,r.choice(4,len(q),p=[.36,.32,.14,.18]),4,3,(0,420),r,cast=1); print('bushes in noted rows',len(q),flush=True)
    # hedges and loose bushes the photos show outside the woods: rows on the edge of meadows
    use('details','DET_BUSH')
    # plants hanging on rock and on the steepest wooded banks near the road
    X=np.load('scratchpad/xground.npz'); T=X['T'][np.isin(X['cl'],['rock','wood'])]; ky=X['cl'][np.isin(X['cl'],['rock','wood'])]=='rock'; t=X['P'][T]; c=t.mean(1); d=tr.query(c[:,[0,2]])[0]; n_=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ar=np.linalg.norm(n_,axis=1)/2; n_/=2*ar[:,None]; k=(d<32)&(ky|(n_[:,1]<.80)); t,n_,ar,ky=t[k],n_[k],ar[k],ky[k]; w=ar*np.where(ky,1.1,2.6); i=r.choice(len(t),int(w.sum()),p=w/w.sum()); p=np.einsum('ab,abc->ac',r.dirichlet([1,1,1],len(i)),t[i]); n0=n_[i]; nzv=noise3(p,2.1,4)+.5*noise3(p,.8,5); k=(nzv>np.where(ky[i],.10,-.45))&room(p[:,[0,2]],np.full(len(p),.5),.55)[0]; p,n0=p[k],n0[k]; print('plants on banks',len(p))
    q6=np.repeat(np.arange(len(p)),4); G3['r']=r; dd=G3['rnd'](len(q6))+n0[q6]*.55+up*.1; rad=r.uniform(.3,.75,len(p)); pc=p[q6]+dd*(rad[q6]*r.uniform(.3,.95,len(q6)))[:,None]+n0[q6]*(rad[q6]*.25)[:,None]; sz=rad[q6]*r.uniform(1.,1.6,len(q6)); kd=(np.abs(noise3(p,3.,6))*3.1).astype(int)%6; cell=np.where((dd*n0[q6]).sum(1)<.35,kd[q6]+8,kd[q6]); nr=n0[q6]*.6+dd*.6; nr=nr+G3['rnd'](len(q6))*.55; nr/=np.linalg.norm(nr,axis=1)[:,None]; g=up*.7+n0[q6]*.5+G3['rnd'](len(q6))*.55; u_=g-nr*(g*nr).sum(1)[:,None]; u_/=np.linalg.norm(u_,axis=1)[:,None]; ax=np.cross(u_,nr); sh=n0[q6]*.6+up*.55; N4=np.repeat(sh[:,None],4,1); k_=clear(pc,sz*.5); ml=G3['M'](); G3['quads'](ml,(pc-u_*sz[:,None]*.5)[k_],ax[k_],u_[k_],N4[k_],sz[k_],sz[k_],cell[k_],(r.random(len(q6))<.5)[k_]); v=np.vstack(ml.v); v[:,6]=v[:,6]*.5+.5*np.repeat(r.random(len(v)//4)<.35,4); K.add('XU_BANK','T3_LEAF',__import__('g25').remap(v),np.vstack(ml.i),(0,170),(0,1,0)); write(K,'out/x/x_under.kn5','idrija_x_undergrowth')
# ------------------------------------------------------------------ grass and weeds
def grass():
    mead=lambda s,l:np.any([(s>a_)&(s<b_)&(l*c_>0) for a_,b_,c_,m_ in OPEN_ if m_>=11],0)
    use('details','DET_TUFT'); use('edges','RE_PLANT'); use('fields','FD_WEED'); K=Kn(70); r=np.random.default_rng(61)
    u=r.uniform(90,n-8,175000); sg=r.choice([-1,1],len(u)); e=.22+r.gamma(1.5,.8,len(u)); q=at(u,np.where(sg>0,it(hi,u)+e,it(lo,u)-e)); ln=nz2(q,18.,21); w=.32+r.random(len(u))**2*.42; k=(e<5)&(r.random(len(u))<np.clip(.42+.5*ln,.10,1)*np.where(e<1.,1,.8)); q,w,e,u,sg=q[k],w[k],e[k],u[k],sg[k]; ok,s,l,d,e2=room(q,w*.35,.06); mown=((s>90)&(s<480))|((s>5085)&(s<5860)); ok&=~mown|(r.random(len(q))<.12); ok&=~mead(s,l)|(e<1.3)&(r.random(len(q))<.6)|(r.random(len(q))<.12); ok&=e2>.14+w*.42; q,w,e=q[ok],w[ok],e2[ok]; y,ix=gnd(q,True); f=np.isfinite(y); q,w,y,e=q[f],w[f],y[f],e[f]; cl_=np.load('scratchpad/xground.npz')['cl'][_m][ix[f]]; f=np.isin(cl_,['grass','LUSH','MOWN','wood','HAY']); q,w,y,e,cl_=q[f],w[f],y[f],e[f],cl_[f]; wd=cl_=='wood'; op_=~wd&((land('mown',q)>.15)|(land('hay',q)>.15)|(cl_=='LUSH')|(cl_=='MOWN')); k=~op_|(r.random(len(q))<.28); q,w,y,e,cl_,wd,op_=[v[k] for v in(q,w,y,e,cl_,wd,op_)]; w=w*np.where(op_,.5,np.where(wd,1.,.8)); P_=np.c_[q[:,0],y-.03,q[:,1]]; m=r.random(len(q))
    a=(~wd)&(m<.62); add_cards(K,'XG_TUFT','DET_TUFT',P_[a],w[a]*1.25,w[a]*r.uniform(1.1,1.8,a.sum()),r.choice(4,a.sum(),p=[.36,.18,.24,.22]),4,2,(0,120),r)
    a=(~wd)&(m>=.62); add_cards(K,'XG_WEED','FD_WEED',P_[a],w[a]*1.35,w[a]*r.uniform(1.2,2.0,a.sum()),r.choice(4,a.sum(),p=[.36,.22,.22,.20]),4,2,(0,120),r)
    a=wd; add_cards(K,'XG_FERN','RE_PLANT',P_[a],w[a]*1.35,w[a]*r.uniform(1.0,1.6,a.sum()),r.choice(4,a.sum(),p=[.25,.35,.2,.2]),4,2,(0,120),r); print('tufts',(~wd).sum(),'forest',wd.sum())
    # taller weeds further out on unmown land
    q=scatter(2.3,7,46,71); ok,s,l,d,e=room(q,np.full(len(q),.3),.4); ok&=(land('mown',q)<.15)&(land('hay',q)<.15)&(land('soil',q)<.3)&(land('tree',q)<.4)&(nz2(q,16.,23)>.12); ok&=~mead(s,l)|(d>40)|(r.random(len(q))<.06); q=q[ok]; y=gnd(q); f=np.isfinite(y); q,y=q[f],y[f]; w=r.uniform(.5,1.05,len(q)); add_cards(K,'XG_FIELD','FD_WEED',np.c_[q[:,0],y-.04,q[:,1]],w*1.3,w,r.choice(4,len(q),p=[.4,.15,.25,.2]),4,2,(0,150),r); print('field weeds',len(q)); write(K,'out/x/x_grass.kn5','idrija_x_grass')
# ------------------------------------------------------------------ woods in the distance
def hills():
    use('hills','HILL_TREES'); K=Kn(700); r=np.random.default_rng(81); Lt=np.load('scratchpad/xtree.npz'); VA=Lt['valid'].astype('f4'); X=np.load('scratchpad/xground.npz'); P_,T_=X['P'],X['T']; c=P_[T_].mean(1)[:,[0,2]]; k=X['cl']=='far'; tf=T_[k]; kt=cKDTree(c[k]); tot=0
    def hy(q):
        y=np.full(len(q),np.nan); j=kt.query(q,k=16,workers=8)[1]
        V=P_[tf[j]]; A,B,C=V[:,:,0],V[:,:,1],V[:,:,2]; x=q[:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-3)&(v>-1e-3)&(u+v<1.001); w=ok.argmax(1); i=np.arange(len(q)); Y=u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1]; h=ok.any(1); y[h]=Y[i,w][h]; return y
    for a,b,sp,w in((172,330,11.5,18),(330,620,17,27),(620,1050,27,38),(1050,1700,42,55),(1700,3200,64,82)):
        q=scatter(sp,a,b,int(a)); e=w2d(q)-[428000,82000]; ij=[e[:,1]/2,e[:,0]/2]; v=mc(VA,ij,order=0,mode='constant',cval=0)>.5; t=np.where(v,land('tree',q),(nz2(q,260.,31)+.4*nz2(q,60.,32)>-.12)*1.); k=(t>.5)&(np.minimum(owned(q),np.linalg.norm(q-CR,axis=1)-48)>0); 
        if a<1000: k&=np.where(v,bdist(q)>w*.45,True)
        q=q[k]; y=hy(q); f=np.isfinite(y); q,y=q[f],y[f]; cn=con(q)+.2*nz2(q,90.,33); cell=np.clip(((1-cn)*4+r.normal(0,.5,len(q))).astype(int),0,3); s=tr.query(q)[1]; g=q-XP[s]; th=np.arctan2(g[:,1],g[:,0])+np.pi/2+r.normal(0,.28,len(q)); W=w*r.uniform(.85,1.2,len(q)); h=W*.74*np.where(a<400,1.,.62+.38*300/max(a,300))*r.uniform(.85,1.12,len(q)); h=np.clip(h,12,30); K.cell=300 if a<400 else 700; nm=np.tile([0,.8,0],(len(q),1)); add_cards(K,'XH_TREES','HILL_TREES',np.c_[q[:,0],y-2.2,q[:,1]],W,h,cell,4,1,(0,0),r,nrm=nm,face=th); 
        if a<600: add_cards(K,'XH_TREES','HILL_TREES',np.c_[q[:,0],y-2.2,q[:,1]],W,h,cell,4,1,(0,0),r,nrm=nm,face=th+1.35)
        print(a,b,len(q),flush=True)
    write(K,'out/x/x_hills.kn5','idrija_x_hills')
if __name__=='__main__': globals()[WHAT]()

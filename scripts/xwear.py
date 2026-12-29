# tyre darkening, road tone, crumbling edge, soft gravel/rock edges -> out/x/x_wear.kn5
import os,sys; sys.path.insert(0,'scripts'); from xgnd import *; from xm import *; from scipy.ndimage import gaussian_filter1d as gf; from collections import defaultdict
use('details','DET_WEAR','DET_ROAD'); use('roadside','RS_TONE','RS_EDGE'); use('blend','BL_EDGE','BL_SPILL','BL_PATCH'); use('edges','RE_COVER'); K=Kn(120); r=np.random.default_rng(3); g=np.load('scratchpad/xground.npz'); P,T,cl,nn=g['P'],g['T'],g['cl'],g['nn']; UP=np.array([0,1.,0])
R=T[cl=='road']; X=P[R]; q=X.reshape(-1,3)[:,[0,2]]; s,l,_=proj(q,8); a,b=it(lo,s),it(hi,s); s3=s.reshape(-1,3); k=(np.ptp(s3,axis=1)<6)&(np.abs(l.reshape(-1,3)).max(1)<9)&(s3.min(1)>70)
def ov(name,mt,m,u,v,h,far): V=X[m].reshape(-1,3).copy(); V[:,1]+=h; mm=np.repeat(m,3); W,I=weld(np.c_[V,nn[R[m]].reshape(-1,3),u[mm],v[mm]].reshape(-1,3,8)); K.add(name,mt,v11(W[:,:3],W[:,3:6],W[:,6:8]),I,(0,far),(0,1,1))
v=s/32; v-=np.repeat(np.floor(v.reshape(-1,3).min(1)/4)*4,3); fl=(l-np.clip(a,-3.6,-2.6))/(np.clip(b,2.6,3.6)-np.clip(a,-3.6,-2.6)); mid=np.abs(l.reshape(-1,3)).max(1)<4.4; ov('XR_WEAR','DET_WEAR',k&mid,fl,v,.004,320)
sm=s3.mean(1); c=80.; sec=[]                          # road tone changes along the way like resurfaced lengths
while c<n: L=r.uniform(160,520); t=int(r.choice([0,1,3],p=[.4,.33,.27])); L=min(L,1392-c) if c<1392 else L; t,L=(2,1705-c) if 1391<c<1705 else (t,L); sec.append((c,c+max(L,1),t)); c+=max(L,1)
for c0,c1,t in sec: m=k&(sm>=c0)&(sm<c1)&(np.abs(l.reshape(-1,3)).max(1)<4.9); vv=s/30; vv=vv-np.repeat(np.floor(vv.reshape(-1,3).min(1)),3); ov('XR_TONE','RS_TONE',m,(t+np.clip((l+5)/10,.012,.988))/8,vv,.0025,420)
def strip(name,mt,Q,U,Vv,h,far,ok=None,maxstep=.7):   # Q m x k x 2
    m,kk=Q.shape[:2]; f=Q.reshape(-1,2); y,ix=gnd(f,True); g_=np.isfinite(y); nv=np.tile(UP,(len(f),1)); nv[g_]=gnorm(ix[g_]); nv*=np.sign(nv[:,1])[:,None]; I=np.arange(m*kk).reshape(m,kk); A,B,C,D=I[:-1,:-1].ravel(),I[:-1,1:].ravel(),I[1:,1:].ravel(),I[1:,:-1].ravel(); t=np.vstack([np.c_[A,B,C],np.c_[A,C,D]]); g_&=True if ok is None else np.repeat(ok,kk); t=t[g_[t].all(1)]
    if not len(t): return
    W=np.c_[f[:,0],np.nan_to_num(y)+np.broadcast_to(h,(m,kk)).ravel(),f[:,1]]; t=t[np.ptp(W[t][:,:,1],axis=1)<maxstep]; e=np.cross(W[t[:,1]]-W[t[:,0]],W[t[:,2]]-W[t[:,0]])[:,1]<0; t[e]=t[e][:,::-1]; K.add(name,mt,v11(W,nv,np.c_[np.repeat(U,kk),np.tile(Vv,m)]),t,(0,far),(0,1,1))
SD=_=None
u=np.arange(96,n-6,1.)
for sg,ed in((-1,lo),(1,hi)):
    e=it(ed,u); A,G,*_=fields(at(u,e+sg*.7),8); ok=(np.minimum(A,G)>.35); village=((u>90)&(u<470)&(sg>0))|((u>5110)&(u<5860)&(sg<0)); ok&=~village
    for a0 in range(0,len(u)-1,32): i=slice(a0,min(len(u),a0+33)); o=np.array([-.14,.0,.22,.62]); Q=np.stack([at(u[i],e[i]+sg*d) for d in o],1); row=int(r.random()<.45); strip('XR_EDGE','RS_EDGE',Q,(u[i]-u[i][0])/32,(np.array([.02,.2,.55,.97])+row)/2,np.array([.007,.010,.014,.012]),180,ok[i])
    grv=(G<.3)&(A>.2); j=np.arange(len(u)); 
    for a0 in range(0,len(u)-1,24): i=slice(a0,min(len(u),a0+25)); o=np.array([-.2,-.05,.1,.4,.8,1.2]); Q=np.stack([at(u[i],e[i]+sg*d) for d in o],1); strip('XR_SPILL','BL_SPILL',Q,u[i]/6,.02+.96*(o+.2)/1.4,.016,220,grv[i]) if grv[i].any() else 0
    # soft gravel shoulder where the photos show a stony strip beside the asphalt
    from xm import noise3
    w=at(u,e+sg); z=noise3(np.c_[w[:,0],0*u,w[:,1]],45.,11+sg); sh=ok&(z>.18); wd=.55+.9*np.clip(z-.18,0,.5); 
    for a0 in range(0,len(u)-1,24): i=slice(a0,min(len(u),a0+25)); f=np.array([-.05,.25,.6,1.]); Q=np.stack([at(u[i],e[i]+sg*(.05+wd[i]*d*1.3)) for d in f],1); strip('XR_SHOULDER','BL_EDGE',Q,u[i]/8,np.array([.10,.45,.72,.985]),.012,260,sh[i])
# borders between ground kinds: walk the outlines of gravel and rock patches
def outline(kinds,minlen,dmax):
    m=np.isin(cl,kinds); E=np.sort(np.vstack([T[m][:,[0,1]],T[m][:,[1,2]],T[m][:,[2,0]]]),1); key,ct=np.unique(E[:,0].astype(np.int64)*len(P)+E[:,1],return_counts=True); B=key[ct==1]; A_=np.c_[B//len(P),B%len(P)]; c=P[A_].mean(1)[:,[0,2]]; A_=A_[tr.query(c)[0]<dmax]; N=defaultdict(list); [(N[x].append(y),N[y].append(x)) for x,y in A_.tolist()]; used=set(); out=[]
    for st in list(N):
        for nx in N[st]:
            if (min(st,nx),max(st,nx)) in used: continue
            c=[st]; p,q_=st,nx
            while True:
                used.add((min(p,q_),max(p,q_))); c.append(q_); z=[w for w in N[q_] if (min(q_,w),max(q_,w)) not in used]
                if not z: break
                p,q_=q_,z[0]
            out.append(P[c][:,[0,2]])
    return out
def border(name,mt,kinds,oi,oo,dmax,step,vper,vr,h,far,edgemin=.12,wob=.3,uvstart=.012,uvend=.988):
    L=outline(kinds,3,dmax); tree=None; tot=0; SC=cKDTree(P[T].mean(1)[:,[0,2]]); isin=np.isin(cl,kinds)
    for c in L:
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        if d[-1]<3: continue
        closed=np.linalg.norm(c[0]-c[-1])<.01; m=max(4,int(d[-1]/step)); w=np.linspace(0,d[-1],m+1); p=np.c_[np.interp(w,d,c[:,0]),np.interp(w,d,c[:,1])]; p=gf(p,1.8/step,axis=0,mode='wrap' if closed else 'nearest'); p[-1]=p[0] if closed else p[-1]; t=np.gradient(p,axis=0); t/=np.maximum(np.hypot(*t.T),1e-6)[:,None]; N=np.c_[-t[:,1],t[:,0]]; a1=isin[SC.query(p+N*.6)[1]].mean(); a2=isin[SC.query(p-N*.6)[1]].mean(); N*=1 if a2>a1 else -1           # N points out of the patch
        o=np.linspace(-oi,oo,8); wb=noise3(np.c_[p[:,0],0*w,p[:,1]],2.6,5)*wob; of=o[None]+wb[:,None]; of=np.minimum(of,(fields(p,8)[0]-.10)[:,None]) if name=='XR_ROCK' else of; Q=p[:,None]+N[:,None]*of[:,:,None]; A,G,_,_,_,f=fields(p+N*.3,8); ok=(A>edgemin); ok=ok&(fields(Q.reshape(-1,2),8)[0].reshape(Q.shape[:2]).min(1)>.02) if name=='XR_ROCK' else ok
        strip(name,mt,Q,w*(max(1,round(d[-1]/vper))/d[-1])+r.random(),np.linspace(uvstart,uvend,8)[::vr],h,far,ok); tot+=d[-1]*ok.mean()
    print(name,'%.0f m'%tot)
border('XR_GRAVEL','BL_EDGE',('grav','yard'),1.7,1.2,170,.6,8,1,.02,260)
border('XR_ROCK','RE_COVER',('rock',),2.2,.7,120,.6,3,-1,.05,260,wob=.7)
border('XR_ROCK','RE_COVER',('rock',),1.0,1.5,70,.6,2.3,-1,.065,200,wob=.9)
# cracks and patches in the asphalt: first the ones noted from the photos, then loose ones in between
cnt=0
def crack(z,l0,kd,L_=None,wd_=None):
    global cnt
    uv={0:(0,1,r.choice([.0,.24]),.105),4:(0,1,.105,.105),1:(r.choice([0,.5]),.5,.375,.25),2:(0,.5,.625,.25),3:(.5,.5,.625,.25)}[kd]; L_=L_ or {0:r.uniform(4,7),4:r.uniform(5,8),1:r.uniform(1.8,3.4),2:r.uniform(2,5),3:r.uniform(2,5)}[kd]; wd_=wd_ or {0:.5,4:.5,1:r.uniform(1.,1.5),2:r.uniform(.8,1.5),3:r.uniform(.8,1.5)}[kd]
    if abs(l0)+wd_/2>2.85: return
    a_=np.linspace(0,1,max(3,int(L_/.7)+1)); b_=np.linspace(0,1,4); Q=np.stack([at(z+a_*L_,l0+(q-.5)*wd_) for q in b_],1); U=uv[0]+.004+a_*(uv[1]-.008); strip('XR_CRACK','DET_ROAD',Q,U,uv[2]+b_*uv[3],.007,170); cnt+=1
# (from, to, sideways, spread, kind, share of the length that is covered)
SV=[(700,800,0,.05,0,.8),(700,800,0,.05,4,.2),(850,905,-1.5,.3,2,.35),(560,650,-1.5,.4,1,.35),(560,650,-1.4,.5,0,.5),(1150,1290,0,.06,0,.8),(1590,1650,-1.55,.05,2,.8),(1600,1660,-.5,.1,3,.4),(2045,2140,1.6,.25,0,.9),(2045,2140,2.4,.05,0,.5),(2068,2082,2.1,.1,2,.7),(2195,2340,1.5,.3,0,.75),(2205,2262,-2.45,.05,1,.5),(2650,2800,0,.06,4,.5),(2650,2800,0,.06,0,.5),(2655,2780,1.2,.5,1,.35),(2655,2780,-1.3,.5,1,.25),(3095,3190,1.6,.3,1,.6),(3300,3470,0,.05,4,.6),(3300,3470,0,.08,0,.4),(3330,3400,1.5,.3,0,.5),(4150,4290,0,.05,4,.7),
 (4290,4420,1.5,.5,0,.3),(4600,4700,-1.5,.5,1,.2),(4870,5050,1.4,.5,0,.4),(4900,5050,-1.4,.4,3,.15),(5130,5180,1.3,.4,2,.2),(5300,5420,1.4,.4,2,.15),(5420,5560,-1.3,.5,0,.35),(5600,5700,1.4,.3,3,.2),(6640,6790,0,.05,4,.8),(6640,6790,.35,.1,0,.4),(6800,6885,1.6,.3,1,.7),(6800,6890,0,.05,4,.6),(7090,7215,1.4,.4,1,.5),(7090,7215,-1.4,.4,1,.45),(7545,7640,.0,.25,3,.45),(7545,7640,.3,.4,1,.3),(7690,7770,0,.3,3,.5),(7845,7965,1.3,.5,1,.4),(7845,7965,-1.3,.5,1,.4),(8295,8405,1.6,.2,3,.5),(8295,8400,0,.05,0,.6),(8740,8900,0,.05,0,.6),(9040,9200,1.5,.4,0,.4),(9640,9800,0,.05,0,.6),(10100,10240,-1.5,.4,1,.25),(10540,10680,1.5,.4,0,.5),(10840,10990,0,.06,4,.5)]
for a0,b0,l0,sp,kd,sh in SV:
    z=a0
    while z<b0: L={0:6.,4:7.,1:2.6,2:3.8,3:3.8}[kd]*r.uniform(.8,1.2); (r.random()<sh) and crack(z,l0+r.normal(0,sp),kd,L); z+=L*.985
nsv=cnt
for z in np.sort(r.uniform(700,n-60,380)):
    if 1395<z<1702: continue
    crack(z,r.choice([-1.6,1.6])+r.normal(0,.6),int(r.choice([0,4,1,2,3],p=[.42,.10,.22,.13,.13])))
# fallen leaves along the edge below the trees
CO=np.load('scratchpad/xtrees.npy')[:,[0,2]] if os.path.exists('scratchpad/xtrees.npy') else np.zeros((1,2)); tt=cKDTree(CO); nl=0
for sg,ed in((-1,lo),(1,hi)):
    for a0 in np.arange(100,n-12,4.):
        z=a0+np.linspace(0,4,6); e=it(ed,z); q=at(z,e); c_=len(tt.query_ball_point(q[2],8.))
        if r.random()>.12+.16*c_ or c_==0: continue
        A,G,*_=fields(at(z,e+sg*.7),2)
        if min(A.min(),G.min())<.3: continue
        w=r.uniform(.7,1.3); o=np.array([-w*.75,-w*.4,0,w*.35]); f0=r.uniform(.128,.42); Q=np.stack([at(z,e+sg*d) for d in o],1); strip('XR_LEAVES','DET_ROAD',Q,f0+np.linspace(0,.2,6) if r.random()<.5 else f0+.2-np.linspace(0,.2,6),.884+.112*(o-o[0])/(o[-1]-o[0]),.013,140); nl+=1
print('cracks/patches',cnt,'from the photos',nsv,'leaf strips',nl); write(K,'out/x/x_wear.kn5','idrija_x_wear')

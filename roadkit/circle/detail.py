# detail.py slope|rock : the fine layers v33 has and the first sections lacked -> out/sec/NAME/NAME_slope.kn5, NAME_rock.kn5.  After slope32.py, foot32.py, rock32.py of v33.  Runs after taken.py; clearlane.py trims slope afterwards
import sys; sys.path.insert(0,'circle'); from plants import *; import plants as PL; WHAT=sys.argv[1]
G_=np.load(OUT+'skin.npz'); GP,GTT,GCL=G_['P'].astype(float),G_['T'],G_['cl']
def noi(q,L,sd): g=np.random.default_rng(sd); f=g.normal(0,1/L,(9,2)); ph=g.random(9)*6.28; return np.sin(np.asarray(q)@f.T*2.2+ph).mean(1)*2.1
def room_(q,rad,gap): F=fields(q,16); s=F[2]; return (np.minimum(F[0],F[1])>rad+gap)&(bdist(q)>rad+1.)&(s>=S0)&(s<S1)&(taken(q)>rad*.6+.15)      # points come from ground that is no yard, so the yard map (it reaches up banks) is not asked
def cards(K,m,p,w,h,cell,lod,r,cross=2):      # lit like the ground they stand on: upright light made them glow on shaded banks
    ix=gnd(p[:,[0,2]],True)[1]; N=np.tile(up,(len(p),1)); g=ix>=0; N[g]=gnorm(ix[g]); add_cards(K,'KP_PLANT',m,p-[0,1,0]*(.12*h)[:,None],w,h,cell,4,cross,(0,lod),r,nrm=N*.8+up*.2)
def slope():
    use('details','DET_TUFT','DET_BUSH'); use('edges','RE_PLANT'); use('fields','FD_WEED'); use(IX['KT_RIPRAP'],'KT_RIPRAP'); K=Kn(80); r=np.random.default_rng(3200+S0); FAR=42.
    t=GP[GTT]; c=t.mean(1)[:,[0,2]]; d=trs.query(c,workers=16,distance_upper_bound=60)[0]; k=np.isfinite(d)&np.isin(GCL,['grass','LUSH','MOWN','wood']); t,kind=t[k],GCL[k]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(N,axis=1)/2; ny=abs(N[:,1])/(2*A+1e-9)
    D=2.4; n=r.poisson(A*D); i=np.repeat(np.arange(len(t)),n); a,b=r.random((2,len(i))); s=a+b>1; a[s]=1-a[s]; b[s]=1-b[s]; p=t[i,0]+(t[i,1]-t[i,0])*a[:,None]+(t[i,2]-t[i,0])*b[:,None]; q=p[:,[0,2]]; ny,kind=ny[i],kind[i]
    s,l,_=proj(q,16); e=np.maximum(it(lo,s)-l,l-it(hi,s)); d=e+3.1; bd=bdist(q); near=np.clip((bd-2)/14,0,1); mw=kind=='MOWN'; wd=kind=='wood'
    g=np.interp(d,[3.4,3.9,9,16,28,FAR],[0,.85,1,.62,.36,.18]); st=np.clip((.965-ny)/.05,0,1); flat=np.where(wd,.75,np.where(d<6.5,.55,.24)); g*=np.maximum(st,flat); g=np.where(mw,np.interp(d,[3.4,4,8,16,24],[0,.5,.26,.12,0]),g)*(.35+.65*near); g[(ny<.35)|(d>FAR)]=0
    w=r.random(len(q))<g; p,q,d,e,near,mw,wd,s,l=[x[w] for x in(p,q,d,e,near,mw,wd,s,l)]; ok=room_(q,.16,.06); p,q,d,e,near,mw,wd,s,l=[x[ok] for x in(p,q,d,e,near,mw,wd,s,l)]; n=len(q)
    A1,A2,A3=noi(q,14,1),noi(q,6,2),noi(q,32,3); u=r.random(n); H=r.random(n)**1.3; sh=np.clip(.05+.10*(A1>.55)+.05*(d>12),0,.3)*(d>6.4)*~mw*(near>.6)*~opened(s,l,e,1.5); fe=(.10+.28*(A2>.45))*np.where(wd,1.5,.7)*~mw; we=np.where(mw,.10,.22+.3*(A3>.4)); k=np.where(u<sh,3,np.where(u<sh+fe,2,np.where(u<sh+fe+we,1,0)))
    low=np.interp(d,[4,7],[.45,1.])*np.where(mw,.42,1.)*(.55+.45*near)
    for m,kk,hh,ws,cells,lod,cr in(('DET_TUFT',0,(.25,.75),1.5,[0,1,2,2,3],190,2),('FD_WEED',1,(.35,.95),1.1,[0,1,2,3,0],190,2),('RE_PLANT',2,(.3,.85),1.25,[0,0,1,2,3],190,2),('DET_BUSH',3,(.7,2.2),1.25,[0,1,2,3],340,3)):
        w=k==kk; h=(hh[0]+(hh[1]-hh[0])*H[w])*low[w]
        if w.any(): cards(K,m,p[w],h*ws,h,r.choice(cells,w.sum()),lod,r,cr)
    print('slope plants',n,'kinds',np.bincount(k,minlength=4))
    # foot of banks, rocks and walls: grass, ferns and small stones where the ground turns steep
    u=np.arange(S0,S1,.25); F=[]
    for sg in(-1,1):
        E=np.arange(.35,6.1,.35); q=np.vstack([at(u,(it(hi,u)+x) if sg>0 else (it(lo,u)-x)) for x in E]); y=gnd(q).reshape(len(E),-1); up_=np.diff(y,axis=0)/.35; stp=up_>.55; h=stp.any(0); j=stp.argmax(0); z=np.where(h)[0]; F.append(np.c_[q.reshape(len(E),-1,2)[j[z],z],y[j[z],z]])
    F=np.vstack(F); F=F[np.isfinite(F[:,2])]; i=np.repeat(np.arange(len(F)),2); q=F[i,:2]+r.normal(0,.16,(len(i),2)); y=gnd(q); ok=np.isfinite(y)&room(q,np.full(len(q),.1),.05)[0]; q,y=q[ok],y[ok]; p=np.c_[q[:,0],y-.02,q[:,1]]; c=r.random(len(p)); H=r.random(len(p))
    for m,a,b,hh,ws,cells in(('DET_TUFT',0,.42,(.14,.42),1.7,[0,1,2,2,3]),('RE_PLANT',.42,.66,(.2,.55),1.4,[0,0,1,2,3])):
        w=(c>=a)&(c<b); h=hh[0]+(hh[1]-hh[0])*H[w]
        if w.any(): cards(K,m,p[w],h*ws,h,r.choice(cells,w.sum()),150,r)
    # stones: at the foot, and loose ones on the verge
    m=int((S1-S0)*3); u=r.uniform(S0,S1,m); sg=r.choice([-1,1],m); x=.35+r.gamma(1.4,.55,m); q2=at(u,np.where(sg>0,it(hi,u)+x,it(lo,u)-x)); q2=q2[(noi(q2,9,5)>-.1)&(bdist(q2)>7)]; y2=gnd(q2); ok=np.isfinite(y2)&room(q2,np.full(len(q2),.1),.05)[0]&(land('mown',q2)<.5); w=c>=.66; Q=np.vstack([p[w],np.c_[q2[ok][:,0],y2[ok],q2[ok][:,1]]]); z=np.r_[.05+.15*H[w]**2,.04+.12*r.random(ok.sum())**2]
    f=(1+5**.5)/2; ico=np.array([(-1,f,0),(1,f,0),(-1,-f,0),(1,-f,0),(0,-1,f),(0,1,f),(0,-1,-f),(0,1,-f),(f,0,-1),(f,0,1),(-f,0,-1),(-f,0,1)])/1.9; J=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    n=len(Q); V=ico[None]*r.uniform(.7,1.25,(n,12,1))*z[:,None,None]/2*np.array([1.3,.75,1.])*r.uniform(.8,1.2,(n,1,3)); a=r.uniform(0,6.28,n); co,si=np.cos(a)[:,None],np.sin(a)[:,None]; V=np.stack([V[...,0]*co-V[...,2]*si,V[...,1],V[...,0]*si+V[...,2]*co],-1)+Q[:,None]+np.array([0,1.,0])*z[:,None,None]*.12
    T_=V[:,J].reshape(-1,3,3); nn=np.cross(T_[:,1]-T_[:,0],T_[:,2]-T_[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-9)[:,None]; X=T_.reshape(-1,3); K.add('KT_STONES','KT_RIPRAP',v11(X,np.repeat(nn,3,0),X[:,[0,2]]*.35+X[:,1:2]*.3),np.arange(len(X)).reshape(-1,3),(0,160),(1,1,0))
    print('foot plants',int((c<.66).sum()),'stones',n); write(K,OUT+NAME+'_slope.kn5',NAME+'_slope')
def rock():
    src_=open('scripts/rock32.py',encoding='utf-8').read(); E={'np':np,'noise3':noise3}; exec(src_[src_.index('def cells('):src_.index("YI=gnd")],E); disp=E['disp']; RN=26.
    t=GP[GTT]; c=t.mean(1)[:,[0,2]]; d=trs.query(c,workers=16)[0]; m=(GCL=='rock')&(d<RN); p=OUT+NAME+'_rock.kn5'
    if m.sum()<20:
        if os.path.exists(p): os.remove(p)
        print('no rock near the road'); return
    use('sv32_rock32','K_ROCKL','K_ROCKD'); K=Kn(60); A=t[m]; P0=np.round(A.reshape(-1,3),3); _,u,inv=np.unique(P0,axis=0,return_index=True,return_inverse=True); I=inv.reshape(-1,3); PU=P0[u]; f=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]); f*=np.sign(f[:,1:2]+1e-12); N=np.zeros((len(u),3)); [np.add.at(N,I[:,k],f) for k in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    E_=np.sort(np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),1); e,cn=np.unique(E_,axis=0,return_counts=True); ee=e[cn==1]; RT=cKDTree(np.vstack([PU[ee[:,0]]+(PU[ee[:,1]]-PU[ee[:,0]])*q for q in(0,.2,.4,.6,.8)])); B=np.concatenate([A,np.zeros((len(A),3,5)),N[I]],2); dc=d[m]
    S=np.vstack([subdiv(B[w],e_)[0] for w,e_ in((dc<11,.30),((dc>=11)&(dc<17),.42),(dc>=17,.62)) if w.any()]); X=S.reshape(-1,B.shape[2]); _,u2,i2=np.unique(np.round(X[:,:3],3),axis=0,return_index=True,return_inverse=True); V_=X[u2]; J=i2.reshape(-1,3); nv=V_[:,8:11]/np.maximum(np.linalg.norm(V_[:,8:11],axis=1),1e-9)[:,None]
    q=V_[:,[0,2]]; F=fields(q,16); ra=np.minimum(F[0],F[1]); dr=RT.query(V_[:,:3],workers=16)[0]; w=np.clip(dr/.9,0,1); w=w*w*(3-2*w)*np.clip((ra-.45)/1.2,0,1)*np.clip((taken(q)-.2)/.6,0,1)*np.clip((RN-trs.query(q,workers=16)[0])/4,0,1)*np.clip((1.02-nv[:,1])/.25,0,1); D=np.concatenate([disp(V_[a:a+200000,:3]) for a in range(0,len(V_),200000)])
    Q=V_[:,:3]+nv*[1,.35,1]*(D*w+.012)[:,None]; g=np.cross(Q[J[:,1]]-Q[J[:,0]],Q[J[:,2]]-Q[J[:,0]]); fl=(g*nv[J[:,0]]).sum(1)<0; J[fl]=J[fl][:,::-1]; g[fl]*=-1; M=np.zeros_like(Q); [np.add.at(M,J[:,k],g) for k in range(3)]; M/=np.maximum(np.linalg.norm(M,axis=1),1e-9)[:,None]
    y=Q[J].mean(1); ax=abs(nv[J].mean(1)); a=ax[:,0]>ax[:,2]; tone=noi(y[:,[0,2]],60,7)>.75
    for x_ in(0,1):
        for dk in(0,1):
            z=(a==bool(x_))&(tone==bool(dk))
            if not z.any(): continue
            v_,ii=np.unique(J[z],return_inverse=True); uv=np.c_[Q[v_][:,2 if x_ else 0],-Q[v_][:,1]]/9.; K.add('K_ROCK','K_ROCKD' if dk else 'K_ROCKL',v11(Q[v_],M[v_],uv),ii.reshape(-1,3),(0,420),(1,1,0))
    print('rock m2 %d fine triangles %d'%(np.linalg.norm(f,axis=1).sum()/2,len(J))); write(K,p,NAME+'_rock')
if __name__=='__main__': globals()[WHAT]()

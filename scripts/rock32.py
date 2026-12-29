# fine blocky rock near the road (separate file rock32.kn5) from the present rock surface; lighter limestone pictures
import sys,io; from kit32 import *; from kw import subdiv; from scipy.ndimage import gaussian_filter as gf,zoom
RN=24.; r=np.random.default_rng(9)
def cells(p,sz,seed,jit=.42):      # 3D cells: id value, distance to the border
    q=p/np.array(sz); lo=np.floor(q.min(0)).astype(int)-2; hi=np.floor(q.max(0)).astype(int)+3; b=np.floor(q).astype(int); best=np.full((len(p),2),1e9); val=np.zeros((len(p),4))
    def H(c,k): h=(c[:,0]*73856093^c[:,1]*19349663^c[:,2]*83492791^(k*2654435761+seed*7919))&0xffffffff; h=((h^(h>>15))*2246822519)&0xffffffff; h=((h^(h>>13))*3266489917)&0xffffffff; return ((h^(h>>16))&0xffffff)/0xffffff
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for dz in(-1,0,1):
                c=b+[dx,dy,dz]; f=np.c_[H(c,1),H(c,2),H(c,3)]; e=q-(c+.5+(f-.5)*2*jit); d=(e*e).sum(1); m=d<best[:,0]; best[:,1]=np.where(m,best[:,0],np.minimum(best[:,1],d)); best[:,0]=np.where(m,d,best[:,0]); 
                if m.any(): t=np.c_[H(c[m],4),H(c[m],5)-.5,H(c[m],6)-.5,H(c[m],7)-.5]; val[m,0]=t[:,0]; val[m,1:]=0; val[m,1]=(t[:,1:]*e[m]*2).sum(1)
    return val[:,0],val[:,1],np.sqrt(best[:,1])-np.sqrt(best[:,0])
def disp(p):
    a=np.radians(14); c,s=np.cos(a),np.sin(a); q=np.c_[p[:,0]*c+p[:,1]*s,-p[:,0]*s+p[:,1]*c+.18*p[:,2],p[:,2]]; q=q+.25*np.c_[noise3(p,2.1,1),noise3(p,2.1,2),noise3(p,2.1,3)]
    v,t,e=cells(q,(1.9,.75,1.9),1); v2,t2,e2=cells(q,(.62,.34,.62),2); d=.46*v+.34*t+.15*v2+.12*t2-.16*np.clip(1-e/.10,0,1)-.05*np.clip(1-e2/.12,0,1)+.12*noise3(p,3.5,5); return np.maximum(d-.04,.01*v)
YI=gnd(AX['I']); YN=gnd(AX['N'])
def job(a):
    f,seed=a; k=read(S32+f); O=[]; ax={h:cKDTree(AX[h]) for h in AX}
    for o,_,_ in walk(k.root):
        if o.type==2 and len(o.i) and re.match('DET_ROCK[DL]|1ROCK_X',o.name):
            t=o.v[o.i][:,:,:8].astype(float); c=t.mean(1)[:,[0,2]]; (d1,j1),(d2,j2)=ax['I'].query(c),ax['N'].query(c); d=np.minimum(d1,d2); yr=np.where(d1<d2,YI[j1],YN[j2]); m=(d<RN)&(t[:,:,1].max(1)>yr-1.6); 
            if m.any(): O.append((t[m],k.mats[o.mat].name))
    return O
if __name__=='__main__':
    mats={}
    for f in('idrija_details.kn5','kalce_ground.kn5'):
        for t,n in job((f,0)): mats.setdefault(n,[]).append(t)
    kd=Kit(60); tot=0
    for n in mats:
        T=np.vstack(mats[n]); nn=np.cross(T[:,1,:3]-T[:,0,:3],T[:,2,:3]-T[:,0,:3]); ar=np.linalg.norm(nn,axis=1)/2; T=T[ar>1e-5]; mats[n]=T; print(n,len(T),'triangles',int(ar.sum()),'m2')
    # smooth normals and distance to the edge of the rock (no displacement at the rim)
    A=np.vstack([mats[n] for n in mats]); lab=np.concatenate([np.full(len(mats[n]),i) for i,n in enumerate(mats)]); P=np.round(A[:,:,:3].reshape(-1,3),2); _,u,inv=np.unique(P,axis=0,return_index=True,return_inverse=True); I=inv.reshape(-1,3); f=np.cross(A[:,1,:3]-A[:,0,:3],A[:,2,:3]-A[:,0,:3]); N=np.zeros((len(u),3)); [np.add.at(N,I[:,c],f) for c in range(3)]; N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None]
    E=np.sort(np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),axis=1); e,cn=np.unique(E,axis=0,return_counts=True); rim=np.unique(e[cn==1]); PU=P[u]; rp=[]; 
    ee=e[cn==1]; [rp.append(PU[ee[:,0]]+(PU[ee[:,1]]-PU[ee[:,0]])*q) for q in(0,.25,.5,.75)]; RT=cKDTree(np.vstack(rp)); B=np.concatenate([A,N[I]],axis=2)
    dc=np.minimum(cKDTree(AX['I']).query(B[:,:,[0,2]].mean(1))[0],cKDTree(AX['N']).query(B[:,:,[0,2]].mean(1))[0]); w_=[np.where(q)[0] for q in(dc<11,(dc>=11)&(dc<17),dc>=17)]; R_=[subdiv(B[w],e) for w,e in zip(w_,(.33,.45,.65))]; S=np.vstack([a for a,_ in R_]); src=lab[np.concatenate([w[b] for w,(_,b) in zip(w_,R_)])]; print('fine triangles',len(S)); X=S.reshape(-1,B.shape[2]); key=np.round(X[:,:3],3); _,u2,i2=np.unique(key,axis=0,return_index=True,return_inverse=True); V=X[u2]; J=i2.reshape(-1,3); nv=V[:,8:11]/np.maximum(np.linalg.norm(V[:,8:11],axis=1),1e-9)[:,None]
    dr=RT.query(V[:,:3],workers=6)[0]; dax=np.full(len(V),99.); lat=np.zeros(len(V))
    for h in AX: d,j=TR[h].query(V[:,[0,2]]); m=d<dax; dax[m]=d[m]
    w=np.clip(dr/.9,0,1); w=w*w*(3-2*w)*np.clip((dax-3.7)/1.2,0,1)*np.clip((RN-dax)/4,0,1)*np.clip((1.02-nv[:,1])/.25,0,1); D=np.zeros(len(V)); 
    for a in range(0,len(V),200000): D[a:a+200000]=disp(V[a:a+200000,:3])
    out_=nv*[1,.35,1]; Q=V[:,:3]+out_*(D*w+.012)[:,None]; F=np.cross(Q[J[:,1]]-Q[J[:,0]],Q[J[:,2]]-Q[J[:,0]]); M=np.zeros_like(Q); [np.add.at(M,J[:,c],F) for c in range(3)]; M/=np.maximum(np.linalg.norm(M,axis=1),1e-9)[:,None]
    fn=F/np.maximum(np.linalg.norm(F,axis=1),1e-9)[:,None]; nm=list(mats)
    for i,n in enumerate(nm):      # sharper facets: normals half way between face and smooth
        m=src==i; g=J[m]; q_,g2=np.unique(g,return_inverse=True); uv=V[q_][:,6:8]; tn={'DET_ROCK_DARK':'K_ROCKD'}.get(n,'K_ROCKL')
        if n=='rock': uv=np.c_[Q[q_][:,0]+Q[q_][:,2],-Q[q_][:,1]]/7.
        kd.add('K_ROCK',tn,v11(Q[q_],M[q_],uv),g2.reshape(-1,3),(0,420),(1,1,0))
    # pictures: lighter, greyer
    kk=read(S32+'idrija_details.kn5'); 
    def pic(n,gain,sat,mean): im=np.asarray(Image.open(io.BytesIO(kk.tex[n][1])).convert('RGB'),float); g=im.mean(2,keepdims=True); gr=(im[...,1:2]>im[...,:1]*1.02)*.6; a=g+(im-g)*np.clip(sat+gr,0,1); a=a*mean/a.mean(); a=mean+(a-mean)*gain; return Image.fromarray(np.clip(a,0,255).astype('u1'))
    for nm_,src_,g_,s_,me in(('K_ROCKD','det_rock_dark.dds',.95,.42,104.),('K_ROCKL','det_rock_light.dds',.95,.5,124.)): im=pic(src_,g_,s_,me); t='k32_%s.dds'%nm_.lower(); TEX[t]=dds(im,'DXT1'); MT[nm_]=(nm_,'ksPerPixel',0,.15,.2,.03,10,t); im.resize((512,512)).save('scratchpad/%s.jpg'%nm_)
    kd.save('rock32.kn5','rock32'); np.save('scratchpad/rock32pts.npy',np.c_[Q,M,dax].astype('f4'))

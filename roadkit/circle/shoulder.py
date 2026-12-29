# shoulder.py : (SEC) a solid grass shoulder where the ground drops beside the asphalt and no rail stands there.  Goes into <SEC>_ground.kn5 as 1GRASS_SHO_..; can be run again.  Runs after rails.py and things.py
import os,struct; from sides import *; from v33part import ser; from knlib import st; import copy
NAME=os.environ['SEC']; P_='out/sec/%s/%s_ground.kn5'%(NAME,NAME); S0,S1=SECTIONS[NAME]; S1=min(S1,n-3)
k=read(P_,True); T,R,wt=load(S0,S1,'1GRASS_SHO'); s=np.arange(S0,S1,.5)
def drop(o): o.ch=[c for c in o.ch if not c.name.startswith('1GRASS_SHO')]; [drop(c) for c in o.ch if c.type==1]
drop(k.root); mats=[i for i,m in enumerate(k.mats) if m.name in('grass','FD_LUSH','FD_MOWN')]; src=[(o,M) for o,M,_ in walk(k.root) if o.type==2 and len(o.i) and o.name.startswith('1GRASS') and o.mat in mats]
gv=np.vstack([np.asarray(o.v)[:,[0,2]].astype(float)@np.eye(2)+M[3,[0,2]] for o,M in src]); gi=np.repeat(np.arange(len(src)),[len(o.v) for o,_ in src]); gt=cKDTree(gv); UV={}
def uv(j):      # how the picture lies on that piece of ground
    if j not in UV: o,M=src[j]; v=np.asarray(o.v).astype(float); A=np.c_[v[:,0]+M[3,0],v[:,2]+M[3,2],np.ones(len(v))]; UV[j]=np.linalg.lstsq(A,v[:,6:8],rcond=None)[0]
    return UV[j]
OO=np.array([0,.3,.7,1.1,1.5,2.,2.6,3.2,4.,5.]); TG=np.array([.015,.03,.07,.13,.35,.75,1.3,1.9,2.7,3.7]); new=[]; tot=0
for g in(-1,1):
    E,y,H,w=look(T,wt,s,g); bad=((H[:,:7]<-.32).any(1)|(H<-.45).any(1))&~w; z=np.flatnonzero(bad)
    if not len(z): continue
    for r in np.split(z,np.where(np.diff(z)>12)[0]+1):
        if len(r)<2: continue
        i=np.arange(max(r[0]-5,0),min(r[-1]+6,len(s))); si=s[i]; Ei=E[i]; yi=y[i]; Y=np.zeros((len(i),len(OO))); G=Y.copy(); hard=np.zeros(Y.shape,bool); below=hard.copy(); X=np.zeros((*Y.shape,2))
        for j,o in enumerate(OO): q=at(si,Ei+g*o); X[:,j]=q; h=T(q,yi+.6); G[:,j]=np.where(h>-1e8,h,yi+.5); rd=R(q,yi+.6); hard[:,j]=rd>yi-.25-.15*o; below[:,j]=(rd>-1e8)&(rd<yi-.6)
        Y=yi[:,None]-TG; hard[:,0]=True; lead=np.cumprod(hard,1)>0; lead[:,3:]&=False; stop=np.cumsum(hard&~lead,1)>0; low=np.cumsum(below,1)>0; low[:,:-2]|=low[:,2:]; low[:,-2]|=low[:,-1]; low[2:]|=low[:-2]; low[:-2]|=low[2:]; stop|=low; Y=np.where(lead,np.minimum(Y,G-.03),Y)      # asphalt or a kerb that reaches a little further is where the shoulder begins; never over another road, a yard or a pavement: ends before it
        fade=np.minimum(np.minimum(np.arange(len(i)),np.arange(len(i))[::-1])/4.,1)[:,None]; Y=np.where(Y>G,G+(Y-G)*fade,G)-np.where(Y>G,0,.04); Y=np.where(fade<.01,np.minimum(Y,G-.04),Y); Y=np.where(stop,np.minimum(G-.05,Y),Y); Y[:,-1]=np.minimum(Y[:,-1],G[:,-1]-.05)
        if ((Y-G).max()<.12): continue
        for a in range(0,len(i)-1,60):
            c=slice(a,min(a+61,len(i))); m_=Y[c].shape; V=np.dstack([X[c][:,:,0],Y[c],X[c][:,:,1]]); du=np.gradient(V,axis=0) if m_[0]>1 else None; dv=np.gradient(V,axis=1); N=np.cross(du,dv); N*=np.sign(N[...,1:2]); N/=np.linalg.norm(N,axis=2)[...,None]+1e-9
            ix=np.arange(m_[0]*m_[1]).reshape(m_); q=np.stack([ix[:-1,:-1],ix[1:,:-1],ix[1:,1:],ix[:-1,1:]],2).reshape(-1,4); up=((Y[c]>G[c]-.02)[:-1,:-1]|(Y[c]>G[c]-.02)[1:,:-1]|(Y[c]>G[c]-.02)[1:,1:]|(Y[c]>G[c]-.02)[:-1,1:]).ravel(); hd=(stop[c][:-1,:-1]&stop[c][1:,:-1]).ravel(); q=q[up&~hd]
            if not len(q): continue
            I=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]); F_=V.reshape(-1,3); nn=np.cross(F_[I[:,1]]-F_[I[:,0]],F_[I[:,2]]-F_[I[:,0]]); I=np.where((nn[:,1]<0)[:,None],I[:,::-1],I); I=I[np.linalg.norm(nn,axis=1)>1e-5]
            j=int(np.bincount(gi[gt.query(F_[:,[0,2]])[1]]).argmax()); t=np.c_[F_[:,[0,2]],np.ones(len(F_))]@uv(j); e=copy.copy(src[j][0]); vv=np.zeros((len(F_),11),'<f4'); vv[:,:3]=F_; vv[:,3:6]=N.reshape(-1,3); vv[:,6:8]=t; vv[:,8]=1; e.v=vv; e.i=I.astype('<u2'); e.name='1GRASS_SHO_%04d'%len(new); e.ch=[]; e.flags=(0,1,0); lo_,hi_=F_.min(0),F_.max(0); e.sphere=(*((lo_+hi_)/2),float(np.linalg.norm(hi_-lo_)/2)); new.append(e)
        tot+=len(i)*.5
k.root.ch+=new; raw=open(P_,'rb').read(6+4+(4 if k.ver>5 else 0)); open(P_+'.new','wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(x)+struct.pack('<i',len(b))+b for x,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(k.root)); read(P_+'.new',False); os.replace(P_+'.new',P_); print(NAME,'shoulder %.0f m in %d pieces'%(tot,len(new)))

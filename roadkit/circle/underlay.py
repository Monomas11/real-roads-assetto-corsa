# underlay.py : (SEC) a closed layer of ground under everything within 32 m of the road, at least 10 cm below the lowest surface, so that no crack between road, pavement, kerb, rock and ground lets the sky through.  Only seen, not solid: UL_BASE_.. in <SEC>_ground.kn5.  Runs after shoulder.py, can be run again
import os,struct,copy,glob,sys; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk; from v33part import ser; from knlib import st; from sections import SECTIONS; from scipy.ndimage import minimum_filter,distance_transform_edt,gaussian_filter
NAME=os.environ['SEC']; P_='out/sec/%s/%s_ground.kn5'%(NAME,NAME); S0,S1=SECTIONS[NAME]; S1=min(S1,n-1); C=2.; W=32.; rg=np.random.default_rng(1)
ax=XP[max(S0-4,0):S1+5]; o=np.floor((ax.min(0)-W-6)/C)*C; sh=(np.ceil((ax.max(0)+W+6-o)/C)).astype(int)+1; H=np.full(sh,1e9); near=[NAME]+[k for k,(a,b) in SECTIONS.items() if k!=NAME and a<S1+60 and b>S0-60]
F=['out/track/circle_road.kn5','out/track/circle_ground.kn5']+[f for k in near for w in('ground','near','more','special') for f in glob.glob('out/sec/%s/%s_%s.kn5'%(k,k,w))]; k=None
for f in F:
    if not os.path.exists(f): continue
    K=read(f,f==P_); k=K if f==P_ else k
    for ob,M,_ in walk(K.root):
        if ob.type!=2 or not len(ob.i) or 'WALL' in ob.name or ob.name.startswith('UL_') or not(ob.name.startswith('1') or 'WATER' in ob.name): continue
        t=(np.asarray(ob.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[np.asarray(ob.i).reshape(-1,3)]; q=t[:,:,[0,2]]; t=t[((q.max(1)>o)&(q.min(1)<o+sh*C)).all(1)]
        if not len(t): continue
        e=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); m=np.minimum(np.ceil(abs(e[:,1])/2*2.).astype(int)+1,4000); i=np.repeat(np.arange(len(t)),m); u,w=rg.random((2,len(i))); z=u+w>1; u[z]=1-u[z]; w[z]=1-w[z]; p=np.vstack([t.reshape(-1,3),t[i,0]+(t[i,1]-t[i,0])*u[:,None]+(t[i,2]-t[i,0])*w[:,None]]); c=np.floor((p[:,[0,2]]-o)/C).astype(int); g=((c>=0)&(c<sh)).all(1); np.minimum.at(H,(c[g,0],c[g,1]),p[g,1])
gap=H>1e8; ii=distance_transform_edt(gap,return_distances=False,return_indices=True); G=np.where(gap,H[ii[0],ii[1]],H)      # cells without any ground: from the nearest ones, evened out
for _ in range(60): g_=np.pad(G,1,mode='edge'); G=np.where(gap,(g_[:-2,1:-1]+g_[2:,1:-1]+g_[1:-1,:-2]+g_[1:-1,2:])/4,H)      # no wrap round the edge of the net
B=minimum_filter(np.where(gap,G,H),3); N=np.full(np.array(sh)+1,1e9)      # corner of the net: the lowest of the cells around it and their neighbours
for a in(0,1):
    for b in(0,1): N[a:a+sh[0],b:b+sh[1]]=np.minimum(N[a:a+sh[0],b:b+sh[1]],B)
N-=.10; X,Z=np.meshgrid(o[0]+np.arange(sh[0]+1)*C,o[1]+np.arange(sh[1]+1)*C,indexing='ij'); d,j=tr.query(np.c_[(X[:-1,:-1]+C/2).ravel(),(Z[:-1,:-1]+C/2).ravel()],distance_upper_bound=W); use=(np.isfinite(d)&(j>=S0)&(j<S1)).reshape(sh)&(distance_transform_edt(gap)<=4)      # not where the other road's ground lies
def drop(q): q.ch=[c for c in q.ch if not c.name.startswith('UL_BASE')]; [drop(c) for c in q.ch if c.type==1]
drop(k.root); mt=next((i for x in('FF_FLOOR','FD_LUSH','grass') for i,m in enumerate(k.mats) if m.name==x),None); src=next(q for q,_,_ in walk(k.root) if q.type==2 and q.mat==mt and len(q.i)); gx,gz=np.gradient(N,C); new=[]; idx=np.argwhere(use); at_=j.reshape(sh)[use]
for a in range(S0,S1,100):
    q=idx[(at_>=a)&(at_<a+100)]
    if not len(q): continue
    co=np.stack([q,q+[1,0],q+[1,1],q+[0,1]],1).reshape(-1,2); u,inv=np.unique(co[:,0]*(sh[1]+2)+co[:,1],return_inverse=True); inv=inv.ravel().reshape(-1,4); x,z=u//(sh[1]+2),u%(sh[1]+2); v=np.zeros((len(u),11),'<f4'); v[:,0]=X[x,z]; v[:,1]=N[x,z]; v[:,2]=Z[x,z]; nn=np.c_[-gx[x,z],np.ones(len(u)),-gz[x,z]]; v[:,3:6]=nn/np.linalg.norm(nn,axis=1)[:,None]; v[:,6]=v[:,0]*.09; v[:,7]=v[:,2]*.09; v[:,8]=1
    I=np.vstack([inv[:,[0,2,1]],inv[:,[0,3,2]]]); assert len(u)<65000; f_=v[I][:,:,:3]; s_=np.cross(f_[:,1]-f_[:,0],f_[:,2]-f_[:,0])[:,1]; I=np.where((s_<0)[:,None],I[:,::-1],I); e=copy.copy(src); e.v=v; e.i=I.astype('<u2'); e.mat=mt; e.name='UL_BASE_%04d'%len(new); e.ch=[]; e.flags=(0,1,0); e.lod=(0.,400.); l_,h_=v[:,:3].min(0),v[:,:3].max(0); e.sphere=(*((l_+h_)/2),float(np.linalg.norm(h_-l_)/2)); new.append(e)
k.root.ch+=new; raw=open(P_,'rb').read(6+4+(4 if k.ver>5 else 0)); open(P_+'.new','wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(x)+struct.pack('<i',len(b))+b for x,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(k.root)); read(P_+'.new',False); os.replace(P_+'.new',P_); print(NAME,'layer',len(new),'pieces, triangles',sum(len(e.i) for e in new),'MB %.1f'%(sum(len(e.v)*44+e.i.size*2 for e in new)/1e6))

# shared: collect mesh pieces per (name, material, lod, flags, cell) and write a kn5
import struct,numpy as np; from collections import defaultdict; from knlib import st,mat,dds; from kn5full import read
class Kn:
    def __init__(s,cell=90): s.d=defaultdict(lambda:[[],[],0]); s.cell=cell
    def add(s,name,m,v,i,lod=(0,0),fl=(0,1,0)):       # v: n x 11, split into map cells by triangle centre
        v=np.asarray(v,'f4'); i=np.asarray(i,int).reshape(-1,3); c=np.floor(v[i][:,:,[0,2]].mean(1)/s.cell).astype(int); key=c[:,0]*100000+c[:,1]
        for q in np.unique(key):
            f=i[key==q]; w,inv=np.unique(f,return_inverse=True); e=s.d[name,m,lod,fl,int(q)]; e[0].append(v[w]); e[1].append(inv.reshape(-1,3)+e[2]); e[2]+=len(w)
    def write(s,path,root,TEX,MT):
        nodes=[]; MN=[m[0] for m in MT]; nt=0; cnt=defaultdict(int)
        for (name,m,lod,fl,q),(V,F,_) in sorted(s.d.items()):
            V=np.vstack(V); F=np.vstack(F); assert np.isfinite(V).all(),name; at=0
            while at<len(F):
                e=min(len(F),at+60000)
                while len(np.unique(F[at:e]))>65000: e=at+(e-at)*3//4
                w,inv=np.unique(F[at:e],return_inverse=True); v=V[w].astype('<f4'); f=inv.reshape(-1,3).astype('<u2'); at=e; cc=(v[:,:3].min(0)+v[:,:3].max(0))/2; rr=np.linalg.norm(v[:,:3]-cc,axis=1).max(); nt+=len(f); cnt[name]+=len(f)
                nodes.append(struct.pack('<i',2)+st('%s_%04d'%(name,len(nodes)))+struct.pack('<ib',0,1)+struct.pack('<3b',*fl)+struct.pack('<i',len(v))+v.tobytes()+struct.pack('<i',f.size)+f.tobytes()+struct.pack('<2i2f4fb',MN.index(m),0,*lod,*cc,rr,fl[1]))
        for q_,xyz in getattr(s,'extra',[]):
            m_=np.eye(4); m_[3,:3]=xyz; nodes.append(struct.pack('<i',1)+st(q_)+struct.pack('<ib',0,1)+m_.astype('<f4').tobytes())
        rt=struct.pack('<i',1)+st(root)+struct.pack('<ib',len(nodes),1)+np.eye(4).astype('<f4').tobytes()+b''.join(nodes)
        data=b'sc6969'+struct.pack('<2i',5,len(TEX))+b''.join(struct.pack('<i',1)+st(q)+struct.pack('<i',len(t))+t for q,t in TEX.items())+struct.pack('<i',len(MT))+b''.join(mat(*m) for m in MT)+rt
        open(path,'wb').write(data); read(path); print(path,'MB %.1f meshes %d triangles %d'%(len(data)/1e6,len(nodes),nt),dict(cnt))
def v11(p,nn,uv):
    nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); t=np.cross(nn,[0,1,.013]); t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9); return np.c_[p,nn,uv,t]
def subdiv(tri,edge):    # tri m x 3 x k -> finer triangles, similar size everywhere (per-triangle split count)
    out=[]; L=np.max([np.linalg.norm(tri[:,a,:3]-tri[:,b,:3],axis=1) for a,b in((0,1),(1,2),(2,0))],0); N=np.clip(np.ceil(L/edge),1,16).astype(int); src=[]
    for n in np.unique(N):
        w=np.where(N==n)[0]; T=tri[w]; B=[]
        for a in range(n):
            for b in range(n-a):
                p=lambda i,j:(1-(i+j)/n,i/n,j/n); B.append([p(a,b),p(a+1,b),p(a,b+1)])
                if a+b<n-1: B.append([p(a+1,b),p(a+1,b+1),p(a,b+1)])
        B=np.array(B); out.append(np.einsum('tcv,mvk->mtck',B,T).reshape(-1,3,tri.shape[2])); src.append(np.repeat(w,len(B)))
    return np.vstack(out),np.concatenate(src)
def weld(t):             # m x 3 x k -> verts, index
    X=t.reshape(-1,t.shape[2]); _,u,inv=np.unique(np.round(X[:,:8],3),axis=0,return_index=True,return_inverse=True); return X[u],inv.reshape(-1,3)
def noise3(p,scale,seed):   # smooth value noise in 3D
    r=np.random.default_rng(seed); G=r.uniform(-1,1,(32,32,32)); q=p/scale; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o=o+G[(i[:,0]+a)%32,(i[:,1]+b)%32,(i[:,2]+c)%32]*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return o

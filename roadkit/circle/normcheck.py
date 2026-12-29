# normcheck.py : surfaces of the built track that would shine wrongly: normals that are zero, not length 1 or pointing down on ground/road, broken texture coordinates and tangents
import sys,glob,os; sys.path.insert(0,'circle'); from world import *; from kn5full import read,walk
for f in sorted(glob.glob('out/track/*.kn5')):
    k=read(f,False); T={}
    for o,_,_ in walk(k.root):
        if o.type!=2 or not len(o.i): continue
        v=o.v.astype(float); N=v[:,3:6]; L=np.linalg.norm(N,axis=1); fl=o.name.startswith(('1ROAD','1GRASS','1GRAVEL','1KERB')); tl=np.linalg.norm(v[:,8:11],axis=1)
        t=v[o.i]; fn=np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3])[:,1]
        c=dict(bad_length=(abs(L-1)>.05).sum(),down=(N[:,1]<.05).sum() if fl else 0,face_down=(fn<-1e-3).sum() if fl else 0,no_tangent=(tl<.5).sum(),bad_uv=(~np.isfinite(v[:,6:8])).any(1).sum())
        for a,b in c.items():
            if b: T.setdefault((a,k.mats[o.mat].name),[]).append((int(b),o.name,v[:,:3].mean(0)))
    for (a,m),z in T.items():
        P_=np.array([x[2] for x in z]); s_=proj(P_[:,[0,2]],400)[0]/1000; print(os.path.basename(f),a,m,'meshes',len(z),'points',sum(x[0] for x in z),'km',sorted(set(np.round(s_,1).tolist()))[:12],z[0][1])

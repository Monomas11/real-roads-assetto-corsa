# overlap.py : finds anything of a section (gravel, patches, pavements) lying over the asphalt inside the road edges.  python circle/overlap.py c058 [c060 ..]
import sys; sys.path.insert(0,'circle')
from world import *; from kn5full import read,walk; import glob,os
for S in sys.argv[1:]:
    fs=glob.glob('out/sec/%s/*.kn5'%S)
    for f in fs:
        if any(k in f for k in('trees','wear','signs','grass','plants','far')): continue
        T={}
        for o,_,_ in walk(read(f,False).root):
            if o.type!=2: continue
            t=o.v[o.i][:,:,:3]; N=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(N,axis=1)+1e-9; m=(abs(N[:,1])/a>.8)&(a>.04)
            if m.any(): T.setdefault(o.name.rstrip('0123456789_'),[]).append(t[m])
        for k,t in T.items():
            t=np.vstack(t); P=np.vstack([t.mean(1),(t[:,0]+t.mean(1))/2,(t[:,1]+t.mean(1))/2,(t[:,2]+t.mean(1))/2]).astype(float); s,l,d=proj(P[:,[0,2]],4); i=np.clip(s.astype(int),0,len(lo)-1); ins=np.minimum(l-lo[i],hi[i]-l); b=(ins>.35)&(abs(P[:,1]-roady(s,l))<.35)&(P[:,1]>roady(s,l)+.004)
            if b.sum(): c=np.unique((s[b]/10).astype(int))/100.; print(S,os.path.basename(f),k,'pieces',int(b.sum()),'deepest %.1f m'%ins[b].max(),'km',c[:14].tolist(),'...' if len(c)>14 else '')

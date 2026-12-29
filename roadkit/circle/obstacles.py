# obstacles.py [SECTION ..] : anything that stands inside a driving lane between 5 cm and 2.6 m above the road
import sys,glob,os,re; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree
def job(a):
    F=a; import warnings; warnings.filterwarnings('ignore'); from kn5full import read,walk; from world import proj,it,lo,hi,roady; from world import n as N_; o_=[]
    for p in F:
        k=read(p,False)
        for o,M,_ in walk(k.root):
            n=o.name
            if o.type!=2 or not len(o.i) or re.search('^1ROAD|PAINT|LINE|DECAL|WEAR|EDGE|TONE|CRACK|WIRE|SKID|LID|PATCH|^1GRASS|^1GRAVEL|SHOULDER|XR_|RS_EDGE|DET_ROAD',n): continue
            V=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; t=V[np.asarray(o.i).reshape(-1,3)]; e=np.linalg.norm(t-t[:,[1,2,0]],axis=2).max(1)
            t=t[e<30]
            if not len(t): continue
            c=np.vstack([t.mean(1),t.reshape(-1,3),((t+t[:,[1,2,0]])/2).reshape(-1,3)]); q=c[:,[0,2]]
            s,l,d=proj(q,1); m=(l>it(lo,s)+.45)&(l<it(hi,s)-.45)&(d<7)&(s>1)&(s<N_-1); y=roady(s,l); m&=(c[:,1]>y+.05)&(c[:,1]<y+2.6)
            if m.any():
                for b in np.unique((s[m]//10).astype(int)): z=(s[m]//10).astype(int)==b; o_.append((round(float(s[m][z].mean())),round(float(np.median(l[m][z])),1),int(z.sum()),n,os.path.basename(p)))
    return o_
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS
    J=[[p for p in glob.glob('out/sec/%s/%s_*.kn5'%(k,k)) if not re.search('hills|_far|wear|paint',p)] for k in(sys.argv[1:] or SECTIONS)]
    with ProcessPoolExecutor(int(os.environ.get('WORK',6))) as ex: O=sorted(sum(ex.map(job,J),[]))
    print('places with something in a lane',len(O)); [print(*x) for x in O]

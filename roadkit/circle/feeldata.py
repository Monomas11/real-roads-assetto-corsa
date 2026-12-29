# feeldata.py : step 1 of the driving feel: reads the joined track (out/idrija_circle) once and keeps what feel.py needs -> out/feel/*.npz
#   roads.npz: middle line, edges, bridges of all four roads (circle, the finished piece from v33, Osojnica, Dole);  tri.npz: triangles near them by kind (solid road, ground, cracks, lines, lids, gutters ..)
import sys,os,glob,re,subprocess,collections; sys.path[:0]=['circle','scripts']; import numpy as np
from concurrent.futures import ProcessPoolExecutor
KIT=os.path.exists('road.json'); F='out/track/' if KIT else 'out/idrija_circle/'; O='out/feel/'; os.makedirs(O,exist_ok=True)
KIND=[('drain','^KT_DRAIN'),('lid','^KT_LID|^X_LIDS'),('web','^XR_CRACK_W'),('long','^XR_CRACK_L'),('crack','^XR_CRACK|^DET_ROADWEAR'),('patch','^RS_PATCH'),('leaf','^XR_LEAVES'),('spill','^XR_SPILL|^BL_SPILL'),('rag','^XR_EDGE|^RS_EDGE'),('gravel','^XR_GRAVEL|^XR_SHOULDER'),('tone','^XR_TONE'),
      ('pave','^1ROAD_KTPAVE|^1ROAD_C0W|^1KERB'),('road','^1ROAD'),('sgrav','^1GRAVEL'),('grass','^1GRASS|^1ROCK'),('bridge','^BRIDGE|BRIDGE_SIDE|1ROAD_BSIDE'),('line','LINE|PAINT|MARK')]
def grab(f):
    from kn5full import read,walk; from scipy.spatial import cKDTree
    z=np.load(O+'roads.npz'); tr=cKDTree(np.vstack([z[k][::3] for k in z.files if k.startswith('P_')])); out=collections.defaultdict(list); k=read(f,False); names=collections.Counter()
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i): continue
        g=next((a for a,b in KIND if re.search(b,o.name)),None)
        if g is None: continue
        mt=k.mats[o.mat].name; X=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; T=X[np.asarray(o.i).reshape(-1,3)]
        a,b=T[...,[0,2]].min((0,1)),T[...,[0,2]].max((0,1))
        r=12 if g!='grass' else 9; m=tr.query(T[...,[0,2]].mean(1),distance_upper_bound=r+ (25 if g in('road','grass') else 3))[0]<1e9
        if not m.any(): continue
        if g in('drain','lid'): n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); m&=abs(n[:,1])>.7*np.linalg.norm(n,axis=1)
        if g=='crack': uv=np.asarray(o.v)[:,6:8].astype(float)[np.asarray(o.i).reshape(-1,3)].mean(1); out['crackuv'].append(uv[m].astype('f4'))
        out[g].append(T[m]); names[g,re.sub(r'[_\d]+$','',o.name),mt]+=int(m.sum())
        if g=='road': out['roadmat'].append(np.full(int(m.sum()),hash_(mt)))
    return {a:np.concatenate(b) for a,b in out.items()},names
MAT={}
def hash_(m): import zlib; return zlib.crc32(m.encode())&0x7fffffff
ONE='''
import sys; sys.path[:0]=['circle','scripts']
from world import *
np.savez(sys.argv[1],P=XP,rt=rt,lo=lo,hi=hi,br=BR,ry=RY,cf=CF,mid=MID)
'''
def main():
    env=dict(os.environ); R={}; ps=[]
    for nm,d in(('c','.'),('o','../idrija_road_osojnica'),('d','../idrija_road_dole'))[:1 if KIT else 3]: p=os.path.abspath(O+'w_%s.npz'%nm); ps.append((nm,p,subprocess.Popen([sys.executable,'-W','ignore','-c',ONE,p],cwd=d,env=env)))
    for nm,p,q in ps: assert q.wait()==0,nm; z=np.load(p); R.update({k+'_'+nm:z[k] for k in z.files})
    v=None if KIT else np.load('data/v33.npz')
    for nm,k in(() if KIT else (('vi','idrija'),('vk','kalce'))):      # the finished piece: only its line is known, the edges are measured in feel.py
        q=v[k].astype(float); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; t=np.arange(0,L[-1],1.); P=np.c_[np.interp(t,L,q[:,0]),np.interp(t,L,q[:,1])]; g=np.gradient(P,axis=0); g/=np.linalg.norm(g,axis=1)[:,None]; R['P_'+nm]=P; R['rt_'+nm]=np.c_[-g[:,1],g[:,0]]
    np.savez(O+'roads.npz',**R); A=collections.defaultdict(list); C=collections.Counter()
    with ProcessPoolExecutor(int(os.environ.get('WORK','6'))) as e:
        for a,c in e.map(grab,sorted([f for f in glob.glob(F+'*.kn5') if 'feel_' not in f],key=os.path.getsize,reverse=True)): [A[k].append(x) for k,x in a.items()]; C.update(c)
    np.savez(O+'tri.npz',**{k:np.concatenate(x) for k,x in A.items()})
    for k in R:
        if k.startswith('P_'): print(k,len(R[k]))
    print({k:sum(map(len,x)) for k,x in A.items()}); [print(n,*k) for k,n in C.most_common() if k[0] in('line','lid','bridge','crack','road','drain')]
if __name__=='__main__': main()

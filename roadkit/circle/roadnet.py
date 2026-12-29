# roadnet.py [dry] : a second, only visible layer of the lanes 2 cm under the asphalt.  Now and then the game leaves out one piece of road (seen at Dole km 2.0-2.1: files, spheres and cache were right, and the next start drew it again), then one looked through a hole at the hill.
# This layer is cut at other places than the road (pieces of 60 m along the axis), stands in other files and comes in through stream.lua instead of the track files, so both never fail together.  Same material, same picture position: never to be told apart.
# Runs after mouthblend.py, before layouts.py -> c000_net, c100_net, c200_net.kn5 (road kit: c000_net.kn5)
import sys,os,glob,re,struct,collections; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree; from kn5full import read,walk; from knlib import st; from streamlib import head,root; from feellib import Road,F,KIT,Z
DRY='dry' in sys.argv; DOWN=.02; L=60; LOD=300.; NAME=re.compile('^1ROAD(?!_KTPAVE|_C0W|_BSIDE)'); TAR=re.compile('asphalt|(KT|JN|ID|VG)_ASPH|X_TAR'); OUT={'c000':['c'],'c100':['o'],'c200':['d']} if KIT else {'c000':['c','vi','vk'],'c100':['o'],'c200':['d']}
SRC=[f for f in sorted(glob.glob(F+'*.kn5')) if not re.search('feel_|start_|_net|_blend|_far|_hills|_houses|_trees|_grass|_under|_wear|_rock|_paint',f)]
def make(nm):
    P=[];S=[];W=[]; n0=0
    for k in OUT[nm]:
        if 'P_'+k in Z.files: r=Road(k); lo,hi=(r.lo,r.hi) if r.lo is not None else (np.full(r.n,-3.5),np.full(r.n,3.5)); P.append(r.P); S.append(np.arange(r.n)+n0); W.append(np.maximum(-lo,hi)+.6); n0+=(r.n//L+2)*L
    if not P: return
    P,S,W=map(np.concatenate,(P,S,W)); t=cKDTree(P); B=collections.defaultdict(list); ML={}; TX={}; near=np.zeros(n0//10+1,bool)
    for f in SRC:
        k=read(f)
        for o,M,_ in walk(k.root):
            if o.type!=2 or not len(o.i) or not o.rend or not NAME.match(o.name): continue
            v=np.asarray(o.v,float); w=(np.c_[v[:,:3],np.ones(len(v))]@M)[:,:3]; I=np.asarray(o.i).reshape(-1,3); c=w[I].mean(1); d,i=t.query(c[:,[0,2]],distance_upper_bound=12.); ok=np.isfinite(d); ok[ok]&=d[ok]<W[i[ok]]
            if not ok.any(): continue
            m=k.mats[o.mat]
            if m.blend or m.atest or not TAR.match(m.name): continue
            if m.name not in ML: ML[m.name]=m.raw; [TX.__setitem__(x,k.tex[x]) for x in m.samp.values() if x in k.tex]
            assert ML[m.name][:40]==m.raw[:40]; s=S[i[ok]]; near[s//10]=True; g=np.c_[w,v[:,3:]]; g[:,1]-=DOWN
            for q in np.unique((s+L//2)//L): B[m.name,int(q)].append(g[I[ok][(s+L//2)//L==q]].reshape(-1,g.shape[1]))
    MESH=[]; NM={x:j for j,x in enumerate(ML)}; nt=0
    for (m,q),V in sorted(B.items()):
        V=np.concatenate(V)
        for a in range(0,len(V),60000):
            U,w=np.unique(V[a:a+60000].astype('<f4'),axis=0,return_inverse=True); w=np.ravel(w); c=(U[:,:3].min(0)+U[:,:3].max(0))/2; nt+=len(w)//3
            MESH.append(struct.pack('<i',2)+st('XN_ROAD_%04d'%len(MESH))+struct.pack('<ib',0,1)+struct.pack('<3b',0,1,0)+struct.pack('<i',len(U))+U.tobytes()+struct.pack('<i',len(w))+w.astype('<u2').tobytes()+struct.pack('<2i2f4fb',NM[m],0,0.,LOD,*map(float,c),float(np.linalg.norm(U[:,:3]-c,axis=1).max()),1))
    out=('out/feel/' if DRY else F)+nm+'_net.kn5'; open(out,'wb').write(head(5,list(TX.items()),list(ML.values()))+root(nm+'_net',len(MESH))+b''.join(MESH)); read(out,False); u=np.unique(S//10); miss=u[~near[u]]*10; print(nm,'second layer: pieces',len(MESH),'triangles',nt,'materials',list(ML),'| tens of metres without it',len(miss),miss[:20].tolist(),flush=True)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(make,OUT))

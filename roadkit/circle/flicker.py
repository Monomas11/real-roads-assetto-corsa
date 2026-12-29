# flicker.py [folder] : two surfaces at the same height flicker.  Looks at every ground triangle of all sections, the base ground and the roads: is there asphalt (roads, yards, pavements) within 1.5 cm at its middle?  Prints m2 by file and where.  With the word fix: takes the ground away where asphalt covers it completely (triangles are halved down to 25 cm at the border of the asphalt, so no gap opens)
import sys,os,glob,re; sys.path[:0]=['circle','scripts']; import numpy as np; from concurrent.futures import ProcessPoolExecutor
FIX='fix' in sys.argv; O=([a for a in sys.argv[1:] if a!='fix']+['out/idrija_circle'])[0].rstrip('/')+'/'; G=re.compile('^1(GRASS|ROCK)|^UL_|GRSKIN'); A=re.compile('^1ROAD|^1GRAVEL')
def grab(f):
    from kn5full import read,walk; g,a,n=[],[],[]
    for o,M,_ in walk(read(f,False).root):
        if o.type!=2 or not len(o.i) or o.lod[0]>5: continue
        k=G.match(o.name) and 1 or A.match(o.name) and 2
        if k: T=((np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3])[np.asarray(o.i).reshape(-1,3)]; (g if k==1 else a).append(T); k==1 and n.append(np.full(len(T),re.sub(r'_\d+$','',o.name),dtype='U24'))
    z=lambda L:np.vstack(L) if L else np.zeros((0,3,3)); return os.path.basename(f),z(g),z(a),np.concatenate(n) if n else np.zeros(0,'U24')
def fix(a):
    from kn5full import read,walk; from roadclear import split,put,save; from feellib import top; f,T,C=a; from scipy.spatial import cKDTree; t=cKDTree(C); k=read(O+f); n=0; ar=0.
    for o,M,_ in list(walk(k.root)):
        if o.type!=2 or not len(o.i) or o.lod[0]>5 or not G.match(o.name): continue
        M=np.asarray(M,float); v=np.asarray(o.v,float); I=np.asarray(o.i).reshape(-1,3); w=(np.c_[v[:,:3],np.ones(len(v))]@M)[:,:3]; d,_i=t.query(w[I].mean(1)); bad=d<.01
        if not bad.any(): continue
        def test(V,c,r):
            q=(np.c_[V[:,:,:3].reshape(-1,3),np.ones(len(V)*3)]@M)[:,:3].reshape(-1,3,3); m=q.mean(1,keepdims=True); q=np.concatenate([q*.98+m*.02,(q+np.roll(q,-1,1))/2,m],1).reshape(-1,3); y,_=top(T,q[:,[0,2]],q[:,1]+.015); h=(abs(y-q[:,1])<.015).reshape(-1,7); return np.where(h.all(1),1,np.where(h.any(1)&(r>0),-1,0))
        g=split(v[I[bad]],test,.25); keep=np.asarray(g[0] if isinstance(g,tuple) else g); put(o,keep.reshape(-1,3,v.shape[1]),bad); n+=int(bad.sum())
    if n: save(O+f,k)
    return f,n
if __name__=='__main__':
    from feellib import top; F=[f for f in glob.glob(O+'*.kn5') if re.search('ground|road|v33_|near|more|slope|rock',f) and 'feel_' not in f]
    with ProcessPoolExecutor(int(os.environ.get('WORK','5'))) as ex: R=list(ex.map(grab,sorted(F,key=os.path.getsize,reverse=True)))
    T=np.vstack([r[2] for r in R]); r0=np.ptp(T[:,:,[0,2]],axis=1).max(1); T=T[r0<120]; tot=0; P=[]; JOB=[]
    for f,g,_,n in R:
        if not len(g): continue
        c=g.mean(1); ar=abs(np.cross((g[:,1]-g[:,0])[:,[0,2]],(g[:,2]-g[:,0])[:,[0,2]]))/2; lo,hi=c.min(0)-1,c.max(0)+1; m=((T.max(1)>lo)&(T.min(1)<hi)).all(1); hit=np.zeros(len(c),bool)
        if m.any(): y,_i=top(T[m],c[:,[0,2]],c[:,1]+.015); hit=abs(y-c[:,1])<.015
        a=ar[hit].sum(); tot+=a
        if a>1: k,i=np.unique(n[hit],return_inverse=True); print('%-22s %8.0f m2 '%(f,a),dict(zip(k.tolist(),np.bincount(i,ar[hit]).round().astype(int).tolist()))); P.append(np.c_[c[hit],ar[hit]]); lo,hi=c[hit].min(0)-60,c[hit].max(0)+60; q=((T.max(1)>lo)&(T.min(1)<hi)).all(1); JOB.append((f,T[q],c[hit]))
    print('together %.0f m2'%tot); np.save('out/flicker.npy',np.vstack(P) if P else np.zeros((0,4)))
    if FIX:
        with ProcessPoolExecutor(int(os.environ.get('WORK','5'))) as ex: print('ground under asphalt taken away (triangles touched)',dict(ex.map(fix,JOB)))

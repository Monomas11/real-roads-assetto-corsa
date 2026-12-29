# oneground.py : the base ground of the joined roads (c100_mground, c200_mground) loses everything that a finished section brings itself.  Two grounds in the same place flicker, seen most on rock.  Runs after join.py, may run again
# In the circle build.py does this; the road folders were built before their sections lay in out/idrija_circle, so nothing was left out there.
import sys,os,re,glob,struct; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree; from concurrent.futures import ProcessPoolExecutor; from kn5full import read,walk; from v33part import ser; from knlib import st
O='out/idrija_circle/'; G=re.compile('^1(GRASS|ROCK|GRAVEL)'); Y=re.compile('^1(GRASS|ROCK|GRAVEL|ROAD_SY)')      # Y: with the paved yards of the sections: grass at the same height below them flickered through
def tris(o,M): return ((np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3])[np.asarray(o.i).reshape(-1,3)]
def base(f): return np.vstack([tris(o,M) for o,M,_ in walk(read(f).root) if o.type==2 and len(o.i) and G.match(o.name)])
def over(a):      # for the middles q of the base triangles: height difference to the nearest section surface there (99 = none)
    f,q=a; t=cKDTree(q[:,[0,2]]); D=np.full(len(q),99.)
    for o,M,_ in walk(read(f,False).root):
        if o.type!=2 or not len(o.i) or not Y.match(o.name): continue
        T=tris(o,M); c=T[:,:,[0,2]].mean(1); r=np.linalg.norm(T[:,:,[0,2]]-c[:,None],axis=2).max(1); j=t.query_ball_point(c,r); n=np.array([len(x) for x in j])
        if not n.sum(): continue
        i=np.repeat(np.arange(len(T)),n); k=np.concatenate([x for x in j if x]).astype(int); A,B,C=T[i,0],T[i,1],T[i,2]; p=q[k][:,[0,2]]; e=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]); e=np.where(abs(e)<1e-9,np.nan,e)
        u=((B[:,2]-C[:,2])*(p[:,0]-C[:,0])+(C[:,0]-B[:,0])*(p[:,1]-C[:,2]))/e; v=((C[:,2]-A[:,2])*(p[:,0]-C[:,0])+(A[:,0]-C[:,0])*(p[:,1]-C[:,2]))/e; m=(u>=-1e-3)&(v>=-1e-3)&(u+v<=1.001); h=abs(u*A[:,1]+v*B[:,1]+(1-u-v)*C[:,1]-q[k,1]); np.minimum.at(D,k[m],h[m])
    return D
if __name__=='__main__':
    with ProcessPoolExecutor(int(os.environ.get('WORK','6'))) as ex:
        for b in('c1','c2'):
            f=O+b+'00_mground.kn5'
            if not os.path.exists(f): continue
            T=base(f); q=T.mean(1); D=np.min(list(ex.map(over,[(g,q) for g in sorted(glob.glob(O+b+'??_ground.kn5'))])),axis=0); dup=D<.6; ar=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; print(b,'triangles',len(T),'of them also in a section',int(dup.sum()),'| same height within 2 cm',int((D<.02).sum()),', to 60 cm',int((dup&(D>=.02)).sum()),'| kept m2 %.0f of %.0f'%(ar[~dup].sum(),ar.sum()))
            if '-n' in sys.argv: np.savez('scratchpad/%s_dup.npz'%b,q=q,D=D,ar=ar); continue
            k=read(f); a=0
            for o,M,_ in list(walk(k.root)):
                if o.type!=2 or not len(o.i) or not G.match(o.name): continue
                I=np.asarray(o.i).reshape(-1,3); x=dup[a:a+len(I)]; a+=len(I); I=I[~x]
                if not len(I): o.dead=1; continue
                if x.any(): u,inv=np.unique(I,return_inverse=True); o.v=np.asarray(o.v)[u]; o.i=inv.reshape(-1,3).astype('<u2'); p=np.asarray(o.v)[:,:3]; m=(p.min(0)+p.max(0))/2; o.sphere=(*map(float,m),float(np.linalg.norm(p-m,axis=1).max()))
            def go(o): o.ch=[go(c) for c in o.ch if not hasattr(c,'dead')]; return o
            raw=open(f,'rb').read(6+4+(4 if k.ver>5 else 0)); open(f+'.new','wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a_)+st(x)+struct.pack('<i',len(y))+y for x,(a_,y) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(go(k.root))); read(f+'.new',False); os.replace(f+'.new',f)      # a new file: the road folder's own one stays as it is

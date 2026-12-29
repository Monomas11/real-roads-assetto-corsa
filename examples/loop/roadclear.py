# roadclear.py [-n] : no ground may hang over a road.  Runs after join.py and oneground.py, may run again.  -n = only count
# 1. Ground of an extra road goes where the circle is nearer and has ground of its own.  join.py decides by whole triangles and leaves far ground alone; far triangles are up to 900 m long and lay right across the circle (km 55 to 56.6, Dole).  Here they are split at the border first.
# 2. Whatever ground is still over a lane (of the circle, v33 or an extra road) is cut out there, whoever made it.  oversheet.py measures afterwards.
import sys,os,glob,re,struct; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree; from concurrent.futures import ProcessPoolExecutor; from kn5full import read,walk; from v33part import ser; from knlib import st; from join import roads
from oversheet import pts,over,ISGROUND
O='out/idrija_circle/'; DRY='-n' in sys.argv; FINE=2.5; BAND=20.      # over the last 20 m before the border the far ground runs down under the circle's ground, no ledge
def split(V,test,fine=FINE):      # V: triangles x 3 x columns. test(middle,radius) -> 1 goes, 0 stays, -1 not decided: halved at the longest side
    keep=[]; gone=[]
    while len(V):
        q=V[:,:,[0,2]]; c=q.mean(1); r=np.linalg.norm(q-c[:,None],axis=2).max(1); L=np.linalg.norm(q-np.roll(q,-1,1),axis=2); d=test(V,c,r); small=L.max(1)<fine; d=np.where((d<0)&small,test(V,c,r*0),d); keep.append(V[d==0]); gone.append(V[d==1]); V,L=V[d<0],L[d<0]
        if not len(V): break
        k=L.argmax(1); i=np.arange(len(V)); a,b,e=V[i,k],V[i,(k+1)%3],V[i,(k+2)%3]; m=(a+b)/2; V=np.concatenate([np.stack([a,m,e],1),np.stack([m,b,e],1)])
    return np.concatenate(keep) if keep else V,np.concatenate(gone) if gone else V
def gtri(f,pat='1(GRASS|ROCK|GRAVEL|ROAD)'):
    T=[(np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3][np.asarray(o.i).reshape(-1,3)].astype('f4') for o,M,_ in walk(read(f,False).root) if o.type==2 and len(o.i) and o.lod[0]<5 and re.match(pat,o.name)]; return np.vstack(T) if T else np.zeros((0,3,3),'f4')
def circleground(ex): return np.vstack(list(ex.map(gtri,sorted(glob.glob(O+'c0*_ground.kn5'))+[O+'circle_ground.kn5',O+'circle_road.kn5']+sorted(glob.glob(O+'v33_*.kn5')))))
def cover(T,q,cap=None):      # highest surface of the triangles T at the points q (below cap), triangles of any size (posts.Top leaves out those over 80 m)
    o=np.full(len(q),-1e9)
    if not len(q) or not len(T): return o
    t=cKDTree(q); c=T[:,:,[0,2]].mean(1); r=np.linalg.norm(T[:,:,[0,2]]-c[:,None],axis=2).max(1); lo_,hi_=q.min(0),q.max(0); m=((c+r[:,None]>lo_)&(c-r[:,None]<hi_)).all(1); T,c,r=T[m],c[m],r[m]
    for a in range(0,len(T),20000):
        X=T[a:a+20000]; n=t.query_ball_point(c[a:a+20000],r[a:a+20000],return_length=True); g=n>0
        if not g.any(): continue
        X=X[g]; j=np.concatenate(list(t.query_ball_point(c[a:a+20000][g],r[a:a+20000][g]))).astype(int); i=np.repeat(np.arange(len(X)),n[g]); A,B,D=X[i,0],X[i,1],X[i,2]; x=q[j]; e=(B[:,2]-D[:,2])*(A[:,0]-D[:,0])+(D[:,0]-B[:,0])*(A[:,2]-D[:,2]); e=np.where(abs(e)<1e-9,np.nan,e); u=((B[:,2]-D[:,2])*(x[:,0]-D[:,0])+(D[:,0]-B[:,0])*(x[:,1]-D[:,2]))/e; v=((D[:,2]-A[:,2])*(x[:,0]-D[:,0])+(A[:,0]-D[:,0])*(x[:,1]-D[:,2]))/e; z=(u>-1e-3)&(v>-1e-3)&(u+v<1.001); y=u*A[:,1]+v*B[:,1]+(1-u-v)*D[:,1]; z&=True if cap is None else y<cap[j]; np.maximum.at(o,j[z],y[z])
    return o
def save(f,k):
    def go(o): o.ch=[go(c) for c in o.ch if not hasattr(c,'dead')]; return o
    raw=open(f,'rb').read(6+4+(4 if k.ver>5 else 0)); open(f+'.new','wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(x)+struct.pack('<i',len(y))+y for x,(a,y) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(go(k.root))); read(f+'.new',False); os.replace(f+'.new',f)
def put(o,keep,bad):      # triangles bad of the mesh are replaced by keep
    I=np.asarray(o.i).reshape(-1,3)[~bad]; v=np.asarray(o.v,'<f4'); V=np.vstack([v,keep.reshape(-1,v.shape[1]).astype('<f4')]); I=np.vstack([I,np.arange(len(keep)*3).reshape(-1,3)+len(v)])
    if not len(I): o.dead=1; return
    J,inv=np.unique(I,return_inverse=True); V=V[J]; U,w=np.unique(V,axis=0,return_inverse=True); I=np.ravel(w)[np.ravel(inv)].reshape(-1,3); assert len(U)<65536,o.name; o.v=U; o.i=I.astype('<u2'); m=(U[:,:3].min(0)+U[:,:3].max(0))/2; o.sphere=(*map(float,m),float(np.linalg.norm(U[:,:3]-m,axis=1).max()))
def border(a):      # rule 1 for one file
    f,nm=a; r=next(x for x in roads() if x.nm==nm); k=read(f); hit=0; res=[]; G=None
    for o,M,_ in list(walk(k.root)):
        if o.type!=2 or not len(o.i) or not re.match('1(GRASS|ROCK)',o.name) or np.abs(np.asarray(M)-np.eye(4)).max()>1e-5: continue
        T=np.asarray(o.v,float)[np.asarray(o.i).reshape(-1,3)]; q=T[:,:,[0,2]]; K,dn,dt=r.keep(q.reshape(-1,2)); K=K.reshape(-1,3); L=np.linalg.norm(q-np.roll(q,1,1),axis=2).max(1); bad=(K.min(1)<-6)&(dt.reshape(-1,3).min(1)<2000)&(L>12)
        if not bad.any(): continue
        def test(V,c,rad):
            K,dn,dt=r.keep(c); z=(K<BAND+rad)&(rad>7)&(dt<2000); K=K+4; w=np.where(rad==0,(K<0)&(dt<2000),np.where(abs(K)>2*rad+.1,np.where((K<0)&(dt<2000-rad),1,np.where((K>0)|(dt>2000+rad),0,-1)),-1)); return np.where((w==0)&z,-1,w)
        keep,gone=split(T[bad],test)
        if not len(gone): continue
        G=np.load('out/clear_ground.npy',mmap_mode='r') if G is None else G; c=gone[:,:,:3].mean(1); gone=split(gone,lambda V,c,r:np.where(r>14,-1,1),0.)[1]; c=gone[:,:,:3].mean(1); v=gone[:,:,:3]; big=np.linalg.norm(v-c[:,None],axis=2).max(1)>4; no,y=np.zeros((2,len(gone))); no=no>0
        for m,k_ in((~big,2),(big,6)):      # points on every piece, at most 4 m apart
            if m.any(): u=np.array([(a_/k_,b_/k_) for a_ in range(k_+1) for b_ in range(k_+1-a_)]); Q=np.einsum('kj,ijd->ikd',np.c_[1-u.sum(1),u],v[m]); z=cover(np.asarray(G),Q[:,:,[0,2]].reshape(-1,2)).reshape(m.sum(),-1); no[m]=(z<-1e8).any(1); y[m]=z.max(1)
        hit+=1; keep=np.concatenate([keep,gone[no]]); P=keep.reshape(-1,keep.shape[2]); K,_,dt=r.keep(P[:,[0,2]]); m=np.flatnonzero((K<BAND)&(dt<2000)); yc=cover(np.asarray(G),P[m][:,[0,2]]); w=np.clip((BAND-K[m])/(BAND+4),0,1); z=(yc>-1e8)&(abs(yc-P[m,1])<40); P[m[z],1]+=(w*(yc-.4-P[m,1]))[z]; keep=P.reshape(keep.shape); res.append(np.c_[c,c[:,1]-y,no,np.linalg.norm(np.cross(gone[:,1,:3]-gone[:,0,:3],gone[:,2,:3]-gone[:,0,:3]),axis=1)/2,r.keep(c[:,[0,2]])[0]]); put(o,keep,bad)      # a piece without other ground below stays, no holes
    if hit and not DRY: save(f,k)
    return os.path.basename(f),hit,np.concatenate(res) if res else np.zeros((0,7))
def lanes(a):       # rule 2 for one file: cut 1 m wide around every measured point that lies under it
    f,R=a; h=over((f,R)); h=[x for x in h if x['ground']]
    if not h: return os.path.basename(f),0
    k=read(f); R=R[R[:,4]>0]; t=cKDTree(R[:,:2]); names={x['mesh'] for x in h}
    for o,M,_ in list(walk(k.root)):
        if o.type!=2 or o.name not in names or not len(o.i): continue
        assert np.abs(np.asarray(M)-np.eye(4)).max()<1e-5; T=np.asarray(o.v,float)[np.asarray(o.i).reshape(-1,3)]; bad=np.zeros(len(T),bool); bad[np.unique(np.concatenate([x['tri'] for x in h if x['mesh']==o.name]))]=True
        def test(V,c,rad):
            d,i=t.query(c); y=V[:,:,1].mean(1)-R[i,2]; return np.where(d>rad+1.3,0,np.where(rad==0,(d<1.3)&(y>.03),-1))      # R: only points with asphalt
        keep,_=split(T[bad],test,1.); put(o,keep,bad)
    if not DRY: save(f,k)
    return os.path.basename(f),len(names)
if __name__=='__main__':
    with ProcessPoolExecutor(int(os.environ.get('WORK','6'))) as ex:
        J=[(f,nm) for nm,b in(('osojnica','c1'),('dole','c2')) for f in glob.glob(O+b+'*ground.kn5')]; J.sort(key=lambda a:-os.path.getsize(a[0])); np.save('out/clear_ground.npy',circleground(ex)); g=[]
        for f,n,x in ex.map(border,J):
            if n: g.append(x); no=x[:,4]>0; print('  ',f,'meshes cut',n,'pieces',len(x),'gone m2 %.0f, kept because nothing else is there m2 %.0f'%(x[~no,5].sum(),x[no,5].sum()))
        if g: x=np.concatenate(g); np.save('scratchpad/clear.npy',x)
        R=pts(); r=[a for a in ex.map(lanes,[(f,R) for f in sorted(glob.glob(O+'*.kn5')) if 'ground' in f or 'v33' in f or '_rock' in f or '_slope' in f]) if a[1]]; print('still over a lane and cut out:',r or 'nothing')

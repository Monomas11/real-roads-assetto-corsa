# posts.py [NAME ..] [write] : posts, sign legs, lamps, traffic lights that stand (road) on asphalt a car can reach without a kerb, (water) in water, (sunk) with their foot below a bridge or pavement.
# For each the nearest proper place beside the road is looked for; "write" puts it into data/moved.json, which pt() in scripts/things32.py uses when the section is built again.
import sys,os,glob,json; sys.path[:0]=['circle','scripts']; import numpy as np
from scipy.spatial import cKDTree
class Top:      # highest surface of a set of triangles below a given height, at points
    def __init__(s,T): s.T=T; s.k=cKDTree(T.mean(1)[:,[0,2]]) if len(T) else None; s.r=np.linalg.norm(T[:,:,[0,2]]-T.mean(1)[:,None,[0,2]],axis=2).max(1) if len(T) else None
    def __call__(s,q,cap=None):
        if s.k is None: return np.full(len(q),-1e9)
        o=np.full(len(q),-1e9); cap=np.full(len(q),1e9) if cap is None else cap
        for lo_,hi_ in((0,1.5),(1.5,6),(6,40)):
            m=np.flatnonzero((s.r>=lo_)&(s.r<hi_))
            if not len(m): continue
            t=s.T[m]; L=cKDTree(t.mean(1)[:,[0,2]]).query_ball_point(q,hi_ if hi_<40 else s.r[m].max()+.1); i=np.repeat(np.arange(len(q)),[len(x) for x in L]); 
            if not len(i): continue
            j=np.concatenate([x for x in L if len(x)]).astype(int); A,B,D=t[j,0],t[j,1],t[j,2]; x=q[i]; e=(B[:,2]-D[:,2])*(A[:,0]-D[:,0])+(D[:,0]-B[:,0])*(A[:,2]-D[:,2]); g=abs(e)>1e-9; e=np.where(g,e,1)
            u=((B[:,2]-D[:,2])*(x[:,0]-D[:,0])+(D[:,0]-B[:,0])*(x[:,1]-D[:,2]))/e; v=((D[:,2]-A[:,2])*(x[:,0]-D[:,0])+(A[:,0]-D[:,0])*(x[:,1]-D[:,2]))/e; y=u*A[:,1]+v*B[:,1]+(1-u-v)*D[:,1]; g&=(u>-1e-3)&(v>-1e-3)&(u+v<1.001)&(y<cap[i]); np.maximum.at(o,i[g],y[g])
        return o
def job(nm):
    import warnings; warnings.filterwarnings('ignore'); from kn5full import read,walk; from world import proj,it,lo,hi,roady,at,fields; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from sections import SECTIONS
    S0,S1=SECTIONS[nm]; S=dict(road=[],pave=[],water=[],house=[]); C=[]
    for p in glob.glob('out/sec/%s/%s_*.kn5'%(nm,nm))+glob.glob('out/track/circle_*.kn5'):
        w=os.path.basename(p)
        if any(x in w for x in('trees','under','grass','slope','rock','hills','_far','wear')): continue
        k=read(p,False)
        for o,M,_ in walk(k.root):
            if o.type!=2 or not len(o.i): continue
            V=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; I=np.asarray(o.i).reshape(-1,3); n=o.name; mt=k.mats[o.mat]; s_=proj(V[::max(1,len(V)//4),:][:,[0,2]],1)[0]
            if s_.max()<S0-60 or s_.min()>S1+60: continue
            if 'WATER' in mt.name.upper(): S['water'].append(V[I]); continue
            if 'houses' in w: S['house'].append(V[I]); continue
            if n.startswith('1'):
                if 'WALL' not in n: S['pave' if any(x in n for x in('KTPAVE','KERB','C0W','GRASS','BSIDE','KT_')) else 'road'].append(V[I])
                continue
            if any(x in w for x in('ground','road','paint')) or 'far' in n.lower() or not n.startswith(('KT_POST','KT_BLOCK')): continue
            K,inv=np.unique(np.round(V,2),axis=0,return_inverse=True); a=inv.ravel()[I]; g=connected_components(coo_matrix((np.ones(2*len(a)),(np.r_[a[:,0],a[:,1]],np.r_[a[:,1],a[:,2]])),shape=(len(K),)*2),directed=False)[1]
            N=g.max()+1; mn=np.full((N,3),1e9); mx=-mn; np.minimum.at(mn,g,K); np.maximum.at(mx,g,K); d=mx-mn
            for i in np.flatnonzero((d[:,1]>.9)&(np.maximum(d[:,0],d[:,2])<.45)): C.append((*((mn[i]+mx[i])/2)[[0,2]],mn[i,1],mx[i,1],n))
    if not C: return []
    z=np.zeros((0,3,3)); R,P,W,H=[Top(np.vstack(S[k]) if S[k] else z) for k in('road','pave','water','house')]; q=np.array([c[:2] for c in C]); s,l,_=proj(q,1); a,b=it(lo,s),it(hi,s); y=np.array([c[2] for c in C]); top=np.array([c[3] for c in C]); sg=np.where(l>0,1.,-1.); e=np.where(l>0,b,-a); al=abs(l); ry=roady(s,np.clip(l,a,b))
    near=(s>=S0)&(s<S1)&(al<e+7); cap=y+2.8; hR,hP,hW=R(q,cap),P(q,cap),W(q,cap); so=np.maximum(hR,hP); block=np.array([c[4].startswith('KT_BLOCK') for c in C]); F=fields(q,4); side=np.minimum(F[6][0],F[6][2])<-.2
    water=near&(hW>y+.25)&(hW>so-.05); sunk=near&~water&~block&(so>y+.62)&(abs(so-ry)<1.6)
    on=near&(hR>hP+.002)&(hR>-1e8)&(abs(hR-y)<.75)&((al-e<2.7)|side)&(~block|((al-e<1.7)&(top-y<1.5))); out=[]
    fr=np.arange(0,29)*.25
    for i in np.flatnonzero(water|sunk|on):
        why='water' if water[i] else 'sunk' if sunk[i] else 'road'
        if why=='road':      # nothing but asphalt, no kerb, on the way to the lane
            x=fr[al[i]-fr>e[i]-.6]; Q=at(np.full(len(x),s[i]),l[i]-sg[i]*x); r,p_=R(Q),P(Q)
            if not (r>p_+.002).all() or len(r)>1 and abs(np.diff(r)).max()>.09: continue
        ds,al_=np.meshgrid(np.arange(-16,16.1,.4),np.arange(max(e[i]+.3,al[i]-2.),al[i]+6.,.2)); ds,al_=ds.ravel(),al_.ravel(); Q=at(s[i]+ds,sg[i]*al_); r,p_,w_=R(Q),P(Q),W(Q); T=np.maximum(r,p_); ok=(p_>r+.002)&(p_>w_+.1)&(abs(T-roady(s[i]+ds,sg[i]*np.minimum(al_,e[i])))<.9)&(H(Q)<T+.3)
        cost=abs(ds)*.9+abs(al_-al[i]); jj=np.flatnonzero(ok); jj=jj[np.argsort(cost[jj])]; new=None
        for j in jj[:400]:
            N=at(s[i]+ds[j]+np.array([.35,-.35,0,0]),sg[i]*(al_[j]+np.array([0,0,.3,-.3]))); r,p_=R(N),P(N)
            if (p_>r+.002).all() and abs(p_-T[j]).max()<.3: new=(float(ds[j]),float(sg[i]*al_[j]-l[i]),float(T[j])); break
        if new is None and why=='sunk': new=(0.,0.,float(so[i]))
        out.append((nm,why,round(float(s[i]),2),round(float(l[i]),2),round(float(top[i]-y[i]),1),C[i][4],None if new is None else [round(v,2) for v in new]))
    return out
if __name__=='__main__':      # posts are looked for up to 16 m along the road
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS; A=[x for x in sys.argv[1:] if x!='write'] or list(SECTIONS)
    with ProcessPoolExecutor(int(os.environ.get('WORK',8))) as ex: O=sum(ex.map(job,A),[])
    import collections; print('posts',len(O),dict(collections.Counter(o[1] for o in O)),'without a new place',sum(o[-1] is None for o in O)); [print(*o) for o in O]
    if 'write' in sys.argv:
        f='data/moved.json'; D=json.load(open(f)) if os.path.exists(f) else []; n0=len(D)
        for o in O:
            if not o[-1]: continue
            c=[d for d in D if abs(d[0]+d[2]-o[2])<.3 and abs(d[1]+d[3]-o[3])<.3 and (d[2] or d[3])]      # moved once already and still wrong: the same entry goes further
            if c: c[0][2:]=[round(o[2]+o[-1][0]-c[0][0],2),round(o[3]+o[-1][1]-c[0][1],2),o[-1][2]]; print('moved further',c[0])
            elif not any(abs(d[0]-o[2])<.1 and abs(d[1]-o[3])<.1 for d in D): D.append([o[2],o[3],*o[-1]])
        json.dump(sorted(D),open(f,'w')); print('moved.json',n0,'->',len(D))

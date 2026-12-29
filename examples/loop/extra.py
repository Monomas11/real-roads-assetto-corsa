# extra.py : one driving line through the circle and both extra roads, so that every start has replay cameras and a place on the map everywhere: circle (from the Dole joint round to it again), Dole road, a hidden way through the fields, Osojnica road from Ziri to Idrija, a hidden way back.
# The hidden ways keep away from every road (a car on a road is always nearer to that road's own line).  Used by layouts.py; saves data/line_all.npz: P (x y z on the road), part (0 circle, 1 Dole, 2 Osojnica, -1 hidden)
import numpy as np, heapq; from scipy.spatial import cKDTree; from scipy.ndimage import distance_transform_edt, gaussian_filter1d as g1
def even(p,d):
    L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; m=max(2,int(round(L[-1]/d))+1); u=np.linspace(0,L[-1],m); return np.c_[np.interp(u,L,p[:,0]),np.interp(u,L,p[:,1])]
def road(nm):
    z=np.load('../idrija_road_%s/data/axis.npz'%nm); return even(z['P'].astype(float)+z['rt']*g1((z['lo']+z['hi'])/2,5.)[:,None],2.)
def way(a,b,roads,C=10.):      # from joint a to joint b through the free land inside the circle: cheapest way on a grid, far from the roads is cheap
    lo=np.minimum(a,b)-2500; hi=np.maximum(a,b)+2500; sh=((hi-lo)/C).astype(int)+1; g=np.zeros(sh,bool)
    for r in roads:
        q=even(r,4.); i=((q-lo)/C).astype(int); ok=((i>=0)&(i<sh)).all(1); g[i[ok,0],i[ok,1]]=1
    D=distance_transform_edt(~g)*C; ia,ib=[tuple(((p-lo)/C).astype(int)) for p in(a,b)]; near=lambda i:np.hypot(i[0]-ia[0],i[1]-ia[1])*C<45 or np.hypot(i[0]-ib[0],i[1]-ib[1])*C<45
    best={ia:0.}; prev={}; Q=[(0.,ia)]
    while Q:
        c,i=heapq.heappop(Q)
        if i==ib: break
        if c>best[i]: continue
        for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            j=(i[0]+dx,i[1]+dy)
            if not(0<=j[0]<sh[0] and 0<=j[1]<sh[1]): continue
            d=D[j]
            if d<25 and not near(j): continue
            w=c+np.hypot(dx,dy)*C*(1+(3 if d<60 else 0)+(400/max(d,5) if d<60 else 0))
            if w<best.get(j,1e18): best[j]=w; prev[j]=i; heapq.heappush(Q,(w,j))
    r=[ib]
    while r[-1]!=ia: r.append(prev[r[-1]])
    p=lo+(np.array(r[::-1])+.5)*C; p=even(np.vstack([a,p[2:-2],b]),8.); q=np.c_[g1(p[:,0],2.5,mode='nearest'),g1(p[:,1],2.5,mode='nearest')]; q[0],q[-1]=a,b; return even(q,8.)[1:-1]
def line(R3,ground,anyground):
    c=R3[:,[0,2]]; d,o=road('dole'),road('osojnica'); k=int(np.hypot(*(c-d[0]).T).argmin()); w1=way(d[-1],o[-1],[c,d,o]); w2=way(o[0],d[0],[c,d,o]); R=np.roll(R3,-k,axis=0)
    def lift(q,f,pad=None):
        y=f(q); bad=np.isnan(y); print('  points',len(q),'without ground',int(bad.sum())); y=np.interp(np.arange(len(y)),np.where(~bad)[0],y[~bad]); return np.c_[q[:,0],y,q[:,1]]
    S=[(R,0),(lift(d,ground),1),(lift(w1,anyground),-1),(lift(o[::-1],ground),2),(lift(w2,anyground),-1)]
    P=np.vstack([a for a,_ in S]); part=np.concatenate([np.full(len(a),b) for a,b in S]); keep=np.r_[True,np.hypot(*np.diff(P[:,[0,2]],axis=0).T)>.6]; P,part=P[keep],part[keep]; T=cKDTree(P[:,[0,2]])
    for nm,q in(('circle',c),('dole',d),('osojnica',o)):      # a car in either lane must be nearest to a real road
        t=np.gradient(q,axis=0); t/=np.hypot(*t.T)[:,None]; r=np.c_[-t[:,1],t[:,0]]; e=np.concatenate([part[T.query(q+r*l)[1]]==-1 for l in(-5,-2,0,2,5)]); print('  %s: places nearer to the hidden way %d of %d'%(nm,e.sum(),len(e)))
    assert len(P)<65000; print('one line through everything: %d points, %.1f km, hidden %.1f km'%(len(P),np.hypot(*np.diff(P[:,[0,2]],axis=0).T).sum()/1000,sum(np.hypot(*np.diff(w,axis=0).T).sum() for w in(w1,w2))/1000)); np.savez('data/line_all.npz',P=P,part=part); np.save('data/line_circle.npy',R3); return P,part

# edgegap.py [km ..] : gaps beside the road at the bridges of the loop, where a wheel could drop: solid ground missing or more than .35 m lower within 1.6 m of the asphalt edge, unless a railing or wall stands before it
import sys,glob,os,collections; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk; from sections import SECTIONS
B=np.where(np.diff(np.r_[0,BR.astype(int),0]))[0].reshape(-1,2); S_=np.zeros(len(XP),bool)
for a,b in B: S_[max(a-14,0):b+15]=1
F=['circle_road','circle_ground']+['%s_%s'%(k,w) for k,(x,y) in SECTIONS.items() if S_[int(x):int(min(y,len(XP)))].any() for w in('ground','near','more','special','houses','rails')]; T_,W_=[],[]
for f in F:
    p='out/sec/%s/%s.kn5'%(f[:4],f) if f[0]=='c' and f[1]=='0' else 'out/idrija_circle/%s.kn5'%f
    if not os.path.exists(p): continue
    for o,M,_ in walk(read(p,False).root):
        if o.type!=2 or not len(o.i) or not o.name.startswith('1'): continue
        t=(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[np.asarray(o.i).reshape(-1,3)]; d,i=tr.query(t.mean(1)[:,[0,2]]); k=(d<14)&S_[np.minimum(i,len(XP)-1)]
        if k.any(): (W_ if o.name.startswith('1WALL') else T_).append(t[k])
T_=np.vstack(T_); W_=np.vstack(W_); C_=cKDTree(T_.mean(1)[:,[0,2]]); R_=np.sqrt(((T_[:,:,[0,2]]-T_.mean(1)[:,None,[0,2]])**2).sum(2)).max(1); wt=cKDTree(np.vstack([W_.mean(1),W_.reshape(-1,3)])[:,[0,2]]); big=np.where(R_>2.5)[0]
def top(q,y):      # highest solid surface at q below y+.5
    c=C_.query_ball_point(q,2.5); o=np.full(len(q),-99.)
    for n_,(p,j,yy) in enumerate(zip(q,c,y)):
        t=T_[np.r_[np.array(j,int),big]]; A,B_,C=t[:,0],t[:,1],t[:,2]; e=(B_[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B_[:,0])*(A[:,2]-C[:,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B_[:,2]-C[:,2])*(p[0]-C[:,0])+(C[:,0]-B_[:,0])*(p[1]-C[:,2]))/e; v=((C[:,2]-A[:,2])*(p[0]-C[:,0])+(A[:,0]-C[:,0])*(p[1]-C[:,2]))/e; k=(u>-.001)&(v>-.001)&(u+v<1.001)
        if k.any(): h=(u*A[:,1]+v*B_[:,1]+(1-u-v)*C[:,1])[k]; h2=h[h<yy+.6]; o[n_]=h2.max() if len(h2) and (h2.max()>yy-.35 or not (h<yy+2.5).any() or (h<yy+2.5).sum()==len(h2)) else yy+1      # a bank or a wall higher than that is no drop
    return o
bad=0
for a,b in B:
    s=np.arange(max(a-14,0),b+15,.5)
    for g in(-1,1):
        E=it(hi if g>0 else lo,s); y=roady(s,E); H=np.stack([top(at(s,E+g*o),y)-y for o in np.arange(.1,1.65,.15)],1); low=H<-.35; w=low.argmax(1); q=at(s,E+g*.8); saved=wt.query(q)[0]<1.6; m=low.any(1)&~saved
        z=np.where(m)[0]
        for r in np.split(z,np.where(np.diff(z)>2)[0]+1) if len(z) else []:
            if len(r)>1: bad+=1; print('bridge %d %s  %.1f-%.1f  from %.2f m beside the asphalt, %.2f m deep'%(a,'R' if g>0 else 'L',s[r[0]],s[r[-1]],.1+.15*w[r].min(),-max(H[r].min(),-9)))
print('open drops beside bridges:',bad)

# sides.py A B : both sides of the asphalt of the new road from km A to B every half metre: a hole (no solid ground at all) or a drop of more than 30 cm within 1.5 m of the edge that no rail, fence or wall guards
import sys,glob; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk; from posts import Top; from sections import SECTIONS
OF=np.arange(.1,1.65,.15)
def load(A,B,skip=None):      # solid ground, asphalt and pavements, points on walls
    T,R,W=[],[],[]
    F=glob.glob('out/track/circle_road.kn5')+glob.glob('out/track/circle_ground.kn5')+[f for k,(a,b) in SECTIONS.items() if a<B+50 and b>A-50 for f in glob.glob('out/sec/%s/%s_*.kn5'%(k,k)) if any(x in f for x in('_ground','_near','_more','_special','_houses','_rails','_rock'))]
    for f in F:
        for o,M,_ in walk(read(f,False).root):
            if o.type!=2 or not len(o.i) or not o.name.startswith('1') or skip and o.name.startswith(skip): continue
            t=(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[np.asarray(o.i).reshape(-1,3)]; c=t.mean(1)[:,[0,2]]; d,i=tr.query(c); r=np.sqrt(((t[:,:,[0,2]]-c[:,None])**2).sum(2)).max(1); k=(d<16+r)&(i>A-40)&(i<B+40)
            if k.any(): (W if 'WALL' in o.name else T).append(t[k]); ('ROAD' in o.name or 'KERB' in o.name) and R.append(t[k])
    W=np.vstack(W); Q=[]
    for a,b in((0,1),(1,2),(2,0)):      # points every 20 cm along every edge of the walls
        p,d=W[:,a],W[:,b]-W[:,a]; m=np.minimum(np.ceil(np.linalg.norm(d,axis=1)/.2).astype(int),200)+1; i=np.repeat(np.arange(len(p)),m); f=(np.arange(m.sum())-np.repeat(np.r_[0,np.cumsum(m)[:-1]],m))/np.maximum(m[i]-1,1); Q.append(p[i]+d[i]*f[:,None])
    W=np.vstack(Q); W=W[W[:,1]>roady(*proj(W[:,[0,2]],1)[:2])+.15]; return Top(np.vstack(T)),Top(np.vstack(R)),cKDTree(W[:,[0,2]])
def look(T,wt,s,g):      # height of the ground against the asphalt edge at the distances OF, and whether something stands before it
    E=it(hi if g>0 else lo,s); y=np.ravel(roady(s,E)); H=np.zeros((len(s),len(OF))); w=np.zeros(len(s),bool)
    for j,o in enumerate(OF): q=at(s,E+g*o); h=T(q,y+.6); up=T(q,y+30.); H[:,j]=np.where(h>-1e8,h-y,np.where(up>-1e8,1.,-99)); w|=wt.query(q)[0]<.35      # higher ground there: a bank, no hole
    return E,y,H,w
if __name__=='__main__':
    A,B=[float(x)*1000 for x in sys.argv[1:3]]; B=min(B,n-3); T,_,wt=load(A,B); s=np.arange(A,B,.5); nb=0
    for g in(-1,1):
        E,y,H,w=look(T,wt,s,g); low=H<-.30; m=low.any(1)&~w; z=np.flatnonzero(m)
        for r in np.split(z,np.where(np.diff(z)>3)[0]+1) if len(z) else []:
            if len(r)<2: continue
            nb+=1; j=np.argmax(low[r].any(0)); print('km %.4f-%.4f %s from %.2f m, %s%s'%(s[r[0]]/1000,s[r[-1]]/1000,'R' if g>0 else 'L',OF[j],'HOLE' if (H[r]<-50).any() else 'drop %.2f m'%-H[r].min(),' (bridge)' if BR[int(s[r[0]])] or BR[int(s[r[-1]])] else ''))
    print('km %g-%g: %d places'%(A/1000,B/1000,nb))

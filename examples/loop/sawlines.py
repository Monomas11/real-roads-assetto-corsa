# sawlines.py [dry] : painted lines that were laid as rows of small squares which do not turn with the line look like a saw (bus stop crosses of the KT_ kit).  Every such row becomes one straight, even band on the same path and height.  Runs after osojbridge.py
import sys,glob,re,os; sys.path[:0]=['circle','scripts']; import numpy as np; from kn5full import read,walk; from join import comps; from roadclear import put,save; from concurrent.futures import ProcessPoolExecutor
DRY='dry' in sys.argv; W=.13
def one(f):
    k=read(f); n=0; out=[]
    for o,M,_ in list(walk(k.root)):
        if o.type!=2 or not len(o.i) or not re.match('KT_DECAL',o.name): continue
        v=np.asarray(o.v,float); I=np.asarray(o.i).reshape(-1,3); c=np.unique(comps(I,len(v)),return_inverse=True)[1]; cnt=np.bincount(c); order=[]; seen=set()
        for t,x in enumerate(c):
            if x not in seen: seen.add(x); order.append(x)
        T={x:np.flatnonzero(c==x) for x in order if cnt[x]==2}; K=[]; R=[]
        for x in order:      # the two arms of a cross lie alternately in the file: each square goes to the row that expects it
            if x not in T: continue
            p=v[np.unique(I[T[x]])]; s=np.ptp(p[:,[0,2]],axis=0)
            if s.max()>.7: continue
            m=p[:,[0,2]].mean(0); a=v[I[T[x][0]]][:,[0,2]]; L=np.roll(a,-1,0)-a; e=L[np.hypot(*L.T).argsort()[0]]; e=e/max(np.hypot(*e),1e-9); best=None
            for r in R[-6:]:
                d=np.hypot(*(m-r[-1][1])); g=d if len(r)<2 else np.hypot(*(m-2*r[-1][1]+r[-2][1]))
                if d<.4 and g<(.4 if len(r)<2 else .09) and (best is None or g<best[0]): best=(g,r)
            if best: best[1].append((x,m,p[:,1].mean(),e))
            else: R.append([(x,m,p[:,1].mean(),e)])
        for r in R:
            if len(r)<6: continue
            Q=np.array([q[1] for q in r]); d=Q[-1]-Q[0]; d/=max(np.linalg.norm(d),1e-9); off=abs((Q-Q[0])@np.array([-d[1],d[0]])).max(); e=r[0][3]; al=max(abs(e@d),abs(e@np.array([-d[1],d[0]])))
            if off<.12 and al<.9985: K.append(([q[0] for q in r],Q,np.array([q[2] for q in r]),d))
        if not K: continue
        bad=np.zeros(len(I),bool); new=[]
        for ids,Q,y,d in K:
            for x in ids: bad[T[x]]=1
            c0=v[I[T[ids[0]][0]][0]].copy(); c0[6:8]=v[np.unique(I[T[ids[0]]])][:,6:8].mean(0); q=np.array([-d[1],d[0]])*W/2; h=np.interp(np.arange(len(Q)),np.arange(len(Q)),y); step=np.hypot(*(Q[1]-Q[0]))/2; S=np.r_[-step,((Q[1:]-Q[0])@d+(Q[:-1]-Q[0])@d)/2,(Q[-1]-Q[0])@d+step]; Y=np.r_[h[0],(h[1:]+h[:-1])/2,h[-1]]
            def cor(i,sg): z=c0.copy(); p=Q[0]+d*S[i]+q*sg; z[0],z[1],z[2]=p[0],Y[i],p[1]; return z
            for i in range(len(S)-1):
                A,B,C,D=cor(i,-1),cor(i+1,-1),cor(i+1,1),cor(i,1)
                for t in((A,B,C),(A,C,D)): t=np.array(t); up=np.cross(t[1,:3]-t[0,:3],t[2,:3]-t[0,:3])[1]; new.append(t if up>0 else t[::-1])
            n+=1; out.append((o.name,len(ids),Q.mean(0).round(1).tolist(),round(float(np.hypot(*(Q[-1]-Q[0]))),1)))
        put(o,np.array(new),bad)
    if n and not DRY: save(f,k)
    return os.path.basename(f),n,out
if __name__=='__main__':
    tot=0
    with ProcessPoolExecutor(int(os.environ.get('WORK','5'))) as ex:
        for f,n,o in ex.map(one,[f for f in sorted(glob.glob('out/idrija_circle/*.kn5')) if re.search('near|more',f)]): tot+=n; n and print(f,n,*o,sep='\n   ')
    print('saw lines made straight',tot)

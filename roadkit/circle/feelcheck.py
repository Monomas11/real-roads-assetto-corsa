# feelcheck.py [test] : is the skin of feel.py right?  Every 10 cm along five wheel lines of all five road pieces.  Ends with an error if a rule is broken
#   rules: lies 0-20 mm over the asphalt (28 beside kerbs); covers at least 98 % of the lanes; adds no long wave (over 5 m at most 1.5 mm rms); no edge higher than 17 mm within 10 cm (25 beside kerbs), 1 in 10000 at most 12; never on pavements
import sys,glob; from feellib import *; sys.path.insert(0,'scripts'); from kn5full import read,walk; from concurrent.futures import ProcessPoolExecutor; from scipy.ndimage import gaussian_filter1d as g1
KEYS=['TARNEW','TARMID','TAROLD','TARWEB','TARDUST','TARLEAF','TARRIM','TARLINE','TARGUTR','TARSOFT']
def load(k):
    T=[];K=[]
    for o,M,_ in walk(read(F+'feel_%s.kn5'%k,False).root):
        if o.type==2: t=np.asarray(o.v)[:,:3].astype(float)[np.asarray(o.i).reshape(-1,3)]; assert o.rend==0; T.append(t); K.append(np.full(len(t),[i for i,x in enumerate(KEYS) if x in o.name][0]))
    return np.concatenate(T),np.concatenate(K)
def one(k):
    T,K=load(k); r=Road(k); bad=[]; w=np.load(O+'cond_%s.npz'%k); lo,hi=w['lo'],w['hi']; s=np.arange(6,r.n-6,.1); G=TRI['road']; S=np.concatenate([G,TRI['pave']]); tx=NM[k]+': '; A={}
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]
    if (n<0).mean()>1e-3: bad.append('triangles upside down %d'%(n<0).sum())
    for u in(.12,.28,.5,.72,.9):
        l=r.it(lo,s)*(1-u)+r.it(hi,s)*u; q=r.at(s,l); a,i=tops(S,q); b,j=tops(T,q); d=(b-a)*1000; on=np.isfinite(d)&(abs(d)<60); pv=(i>=len(G)); hd=np.where(on,np.maximum(d,0),0.)
        cov=on[~pv].mean(); lw=g1(hd,25); long_=lw-g1(lw,400); step=abs(np.diff(hd)); neg=(d[on]<-.5).mean()
        A[u]=(cov*100,np.percentile(d[on],[1,50,99,100]).round(1),long_.std(),np.percentile(step,[99,99.99]).round(1),step.max(),neg*100)
        if cov<.98 and u in(.28,.5,.72): bad.append('u %.2f covered only %.1f %%'%(u,cov*100))
        if d[on].max()>(20.5 if u in(.28,.5,.72) else 28): bad.append('u %.2f %.0f mm above at m %d'%(u,d[on].max(),s[on][d[on].argmax()]))
        if long_.std()>1.5: bad.append('u %.2f long wave %.2f mm'%(u,long_.std()))
        if step.max()>(17 if u in(.28,.5,.72) else 25) or np.percentile(step,99.99)>12: bad.append('u %.2f edge %.0f mm at m %d'%(u,step.max(),s[step.argmax()]))
        if (on&pv&(d>1)).mean()>.002: bad.append('u %.2f on the pavement %d places'%(u,(on&pv&(d>1)).sum()))
        for c in range(7):
            m=on&(K[np.maximum(j,0)]==c)
            if m.sum()>200: A.setdefault('k',{}).setdefault(KEYS[c],[]).append((m.sum(),(hd-lw)[m].std()))
    out=[tx+'triangles %d'%len(T)]+['   u %.2f covered %.1f %%  height mm 1/50/99/max %s  long %.2f  edge mm 99/99.99 %s max %.1f  under the road %.2f %%'%(u,*[x if not isinstance(x,np.ndarray) else x.tolist() for x in A[u]]) for u in A if u!='k']+['   short bumps mm rms '+', '.join('%s %.1f (%.0f %%)'%(c,np.average([b for a,b in v],weights=[a for a,b in v]),100*sum(a for a,b in v)/len(s)/5) for c,v in A['k'].items())]
    return '\n'.join(out+['   WRONG '+x for x in bad]),len(bad)
if __name__=='__main__':
    with ProcessPoolExecutor(3) as e: R=list(e.map(one,[k for k in('c','d','o','vk','vi') if k in NM]))
    [print(a) for a,_ in R]; b=sum(x for _,x in R); print('FEEL OK' if not b else 'WRONG %d'%b); sys.exit(b>0)

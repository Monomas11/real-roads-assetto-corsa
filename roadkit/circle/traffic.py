# traffic.py : lanes for the game's traffic modes -> <start>/data/traffic.json.  Two open lanes, one each way, from the middle line and the road edges.  "check" looks for kerbs, islands, walls and missing asphalt under the cars
import sys,json,os,glob; sys.path[:0]=['circle','scripts']; from world import *; from scipy.ndimage import gaussian_filter1d as g1,minimum_filter1d as mn
O='out/track/'; LY=[x['id'] for x in ROAD['starts']]; FIX={}      # data/traffic_fix.json {"from,to,R|L": metres or [[s,l],..]}: sideways place of the lane where the rule does not fit (islands, turning lanes)
if os.path.exists('data/traffic_fix.json'): FIX={tuple(k.split(',')):v for k,v in json.load(open('data/traffic_fix.json')).items()}
def lanes():      # from just inside one end barrier to the other; a car that reaches the end is taken out by the game and starts anew
    s=np.arange(60.,n-60.,3.); M=it(MID,s); wr=np.clip(it(hi,s)-M,1.8,9); wl=np.clip(M-it(lo,s),1.8,9); f=lambda w:g1(mn(np.clip(w/2,1.05,1.7),7),4); a=M+f(wr); b=M-f(wl)
    for (x,y,d),l in FIX.items(): k=(s>=float(x))&(s<=float(y)); t=(a if d=='R' else b); t[k]=np.interp(s[k],*zip(*l)) if isinstance(l,list) else l
    P=[]
    for g,l in((1,g1(a,2)),(-1,g1(b,2))):
        q=at(s,l); c=np.c_[q[:,0],np.ravel(roady(s,l)),q[:,1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]; u=np.linspace(0,L[-1],int(L[-1]/3)); r=np.stack([np.interp(u,L,c[:,k]) for k in range(3)],1); r[:,[0,2]]=g1(r[:,[0,2]],1.2,axis=0,mode='nearest'); r=r[3:-3]; P.append(r if g>0 else r[::-1])      # smoothing pulls the last points along the slope
    return P
def lim_(p,GRIP,TOP,MEAN):
    q=p[:,[0,2]]; k_=np.arange(len(q)); a,c=q[np.maximum(k_-2,0)],q[np.minimum(k_+2,len(q)-1)]; ar=abs((q[:,0]-a[:,0])*(c[:,1]-a[:,1])-(q[:,1]-a[:,1])*(c[:,0]-a[:,0]))/2; r=np.linalg.norm(a-q,axis=1)*np.linalg.norm(q-c,axis=1)*np.linalg.norm(a-c,axis=1)/(4*ar+1e-9); r[:2]=r[2]; r[-2:]=r[-3]; r=mn(np.minimum(r,1e4),3); return np.minimum(np.minimum(TOP,3.6*np.sqrt(GRIP*r))/MEAN*(1+8/r),TOP/MEAN)
def zones(P):      # speed limits: comfortable cornering, 50 in the built-up parts is left to the bends
    GRIP,TOP,MEAN=4.5,90,.9; A=[]; gap,near=cKDTree(P[1][:,[0,2]]).query(P[0][:,[0,2]]); alone=cKDTree(P[0][:,[0,2]]).query(P[1][:,[0,2]])[0]>4.9;      # where both lanes lie side by side one zone serves both, which halves the waiting time at the start
    LIM0=lim_(P[1],GRIP,TOP,MEAN)
    for nm,p in zip('RL',P):
        n_=len(p); q=p[:,[0,2]]; lim=lim_(p,GRIP,TOP,MEAN); lim=np.minimum(lim,LIM0[near]) if nm=='R' else np.where(alone,lim,100); T=np.gradient(p,axis=0); R_=np.c_[-T[:,2],T[:,0]]; R_/=np.linalg.norm(R_,axis=1)[:,None]
        run=[]; 
        for i in range(0,n_,4):
            v=int(round(lim[i:i+5].min()/10)*10); v=max(v,20)
            if v>=98: continue
            if run and run[-1][1]==i and run[-1][2]==v and i-run[-1][0]<24: run[-1][1]=i+4
            else: run.append([i,i+4,v])
        for i,j,v in run:
            k=np.arange(i,min(j,n_-1)+1,2); le=1.45+(np.where(gap[k]<4.9,gap[k],0) if nm=='R' else 0*k); z=np.r_[q[k]+R_[k]*1.45,(q[k]-R_[k]*np.reshape(le,(-1,1)))[::-1]]; h=p[k,1].mean(); rm=lim[i:j+1].min(); rm=(rm*MEAN/3.6)**2/GRIP; A.append(dict(name='Bend %s%d R%d'%(nm,i,rm),id=len(A)+1,shapes=[np.c_[z[:,0],np.full(len(z),h),z[:,1]].round(2).tolist()],params=dict(customSpeedLimit=True,speedLimit=v,spreadMult=.3 if rm<20 else .6 if rm<60 else 1)))
    return A
def check(P):
    from kn5full import read,walk; from posts import Top; from concurrent.futures import ProcessPoolExecutor as E
    with E(5) as ex: [print(x) for r in ex.map(chk,[(P,k,5) for k in range(5)]) for x in r]
def chk(a):
    from kn5full import read,walk; from posts import Top; P,k,K=a; N=len(P[0]); lo_,hi_=N*k//K,N*(k+1)//K; A=P[0][lo_:hi_]; T,W=[],[]; ct=cKDTree(A[:,[0,2]]); o_=[]
    for f in glob.glob(O+'*.kn5'):
        if any(x in f for x in('tree','under','grass','hills','slope','_far','wear','paint','start_')): continue
        for o,M,_ in walk(read(f,False).root):
            if o.type!=2 or not len(o.i) or not o.name.startswith('1'): continue
            t=(np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[np.asarray(o.i).reshape(-1,3)]; c=t.mean(1)[:,[0,2]]; d,_i=ct.query(c); q=d<14; q.any() and (W if 'WALL' in o.name else T).append(t[q])
    T=Top(np.vstack(T)); W=np.vstack(W or [np.full((1,3,3),1e6)]); W=np.vstack([W.mean(1),W.reshape(-1,3),(W[:,0]+W[:,1])/2,(W[:,1]+W[:,2])/2,(W[:,0]+W[:,2])/2]); wt=cKDTree(W[:,[0,2]])
    for nm,p in(('R',P[0]),('L',P[1])):
        d,_i=ct.query(p[:,[0,2]]); p=p[d<9]; t=np.gradient(p,axis=0); r=np.c_[-t[:,2],t[:,0]]; r/=np.linalg.norm(r,axis=1)[:,None]; Y=np.stack([T(p[:,[0,2]]+r*w,p[:,1]+1.5)-p[:,1] for w in(-.9,0,.9)],1); bad=(abs(Y)>.13).any(1); near=np.array([any(p[i,1]+.25<W[j,1]<p[i,1]+1.6 for j in L) for i,L in enumerate(wt.query_ball_point(p[:,[0,2]],1.05))]); s,l,_=proj(p[:,[0,2]],1)
        for m,z in(('ground',bad),('wall',near)):
            g=np.flatnonzero(z)
            for x in np.split(g,np.where(np.diff(g)>8)[0]+1) if len(g) else []: v=Y[x][abs(Y[x]).max(1).argmax()]; o_.append('%s %s loop m %d-%d side %.2f middle %.2f edges %.2f %.2f heights %s'%(nm,m,s[x[0]],s[x[-1]],l[x[len(x)//2]],float(it(MID,s[x[:1]])[0]),float(it(lo,s[x[:1]])[0]),float(it(hi,s[x[:1]])[0]),v.round(2).tolist()))
    return o_
if __name__=='__main__':
    P=lanes(); print('lengths',[round(float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum())) for p in P],'points',[len(p) for p in P],'gap between the lanes',np.percentile(cKDTree(P[1][:,[0,2]]).query(P[0][:,[0,2]])[0],[0,1,50,99]).round(2),'longest step',[round(float(np.linalg.norm(np.diff(p,axis=0),axis=1).max()),2) for p in P])
    if 'check' in sys.argv: check(P); sys.exit()
    A=zones(P); D=dict(lanes=[dict(name=nm,id=i+1,loop=False,role=3,priorityOffset=0,params=dict(allowUTurns=False,allowLaneChanges=False),points=p.round(2).tolist()) for i,(nm,p) in enumerate(zip((ROAD['from']+' - '+ROAD['to'],ROAD['to']+' - '+ROAD['from']),P))],intersections=[],areas=A,rules=dict(laneRoles=[dict(name='Parking',priority=-8,speedLimit=40),dict(name='Secondary',priority=-4,speedLimit=60),dict(name='Main',priority=0,speedLimit=100),dict(name='Highway',priority=4,speedLimit=90)]))
    for l in LY: json.dump(D,open(O+l+'/data/traffic.json','w'),separators=(',',':'))
    print('speed zones',len(A),'file MB',round(os.path.getsize(O+LY[0]+'/data/traffic.json')/1e6,1))

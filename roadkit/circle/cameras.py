# cameras.py : replay cameras beside the road for the whole circle -> <start>/data/cameras.ini.  "vox" first (what blocks the view), then without a word.  Each camera stands beside the road, sees the car freely and hands over to the next one
import sys,os,glob,struct,math,json; sys.path[:0]=['circle','scripts']; import numpy as np; from concurrent.futures import ProcessPoolExecutor
O='out/track/'; VX='out/cam/'; V=.5; OFF=np.array([-30000.,-1000.,-40000.]); D=np.array([120000,6000,160000],np.int64); ROAD=json.load(open('road.json',encoding='utf-8')); LY=[x['id'] for x in ROAD['starts']]; DIR={x['id']:x['dir'] for x in ROAD['starts']}; CLOSED=bool(ROAD.get('closed')); CH=1000      # points (2 m) in one job
def ai(l): b=open(O+l+'/ai/fast_lane.ai','rb').read(); return np.frombuffer(b,'<f4',struct.unpack_from('<i',b,4)[0]*5,16).reshape(-1,5)[:,:3].astype(float)
ix=lambda i,N:np.asarray(i)%N if CLOSED else np.clip(i,0,N-1)      # point numbers past the ends of an open road stay at its ends
def pt(p,i):      # line points; past the ends of an open road straight on
    i=np.asarray(i); N=len(p); k=ix(i,N); o=p[k]
    return o if CLOSED else o+np.minimum(i,0)[...,None]*(p[1]-p[0])+np.maximum(i-N+1,0)[...,None]*(p[-1]-p[-2])
def key(p): c=np.floor((p-OFF)/V).astype(np.int64); return c[...,0]*D[1]*D[2]+c[...,1]*D[2]+c[...,2]
def corr(p,R=70):
    p=p[:,[0,2]]; o=p.min(0)-R-10; g=np.zeros(((p.max(0)+R+10-o)/4).astype(int)+1,bool); r=np.arange(-R,R+1,4)
    for a in r:
        for b in r:
            if a*a+b*b<=R*R: c=((p+[a,b]-o)/4).astype(int); g[c[:,0],c[:,1]]=1
    return o,g
def one(f):
    from kn5full import read,walk; o,g=corr(ai(LY[0])); r=np.random.default_rng(1); out=[]; G=[]
    for ob,M,_ in walk(read(f,False).root):
        if ob.type!=2 or not len(ob.i) or not getattr(ob,'rend',True) or ob.lod[0]>1: continue
        v=np.asarray(ob.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; I=np.asarray(ob.i).reshape(-1,3); c=((v[:,[0,2]]-o)/4).astype(int); ok=((v[:,[0,2]]>=o).all(1))&((c<g.shape).all(1)); ok[ok]=g[c[ok,0],c[ok,1]]; T=v[I[ok[I].any(1)]]
        if not len(T): continue
        if ob.name.startswith('1') and 'WALL' not in ob.name: G.append(T.astype('f4'))
        A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1)/2; n=np.minimum(np.ceil(A/.10).astype(int)+1,1500)
        for a in range(0,len(T),60000): n_=n[a:a+60000]; t=T[a:a+60000]; i=np.repeat(np.arange(len(t)),n_); u,w=r.random((2,len(i))); s=u+w>1; u[s]=1-u[s]; w[s]=1-w[s]; out.append(np.unique(key(t[i,0]+(t[i,1]-t[i,0])*u[:,None]+(t[i,2]-t[i,0])*w[:,None])))
    n=os.path.basename(f)[:-4]; np.save(VX+n+'.npy',np.unique(np.concatenate(out)) if out else np.zeros(0,np.int64)); G and np.save(VX+n+'_tri.npy',np.concatenate(G)); return n,sum(map(len,out))
def block(p,a,b):      # everything near the points a..b of the line
    m=p[ix(np.arange(a-150,b+150),len(p))]; lo,hi=m.min(0)-75,m.max(0)+75; k=[]; t=[]
    for f in glob.glob(VX+'*.npy'):
        d=np.load(f,mmap_mode='r')
        if f.endswith('_tri.npy'): x=d[:,0,0]; z=d[:,0,2]; q=(x>lo[0]-9)&(x<hi[0]+9)&(z>lo[2]-9)&(z<hi[2]+9); q.any() and t.append(np.asarray(d[q],float))
        elif len(d):
            i0,i1=np.searchsorted(d,[int((lo[0]-OFF[0])/V)*D[1]*D[2],int((hi[0]-OFF[0])/V+1)*D[1]*D[2]]); e=np.asarray(d[i0:i1]); z=(e%D[2])*V+OFF[2]; e=e[(z>lo[2])&(z<hi[2])]; len(e) and k.append(e)
    return np.unique(np.concatenate(k)),np.vstack(t)
def job(a):
    p,a,b=a; from posts import Top; from scipy.spatial import cKDTree; N=len(p); H,T=block(p,a,b); top=Top(T); at_=lambda i:pt(p,i); ln=cKDTree(at_(np.arange(a-300,b+300))[:,[0,2]])
    def hit(q): k=key(q); i=np.searchsorted(H,k); i[i>=len(H)]=0; return H[i]==k
    g_=np.array([(x,y,z) for x in(-1.3,-.65,0,.65,1.3) for y in(-.6,0,.6) for z in(-1.3,-.65,0,.65,1.3)])
    def sees(c,q):      # which targets are seen freely
        d=q-c; L=np.linalg.norm(d,axis=1); n=np.maximum(((L-2.2)/.3).astype(int),1); i=np.repeat(np.arange(len(q)),n); s=.6+.3*(np.arange(n.sum())-np.repeat(np.r_[0,np.cumsum(n)[:-1]],n)); return np.bincount(i,hit(c+d[i]*(s/L[i])[:,None]),len(q))<=1
    ST=3; cur=a; C=[]
    while cur<b:
        cand=[]; J=cur+np.array([8,16,24,32,40,50,60,72]); J=J[J<b+30]
        for j in J:
            d=at_(j+3)-at_(j-3); r=np.array([-d[2],0,d[0]])/np.hypot(d[0],d[2])
            for sd in(-1,1):
                for la in(4.8,5.8,7.2,9.5,13.,18.): cand.append((j,la,at_(j)+r*sd*la))
        j_,la_,Q=[np.array([c[k] for c in cand]) for k in range(3)]; ry=at_(j_)[:,1]-.35; y=top(Q[:,[0,2]],ry+9.); ok=(y>-1e8)&(ln.query(Q[:,[0,2]])[0]>4.5); tg=at_(np.arange(cur,min(cur+130,b+1),ST))+[0,.45,0]; best=None; P_=[]
        for i in np.flatnonzero(ok):
            for h in(1.6,2.6,4.2,6.5):
                c=np.array([Q[i,0],max(y[i],ry[i]-2.5)+h,Q[i,2]])
                if ry[i]+.8<c[1]<ry[i]+11: P_.append((c,la_[i],h))
        P_=[x for x in P_ if not hit(x[0]+g_).any()]
        for c,la,h in P_:
            if np.linalg.norm(tg[0]-c)>165: continue
            k=min(len(tg),7); e=sees(c,tg[:k])
            if not e[:2].any(): continue
            near=np.linalg.norm(tg-c,axis=1)<165; v=sees(c,tg)&near; m=np.convolve(~v,[1,1],'valid'); w=np.flatnonzero((m==2)) if len(tg)>1 else []; n=int(w[0]) if len(w) else len(tg)      # until it is lost twice in a row
            if n<1: continue
            u=np.linalg.norm(tg[:n]-c,axis=1); fr=((tg[:n]-c)*np.gradient(at_(np.arange(cur,cur+n*ST,ST)),axis=0) if n>1 else np.zeros((1,3))).sum(1)<0; s=min(n*ST*2,230)+45*fr.mean()-60*(1-v[:n].mean())-.12*u.mean()-(12 if h>5 else 0)-1.2*max(0,la-10)
            if best is None or s>best[0]: best=(s,c,n,float(v[:n].mean()))
        if best is None or best[2]*ST<9:      # tunnel or thicket: a place just above the edge of the road, for a short piece
            j=cur+12; d=at_(j+3)-at_(j-3); r=np.array([-d[2],0,d[0]])/np.hypot(d[0],d[2]); W=[(float(sees(c,tg[:9]).mean()),i,c) for i,c in enumerate(at_(j)+r*sd*la+[0,h,0] for la in(3.4,4.2,2.9) for sd in(1,-1) for h in(2.2,3.,1.6)) if not hit(c[None]+[[0,0,0],[.3,0,0],[-.3,0,0],[0,0,.3],[0,0,-.3]]).any()]; w=max(W,key=lambda x:(x[0],-x[1])) if W else (0,0,at_(j)+[0,2.8,0]); nx=min(cur+24,b); C.append((cur,nx,w[2],w[0],1)); cur=nx; continue
        nx=min(cur+best[2]*ST,b); nx=b if b-nx<9 else b-30 if b-nx<30 and nx-cur>45 else nx; C.append((cur,nx,best[1],best[3],0)); cur=nx
    return C
vf=lambda v:' ,'.join('%.4f'%x for x in v)
def write(l,p,C,cu):      # C: (a,b,place,share seen,fallback) along the line p, cu: the game's own length at each point
    N=len(p); L=[]; tot=cu[-1]
    for a,b,c,*_ in C: L+=[(a,b,c)] if b<=N else [(a,N,c),(0,b-N,c)]
    L.sort(key=lambda x:x[0]); o=['[HEADER]','VERSION=3','CAMERA_COUNT=%d'%len(L),'SET_NAME=Roadside','']
    for i,(a,b,c) in enumerate(L):
        t=p[ix(np.arange(a,b+1),N)]+[0,.45,0]; u=np.linalg.norm(t-c,axis=1); f=t[len(t)//2]-c; f/=np.linalg.norm(f); r=np.cross([0,1.,0],f); r/=np.linalg.norm(r); up=np.cross(f,r); fov=lambda d:math.degrees(2*math.atan(6/max(d,1))); mn=int(np.clip(round(fov(u.max())),5,30)); mx=int(np.clip(round(fov(u.min())),max(mn+5,25),60))
        o+=['[CAMERA_%d]'%i,'NAME=%d'%(i+1),'POSITION='+vf(c),'FORWARD='+vf(f),'UP='+vf(up),'MIN_FOV=%d'%mn,'MAX_FOV=%d'%mx,'IN_POINT=%.7f'%(cu[a]/tot),'OUT_POINT=%.7f'%(cu[b]/tot),'SHADOW_SPLIT0=10','SHADOW_SPLIT1=40','SHADOW_SPLIT2=180','NEAR_PLANE=0.5','FAR_PLANE=35000','MIN_EXPOSURE=0.45','MAX_EXPOSURE=0.55','DOF_FACTOR=0','DOF_RANGE=10000','DOF_FOCUS=0','DOF_MANUAL=0','SPLINE=','SPLINE_ROTATION=0','FOV_GAMMA=1','SPLINE_ANIMATION_LENGTH=15','IS_FIXED=0','']
    os.makedirs(O+l+'/data',exist_ok=True); open(O+l+'/data/cameras.ini','w',newline='\r\n').write('\n'.join(o)); return len(L)
if __name__=='__main__':
    os.makedirs(VX,exist_ok=True); W=int(os.environ.get('WORK',10))
    if 'vox' in sys.argv:
        [os.remove(f) for f in glob.glob(VX+'*.npy')]; F=[f for f in glob.glob(O+'*.kn5') if not any(x in os.path.basename(f) for x in('start_','_hills','_wear','_paint','_far','_mfar','landmarks'))]; F.sort(key=os.path.getsize,reverse=True)
        with ProcessPoolExecutor(W) as ex: R=list(ex.map(one,F)); print('files',len(R),'cells',sum(n for _,n in R)); sys.exit()
    import pickle; from prog import lengths; FW=[next((l for l in LY if DIR[l]==g),None) for g in(1,-1)]; A=[(l,ai(l)) if l else ('back',ai(FW[1-q])[::-1].copy()) for q,l in enumerate(FW)]; only=[int(x) for x in sys.argv[1:]]
    with ProcessPoolExecutor(W) as ex:
        J=[(q,a,min(a+CH,len(A[q][1]))) for q in(0,1) for a in range(0,len(A[q][1]),CH)]
        J=[x for i,x in enumerate(J) if not only or i in only]; R=list(ex.map(job,[(A[q][1],a,b) for q,a,b in J])); S={0:[],1:[]}
        for (q,_,_),r in zip(J,R): S[q]+=r
        for q in(0,1):
            c=S[q]; c.sort(key=lambda x:x[0]); e=np.array([(b-a)*2 for a,b,*_ in c]); c and print('forward' if q==0 else 'other way','cameras',len(c),'mean %.0f m'%e.mean(),'shortest %.0f'%e.min(),'emergency',sum(x[4] for x in c),'%.0f m'%(sum((x[1]-x[0])*2 for x in c if x[4])),'car seen %.1f %%'%(100*np.average([x[3] for x in c],weights=e)))
        if only: sys.exit()
        E=list(ex.map(lengths,[p for _,p in A]))
        if not CLOSED: [e.__setitem__(-1,0.) for e in E]      # the game does not join the end of an open road to its start
        pickle.dump((S,E),open(VX+'cams.pkl','wb'))
    for l in LY:
        p=ai(l); q=int(DIR[l]<0); N=len(p); k=int(np.linalg.norm(A[q][1]-p[0],axis=1).argmin()); assert np.abs(np.roll(A[q][1],-k,0)-p).max()<.01; cu=np.r_[0,np.cumsum(np.roll(E[q],-k))]; C=[((a-k)%N,(a-k)%N+b-a,*x) for a,b,*x in S[q]]; print(l,'cameras',write(l,p,C,cu),'length in the game %.0f m'%cu[-1])

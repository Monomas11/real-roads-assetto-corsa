# guardrails, concrete barrier, railings, timber rails -> out/x/x_rails.kn5
import sys,pickle; sys.path.insert(0,'scripts'); from xdl import *; from scipy.ndimage import gaussian_filter1d as gf
use('main','guardrail','reflector','concrete','wall_phys'); R=pickle.load(open('scratchpad/railtpl.pkl','rb')); LA,BI,TP,RF,RP,PER=[R[k] for k in('LA','BI','TP','RF','RP','PER')]; use('main',*{t[1] for t in TP}); PH=[]
def frame(C): T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; H=np.c_[-T[:,2],np.zeros(len(T)),T[:,0]]; return T,H/np.linalg.norm(H,axis=1)[:,None]
def place(C,side,L):
    T,H=frame(C); H=H*side; t=np.clip(L[:,0],0,len(C)-1.0001); a=np.minimum(t.astype(int),len(C)-2); f=(t-a)[:,None]; c=C[a]*(1-f)+C[a+1]*f; h=H[a]*(1-f)+H[a+1]*f; h/=np.linalg.norm(h,axis=1)[:,None]; tt=T[a]*(1-f)+T[a+1]*f; tt/=np.linalg.norm(tt,axis=1)[:,None]; o=(L[:,0]-t)[:,None]; p=c+tt*o+h*L[:,1:2]+up*L[:,2:3]; return v11(p,tt*L[:,3:4]+h*L[:,4:5]+up*L[:,5:6],L[:,6:8])
def path(side,a,b,e,step=1.):     # even 1 m points along the edge at distance e
    s=np.linspace(a,b,int((b-a)*4)+1); E=it(hi if side>0 else lo,s)+side*e; q=at(s,gf(E,8,mode='nearest')); L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; N=max(4,int(round(L[-1]/step))); x=np.linspace(0,L[-1],N+1); return np.interp(x,L,s),np.c_[np.interp(x,L,q[:,0]),np.interp(x,L,q[:,1])]
def ry(s,side): l=it(hi if side>0 else lo,s)-side*.15; return roady(s,l)
def rail(side,a,b,e=.62):
    sr,q=path(side,a,b,e); N=len(sr)-1; y=gf(ry(sr,side)+.6,2,mode='nearest'); x=np.arange(N+1); d=np.minimum(x,N-x); z=np.clip(1-d/4.5,0,1); drop=.8*np.where(z<.25,z*z*2,z-.125); C=np.c_[q[:,0],y-drop,q[:,1]]; nv=len(LA); V=[];I=[]
    for i in range(N+1): X=LA.copy(); X[:,0]=i; X[:,6]=i*.25; V.append(X)
    I=np.vstack([BI[:,:,0]*nv+BI[:,:,1]+i*nv for i in range(N)]); fx=lambda F:F if side>0 else F[:,::-1]; K.add('GUARDRAIL_X','guardrail',place(C,side,np.vstack(V)),fx(I),(0,1100),(1,1,0))
    for kind,mt,fl,lod,X,Fc in TP:
        for m in range(N//PER+1):
            Y=X.copy(); Y[:,0]+=m*PER; tc=np.round(Y[Fc][:,:,0].mean(1)*2)/2; lw=np.interp(tc,x,drop); ok=(tc>.6)&(tc<N-.4)&(lw<(.5 if kind=='POSTS' else .3))
            if ok.any(): w,inv=np.unique(Fc[ok],return_inverse=True); K.add('GUARDRAIL_X_'+kind,mt,place(C,side,Y[w]),fx(inv.reshape(-1,3)),lod,fl)
    mt,fl,lod,X,Fc=RF[0]
    for tc in np.arange(RP/2,N-1.5,RP):
        if np.interp(tc,x,drop)<.05: Y=X.copy(); Y[:,0]+=tc; K.add('GUARDRAIL_X_REFLECTORS',mt,place(C,side,Y),fx(Fc),lod,fl)
    H=frame(C)[1]*side; ii=np.unique(np.r_[np.arange(2,N-2,2),N-2]); PH.append((C[ii]+up*drop[ii][:,None]-H[ii]*.075,-H[ii])); g=gnd(C[:,[0,2]]); print('rail','R' if side>0 else 'L',a,b,'height over ground %.2f..%.2f'%tuple(np.nanpercentile((C[:,1]+drop-g),[2,98])))
RL=[(1,1505,1672),(1,3216,3685),(1,3885,4035),(1,5288,5303),(1,5917,6090),(1,6614,6648),(1,6898,6960),(1,8530,8580),(1,8665,8700),(1,10345,10915),(-1,6572,6640),(-1,7283,7368),(-1,7572,7628),(-1,8594,8632)]
[rail(*r) for r in RL]; pickle.dump(RL,open('scratchpad/xrails.pkl','wb'))
# concrete barrier under the rock
sr,q=path(-1,1674,1746,.55); y=gf(ry(sr,-1),2,mode='nearest'); T,H=frame(np.c_[q[:,0],y,q[:,1]]); H=-H; pr=np.array([[0,-.3],[.02,.12],[.16,.36],[.21,.86],[.43,.86],[.50,-.8]]); W=np.array([[np.array([a[0],b,a[1]])+h*u+up*v for u,v in pr] for a,b,h in zip(q,y,H)]); m=len(sr); pv=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]
for j in range(len(pr)-1):
    d=pr[j+1]-pr[j]; nl=np.array([-d[1],d[0]])/np.hypot(*d); nn=H*nl[0]+up*nl[1]; v=np.vstack([W[:,j],W[:,j+1]]); i=np.arange(m-1); g=np.vstack([np.c_[i,i+1,i+m+1],np.c_[i,i+m+1,i+m]]); t=v[g[0]]; g=g if np.cross(t[1]-t[0],t[2]-t[0])@nn[0]>0 else g[:,::-1]; K.add('1WALL_X_BARRIER','concrete',v11(v,np.vstack([nn,nn]),np.c_[np.r_[i,m-1,i,m-1]/2,np.repeat(pv[[j,j+1]],m)/2]),g,(0,0),(1,1,0))
for e,sg in((0,-1),(m-1,1)): v=W[e]; I=np.array([[0,k,k+1] for k in range(1,len(pr)-1)]); t=v[I[0]]; I=I if np.cross(t[1]-t[0],t[2]-t[0])@(T[e]*sg)>0 else I[:,::-1]; K.add('1WALL_X_BARRIER','concrete',v11(v,np.tile(T[e]*sg,(len(v),1)),pr/2),I,(0,0),(1,1,0))
PH.append((np.c_[q[:,0],y+.6,q[:,1]][::2],-H[::2]))
# pipe railing on the left of the stream bridge, timber rails before Novi Svet
def posts(side,a,b,e,step,fn): 
    sr,q=path(side,a,b,e,step); y=gnd(q); C=np.c_[q[:,0],y,q[:,1]]; T,H=frame(C); [fn(C,T,H*side,i) for i in range(len(C))]; PH.append((C[::max(1,int(4//step))]+up*.6,-H[::max(1,int(4//step))]*side))
def pipe(C,T,H,i):
    cyl('X_RAILING',C[i]-up*.2,C[i]+up*1.08,.03,.03,'metal',8,300)
    if i<len(C)-1: [cyl('X_RAILING',C[i]+up*h,C[i+1]+up*h,.025 if h<1 else .032,.025 if h<1 else .032,'metal',6,400,cap=False) for h in(.36,.72,1.06)]
def wood(C,T,H,i):
    cyl('X_TIMBER',C[i]-up*.4,C[i]+up*1.0,.075,.075,'wood',8,400)
    if i<len(C)-1: [cyl('X_TIMBER',C[i]-H[i]*.09+up*h,C[i+1]-H[i+1]*.09+up*h,.06,.06,'wood',7,500,cap=False) for h in(.45,.85)]
def beam(C,T,H,i):
    box('X_TIMBER',C[i]+up*.3,(H[i],up,T[i]),(.09,.65,.09),'wood',500)
    if i<len(C)-1: a,b=C[i]-H[i]*.16+up*.62,C[i+1]-H[i+1]*.16+up*.62; f=b-a; L_=np.linalg.norm(f); f/=L_; box('X_TIMBER',(a+b)/2,(H[i],np.cross(f,H[i]),f),(.06,.14,L_/2),'wood',600)
posts(-1,5259,5302,2.35,2.,pipe); posts(-1,5925,5983,1.0,2.5,wood); posts(-1,5993,6158,1.0,2.5,wood); posts(-1,6166,6180,.75,3.,beam); posts(-1,6190,6276,.75,3.,beam)
for C,H in PH:
    m=len(C)
    if m<2: continue
    v=np.vstack([C-up*3.5,C+up*3.3]); nn=np.vstack([H,H]); i=np.arange(m-1); f=np.vstack([np.c_[i,i+1,i+m+1],np.c_[i,i+m+1,i+m]]); t=v[f[0]]; f=f if np.cross(t[1]-t[0],t[2]-t[0])@nn[0]>0 else f[:,::-1]; K.add('1WALL_X_RAIL','wall_phys',v11(v,nn,np.zeros((2*m,2))),f,(0,0),(0,0,0))
write(K,'out/x/x_rails.kn5','idrija_x_rails')

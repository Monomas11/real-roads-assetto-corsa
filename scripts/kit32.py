# building kit for both halves: place things by half ('I'/'N'), metres s, sideways l (+ right towards Kalce)
import sys,os,re; sys.path.insert(0,'scripts'); import numpy as np; from scipy.spatial import cKDTree; from PIL import Image
from kw import Kn,v11,noise3; from kn5full import read,walk; from knlib import dds; from concurrent.futures import ProcessPoolExecutor
S32='out/stage32/'; _p=np.load('scratchpad/newP28.npy').astype(float); _z=np.load('scratchpad/xaxis.npz')
AX={'I':_p[:,[0,2]],'N':_z['P'].astype(float)}; TR={h:cKDTree(a) for h,a in AX.items()}; NR={}
for h,a in AX.items(): t=np.gradient(a,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; NR[h]=np.c_[-t[:,1],t[:,0]]
if (NR['N']*_z['rt']).sum(1).mean()<0: NR['N']=-NR['N']
def at(h,s,l):
    s=np.atleast_1d(np.asarray(s,float)); l=np.broadcast_to(np.asarray(l,float),s.shape); i=np.arange(len(AX[h])); f=lambda A:np.c_[np.interp(s,i,A[:,0]),np.interp(s,i,A[:,1])]; n=f(NR[h]); n/=np.linalg.norm(n,axis=1)[:,None]; return f(AX[h])+n*l[:,None]
def sl(h,q): q=np.atleast_2d(q); d,j=TR[h].query(q); return j,((q-AX[h][j])*NR[h][j]).sum(1),d
def _tri(f):
    k=read(S32+f); o_=[]; a=np.vstack([AX['I'][::20],AX['N'][::20]]); T=cKDTree(a)
    for o,_,_ in walk(k.root):
        if o.type==2 and len(o.i) and re.match(r'\d+(ROAD|GRASS|GRAVEL|ROCK|SAND|KERB)',o.name):
            t=o.v[o.i][:,:,:3].astype(float); d=T.query(t.mean(1)[:,[0,2]])[0]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); t=t[(d<420)&(abs(n[:,1])>1e-6)]; o_.append(np.c_[t.reshape(-1,9),np.full(len(t),1. if 'ROAD' in o.name else 0.)])
    return np.vstack(o_) if o_ else np.zeros((0,10))
def _load():
    c='scratchpad/kitgnd.npy'
    if os.path.exists(c): return np.load(c)
    with ProcessPoolExecutor(5) as ex: G=np.vstack(list(ex.map(_tri,['idrija_main.kn5','idrija_junctions.kn5','kalce_ground.kn5','kalce_details.kn5','idrija_village.kn5'])))
    np.save(c,G); return G
_G=None
def _grid():      # cells of 6 m -> triangles that touch them
    global _G,_C0,_NC,_st,_ix
    A=_load(); _G=A[:,:9].reshape(-1,3,3); lo=_G[:,:,[0,2]].min(1); hi=_G[:,:,[0,2]].max(1); _C0=lo.min(0); a=((lo-_C0)//6).astype(int); b=((hi-_C0)//6).astype(int); _NC=b.max(0)+2; k=[];v=[]; m=b-a
    for dx in range(int(m[:,0].max())+1):
        for dz in range(int(m[:,1].max())+1):
            w=np.where((m[:,0]>=dx)&(m[:,1]>=dz))[0]
            if len(w): k.append((a[w,0]+dx)*_NC[1]+a[w,1]+dz); v.append(w)
    k=np.concatenate(k); v=np.concatenate(v); o=np.argsort(k,kind='stable'); _ix=v[o]; _st=np.searchsorted(k[o],np.arange(_NC[0]*_NC[1]+1))
def gnd(q,cap=None):      # top ground at x,z (nan outside); cap = highest height allowed
    if _G is None: _grid()
    q=np.atleast_2d(np.asarray(q,float)); y=np.full(len(q),np.nan); c=((q-_C0)//6).astype(int); ok=((c>=0)&(c<_NC-1)).all(1); K=np.where(ok,c[:,0]*_NC[1]+c[:,1],0); n=np.where(ok,_st[K+1]-_st[K],0)
    for a in range(0,len(q),20000):
        e=slice(a,a+20000); ne=n[e]; t=ne.sum()
        if not t: continue
        r=np.repeat(np.arange(len(ne)),ne); of=np.arange(t)-np.repeat(np.cumsum(ne)-ne,ne); T=_G[_ix[_st[K[e]][r]+of]]; x=q[e][r]; A,B,C=T[:,0],T[:,1],T[:,2]; d=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]); u=((B[:,2]-C[:,2])*(x[:,0]-C[:,0])+(C[:,0]-B[:,0])*(x[:,1]-C[:,2]))/d; v=((C[:,2]-A[:,2])*(x[:,0]-C[:,0])+(A[:,0]-C[:,0])*(x[:,1]-C[:,2]))/d; h=u*A[:,1]+v*B[:,1]+(1-u-v)*C[:,1]; g=(u>-1e-5)&(v>-1e-5)&(u+v<1.00001)
        if cap is not None: g&=h<np.broadcast_to(cap,len(q))[e][r]
        o=np.full(len(ne),-1e9); np.maximum.at(o,r[g],h[g]); y[e]=np.where(o>-1e8,o,np.nan)
    return y
MT={}; TEX={}
def mat(nm,pic,sh='ksPerPixel',bl=0,am=.15,di=.2,sp=.02,ex=8,fmt='DXT1',cov=None): t='k32_%s.dds'%nm.lower(); MT[nm]=(nm,sh,bl,am,di,sp,ex,t); TEX[t]=dds(Image.open('scratchpad/p32_%s.png'%pic),fmt,cov)
def borrow(nm,f,old=None):
    k=read(S32+f); m=[m for m in k.mats if m.name==(old or nm)][0]; t=m.samp['txDiffuse']; p=m.props; MT[nm]=(nm,m.shader,m.blend,p['ksAmbient'],p['ksDiffuse'],p['ksSpecular'],p['ksSpecularEXP'],t); TEX[t]=k.tex[t][1]
def stdmats():
    for a,b in(('KT_CONCOLD','concold'),('KT_CONCNEW','concnew'),('KT_CONCMID','concmid'),('KT_STONE','stonewall'),('KT_DRY','drywall'),('KT_ASHLAR','ashlar'),('KT_WGREY','woodgrey'),('KT_WDARK','wooddark'),('KT_WNEW','woodnew'),('KT_LOGS','logends'),('KT_HEAP','gravelheap'),('KT_RIPRAP','riprap'),('KT_FLAT','flat'),('KT_BLOCKS','blocks')): mat(a,b)
    mat('KT_NET','net','ksPerPixel',1,sp=.05,fmt='DXT5'); borrow('DET_TUFT','idrija_details.kn5'); borrow('DET_BUSH','idrija_details.kn5'); borrow('RE_PLANT','idrija_edges.kn5'); borrow('guardrail','idrija_main.kn5'); borrow('HX_GREEN','kalce_houses.kn5'); borrow('HX_HEDGE','kalce_houses.kn5')
    if os.path.exists('data/maize.png'): MT['KT_MAIZE']=('KT_MAIZE','ksTree',0,.18,.168,0.,10,'c_maize.dds'); TEX['c_maize.dds']=dds(Image.open('data/maize.png'),'DXT5',1)
FL=dict(zip('white yellow red blue green black grey silver brown tan cream dark orange sky lime pale mid iron umber plaster brick olive slate hivis'.split(),range(24)))
def fc(n): i=FL[n]; return np.array([(i%8+.5)/8,(i//8+.5)/8])
OFF=[True]; _RT=None
def onroad(q,tol=.22):      # is x,z on a driven surface?
    global _RT
    if _RT is None: _RT=cKDTree(np.load('scratchpad/roadras.npz')['q'])
    return np.isfinite(_RT.query(np.atleast_2d(q),distance_upper_bound=tol)[0])
class Kit(Kn):
    log=None
    def tri(k,g,m,P,I,uv,lod=700,N=None,cast=1):
        P=np.asarray(P,float); I=np.asarray(I).reshape(-1,3); uv=np.asarray(uv,float); t=P[I]
        if N is None: n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); L=np.linalg.norm(n,axis=1); w=L>1e-9; t,n,I=t[w],n[w]/L[w][:,None],I[w]; k.add(g,m,v11(t.reshape(-1,3),np.repeat(n,3,0),uv[I].reshape(-1,2)),np.arange(len(I)*3).reshape(-1,3),(0,lod),(cast,1,0))
        else: k.add(g,m,v11(P,N,uv),I,(0,lod),(cast,1,0))
    def quad(k,g,m,q,sc=1.,uv=None,lod=700,out=None,two=False,cast=1):      # q: 4 corners
        q=np.asarray(q,float); n=np.cross(q[1]-q[0],q[2]-q[0])+np.cross(q[2]-q[0],q[3]-q[0]); I=[(0,1,2),(0,2,3)]
        if out is not None and n@np.asarray(out,float)<0: I=[(0,2,1),(0,3,2)]
        if uv is None: a=np.linalg.norm(q[1]-q[0]); b=np.linalg.norm(q[3]-q[0]); uv=np.array([(0,b),(a,b),(a,0),(0,0)])/sc
        elif isinstance(uv,str): uv=np.tile(fc(uv),(4,1))+np.array([(-.03,.03),(.03,.03),(.03,-.03),(-.03,-.03)])
        k.tri(g,m,q,I,uv,lod,cast=cast)
        if two: k.tri(g,m,q,[i[::-1] for i in I],uv,lod,cast=cast)
    def box(k,g,m,c,d,yaw_v,y0,y1,sc=1.,uv=None,lod=700,bot=False,cast=1):     # centre x,z; half sizes (along,across); along vector
        c=np.asarray(c,float); u=np.asarray(yaw_v,float); u=u/np.linalg.norm(u); w=np.array([-u[1],u[0]]); a,b=d; R=[c+u*a*i+w*b*j for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; L=[np.array([p[0],y0,p[1]]) for p in R]; H=[np.array([p[0],y1,p[1]]) for p in R]; C=np.array([c[0],(y0+y1)/2,c[1]])
        for i in range(4): j=(i+1)%4; q=[L[i],L[j],H[j],H[i]]; k.quad(g,m,q,sc,uv,lod,np.mean(q,0)-C,cast=cast)
        k.quad(g,m,H,sc,uv,lod,(0,1,0),cast=cast)
        if bot: k.quad(g,m,L,sc,uv,lod,(0,-1,0),cast=cast)
    def beam(k,g,m,a,b,w,h=None,uv=None,sc=1.,lod=500,cast=1):    # square bar between two points
        a,b=np.asarray(a,float),np.asarray(b,float); h=h or w; t=(b-a)/max(np.linalg.norm(b-a),1e-6); r=np.array([1.,0,0]) if abs(t[1])>.95 else np.cross(t,[0,1,0]); r/=np.linalg.norm(r); v=np.cross(r,t); c=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; A=[a+r*x+v*y for x,y in c]; B=[b+r*x+v*y for x,y in c]; C=(a+b)/2
        for i in range(4): j=(i+1)%4; q=[A[i],B[i],B[j],A[j]]; k.quad(g,m,q,sc,uv,lod,np.mean(q,0)-C,cast=cast)
        k.quad(g,m,A,sc,uv,lod,-t,cast=cast); k.quad(g,m,B,sc,uv,lod,t,cast=cast)
    def tube(k,g,m,a,b,r,uv='grey',n=8,lod=500,r2=None,cap=False,cast=1):
        a,b=np.asarray(a,float),np.asarray(b,float); t=(b-a)/max(np.linalg.norm(b-a),1e-6); x=np.cross(t,[1.,0,0] if abs(t[1])>.9 else [0,1.,0]); x/=np.linalg.norm(x); y=np.cross(t,x); an=np.arange(n+1)/n*2*np.pi; N=np.cos(an)[:,None]*x+np.sin(an)[:,None]*y; r2=r if r2 is None else r2; P=np.vstack([a+N*r,b+N*r2]); L=np.linalg.norm(b-a); U=np.tile(fc(uv),(2*n+2,1)) if isinstance(uv,str) else np.vstack([np.c_[an/6.283*uv[0],np.zeros(n+1)],np.c_[an/6.283*uv[0],np.full(n+1,L*uv[1])]]); I=[]
        for i in range(n): I+=[(i,i+1,n+1+i),(i+1,n+2+i,n+1+i)]
        I=np.array(I); T=P[I]; f=(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])*np.vstack([N,N])[I[:,0]]).sum(1)<0; I[f]=I[f][:,::-1]; k.tri(g,m,P,I,U,lod,np.vstack([N,N]),cast)
        if cap:
            for p,s_,q in((a,-t,r),(b,t,r2)): V=np.vstack([p,p+N*q]); J=[(0,i+1,i+2) for i in range(n)]; T=V[list(J[0])]; J=[j[::-1] for j in J] if np.cross(T[1]-T[0],T[2]-T[0])@s_<0 else J; k.tri(g,m,V,J,np.tile(fc(uv),(n+2,1)) if isinstance(uv,str) else np.vstack([[.5,.5],.5+.5*np.c_[np.cos(an),np.sin(an)]]),lod,cast=cast)
    def line(k,h,s0,s1,l,step=1.):    # points along the road, l number or [(s,l),..]
        s=np.linspace(s0,s1,max(2,int(np.ceil(abs(s1-s0)/step))+1)); L=np.full(len(s),float(l)) if np.isscalar(l) else np.interp(s,[a for a,_ in l],[b for _,b in l]); return s,L,at(h,s,L)
    def run(k,g,m,P,prof,y,sc=1.,side=None,lod=700,ends=True,uv=None,cast=1):   # push a profile [(out,up),..] along points P(x,z); out along side normals
        P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]] if side is None else side; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; pr=np.asarray(prof,float); n=len(pr); V=np.array([[(*(p+nn*o)[:1],yy+u,(p+nn*o)[1]) for o,u in pr] for p,nn,yy in zip(P,N,y)]); D=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; cen=V.mean(1)
        for j in range(n-1):
            q=np.stack([V[:-1,j],V[1:,j],V[1:,j+1],V[:-1,j+1]],1); f=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); e=(pr[j+1]-pr[j])[::-1]*[-1,1]; o=N[:-1]*e[0]; out=np.c_[o[:,0],np.full(len(o),e[1]),o[:,1]]; bad=(f*out).sum(1)<0; UV=np.stack([np.c_[L[:-1],np.full(len(L)-1,D[j])],np.c_[L[1:],np.full(len(L)-1,D[j])],np.c_[L[1:],np.full(len(L)-1,D[j+1])],np.c_[L[:-1],np.full(len(L)-1,D[j+1])]],1)/sc
            if isinstance(uv,str): UV=np.broadcast_to(fc(uv),UV.shape)
            b=np.arange(len(q))*4; I=np.vstack([np.c_[b,b+1,b+2],np.c_[b,b+2,b+3]]); w=np.r_[bad,bad]; I[w]=I[w][:,::-1]; k.tri(g,m,q.reshape(-1,3),I,UV.reshape(-1,2),lod,cast=cast)
        if ends and n>2:
            for v,s_ in((V[0],-1),(V[-1],1)):
                t=T[0 if s_<0 else -1]*s_; J=[(0,i,i+1) for i in range(1,n-1)]; J=[j[::-1] if np.cross(v[j[1]]-v[j[0]],v[j[2]]-v[j[0]])@np.array([t[0],0,t[1]])<0 else j for j in J]; k.tri(g,m,v,J,pr/sc if not isinstance(uv,str) else np.tile(fc(uv),(n,1)),lod,cast=cast)
    def cards(k,m,p,w,h,yaw,cell,ncell,sink=.06,lod=260,cross=2,up=None):    # plants: crossed cards. p n x 3
        p=np.asarray(p,float)
        if OFF[0] and len(p): z_=~onroad(p[:,[0,2]]); p=p[z_]; w,h,yaw,cell=[np.broadcast_to(a_,z_.shape)[z_] for a_ in(w,h,yaw,cell)]; up=None if up is None else up[z_]
        n=len(p)
        for c in range(cross):
            a=yaw+np.pi*c/cross; d=np.c_[np.cos(a),0*a,np.sin(a)]*(w/2)[:,None]; b=p-[0,1,0]*(sink*h)[:,None]; t=np.zeros_like(p); t[:,1]=h; t=t if up is None else up*h[:,None]; V=np.stack([b-d,b+d,b+d+t,b-d+t],1); u0,u1=cell/ncell+.004,(cell+1)/ncell-.004; U=np.stack([np.c_[u0,0*u0+.995],np.c_[u1,0*u0+.995],np.c_[u1,0*u0+.01],np.c_[u0,0*u0+.01]],1); nn=np.tile([0,1.,0],(n*4,1)); b_=np.arange(n)*4; I=np.vstack([np.c_[b_,b_+1,b_+2],np.c_[b_,b_+2,b_+3]]); I=np.vstack([I,I[:,::-1]]); k.add('KP_PLANT',m,v11(V.reshape(-1,3),nn,U.reshape(-1,2)),I,(0,lod),(0,1,0))
    def save(k,f,root):
        u={q[1] for q in k.d}; mt=[MT[m] for m in MT if m in u]; (os.path.exists('out/d32/'+f) and os.remove('out/d32/'+f)); k.write('out/d32/'+f,root,{t:TEX[t] for t in {m[7] for m in mt}},mt)
if __name__=='__main__':
    import time; t=time.time(); 
    for h,a,b in(('I',100,8300),('N',200,11400)):
        for l in(-12,-5,0,5,12): s=np.arange(a,b,5.); y=gnd(at(h,s,l)); print(h,l,'no ground',int(np.isnan(y).sum()),'of',len(s),'median height over axis %.2f'%np.nanmedian(y-gnd(at(h,s,0))))
    print('%.0f s'%(time.time()-t))

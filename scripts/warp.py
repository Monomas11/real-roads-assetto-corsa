# one smooth sideways shift of everything near the road; writes out/w_main.kn5, out/w_details.kn5, traffic json
import sys,re,json,os; sys.path.insert(0,'scripts'); from geo import *; from kn5full import read,walk
from scipy.ndimage import gaussian_filter1d as gf,minimum_filter1d as mnf; from scipy.interpolate import PchipInterpolator as PC
SM,SD='out/main.kn5','out/v3_details.kn5'
if not os.path.exists(SD): open(SD,'wb').write(open(T+'/idrija_details.kn5','rb').read())
P=np.load('scratchpad/P0.npy'); n=len(P); idx=np.arange(n)
Q=P[:,[0,2]].astype(float); tg=gf(np.gradient(Q,axis=0),2,axis=0); tg/=np.linalg.norm(tg,axis=1)[:,None]; rt=np.c_[-tg[:,1],tg[:,0]]
def proj(x):
    d0,j=tr.query(x,distance_upper_bound=16); ok=np.isfinite(d0); j=np.where(ok,j,0); s=j.astype(float); best=np.full(len(x),1e9)
    for a in(j-1,j):
        a=np.clip(a,0,n-2); e=Q[a+1]-Q[a]; t=np.clip(((x-Q[a])*e).sum(1)/(e*e).sum(1),0,1); dd=np.linalg.norm(x-Q[a]-t[:,None]*e,axis=1); b=dd<best; best=np.where(b,dd,best); s=np.where(b,a+t,s)
    i=np.clip(s.astype(int),0,n-2); f=(s-i)[:,None]; N=rt[i]*(1-f)+rt[i+1]*f; N/=np.linalg.norm(N,axis=1)[:,None]; c=Q[i]*(1-f)+Q[i+1]*f; return ok,s,((x-c)*N).sum(1),N
km=read(SM)
def tab(rx):
    v=np.vstack([o.v[:,[0,2]] for o,_,_ in walk(km.root) if o.type==2 and re.match(rx,o.name)]).astype(float); ok,s,l,_=proj(v); a=np.argsort(s[ok]); return s[ok][a],l[ok][a]
As,Al=tab(r'ROADLINES_\d+$'); Rs,Rl=tab(r'1ROAD_\d+$')
L0,R0,C0,e0,e1=[np.full(n,np.nan) for _ in range(5)]
for s in range(n):
    q=np.sort(Al[np.searchsorted(As,s-1.6):np.searchsorted(As,s+1.6)])
    if len(q)>3:
        g=np.array([x.mean() for x in np.split(q,np.where(np.diff(q)>.25)[0]+1)]); a,b,c=g[g<(-3.2 if 2856<s<3440 else -1.9)],g[g>1.9],g[abs(g)<1.2]
        if len(a): L0[s]=a[0]
        if len(b): R0[s]=b[-1]
        if len(c)==1: C0[s]=c[0]
    q=Rl[np.searchsorted(Rs,s-1.1):np.searchsorted(Rs,s+1.1)]; q=q[abs(q)<9]
    if len(q)>3: e0[s],e1[s]=q.min(),q.max()
fill=lambda x:np.interp(idx,idx[np.isfinite(x)],x[np.isfinite(x)]); eL,eR=gf(fill(e0),2),gf(fill(e1),2)
miss=gf((~np.isfinite(L0)).astype(float),6)>.7; miss[2700:3520]=False; C0[2790:3500]=np.nan; C0=gf(fill(C0),2); L0=np.where(miss,np.nan,L0); L0=fill(L0); R0=gf(fill(R0),2); L0=np.where(miss,np.minimum(np.maximum(eL+.5,2*C0-R0),-2),L0); L0=gf(L0,3)
print('no left line at',[(int(g[0]),int(g[-1])) for g in np.split(idx[miss],np.where(np.diff(idx[miss])>1)[0]+1) if len(g)])
tgt=np.load('scratchpad/lines.npz')['tgt'].copy(); w=np.clip((idx-7900)/80,0,1); tgt=tgt*(1-w)+5.9*w; b=np.exp(-.5*((idx-3620)/35.)**2); tgt=tgt*(1-b)+6.6*b; b=np.exp(-.5*((idx-2765)/20.)**2); tgt=tgt*(1-b)+6.5*b; tgt=gf(tgt,8)
SH=.36
TB={2790:(0,0,0,7.0),2830:(0,0,0,8.6),2870:(3.7,4.0,3.0,10.7),2900:(4.0,4.4,2.9,11.3),2960:(3.5,3.2,3.4,10.1),3030:(3.0,2.95,2.75,8.7),3100:(4.25,3.9,4.1,12.25),3170:(3.6,3.6,3.5,10.7),3240:(3.9,3.6,3.35,10.85),3300:(3.25,2.85,2.95,9.05),3360:(3.4,3.0,3.1,9.5),3400:(3.4,2.7,3.0,9.1),3420:(3.4,2.4,2.9,8.7),3480:(0,0,0,6.7),3520:(0,0,0,6.2)}
kS=np.array(list(TB)); tot=gf(PC(kS,[v[3] for v in TB.values()],extrapolate=False)(np.clip(idx,2790,3520)),5); k3=[a for a in TB if TB[a][0]]; W=[PC(k3,[TB[a][i] for a in k3])(np.clip(idx,k3[0],k3[-1])) for i in range(3)]; W=[x*tot/sum(W) for x in W]
W3=np.clip(np.minimum((idx-2760)/45,(3530-idx)/45),0,1); W3=gf(W3*W3*(3-2*W3),4)
nR=W3*(eR-SH)+(1-W3)*(C0+tgt/2); nL=W3*(eR-SH-tot)+(1-W3)*(C0-tgt/2)
bay=lambda x:gf(np.clip((x-1.3)/1.0,0,1),4); tl,t2=bay(L0-eL),bay(eR-R0); neL=(1-tl)*(nL-SH)+tl*np.minimum(nL-SH,eL); neR=(1-t2)*(nR+SH)+t2*np.maximum(nR+SH,eR); neR=W3*eR+(1-W3)*neR
end=gf(np.clip(np.minimum((idx-30)/40,(8475-idx)/50),0,1),5); end[:25]=0; end[8480:]=0
dL,dR,dEL,dER=[gf(v,7)*end for v in(nL-L0,nR-R0,neL-eL,neR-eR)]
dEL=np.where(end>.99,np.minimum(dEL,L0+dL-.32-eL),dEL); dER=np.where(end>.99,np.maximum(dER,R0+dR+.32-eR),dER)
D0=PC([2830,2844,2856,2880,2900,2950,3000,3050,3100,3150,3200,3250,3300,3350,3400,3412,3430],[-1.39,-1.6,-1.75,-2.1,-2.32,-2.34,-2.69,-2.48,-1.78,-2.25,-2.36,-1.91,-2.45,-2.94,-2.56,-2.3,-2.0])(np.clip(idx,2830,3430)); H0=PC([2830,2856,2880,2900,2950,3000,3050,3100,3150,3200,3250,3300,3350,3400,3430],[.3,1.02,.75,.59,.58,.12,.29,1.16,.64,.49,.99,.45,-.01,.4,.3])(np.clip(idx,2830,3430))
i3=np.clip(np.minimum((idx-2825)/40,(3435-idx)/40),0,1); i3=gf(i3,4); lin=lambda x:dL+(dR-dL)*(x-L0)/(R0-L0); dD=gf((1-i3)*lin(D0)+i3*(nR-W[2]-W[1]-D0),6); dH=gf((1-i3)*lin(H0)+i3*(nR-W[2]-H0),6); is3=(idx>2805)&(idx<3455)
lim=[]
for sd in(-1,1):
    m=np.full(n,13.5)
    for l in np.arange(5,13.5,.25): j=tr.query(Q+rt*l*sd)[1]; m[(abs(j-idx)>8)&(m==13.5)]=l
    lim.append(gf(mnf(m,25),6)-.3)
con=np.where(is3,.6,1.); 
def anchors(side):
    e,d=(eL,dEL) if side<0 else (eR,dER); c=1.0 if side>0 else 1.0-.4*W3; a=abs(e)+c; dec=np.where(True,5-1.8*W3*(side<0),5); dec=np.maximum(dec,1.8*abs(d)); f=np.minimum(a+dec,lim[0 if side<0 else 1]); return side*np.minimum(a,f-1.),side*f
aL,fL=anchors(-1); aR,fR=anchors(1); Z=np.zeros(n); q=.11
A2=([fL,aL,eL,L0-q,L0+q,C0-.25,C0+.25,R0-q,R0+q,eR,aR,fR],[Z,dEL,dEL,dL,dL,Z,Z,dR,dR,dER,dER,Z]); A3=([fL,aL,eL,L0-q,L0+q,D0-.27,D0+.27,H0-q,H0+q,R0-q,R0+q,eR,aR,fR],[Z,dEL,dEL,dL,dL,dD,dD,dH,dH,dR,dR,dER,dER,Z])
def pw(A,s,l):
    i=np.clip(s.astype(int),0,n-2); f=s-i; X=np.stack([a[i]*(1-f)+a[i+1]*f for a in A[0]]); X=np.maximum.accumulate(X,0); Y=np.stack([a[i]*(1-f)+a[i+1]*f for a in A[1]]); out=np.zeros(len(s))
    for a in range(len(X)-1): m=(l>=X[a])&(l<X[a+1]); u=(l-X[a])/np.maximum(X[a+1]-X[a],1e-9); out=np.where(m,Y[a]+(Y[a+1]-Y[a])*u,out)
    return out
b3=gf(is3.astype(float),4)
def shift(s,l):
    f=np.interp(s,idx,b3); r=pw(A2,s,l)*(1-f); k=f>1e-4; r[k]+=pw(A3,s[k],l[k])*f[k]; return r
def warp(xz):
    x=np.asarray(xz,float); ok,s,l,N=proj(x); d=np.where(ok,shift(s,l),0.); return x+N*d[:,None],d
if __name__=='__main__':
    for nm,v in(('left line',dL),('left edge',dEL),('right line',dR),('right edge',dER)): print(nm,'%.2f..%.2f m, steepest %.3f per m'%(v.min(),v.max(),abs(np.diff(v)).max()))
    ss=np.repeat(idx.astype(float),241); ll2=np.tile(np.linspace(-12,12,241),n); g=(ll2+shift(ss,ll2)).reshape(n,241); print('order kept: smallest spacing ratio %.2f'%(np.diff(g,axis=1).min()/.1),'at s',np.unravel_index(np.diff(g,axis=1).argmin(),(n,240)),'below .3 at s',[(int(a[0]),int(a[-1])) for z_ in [np.where(np.diff(g,axis=1).min(1)<.03)[0]] for a in np.split(z_,np.where(np.diff(z_)>3)[0]+1) if len(a)])
    fixed=re.compile(r'(1WALL_)?(AUTO_|D5_HOUSE|D2_HOUSE)')
    for src,dst in((SM,'out/w_main.kn5'),(SD,'out/w_details.kn5')):
        d=open(src,'rb').read(); b=bytearray(d); k=read(src); base=None; mv=0; cnt=0
        for o,_,_ in walk(k.root):
            if o.type!=2 or fixed.match(o.name): continue
            nx,dd=warp(o.v[:,[0,2]]); m=abs(dd)>.0005
            if not m.any(): continue
            nv=o.v.copy(); nv[m,0]=nx[m,0]; nv[m,2]=nx[m,1]; root=o.v
            while isinstance(root.base,np.ndarray): root=root.base
            at=o.v.__array_interface__['data'][0]-np.frombuffer(root.base,'u1').__array_interface__['data'][0]; assert d[at:at+44]==o.v[:1].tobytes(); b[at:at+o.v.nbytes]=nv.astype('<f4').tobytes()
            p=at+o.v.nbytes+4+o.i.size*2+16; assert struct.unpack_from('<4f',d,p)==o.sphere; r=np.linalg.norm(nv[:,:3]-np.array(o.sphere[:3]),axis=1).max(); struct.pack_into('<f',b,p+12,max(o.sphere[3],float(r)+.02)); mv+=int(m.sum()); cnt+=1
        open(dst,'wb').write(b); print(dst,'meshes',cnt,'verts',mv,'same size',len(b)==len(d))
    np.savez('scratchpad/warp.npz',L0=L0,R0=R0,eL=eL,eR=eR,dL=dL,dR=dR,dEL=dEL,dER=dER,C0=C0,D0=D0,H0=H0,dD=dD,dH=dH,i3=i3,tot=tot)
    for s in(150,300,500,800,1200,1660,2050,2250,2700,2830,2900,2960,3030,3100,3170,3240,3300,3360,3420,3480,3750,4000,4500,4800,5300,5600,5900,6350,6600,6900,7150,7650,8120,8260): print(s,'asphalt %.2f->%.2f lines %.2f->%.2f edges %.2f %.2f'%(eR[s]-eL[s],eR[s]+dER[s]-eL[s]-dEL[s],R0[s]-L0[s],R0[s]+dR[s]-L0[s]-dL[s],eL[s]+dEL[s],eR[s]+dER[s]),end=' | ')

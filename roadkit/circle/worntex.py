# worntex.py : draws the two pictures of the wear layer (all computed, no photos) -> data/worn_crack.png, data/worn_edge.png.   Both repeat every 8 m along the road (u).
# worn_crack 2048x2048 = 8 x 8 m, rows in metres from the top: WEB wide 0-2.4, web band 2.5-3.9 and 4.0-5.4, long cracks 5.5-6.1, 6.1-6.7, 6.7-7.3, sealed 7.3-7.9
# worn_edge  2048x2048 = 8 m x 4 rows of 1.1 m (top of a row = towards the road): gravel, earth with leaves, earth with grass, broken asphalt rim
import numpy as np, sys; from PIL import Image; from scipy.spatial import cKDTree; from scipy.ndimage import gaussian_filter as G, zoom
N=2048; M=N/8.; R=np.random.default_rng(18)
def noise(h,w,cell,seed,oct=4):      # repeats sideways, values about -1..1
    r=np.random.default_rng(seed); o=np.zeros((h,w)); a=1.
    for k in range(oct):
        nx=max(2,int(round(w/(cell*M)*2**k))); c=w/nx; ny=int(h/c)+4; g=r.normal(size=(ny,nx)); y=np.arange(h)/c+1; x=np.arange(w)/c; iy=y.astype(int); ix=x.astype(int)%nx; f=lambda t:t*t*(3-2*t); fy=f(y%1)[:,None]; fx=f(x%1)[None]; j=(ix+1)%nx
        o+=a*((g[iy][:,ix]*(1-fx)+g[iy][:,j]*fx)*(1-fy)+(g[iy+1][:,ix]*(1-fx)+g[iy+1][:,j]*fx)*fy); a*=.55
    return o/1.15
def cells(h,cell,seed,wob):      # distance to the border of irregular cells in pixels (periodic sideways)
    r=np.random.default_rng(seed); W=N; n=int(h*W/(cell*M)**2); p=np.c_[r.uniform(-.2*h,1.2*h,int(n*1.4)),r.uniform(0,W,int(n*1.4))]; p=np.vstack([p,p+[0,W],p-[0,W]]); y,x=np.mgrid[:h,:W].astype(float); y+=noise(h,W,.6,seed+1,2)*wob*M+noise(h,W,.05,seed+3,2)*.006*M; x+=noise(h,W,.6,seed+2,2)*wob*M+noise(h,W,.05,seed+4,2)*.006*M
    q=np.c_[y.ravel(),x.ravel()]; d,i=cKDTree(p).query(q,k=2,workers=6); a,b=p[i[:,0]],p[i[:,1]]; m=b-a; e=((a+b)/2-q); return abs((e*m).sum(1)/np.linalg.norm(m,axis=1)).reshape(h,W)
def line(d,w): return np.clip(w-d+.6,0,1)
def web(h,seed,edge):      # large cells everywhere, small ones where it is worst; fades out ragged at both sides and has weaker places along the way
    w=N; y=np.arange(h)[:,None]/M; H=h/M; big=cells(h,.40,seed,.05); sm=cells(h,.17,seed+10,.02); z=noise(h,w,1.1,seed+20); sidef=np.minimum(y,H-y)/edge; bad=np.clip(z*.9+sidef-.55+.15,-1,1.4)
    a=line(big,1.3+noise(h,w,.5,seed+3)*.7+.5*np.clip(bad,0,1))*np.clip(sidef*1.6+z*.8+.15,0,1)*.88; b=line(sm,.85+.8*np.clip(bad,0,1)+noise(h,w,.4,seed+4)*.35)*np.clip(bad*1.7,0,1)*.85
    return np.clip(np.maximum(a,b)*np.clip(np.minimum(y,H-y)/.13,0,1),0,1), np.clip(bad,0,1)
A=np.zeros((N,N)); C=np.zeros((N,N,3))+np.array([38,36,34]); Z=lambda m:int(round(m*M))
for y0,H,sd,ed in((0,2.4,100,.6),(2.5,1.4,200,.42),(4.0,1.4,300,.42)):
    a,bad=web(Z(H),sd,ed); s=slice(Z(y0),Z(y0)+Z(H)); dust=np.clip(G(a,3.2,mode=('constant','wrap'))*.9,0,1)*.30; A[s]=np.maximum(a*.84,dust); k=(a*.84>=dust)[...,None]; C[s]=np.where(k,C[s],np.array([74,70,64]))      # a little dirt around the cracks
def wander(y0,H,seed,w0,br):      # one long crack with branches and doubled places
    r=np.random.default_rng(seed); h=Z(H); a=np.zeros((h,N)); x=np.arange(N); f=lambda s,c:noise(4,N,c,s)[1]
    c=h/2+f(seed,1.5)*.10*M+f(seed+1,.18)*.022*M; yy=np.arange(h)[:,None]; w=np.clip(w0*(1+.5*f(seed+2,.6)),.55,9); a=np.maximum(a,np.clip(w-abs(yy-c)+.6,0,1)*np.clip(1.1+f(seed+3,1.)*.35,.45,1))
    for _ in range(br):
        x0=r.integers(0,N); L=int(r.uniform(.10,.5)*M); g=r.choice([-1,1]); sl=r.uniform(.3,1.6)*g; dr=r.choice([-1,1]); t=np.arange(L); X=(x0+dr*t)%N; cy=c[x0]+sl*t*np.linspace(1,.6,L)+G(np.cumsum(r.normal(0,1.1,L)),1.5)*1.; ww=np.linspace(1.35,.35,L)
        for j in range(L):
            lo,hi=int(cy[j]-3),int(cy[j]+4); q=np.arange(max(lo,0),min(hi,h)); a[q,X[j]]=np.maximum(a[q,X[j]],np.clip(ww[j]-abs(q-cy[j])/1.25+.5,0,1)*.85)
    e=np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]; return a*np.clip(e/6,0,1)
for y0,sd,w0,br in((5.5,11,1.5,26),(6.1,22,2.2,16),(6.7,33,1.2,38)):
    a=wander(y0,.6,sd,w0,br); s=slice(Z(y0),Z(y0)+a.shape[0]); d=np.clip(G(a,3,mode=('constant','wrap')),0,1)*.3; A[s]=np.maximum(a*.95,d); C[s]=np.where((a*.95>=d)[...,None],C[s],np.array([74,70,64]))
a=wander(7.3,.6,44,8.,0); s=slice(Z(7.3),Z(7.3)+a.shape[0]); A[s]=a*.9; C[s]=np.array([30,30,32])      # sealed with tar
im=np.dstack([np.clip(C,0,255),A*255]).astype(np.uint8); Image.fromarray(im,'RGBA').save('data/worn_crack.png')
# ---- edges
h=N//4; y=(np.arange(h)[:,None]+.5)/h*1.1; O=np.zeros((N,N,4))
def pebbles(h,cell,seed): 
    r=np.random.default_rng(seed); n=int(h*N/(cell*M)**2); p=np.c_[r.uniform(0,h,n),r.uniform(0,N,n)]; P=np.vstack([p,p+[0,N],p-[0,N]]); yy,xx=np.mgrid[:h,:N]; q=np.c_[yy.ravel()*(1.1*M/h),xx.ravel()]; PP=P*[1.1*M/h,1]; d,i=cKDTree(PP).query(q,k=1,workers=6); i%=n; s=r.uniform(.55,1.,n); dd=d.reshape(h,N)/(cell*M*.62*s[i].reshape(h,N)); ph=np.arctan2(q[:,0]-PP[i,0],1e-6+q[:,1]-P[i,1]).reshape(h,N); return np.clip(1.25-dd,0,1),r.normal(0,1,n)[i].reshape(h,N),np.sin(ph)
fine=np.random.default_rng(5).normal(0,1,(h,N))
for row,(cols,reach,seed) in enumerate((((146,139,127),.0,500),((86,76,62),.0,600),((84,82,52),.0,700))):
    b=.43+.11*noise(4,N,1.7,seed)[1]+.065*noise(4,N,.33,seed+1)[1]+.03*noise(4,N,.07,seed+2)[1]      # wavy front of the soil, in metres from the top of the row (the asphalt edge is at 0.55)
    z=noise(h,N,.22,seed+3); f=(y-b[None]+z*.045); body=np.clip(f/.035,0,1); crumbs=(noise(h,N,.035,seed+4,2)>1.05-np.clip((f+.22)/.22,0,1)*.75)&(f>-.22); out=np.clip((1.06-y+z*.07)/.30,0,1); a=np.maximum(body,crumbs*.9)*out
    col=np.array(cols)[None,None]*(1+.13*noise(h,N,.5,seed+5)+.10*noise(h,N,.05,seed+6,3)+.05*fine)[...,None]
    if row==0: s,t,ph=pebbles(h,.030,seed+7); col=np.where((s>.25)[...,None],np.array([158,152,142])[None,None]*(1+.16*t+.12*ph)[...,None],col*.80)
    else:
        s,t,ph=pebbles(h,.045,seed+7); m=(s>.45)&(t>1.05); col=np.where(m[...,None],np.array([140,134,122])[None,None]*(1+.10*ph)[...,None],col)
        r=np.random.default_rng(seed+8)
        for _ in range(2600 if row==1 else 5200):      # leaves and needles / blades of grass
            yy,xx=r.uniform(.2,1.05),r.uniform(0,N); th=r.uniform(0,np.pi) if row==1 else r.normal(-np.pi/2,.75); L,wd=(r.uniform(5,11),r.uniform(2,4)) if row==1 else (r.uniform(10,30),1.2); c=np.array([(108,88,58),(120,100,70),(88,70,48),(104,96,68)][r.integers(4)]) if row==1 else np.array([(88,104,44),(104,116,54),(126,122,66),(72,90,38)][r.integers(4)]); T=np.linspace(-1,1,int(L)*2+1)
            for t_ in T:
                w_=wd*np.sqrt(max(0,1-t_*t_)) if row==1 else wd; cy=yy/1.1*h+np.sin(th)*t_*L/2; cx=xx+np.cos(th)*t_*L/2; 
                for k in np.arange(-w_/2,w_/2+.5,1.):
                    q,p=int(cy+np.cos(th)*k),int(cx-np.sin(th)*k)%N
                    if 0<=q<h and f[q,p]>-.10: col[q,p]=c*(1+.12*t_); a[q,p]=max(a[q,p],.95*out[q,p])
    O[row*h:(row+1)*h]=np.dstack([np.clip(col,0,255),a*255])
# broken rim: dark broken line with bites taken out of the asphalt and loose bits
b=.50+.055*noise(4,N,.8,801)[1]+.05*noise(4,N,.16,802)[1]; f=y-b[None]; z=noise(h,N,.12,803); bite=np.clip((f+z*.03)/.012,0,1)*np.clip((.62-y)/.03,0,1); rim=np.clip(1-abs(f+z*.03)/.012,0,1); s,t,ph=pebbles(h,.05,804); bits=(s>.4)&(abs(f+.03)<.10+.05*z)&(t>.55)
col=np.where(bits[...,None],np.array([104,102,99])[None,None]*(1+.12*ph)[...,None],np.where((rim>.3)[...,None],np.array([34,32,30]),np.array([86,76,64])[None,None]*(1+.1*fine)[...,None])); a=np.maximum.reduce([bite*.95,rim*.9,bits*.95]); O[3*h:]=np.dstack([np.clip(col,0,255),a*255])
# colour below the clear parts (no dark or light seams when the picture gets small)
for r_ in range(4): s=slice(r_*h,(r_+1)*h); m=O[s,:,3]>120; O[s,:,:3][O[s,:,3]<8]=O[s,:,:3][m].mean(0)
Image.fromarray(np.clip(O,0,255).astype(np.uint8),'RGBA').save('data/worn_edge.png')
S=sys.argv[1] if len(sys.argv)>1 else None
if S:
    for n in('crack','edge'): i=Image.open('data/worn_%s.png'%n); b_=Image.new('RGBA',i.size,(128,128,130,255)); b_.alpha_composite(i); b_.convert('RGB').crop((0,0,1024,2048)).save(S+'/worn_%s.jpg'%n)

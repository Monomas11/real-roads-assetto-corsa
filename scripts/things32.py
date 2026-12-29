# things seen in the survey, as functions; every call is one finding. l: + right, - left (towards Kalce)
from kit32 import *; from scipy.ndimage import gaussian_filter1d as g1,maximum_filter1d as mx
r=np.random.default_rng(320); K=Kit(120); F=Kit(200)          # K = close to the road, F = further out (own file)
stdmats(); LOG=[]
def g_(q): y=gnd(q); return np.where(np.isfinite(y),y,np.nanmean(y) if np.isfinite(y).any() else 0.)
def out(h,s,l): n=at(h,s,1.)-at(h,s,0.); return n*np.sign(np.broadcast_to(np.asarray(l,float),(len(n),)))[:,None]          # away from the road
def along(h,s): t=at(h,np.asarray(s)+.5,0)-at(h,np.asarray(s)-.5,0); return t/np.linalg.norm(t,axis=1)[:,None]
def note(*a): LOG.append(a)
_W=None
def outward(h,s,L,P,n):      # wall face behind the bank: bring it forward to the face of the bank, 0.45 m from the tarmac at most
    global _W
    if abs(L).min()>7: return L
    if _W is None: _W=dict(np.load('scratchpad/width32.npz'))
    sd=np.sign(L); y0=g_(P-n*1.4); d=np.zeros(len(s)); W=np.array([_W[h+('L' if a<0 else 'R')][min(int(x*4),len(_W[h+'L'])-1)] for x,a in zip(s,sd)]); W=np.where(np.isfinite(W),W,3.6)
    for a in np.arange(.1,1.45,.1): d=np.where(gnd(P-n*a)>y0+.4,a+.1,d)
    d=np.minimum(d,np.maximum(0,abs(L)-W-.45)); d=np.minimum(g1(mx(d,5),2,mode='nearest'),np.maximum(0,abs(L)-W-.45)); (d.max()>.05) and note('forward',h,s[0],s[-1],round(float(d.max()),2)); return L-sd*d
def steep(q,lim=.95):      # bank too steep for loose things to lie on
    q=np.atleast_2d(q); g=lambda a,b:gnd(q+[a,b]); return np.maximum(abs(g(.35,0)-g(-.35,0)),abs(g(0,.35)-g(0,-.35)))>.7*lim
_box=K.__class__.box
def _box2(k,g,m,c,d,yaw_v,y0,y1,*a,**kw):
    if g=='KT_BLOCK' and max(d)<=.6 and steep(c)[0]: note('steep box',*np.round(c,1)); return
    return _box(k,g,m,c,d,yaw_v,y0,y1,*a,**kw)
K.__class__.box=_box2
def wall(h,s0,s1,l,ht,m='KT_CONCOLD',th=.3,cap=0,batter=.0,weeds=.5,hang=0.,level=False,sc=None,phys=True,k=None):    # l = face towards the road
    k=k or K; s,L,P=K.line(h,s0,s1,l,1.); n=out(h,s,L); L=outward(h,s,L,P,n); P=at(h,s,L); y=np.minimum(g_(P-n*.1),g_(P-n*1.)+.5); top=y+(np.asarray(ht) if np.isscalar(ht) else np.interp(s,[a for a,_ in ht],[b for _,b in ht])); top=g1(top,3,mode='nearest'); 
    if level: top[:]=top.mean()
    lo=np.minimum(y,top)-.5; sc=sc or {'KT_CONCOLD':2.4,'KT_CONCMID':2.4,'KT_CONCNEW':2.4,'KT_BLOCKS':3.0,'KT_STONE':3.2,'KT_ASHLAR':3.0}.get(m,2.2); H=top-lo; N=np.c_[n[:,0],0*s,n[:,1]]; U=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; fv=lambda q,yy:np.c_[q[:,0],yy,q[:,1]]
    A=fv(P,lo); B=fv(P+n*batter*H[:,None],top); C=fv(P+n*(batter*H+th)[:,None],top); D=fv(P+n*(batter*H+th)[:,None],lo-.4); b=np.arange(len(s)-1); q=lambda i,j:np.vstack([np.c_[b*2+0,b*2+2,b*2+3],np.c_[b*2,b*2+3,b*2+1]])
    for X,Y,o,va,vb in((A,B,-n,H/sc,0*H),(B,C,None,0*H,0*H+th/sc),(C,D,n,0*H,(H+.4)/sc)):
        V=np.stack([X,Y],1).reshape(-1,3); uv=np.stack([np.c_[U/sc,va],np.c_[U/sc,vb]],1).reshape(-1,2); I=q(0,1); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); O=np.array([0,1.,0])[None].repeat(len(s),0) if o is None else np.c_[o[:,0],0*s,o[:,1]]; w=(f*O[I[:,0]//2]).sum(1)<0; I[w]=I[w][:,::-1]; k.tri('1WALL_KT' if phys and o is not None and abs(L).min()<14 else 'KT_WALL',m,V,I,uv,900)
    for e in(0,-1): k.quad('KT_WALL',m,[A[e],B[e],C[e],D[e]],sc,out=(fv(P,lo)[e]-fv(P,lo)[1 if e==0 else -2]),lod=900)
    if cap: k.run('KT_WALL','KT_CONCNEW' if m!='KT_CONCNEW' else m,P,[(-.06,0),(-.06,cap),(batter*ht+th+.06 if np.isscalar(ht) else th+.06,cap),(batter*ht+th+.06 if np.isscalar(ht) else th+.06,0)],top,2.4,side=n)
    if weeds: plants(h,s0,s1,[(a,b-np.sign(b)*.12) for a,b in zip(s[::5],L[::5])],weeds,k=k)
    if hang:      # grass bending over the top
        m_=int((s1-s0)*3*hang); ss=r.uniform(s0,s1,m_); o_=out(h,ss,L[0]); p=at(h,ss,np.interp(ss,s,L))+o_*(th*.6); up=np.c_[-o_[:,0]*.7,0*ss+.55,-o_[:,1]*.7]; k.cards('DET_TUFT',np.c_[p[:,0],np.interp(ss,s,top)-.05,p[:,1]],r.uniform(.5,.9,m_),r.uniform(.3,.65,m_),np.arctan2(along(h,ss)[:,1],along(h,ss)[:,0]),r.integers(0,4,m_),4,cross=1,up=up)
    note('wall',h,s0,s1,l,ht,m)
def plants(h,s0,s1,l,dens=1.,wd=.25,hh=(.18,.5),m='DET_TUFT',k=None,nc=4,ws=1.3,lod=220):
    k=k or K; n=max(1,int(abs(s1-s0)*3*dens)); s=r.uniform(s0,s1,n); q=at(h,s,(l if np.isscalar(l) else np.interp(s,[a for a,_ in l],[b for _,b in l]))+r.normal(0,wd,n)*.6); y=gnd(q); w=np.isfinite(y)&(abs(sl(h,q)[1])>3.1); H=r.uniform(*hh,n); k.cards(m,np.c_[q[:,0],y,q[:,1]][w],(H*ws)[w],H[w],r.uniform(0,3.14,n)[w],r.integers(0,nc,n)[w],nc,lod=lod)
def bushes(h,s0,s1,l0,l1,n,hh=(.8,2.2),m='DET_BUSH',k=None):
    k=k or F; s=r.uniform(s0,s1,n); q=at(h,s,r.uniform(l0,l1,n)); y=gnd(q); w=np.isfinite(y); H=r.uniform(*hh,n); k.cards(m,np.c_[q[:,0],y,q[:,1]][w],(H*1.25)[w],H[w],r.uniform(0,3.14,n)[w],r.integers(0,4,n)[w],4,lod=500,cross=3); note('bushes',h,s0,s1,l0,n)
def kerb(h,s0,s1,l,w=.15,ht=.14,m='KT_CONCMID',k=None):
    k=k or K; s,L,P=K.line(h,s0,s1,l,1.); n=out(h,s,L); y=g1(g_(P-n*.1),2,mode='nearest'); k.run('KT_KERB',m,P,[(0,-.2),(.01,ht-.02),(.03,ht),(w,ht),(w,-.2)],y,1.5,side=n); note('kerb',h,s0,s1,l)
def drain(h,s0,s1,l,w=.5,m='KT_CONCMID',k=None):      # shallow concrete channel
    k=k or K; s,L,P=K.line(h,s0,s1,l,1.); n=out(h,s,L); y=g1(g_(P),2,mode='nearest'); k.run('KT_DRAIN',m,P,[(0,-.1),(0,.035),(w*.25,.01),(w*.5,.004),(w*.75,.01),(w,.05),(w+.02,-.1)],y,1.5,side=n,ends=False); note('drain',h,s0,s1,l)
def netfence(h,s0,s1,l,ht=3.,lean=.25,step=6.,k=None,mat_='KT_NET'):      # rockfall net on leaning steel posts
    k=k or K; s,L,P=K.line(h,s0,s1,l,2.); n=out(h,s,L); y=g_(P); T=P-n*lean*ht; b=np.arange(len(s)-1); V=np.stack([np.c_[P[:,0],y-.2,P[:,1]],np.c_[T[:,0],y+ht,T[:,1]]],1).reshape(-1,3); U=np.stack([np.c_[(s-s0),0*s+ht],np.c_[(s-s0),0*s]],1).reshape(-1,2)/1.2; I=np.vstack([np.c_[b*2,b*2+2,b*2+3],np.c_[b*2,b*2+3,b*2+1]]); k.tri('KT_NETS',mat_,V,np.vstack([I,I[:,::-1]]),U,450,cast=0)
    for z in np.arange(s0,s1+.1,step): i=int(abs(s-z).argmin()); a,c=np.r_[P[i,0],y[i]-.3,P[i,1]],np.r_[T[i,0],y[i]+ht+.1,T[i,1]]; k.beam('KT_STEEL','KT_FLAT',a,c,.14,uv='mid'); e=P[i]+n[i]*2.5; ye=g_(e[None])[0]; k.tube('KT_STEEL','KT_FLAT',c,(e[0],ye,e[1]),.012,'black',4,200)
    for f in(.02,.5,1.):
        Q=np.c_[P[:,0]+(T-P)[:,0]*f,y+ht*f,P[:,1]+(T-P)[:,1]*f]; [k.tube('KT_STEEL','KT_FLAT',Q[i],Q[i+1],.012,'black',4,200) for i in range(len(Q)-1)]
    note('netfence',h,s0,s1,l)
def _pts(h,s0,s1,l,step): n=max(2,int(round(abs(s1-s0)/step))+1); s=np.linspace(s0,s1,n); L=np.full(n,float(l)) if np.isscalar(l) else np.interp(s,[a for a,_ in l],[b for _,b in l]); P=at(h,s,L); return s,L,P,g_(P)
def fence(h,s0,s1,l,kind='wire',ht=1.2,k=None,step=None,col=None):    # wire / rail / board / picket / mesh / tube / iron
    k=k or K; step=step or dict(wire=4.,rail=2.6,board=2.2,picket=2.2,mesh=2.5,tube=2.,iron=2.)[kind]; s,L,P,y=_pts(h,s0,s1,l,step); v=lambda i,u:np.array([P[i,0],y[i]+u,P[i,1]]); wd='KT_WGREY'; lod=350
    for i in range(len(s)):
        j=r.uniform(-.05,.05)
        if kind=='wire': k.tube('KT_FENCE',wd,v(i,-.2),v(i,ht+j)+[r.normal(0,.03),0,r.normal(0,.03)],.045,(.3,.3),6,lod,cap=True)
        elif kind in('rail','board','picket'): k.beam('KT_FENCE',wd if not col else col,v(i,-.2),v(i,ht),.1,lod=lod)
        else: k.tube('KT_FENCE','KT_FLAT',v(i,-.2),v(i,ht),.03 if kind!='tube' else .035,col or('green' if kind=='mesh' else 'grey' if kind=='tube' else 'black'),6,lod)
    for i in range(len(s)-1):
        if kind=='wire': [k.tube('KT_FENCE','KT_FLAT',v(i,u),v(i+1,u),.007,'mid',3,120) for u in(ht*.35,ht*.65,ht*.93)]
        elif kind=='rail': [k.beam('KT_FENCE',col or wd,v(i,u),v(i+1,u),.05,.12,lod=lod) for u in(ht*.5,ht*.92)]
        elif kind=='tube': [k.tube('KT_FENCE','KT_FLAT',v(i,u),v(i+1,u),.024,col or 'grey',6,lod) for u in(ht*.5,ht)]
        elif kind=='mesh': k.quad('KT_NETS','KT_NET',[v(i,.03),v(i+1,.03),v(i+1,ht-.03),v(i,ht-.03)],.6,lod=250,two=True,cast=0); k.tube('KT_FENCE','KT_FLAT',v(i,ht),v(i+1,ht),.018,col or 'green',5,lod)
        else:
            [k.beam('KT_FENCE',col or(wd if kind!='iron' else 'KT_FLAT'),v(i,u),v(i+1,u),.04,.07,lod=lod,uv='black' if kind=='iron' else None) for u in(ht*.25,ht*.8)]
            D=P[i+1]-P[i]; W=np.linalg.norm(D); nb=max(1,int(W/(.13 if kind!='board' else .16)))
            for q in range(nb):
                t=(q+.5)/nb; c=P[i]+D*t; yy=y[i]+(y[i+1]-y[i])*t; k.box('KT_FENCE',col or(wd if kind!='iron' else 'KT_FLAT'),c,(.045 if kind=='picket' else .075 if kind=='board' else .01,.012),D,yy+.08,yy+ht+(.0 if kind!='picket' else .06),1.5,'black' if kind=='iron' else None,250)
    note('fence',h,s0,s1,l,kind)
import json as _js,os as _os
_MV=_js.load(open('data/moved.json')) if _os.path.exists('data/moved.json') else []      # posts that stood on the road, in water or below a bridge: [s,l,ds,dl,height], made by circle/posts.py
def moved(s,l):
    c=[m for m in _MV if abs(m[0]-s)<.75 and abs(m[1]-l)<.95 and (m[1]>0)==(l>0)]; return min(c,key=lambda m:abs(m[0]-s)+abs(m[1]-l)) if c and np.ndim(s)==0 else None
_YF={}
def pt(h,s,l):
    m=moved(s,l)
    if m is None: p=at(h,s,l)[0]; return p,float(g_(p[None])[0])
    p=at(h,s+m[2],l+m[3])[0]; _YF[(round(float(p[0]),2),round(float(p[1]),2))]=m[4]; return p,m[4]
def heap(h,s,l,R_,ht,m='KT_HEAP',k=None,el=1.5):
    k=k or K; p,y=pt(h,s,l); t=along(h,[s])[0]; n=np.array([-t[1],t[0]]); a=np.linspace(0,2*np.pi,25)[:-1]; rr=np.linspace(0,1,9)[1:]; X=[np.r_[0,0,ht]]
    for q in rr: X+=[np.r_[q*R_*el*np.cos(b)*(1+.12*np.sin(3*b+s)),q*R_*np.sin(b)*(1+.1*np.cos(2*b+s)),ht*(1-q)**.85*(1+.12*np.sin(5*b+q*7))] for b in a]
    X=np.array(X); Q=p+X[:,:1]*t+X[:,1:2]*n; G=g_(Q); Y=np.where(np.linalg.norm(X[:,:2]/[R_*el,R_],axis=1)>.95,G-.12,np.maximum(G-.1,y+X[:,2]-.05)); V=np.c_[Q[:,0],Y,Q[:,1]]; I=[(0,i+1,(i+1)%24+1) for i in range(24)]+[z for j in range(7) for i in range(24) for z in((1+j*24+i,1+j*24+24+i,1+j*24+24+(i+1)%24),(1+j*24+i,1+j*24+24+(i+1)%24,1+j*24+(i+1)%24))]; I=np.array(I); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); w=f[:,1]<0; I[w]=I[w][:,::-1]; N=np.zeros_like(V); f[w]*=-1; [np.add.at(N,I[:,c],f) for c in range(3)]; k.tri('KT_HEAP',m,V,I,X[:,:2]/2.,900,N/np.linalg.norm(N,axis=1)[:,None]); note('heap',h,s,l,ht)
def blocks(h,s0,s1,l,n,d=(1.5,.75,.75),m='KT_CONCMID',rows=1,k=None):      # row of big concrete blocks
    k=k or K
    for i in range(n):
        s=s0+(s1-s0)*(i+.5)/n; p,y=pt(h,s,l)
        for q in range(rows): k.box('KT_BLOCK',m,p+r.normal(0,.05,2),(d[0]/2*.97,d[1]/2),along(h,[s])[0]+r.normal(0,.05,2),y+q*d[2]-(.15 if q==0 else 0),y+(q+1)*d[2]-.02,2.4)
    note('blocks',h,s0,s1,l,n)
def corn(s0,s1,l0,l1,ht=2.1,row=1.5,gap=.8,h='C',k=None):      # maize field: rows along the road
    k=k or K
    for l in np.arange(l0,l1,row if abs(l0)<60 else 2*row):
        n=max(1,int((s1-s0)/gap)); s=np.linspace(s0,s1,n)+r.uniform(-.25,.25,n); q=at(h,s,np.full(n,l)+r.normal(0,.12,n)); y=gnd(q); w=np.isfinite(y); H=ht*r.uniform(.85,1.12,n); k.cards('KT_MAIZE',np.c_[q[:,0],y,q[:,1]][w],(H*.62)[w],H[w],r.uniform(0,3.14,n)[w],r.integers(0,4,n)[w],4,lod=420)
def stones(h,s0,s1,l0,l1,n,sz=(.12,.45),m='KT_RIPRAP',k=None):
    k=k or K; l0,l1=sorted((l0,l1)); s=r.uniform(s0,s1,n); q=at(h,s,r.uniform(l0,l1,n)); y=gnd(q); t=(1+5**.5)/2; ico=np.array([(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)])/1.9; J=np.array([(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)])
    if n: y=np.where(onroad(q,.3)|steep(q),np.nan,y)
    for i in range(n):
        if not(np.isfinite(y[i]) and abs(sl(h,q[i])[1][0])>3.6): continue
        z=r.uniform(*sz)**1. ; V=ico*r.uniform(.7,1.25,(12,1))*z/2*np.array([1.3,.75,1.])*r.uniform(.8,1.2,3); a=r.uniform(0,6.28); V=V@np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])+[q[i,0],y[i]+z*.16,q[i,1]]; 
        if z<.5: k.tri('KT_STONES',m,V,J,V[:,[0,2]]*.35+V[:,1:2]*.3,260); continue
        V0,J0=V,J
        for lv in(1,2) if z>.8 else(1,):      # big ones: rounder and rough
            E=np.sort(np.vstack([J0[:,[0,1]],J0[:,[1,2]],J0[:,[2,0]]]),1); ue,iv=np.unique(E,axis=0,return_inverse=True); iv=iv.ravel(); ce=V0.mean(0); M_=V0[ue].mean(1); M_=ce+(M_-ce)*(1+r.normal(.10,.07,(len(M_),1))/lv); q_=len(J0); a_,b_,c_=[len(V0)+iv[i_*q_:(i_+1)*q_] for i_ in range(3)]; V0=np.vstack([V0,M_]); J0=np.vstack([np.c_[J0[:,0],a_,c_],np.c_[a_,J0[:,1],b_],np.c_[c_,b_,J0[:,2]],np.c_[a_,b_,c_]])
        k.tri('KT_STONES','KT_BOULD',V0,J0,V0[:,[0,2]]*.22+V0[:,1:2]*.25,420)
    note('stones',h,s0,s1,l0,n)
SG={}; import re
def signs_sheet():      # own drawn faces; cells 256 px, 8 x 8
    from PIL import ImageDraw,ImageFont; N=2048; im=Image.new('RGB',(N,N*2),(120,122,124)); q=[0]; Fo=lambda z:ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',int(z)); WH,BK,RD,BL,YE,GN=(236,236,232),(22,22,24),(196,20,28),(20,74,156),(238,190,24),(20,104,60)
    def cell(nm,f,w=1):
        i=q[0]; i+=(8-i%8) if i%8+w>8 else 0; a=Image.new('RGB',(256*w,256),(120,122,124)); f(ImageDraw.Draw(a),256*w,256); im.paste(a,(i%8*256,i//8*256)); SG[nm]=(i%8/8,i//8/16,(i%8+w)/8,(i//8+1)/16); q[0]=i+w
    def txt(d,w,h,L,c,z=60):
        for i,t in enumerate(L):
            y=z
            while d.textlength(t,font=Fo(y))>w*.9: y-=3
            x_=w/2-d.textlength(t.replace('←','M').replace('→','M').replace('↑','M').replace('↓','M'),font=Fo(y))/2
            for q_ in re.findall('[←→↑↓↖↗↘↙↕]|[^←→↑↓↖↗↘↙↕]+',t): f_=ImageFont.truetype('C:/Windows/Fonts/seguisym.ttf',int(y)) if q_ in'←→↑↓↖↗↘↙↕' else Fo(y); d.text((x_,h*(i+.5)/len(L)),q_,font=f_,fill=c,anchor='lm'); x_+=d.textlength(q_,font=f_)
    P=lambda c,b,L,z=60:(lambda d,w,h:(d.rectangle((0,0,w,h),fill=c),d.rectangle((7,7,w-8,h-8),outline=b,width=6),txt(d,w,h,L,b,z)))
    tri_=lambda g:(lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.polygon([(128,52),(40,212),(216,212)],fill=WH),g(d)))
    circ=lambda g,b=RD,i=WH:(lambda d,w,h:(d.rectangle((0,0,w,h),fill=b),d.ellipse((34,34,222,222),fill=i),g(d)))
    STOP_=lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.polygon([(128+121*np.cos(a),128+121*np.sin(a)) for a in np.arange(8)*np.pi/4+np.pi/8],outline=WH,width=9),d.text((128,131),'STOP',font=Fo(82),fill=WH,anchor='mm'))
    cell('deer',tri_(lambda d:(d.polygon([(92,176),(104,140),(138,132),(152,104),(166,96),(172,110),(158,120),(156,146),(170,176),(160,176),(146,152),(116,152),(102,178)],fill=BK),d.line([(158,98),(152,78)],fill=BK,width=4),d.line([(164,96),(172,76)],fill=BK,width=4))))
    cell('rocks',tri_(lambda d:(d.polygon([(70,204),(96,110),(116,122),(112,160),(132,204)],fill=BK),[d.rectangle((a,b,a+13,b+12),fill=BK) for a,b in((128,126),(144,152),(152,182),(134,172))]))); cell('slip',tri_(lambda d:(d.rounded_rectangle((100,96,156,136),8,fill=BK),d.line([(104,142),(122,166),(100,204)],fill=BK,width=7),d.line([(150,142),(168,166),(146,204)],fill=BK,width=7)))); cell('bendl',tri_(lambda d:d.line([(144,204),(144,160),(112,140),(112,104)],fill=BK,width=16))); cell('bendr',tri_(lambda d:d.line([(112,204),(112,160),(144,140),(144,104)],fill=BK,width=16))); cell('cross',tri_(lambda d:(d.line([(128,92),(128,204)],fill=BK,width=18),d.line([(88,160),(168,160)],fill=BK,width=9)))); cell('kids',tri_(lambda d:[(d.ellipse((a-9,104,a+9,122),fill=BK),d.line([(a,122),(a,164)],fill=BK,width=12),d.line([(a,160),(a-12,202)],fill=BK,width=8),d.line([(a,160),(a+12,202)],fill=BK,width=8)) for a in(108,146)])); cell('cow',tri_(lambda d:(d.rectangle((92,130,156,164),fill=BK),d.rectangle((94,160,104,198),fill=BK),d.rectangle((144,160,154,198),fill=BK),d.polygon([(154,126),(180,122),(180,142),(156,146)],fill=BK))))
    cell('slipy',lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.polygon([(128,52),(40,212),(216,212)],fill=YE),d.rounded_rectangle((100,96,156,136),8,fill=BK),d.line([(104,142),(122,166),(100,204)],fill=BK,width=7),d.line([(150,142),(168,166),(146,204)],fill=BK,width=7)))
    cell('stripe',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(236,236,232)),[d.polygon([(-20,y),(w+20,y-110),(w+20,y-60),(-20,y+50)],fill=RD) for y in range(0,h+200,100)]))
    cell('sola',lambda d,w,h:(d.rectangle((0,0,w,h),fill=YE),d.polygon([(128,20),(30,190),(226,190)],fill=RD),d.polygon([(128,52),(58,176),(198,176)],fill=(240,240,236)),d.ellipse((100,92,118,110),fill=BK),d.line([(109,110),(104,160)],fill=BK,width=11),d.ellipse((138,100,154,116),fill=BK),d.line([(146,116),(152,162)],fill=BK,width=10),d.rectangle((40,206,216,214),fill=BK)))
    num=lambda t:circ(lambda d:d.text((128,130),t,font=Fo(104),fill=BK,anchor='mm'))
    for t in('30','40','50','60','70','90'): cell('v'+t,num(t))
    cell('noover',circ(lambda d:(d.rounded_rectangle((62,112,118,150),8,fill=RD),d.rounded_rectangle((138,112,194,150),8,fill=BK)))); cell('endlim',circ(lambda d:[d.line([(176+a,62+a),(62+a,176+a)],fill=BK,width=5) for a in(0,9,18)],WH,WH)); cell('nostop',circ(lambda d:(d.line([(62,62),(194,194)],fill=RD,width=20),d.line([(194,62),(62,194)],fill=RD,width=20)),RD,BL)); cell('noentry',circ(lambda d:d.rectangle((66,108,190,148),fill=WH),RD,RD)); cell('priority',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(150,152,154)),d.polygon([(128,6),(250,128),(128,250),(6,128)],fill=WH),d.polygon([(128,44),(212,128),(128,212),(44,128)],fill=YE)))
    cell('km12',P(WH,BK,['1,2 km'],80)); cell('m300',P(WH,BK,['300 m'],80)); cell('arrows',P(WH,BK,['↕ 500 m'],70)); cell('chl',lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.polygon([(200,20),(110,128),(200,236),(140,236),(50,128),(140,20)],fill=WH))); cell('chr',lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.polygon([(56,20),(146,128),(56,236),(116,236),(206,128),(116,20)],fill=WH))); cell('busp',lambda d,w,h:(d.rectangle((0,0,w,h),fill=BL),d.rounded_rectangle((54,70,202,176),12,fill=WH),d.rectangle((66,84,190,124),fill=BL),d.ellipse((76,164,104,192),fill=BK),d.ellipse((152,164,180,192),fill=BK))); cell('park',lambda d,w,h:(d.rectangle((0,0,w,h),fill=BL),d.text((128,132),'P',font=Fo(210),fill=WH,anchor='mm'))); cell('ped',lambda d,w,h:(d.rectangle((0,0,w,h),fill=BL),d.polygon([(128,34),(36,214),(220,214)],fill=WH),d.ellipse((118,82,138,102),fill=BK),d.line([(128,100),(126,150)],fill=BK,width=12),d.line([(126,146),(104,196)],fill=BK,width=9),d.line([(126,146),(150,196)],fill=BK,width=9))); cell('water',P(GN,WH,['VODNO','VARSTVENO','OBMOČJE'],44)); cell('blank',lambda d,w,h:d.rectangle((0,0,w,h),fill=(142,144,146))); cell('white',lambda d,w,h:d.rectangle((0,0,w,h),fill=WH)); cell('mirror',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(200,40,36)),d.rectangle((22,22,234,234),fill=(150,170,186)),d.polygon([(22,150),(234,126),(234,234),(22,234)],fill=(82,92,72)),d.polygon([(110,140),(150,138),(190,234),(70,234)],fill=(116,118,120))))
    cell('blueinfo',lambda d,w,h:(d.rectangle((0,0,w,h),fill=BL),d.rectangle((8,8,w-9,h-9),outline=WH,width=5),d.rectangle((26,40,96,110),fill=WH),d.rectangle((26,140,96,210),fill=WH),[d.rectangle((120,y,w-30,y+16),fill=WH) for y in(52,86,152,186)]),2); cell('kolektor',P(WH,BL,['INDUSTRIJSKA CONA'],60),2); cell('map',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(222,214,186)),d.rectangle((14,14,w-15,h-60),fill=(150,178,128)),d.line([(20,170),(120,90),(260,130),(w-30,40)],fill=(214,90,40),width=6),d.line([(60,40),(140,150),(300,180)],fill=(70,120,190),width=5),d.text((w/2,h-32),'OBČINA IDRIJA',font=Fo(36),fill=BK,anchor='mm')),2)
    cell('ad1',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(212,54,40)),txt(d,w,h,['AKCIJA'],WH,110)),2); cell('ad2',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(236,234,226)),d.rectangle((0,170,w,h),fill=(36,96,64)),txt(d,w,170,['LES · DRVA'],GN,96)),2); cell('barbara',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(104,60,34)),d.rectangle((7,7,w-8,h-8),outline=WH,width=5),txt(d,w,h,['Sv. Barbara'],WH,80)),2); cell('tourist',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(104,60,34)),d.rectangle((7,7,w-8,h-8),outline=WH,width=5),txt(d,w,h,['Divje jezero'],WH,80)),2); cell('wooden',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(150,108,66)),[d.line([(0,y),(w,y+3)],fill=(118,80,46),width=3) for y in range(20,256,38)],d.rectangle((6,6,w-7,h-7),outline=(90,58,34),width=8)),2)
    cell('stop',STOP_)
    import os,ast; SIGF=os.environ.get('SIGF','scratchpad/p32_signs.png'); _sp='circle/spec_%s.py'%os.environ.get('SEC','')
    if os.path.exists(_sp):      # SIGNS=[('cellname','place'|'dir'|'blue'|'brown'|'white'|'green',['TEXT',..]),..] in the section's spec: own signs, 2 cells wide
        m_=[ast.literal_eval(b.value) for b in ast.parse(open(_sp,encoding='utf-8').read()).body if isinstance(b,ast.Assign) and getattr(b.targets[0],'id','')=='SIGNS']; CO_=dict(place=(YE,BK),dir=(YE,BK),blue=(BL,WH),brown=((104,60,34),WH),white=(WH,BK),green=(GN,WH))
        for nm,kd,L in (m_[0] if m_ else []): cell(nm,P(*CO_[kd],L,110 if len(L)==1 else 80),2)
    im.save(SIGF); print('sign cells',q[0]); mat('KT_SIGNS','signs',am=.17,sp=.04)
signs_sheet()
def panel(k,c,yaw,w,hh,y,face,shape='rect',two=False,lod=900,back='mid'):      # c x,z ; yaw = direction the face looks to
    f=np.asarray(yaw,float); f/=np.linalg.norm(f); u=np.array([-f[1],f[0]]); u0,v0,u1,v1=SG[face]; e=.004; S={'rect':[(-1,-1),(1,-1),(1,1),(-1,1)],'tri':[(-1,-.87),(1,-.87),(0,.87)],'round':[(np.cos(a),np.sin(a)) for a in np.linspace(0,2*np.pi,21)[:-1]],'oct':[(np.cos(a)*1.08,np.sin(a)*1.08) for a in np.arange(8)*np.pi/4+np.pi/8],'dia':[(0,-1),(1,0),(0,1),(-1,0)]}[shape]; S=np.array(S); mk=lambda d:np.array([[c[0]+u[0]*a*w/2+f[0]*d,y+b*hh/2,c[1]+u[1]*a*w/2+f[1]*d] for a,b in S]); A,B=mk(.02),mk(-.01); T=S if shape!='tri' else S/[1,1.0]; o=np.array([f[0],0,f[1]]); n=np.cross(A[1]-A[0],A[2]-A[0]); I=[(0,i,i+1) for i in range(1,len(S)-1)]
    right=u if True else -u; mir=1 if np.dot(np.cross([u[0],0,u[1]],[0,1,0]),o)>0 else -1       # keep writing readable from the front
    sc=1. if shape!='round' else 1.; U=np.c_[u0+e+(u1-u0-2*e)*(.5+mir*T[:,0]*.5*sc),v0+e+(v1-v0-2*e)*(.5-T[:,1]*.5*sc)]
    if shape=='tri': U=np.c_[u0+(u1-u0)*(.5+mir*S[:,0]*.485),v0+(v1-v0)*(.5-S[:,1]*.5)]
    F1=[i if n@o>0 else i[::-1] for i in I]; k.tri('KT_SIGN','KT_SIGNS',A,F1,U,lod); k.tri('KT_SIGN','KT_SIGNS' if two else 'KT_FLAT',B,[i[::-1] for i in F1],U if two else np.tile(fc(back),(len(S),1)),lod)
def sign(h,s,l,faces,to='I',w=.9,base=1.9,posts=1,k=None,turn=0.,two=False,col='grey'):    # faces: [(cell,shape,w,h)...] top first; to: 'K' readable driving to Kalce, 'I' driving to Idrija
    k=k or K; p,y=pt(h,s,l); t=along(h,[s])[0]; f=-t if to=='K' else t; a=turn; f=np.array([f[0]*np.cos(a)-f[1]*np.sin(a),f[0]*np.sin(a)+f[1]*np.cos(a)]); u=np.array([-f[1],f[0]]); fs=[(q,'rect',w,w) if isinstance(q,str) else q for q in faces]; H=sum(q[3]+.05 for q in fs); top=y+base+H; W=max(q[2] for q in fs)
    for z in([0] if posts==1 else [-W*.36,W*.36]): q=p+u*z-f*.05; yy=_YF.get((round(float(p[0]),2),round(float(p[1]),2)),float(g_(q[None])[0])); k.tube('KT_POST','KT_FLAT',(q[0],yy-.3,q[1]),(q[0],top,q[1]),.032,col,8,600,cap=True)
    c=top
    for q in fs: panel(k,p,f,q[2],q[3],c-q[3]/2,q[0],q[1],two); c-=q[3]+.05
    note('sign',h,s,l,[q[0] for q in fs],to)
def pole(h,s,l,ht=8.,kind='wood',k=None):
    k=k or K; p,y=pt(h,s,l); a,b=np.r_[p[0],y-.5,p[1]],np.r_[p[0],y+ht,p[1]]
    if kind=='wood': k.tube('KT_POST','KT_WDARK',a,b,.14,(.5,.3),8,900,.1,True)
    elif kind=='conc': k.tube('KT_POST','KT_CONCMID',a,b,.17,(.5,.3),8,900,.11,True)
    else: k.tube('KT_POST','KT_FLAT',a,b,.07,'silver',8,900,.045,True)
    return b
def wires(h,L,ht=8.,kind='wood',n=2,k=None,sag=.6):      # poles at [(s,l)..] with wires between
    k=k or K; T=[pole(h,s,l,ht,kind,k) for s,l in L]
    for a,b in zip(T,T[1:]):
        d=(b-a)[[0,2]]; u=np.array([-d[1],0,d[0]])/np.linalg.norm(d)
        for q in(np.linspace(-.5,.5,n) if n>1 else [0]):
            t=np.linspace(0,1,9); P=a+(b-a)*t[:,None]+u*q-[0,.25,0]; P[:,1]-=sag*4*t*(1-t); [k.tube('KT_WIRE','KT_FLAT',P[i],P[i+1],.012,'black',3,350,cast=0) for i in range(8)]
    if n>1:
        for a in T: i=min(range(len(T)),key=lambda j:np.linalg.norm(T[j]-a)); d=(T[min(i+1,len(T)-1)]-T[max(i-1,0)])[[0,2]]; u=np.array([-d[1],0,d[0]])/np.linalg.norm(d); k.beam('KT_POST','KT_WDARK',a-u*.65-[0,.3,0],a+u*.65-[0,.3,0],.09)
    note('wires',h,L)
def frame(h,s,l,turn=0.): p,y=pt(h,s,l); t=along(h,[s])[0]; a=np.radians(turn); u=np.array([t[0]*np.cos(a)-t[1]*np.sin(a),t[0]*np.sin(a)+t[1]*np.cos(a)]); return p,y,u,np.array([-u[1],u[0]])
def shed(h,s,l,L=4.,W=3.,ht=2.3,wall_='KT_WGREY',roof='brown',turn=0.,rise=.9,open_=False,k=None,over=.35):    # simple hut with a pitched roof
    k=k or F; p,y,u,w=frame(h,s,l,turn); c=[p+u*a*L/2+w*b*W/2 for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; lo=float(np.nanmin(g_(np.array(c))))-.3; hi=y+ht; v=lambda q,yy:np.array([q[0],yy,q[1]]); C=v(p,y)
    if open_: [k.beam('KT_SHED','KT_WDARK',v(q,lo),v(q,hi),.16) for q in c]
    else:
        for i in range(4): j=(i+1)%4; q=[v(c[i],lo),v(c[j],lo),v(c[j],hi),v(c[i],hi)]; k.quad('KT_SHED',wall_,q,2.,out=np.mean(q,0)-C)
        d=p-w*(W/2+.02); k.quad('KT_SHED','KT_FLAT',[v(d-u*.5,y),v(d+u*.5,y),v(d+u*.5,y+1.9),v(d-u*.5,y+1.9)],uv='brown',out=v(-w,0)); 
    A=[v(p-u*(L/2),hi+rise),v(p+u*(L/2),hi+rise)]
    for i,(a,b) in enumerate(((c[0],c[3]),(c[1],c[2]))): 
        if not open_: q=[v(a,hi),v(b,hi),A[i]]; n=np.cross(q[1]-q[0],q[2]-q[0]); o=v(u*(1 if i else -1),0); k.tri('KT_SHED',wall_,q,[(0,1,2) if n@o>0 else (0,2,1)],np.array([(0,1),(W/2,1),(W/4,.5)]),700)
    for sg in(-1,1): e=p+w*sg*(W/2+over); z=hi-over*rise/(W/2); R=u*(L/2+over); q=[v(e-R,z),v(e+R,z),v(p+R,hi+rise),v(p-R,hi+rise)]; q=[a+[0,.05,0] for a in q]; k.quad('KT_SHED','KT_ROOF' if roof=='tile' else 'KT_FLAT',q,1.6,None if roof=='tile' else roof,out=(0,1,0)); k.quad('KT_SHED','KT_WDARK',[a-[0,.07,0] for a in q],1.6,out=(0,-1,0))
    note('shed',h,s,l,L,W)
def hayrack(h,s,l,bays=5,ht=4.6,turn=0.,double=False,roof='tile',full=.4,k=None):    # kozolec
    k=k or F; p,y,u,w=frame(h,s,l,turn); B=2.7; X=(np.arange(bays+1)-bays/2)*B; v=lambda q,yy:np.array([q[0],yy,q[1]])
    for row in((-1.6,1.6) if double else (0,)):
        Q=[p+u*x+w*row for x in X]; Y=g_(np.array(Q)); [k.beam('KT_SHED','KT_WGREY',v(q,yy-.4),v(q,y+ht),.24) for q,yy in zip(Q,Y)]
        for z in np.arange(.8,ht-.1,.42): k.beam('KT_SHED','KT_WGREY',v(Q[0],y+z),v(Q[-1],y+z),.06,lod=350)
        for i in range(bays):
            if r.random()<full: k.quad('KT_SHED','KT_FLAT',[v(Q[i],y+.8),v(Q[i+1],y+.8),v(Q[i+1],y+ht-.6),v(Q[i],y+ht-.6)],uv='tan',two=True)
    W=2.6 if double else .75; rs=1.7 if double else .55
    for sg in(-1,1): e=p+w*sg*W; R=u*(bays*B/2+.5); q=[v(e-R,y+ht),v(e+R,y+ht),v(p+R,y+ht+rs),v(p-R,y+ht+rs)]; k.quad('KT_SHED','KT_ROOF' if roof=='tile' else 'KT_FLAT',q,1.6,None if roof=='tile' else roof,out=(0,1,0)); k.quad('KT_SHED','KT_WDARK',[a-[0,.06,0] for a in q],1.6,out=(0,-1,0))
    note('hayrack',h,s,l,bays)
def woodpile(h,s,l,L=4.,ht=1.4,d=1.,turn=0.,cover=None,k=None):
    k=k or K; p,y,u,w=frame(h,s,l,turn); v=lambda q,yy:np.array([q[0],yy,q[1]])
    for sg in(-1,1): e=p+w*sg*d/2; k.quad('KT_PILE','KT_LOGS',[v(e-u*L/2,y-.1),v(e+u*L/2,y-.1),v(e+u*(L/2-.12),y+ht),v(e-u*(L/2-.12),y+ht)],1.9,out=v(w*sg,0))
    for sg in(-1,1): e=p+u*sg*L/2; e2=p+u*sg*(L/2-.12); k.quad('KT_PILE','KT_WDARK',[v(e-w*d/2,y-.1),v(e+w*d/2,y-.1),v(e2+w*d/2,y+ht),v(e2-w*d/2,y+ht)],1.2,out=v(u*sg,0))
    k.quad('KT_PILE','KT_WDARK',[v(p+u*a*(L/2-.12)+w*b*d/2,y+ht) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))],1.2,out=(0,1,0))
    if cover: k.box('KT_PILE','KT_FLAT',p,(L/2+.1,d/2+.12),u,y+ht,y+ht+.05,1,cover)
    note('woodpile',h,s,l,L)
def bales(h,s,l,n=6,col='white',rows=1,k=None):
    k=k or F
    for i in range(n):
        p,y,u,w=frame(h,s+(i//rows)*1.35,l+(i%rows)*1.3); c=np.array([p[0],y+.6,p[1]]); W=np.array([w[0],0,w[1]])*.6; k.tube('KT_BALE','KT_FLAT',c-W,c+W,.62,col,16,900,cap=True)
    note('bales',h,s,l,n)
def hedge(h,s0,s1,l,ht=1.4,w=.8,k=None):
    k=k or K; s,L,P=K.line(h,s0,s1,l,1.); y=g1(g_(P),1); n=out(h,s,L); k.run('KT_HEDGE','HX_HEDGE',P,[(-w*.40,-.1),(-w*.40,ht*.88),(w*.40,ht*.88),(w*.40,-.1)],y,1.6,side=n); m=int((s1-s0)*27*ht); ss=r.uniform(s0,s1,m); o=r.choice([-1,1],m)*w*.42*r.uniform(.5,1,m); z=r.uniform(0,ht*.72,m); q=at(h,ss,np.interp(ss,s,L)+o); H=r.uniform(.35,.55,m); k.cards('HX_GREEN',np.c_[q[:,0],np.interp(ss,s,y)+z,q[:,1]],H*1.3,H,r.uniform(0,3.14,m),0*m+np.zeros(m),2,lod=260); note('hedge',h,s0,s1,l)
def bench(h,s,l,turn=0.,table=False,k=None):
    k=k or K; p,y,u,w=frame(h,s,l,turn); v=lambda q,yy:np.array([q[0],yy,q[1]]); bx=lambda q,a,b,y0,y1:k.box('KT_BENCH','KT_WNEW',q,(a,b),u,y+y0,y+y1,1.,lod=300,bot=True)
    for o in((-.75,.75) if table else (0,)): bx(p+w*o,.9,.17,.42,.47); [bx(p+w*o+u*a,.05,.15,-.1,.42) for a in(-.7,.7)]
    if table: bx(p,.9,.38,.72,.77); [bx(p+u*a,.05,.3,-.1,.72) for a in(-.6,.6)]
    else: k.box('KT_BENCH','KT_WNEW',p+w*.2,(.9,.025),u,y+.55,y+.85,1.,lod=300,bot=True)
    note('bench',h,s,l)
def cabinet(h,s,l,w=.8,d=.35,ht=1.2,col='silver',turn=0.,k=None): k=k or K; p,y,u,_=frame(h,s,l,turn); k.box('KT_BOX','KT_CONCMID',p,(w/2+.05,d/2+.05),u,y-.2,y+.1); k.box('KT_BOX','KT_FLAT',p,(w/2,d/2),u,y+.1,y+ht,1,col); k.box('KT_BOX','KT_FLAT',p,(w/2+.03,d/2+.03),u,y+ht,y+ht+.04,1,'mid'); note('cabinet',h,s,l,col)
def container(h,s,l,L=6.,W=2.4,ht=2.5,col='sky',turn=0.,k=None): k=k or F; p,y,u,w=frame(h,s,l,turn); k.box('KT_BOX','KT_FLAT',p,(L/2,W/2),u,y,y+ht,1,col); [k.box('KT_BOX','KT_FLAT',p+u*x,(.04,W/2+.03),u,y+.1,y+ht-.1,1,col,250) for x in np.arange(-L/2+.3,L/2-.2,.45)]; note('container',h,s,l,col)
def lamp(h,s,l,ht=8.,arm=1.4,k=None):
    k=k or K; b=pole(h,s,l,ht,'steel',k); n=-out(h,[s],l)[0]; e=b+np.array([n[0]*arm,.25,n[1]*arm]); k.tube('KT_POST','KT_FLAT',b-[0,.05,0],e,.035,'silver',6,700); k.box('KT_POST','KT_FLAT',e[[0,2]],(.32,.13),n,e[1]-.03,e[1]+.07,1,'mid',700); c=e[[0,2]]; u=n; w=np.array([-n[1],n[0]]); k.quad('KT_LAMP','X_LAMP_LED',[np.array([*(c+u*a*.28+w*b_*.1)[:1],e[1]-.035,(c+u*a*.28+w*b_*.1)[1]]) for a,b_ in((-1,-1),(1,-1),(1,1),(-1,1))],1.,uv=np.full((4,2),.5),out=(0,-1,0),lod=700); note('lamp',h,s,l)
def marker(h,s,l,ht=.6,m='KT_CONCMID',w=.16,k=None): k=k or K; p,y,u,_=frame(h,s,l); k.box('KT_BLOCK',m,p,(w,w*.7),u,y-.2,y+ht,1.2); note('marker',h,s,l)
def patch(h,s0,s1,l0,l1,m='KT_HEAP',lift=.03,sc=2.2,k=None):      # thin new surface laid on the ground (yards, lay-bys); keeps off the lane
    k=k or F; a=np.arange(s0,s1+.01,1.); b=np.linspace(l0,l1,max(2,int(abs(l1-l0)/1.)+1)); S,L=np.meshgrid(a,b,indexing='ij'); q=at(h,S.ravel(),L.ravel()); y=gnd(q); V=np.c_[q[:,0],y+lift,q[:,1]]; n,m_=S.shape; i=(np.arange(n-1)[:,None]*m_+np.arange(m_-1)).ravel(); I=np.vstack([np.c_[i,i+1,i+m_+1],np.c_[i,i+m_+1,i+m_]]); I=I[np.isfinite(V[I]).all((1,2))]; V=np.nan_to_num(V); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); w=f[:,1]<0; I[w]=I[w][:,::-1]; f[w]*=-1; N=np.zeros_like(V); [np.add.at(N,I[:,c],f) for c in range(3)]; N[:,1]+=1e-9; k.tri('KT_PATCH',m,V,I,q/sc,900,N/np.linalg.norm(N,axis=1)[:,None],0); note('patch',h,s0,s1,l0)
borrow('KT_ROOF','kalce_houses.kn5','HX_TILE'); borrow('X_LAMP_LED','kalce_details.kn5'); borrow('KT_BOULD','idrija_details.kn5','DET_ROCK_LIGHT')
def done(a='near32.kn5',b='far32.kn5'):
    if K.d: K.save(a,'near32')
    if F.d: F.save(b,'far32')
    import collections; print('placed',dict(collections.Counter(q[0] for q in LOG)))

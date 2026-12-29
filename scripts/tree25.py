# tree builder v25: real branch structure, airy leaf sprays (curved cards), species shapes.  kinds 0 beech 1 maple 2 ash 3 hornbeam 4 oak 5 spruce 6 fir 7 pine
import numpy as np,math
class M:
    def __init__(s): s.v=[];s.i=[];s.n=0
    def add(s,v,i): s.v.append(v.astype('f4')); s.i.append(np.asarray(i)+s.n); s.n+=len(v)
def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def V11(p,nn,uv,tg=None): nn=unit(nn); t=np.cross(nn,[0,1,.01]) if tg is None else tg; return np.c_[p,nn,uv,unit(t)]
def tube(m,P,R,col,sides=6):      # one bent branch through the points P with radii R
    P=np.asarray(P,float); k=len(P); T=unit(np.gradient(P,axis=0)); u=np.cross(T[0],[0,0,1.] if abs(T[0][2])<.8 else [1.,0,0]); th=np.linspace(0,2*np.pi,sides+1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; V=[]; vl=max(R[0]*2.5,.14)*4
    for j in range(k):
        u=u-T[j]*(u@T[j]); u/=np.linalg.norm(u)+1e-9; w=np.cross(T[j],u); d=np.cos(th)[:,None]*u+np.sin(th)[:,None]*w; V.append(V11(P[j]+d*R[j],d,np.c_[(col+.03+.94*np.linspace(0,1,sides+1))/4,np.full(sides+1,-s[j]/vl)]))
    I=[]; e=sides+1
    for j in range(k-1):
        for q in range(sides): a,b,c,d_=j*e+q,j*e+q+1,(j+1)*e+q,(j+1)*e+q+1; I+=[[a,b,c],[b,d_,c]]
    V=np.vstack(V); I=np.array(I); f=np.cross(V[I[:,1],:3]-V[I[:,0],:3],V[I[:,2],:3]-V[I[:,0],:3]); fl=(f*V[I[:,0],3:6]).sum(1)<0; I[fl]=I[fl][:,::-1]; m.add(V,I)
def cards(m,c,ax,up,n_,w,h,cx,row,flip,bend,N4,u0=None,u1=None):      # c = stalk end; double sided; bend = saddle depth, so a card never turns into a thin line
    k=len(c)
    if not k: return
    b=(bend*w)[:,None]*n_; p=np.stack([c-ax*w[:,None]/2+b,c+ax*w[:,None]/2-b,c+ax*w[:,None]/2+up*h[:,None]+b,c-ax*w[:,None]/2+up*h[:,None]-b],1).reshape(-1,3)
    a=np.where(flip,.99,.01) if u0 is None else u0; z=1-a if u1 is None else u1; u=np.stack([a,z,z,a],1); v=np.tile([.995,.995,.005,.005],(k,1)); uv=np.stack([(cx[:,None]+u)/8,(row[:,None]+v)/4],2).reshape(-1,2); I=(np.arange(k)[:,None,None]*4+np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]])).reshape(-1,3); m.add(V11(p,N4.reshape(-1,3),uv),I)
BK=[0,1,1,0,1,2,2,3]       # bark: 0 smooth grey, 1 furrowed, 2 scaly, 3 pine
#        crown base, widest at, top power, limb angle at the bottom/top (deg from flat), leaf card m, droop
SH={0:(.24,.42,1.9,22,68,1.45,.10),1:(.24,.50,2.1,28,66,1.55,.16),2:(.34,.60,1.8,42,72,1.55,.06),3:(.18,.48,2.0,24,64,1.30,.14),4:(.26,.55,2.3,14,58,1.50,.05)}
def broad(ml,mb,b,H,W,kind,nq,r,clear,forest=True):
    base,wide,pw,a0,a1,cs,droop=SH[kind]; base*=r.uniform(.8,1.25)*(1. if forest else .72); R=min(W*.5,H*.38); lean=np.array([r.normal(0,.03),0,r.normal(0,.03)])*H; bc=BK[kind]; r0=.05+.0125*H; near=nq>200; tn=6 if near else 4; hh=np.linspace(0,.93,tn); wob=np.cumsum(r.normal(0,.012*H,(tn,3)),0)*[1,0,1]; wob[0]=0
    T=b+np.c_[hh*0,hh*H,hh*0]+lean*hh[:,None]**1.5+wob*.6; rr=r0*(1-hh)**.8*.98+.012; tube(mb,np.vstack([b-[0,.5,0],b+[0,.05,0],T[1:]]),np.r_[r0*1.7,r0*1.45,rr[1:]],bc,7 if near else 5)
    tp=lambda f:np.array([np.interp(f,hh,T[:,q]) for q in range(3)]); prof=lambda y:np.where(y<wide,(1-((wide-y)/wide)**2.2*.75),np.clip(1-((y-wide)/(1-wide+.02))**pw,.02,1))**.75
    nb=int(np.clip(10+H*.75,12,24)*(1 if near else .75)); y=np.sort(np.clip((np.arange(nb)+r.uniform(0,1,nb))/nb,.02,.99)); az=np.arange(nb)*2.39996+r.uniform(0,6.3)+r.normal(0,.35,nb); lop=1+.22*np.cos(az-r.uniform(0,6.3)); ND=[];NW=[];ax_=[]
    for j in range(nb):
        L=R*prof(y[j])*lop[j]*r.uniform(.72,1.12); an=math.radians(a0+(a1-a0)*y[j]+r.normal(0,7)); tipy=base+(1-base)*y[j]*.97; rise=min(L*math.tan(an),H*.30); s=tp(np.clip(tipy-rise/H,base*.55,.90)); d=np.array([math.cos(az[j]),0,math.sin(az[j])]); e=np.array([b[0],b[1]+tipy*H,b[2]])+lean*tipy**1.5+d*L
        mid=s*.5+e*.5+np.array([0,.10*L,0])+r.normal(0,.05*L,3); q1=s*.75+mid*.25; rb=r0*(.42-.22*y[j])*min(1,L/2.+.3)
        if near or j%2==0: tube(mb,[s,mid,e*.92+mid*.08],[rb,rb*.60,rb*.14],bc,4 if near else 3)
        for t,sp in((.42,.42),(.66,.50),(.86,.42),(1.0,.26)):       # places on the limb that carry side twigs
            c=(1-t)*(1-t)*s+2*t*(1-t)*(2*mid-.5*s-.5*e)+t*t*e; m_=3 if t<1 else 1; k=r.normal(0,1,(m_,3))*[1,.42,1]*L*sp*.52; k[0]*=.25
            for z in k: ND.append(c+z-[0,droop*L*t*.6,0]); NW.append(L*(.55 if t<.5 else 1)); ax_.append(d)
    ND.append(tp(.93)+[0,.03*H,0]); NW.append(R*1.6); ax_.append(np.array([.3,0,.2])); ND,NW,ax_=np.array(ND),np.array(NW),np.array(ax_); vol=R*H/50; nq=int(np.clip(nq*vol**.75,nq*.4,nq*1.7)); k=r.choice(len(ND),nq,p=NW/NW.sum()); s=cs*(R/3.6)**.35*r.uniform(.72,1.2,nq)*(420/nq)**.30*np.clip(vol,.5,1.6)**.12; s=np.clip(s,.55,2.3)
    p=ND[k]+r.normal(0,1,(nq,3))*[1,.5,1]*(R*.13); cen=b+lean*.5+[0,(base+(1-base)*.42)*H,0]; ho=p-cen; el=ho/[R,(1-base)*H*.56,R]; dep=np.linalg.norm(el,axis=1); out=unit(ho)
    g=unit(ax_[k]*.75+unit(p-(b+lean*.5+[0,1,0]*(p[:,1:2]-b[1]))*1.)*.35+np.c_[r.normal(0,.55,nq),r.normal(.12-droop,.42,nq),r.normal(0,.55,nq)]); nn=np.array([0,.62,0])+out*.55+r.normal(0,.55,(nq,3)); nn=unit(nn-g*(nn*g).sum(1,keepdims=True)); ax=np.cross(g,nn)
    inside=(dep<.60+r.normal(0,.10,nq))|((out[:,1]<-.25)&(r.random(nq)<.75)); row=np.where(inside,2,0)+(r.random(nq)<.5); sh=out*.62+np.array([0,.46,0])+nn*np.sign(nn[:,1:2]+1e-9)*.22+r.normal(0,.10,(nq,3)); N4=np.repeat(sh[:,None],4,1); ok=clear(p,s*.6); q=lambda a:a[ok]
    cards(ml,q(p-g*s[:,None]*.5),q(ax),q(g),q(nn),q(s),q(s),np.full(ok.sum(),kind),q(row),q(r.random(nq)<.5),q(r.uniform(.12,.24,nq)*r.choice([-1,1],nq)),q(N4))
def conifer(ml,mb,b,H,W,kind,nf,r,clear,forest=True):
    pine=kind==7; bare=(r.uniform(.42,.58) if pine else r.uniform(.12,.30) if forest else r.uniform(.03,.08)); R=min(W*.5,H*(.20 if not pine else .24)); r0=.045+.0115*H; bc=BK[kind]; lean=np.array([r.normal(0,.012),0,r.normal(0,.012)])*H
    tube(mb,[b-[0,.5,0],b+[0,.1,0],b+[0,.45*H,0]+lean*.3,b+[0,.985*H,0]+lean],[r0*1.35,r0*1.15,r0*.72,.012],bc,7 if nf>150 else 5)
    nf=int(np.clip(nf*(R*H*(1-bare)/45)**.6,nf*.5,nf*1.5)); q=(np.arange(nf)+r.uniform(0,1,nf))/nf; t=bare+(1-bare)*(1-np.sqrt(1-q*.985))/.8775*.975 if not pine else bare+(1-bare)*q*.97; az=np.arange(nf)*2.39996+r.normal(0,.3,nf); f=(t-bare)/(1-bare)
    if pine: L=R*np.sqrt(np.clip(1-(2*f*.9-.75)**2*.8,.06,1))*r.uniform(.6,1.15,nf)+.3; dr=np.radians(5+45*f+r.normal(0,12,nf))
    else: L=(R*(1-f)**(.78 if kind==5 else .60)*(.72+.28*np.clip(f/.12,0,1))*r.uniform(.70,1.18,nf)+.34); dr=np.radians((-26+62*f**1.3 if kind==5 else -8+40*f**1.6)+r.normal(0,7,nf))
    if not pine: L*=np.where(r.random(nf)<.10,.5,1)
    D=np.c_[np.cos(az)*np.cos(dr),np.sin(dr),np.sin(az)*np.cos(dr)]; side=np.c_[-np.sin(az),0*az,np.cos(az)]; e=np.c_[np.cos(az),0*az,np.sin(az)]; o=b+lean*t[:,None]+np.c_[0*t,H*t,0*t]; nrm=np.cross(D,side); nrm*=np.sign(nrm[:,1:2]+1e-9)
    if pine:      # needles sit on the outer part of the boughs
        for j in range(0,nf,3 if nf>120 else 5): tube(mb,[o[j],o[j]+D[j]*L[j]*.55],[r0*.22,r0*.08],bc,4)
        o=o+D*(L*.42)[:,None]; L=L*.62+.55
    for sg in(-1,1):       # two halves, folded along the branch and hanging at the sides
        ro=np.radians(r.uniform(14,46,nf) if not pine else r.uniform(-25,25,nf)); wv=side*np.cos(ro)[:,None]*sg-nrm*np.sin(ro)[:,None]; w=L*r.uniform(.34,.50,nf)*(1.05 if not pine else 1.3)+.12; inn=(r.random(nf)<np.where(f<.12,.55,.28)); row=np.where(inn,2,0)+(r.random(nf)<.5); drop=np.where(inn,.10*L,0)[:,None]*np.array([0,1,0]); up0=e*.62+np.array([0,.46,0])+nrm*.12; N4=np.repeat(up0[:,None],4,1); N4[:,2:]+=e[:,None]*.2; c=o+wv*w[:,None]*.5-drop; ok=clear(c+D*L[:,None]*.6,L*.45); q=lambda a:a[ok]
        n_=q(np.cross(wv*sg,D)); cards(ml,q(c),q(wv*sg),q(D),n_,q(w),q(L),np.full(ok.sum(),kind),q(row),q(row>9),q(np.full(nf,.05)),q(N4),q(np.full(nf,.03 if sg<0 else .5)),q(np.full(nf,.5 if sg<0 else .97)))
def tree(ml,mb,b,H,W,kind,nq,r,clear,forest=True): (broad if kind<5 else conifer)(ml,mb,np.asarray(b,float),H,W,int(kind),int(nq),r,clear,forest)

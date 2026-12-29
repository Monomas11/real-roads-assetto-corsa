# second part of the library: road repairs, drains, crossings, houses, gardens
from things32 import *
import things32 as T3
mat('KT_DECAL','decal','ksPerPixel',1,sp=.02,fmt='DXT5')
HM='HX_WHITE HX_OLD HX_CREAM HX_YELLOW HX_PALE HX_GREY HX_BRICK HX_WOOD HX_RAIL HX_TILE HX_TILEOLD HX_ROOFBR HX_ROOFGR HX_CORR HX_CONC HX_OPEN HX_LIT HX_METAL HX_TRIMW XB_PINK XB_OCHRE XB_LILAC XB_MINT XB_SLATE XB_RED XB_TERRA XB_TIMB XB_DKW XB_LOG XB_CREAM XB_RUB VG_CAR VG_GLASS'.split()
for m_ in HM: borrow(m_,'kalce_houses.kn5')
def decal(h,s0,s1,l0,l1,cell,lift=.0085,lod=170,rot=False,rep=None,k=None,pave=True):    # sticker on the asphalt following it; cell 0-3 long crack (along s), 4-5 web, 6 dark patch, 7 light patch, 8 worn, 9 fresh black patch, 10 joint, 11 leaves, 12 dust, 13 white, 14 red paint, 15 stain
    k=k or K; L=abs(s1-s0); rep=rep or(max(1,round(L/4.)) if cell<4 else 1); e=.004
    for q in range(int(rep)):
        a,b=s0+(s1-s0)*q/rep,s0+(s1-s0)*(q+1)/rep; ns=max(2,int(abs(b-a)/1.)+1); nl=max(2,int(abs(l1-l0)/.9)+1); S,W=np.meshgrid(np.linspace(0,1,ns),np.linspace(0,1,nl),indexing='ij'); p=at(h,(a+(b-a)*S).ravel(),(l0+(l1-l0)*W).ravel()); y=gnd(p); u,v=(W.ravel(),S.ravel()) if not rot else (S.ravel(),W.ravel()); c=cell if cell>3 else (cell+q)%4 if cell<0 else cell; U=np.c_[(c%4+e+u*(1-2*e))/4,(c//4+e+v*(1-2*e))/4]; i=(np.arange(ns-1)[:,None]*nl+np.arange(nl-1)).ravel(); I=np.vstack([np.c_[i,i+1,i+nl+1],np.c_[i,i+nl+1,i+nl]]); V=np.c_[p[:,0],y+lift,p[:,1]]; I=I[np.isfinite(V[I]).all((1,2))]
        if not len(I): continue
        V=np.nan_to_num(V); f=np.cross(V[I[0,1]]-V[I[0,0]],V[I[0,2]]-V[I[0,0]]); I=I if f[1]>0 else I[:,::-1]; k.tri('KT_DECAL','KT_DECAL',V,I,U,lod,np.tile([0,1.,0],(len(V),1)),0)
    note('decal',h,s0,s1,l0,cell)
def crack(h,s0,s1,l,cell=None,w=.55): decal(h,s0,s1,l-w/2,l+w/2,int(r.integers(0,4)) if cell is None else cell)          # long crack along the lane
def across(h,s,l0=-3.1,l1=3.1,cell=10,w=.5): decal(h,s-w/2,s+w/2,l0,l1,cell,rot=False)                                    # joint across the road
def leaves(h,s0,s1,l,w=1.): n=max(1,int((s1-s0)/3.)); [decal(h,s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n,l-w/2,l+w/2,11,.02,130,rot=True) for i in range(n)]
def zebra(h,s,l0=-3.1,l1=3.1,n=6,w=3.,red=0.): 
    if red: decal(h,s-w/2-red,s-w/2,l0,l1,14,lift=.012,lod=400)
    b=(l1-l0)/(2*n-1); [decal(h,s-w/2,s+w/2,l0+2*i*b,l0+(2*i+1)*b,13,lift=.016,lod=400) for i in range(n)]
def paint(h,s0,s1,l0,l1): decal(h,s0,s1,l0,l1,13,lift=.015,lod=400)
def quadpaint(h,S,L,k=None,cell=13,lift=.016):      # painted four-sided spot; S,L = the four corners along and beside the road
    k=k or K; q=at(h,np.asarray(S,float),np.asarray(L,float)); y=g_(q); k.quad('KT_DECAL','KT_DECAL',np.c_[q[:,0],y+lift,q[:,1]],1.,np.tile([(cell%4+.5)/4,(cell//4+.5)/4],(4,1)),400,(0,1,0),cast=0)
def hatch(h,T,step=1.05,w=.42,line=.12,sl=1,k=None):      # painted hatched area: T=[(s,left l,right l),..] along the road; two border lines and slanted bars
    T=np.array(T,float); a=lambda s:np.interp(s,T[:,0],T[:,1]); b=lambda s:np.interp(s,T[:,0],T[:,2]); S=np.arange(T[0,0],T[-1,0],1.5); S=np.r_[S,T[-1,0]]
    for s0,s1 in zip(S[:-1],S[1:]):
        for f in(a,b): quadpaint(h,[s0,s0,s1,s1],[f(s0)-line/2,f(s0)+line/2,f(s1)+line/2,f(s1)-line/2],k)
    for s0 in np.arange(T[0,0]-2,T[-1,0]+2,step):
        A,B=a(s0),b(s0); d=(B-A)*.8*sl
        if B-A<.35 or min(s0,s0+d)<T[0,0] or max(s0,s0+d)+w>T[-1,0]: continue
        n=max(1,int((B-A)/1.2)); t=np.linspace(0,1,n+1)
        for u,v in zip(t[:-1],t[1:]): f=lambda x:(s0+d*x,a(s0+d*x)+(b(s0+d*x)-a(s0+d*x))*x); (p0,q0),(p1,q1)=f(u),f(v); quadpaint(h,[p0,p1,p1+w,p0+w],[q0,q1,q1,q0],k)
_o=T3.signs_sheet
def grate(h,s,l,w=.5,d=.35,k=None):     # drain grating in the road edge
    k=k or K; p,y,u,n=frame(h,s,l); [k.box('KT_LID','KT_FLAT',p+n*x,(w/2,.012),u,y-.02,y+.012,1,'slate',140) for x in np.linspace(-d/2,d/2,7)]; k.box('KT_LID','KT_FLAT',p,(w/2,d/2),u,y-.02,y+.004,1,'dark',140); note('grate',h,s,l)
def lid(h,s,l,R_=.32,k=None): k=k or K; p,y=pt(h,s,l); k.tube('KT_LID','KT_FLAT',(p[0],y-.02,p[1]),(p[0],y+.008,p[1]),R_,'black',20,160,cap=True); note('lid',h,s,l)
def chevron(h,s,l,way='l',to='K',w=.6,n=1,base=.75,posts=1): sign(h,s,l,[('ch'+way,'rect',w,w)],to,base=base,posts=posts)
def mirror(h,s,l,to='K',turn=.5,two=False): 
    for i in range(2 if two else 1): sign(h,s+i*.02,l+i*.75,[('mirror','round',.8,.8)],to,base=2.,turn=turn*(1 if i==0 else -1))
LOW=None      # things.py of the circle sets it: ends of kerbs go down at drives
def pavement(h,s0,s1,l0,l1,ht=.12,m='KT_CONCMID',k=None):    # raised walkway with a kerb
    k=k or K; a,b=sorted((l0,l1),key=abs); s,L,P=k.line(h,s0,s1,a,1.); n=out(h,s,L); y=g1(g_(P),2,mode='nearest'); y=LOW(h,s,L,y,ht) if LOW else y; W=abs(b-a); k.run('1ROAD_KTPAVE',m,P,[(0,-.15),(0,ht-.02),(.02,ht),(.14,ht)],y,2.,side=n); k.run('1ROAD_KTPAVE','KT_ASPH' if m=='asph' else m,P,[(.14,ht),(W,ht+.02),(W,-.03),(W+.4,-.45)],y,2.,side=n); note('pavement',h,s0,s1,l0)
def carpark(h,s,l,col=0,turn=0.,k=None): pass
WALLS=dict(white='HX_WHITE',cream='HX_CREAM',yellow='HX_YELLOW',pale='HX_PALE',grey='HX_GREY',old='HX_OLD',brick='HX_BRICK',wood='HX_WOOD',dark='XB_DKW',pink='XB_PINK',ochre='XB_OCHRE',lilac='XB_LILAC',mint='XB_MINT',terra='XB_TERRA',timber='XB_TIMB',log='XB_LOG',stone='XB_RUB',conc='HX_CONC'); ROOFS=dict(tile='HX_TILE',old='HX_TILEOLD',brown='HX_ROOFBR',grey='HX_ROOFGR',slate='XB_SLATE',corr='HX_CORR',metal='HX_METAL')
WN={'w':(1,1.15,1.3,.95),'W':(0,1.25,1.35,.95),'n':(3,.7,1.25,.95),'m':(9,1.5,1.35,.95),'o':(12,.95,1.15,1.),'t':(15,2.1,1.35,.95),'q':(1,.75,.75,1.35),'d':(4,1.05,2.1,.1),'D':(10,1.35,2.15,.1),'a':(5,1.2,2.3,.1),'g':(6,2.7,2.25,.05),'G':(7,3.,2.6,.05),'B':(8,3.2,3.,.05),'l':(14,1.15,1.3,.95)}
def house(h,s,l,L=11.,W=9.,st=2,wall='white',roof='tile',front='ww.ww/wwwww',side='ww/ww',turn=0.,gz=False,pitch=.75,plinth=None,shut=None,gable=None,balc=None,chim=1,over=.8,hip=0.,k=None,low=1.5,upper=None):
    # l = middle of the house; L along the road, W deep; front/side: window rows from the ground up, letters of WN, '.' = nothing; gz: gable to the road; balc=(row,x0,x1) parts 0..1; upper: other wall for the top floor
    k=k or F; p,_,u,n=frame(h,s,l,turn); f=-n*np.sign(l); fr=f; v=lambda x,y_,z:np.array([p[0]+u[0]*x+f[0]*z,y_,p[1]+u[1]*x+f[1]*z]); cs=np.array([v(a*L/2,0,b*W/2)[[0,2]] for a in(-1,1) for b in(-1,1)]); g=g_(cs); y=float(np.median(np.r_[g,g_(p[None])]))+.1; lo=float(g.min())-1.; ev=y+2.85*st+.3; wm=WALLS[wall]; rm=ROOFS[roof]; lod=1400
    hw=(L if gz else W)/2; rg=ev+hw*pitch; Q=lambda m,q,o,sc=3.,uv=None,lo_=lod,nm='KT_HOUSE',cast=1:k.quad(nm,m,q,sc,uv,lo_,o,cast=cast)
    U=lambda x,z:v(x,0,z)-v(0,0,0)
    for z,o in((W/2,U(0,1)),(-W/2,U(0,-1))): Q(wm,[v(-L/2,lo,z),v(L/2,lo,z),v(L/2,ev,z),v(-L/2,ev,z)],o)
    for x,o in((-L/2,U(-1,0)),(L/2,U(1,0))): Q(wm,[v(x,lo,-W/2),v(x,lo,W/2),v(x,ev,W/2),v(x,ev,-W/2)],o)
    if upper: 
        um=WALLS[upper]; e=.03; yb=y+2.85*(st-1)+.25
        for z,o in((W/2+e,U(0,1)),(-W/2-e,U(0,-1))): Q(um,[v(-L/2-e,yb,z),v(L/2+e,yb,z),v(L/2+e,ev,z),v(-L/2-e,ev,z)],o)
        for x,o in((-L/2-e,U(-1,0)),(L/2+e,U(1,0))): Q(um,[v(x,yb,-W/2-e),v(x,yb,W/2+e),v(x,ev,W/2+e),v(x,ev,-W/2-e)],o)
    if plinth:
        e=.04; pm=WALLS[plinth]
        for z,o in((W/2+e,U(0,1)),(-W/2-e,U(0,-1))): Q(pm,[v(-L/2-e,lo,z),v(L/2+e,lo,z),v(L/2+e,y+.6,z),v(-L/2-e,y+.6,z)],o)
        for x,o in((-L/2-e,U(-1,0)),(L/2+e,U(1,0))): Q(pm,[v(x,lo,-W/2-e),v(x,lo,W/2+e),v(x,y+.6,W/2+e),v(x,y+.6,-W/2-e)],o)
    A,Bz=(L,W) if not gz else (W,L); pv=(lambda a,yy,b:v(a,yy,b)) if not gz else (lambda a,yy,b:v(b,yy,a)); hx=hip*hw      # ridge runs along a
    for sg in(-1,1):       # gables (cut back when hipped)
        gm=WALLS[gable] if gable else WALLS[upper] if upper else wm; a=sg*A/2; T=[pv(a,ev,-Bz/2),pv(a,ev,Bz/2),pv(a,rg,0)]; o=pv(sg,0,0)-pv(0,0,0)
        if hip<=.01: q=np.array(T); n_=np.cross(q[1]-q[0],q[2]-q[0]); k.tri('KT_HOUSE',gm,q,[(0,1,2) if n_@o>0 else (0,2,1)],np.array([(0,hw*pitch/3),(Bz/3,hw*pitch/3),(Bz/6,0)]),lod)
        else: z0=ev-over*pitch; e=A/2+over; k.tri('KT_HOUSE',rm,(q:=np.array([pv(sg*e,z0,-Bz/2-over),pv(sg*e,z0,Bz/2+over),pv(sg*(A/2-hx),rg,0)])+[0,.16,0]),[(0,1,2) if np.cross(q[1]-q[0],q[2]-q[0])[1]>0 else (0,2,1)],np.array([(0,3.),(Bz/2.2,3.),(Bz/4.4,0)]),lod)
    for sg in(-1,1):
        z0=ev-over*pitch; e=A/2+over; r_=A/2-hx if hip>.01 else e; q=np.array([pv(-e,z0,sg*(Bz/2+over)),pv(e,z0,sg*(Bz/2+over)),pv(r_,rg,0),pv(-r_,rg,0)])+[0,.16,0]; sl_=np.hypot(hw+over,(hw+over)*pitch); uv=np.array([(-e,sl_),(e,sl_),(r_,0),(-r_,0)])/3.; Q(rm,q,(0,1,0),uv=uv); Q('HX_RAIL',q-[0,.15,0],(0,-1,0),1.6)
        for i,j in((0,1),(1,2),(3,0)): c=(q[i]+q[j])/2-q.mean(0); Q('HX_RAIL',[q[i]-[0,.15,0],q[j]-[0,.15,0],q[j],q[i]],c,1.6)
        a,b=q[0]+[0,.02,0],q[1]+[0,.02,0]; k.beam('KT_TRIM','HX_METAL',a,b,.13,.1,lod=450)
    def op(ch,x,yb,w,hh,face,fr_='HX_TRIMW'):
        c,_,_,_=WN[ch]; e=.05; P={'f':lambda a,b,d:v(a,b,W/2+d),'l':lambda a,b,d:v(-L/2-d,b,a),'r':lambda a,b,d:v(L/2+d,b,a)}[face]; o={'f':U(0,1),'l':U(-1,0),'r':U(1,0)}[face]; u0,v0=(c%4)/4+.003,(c//4)/4+.003; u1,v1=u0+.244,v0+.244; k.quad('KT_OPEN','HX_LIT' if ch=='l' else 'HX_OPEN',[P(x-w/2,yb,e),P(x+w/2,yb,e),P(x+w/2,yb+hh,e),P(x-w/2,yb+hh,e)],uv=np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]),out=o,lod=900)
        if ch in'wWnmoqtl':
            for a,b,c0,c1 in((x-w/2-.09,x-w/2,yb-.02,yb+hh+.09),(x+w/2,x+w/2+.09,yb-.02,yb+hh+.09),(x-w/2,x+w/2,yb+hh,yb+hh+.09)): k.quad('KT_TRIM',fr_,[P(a,c0,.075),P(b,c0,.075),P(b,c1,.075),P(a,c1,.075)],1.,out=o,lod=350)
            k.beam('KT_TRIM','HX_CONC',P(x-w/2-.1,yb-.05,.1),P(x+w/2+.1,yb-.05,.1),.16,.07,lod=350)
            if shut: [k.quad('KT_TRIM',shut,[P(a,yb-.03,.07),P(b,yb-.03,.07),P(b,yb+hh+.03,.07),P(a,yb+hh+.03,.07)],1.,out=o,lod=500) for a,b in((x-w/2-.62,x-w/2-.1),(x+w/2+.1,x+w/2+.62))]
    for face,txt,wd in(('f',front,L),('l',side,W),('r',side,W)):
        for i,row in enumerate(txt.split('/')):
            for j,ch in enumerate(row):
                if ch=='.': continue
                x=-wd/2+wd*(j+.5)/len(row); ch='l' if ch in'wW' and r.random()<.12 else ch; c,w,hh,yy=WN[ch]; w=min(w,wd/len(row)*.86); yb=y+yy+2.85*i
                if yb+hh>ev and not(gz==(face=='f')): continue        # no window in the roof
                op(ch,x,yb,w,hh,face)
    if balc:
        i,a,b=balc; yb=y+2.85*i-.02; x0,x1=-L/2+L*a,-L/2+L*b; k.box('KT_TRIM','HX_CONC',v((x0+x1)/2,0,W/2+.65)[[0,2]],((x1-x0)/2,.65),u,yb-.16,yb,2.,lod=700,bot=True)
        for q in range(int((x1-x0)/.14)+1): xx=x0+q*.14; k.beam('KT_TRIM','HX_WOOD',v(xx,yb,W/2+1.26),v(xx,yb+.95,W/2+1.26),.09,.025,lod=250)
        for z_ in(.95,.15): k.beam('KT_TRIM','HX_RAIL',v(x0,yb+z_,W/2+1.26),v(x1,yb+z_,W/2+1.26),.07,lod=700)
        k.quad('KT_TRIM','HX_WOOD',[v(x0,yb+.1,W/2+1.24),v(x1,yb+.1,W/2+1.24),v(x1,yb+.93,W/2+1.24),v(x0,yb+.93,W/2+1.24)],1.2,out=U(0,1),lod=700); [k.beam('KT_TRIM','HX_RAIL',v(xx,yb+.95,W/2),v(xx,yb+.95,W/2+1.26),.06,lod=500) for xx in(x0,x1)]
    for c in range(chim): a=A*(.22-.4*c); q=pv(a,0,Bz*.08)[[0,2]]; k.box('KT_HOUSE','HX_BRICK',q,(.33,.33),u,ev,rg+.9,2.,lod=lod); k.box('KT_HOUSE','HX_CONC',q,(.42,.42),u,rg+.9,rg+1.,2.,lod=lod)
    note('house',h,s,l,wall,roof)
def garden(h,s,l,L=8.,W=5.,turn=0.,rows=5,k=None):      # vegetable beds: tilled strips and plants
    k=k or F; p,y,u,n=frame(h,s,l,turn)
    for i in range(rows):
        c=p+n*(W*((i+.5)/rows-.5)); yy=float(g_(c[None])[0]); k.box('KT_BED','KT_FLAT',c,(L/2,W/rows*.36),u,yy-.1,yy+.09,1,'iron',400); m=int(L*4); q=c+u*r.uniform(-L/2,L/2,m)[:,None]+n*r.normal(0,.08,m)[:,None]; H=r.uniform(.22,.6,m)*(1+.5*(i%3==0)); k.cards('HX_GREEN' if i%2 else 'RE_PLANT',np.c_[q[:,0],g_(q)+.05,q[:,1]],H*1.1,H,r.uniform(0,3.14,m),r.integers(0,2 if i%2 else 4,m),2 if i%2 else 4,lod=200)
    note('garden',h,s,l)
def polytunnel(h,s,l,L=10.,W=4.,turn=0.,k=None):
    k=k or F; p,y,u,n=frame(h,s,l,turn); a=np.linspace(0,np.pi,11); P=np.array([[*(p+u*x+n*np.cos(b)*W/2)[:1],y-.1+np.sin(b)*W*.55,(p+u*x+n*np.cos(b)*W/2)[1]] for x in(-L/2,L/2) for b in a]); C=np.array([p[0],y,p[1]]); [k.quad('KT_SHED','KT_FLAT',[P[i],P[i+1],P[i+12],P[i+11]],uv='plaster',out=P[i]-C) for i in range(10)]
    for q,sg in((P[:11],-1),(P[11:],1)): o=np.array([u[0],0,u[1]])*sg; k.tri('KT_SHED','KT_FLAT',q,[(0,i,i+1) if np.cross(q[i]-q[0],q[i+1]-q[0])@o>0 else (0,i+1,i) for i in range(1,10)],np.tile(fc('plaster'),(11,1)),700)
    note('polytunnel',h,s,l)
def well(h,s,l,k=None): pass
def chapel(h,s,l,ht=2.4,turn=0.,k=None):     # small wayside shrine
    k=k or K; p,y,u,n=frame(h,s,l,turn); f=-n*np.sign(l); v=lambda a,b,c:np.array([p[0]+u[0]*a+f[0]*c,b,p[1]+u[1]*a+f[1]*c]); k.box('KT_SHRINE','HX_WHITE',p,(.45,.4),u,y-.2,y+ht,2.); k.quad('KT_SHRINE','KT_FLAT',[v(-.26,y+1.,.41),v(.26,y+1.,.41),v(.26,y+1.9,.41),v(-.26,y+1.9,.41)],uv='slate',out=v(0,0,1)-v(0,0,0))
    for sg in(-1,1): k.quad('KT_SHRINE','HX_TILE',[v(sg*.65,y+ht-.1,-.55),v(sg*.65,y+ht-.1,.6),v(0,y+ht+.55,.6),v(0,y+ht+.55,-.55)],1.5,out=(0,1,0),two=True)
    q=np.array([v(-.45,y+ht,.4),v(.45,y+ht,.4),v(0,y+ht+.45,.4)]); k.tri('KT_SHRINE','HX_WHITE',q,[(0,1,2),(0,2,1)],np.array([(0,0),(.3,0),(.15,.2)])); k.beam('KT_SHRINE','KT_FLAT',v(0,y+ht+.5,.5),v(0,y+ht+1.,.5),.05,uv='black'); k.beam('KT_SHRINE','KT_FLAT',v(-.16,y+ht+.83,.5),v(.16,y+ht+.83,.5),.05,uv='black'); note('shrine',h,s,l)
def shelter(h,s,l,L=3.2,W=1.5,k=None):      # bus shelter, glass and metal
    k=k or K; p,y,u,n=frame(h,s,l); f=-n*np.sign(l); v=lambda a,b,c:np.array([p[0]+u[0]*a+f[0]*c,b,p[1]+u[1]*a+f[1]*c]); [k.beam('KT_SHELTER','KT_FLAT',v(a,y-.1,c),v(a,y+2.35,c),.07,uv='mid') for a in(-L/2,0,L/2) for c in(-W/2,W/2) if not(a==0 and c>0)]; k.box('KT_SHELTER','KT_FLAT',p+f*.1,(L/2+.2,W/2+.25),u,y+2.35,y+2.5,1,'mid',bot=True); [k.quad('KT_SHELTER','VG_GLASS',q,1.,two=True,lod=500,cast=0) for q in([v(-L/2,y+.25,-W/2),v(L/2,y+.25,-W/2),v(L/2,y+2.1,-W/2),v(-L/2,y+2.1,-W/2)],[v(-L/2,y+.25,-W/2),v(-L/2,y+.25,W/2),v(-L/2,y+2.1,W/2),v(-L/2,y+2.1,-W/2)],[v(L/2,y+.25,-W/2),v(L/2,y+.25,W/2),v(L/2,y+2.1,W/2),v(L/2,y+2.1,-W/2)])]; k.box('KT_SHELTER','KT_WNEW',p-f*(W/2-.3),(L/2-.2,.2),u,y+.42,y+.48,1.,bot=True); note('shelter',h,s,l)
def up(h,s0,s1,side,ht,lo=4.,hi=40.):      # line on the slope that lies ht metres above the road -> [(s,l)..] for netfence etc.
    o=[]; L=np.arange(lo,hi,.5)
    for s in np.arange(s0,s1+.1,4.): y=gnd(at(h,np.full(len(L),s),L*side)); y0=gnd(at(h,s,0))[0]; j=np.where(y>y0+ht)[0]; o.append((s,L[j[0]] if len(j) else np.nan))
    s=np.array([a for a,_ in o]); l=np.array([b for _,b in o]); w=np.isfinite(l)
    if w.sum()<2: return [(s0,side*12.),(s1,side*12.)]
    l=g1(np.interp(s,s[w],l[w]),1.5,mode='nearest'); return list(zip(s,l*side))
def retain(h,s0,s1,l,m='KT_STONE',depth=9.,k=None):      # wall that carries the road, seen from below: from the road edge down to the ground
    k=k or K; s,L,P=K.line(h,s0,s1,l,1.); n=out(h,s,L); y=g1(g_(at(h,s,np.sign(l)*3.)),3)-.12; g=np.array([np.nanmin(np.r_[gnd(P[i]+n[i]*np.array([[.3],[.9],[1.6]])),y[i]-.3]) for i in range(len(s))]); lo=np.maximum(g-.6,y-depth); U=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; b=np.arange(len(s)-1); q=P+n*((y-lo)*.08)[:,None]; V=np.stack([np.c_[P[:,0],y,P[:,1]],np.c_[q[:,0],lo,q[:,1]]],1).reshape(-1,3); uv=np.stack([np.c_[U,0*s],np.c_[U,y-lo]],1).reshape(-1,2)/2.4; I=np.vstack([np.c_[b*2,b*2+2,b*2+3],np.c_[b*2,b*2+3,b*2+1]]); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); O=np.c_[n[:,0],0*s,n[:,1]][I[:,0]//2]; w=(f*O).sum(1)<0; I[w]=I[w][:,::-1]; k.tri('KT_WALL',m,V,I,uv,900); note('retain',h,s0,s1,l,'height %.1f'%np.median(y-lo))
def lane_cracks(h,s0,s1,dens=1.,webs=0.):      # scattered cracks as noted, dens = share of the length
    L=s1-s0
    for _ in range(max(1,int(L*dens/14))): a=r.uniform(s0,s1-8); b=min(s1,a+r.uniform(6,18)); crack(h,a,b,r.choice([-1.9,-1.1,.35,1.2,2.1])+r.normal(0,.2))
    for _ in range(int(L*webs/12)): a=r.uniform(s0,s1); l=r.choice([-2.1,-1.,1.,2.1]); decal(h,a,a+r.uniform(2,3.5),l-1.,l+1.,int(r.integers(4,6)))
def fallen(h,s0,s1,l,n,sz=(.2,.6)): stones(h,s0,s1,l-.5,l+.5,n,sz,'KT_ASHLAR')
def bin_(h,s,l,col='KT_WDARK',k=None): k=k or K; p,y,u,n=frame(h,s,l); k.box('KT_BOX',col,p,(.32,.32),u,y-.05,y+.95,.8); k.box('KT_BOX','KT_FLAT',p,(.36,.36),u,y+.95,y+1.02,1,'dark'); k.box('KT_BOX','KT_FLAT',p-n*.0,(.18,.335),u,y+.5,y+.75,1,'yellow'); note('bin',h,s,l)
def island(h,s0,s1,w=1.6,c=0.):      # painted hatched wedge around the centre line
    mid=(s0+s1)/2
    for s in np.arange(s0+2,s1-2,3.): q=w/2*min(1,(s-s0)/12,(s1-s)/12); (q>.2) and paint(h,s,s+.5,c-q,c+q)
def rock_foot(h,s0,s1,side=-1,kerb_=True,n=.25,dl=True):       # the usual foot of a cut: kerb, drain strip with leaves, fallen stones, weeds
    if kerb_: kerb(h,s0,s1,side*3.95)
    fallen(h,s0,s1,side*4.7,max(2,int((s1-s0)*n*.6)),(.12,.42)); stones(h,s0,s1,*sorted((side*5.6,side*4.3)),int((s1-s0)*n*2),(.06,.2)); plants(h,s0,s1,side*4.5,.8)
def foot(h,s0,s1,l,n=.25,k_=False):      # foot of a cut whose road edge is at l (sign gives the side)
    d=np.sign(l); k_ and kerb(h,s0,s1,l)
    fallen(h,s0,s1,l+d*.8,max(2,int((s1-s0)*n*.6)),(.12,.42)); stones(h,s0,s1,*sorted((l+d*1.6,l+d*.35)),int((s1-s0)*n*2),(.06,.2)); plants(h,s0,s1,l+d*.6,.8)
def stubs(h,s0,s1,l,step=3.2,r=.2):      # round concrete anchor heads standing out of the rock foot
    for s in np.arange(s0,s1,step): p,y,u,n=frame(h,s,l); d=np.sign(l); K.tube('KT_BLOCK','KT_CONCMID',np.r_[p[0],y+.6,p[1]]+np.r_[n[0],0,n[1]]*d*.5,np.r_[p[0],y+.6,p[1]]-np.r_[n[0],0,n[1]]*d*.1,r,(.3,.3),10,220,cap=True)
def board(h,s,l,to='K'): sign(h,s,l,[('stripe','rect',.25,1.)],to,base=.25); p,y,u,n=frame(h,s,l); K.box('KT_BOX','KT_FLAT',p,(.4,.3),u,y,y+.1,1,'black',200)
GLY={'S':[(0,.62,0,.14),(0,.62,.43,.57),(0,.62,.86,1),(0,.16,.43,1),(.46,.62,0,.57)],'O':[(0,.16,0,1),(.46,.62,0,1),(0,.62,0,.1),(0,.62,.9,1)],'L':[(0,.16,0,1),(0,.62,0,.12)],'A':[(0,.16,0,.9),(.46,.62,0,.9),(.1,.52,.88,1),(0,.62,.4,.52)]}
def word(h,s,l,txt='SOLA',to='K',ht=2.8):
    d=1 if to=='K' else -1; w=.72; x=-(len(txt)*w-.1)/2
    for c in txt:
        for a,b,e,f in GLY[c]: q=sorted((l+d*(x+a),l+d*(x+b))); t=sorted((s+d*e*ht,s+d*f*ht)); paint(h,t[0],t[1],q[0],q[1])
        if c=='S': [paint(h,*sorted((s+d*(ht+.25+i*.14),s+d*(ht+.39+i*.14))),*sorted((l+d*(x+.31-.08-i*.08),l+d*(x+.31+.08+i*.08)))) for i in range(3)]
        x+=w
def cross(h,s,l,L=2.6,w=1.8): [paint(h,s+i*L/40,s+(i+1)*L/40,l+(e*(i-19.5)/19.5)*w/2-.11,l+(e*(i-19.5)/19.5)*w/2+.11) for i in range(40) for e in(-1,1)]

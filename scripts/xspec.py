# v24: houses and yards of the extension as they stand in the photos. Exec'd inside xhouse.py (after class House and village.py helpers).
for nm_,lk_,c_ in(('XB_PYEL','HX_WHITE',(208,194,142)),('XB_OCHRE','HX_WHITE',(190,150,94)),('XB_BLOCK','HX_WHITE',(142,142,138)),('XB_LILAC','HX_WHITE',(172,168,178)),('XB_MINT','HX_WHITE',(148,188,156)),('XB_MINTD','HX_WHITE',(104,150,116)),('XB_BASE','HX_OLD',(106,88,72)),('XB_OLDW','HX_OLD',(176,170,154)),('XB_SLATE','HX_ROOFGR',(66,68,74)),('XB_RED','HX_TRIMW',(132,34,28)),('XB_ENG','HX_TRIMW',(190,42,32)),('XB_ORAN','HX_TRIMW',(210,92,26)),('XB_BLUE','HX_TRIMW',(28,66,144)),('XB_TERRA','HX_WHITE',(158,86,62)),('XB_TIMB','HX_WOOD',(148,92,50)),('XB_DKW','HX_WOOD',(68,50,38)),('XB_SOLAR','HX_METAL',(20,26,44)),('XB_FOIL','HX_WHITE',(206,214,206)),('XB_LOG','HX_WOOD',(142,112,80)),('XB_IVY','HX_WHITE',(52,72,34))): tint(nm_,lk_,c_)
tint('XB_CREAM','HX_WHITE',(212,200,166))
def _rub(n=512,seed=3):      # irregular rubble stone wall, tiles both ways
    g=np.random.default_rng(seed); P=np.array([((i+.5*(j%2)+g.uniform(-.28,.28))/6*n,(j+.5+g.uniform(-.2,.2))/14*n) for j in range(14) for i in range(6)]); C_=np.clip(g.normal(0,1,(len(P),1))*13+g.normal(0,1.5,(len(P),3))+[134,130,121],84,172); Q=np.vstack([P+[a*n,b*n] for a in(-1,0,1) for b in(-1,0,1)])*[1,1.35]; yy,xx=np.mgrid[:n,:n]; d,j=cKDTree(Q).query(np.c_[xx.ravel(),yy.ravel()*1.35],k=2); e=(d[:,1]-d[:,0]).reshape(n,n); im=C_[j[:,0]%len(P)].reshape(n,n,3); w=np.clip((e-1)/6,0,1)[...,None]; v=(np.asarray(Image.fromarray(g.integers(0,255,(64,64),'u1')).resize((n,n),3),float)-128)*.16+g.normal(0,5,(n,n)); im=(im*(.86+.14*np.clip(e/40,0,1))[...,None]+v[...,None])*w+np.array([92,88,78])*(1-w); mo=np.asarray(Image.fromarray(g.integers(0,255,(12,12),'u1')).resize((n,n),3),float)[...,None]/255; k=np.clip((mo-.72)*2,0,.35); return Image.fromarray((im*(1-k)+np.array([74,84,52])*k).clip(0,255).astype('u1'))
own('XB_RUB','HX_OLD',_rub())
import xdl as D; D.K=K
from xdl import cyl as Cy,plate as Pl
SMK=[]
def pan(h,sd,a,b,y0,y1,d0,d1,m,sc=1.,name='HX_TRIM',lod=(0,450),skip=''):   # box standing out from a wall
    x0,x1,z0,z1=h.dim
    if sd=='f': h.box(m,(a,y0,z1+d0),(b,y1,z1+d1),sc,name,lod,skip=skip)
    elif sd=='l': h.box(m,(x0-d1,y0,a),(x0-d0,y1,b),sc,name,lod,skip=skip)
    elif sd=='b': h.box(m,(a,y0,z0-d1),(b,y1,z0-d0),sc,name,lod,skip=skip)
    else: h.box(m,(x1+d0,y0,a),(x1+d1,y1,b),sc,name,lod,skip=skip)
def span(h,sd): x0,x1,z0,z1=h.dim; return (x0,x1) if sd in'fb' else (z0,z1)
def wp(h,sd,a,y,d): x0,x1,z0,z1=h.dim; return (a,y,z1+d) if sd=='f' else (a,y,z0-d) if sd=='b' else (x0-d,y,a) if sd=='l' else (x1+d,y,a)
def ON(sd): return {'f':(0,0,1),'l':(-1,0,0),'r':(1,0,0),'b':(0,0,-1)}[sd]
WN={'w':(1,1.15,1.3,.95),'W':(0,1.25,1.35,.95),'n':(3,.7,1.25,.95),'m':(9,1.5,1.35,.95),'o':(12,.95,1.15,1.),'t':(15,2.1,1.35,.95),'q':(1,.75,.75,1.35),'d':(4,1.05,2.1,.1),'D':(10,1.35,2.15,.1),'a':(5,1.2,2.3,.1),'g':(6,2.7,2.25,.05),'G':(7,3.,2.6,.05),'B':(8,3.2,3.,.05),'h':(11,.8,.8,1.6),'b':(10,1.,2.1,.1),'l':(14,1.15,1.3,.95)}
def front(h,sd,txt,sh=None,fr='HX_RAIL',fl=0,fh=2.95):
    a,b=span(h,sd)
    for i,row in enumerate(txt.split('/')):
        for j,ch in enumerate(row):
            if ch=='.': continue
            t=(j+.5)/len(row); x=b-(b-a)*t if sd in'rb' else a+(b-a)*t; c,w,hh,y=WN[ch]; w=min(w,(b-a)/len(row)*.92); ch='l' if ch in'wW' and r.random()<.13 else ch; c,w,hh,y=WN[ch]; w=min(w,(b-a)/len(row)*.92); k=ch in'wWnmoqtl'
            if ch=='B' and h.eave<3.4: hh=h.eave-.4
            h.op(c,x,y+fh*i,w,hh,sd,frame=None if ch in'GB' else fr,sill=k,lit=ch=='l',flowers=k and i>=1 and fl and sd=='f' and (j%2==0 or fl>1))
            if sh and ch in'wWnl': [pan(h,sd,min(q),max(q),y+fh*i-.03,y+fh*i+hh+.03,.015,.06,sh) for q in((x-w/2-.10-min(.5,w*.48),x-w/2-.10),(x+w/2+.10,x+w/2+.10+min(.5,w*.48)))]
def frust(h,y0,A,y1,B,m,over=0):    # sloping roof between two rectangles (x0,x1,z0,z1)
    a=[(A[0],y0,A[2]),(A[0],y0,A[3]),(A[1],y0,A[3]),(A[1],y0,A[2])]; b=[(B[0],y1,B[2]),(B[0],y1,B[3]),(B[1],y1,B[3]),(B[1],y1,B[2])]
    for i,o in enumerate(((-1,.6,0),(0,.6,1),(1,.6,0),(0,.6,-1))):
        j=(i+1)%4; q=np.array([a[i],a[j],b[j],b[i]],float); q=q[[0,1,2]] if np.allclose(q[2],q[3]) else q; h.poly(m,q,out=o,name='HX_ROOF'); h.poly('HX_RAIL',q-[0,.14,0],out=tuple(-np.array(o)),name='HX_ROOF',scale=1.6); c=np.array(o)*[1,0,1]; h.poly('HX_RAIL',[q[0]-[0,.14,0],q[1]-[0,.14,0],q[1],q[0]],out=tuple(c),name='HX_ROOF',scale=1.6)
def walls4(h,m,x0,x1,z0,z1,y0,y1):
    for q,o in(([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(0,0,1)),([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,-1)),([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],(-1,0,0)),([(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],(1,0,0))): h.poly(m,q,out=o,name='HX_WALL',phys=True)
def lean(h,sd,a,b,dep,ylo,yhi,roof,post='HX_RAIL',base=None):      # lean-to roof on posts along a wall
    P=lambda x,y,d:wp(h,sd,x,y,d); o=np.array(ON(sd))*.5+[0,1,0]; q=np.array([P(a-.2,yhi,0),P(b+.2,yhi,0),P(b+.2,ylo,dep+.35),P(a-.2,ylo,dep+.35)]); h.poly(roof,q,out=tuple(o),name='HX_ROOF'); h.poly('HX_RAIL',q-[0,.12,0],out=tuple(-o),name='HX_ROOF',scale=1.6); h.poly('HX_RAIL',[q[3]-[0,.14,0],q[2]-[0,.14,0],q[2],q[3]],out=ON(sd),name='HX_ROOF',scale=1.6)
    if post:
        pan(h,sd,a,b,ylo-.14,ylo+.02,dep-.16,dep,post)
        for x in np.linspace(a+.1,b-.1,max(2,int((b-a)/3.2)+1)): pan(h,sd,x-.08,x+.08,-1,ylo-.1,dep-.16,dep,post)
    if base: pan(h,sd,a,b,-1,.95,dep-.12,dep+.05,base,2.); [pan(h,sd,x-.02,x+.02,-1,.95,0,dep,base,2.) for x in(a+.02,b-.02)]
def dorm(h,n,eave,ridge,roof,wall):
    x0,x1,z0,z1=h.dim; zm=(z0+z1)/2; z=zm+(z1-zm)*.62; yr=ridge-(ridge-eave)*.62
    for x in np.linspace(x0,x1,n+2)[1:-1]:
        h.box(wall,(x-.8,yr-.6,zm+.2),(x+.8,yr+1.25,z),3.,'HX_BODY',(0,700)); h.op(1,x,yr+.22,1.,.9,z=z,sill=False,frame=None); q=[(x-1.05,yr+1.2,z+.35),(x,yr+1.85,z+.35),(x,yr+1.85,zm),(x-1.05,yr+1.2,zm)]; h.poly(roof,q,out=(-.5,1,0),name='HX_ROOF'); h.poly(roof,[(2*x-p[0],p[1],p[2]) for p in q],out=(.5,1,0),name='HX_ROOF'); h.poly(wall,[(x-.8,yr+1.2,z),(x+.8,yr+1.2,z),(x,yr+1.75,z)],out=(0,0,1),name='HX_BODY')
def solar(h,a,b,eave,ridge,sg=1,t0=.18,t1=.85):
    x0,x1,z0,z1=h.dim; zm=(z0+z1)/2; ze=z1 if sg>0 else z0; P=lambda x,t:(x,eave+(ridge-eave)*t+.27,ze+(zm-ze)*t); n=max(1,int((b-a)/1.05)); w=(b-a)/n
    for i in range(n):
        for k in range(2): u=t0+(t1-t0)*k/2; v=t0+(t1-t0)*(k+1)/2-.015; h.poly('XB_SOLAR',[P(a+i*w+.03,u),P(a+(i+1)*w-.03,u),P(a+(i+1)*w-.03,v),P(a+i*w+.03,v)],1.,out=(0,1,sg*.5),name='HX_ROOF')
def ivy(h,sd,a,b,y0,y1):
    P=lambda x,y,d:wp(h,sd,x,y,d); h.poly('XB_IVY',[P(a,y0,.06),P(b,y0,.06),P(b,y1,.06),P(a,y1,.06)],1.,out=ON(sd),name='HX_TRIM',lod=(0,500)); [h.cards(P(a,y,.12),P(b,y,.12),.8,0) for y in np.arange(y0,y1-.3,.55)]
def dwell(h,L,Wd,low,S):
    g=S.get; x0,x1,z0,z1=-L/2,L/2,-Wd/2,Wd/2-g('inset',0); st=g('st',2); wall,rf=S['w'],S['rf']; ev=g('ev',2.95*st+.35); rs=g('rs',.72); ax='z' if g('gz') else 'x'; hw=(L if ax=='z' else Wd)/2; rg=g('rg',ev+min(hw*rs,5.2)); over=g('over',.8); h.eave=ev; h.dim=(x0,x1,z0,z1)
    if g('hip'):
        walls4(h,wall,x0,x1,z0,z1,-low,ev); o=over; hp=min(g('hip'),L/2-.3); A=(x0-o,x1+o,z0-o,z1+o)
        if g('mans'): i=1.5; y1=ev+3.; B_=(x0+i,x1-i,z0+i,z1-i); frust(h,ev-.1,A,y1,B_,rf); frust(h,y1,B_,rg,(x0+hp,x1-hp,-.01,.01),rf)
        else: k=(rg-ev)/hw; frust(h,ev-k*o*.5,A,rg,(x0+hp,x1-hp,-.01,.01),rf)
    else: h.body(wall,x0,x1,z0,z1,ev,rg,rf,axis=ax,over=over,gable=g('g'),y0=-low)
    if g('pl'): h.box(g('pl')[0],(x0-.03,-low,z0-.03),(x1+.03,g('pl')[1],z1+.03),2.,name='HX_BODY',lod=LOD,skip='td')
    for y,hh,m in g('bands',()): h.box(m,(x0-.035,y,z0-.035),(x1+.035,y+hh,z1+.035),2.,name='HX_BODY',lod=LOD,skip='td')
    for sd in'flrb':
        t=g(sd); w=span(h,sd); w=w[1]-w[0]
        if t is None: t='/'.join(['.'.join('w'*max(1,int(w/5)))]*st) if w>4.5 and not g('barn') else ''
        t and front(h,sd,t,g('sh'),g('fr','HX_RAIL'),g('fl',0),g('fh',2.95))
        if sd in'lr' and not g('hip') and ax=='x' and Wd>7 and not g('barn') and g('attic',1): h.op(1,0,ev+.5,1.05,1.05,sd,frame=g('fr','HX_RAIL'),sill=False)
        if sd=='f' and ax=='z' and L>7 and not g('barn'): h.op(1,0,ev+.5,1.05,1.05,sd,frame=g('fr','HX_RAIL'),sill=False)
    for a,b,y,*m in g('bal',()): h.balcony(x0+a*L,x0+b*L,y,mat_=m[0] if m else 'HX_RAIL',dep=m[1] if len(m)>1 else 1.3)
    for sd,a,b,dep,yl,yh,m,*z in g('lean',()): w=span(h,sd); lean(h,sd,w[0]+a*(w[1]-w[0]),w[0]+b*(w[1]-w[0]),dep,yl,yh,m,*z)
    for sd,a,b,y0,y1,d,m in g('pan',()): w=span(h,sd); pan(h,sd,w[0]+a*(w[1]-w[0]),w[0]+b*(w[1]-w[0]),y0,y1,0,d,m,2.,lod=(0,700))
    for sd,t,y,w,hh,ce in g('sign',()): q=span(h,sd); n_=np.array(ON(sd),float); Pl(h.w(np.array(wp(h,sd,q[0]+t*(q[1]-q[0]),y,.03))),h.r*n_[0]+h.f*n_[2],w,hh,ce)
    if g('dorm'): dorm(h,g('dorm'),ev,rg,rf,wall)
    if g('solar') and not g('hip'): a,b,sg=g('solar'); solar(h,x0+a*L,x0+b*L,ev,rg,sg)
    for sd,a,b,y0,y1 in g('ivy',()): w=span(h,sd); ivy(h,sd,w[0]+a*(w[1]-w[0]),w[0]+b*(w[1]-w[0]),y0,y1)
    if not g('barn') and g('chim',1): cx=g('cx',.2)*L; h.chimney(cx,-Wd*.1 if ax=='x' else 0,rg-1.4,rg+.95,.6,g('cm','HX_BRICK')); SMK.append(h.w(np.array([cx,rg+1.1,-Wd*.1 if ax=='x' else 0])))
def toplar(h,L,Wd,low,brick=True):       # double hayrack
    x0,x1,z0,z1=-L/2,L/2,-Wd/2,Wd/2; h.dim=(x0,x1,z0,z1); ev=4.6; n=max(3,int(L/3.2)+1); X=np.linspace(x0+.2,x1-.2,n); h.body('XB_DKW',x0,x1,z0,z1,ev,ev+Wd*.42,'XB_SLATE',over=1.1,y0=ev-1.)
    for z in(z0+.2,z1-.2):
        for x in X: h.box('XB_OLDW',(x-.2,-low,z-.2),(x+.2,ev-.9,z+.2),2.,'1WALL_HX_YARD',LOD)
        for a,b in zip(X[:-1],X[1:]): [h.box('HX_RAIL',(a+.2,y,z-.04),(b-.2,y+.09,z+.04),1.) for y in np.arange(.7,ev-1.1,.42)]
    if brick: [h.box('HX_BRICK',(x-.12,-low,z0+.4),(x+.12,ev-1.9,z1-.4),2.,'HX_BODY',LOD) for x in(x0+.2,)]
    h.box('HX_RAIL',(x0+.3,ev-1.05,z0+.3),(x1-.3,ev-.95,z1-.3),2.,'HX_BODY',LOD); h.box('XB_LOG',(x0+1.,-low,z0+1),(x0+L*.45,1.6,z1-1.),2.,'HX_BODY',LOD)
def onion(h,x0,z0,z1,L,Wd):
    tx=x0-2.2; prof=[(3.0,19.),(3.35,19.7),(3.4,20.6),(2.9,21.7),(1.8,22.8),(1.05,23.5),(1.0,24.2),(1.35,24.7),(1.25,25.4),(.6,26.1),(.2,27.),(.06,29.)]; th=np.arange(9)*math.pi/4+math.pi/8
    for (a,y),(b,z) in zip(prof[:-1],prof[1:]):
        for i in range(8): c0,s0,c1,s1=math.cos(th[i]),math.sin(th[i]),math.cos(th[i+1]),math.sin(th[i+1]); h.poly('XB_SLATE',[(tx+a*c0,y,a*s0),(tx+a*c1,y,a*s1),(tx+b*c1,z,b*s1),(tx+b*c0,z,b*s0)],out=(c0+c1,.5 if b<a else -.3,s0+s1),name='HX_ROOF',lod=(0,1800))
    h.box('XB_YEL',(tx-.04,29,-.04),(tx+.04,30.4,.04),1.,'HX_ROOF',(0,1200)); h.box('XB_YEL',(tx-.04,29.7,-.4),(tx+.04,29.8,.4),1.,'HX_ROOF',(0,1200))
_br,_ti,_to,_gr,_sl='HX_ROOFBR','HX_TILE','HX_TILEOLD','HX_ROOFGR','XB_SLATE'; _w,_c,_y='HX_WHITE','XB_CREAM','HX_YELLOW'; _r='HX_RAIL'
def S(w,rf,st=2,**k): return dict(w=w,rf=rf,st=st,**k)
HS={21:S(_c,_br,3,f='wwdDww/wwbbww/wwwwww',sh=_r,bal=[(.33,.67,3.05)],pl=('XB_RUB',.7),lean=[('f',.3,.7,1.8,2.55,2.95,_br,'XB_STONE')],fl=1),
38:S('XB_PYEL',_br,2,l='w.w/www',f='wwdww/wwwww',fr='HX_TRIMW',pl=('HX_GREY',.5)),
30:S(_y,_br,3,f='tWDtWWDWt/wwwwwwwww/wwwwwwwww',bands=[(0,3.05,'HX_GREY')],fr='XB_RED',pan=[('f',.08,.92,2.95,3.2,1.9,'HX_GREY')],rs=.5,hip=5.),
39:S(_y,_gr,1,f='Wd',fr='XB_RED',chim=0),
36:S('XB_PYEL',_br,2,f='wwwwDDwww/wwwwwwwww',fr='HX_TRIMW',pan=[('f',.44,.68,2.6,2.85,1.6,'XB_RED')],pl=('HX_GREY',.5),rs=.55),
47:S(_c,_to,2,sign=[('f',.7,2.65,2.6,.42,'gostilna'),('l',.5,2.6,2.6,.42,'gostilna')],f='wwdwwdww/wwwwwwww',l='wDDw/w.ww',sh='XB_DKW',fr='HX_RAIL',pl=('XB_BASE',.8),fl=1),
54:S(_w,_to,2,f='wwdww/wbbww',bal=[(.2,.6,3.05)]),134:S(_w,_ti,1,ev=4.4,barn=1,f='.h.B.h.',l='h.h',r='h.h',g='XB_DKW'),
29:S(_c,_to,3,f='wbdbw/wbwbw/wbwbw',bal=[(.2,.42,3.05),(.58,.8,3.05),(.2,.42,6.0),(.58,.8,6.0)],fr='HX_TRIMW',hip=4.),26:S(_c,_to,2,f='wwDDww/wwwwww',l='wwdww/wbbww',fr='HX_TRIMW',hip=6.),69:S(_w,_ti,1),
24:S('XB_BLOCK',_sl,1,ev=3.1,f='oGG',g='XB_BLOCK',chim=0,rs=.6),48:S('XB_OLDW',_br,2,f='oodoo/ooooo',fr=None,pl=('XB_BASE',.8),rs=.95),
77:S(_w,_br,1,g='XB_DKW'),129:S(_w,_br,2,g='XB_DKW',f='wwdw/wbbw',bal=[(.25,.75,3.05)]),130:S(_w,_br,2,g='XB_DKW'),112:S('XB_OLDW',_br,1,ev=4.2,barn=1,g='XB_DKW',f='h.B.B.h',l='.B.',r='h.h',rs=.85),
58:S('XB_OLDW','HX_TILEOLD',1,ev=4.6,barn=1,f='h.B.oo.B.h',g='XB_DKW',l='h.h',r='h.h'),27:S('XB_DKW',_gr,1,ev=3.6,barn=1,f='.B.B.',lean=[('f',.05,.95,2.6,2.7,3.5,'HX_CORR')],rs=.5),
63:S(_c,_br,3,f='gwdww/wbbww/wbbww',bal=[(.2,.6,3.05),(.2,.6,6.0)],rs=.6),55:S(_c,_br,2,f='wdw/www',l='gw/bw',fr=_r),
11:S(_w,_br,2,f='wwdw/wbbw',bands=[(2.9,.10,'XB_RED'),(3.15,.06,'XB_RED'),(5.95,.10,'XB_RED')],bal=[(.15,.9,3.05)],fl=1,g='XB_DKW'),50:S(_w,_ti,2),
116:S(_w,_ti,2,g='HX_WOOD'),86:S(_w,_ti,2,f='wwdwg/wbbww',bal=[(.2,.6,3.05)]),80:S(_w,_ti,2),155:S(_w,_ti,2),
1:S('XB_BLOCK',_gr,1,ev=4.2,barn=1,f='..B..',l='.h.',r='.h.',rs=.42,pan=[('f',q-.012,q+.012,0,4.1,.12,_w) for q in(.02,.26,.74,.98)]),
42:S(_c,_br,2,f='wwDwwDwww/wbbbbwwww',bal=[(.1,.55,3.05,'HX_METAL')],pl=('HX_GREY',.6),rs=.6),
16:S('XB_PYEL',_br,2,inset=3.6,sign=[('f',.5,5.75,3.2,.5,'gostilna')],f='wwwDDwww/wwwwwwww',lean=[('f',.02,.98,2.4,2.55,3.1,_br,_r,'XB_BASE')],ivy=[('f',.03,.2,.9,2.4),('f',.8,.97,.9,2.4)],pl=('XB_BASE',.9),dorm=2,sh=_r,fl=2,hip=5.),
18:S('XB_OLDW',_br,2,ev=5.,fh=2.5,f='oodoo.oo.B/ooooooo.h.',pl=('XB_BASE',.6),fl=2,rs=.78,g='XB_DKW',bands=[(.6,.5,'HX_OLD')]),
23:S('XB_OLDW',_br,2,f='oGoodooo/oooooooo',fr='HX_TRIMW',bands=[(0,1.1,'HX_OLD')],rs=.7),49:S('XB_OCHRE',_gr,1,ev=3.2,barn=1,f='.B.B',g='XB_TIMB',l='.B.',r='.h.'),
37:S('HX_PALE',_sl,2,hip=5.,mans=1,rg=11.2,ev=6.2,f='wwwww/wwwww',fr='HX_TRIMW',pan=[('f',.38,.62,-1,10.,2.2,'HX_PALE')],dorm=0),
9:S('XB_MINT',_br,2,f='wwdww/wwwww',bands=[(0,2.85,'XB_MINTD'),(2.85,.28,_w)],fr=_r,hip=3.2,rs=.75,fl=0),
40:S('XB_OCHRE',_sl,2,l='w.w/w.w',f='wdw/www',bands=[(.0,.8,'XB_TERRA')],rs=1.05,fr='HX_TRIMW'),67:S('XB_OCHRE',_sl,1,chim=0),
87:S('XB_OCHRE',_br,2,fr=_r,sh=_r,r='wdw/wbw',bands=[(2.85,.15,_r)]),99:S('XB_DKW',_br,1,barn=1,ev=2.6,f='.B.'),
14:S(_w,_br,1,ev=2.7,g='XB_DKW',l='d',chim=0),97:S(_w,_br,2,g='XB_DKW'),46:S('XB_DKW',_br,1,barn=1,ev=2.6,l='.g.'),
3:S(_w,_br,2,g=_w,ev=4.8,fh=2.4,l='w/w',f='dw/ww',chim=0),43:S('XB_TIMB',_br,1,ev=4.6,barn=1,f='.B.',l='h',r='h'),
7:S('XB_OLDW',_br,2,f='oodooo/oooooo',fr=_r,pl=('XB_BASE',.7),rs=.75,over=.6),10:S('XB_PYEL',_br,2,f='wwdw/wwww',fr='HX_TRIMW'),
20:S('XB_PINK',_br,2,f='wwdwDww/wwwwwww',fr='HX_TRIMW',pl=('HX_GREY',.7),fl=1),56:S('XB_RUB',_br,2,ev=5.4,barn=1,r='.B.',f='h.B..B.h',g='XB_TIMB',l='h.h',bands=[(3.3,2.1,'XB_TIMB')],rs=.8),
44:S(_w,_br,1,ev=4.6,barn=1,l='a.a.a',f='.B.a.a.',g='XB_DKW'),100:S(_w,_ti,2),17:S(_c,_to,2,inset=3.3,f='gwdww/wbbbw',lean=[('f',.0,1.,2.6,2.75,3.0,_to,'XB_TIMB')],sh=_r,fl=1,fr=_r),
35:S('XB_RUB',_sl,2,ev=5.,barn=1,l='.a.a./.....',f='h.B.h.h',bands=[(2.8,2.2,'HX_BRICK')],g='HX_BRICK',over=1.4,rs=.7),
34:S('XB_TIMB',_br,1,ev=4.4,barn=1,f='W.W.B.W.W',bands=[(0,1.,'HX_CONC')],fr='HX_TRIMW',rs=.5),60:S(_w,_br,2,g='XB_DKW',f='wwdw/wbbw',bal=[(.2,.8,3.05)]),82:S(_w,_ti,2),
64:S(_w,_ti,2,f='wdw/wbw',bal=[(.3,.7,3.05)]),105:S(_w,_br,2),12:S('HX_PALE',_gr,2,sign=[('f',.18,4.6,3.6,.9,'gasilci')],ev=5.8,f='...../....w',rs=.45,pan=[('f',.36,.64,-1,6.9,.35,'HX_BRICK'),('f',.43,.57,3.6,5.6,.40,'XB_YEL'),('f',.45,.55,.05,2.4,.40,'XB_ENG'),('f',.06,.30,.05,3.3,.06,'XB_ENG'),('f',.70,.94,.05,3.3,.06,'XB_ENG')]+[('f',q-.10,q+.10,2.3,2.8,.08,'XB_SOLAR') for q in(.18,.82)]),
31:S(_c,_br,2,sh='XB_DKW',fr='HX_TRIMW',r='wdw/wbw'),25:S(_w,_br,2,sh='XB_DKW',f='wwdww/wbbww',bal=[(.2,.6,3.05)],fl=1),71:S('XB_PYEL',_to,2,f='wwdww/wbbww',bal=[(.2,.6,3.05)]),104:S(_w,_to,2),110:S(_c,_br,2),
52:S(_w,'XB_TERRA',2,r='wdw/wbw',f='gwdw/wwww',fr=_r),90:S(_w,_ti,1,chim=0),101:S(_c,_to,2),19:S('HX_OLD',_sl,2,f='oodoo/ooooo',fr=None,hip=4.5,rs=.85,pl=('XB_BASE',.8)),
22:S(_w,_br,2,f='wwdww/wbbww',bal=[(.2,.6,3.05)],fl=1),28:S('XB_TIMB',_br,1,ev=2.4,f='wdw',barn=1,over=1.),6:S('XB_DKW',_gr,1,barn=1,ev=2.3,l='.d.'),
15:S('XB_PYEL',_br,2,f='wwdww/wbbww',bands=[(0,2.9,_w)],bal=[(.2,.6,3.05)],hip=5.,fl=1),73:S(_w,_ti,2),
33:S('XB_PINK',_gr,2,f='gwDww/wbbbw',bal=[(.2,.8,3.05,'HX_TRIMW')],fr='HX_TRIMW',lean=[('r',.1,.6,3.2,2.5,2.9,'HX_CORR','HX_TRIMW')],rs=.6),
51:S(_y,_gr,1,ev=3.2,f='gwwdwww',hip=7.,rs=.62,over=1.,fr='HX_TRIMW'),62:S(_w,_sl,2,f='mmDm/mmbm',fr='XB_DKW',bal=[(.5,.75,3.05,'HX_METAL')],rs=.45,over=.5),
57:S(_w,'XB_TERRA',2,l='wdw/wbw',f='wwdw/wbbw',solar=(.1,.9,1),bal=[(.2,.6,3.05)]),70:S(_w,_br,2),53:S('XB_DKW',_br,1,barn=1,ev=2.5,r='.B.'),
41:S(_w,_br,2,f='gwdww/wbbww',solar=(.15,.8,1),bal=[(.2,.6,3.05)],fr=_r),91:S('XB_LILAC',_sl,2,f='wwwDwww/wwwwwww',hip=6.,rs=.85,dorm=3,fr='HX_TRIMW',pl=('XB_RUB',.8)),
74:S(_w,_gr,2,f='mm.D.mm/mmmmmmm'),95:S(_w,_ti,2),61:S(_c,_ti,2),59:S(_c,_br,2),117:S(_w,_ti,2),133:S(_w,_br,2,g='XB_DKW'),78:S(_w,_br,2,g='XB_DKW',f='wdw/wbw',bal=[(.3,.7,3.05)])}
# ---------- things in the yards, by (u, l)
def gP(u,l): q=at([u],np.array([float(l)]))[0]; return np.array([q[0],gnd(q[None])[0],q[1]])
def clear(q,m=.45,b=.25): q=np.atleast_2d(q); return (road(q)>m)&(exist2.query(q)[0]>b)&(_sl.query(q)[0]>2.9)
def run(u0,u1,side,b,fn,st=2.,lod=LOD,m=.3):      # calls fn(house frame, length) for every piece of a line that follows the road
    k=max(1,int(round((u1-u0)/st))); U=np.linspace(u0,u1,k+1); Lx=[D.off(float(x),side,b) for x in U]; P=np.array([gP(a,b) for a,b in zip(U,Lx)]); c_=0
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])):
        mm=(a+b)/2
        if not clear(np.array([a,mm,b])[:,[0,2]],m).all() or abs(a[1]-b[1])>1.1: continue
        d=b-a; n_=np.array([-d[2],d[0]]); s,l,_=proj(mm[None,[0,2]]); n_=n_ if n_@(XP[int(s[0])]-mm[[0,2]])>0 else -n_; h=House('Y',mm[0],mm[2],min(a[1],b[1]),n_); h.dy=abs(a[1]-b[1]); fn(h,np.hypot(d[0],d[2]),c_); c_+=1
    YC[fn.__name__]+=c_
YC=Counter()
def stone(H,m='XB_RUB',th=.45,cap=None):
    def wall_(h,L,i): hh=H+h.dy/2+(r.uniform(-.06,.06) if not cap else 0); h.box(m,(-L/2-.02,-.6,-th/2),(L/2+.02,hh,th/2),2.,'1WALL_HX_YARD',LOD); cap and h.box(cap,(-L/2-.02,hh,-th/2-.06),(L/2+.02,hh+.09,th/2+.06),2.,'HX_BODY',(0,500))
    return wall_
def plank(H,m='XB_DKW',post='HX_CONC',gap=0):
    def plank_(h,L,i): h.box(m,(-L/2,.08,-.03),(L/2,H+h.dy,.0),1.6,'1WALL_HX_YARD',LOD); h.box(post,(-L/2-.07,-.4,-.10),(-L/2+.07,H+h.dy+.06,.05),1.,'HX_BODY',(0,500))
    return plank_
def wire(H,base=0):
    def wire_(h,L,i):
        base and h.box('HX_CONC',(-L/2-.02,-.5,-.1),(L/2+.02,base+h.dy/2,.1),2.,'1WALL_HX_YARD',LOD); h.box('HX_METAL',(-L/2-.025,-.3,-.025),(-L/2+.025,H+h.dy,.025),1.,'HX_TRIM',(0,300)); [h.box('HX_METAL',(-L/2,y,-.006),(L/2,y+.014,.006),1.,'HX_TRIM',(0,160)) for y in np.arange(base+.15,H+.01,.22)]
    return wire_
class GY:
    def y(s,x,z): return gnd([[x,z]])[0]
def thuja(H,wd=.9):
    def hedge_(h,L,i): h.hedge((-L/2,0),(L/2,0),H,wd,GY())
    return hedge_
CI=[0]
def Cb(p,X,hs,m,lod=700,up=UP):      # box: centre, forward dir, half sizes (along, up, across), house material
    X=np.array([X[0],0,X[2]]); X/=np.linalg.norm(X); h=House('Y',p[0],p[2],p[1],np.array([-X[2],X[0]])); s=1 if h.r@X>0 else -1; h.box(m,(-hs[0],-hs[1],-hs[2]),(hs[0],hs[1],hs[2]),2.,'HX_BODY',(0,lod))
def fdir(u,ang=0.): f,q=D.fr(u); a=math.radians(ang); return f*math.cos(a)+q*math.sin(a),q*math.cos(a)-f*math.sin(a)
def ok(p,m=.8): return bool(clear(p[None,[0,2]],m,.4)[0])
def yard(f):
    def g(u,l,*a,**k):
        p=gP(u,l)
        if ok(p): f(u,p,*a,**k); YC[f.__name__]+=1
        else: print('no room',f.__name__,u,l)
    return g
@yard
def logs(u,p,n=5,L=4.,rad=.19,ang=0.):
    f,q=fdir(u,ang)
    for k in range(n):
        for j in range(n-k):
            c=p+q*((j-(n-k-1)/2)*rad*2.02)+UP*(rad+k*rad*1.75)+f*r.normal(0,.12); a,b=c-f*L/2,c+f*L/2; Cy('HX_BODY',a,b,rad,rad*.93,'wood',7,500,cap=False); [Cy('HX_BODY',e-g_*.01,e,rad*.98,rad*.98,'tan',7,500) for e,g_ in((b,f),(a,-f))]
@yard
def sawn(u,p,L=3.6,n=4,ang=0.): f,q=fdir(u,ang); [Cb(p+UP*(.18+k*.3)+f*r.normal(0,.05),f,(L/2,.12,.55),'XB_LOG') for k in range(n)]; [Cb(p+UP*(.03+k*.3)+f*e,q,(.55,.03,.05),_r) for k in range(n) for e in(-1.2,1.2)]
@yard
def pallets(u,p,n=7,ang=0.): f,q=fdir(u,ang); [(Cb(p+UP*(.14+k*.145),f,(.6,.012,.4),'HX_WOOD',300),Cb(p+UP*(.07+k*.145),f,(.58,.045,.05),'HX_WOOD',300)) for k in range(n)]
@yard
def firewood(u,p,L=4.,H=1.5,ang=0.,roof=True):
    f,q=fdir(u,ang); Cb(p+UP*H/2,f,(L/2,H/2,.35),'XB_LOG')
    for k in range(int(L*H*9)): a=p+f*r.uniform(-L/2+.1,L/2-.1)+UP*r.uniform(.08,H-.08); [Cy('HX_TRIM',a+q*s*.34,a+q*s*.38,.085,.085,'tan' if r.random()<.7 else 'cream',6,130) for s in(-1,1)]
    roof and Cb(p+UP*(H+.12),f,(L/2+.2,.03,.55),'HX_CORR')
@yard
def green(u,p,L=8.,W_=3.):
    f,q=fdir(u); th=np.linspace(0,math.pi,8); h=House('Y',p[0],p[2],p[1],q[[0,2]])
    A=[(W_/2*math.cos(t),2.1*math.sin(t)) for t in th]
    for (a,b),(c,d) in zip(A[:-1],A[1:]): h.poly('XB_FOIL',[(-L/2,b,a),(L/2,b,a),(L/2,d,c),(-L/2,d,c)],out=(0,b+d,a+c),name='HX_BODY')
    for e in(-1,1): h.poly('XB_FOIL',[(e*L/2,b,a) for a,b in A],out=(e,0,0),name='HX_BODY')
    for x in np.linspace(-L/2,L/2,6): [Cy('HX_TRIM',h.w(np.array([x,b*1.01,a*1.01])),h.w(np.array([x,d*1.01,c*1.01])),.025,.025,'metal',4,200,cap=False) for (a,b),(c,d) in zip(A[:-1],A[1:])]
@yard
def board(u,p,w=1.4,hh=1.,nm='notice',ang=90.,low=.9,roof=True):
    f,q=fdir(u,ang); s=np.cross(UP,f); [Cy('HX_TRIM',p+s*e-UP*.3,p+s*e+UP*(low+hh+.1),.05,.05,'wood',6,400) for e in(-w/2,w/2)]; Pl(p+UP*(low+hh/2)+f*.02,f,w,hh,nm); Pl(p+UP*(low+hh/2)-f*.02,-f,w,hh,'wood'); roof and Cb(p+UP*(low+hh+.15),s,(w/2+.15,.03,.25),_r)
@yard
def bin_(u,p,c='green',n=1):
    c={'blue':'dark','yellow':'binyel'}.get(c,c)
    f,q=fdir(u); [(D.box('HX_TRIM',p+f*.7*i+UP*.52,(f,UP,q),(.28,.45,.34),c,300),D.box('HX_TRIM',p+f*.7*i+UP*1.0,(f,UP,q),(.3,.035,.38),'binyel' if c=='dark' else 'dark',300)) for i in range(n)]
@yard
def barrel(u,p,m='XB_BLUE'): Cb(p+UP*.45,fdir(u)[0],(.28,.45,.28),m,300)
@yard
def tractor(u,p,ang=0.,m='XB_RED'):
    f,q=fdir(u,ang); B_=lambda x,y,z,hs,mt:Cb(p+f*x+UP*y+q*z,f,hs,mt); B_(.95,1.15,0,(.85,.33,.33),m); B_(1.82,1.1,0,(.03,.28,.28),'HX_GREY'); B_(-.55,1.25,0,(.6,.25,.42),m); B_(-.5,2.55,0,(.72,.04,.62),m); [B_(x,2.0,z,(.04,.55,.04),'HX_GREY') for x in(-1.1,.1) for z in(-.52,.52)]; B_(-.5,2.05,0,(.55,.42,.5),'XB_SOLAR'); B_(1.2,1.75,.25,(.04,.35,.04),'HX_GREY')
    for x,rad,w in((-.65,.78,.4),(1.35,.45,.26)): [(Cy('HX_BODY',p+f*x+q*(s*.55)+UP*rad,p+f*x+q*(s*(.55+w))+UP*rad,rad,rad,'dark',14,600),Cy('HX_BODY',p+f*x+q*(s*(.55+w))+UP*rad,p+f*x+q*(s*(.57+w))+UP*rad,rad*.5,rad*.45,'red' if rad>.5 else 'cream',10,300)) for s in(-1,1)]
@yard
def trailer(u,p,ang=0.,m='XB_RED',L=4.2,H=.6):
    f,q=fdir(u,ang); Cb(p+UP*.85,f,(L/2,.08,1.),'HX_GREY'); [Cb(p+UP*(.93+H/2)+q*s,f,(L/2,H/2,.03),m) for s in(-1,1)]; [Cb(p+UP*(.93+H/2)+f*s*L/2,q,(1.,H/2,.03),m) for s in(-1,1)]; Cb(p+UP*.75+f*(L/2+.8),f,(.8,.05,.05),'HX_GREY')
    for x in((-.5,.4) if L>5 else (0,)): [Cy('HX_BODY',p+f*x+q*s*.8+UP*.4,p+f*x+q*s*1.04+UP*.4,.4,.4,'dark',12,500) for s in(-1,1)]
@yard
def parasol(u,p,c='cream'): Cy('HX_TRIM',p,p+UP*2.5,.03,.03,'metal',5,300); Cy('HX_BODY',p+UP*2.1,p+UP*2.6,1.5,.03,c,8,500,cap=False); Cy('HX_BODY',p+UP*2.58,p+UP*2.08,.03,1.48,c,8,500,cap=False); f,q=fdir(u); Cb(p+UP*.74,f,(.7,.03,.7),'HX_WOOD',300); [Cb(p+UP*.45+q*s*1.05,f,(.7,.03,.18),'HX_WOOD',300) for s in(-1,1)]; [Cb(p+UP*.22+q*s*1.05+f*e,f,(.04,.22,.15),_r,200) for s in(-1,1) for e in(-.5,.5)]
@yard
def play(u,p):
    f,q=fdir(u); cy=lambda a,b,rr,c:Cy('HX_BODY',p+f*a[0]+UP*a[1]+q*a[2],p+f*b[0]+UP*b[1]+q*b[2],rr,rr,c,6,500)
    for x in(-2,2): [cy((x,0,s),(x,2.3,0),.05,'wood') for s in(-.8,.8)]
    cy((-2.1,2.3,0),(2.1,2.3,0),.06,'wood')
    for x in(-.9,.9): [cy((x+e,2.3,0),(x+e,.5,0),.012,'metal') for e in(-.2,.2)]; Cb(p+f*x+UP*.48,f,(.24,.02,.1),'XB_RED',300)
    [cy((5+a,0,b),(5+a,2.6,b),.06,'wood') for a in(-.6,.6) for b in(-.6,.6)]; Cb(p+f*5+UP*1.3,f,(.65,.04,.65),'HX_WOOD'); Cb(p+f*5+UP*2.7,f,(.8,.05,.8),'XB_RED'); h=House('Y',*(p+f*5.7)[[0,2]],p[1],q[[0,2]]); s=1 if h.r@f>0 else -1; [h.poly('XB_YEL',[(0,1.3,-.25),(0,1.3,.25),(s*2.3,.15,.25),(s*2.3,.15,-.25)],1.,out=(0,o,0),name='HX_BODY') for o in(1,-1)]
@yard
def flowers_(u,p,L=1.2): f,q=fdir(u); h=House('Y',p[0],p[2],p[1],q[[0,2]]); h.box('HX_CONC',(-L/2,-.1,-.2),(L/2,.38,.2),2.); h.cards((-L/2,.35,0),(L/2,.35,0),.45,1)
@yard
def rocks(u,p,n=7,R=2.5):
    for i in range(n): a=r.uniform(0,6.28); z=p+np.array([math.cos(a),0,math.sin(a)])*r.uniform(.2,R); z[1]=gnd(z[None,[0,2]])[0]; s=r.uniform(.18,.42); Cy('HX_BODY',z-UP*.1,z+UP*s*.75,s,s*r.uniform(.45,.7),'conc',int(r.integers(5,8)),350)
@yard
def tank(u,p,L=2.,m=_w): f,q=fdir(u); Cy('HX_BODY',p-f*L/2+UP*1.,p+f*L/2+UP*1.,.7,.7,'white',12,700); Cy('HX_BODY',p+f*L/2+UP*1.,p-f*L/2+UP*1.,.7,.7,'white',12,700); [Cb(p+f*x+UP*.2,q,(.6,.25,.08),'HX_GREY') for x in(-.6,.6)]
# van: the car of the first half with another outline
_vs=V_[V_.index('def car('):V_.index('def wbox')].replace('def car(','def van('); _a=_vs.index('pr=['); _b=_vs.index(']',_a)+1; _vs=_vs[:_a]+'pr=[(-2.45,.34,.90),(-2.48,.62,.94),(-2.46,1.1,.94),(-2.44,1.2,.93),(-2.36,2.0,.84),(1.05,2.05,.84),(1.85,1.22,.90),(2.35,1.0,.88),(2.46,.6,.90),(2.42,.32,.88)]'+_vs[_b:]
_vs=_vs.replace('.815','.935').replace('.825','.945').replace('2.075','2.47').replace('1.95','2.40').replace('-2.09','-2.49').replace('-2.03','-2.47').replace("(-.12,.99,sg*.79),(-.02,.99,sg*.79),(-.02,1.41,sg*.655),(-.12,1.41,sg*.655)","(-1.9,1.24,sg*.935),(.35,1.24,sg*.935),(.35,1.95,sg*.86),(-1.9,1.95,sg*.86)").replace('1.2,sg*.69','1.6,sg*.89'); exec(_vs,globals())
@yard
def cow(u,p,lie=False,c='brown'):
    a=r.uniform(0,360); f,q=fdir(u,a); g=.0 if not lie else -.62; W=lambda x,y,z:p+f*x+UP*(y+g)+q*z; cy=lambda a,b,ra,rb,c:Cy('X_COWS',W(*a),W(*b),ra,rb,c,8,450)
    cy((-.75,1.05,0),(-.95,1.02,0),.36,.12,c); cy((-.75,1.05,0),(.1,1.0,0),.36,.42,c); cy((.1,1.0,0),(.75,1.08,0),.42,.33,c); cy((.75,1.08,0),(.95,1.12,0),.33,.12,c); gr=not lie and r.random()<.7; hd=(1.35,.42,0) if gr else (1.35,1.5,0); cy((.8,1.12,0),hd,.2,.13,c); e=(1.62,.14,0) if gr else (1.72,1.38,0); cy(hd,e,.14,.08,'cream'); [cy((hd[0],hd[1]+.08,s*.1),(hd[0]-.05,hd[1]+.12,s*.28),.05,.01,c) for s in(-1,1)]
    cy((-1.,1.15,0),(-1.05,.5,0),.025,.03,'cream')
    if not lie: [cy((x,.75,z),(x,0,z),.09,.055,c if x<0 else 'cream') for x in(-.65,.65) for z in(-.2,.2)]
@yard
def bale(u,p,white=True): f,q=fdir(u,r.uniform(-20,20)); a,b=p+UP*.6-f*.62,p+UP*.6+f*.62; c='white' if white else 'tan'; Cy('X_COWS',a,b,.62,.62,c,14,900); Cy('X_COWS',b,a,.62,.62,c,14,900)
def do_yards():
    run(114,133,1,3.,thuja(1.)); run(140,188,1,1.8,stone(1.9)); run(290,330,1,1.95,stone(.6)); run(290,330,1,2.3,wire(1.5)); run(342,398,-1,10.,stone(.9,cap='HX_CONC'))
    [parasol(u,l,c) for u,l,c in((228.5,9.2,'cream'),(232.5,9.6,'cream'),(236.5,9.9,'green'))]; [flowers_(u,8.2) for u in(226,231)]; board(372,-8.,2.,1.1,ang=90.); board(440,7.4,2.4,1.4,'yellow',ang=-70.,low=.8,roof=False); bin_(130,-6.5,'green')
    green(4862,-9.5); [logs(u,l,n,4.) for u,l,n in((4960,-10.,6),(4965.5,-10.5,5),(4960,-14.5,6))]; [sawn(u,l,3.6,n) for u,l,n in((4971.5,-9.8,5),(4971.5,-11.6,4),(4976,-10.,3))]; pallets(5001.5,-7.6,9); pallets(5003.4,-7.8,6); logs(4984.5,-10.5,4,3.); bin_(4994,-7.6,'dark',2); firewood(4989,-8.4,3.,1.4)
    run(5035,5054,-1,3.2,plank(1.6)); run(5056,5076,-1,1.75,plank(1.15,post='XB_DKW')); run(5117,5121,1,1.3,thuja(1.)); run(5121,5135,1,1.15,thuja(1.,.6)); firewood(5147.5,5.35,3.4,1.5,roof=False); [flowers_(u,5.3) for u in(5140,5143)]
    board(5151.5,-6.6,1.5,1.1); board(5154,-6.6,1.1,1.1); [rocks(u,l) for u,l in((5249,8.),(5253,8.6),(5257,7.5))]; run(5250,5265,-1,3.4,wire(1.1)); barrel(5303,-8.); bin_(5233.5,-8.2,'green',2)
    van(gP(5291.5,8.6)[[0,2]],0.3,1); van(gP(5297,9.5)[[0,2]],1.2,3);    tank(5387.5,9.4);  pallets(5386,12.,5)
    run(5535,5560,-1,5.6,thuja(2.3,1.1)); play(5570,-12.); board(5666,-7.6,1.8,1.1); board(5671,-7.8,1.,1.2); board(5715,7.2,1.6,1.1,ang=-90); barrel(5718.5,7.); van(gP(5743.,-9.)[[0,2]],1.55,0); run(5915,5930,-1,3.8,stone(.8))
    a=lambda u,l:gP(u,l)[[0,2]]; fence(a(5926,-7.6),a(5946,-7.6),'picket'); run(6116,6137,-1,3.7,wire(1.2,.45)); run(6232,6259,1,5.,thuja(1.1)); [flowers_(u,8.6) for u in(6163,6171)]; bin_(6156.5,8.6,'dark',2); run(6300,6322,-1,7.5,stone(.8,cap='HX_CONC')); run(6386,6440,-1,3.6,thuja(1.9,1.))
    run(11110,11150,-1,3.,thuja(1.5)); run(11180,11212,-1,4.2,stone(.85)); [rocks(u,-10.5,9) for u in(11184,11191,11206)]; firewood(11134,-10.5,3.); run(11160,11176,-1,3.4,plank(1.3,'XB_TIMB','XB_TIMB'))
    # generic yard things beside the other houses near the road
    for i,h,L,Wd in SPEC:
        s,l,_=proj(h.o[None,[0,2]]); sd=np.sign(l[0]); l_=abs(l[0])-min(L,Wd)/2-1.1
        if HS[i].get('barn') or l_>24: continue
        for f_,pr_ in((firewood,.35),(bin_,.5),(flowers_,.35),(barrel,.12)):
            if r.random()<pr_: q=gP(s[0]+r.uniform(-.4,.4)*L,sd*l_); ok(q,2.6) and f_(s[0]+r.uniform(-.4,.4)*L,sd*l_)
    # fields: wrapped bales, a hut, hay, parked trailer, cattle behind a thin fence
    [bale(1436+q*1.5+r.normal(0,.1),-38-(q%3)*1.4) for q in range(12)]; [bale(5404+q*1.5,30+(q%2)*1.4) for q in range(8)]; [bale(u,l,False) for u,l in((9330,48),(9352,60),(9378,45),(9402,62),(9325,74),(4190,-46),(4215,-60),(4170,-70))]
    p=gP(4300,-100); h=House('Y',p[0],p[2],p[1],fdir(4300)[1][[0,2]]); h.dim=(-2,2,-1.5,1.5); h.body('XB_DKW',-2,2,-1.5,1.5,2.2,3.1,'HX_CORR',over=.4); h.op(4,0,.1,.9,1.9,frame=None,sill=False)
    trailer(10851,-7.4,3.,'HX_GREY',6.,1.1)
    for u,l,n_,sd in((4632,-48,8,-1),(6530,38,7,1),(9270,-46,7,-1),(760,46,7,1)):
        run(u-34,u+34,sd,14.,wire(1.),st=4.)
        for k in range(n_): cow(u+r.uniform(-26,26),l+r.uniform(-20,20),r.random()<.3,('brown','brown','tan','redwood')[int(r.integers(4))])
    print('yard',dict(YC))

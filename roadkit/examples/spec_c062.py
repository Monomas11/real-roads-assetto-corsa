# spec_c062.py : what Street View shows on km 62.0-64.0 (forest, hamlet Ceste, forest), in loop metres; notes in survey/c062.md
OPEN_=[(62000,64000,-1,5.50),(62000,64000,1,5.50),(62380,62480,-1,14.),(62475,62610,1,45.),(62480,62600,-1,45.),(62600,62760,1,45.),(62625,62705,-1,30.),(63340,63440,-1,60.),(63335,63435,1,28.),(63435,63475,-1,30.),(63475,63530,-1,7.),(62345,62380,1,5.),(63250,63280,1,6.),(63912,63948,-1,6.),(63735,63765,-1,5.5),(63735,63765,1,5.5),(63855,63895,-1,5.5),(63855,63895,1,5.5)]
BU=[(62385,62470,1,2.,6,2.4),(62390,62420,-1,5,9,1.6),(62545,62596,-1,1.4,4.5,2.),(62644,62650,-1,3.,6.5,2.2),(62750,62850,1,2.,6,2.2),(62860,63120,-1,2.4,6,1.9),(62860,63180,1,2.4,6,1.9),(63476,63500,-1,2.5,5,1.4),(62000,62070,-1,2.5,6,2.),(62000,62140,1,3.,6,1.8),(63560,63660,1,2.4,6,1.8),(63560,63660,-1,2.4,6,1.8),(63730,63900,1,2.4,6,1.8),(63730,63900,-1,2.4,6,1.8)]
EX=[(62484.5,-6.9,3.4,0),(62597.5,-6.6,4.5,0),(62611.5,-8.6,16,1),(62613,-11.,18,1),(62615,-8.4,17,1),(62617,-11.5,19,1),(62619.5,-9.3,16,1),(62641,-8.6,14,0),(62672,11,4.5,0),(62676,13,5,0),(62714,12,5,0),(62716,17,5.5,0),(62711,24,5,0),(62480,19,7,0),(63344,-10.5,9,0),(63474,-6.6,16,0),(63443,-8.2,7,0),(63452,-8.6,9,0),(63458,-9,5,0),(63437,-22,6,0)]
VIL=[]
SIGNS=[('zapl','dir',['← Zaplana 6']),('km55','white',['408','5.5']),('km45','white',['408','4.5'])]
RAILS=[(-1,62075,62142),(1,62145,62298),(1,62440,62487)]
def houses():
    K_='XB_DKW'; G='HX_GREY'
    return {965988864:S(_w,_br,3,gz=1,f='wdw/wbw/wbw',l='www/wbbw/www',r='www/www/www',g=K_,bal=[(.05,.95,3.05),(.05,.95,6.)],fl=2,rs=.62),965988865:S(_w,_sl,2,gz=1,f='wdw/wbw',l='www/www',g=K_,bal=[(.1,.9,3.05)],rs=.7),965988866:S(K_,_br,1,ev=2.8,barn=1,f='.B.',rs=.6),1093191910:S(K_,_br,1,ev=2.6,barn=1,f='.B.',rs=.6),
    965988867:S(_w,_ti,2,f='wwdwGGww/wwbbwwww',l='www/www',bal=[(.2,.5,3.05)],g=K_,rs=.65),965988863:S(_w,_br,2,f='GGwdw/wbbbw',l='www/wbw',r='www/www',hip=3.,bal=[(.05,.95,3.05)],fl=2,rs=.75),
    965988870:S(_w,'HX_CORR',1,ev=3.5,gz=1,f='wbw',l='wwwwdw',r='wwBwww',g=K_,bal=[(.05,.95,.6,'HX_TRIMW',1.2)],fl=2,rs=.55),965988871:S('XB_TIMB',_ti,1,ev=3.8,barn=1,f='B.B.B',l='.B.',g=K_,rs=.6),
    965988869:S('HX_OLD',_br,2,f='wowdwwow/wwwowwww',l='wow/w.w',r='wdw/www',b='o.o.o/o.o.o',pl=(G,.8),sh=K_,fl=1,rs=.8,over=.9),965988868:S(_w,_br,2,f='wwdww/wbbww',bal=[(.2,.6,3.05)],g=K_),965988873:S(_w,_br,2),965988875:S(_w,_br,1,ev=4.4,barn=1,f='.B.h.B.',g=K_,rs=.7),
    965988876:S('XB_OLDW',_gr,2,f='wwdwww/wwwwww',l='www/www',pl=(G,.7),rs=.75,g=K_),965988877:S('HX_CONC',_gr,2,ev=5.6,barn=1,f='.B..B.',l='..B',r='.B.',bands=[(2.9,2.7,'XB_TIMB')],g='XB_TIMB',rs=.55),
    965988872:S(_w,_br,2,f='wwwwd/wbbbw',l='Gwdw/wbbw',r='www/www',bal=[(.03,.97,3.05,K_,1.4)],fl=2,g=K_,rs=.65),
    1093191998:S(_w,_ti,2,f='wwdww/wbbww',l='www/www',r='www/www',bal=[(.15,.65,3.05)],pl=(_br,.8),fl=2,rs=.75),1093191964:S(_w,_to,1,ev=3.6,barn=1,f='.w.d.B.',l='.h.',r='.w.',pl=(_br,1.),rs=.62,chim=1)}
SKIP=()
def _ang(s,l,t=0.): a,b=gP(s-1.,l),gP(s+1.,l); return float(np.arctan2(b[2]-a[2],b[0]-a[0])+t)
def yards():
    [bale(62724+q*1.45,15.+q*.35) for q in range(11)]; flowers_(62529,-12.); green(63433,-19.)
    firewood(62564,20.,5.,1.6); board(62619,-7.2,1.2,1.); firewood(62590,29.,4.,1.5); run(62551.5,62564,1,3.6,thuja(1.5)); [flowers_(s,l) for s,l in((63447,-9.6),(63450,-9.6))]
def refl(a,b,sides=(-1,1),step=50.,d=.75,skip=()):      # white reflector posts with black band, every step metres
    for sd in sides:
        for s in np.arange(a,b,step):
            if any(x-6<s<y+6 for x,y in skip): continue
            l=float((it(hi,s) if sd>0 else it(lo,s))+sd*d); p,y,u,n=frame('C',s,l); K.box('KT_BOX','KT_FLAT',p,(.045,.06),u,y-.1,y+.95,1,'white',400); K.box('KT_BOX','KT_FLAT',p,(.05,.065),u,y+.66,y+.86,1,'black',400); K.box('KT_BOX','KT_FLAT',p,(.054,.025),u,y+.70,y+.82,1,'red' if sd>0 else 'silver',300)
def pylon(s,l,ht=30.,turn=0.):      # lattice mast with three cross arms; returns wire ends
    p,y,u,n=frame('C',s,l,turn); T=[]; W=lambda z:2.6*(1-z/ht)**1.15+.35; v=lambda a,b,z:np.array([p[0]+u[0]*a+n[0]*b,y+z,p[1]+u[1]*a+n[1]*b]); Z=np.r_[-.3,np.cumsum(np.linspace(3.6,1.5,12))]; Z=np.r_[Z[Z<ht-1],ht]
    for i in range(len(Z)-1):
        a,b=Z[i],Z[i+1]; wa,wb=W(max(a,0)),W(b); C=[(-1,-1),(1,-1),(1,1),(-1,1)]
        for j,(cx,cy) in enumerate(C):
            dx,dy=C[(j+1)%4]; F.beam('KT_STEEL','KT_FLAT',v(cx*wa,cy*wa,a),v(cx*wb,cy*wb,b),.13,uv='grey',lod=1500); F.beam('KT_STEEL','KT_FLAT',v(cx*wa,cy*wa,a),v(dx*wb,dy*wb,b),.07,uv='grey',lod=900); F.beam('KT_STEEL','KT_FLAT',v(dx*wa,dy*wa,a),v(cx*wb,cy*wb,b),.07,uv='grey',lod=900)
    for z,sg in((ht-7,-1),(ht-7,1),(ht-3.5,1)): F.beam('KT_STEEL','KT_FLAT',v(0,0,z),v(0,sg*4.,z),.2,uv='grey',lod=1500); F.beam('KT_STEEL','KT_FLAT',v(0,0,z+1.4),v(0,sg*4.,z),.08,uv='grey',lod=1200); T.append(v(0,sg*4.,z-1.))
    note('pylon','C',s,l); return T
def cable(a,b,sag=4.):      # wire between two points
    t=np.linspace(0,1,13); P=a+(b-a)*t[:,None]; P[:,1]-=sag*4*t*(1-t); [F.tube('KT_WIRE','KT_FLAT',P[i],P[i+1],.03,'black',3,900,cast=0) for i in range(12)]
def pt3(s,l,z): p,y=pt('C',s,l); return np.array([p[0],y+z,p[1]])
def bluebin(s,l,n=2): [(K.box('KT_BOX','KT_FLAT',q[[0,2]],(.28,.32),(1.,0.),q[1]-.05,q[1]+1.,1,'blue',400),K.box('KT_BOX','KT_FLAT',q[[0,2]],(.31,.35),(1.,0.),q[1]+1.,q[1]+1.07,1,'blue',400)) for q in(pt3(s+.75*i,l,0.) for i in range(n))]
def rock(a,b,side,H,off=.95):      # rough rock cut of varying height with fallen stones at its foot
    h='C'; e=edge(a,b,side,off); m=len(e); hs=[(q[0],max(.3,H*(1-abs(2*i/max(m-1,1)-1)**4)*(.82+.18*np.sin(i*1.7+a)))) for i,q in enumerate(e)]
    wall(h,a,b,e,hs,'KT_ROCKG',1.2,batter=.4,weeds=.7,hang=.6,sc=5.); x=float(np.mean([q[1] for q in e])); stones(h,a,b,*sorted((x-side*.3,x-side*.02)),int((b-a)*.7),(.06,.22))
def things():
    borrow('KT_ROCKG',IX['rock']+'.kn5','rock')
    h='C'; R=lambda a,b,d:edge(a,b,1,d); L=lambda a,b,d:edge(a,b,-1,d)
    bluebin(62553,13.5,2)
    refl(62010,62480,skip=[(62075,62142),(62145,62298),(62342,62372)]); refl(62700,63440,skip=[(62706,62707),(63247,63277),(63339,63362)]); refl(63490,63995,skip=[(63926,63955)]); refl(62520,62525,(1,)); [refl(s,s+1,(1,)) for s in(62572,)]
    # forest hairpins 62.0-62.48
    chevron(h,62275,-5.,'r','K'); drain(h,62228,62262,L(62228,62262,.15),.5); drain(h,62385,62470,L(62385,62470,.2),.45); stones(h,62395,62470,-9.,-5.,40,(.15,.5))
    # hamlet 62.48-62.75
    chevron(h,62490,-5.2,'r','K',.8); chevron(h,62498,-5.2,'r','K',.8); wires(h,[(62440,8.5),(62490,7.6),(62530,14.5),(62574,7.2)],8.5); pole(h,62490.7,7.6,8.5); cabinet(h,62492,8.4)
    wall(h,62517,62541,[(62517,-9.6),(62530,-11.2),(62541,-12.6)],1.8,'KT_STONE',.5,cap=.1,weeds=.3,sc=4.); fence(h,62517,62541,[(62517,-10.2),(62530,-11.8),(62541,-13.2)],'rail',1.1,col='KT_WDARK'); polytunnel(h,62527,-21.,9.,4.); sign(h,62533,-5.3,[('km55','rect',.55,.3)],'K',base=1.); lid(h,62547,2.2)
    bushes(h,62546,62596,-9.,-5.2,55,(1.2,2.4))
    sign(h,62572,6.2,[('blank','rect',.9,.7)],'K',posts=2)
    mirror(h,62599,-5.3,'I'); sign(h,62613.5,4.5,[('zapl','rect',1.1,.4)],'K',base=2.2); sign(h,62614,-5.3,[('mirror','rect',.8,.7),('zapl','rect',1.1,.4)],'K',posts=2); mirror(h,62641.5,-5.6,'I'); pole(h,62638,-9.8,8.,'metal'); cabinet(h,62640,-9.8)
    sign(h,62644,-5.3,[('busp','rect',.55,.55)],'I')
    wires(h,[(62640,-12),(62672,-23.5),(62712,-15)],8.); [K.tube('KT_FENCE','KT_FLAT',pt3(s,12.,-.2),pt3(s,12.,2.3),.03,'black',6,500) for s in(62693,62696)]; K.tube('KT_FENCE','KT_FLAT',pt3(62693,12.,2.3),pt3(62696,12.,2.3),.03,'black',6,500)
    # cuts, lay-bys, farm 63
    stones(h,62812,62852,-5.2,-4.2,40,(.08,.3)); stones(h,63183,63218,4.1,5.6,60,(.08,.35))
    stones(h,63298,63332,4.2,5.4,40,(.08,.35))
    fence(h,63429,63440,-7.6,'board',1.); fence(h,63441,63457,-6.4,'rail',.9,col='KT_WDARK'); board_post(63441.,-7.2); stones(h,63463,63478,5.6,7.6,26,(.3,.9)); sign(h,63512,-5.2,[('km45','rect',.55,.3)],'K',base=1.); wires(h,[(63380,-32),(63430,-29),(63485,-24)],8.)
    stones(h,63698,63722,4.2,6.4,80,(.08,.4)); stones(h,63923,63967,4.1,5.3,50,(.08,.35))
    lane_cracks(h,62000,62480,.5,.1); lane_cracks(h,62480,62800,.4,.1); lane_cracks(h,62800,63600,.3,.05); lane_cracks(h,63600,64000,.8,.3)
def board_post(s,l):      # small roofed wooden name board of the farm
    p,y,u,n=frame('C',s,l); K.beam('KT_POST','KT_WDARK',(p[0],y-.3,p[1]),(p[0],y+1.5,p[1]),.12); K.box('KT_BOX','KT_WDARK',p,(.05,.35),u,y+1.,y+1.45,1.); [K.quad('KT_SHED','KT_WGREY',[(p[0]+n[0]*a+u[0]*b,y+1.45+.45*(1-abs(a)/.5),p[1]+n[1]*a+u[1]*b) for a,b in((e*.5,-.2),(e*.5,.2),(0,.2),(0,-.2))],1.,two=True) for e in(-1,1)]
    rock(63300,63322,1,3.4,1.5)      # rock cut seen in Street View

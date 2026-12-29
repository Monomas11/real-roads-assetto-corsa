import sys
# small building blocks for roadside things on the extension (one picture sheet, X_SHEET)
from xgnd import *; from xgnd import _dense; from xm import *; from PIL import Image,ImageDraw,ImageFont; import io,math
up=np.array([0,1.,0]); rng=np.random.default_rng(7); K=Kn(120); S_=256
use('streetview','SV_SHEET'); AT=Image.open(io.BytesIO(TEX[MT['SV_SHEET'][7]])).convert('RGB').copy(); UV={}; _b=Image.new('RGB',(AT.width,AT.height*2)); _b.paste(AT,(0,0)); AT=_b
for i,nm in enumerate('white yellow metal dark conc rust wood redwood green binyel binred cab cream brown tan red t_bend t_deer c50 footcycle crossing bus chL chR km125 km130 4km godovic idrija ahead round mirror gate grate manhole poster'.split()): UV[nm]=(i%8,i//8)
F=lambda z:ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',z); YE,WH,BK,RD=(236,172,18),(236,234,230),(20,20,20),(196,18,26); _q=[36]
def cell(nm,fn,w=1):
    i=_q[0]; 
    if i%8+w>8: i+=8-i%8
    im=Image.new('RGB',(S_*w,S_)); d=ImageDraw.Draw(im); fn(d,S_*w,S_); a=np.asarray(im,float)+rng.normal(0,3,(S_,S_*w,1)); AT.paste(Image.fromarray(np.clip(a,0,255).astype('u1')),(i%8*S_,i//8*S_)); UV[nm]=(i%8,i//8,w); _q[0]=i+w
def town(t,end=False,c=YE):
    def f(d,w,h):
        d.rectangle((0,0,w,h),fill=c); d.rectangle((6,6,w-7,h-7),outline=BK,width=8); z=150
        while d.textlength(t,font=F(z))>w*.86: z-=4
        d.text((w/2,h/2),t,font=F(z),fill=BK,anchor='mm'); 
        if end: d.line([(10,h-10),(w-10,10)],fill=RD,width=16)
    return f
for nm,t in(('hotedrsica','Hotedršica'),('kalce','Kalce'),('godovic2','Godovič')): cell(nm,town(t),2); cell(nm+'_end',town(t,True),2)
def dirs(rows):
    def f(d,w,h):
        H=h/len(rows)
        for i,(t,a) in enumerate(rows):
            y=i*H; d.rectangle((0,y,w,y+H),fill=BK); d.rectangle((5,y+5,w-6,y+H-6),fill=YE); z=int(H*.62)
            while d.textlength(t,font=F(z))>w*.72: z-=2
            m=y+H/2; e=H*.3
            if a=='l': d.polygon([(20,m),(20+e*1.4,m-e),(20+e*1.4,m+e)],fill=BK); d.text((w-26,m),t,font=F(z),fill=BK,anchor='rm')
            elif a=='r': d.polygon([(w-20,m),(w-20-e*1.4,m-e),(w-20-e*1.4,m+e)],fill=BK); d.text((26,m),t,font=F(z),fill=BK,anchor='lm')
            else: d.polygon([(20+e,m-e),(20,m+e*.4),(20+2*e,m+e*.4)],fill=BK); d.rectangle((20+e*.7,m+e*.3,20+e*1.3,m+e),fill=BK); d.text((w-26,m),t,font=F(z),fill=BK,anchor='rm')
    return f
cell('dir_kalce',dirs([('Logatec','l'),('Ajdovščina','r'),('Col','r')]),2); cell('dir_back',dirs([('Idrija','u'),('Hotedršica','u')]),2); cell('dir_rovte',dirs([('Rovte','l'),('Žibrše','l')]),2); cell('dir_god',dirs([('Črni Vrh','r'),('Logatec','u')]),2)
def stop(d,w,h): d.rectangle((0,0,w,h),fill=RD); c=[(w/2+w*.49*math.cos(math.radians(22.5+45*k)),h/2+h*.49*math.sin(math.radians(22.5+45*k))) for k in range(8)]; d.line(c+[c[0]],fill=WH,width=8); d.text((w/2,h/2),'STOP',font=F(92),fill=WH,anchor='mm')
cell('stop',stop); cell('yield',lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.polygon([(w*.2,h*.12),(w*.8,h*.12),(w*.5,h*.68)],fill=WH))); cell('closed',lambda d,w,h:(d.rectangle((0,0,w,h),fill=RD),d.ellipse((44,44,w-44,h-44),fill=WH))); cell('stripes',lambda d,w,h:(d.rectangle((0,0,w,h),fill=WH),[d.polygon([(q*128-90,h),(q*128+10,0),(q*128+74,0),(q*128-26,h)],fill=RD) for q in range(8)]),2)
cell('petrol',lambda d,w,h:(d.rectangle((0,0,w,h),fill=WH),d.rectangle((0,0,w,150),fill=(200,16,32)),d.text((w/2,76),'PETROL',font=F(58),fill=WH,anchor='mm'),[d.text((w/2,176+q*34),t,font=F(28),fill=BK,anchor='mm') for q,t in enumerate(('95     1.52','D       1.49'))]))
cell('nameboard',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(72,52,36)),[d.line([(0,q),(w,q)],fill=(54,38,26),width=4) for q in(64,128,192)],d.text((w/2,h/2),'HOTEDRŠICA',font=F(84),fill=(206,186,140),anchor='mm')),2); cell('shed',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(96,74,52)),[d.rectangle((q,0,q+3,h),fill=(58,44,32)) for q in range(0,w,24)]))
cell('ochre',lambda d,w,h:d.rectangle((0,0,w,h),fill=(214,176,96))); cell('plaster',lambda d,w,h:d.rectangle((0,0,w,h),fill=(186,164,122))); cell('tile',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(142,74,50)),[d.line([(q,0),(q,h)],fill=(96,46,32),width=5) for q in range(0,w,21)])); cell('panel',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(60,66,84)),[d.line([(q,0),(q,h)],fill=(110,116,130),width=3) for q in range(0,w,42)]))
cell('gostilna',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(232,220,190)),d.rectangle((8,8,w-9,h-9),outline=(96,40,20),width=8),d.text((w/2,h/2),'GOSTILNA',font=F(104),fill=(96,40,20),anchor='mm')),2); cell('gasilci',lambda d,w,h:(d.rectangle((0,0,w,h),fill=WH),d.text((w/2,h*.3),'GASILSKI DOM',font=F(66),fill=RD,anchor='mm'),d.text((w/2,h*.7),'HOTEDRŠICA',font=F(76),fill=RD,anchor='mm')),2)
cell('hike',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(150,150,150)),d.polygon([(10,60),(w-90,60),(w-14,h/2),(w-90,h-60),(10,h-60)],fill=(238,200,40),outline=BK),d.ellipse((34,h/2-34,102,h/2+34),fill=RD),d.ellipse((52,h/2-16,84,h/2+16),fill=WH),d.text((128,h/2),'Planinska pot',font=F(46),fill=BK,anchor='lm')),2); cell('busmark',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(74,74,74)),d.text((w/2,h/2),'BUS',font=F(230),fill=(206,164,40),anchor='mm')),2); cell('info',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(24,70,150)),d.text((w/2,h/2),'i',font=F(200),fill=WH,anchor='mm'))); cell('notice',lambda d,w,h:(d.rectangle((0,0,w,h),fill=(196,186,160)),[d.rectangle((x,y,x+58,y+80),fill=c) for x,y,c in((14,16,WH),(84,12,(230,214,120)),(160,18,WH),(18,120,(150,190,214)),(92,112,WH),(166,122,(222,150,130)))]))
print('sheet cells used',_q[0],'of 128'); assert _q[0]<=128
AT.save('scratchpad/xsheet_%s.png'%sys.argv[0].replace('\\','/').split('/')[-1][:-3]) if 'xdet' in sys.argv[0] else None; own('X_SHEET','SV_SHEET',AT); MA='X_SHEET'
def uvs(nm,q): c=UV[nm]; w=c[2] if len(c)>2 else 1; e=.01; q=np.asarray(q,float); return np.c_[(c[0]+(e+q[:,0]*(1-2*e))*w)/8,(c[1]+e+q[:,1]*(1-2*e))/16]
def mesh(g,V,uv,I,lod=900,N=None,cast=1,mt=None):   # flat faces unless normals given
    V=np.asarray(V,float); I=np.asarray(I); t=V[I]
    if N is None: nn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1),1e-12)[:,None]; K.add(g,mt or MA,v11(t.reshape(-1,3),np.repeat(nn,3,0),np.asarray(uv)[I].reshape(-1,2)),np.arange(len(I)*3).reshape(-1,3),(0,lod),(cast,1,0))
    else: K.add(g,mt or MA,v11(V,N,uv),I,(0,lod),(cast,1,0))
def quad(g,a,b,c,e,nm,lod=900,u=((0,1),(1,1),(1,0),(0,0)),**k): mesh(g,[a,b,c,e],uvs(nm,u),[[0,1,2],[0,2,3]],lod,**k)
def box(g,c,ax,hs,nm,lod=900,skipb=True,**k):
    c=np.asarray(c,float); X,Y,Z=[np.asarray(a,float)*q for a,q in zip(ax,hs)]
    if np.dot(np.cross(X,Y),Z)<0: X=-X
    for o,u,v in((Z,X,Y),(-Z,-X,Y),(X,-Z,Y),(-X,Z,Y),(Y,X,-Z)): quad(g,c+o-u-v,c+o+u-v,c+o+u+v,c+o-u+v,nm,lod,**k)
def cyl(g,a,b,ra,rb,nm,k=8,lod=900,cap=True,**kw):
    a,b=np.asarray(a,float),np.asarray(b,float); w=b-a; w/=np.linalg.norm(w); t=np.cross(w,[1,0,0] if abs(w[0])<.8 else [0,0,1]); t/=np.linalg.norm(t); q=np.cross(w,t); th=np.linspace(0,2*np.pi,k+1); r=np.cos(th)[:,None]*t+np.sin(th)[:,None]*q; j=np.arange(k)
    mesh(g,np.vstack([a+r*ra,b+r*rb]),uvs(nm,np.vstack([np.c_[th/6.3,0*th+1],np.c_[th/6.3,0*th]])),np.vstack([np.c_[j,j+1,k+2+j],np.c_[j,k+2+j,k+1+j]]),lod,N=np.vstack([r,r]),**kw)
    if cap: mesh(g,np.vstack([b,b+r*rb]),uvs(nm,np.vstack([[.5,.5],.5+.5*np.c_[np.cos(th),np.sin(th)]])),np.c_[0*j,j+1,j+2],lod,**kw)
def fr(s,sg=1): e=at([s+1],0)[0]-at([s-1],0)[0]; f=np.array([e[0],0,e[1]]); f/=np.linalg.norm(f); return f*sg,np.array([-f[2],0,f[0]])*sg     # forward, right
def pt(s,l,dy=0.): q=at([s],np.array([l]))[0]; y=gnd(q)[0]; return np.array([q[0],y+dy,q[1]])
def off(s,side,b): return float(it(hi,s)+b if side>0 else it(lo,s)-b)
def edge(s,side,b): return pt(s,off(s,side,b))
def tube(p,h,r=.03,g='X_SIGNS'): cyl(g,p-up*.4,p+up*h,r,r,'metal')
def plate(c,face,w,h,nm,shape='q'):
    f=np.array([face[0],0,face[2]]); f/=np.linalg.norm(f); r=np.cross(up,f)
    if shape=='q': Q=[(-1,-1),(1,-1),(1,1),(-1,1)]
    elif shape=='o': Q=[(math.cos(a),math.sin(a)) for a in np.linspace(0,2*np.pi,20,endpoint=False)]
    elif shape=='8': Q=[(math.cos(math.radians(22.5+45*a)),math.sin(math.radians(22.5+45*a))) for a in range(8)]
    elif shape=='t': Q=[(-1,-.8),(1,-.8),(0,1)]
    else: Q=[(-1,.8),(0,-1),(1,.8)]
    Q=np.array(Q); c=c+f*.045; V=c+Q[:,:1]*r*w/2+Q[:,1:]*up*h/2; u=np.c_[(Q[:,0]+1)/2,(1-Q[:,1])/2]; I=np.array([[0,i,i+1] for i in range(1,len(Q)-1)]); mesh('X_SIGNS',V,uvs(nm,u),I); mesh('X_SIGNS',V-f*.012,uvs('metal',u),I[:,::-1])
def solid(V,I): K.add('1WALL_X','wall_phys',v11(np.asarray(V,float),np.tile(up,(len(V),1)),np.zeros((len(V),2))),np.asarray(I),(0,0),(0,0,0))

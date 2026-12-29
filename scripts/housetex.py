import numpy as np,math; from PIL import Image,ImageDraw,ImageFilter; from scipy.ndimage import gaussian_filter as g2
def nz(H,W,sy,sx,sd): q=g2(np.random.default_rng(sd).normal(size=(H,W)),(sy,sx),mode='wrap'); return (q/q.std())[...,None]
N=1024; img=lambda c:Image.fromarray(np.clip(c,0,255).astype('u1'))
def plaster(col,dirt,sd,crack=0,patch=0):
    c=np.ones((N,N,3))*col; c=c*(1+.028*nz(N,N,1,1,sd)+.03*nz(N,N,40,40,sd+1)); st=np.clip(nz(N,N,120,5,sd+2)-.7,0,2); c*=1-dirt*.16*st; b=np.clip(nz(N,N,26,30,sd+3)-1.0,0,1); c=c*(1-dirt*.45*b)+np.array([96,92,80.])*dirt*.45*b
    if patch: f=nz(N,N,55,75,sd+5)+.35*nz(N,N,7,7,sd+9); p=np.clip((f-1.35)*4,0,1)*.62; e=np.clip(1-abs(f-1.35)*7,0,1); c=c*(1-p)+np.array([138,126,108.])*(1+.10*nz(N,N,3,3,sd+6))*p; c*=1-.13*e
    if crack: k=np.clip(1-abs(nz(N,N,22,22,sd+7))*26,0,1)*(nz(N,N,60,60,sd+8)>.6); c*=1-.35*k
    return c
def boards(col,n,sd,horizontal=False):
    r=np.random.default_rng(sd); w=N//n; x=np.arange(N); k=r.uniform(.72,1.18,n)[x//w%n][None,:,None]; c=np.ones((N,N,3))*col*k; c=c*(1+.13*nz(N,N,60,1.1,sd+1)+.07*nz(N,N,16,3,sd+2)); gap=np.minimum(x%w,w-x%w)[None,:,None]; c=c*np.where(gap<2.2,.32,np.where(gap<5,.85,1)); return c.transpose(1,0,2) if horizontal else c
def tiles(col,rows,cols,sd,var=.22):
    r=np.random.default_rng(sd); y,x=np.mgrid[0:N,0:N]; yy=y*rows/N; ro=yy.astype(int); xx=(x*cols/N+(ro%2)*.5)%cols; co=xx.astype(int)%cols; k=r.uniform(1-var,1+var,(rows,cols))[ro,co][...,None]; t=yy%1; e=xx%1; c=np.ones((N,N,3))*col*k; c=c*(.72+.40*t)[...,None]*np.where(t>.93,.45,1)[...,None]*np.where((e<.05)|(e>.95),.62,1)[...,None]*(.86+.22*np.sin(np.pi*e))[...,None]; m=np.clip(nz(N,N,30,30,sd+1)-.6,0,1)*.35; c=c*(1+.05*nz(N,N,1.2,1.2,sd+2)); return c*(1-m)+np.array([74,78,56.])*m
def corr(col,n,sd):
    x=np.arange(N); s=.78+.30*np.sin(2*np.pi*x*n/N)[None,:,None]; c=np.ones((N,N,3))*col*s*(1+.06*nz(N,N,30,20,sd)+.05*nz(N,N,90,3,sd+1)); y=np.arange(N)[:,None,None]; return c*np.where(y%(N//3)<5,.6,1)
def brick(sd):
    r=np.random.default_rng(sd); y,x=np.mgrid[0:N,0:N]; h,w=N//16,N//8; ro=y//h; xx=(x+(ro%2)*w//2)%N; co=xx//w; k=r.uniform(.75,1.2,(16,8))[ro,co][...,None]; mo=((y%h)<8)|((xx%w)<8); c=np.where(mo[...,None],np.array([150,142,128.]),np.array([150,84,58.])*k); return c*(1+.07*nz(N,N,2,2,sd+1)+.06*nz(N,N,40,40,sd+2))
def conc(sd,moss=1):
    c=np.ones((N,N,3))*np.array([132,128,118.])*(1+.05*nz(N,N,1.4,1.4,sd)+.09*nz(N,N,50,50,sd+1)); y=np.arange(N)[:,None,None]/N; c*=np.where((y*4%1)<.012,.72,1); st=np.clip(nz(N,N,150,7,sd+2)-.3,0,2)*np.clip(1.15-y,0,1); c*=1-.30*st*moss; m=np.clip((nz(N,N,26,20,sd+3)+.8*nz(N,N,5,5,sd+4)+1.9*(.55-y))*1.1-.9,0,1)*moss; return c*(1-.8*m)+np.array([52,58,36.])*(1+.2*nz(N,N,2,2,sd+5))*.8*m
def openings():
    S=512; at=Image.new('RGB',(2048,2048)); r=np.random.default_rng(9)
    def glass(D,b,cur=0,lit=0):
        x0,y0,x1,y1=b; H=y1-y0
        for q in range(y0,y1): t=(q-y0)/H; c=(255-int(30*t),205-int(55*t),130-int(40*t)) if lit else (int(62-30*t),int(74-34*t),int(88-36*t)); D.line([(x0,q),(x1,q)],fill=c)
        if not lit: D.polygon([(x0+(x1-x0)*.1,y1),(x0+(x1-x0)*.45,y0),(x0+(x1-x0)*.7,y0),(x0+(x1-x0)*.35,y1)],fill=(74,88,104))
        if cur:
            for q in range(x0,x1,1): 
                k=.75+.2*math.sin(q*.33); e=min(q-x0,x1-q)/(x1-x0)
                if e<.24*cur or cur>1: yb=y1 if cur<2 else y0+H*.55; c=(int(252*k),int(226*k),int(178*k)) if lit else (int(172*k),int(172*k),int(166*k)); D.line([(q,y0),(q,yb)],fill=c)
    def win(fr,sash,cur,panes=1,lit=0):
        im=Image.new('RGB',(S,S),fr); D=ImageDraw.Draw(im); dk=tuple(int(c*.6) for c in fr); w=(S-24)//sash
        for i in range(sash):
            a=12+i*w; D.rectangle([a+4,16,a+w-4,S-16],fill=fr,outline=dk,width=4); b=(a+34,46,a+w-34,S-46); glass(D,b,cur,lit)
            for p in range(1,panes): y=46+(S-92)*p//panes; D.rectangle([b[0],y-7,b[2],y+7],fill=fr)
            D.rectangle(list(b),outline=dk,width=3)
        return im
    def panel(base,sd,kind):
        c=boards(np.array(base,float),8,sd)[::2,::2]; im=img(c); D=ImageDraw.Draw(im); dk=tuple(int(q*.45) for q in base)
        if kind=='door':
            D.rectangle([0,0,S-1,S-1],outline=dk,width=14); 
            for b in((60,50,235,225),(277,50,452,225)): glass(D,b); D.rectangle(b,outline=dk,width=8)
            for b in((60,270,235,460),(277,270,452,460)): D.rectangle(b,outline=dk,width=8)
            D.ellipse([462,250,484,272],fill=(190,180,150))
        if kind=='barn': D.rectangle([0,0,S-1,S-1],outline=dk,width=12); D.line([(S//2,0),(S//2,S)],fill=dk,width=8); [D.rectangle([10,y,S-10,y+26],fill=tuple(int(q*.8) for q in base)) for y in(70,410)]
        if kind=='hatch': D.rectangle([0,0,S-1,S-1],outline=dk,width=16)
        if kind=='arch':
            m=Image.new('L',(S,S),0); d=ImageDraw.Draw(m); d.rectangle([40,170,S-40,S],fill=255); d.ellipse([40,14,S-40,330],fill=255); fr=Image.new('RGB',(S,S),(214,212,204)); D.line([(S//2,0),(S//2,S)],fill=dk,width=8); [D.rectangle(b,outline=dk,width=8) for b in((80,200,230,300),(282,200,432,300),(80,330,230,480),(282,330,432,480))]; fr.paste(im,(0,0),m); ImageDraw.Draw(fr).arc([40,14,S-40,330],180,360,fill=(120,112,100),width=10); im=fr
        return im
    def slats(c,n,wins=0):
        im=Image.new('RGB',(S,S),c); D=ImageDraw.Draw(im); 
        for i in range(n): y=i*S//n; D.rectangle([0,y,S,y+3],fill=tuple(int(q*.62) for q in c)); D.rectangle([0,y+4,S,y+7],fill=tuple(min(255,int(q*1.06)) for q in c))
        if wins: [glass(D,(40+i*112,134,120+i*112,206)) for i in range(4)]
        return im
    W=(226,225,218); BR=(74,52,38); cells=[win(W,2,1),win(BR,2,1),win(W,1,2),win(BR,1,1),panel((112,68,36),1,'door'),panel((92,56,34),2,'arch'),slats((222,221,214),4,1),slats((142,144,146),30),panel((82,62,46),3,'barn'),win(W,2,0,3),win((212,216,218),2,0,2),panel((104,78,54),4,'hatch'),win((196,192,182),1,0,4),win(W,2,1,1,1),win(BR,2,1,1,1),win((108,110,108),3,0,1)]
    for i,c in enumerate(cells): at.paste(c.filter(ImageFilter.GaussianBlur(.6)),((i%4)*S,(i//4)*S))
    return at
def greens():
    S=512; out=[]
    for kind in(0,1):
        r=np.random.default_rng(20+kind); im=Image.new('RGBA',(1024,1024)); D=ImageDraw.Draw(im)
        for z in range(1500 if kind==0 else 700):
            x,y=r.uniform(40,984,2) if kind==0 else (r.uniform(40,984),1000-abs(r.normal(0,330))); 
            if kind==1 and y<60: continue
            k=.42+.75*z/(1500 if kind==0 else 700); s=r.uniform(26,44); an=r.uniform(0,6.3); red=kind==1 and r.random()<.42 and z>200; base=np.array([196,34,40] if red else([58,80,36] if kind==0 else [66,92,42]))*k*r.uniform(.85,1.15); pts=[(x+s*.5*math.cos(t)*(1 if red else .6)*math.cos(an)-s*.6*math.sin(t)*math.sin(an),y+s*.5*math.cos(t)*(1 if red else .6)*math.sin(an)+s*.6*math.sin(t)*math.cos(an)) for t in np.linspace(0,6.28,9)[:-1]]; D.polygon(pts,fill=tuple(int(min(255,q)) for q in base)+(255,))
        A=np.asarray(im.resize((S,S),Image.BOX)).astype(float); al=A[...,3]/255; cc=np.dstack([g2(A[...,q]*al,6)/np.maximum(g2(al,6),1e-3) for q in range(3)]); out.append(np.dstack([np.where(al[...,None]>.05,A[...,:3],np.where(g2(al,6)[...,None]>.004,cc,[50,66,30])),A[...,3]]).clip(0,255).astype('u1'))
    return Image.fromarray(np.hstack(out),'RGBA')
def gravel(sd):
    r=np.random.default_rng(sd); c=np.ones((N,N,3))*np.array([136,130,118.]); v=nz(N,N,2.2,2.2,sd); c=c*(1+.17*v+.07*nz(N,N,40,40,sd+1)+.05*nz(N,N,.8,.8,sd+2)); m=np.clip(nz(N,N,22,22,sd+3)-1.1,0,1)*.6; return c*(1-m)+np.array([78,88,46.])*m
TEXS={'HX_WHITE':lambda:plaster([216,212,202],.45,1),'HX_OLD':lambda:plaster([178,166,138],1,11,1,1),'HX_CREAM':lambda:plaster([190,180,154],.9,21,1,1),'HX_YELLOW':lambda:plaster([206,180,122],.7,31),'HX_PALE':lambda:plaster([222,206,160],.35,41),'HX_GREY':lambda:plaster([150,148,142],.9,51,1),'HX_PLINTH':lambda:plaster([142,128,114],.4,61),'HX_BRICK':lambda:brick(3),'HX_WOOD':lambda:boards(np.array([86,64,48.]),10,5),'HX_RAIL':lambda:boards(np.array([70,46,32.]),6,6,True),'HX_TILE':lambda:tiles(np.array([150,92,66.]),16,12,7),'HX_TILEOLD':lambda:tiles(np.array([158,100,72.]),18,14,8,.32),'HX_ROOFBR':lambda:tiles(np.array([104,82,68.]),16,12,9,.15),'HX_ROOFGR':lambda:tiles(np.array([92,92,92.]),14,10,10,.12),'HX_CORR':lambda:corr(np.array([118,92,82.]),24,12),'HX_CONC':lambda:conc(13),'HX_GRAVEL':lambda:gravel(14)}

# renders the real kn5 files.  look.py OUT files,comma s[:ang[:lat[:h[:back]]]] ...
import sys,io,contextlib,ctypes,re,os,math; sys.path.insert(0,'scripts')
from geo import *; from kn5full import read,walk; from PIL import Image,ImageDraw
W0,H0=760,430; SS=2
L_=ctypes.CDLL(os.path.abspath('scripts/rr4.dll')); fp=ctypes.POINTER(ctypes.c_float); keep=[]; L_.bias(int(os.environ.get('BIAS','1'))); L_.a2c(int(os.environ.get('A2C','1')))
def mips(t):
    h,w,n=[int.from_bytes(t[i:i+4],'little') for i in(12,16,28)]; bs=8 if t[84:88]==b'DXT1' else 16; p=128; o=[]
    for _ in range(max(1,n)):
        z=max(1,(w+3)//4)*max(1,(h+3)//4)*bs; H=bytearray(t[:128]); H[12:16]=h.to_bytes(4,'little'); H[16:20]=w.to_bytes(4,'little'); H[20:24]=z.to_bytes(4,'little'); H[28:32]=(1).to_bytes(4,'little'); o.append(np.ascontiguousarray(np.asarray(Image.open(io.BytesIO(bytes(H)+t[p:p+z])).convert('RGBA')))); p+=z
        if min(w,h)<=4: break
        w//=2; h//=2
    return o
def load(files):
    ME=[]; ti=0; cache={}
    HIDE=re.compile(r'TREES_(BROADLEAF|BUSH)_|^\d*WALL_GUARDRAIL|^1WALL_SV')
    for f in files:
        k=read('out/%s.kn5'%f); keep.append(k); mp={}
        for i,m in enumerate(k.mats):
            t=m.samp.get('txDiffuse'); 
            if (f,t) not in cache:
                try: im=Image.open(io.BytesIO(k.tex[t][1])).convert('RGBA')
                except Exception: im=Image.new('RGBA',(4,4),(150,150,150,255))
                raw=k.tex[t][1] if t in k.tex else b''; real=None
                if (m.shader=='ksTree' or m.atest) and raw[:4]==b'DDS ' and raw[84:88] in(b'DXT1',b'DXT5'): real=mips(raw)      # the smaller versions the game really gets
                if real is None and max(im.size)>4096: im=im.resize((im.width//2,im.height//2),Image.BOX)
                lv=[np.ascontiguousarray(np.asarray(im))]; 
                while real is None and min(lv[-1].shape[:2])>4 and len(lv)<12:
                    a=lv[-1].astype('f4'); h,w=a.shape[:2]; a=a[:h//2*2,:w//2*2].reshape(h//2,2,w//2,2,4).mean((1,3)); a[...,3]=np.minimum(255,a[...,3]*(1.12 if m.atest or m.shader=='ksTree' else 1)); lv.append(np.ascontiguousarray(a.astype('u1')))
                if real: lv=[a_ for a_ in real if max(a_.shape[:2])<=8192][:14]
                cache[f,t]=lv
            lv=cache[f,t]; at=int(m.shader=='ksTree' or m.atest or 'AT' in m.shader)
            for q,a in enumerate(lv): L_.settex(ti,q,a.shape[1],a.shape[0],len(lv),a.ctypes.data_as(ctypes.c_void_p),ctypes.c_float(m.props.get('ksAmbient',.3)),ctypes.c_float(m.props.get('ksDiffuse',.3)),int(m.blend),at)
            keep.append(lv); mp[i]=ti; ti+=1
        for o,_,_ in walk(k.root):
            if o.type!=2 or not o.rend or HIDE.search(o.name) or not len(o.i): continue
            c=np.array(o.sphere[:3]); ME.append((np.ascontiguousarray(o.v,'f4'),np.ascontiguousarray(o.i,'u2'),mp[o.mat],o.flags[0],c,o.sphere[3],o.lod,k.mats[o.mat].name))
    return ME
def shot(ME,s,ang=0,lat=1.6,ht=1.25,back=0,fov=78,sun=(.45,.72,-.53),fogd=6000,pitch=0,eye=None,to=None):
    p=P[s].astype(float); q=P[min(s+20,n-1)].astype(float); f=q-p; f/=np.linalg.norm(f); rr=np.cross(f,[0,1,0]); rr/=np.linalg.norm(rr)
    if eye is None: eye=p+rr*lat+np.array([0,ht,0])
    if to is not None: f=np.array(to,float)-eye; f/=np.linalg.norm(f)
    a=math.radians(ang); f=np.array([f[0]*math.cos(a)-f[2]*math.sin(a),f[1]+math.tan(math.radians(pitch)),f[0]*math.sin(a)+f[2]*math.cos(a)]); f/=np.linalg.norm(f); rr=np.cross(f,[0,1,0]); rr/=np.linalg.norm(rr); u=np.cross(rr,f); Bm=np.array([rr,u,f],'f4').ravel().copy()
    W,H=W0*SS,H0*SS; F=W/2/math.tan(math.radians(fov/2)); S=[]; 
    for m in ME:
        d=np.linalg.norm(m[4]-eye)
        if d<m[6][0] or (m[6][1]>0 and d>m[6][1]): continue
        if (m[4]-eye)@f<-m[5]-90: continue
        S.append((m,d-m[5]))
    img=np.empty((H,W,3),'f4'); gy=np.linspace(0,1,H)[:,None]; img[:]=(np.array([.50,.64,.84])*(1-gy)+np.array([.80,.86,.92])*gy)[:,None]; Z=np.full((H,W),1e9,'f4'); SM=4096; sm=np.empty(SM*SM,'f4'); N=len(S); A=lambda x:x.ctypes.data_as(fp)
    VV=(ctypes.c_void_p*N)(*[m[0].ctypes.data for m,_ in S]); II=(ctypes.c_void_p*N)(*[m[1].ctypes.data for m,_ in S]); it=lambda x:(ctypes.c_int*N)(*x); L=np.array(sun,'f4'); L/=np.linalg.norm(L); e=eye.astype('f4')
    L_.render(N,VV,II,it([len(m[1]) for m,_ in S]),it([m[2] for m,_ in S]),it([int(bool(m[3]) and d<220) for m,d in S]),A(e),A(Bm),ctypes.c_float(F),A(L),W,H,A(img),A(Z),SM,ctypes.c_float(120),A(sm),ctypes.c_float(fogd),1)
    global LASTZ; LASTZ=Z
    im=Image.fromarray((np.clip(img,0,1)**(1/1.12)*255).astype('u1')).resize((W0,H0),Image.BOX); ImageDraw.Draw(im).text((5,3),'s%d %g'%(s,ang),fill=(255,40,0)); return im,sum(len(m[1]) for m,_ in S)
def sheet(ims,out,cols=2):
    R=(len(ims)+cols-1)//cols; o=Image.new('RGB',(W0*cols,H0*R)); [o.paste(i,(W0*(q%cols),H0*(q//cols))) for q,i in enumerate(ims)]; o.save('scratchpad/%s.png'%out)
BASE='k_main,k_details,i_under,idrija_streetview,idrija_hills,idrija_forest,idrija_trees'
if __name__=='__main__':
    fl=sys.argv[2].replace('BASE',BASE).split(','); ME=load(fl); G=[]
    for a in sys.argv[3:]:
        v=[float(x) for x in a.split(':')]; im,t=shot(ME,int(v[0]),*v[1:]); G.append(im); print(a,'triangles',t)
    sheet(G,sys.argv[1])

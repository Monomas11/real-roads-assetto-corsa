# layouts.py : four starts, AI lines, map pictures and menu files for the track folder out/idrija_circle
import sys,json,os,struct,shutil; sys.path.insert(0,'circle'); from world import *; from kn5full import read,walk; from knlib import st; from PIL import ImageDraw
O='out/idrija_circle/'; import glob; import feelsurf; FEEL=['feel_%s.kn5'%k for k in('c','vi','vk','o','d')]; from sections import SECTIONS; SECF=sorted(os.path.basename(f) for f in glob.glob(O+'c[012][0-9]*.kn5'))      # detailed sections
V=sys.argv[1] if len(sys.argv)>1 else '../kalce_idrija_project'; t=[]
for f_ in('circle_road.kn5','c100_mroad.kn5','c200_mroad.kn5'):
  for o,_,_ in walk(read(O+f_,False).root):
    if o.type==2 and o.name.startswith('1ROAD'): t.append(o.v[o.i][:,:,:3].astype(float))
TR=np.vstack(t); TC=cKDTree(TR[:,:,[0,2]].mean(1))
def ground(q,TC=TC,TR=TR):
    J=TC.query(q,k=24,workers=8)[1]; V_=TR[J]; A,B,C=V_[:,:,0],V_[:,:,1],V_[:,:,2]; x=q[:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); Y=np.where(ok,u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1],-1e9).max(1); return np.where(Y>-1e8,Y,np.nan)
def closed():      # the whole circle, 2 m steps, x y z: new road, then v33's own line from Kalce to Idrija
    p=at(np.arange(0,n,2.),MID[::2]); y=ground(p); print('new road points',len(p),'without road below',int(np.isnan(y).sum())); y=np.interp(np.arange(len(y)),np.where(np.isfinite(y))[0],y[np.isfinite(y)]); A=np.c_[p[:,0],y,p[:,1]]
    d=open(V+'/out/stage33/kalce/ai/fast_lane.ai','rb').read(); m=struct.unpack_from('<i',d,4)[0]; B=np.frombuffer(d,'<f4',m*5,16).reshape(m,5)[:,:3].astype(float)-[0,.35,0]; a=np.hypot(*(B[:,[0,2]]-XP[-1]).T); b=np.hypot(*(B[:,[0,2]]-XP[0]).T); print('v33 line: starts %.1f m from the Kalce joint, ends %.1f m from the Idrija joint'%(a[0],b[-1])); B=B[a.argmin():b.argmin()+1]; B=B[1:-1] if len(B)>9 else B
    C=np.vstack([A,B]); C=C[np.r_[True,np.linalg.norm(np.diff(C,axis=0),axis=1)>.3]]; C=np.vstack([C,C[:1]]); L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; u=np.linspace(0,L_[-1],int(L_[-1]/2)+1)[:-1]; R=np.c_[[np.interp(u,L_,C[:,k]) for k in range(3)]].T
    j=len(A); w=np.zeros(len(R)); 
    for q in(int(np.hypot(*(R[:,[0,2]]-XP[-1]).T).argmin()),0): i=(np.arange(-15,16)+q)%len(R); t=R[np.r_[(np.arange(-40,41)+q)%len(R)]]; f=np.c_[[g1(t[:,k],3) for k in range(3)]].T; h=np.clip((15-abs(np.arange(-15,16)))/8,0,1)[:,None]; R[i]=R[i]*(1-h)+f[25:56]*h
    print('closed circle %.2f km'%(L_[-1]/1000),'largest gap filled %.1f m'%np.linalg.norm(np.diff(C,axis=0),axis=1).max(),'largest height step %.2f'%abs(np.diff(R[:,1])).max()); return R
def ai(R3,out):      # same file form and speeds as v33
    p=R3[:,[0,2]]; y=R3[:,1]; P=np.c_[p[:,0],y+.35,p[:,1]]; m=len(P); seg=np.r_[np.linalg.norm(np.diff(P,axis=0),axis=1),0.]; cum=np.r_[0,np.cumsum(seg[:-1])]; F=np.gradient(P,axis=0); F/=np.linalg.norm(F,axis=1)[:,None]; L=np.cross([0,1.,0],F); L/=np.linalg.norm(L,axis=1)[:,None]; N=np.cross(F,L); R=np.full(m,9000.); q=P[:,[0,2]]; a,b,c=q[:-6],q[3:-3],q[6:]; ar=abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))/2; e=lambda u,v:np.linalg.norm(u-v,axis=1); R[3:m-3]=np.minimum(9000,e(a,b)*e(b,c)*e(c,a)/(4*ar+1e-6)); v=np.minimum(np.sqrt(8.*R),25.)
    for i in range(m-2,-1,-1): v[i]=min(v[i],np.sqrt(v[i+1]**2+14.*seg[i]))
    for i in range(1,m): v[i]=min(v[i],np.sqrt(v[i-1]**2+7.*seg[i-1]))
    dv=np.gradient(v); gas=np.clip(dv*4,0,1); gas[dv>=-.01]=np.maximum(gas[dv>=-.01],.4); br=np.clip(-dv*2,0,1); gas[br>0]=0; os.makedirs(os.path.dirname(out),exist_ok=True)
    with open(out,'wb') as f: f.write(struct.pack('<4i',7,m,0,0)); [f.write(struct.pack('<4fi',*P[i],cum[i],i)) for i in range(m)]; f.write(struct.pack('<i',m)); [f.write(struct.pack('<18f',v[i],gas[i],br[i],0,R[i],3.,3.,0,-1,*N[i],seg[i],*F[i],0,F[i][1])) for i in range(m)]; f.write(struct.pack('<i',0))
    return P
hd=lambda s,sg:(lambda e:e/np.linalg.norm(e))((XP[min(n-1,s+3)]-XP[max(0,s-3)])*sg)
def start(name,s,sg):      # a circuit: the lap begins and ends at the start line; halfway gate at the other side of the circle
    lane=lambda u:((it(lR,u)+it(MID,u))/2 if sg>0 else (it(lL,u)+it(MID,u))/2); N={}
    other=lambda u:((it(lL,u)+it(MID,u))/2 if sg>0 else (it(lR,u)+it(MID,u))/2)
    N['AC_HOTLAP_START_0']=(at([s-sg*6],np.array([lane(s-sg*6)]))[0],hd(s-sg*6,sg))
    for i in range(GRID):      # places for a server: two staggered rows, own lane first, 8 m from car to car in a lane
        u=s-sg*(8*(i//2)+4*(i%2)); q=(at([u],np.array([(other if i%2 else lane)(u)]))[0],hd(u,sg)); N['AC_PIT_%d'%i]=q; N['AC_START_%d'%i]=q
    far=(s+n//2)%n if abs((s+n//2)%n-s)>9000 else n//2
    for q,u in((0,s+sg*14),(1,far)):
        for w,l in(('L',-5.*sg),('R',5.*sg)): N['AC_TIME_%d_%s'%(q,w)]=(at([u],np.array([l]))[0],hd(u,sg))
    ch=b''
    for q,(p,h) in N.items(): y=ground(p[None])[0]; y=(RY[int(np.hypot(*(XP-p).T).argmin())] if np.isnan(y) else y)+.5; M=np.array([[h[1],0,-h[0],0],[0,1,0,0],[h[0],0,h[1],0],[p[0],y,p[1],1]],'<f4'); ch+=struct.pack('<i',1)+st(q)+struct.pack('<ib',0,1)+M.tobytes()
    open(O+'start_%s.kn5'%name,'wb').write(b'sc6969'+struct.pack('<4i',5,0,0,1)+st('start_'+name)+struct.pack('<ib',len(N),1)+np.eye(4).astype('<f4').tobytes()+ch); read(O+'start_%s.kn5'%name)
GRID=24
R3=closed()
import extra; q_=np.vstack([extra.road(k) for k in('dole','osojnica')]); lo_,hi_=q_.min(0)-9000,q_.max(0)+9000; t=[]      # solid ground of any kind for the hidden ways
for f_ in sorted(glob.glob(O+'c*_ground.kn5')+glob.glob(O+'c?00_mground.kn5')+glob.glob(O+'c0*_slope.kn5')+glob.glob(O+'c[12]*_slope.kn5')):
  for o,M_,_ in walk(read(f_,False).root):
    if o.type==2 and len(o.i) and o.name.startswith('1'): x_=(o.v[:,:3]@M_[:3,:3]+M_[3,:3])[o.i]; t.append(x_[((x_[:,:,[0,2]].mean(1)>lo_)&(x_[:,:,[0,2]].mean(1)<hi_)).all(1)].astype(float))
T2=np.vstack(t); C2=cKDTree(T2[:,:,[0,2]].mean(1)); R9,PART=extra.line(R3,ground,lambda q:ground(q,C2,T2)); del T2,C2,t
KM=len(R3)*2; CW=((R3[:,0]*np.roll(R3[:,2],-1)-np.roll(R3[:,0],-1)*R3[:,2]).sum()>0)
L=[('idrija',130,1,'Idrija','Start at the edge of Idrija and drive over Spodnja Idrija to Cerkno, over Kladje, through Ziri and Logatec to Kalce and back through Godovic.'),('cerkno',22350,1,'Cerkno','Start in Cerkno, facing the climb to Kladje.'),('ziri',47600,1,'Ziri','Start in Ziri, facing Logatec.'),('selo',42080,1,'Selo','Start in Selo in the Sora valley, facing Ziri.'),('kalce',n-130,-1,'Kalce','Start near Kalce and drive the other way round: Logatec, Ziri, Kladje, Cerkno, Idrija, Godovic.')]
X=R9[PART>=0][:,[0,2]]; sc=(np.ptp(X,axis=0).max()+800)/1600; a=X.min(0)-20*sc; wh=np.ceil((np.ptp(X,axis=0)+40*sc)/sc).astype(int); im=Image.new('RGBA',tuple((wh*3).tolist()),(255,255,255,0)); d=ImageDraw.Draw(im); Q_=[[tuple(v) for v in((R9[PART==k][::3][:,[0,2]]-a)/sc*3).tolist()] for k in(0,1,2)]; [d.line(q+(q[:1] if k==0 else []),fill=c,width=w,joint='curve') for c,w in(((0,0,0,205),33),((255,255,255,255),21)) for k,q in enumerate(Q_)]; im=im.resize(tuple(wh.tolist()),Image.LANCZOS)
mp='[PARAMETERS]\nWIDTH=%d\nHEIGHT=%d\nMARGIN=20\nSCALE_FACTOR=%.6f\nX_OFFSET=%.4f\nZ_OFFSET=%.4f\nDRAWING_SIZE=10\n'%(wh[0],wh[1],sc,-a[0],-a[1])
wr=lambda p,s:(os.makedirs(os.path.dirname(p),exist_ok=True),open(p,'w',encoding='utf-8',newline='\r\n').write(s))
for nm,s,sg,city,text in L:
    start(nm,s,sg); wr(O+'models_%s.ini'%nm,''.join('[MODEL_%d]\nFILE=%s\nPOSITION=0,0,0\nROTATION=0,0,0\n\n'%q for q in enumerate(['start_%s.kn5'%nm,'circle_road.kn5','circle_ground.kn5','circle_paint.kn5']+['circle_landmarks.kn5'][:os.path.exists(O+'circle_landmarks.kn5')]+SECF+FEEL+open('data/v33_files.txt').read().split()))); wr(O+nm+'/data/map.ini',mp); os.makedirs(O+nm+'/ai',exist_ok=True); im.save(O+nm+'/map.png'); wr(O+nm+'/data/surfaces.ini',feelsurf.text(open(V+'/out/stage33/data/surfaces.ini',encoding='utf-8').read()))
    R_=R9 if sg>0 else R9[::-1]; k=int(np.hypot(*(R_[:,[0,2]]-at([s+sg*14],np.zeros(1))[0]).T).argmin()); ai(np.roll(R_,-k,axis=0),O+nm+'/ai/fast_lane.ai')
    os.makedirs(O+'ui/'+nm,exist_ok=True); json.dump(dict(name='Idrija circle (start in %s)'%city,description=text+' A closed 92 km loop of public roads: Idrija, Cerkno, Kladje, Ziri, Logatec, Kalce, Godovic. Two more roads cross its middle: Spodnja Idrija - Osojnica - Ziri (11 km) and Idrija - Dole - Medvedje Brdo - Rovte (17 km). Built from official LiDAR data and compared with the real road. Side roads, bus stops and petrol stations are drivable. 24 places, made for online free drive. Works with the Traffic modes. Sources: CREDITS.txt.',tags=['circuit','slovenia','road','touge','free roam','traffic','traffic-planner-ready'],author='Idrija circle project',version='1.9.1',year=2026,geotags=['46.0 N','14.0 E'],country='Slovenia',city=city,length=str(KM),width='7',pitboxes=str(GRID),run='clockwise' if CW==(sg>0) else 'counter-clockwise'),open(O+'ui/%s/ui_track.json'%nm,'w',encoding='utf-8'),indent=2)
    e=Image.new('RGBA',(355,200),(0,0,0,0)); g=im.copy(); g.thumbnail((190,190)); e.paste(g,((355-g.width)//2,5)); e.save(O+'ui/%s/outline.png'%nm); shutil.copyfile('data/previews/%s.png'%nm,O+'ui/%s/preview.png'%nm)
print('scale',round(sc,2),'map',wh)
shutil.copyfile('circle/CREDITS.txt',O+'CREDITS.txt')

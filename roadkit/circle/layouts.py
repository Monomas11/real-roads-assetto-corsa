# layouts.py : start places, AI lines, map pictures and menu files for the track folder out/track.  Open road from A to B; the starts come from road.json ("starts": id, name, s = metre (negative: counted from the end), dir = 1 or -1, text)
import sys,json,os,struct,shutil,glob; sys.path.insert(0,'circle'); from world import *; import feelsurf; from kn5full import read,walk; from knlib import st; from PIL import ImageDraw
O='out/track/'; SECF=sorted(os.path.basename(f) for f in glob.glob(O+'c[0-9][0-9][0-9]_*.kn5')); GRID=24; END=60; assert not ROAD.get('closed'),'loops are not covered by this file, see docs/04_LOOPS_AND_JOINS.md'
TR=np.vstack([o.v[o.i][:,:,:3].astype(float) for o,_,_ in walk(read(O+'circle_road.kn5',False).root) if o.type==2 and o.name.startswith('1ROAD')]); TC=cKDTree(TR[:,:,[0,2]].mean(1))
def ground(q):
    J=TC.query(q,k=24,workers=8)[1]; V_=TR[J]; A,B,C=V_[:,:,0],V_[:,:,1],V_[:,:,2]; x=q[:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); Y=np.where(ok,u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1],-1e9).max(1); return np.where(Y>-1e8,Y,np.nan)
def line():      # the whole road, 2 m steps, x y z
    s=np.arange(0,n-1,2.); p=at(s,it(MID,s)); y=ground(p); print('line points',len(p),'without road below',int(np.isnan(y).sum())); y=np.interp(np.arange(len(y)),np.where(np.isfinite(y))[0],y[np.isfinite(y)]); R=np.c_[p[:,0],y,p[:,1]]; L_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]; u=np.linspace(0,L_[-1],int(L_[-1]/2)+1); return np.c_[[np.interp(u,L_,R[:,k]) for k in range(3)]].T
def ai(R3,out):      # same file form and speeds as the first tracks
    p=R3[:,[0,2]]; y=R3[:,1]; P=np.c_[p[:,0],y+.35,p[:,1]]; m=len(P); seg=np.r_[np.linalg.norm(np.diff(P,axis=0),axis=1),0.]; cum=np.r_[0,np.cumsum(seg[:-1])]; F=np.gradient(P,axis=0); F/=np.linalg.norm(F,axis=1)[:,None]; L=np.cross([0,1.,0],F); L/=np.linalg.norm(L,axis=1)[:,None]; N=np.cross(F,L); R=np.full(m,9000.); q=P[:,[0,2]]; a,b,c=q[:-6],q[3:-3],q[6:]; ar=abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]))/2; e=lambda u,v:np.linalg.norm(u-v,axis=1); R[3:m-3]=np.minimum(9000,e(a,b)*e(b,c)*e(c,a)/(4*ar+1e-6)); v=np.minimum(np.sqrt(8.*R),25.)
    for i in range(m-2,-1,-1): v[i]=min(v[i],np.sqrt(v[i+1]**2+14.*seg[i]))
    for i in range(1,m): v[i]=min(v[i],np.sqrt(v[i-1]**2+7.*seg[i-1]))
    dv=np.gradient(v); gas=np.clip(dv*4,0,1); gas[dv>=-.01]=np.maximum(gas[dv>=-.01],.4); br=np.clip(-dv*2,0,1); gas[br>0]=0; os.makedirs(os.path.dirname(out),exist_ok=True)
    with open(out,'wb') as f: f.write(struct.pack('<4i',7,m,0,0)); [f.write(struct.pack('<4fi',*P[i],cum[i],i)) for i in range(m)]; f.write(struct.pack('<i',m)); [f.write(struct.pack('<18f',v[i],gas[i],br[i],0,R[i],3.,3.,0,-1,*N[i],seg[i],*F[i],0,F[i][1])) for i in range(m)]; f.write(struct.pack('<i',0))
hd=lambda s,sg:(lambda e:e/np.linalg.norm(e))((XP[min(n-1,s+3)]-XP[max(0,s-3)])*sg)
def start(name,s,sg):
    R_=lambda u:(it(lR,u)+it(MID,u))/2; L_=lambda u:(it(lL,u)+it(MID,u))/2; lane,other=(R_,L_) if sg>0 else (L_,R_); N={'AC_HOTLAP_START_0':(at([s-sg*6],np.array([lane(s-sg*6)]))[0],hd(s-sg*6,sg))}
    for i in range(GRID):      # places for a server: two staggered rows, own lane first, 8 m from car to car in a lane
        u=s-sg*(8*(i//2)+4*(i%2)); q=(at([u],np.array([(other if i%2 else lane)(u)]))[0],hd(u,sg)); N['AC_PIT_%d'%i]=q; N['AC_START_%d'%i]=q
    for q,u in(('START',s+sg*14),('FINISH',n-1-END if sg>0 else END)):      # point to point: a start and a finish gate
        for w,l in(('L',-5.*sg),('R',5.*sg)): N['AC_AB_%s_%s'%(q,w)]=(at([u],np.array([l]))[0],hd(u,sg))
    ch=b''
    for q,(p,h) in N.items(): y=ground(p[None])[0]; y=(RY[int(np.hypot(*(XP-p).T).argmin())] if np.isnan(y) else y)+.5; M=np.array([[h[1],0,-h[0],0],[0,1,0,0],[h[0],0,h[1],0],[p[0],y,p[1],1]],'<f4'); ch+=struct.pack('<i',1)+st(q)+struct.pack('<ib',0,1)+M.tobytes()
    open(O+'start_%s.kn5'%name,'wb').write(b'sc6969'+struct.pack('<4i',5,0,0,1)+st('start_'+name)+struct.pack('<ib',len(N),1)+np.eye(4).astype('<f4').tobytes()+ch); read(O+'start_%s.kn5'%name)
R3=line(); KM=len(R3)*2; X=R3[:,[0,2]]; sc=(np.ptp(X,axis=0).max()+800)/1600; a=X.min(0)-20*sc; wh=np.ceil((np.ptp(X,axis=0)+40*sc)/sc).astype(int); im=Image.new('RGBA',tuple((wh*3).tolist()),(255,255,255,0)); d=ImageDraw.Draw(im); Q_=[tuple(v) for v in((X[::3]-a)/sc*3).tolist()]; [d.line(Q_,fill=c,width=w,joint='curve') for c,w in(((0,0,0,205),33),((255,255,255,255),21))]; im=im.resize(tuple(wh.tolist()),Image.LANCZOS)
mp='[PARAMETERS]\nWIDTH=%d\nHEIGHT=%d\nMARGIN=20\nSCALE_FACTOR=%.6f\nX_OFFSET=%.4f\nZ_OFFSET=%.4f\nDRAWING_SIZE=10\n'%(wh[0],wh[1],sc,-a[0],-a[1])
wr=lambda p,s:(os.makedirs(os.path.dirname(p),exist_ok=True),open(p,'w',encoding='utf-8',newline='\r\n').write(s))
for x in ROAD['starts']:
    nm,sg=x['id'],x['dir']; s=x['s'] if x['s']>=0 else n+x['s']; back=s-sg*(4*GRID+4); assert 45<back<n-46 and 45<s<n-46,('start %s: the last server place would stand behind the end barrier, move s'%nm,s,back)
    start(nm,s,sg); wr(O+'models_%s.ini'%nm,''.join('[MODEL_%d]\nFILE=%s\nPOSITION=0,0,0\nROTATION=0,0,0\n\n'%q for q in enumerate(['start_%s.kn5'%nm,'circle_road.kn5','circle_ground.kn5','circle_paint.kn5']+['circle_landmarks.kn5'][:os.path.exists(O+'circle_landmarks.kn5')]+SECF+['feel_c.kn5'][:os.path.exists(O+'feel_c.kn5')]))); wr(O+nm+'/data/map.ini',mp); im.save(O+nm+'/map.png'); wr(O+nm+'/data/surfaces.ini',feelsurf.text(open('kit/surfaces.ini',encoding='utf-8').read())); ai(R3 if sg>0 else R3[::-1],O+nm+'/ai/fast_lane.ai')
    u='%sui/%s/'%(O,nm); os.makedirs(u,exist_ok=True); to=ROAD['to'] if sg>0 else ROAD['from']
    json.dump(dict(name='%s (start: %s)'%(ROAD['title'],x['name']),description=x.get('text','')+' '+ROAD['about'],tags=['point to point','slovenia','road','touge','free roam','traffic','traffic-planner-ready'],author=ROAD.get('author',''),version=ROAD['version'],year=ROAD['year'],geotags=['%.2f N'%ROAD['centre'][0],'%.2f E'%ROAD['centre'][1]],country='Slovenia',city=x['name'],length=str(KM),width='%.1f'%float(np.median(hi-lo)),pitboxes=str(GRID),run='%s to %s'%(x['name'],to)),open(u+'ui_track.json','w',encoding='utf-8'),indent=2,ensure_ascii=False)
    e=Image.new('RGBA',(355,200),(0,0,0,0)); g=im.copy(); g.thumbnail((190,190)); e.paste(g,((355-g.width)//2,5)); e.save(u+'outline.png'); pv='data/previews/%s.png'%nm
    if os.path.exists(pv): shutil.copyfile(pv,u+'preview.png')      # 355 x 200 game picture; until there is one: the outline on green
    else: b=Image.new('RGBA',(355,200),(46,74,48,255)); b.alpha_composite(e); b.convert('RGB').save(u+'preview.png')
print('scale',round(sc,2),'map',wh,'starts',[x['id'] for x in ROAD['starts']],'length',KM); shutil.copyfile('circle/CREDITS.txt',O+'CREDITS.txt')

# topsheet.py km [half=40] [out] : aerial photo north up around the road at that km with an (east,north) grid in metres from the road middle; points to trace are written (s,east,north) with s = the metre given.  Same colours as tracesheet.py
import sys; sys.path[:0]=['circle','scripts']; from world import *; from PIL import ImageDraw
s=int(round(float(sys.argv[1])*1000)); H=float(sys.argv[2]) if len(sys.argv)>2 else 40.; o=sys.argv[3] if len(sys.argv)>3 else 'out/top_%d.jpg'%s; W=1500; Z=W/(2*H); c=w2d(XP[s][None])[0]; e=(np.arange(W)+.5)/Z-H; X,Y=np.meshgrid(c[0]+e,c[1]-e); I=photo(np.stack([X,Y],-1)); I=np.clip(I/max(40,np.median(I.mean(2)))*115,0,255); im=Image.fromarray(I.astype('u1')); d=ImageDraw.Draw(im,'RGBA')
def px(q): v=(w2d(q)-c)*[1,-1]; return [tuple(a) for a in ((v+H)*Z).tolist()]
g=5 if H<=45 else 10
for v in range(-int(H)//g*g,int(H)+1,g): k=(v+H)*Z; d.line([(k,0),(k,W)],fill=(255,255,255,110 if v%10==0 else 50)); d.line([(0,W-k),(W,W-k)],fill=(255,255,255,110 if v%10==0 else 50)); d.text((k+2,1),'E%+d'%v,fill=(0,255,255,255),font_size=15); d.text((1,W-k),'N%+d'%v,fill=(255,255,0,255),font_size=15)
u=np.arange(max(0,s-int(H*3)),min(n,s+int(H*3))); u=u[np.hypot(*(XP[u]-XP[s]).T)<H*1.6]; P_=[u] if len(u)>1 else []
for v in P_: [d.line(px(at(v.astype(float),k[v])),fill=f,width=2) for k,f in((lo,(255,0,0,230)),(hi,(255,0,0,230)),(lL,(255,235,0,150)),(lR,(255,235,0,150)))]; [d.text(px(XP[x][None])[0],str(x),fill=(255,60,255,255),font_size=15) for x in v if x%10==0]
for r in SR:
    p=r['p']; k=np.hypot(*(p-XP[s]).T)<H*1.6
    if k.sum()<2: continue
    t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; N=np.c_[-t[:,1],t[:,0]]; w=(r['ws'] if 'ws' in r else np.full(len(p),r['w']))[:,None]/2
    for sg in(-1,1): q=px(p+sg*N*w); [d.line([q[i],q[i+1]],fill=(255,140,0,255),width=2) for i in np.where(k[:-1]&k[1:])[0]]
    j=np.where(k)[0][k.sum()//2]; d.text(px(p[j][None])[0],str(r['id'])+(' grav' if r['grav'] else ''),fill=(255,140,0,255),font_size=16)
for k,mp,t,_,_ in AREAS: d.line(px(mp.vertices),fill=(0,255,255,255),width=3)
for k,v,w in RD.get('LINES'): d.line(px(slp(v)),fill=(255,255,255,255),width=2)
im.save(o,quality=88); print(o,'| middle of the picture D96 E,N = (%.1f, %.1f): add the grid numbers for TRACE_LINE in fixes.py'%tuple(c))

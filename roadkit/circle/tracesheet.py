# tracesheet.py km0-km1 [out] [half=40] : straightened aerial photo with a (s,l) grid to trace side roads, bus bays, forecourts and pavements.  80 m per row, 20 dots per metre along AND across; drawn on it: red = asphalt edge now, yellow = edge line, orange = side roads (with id), cyan = areas, white = traced lines
import sys; sys.path[:0]=['circle','scripts']; from world import *; from PIL import ImageDraw
a=sys.argv[1]; s0,s1=[int(round(float(x)*1000)) for x in a.split('-')]; o=sys.argv[2] if len(sys.argv)>2 else 'out/t_%s.jpg'%a; H=float(sys.argv[3]) if len(sys.argv)>3 else 24.; Z=20 if H<=26 else 14; ROW=1800//Z; OUT=[]
for a0 in range(s0,s1,ROW):
    s=a0+(np.arange(ROW*Z)+.5)/Z; l=np.arange(-H,H,1/Z)+.5/Z; S,L=np.meshgrid(s,l); q=at(np.minimum(S.ravel(),n-1.01),L.ravel()); I=photo(w2d(q)).reshape(len(l),len(s),3); m=np.median(I[abs(l)<2.5].mean(2)); I=np.clip((I/ max(m,25)*118)**1.0,0,255); im=Image.fromarray(I.astype('u1')); d=ImageDraw.Draw(im,'RGBA')
    X=lambda x:(x-a0)*Z; Y=lambda y:(y+H)*Z
    for x in range(a0-a0%10+10,a0+ROW,10): d.line([(X(x),0),(X(x),H*2*Z)],fill=(255,255,255,70 if x%20 else 130)); d.text((X(x)+2,1),str(x),fill=(0,255,255,255),font_size=15)
    for y in range(-int(H)//4*4,int(H),4): d.line([(0,Y(y)),(ROW*Z,Y(y))],fill=(255,255,255,60 if y else 110)); d.text((1,Y(y)),'%+d'%y,fill=(255,255,0,255),font_size=14)
    e=np.arange(a0,min(a0+ROW+1,n)); [d.line([(X(x),Y(y)) for x,y in zip(e,c[e])],fill=f,width=2) for c,f in((lo,(255,0,0,230)),(hi,(255,0,0,230)),(lL,(255,235,0,150)),(lR,(255,235,0,150)))]
    def poly(p,f,w=2,lab=None):
        s_,l_,_=proj(p); k=(s_>a0-3)&(s_<a0+ROW+3)&(abs(l_)<H+3)
        for i in np.where(k[:-1]&k[1:])[0]: d.line([(X(s_[i]),Y(l_[i])),(X(s_[i+1]),Y(l_[i+1]))],fill=f,width=w)
        if lab and k.any(): j=np.where(k)[0][k.sum()//2]; d.text((X(s_[j])+4,Y(l_[j])),lab,fill=(255,140,0,255),font_size=16)
    for r in SR:
        if tr.query(r['p'])[0].min()>H+5: continue
        p=r['p']; t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; N=np.c_[-t[:,1],t[:,0]]; w=(r['ws'] if 'ws' in r else np.full(len(p),r['w']))[:,None]/2; poly(p+N*w,(255,140,0,255)); poly(p-N*w,(255,140,0,255),2,str(r['id'])+(' grav' if r['grav'] else ''))
    for k,mp,t,_,_ in AREAS: poly(mp.vertices,(0,255,255,255),3)
    for k,v,w in RD.get('LINES'): poly(resample(slp(v),.5),(255,255,255,255),2)
    OUT+=[np.asarray(im),np.zeros((8,ROW*Z,3),'u1')]
A=np.vstack(OUT); Image.fromarray(A).save(o,quality=88); print(o,A.shape)

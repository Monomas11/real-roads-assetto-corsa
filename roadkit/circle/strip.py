# strip.py km0 km1 [half width m] : aerial photo straightened along the road, left = left, with metres, houses (numbers = data/osm order) and streams -> data/strip.png
import sys; sys.path.insert(0,'circle'); from world import *; from PIL import ImageDraw; import json; from tm3794 import tm
a,b=[int(float(x)*1000) for x in sys.argv[1:3]]; H=float(sys.argv[3]) if len(sys.argv)>3 else 60; W=1000; k=2*H/250; L=int(1000*k); O=[]
osm=json.load(open('data/osm.json')); B=[]
for i,o in enumerate(osm):
    if o['type']=='way' and 'geometry' in o:
        t=o.get('tags',{}); c='b' if 'building' in t else 'w' if 'waterway' in t else 'r' if 'highway' in t else None
        if c: g=np.array([(p['lat'],p['lon']) for p in o['geometry']]); q=d2w(np.c_[tm(g[:,0],g[:,1])]); B.append((c,i,q))
for s0 in range(a,b,L):
    x=(np.arange(250)+.5)*k-H; y=s0+L-(np.arange(1000)+.5)*L/1000; Y,X=np.meshgrid(y,x,indexing='ij'); S=photo(w2d(at(Y.ravel(),X.ravel()))).reshape(1000,250,3); im=Image.fromarray(np.clip(S*1.15,0,255).astype('u1')).resize((500,2000)); d=ImageDraw.Draw(im)
    f=lambda s,l:(float((l+H)/k*2),float((s0+L-s)/L*2000))
    for c,i,q in B:
        q=q if c=='b' else resample(q,2.); s,l,dd=proj(q,8); m=(dd<H*1.2)&(s>s0-20)&(s<s0+L+20)
        if not m.any(): continue
        if c=='b': d.line([f(*v) for v in zip(s,l)],fill=(255,230,0)); d.text(f(s.mean()+3,l.mean()-3),str(i),fill=(255,60,60))
        elif c=='w': d.point([f(*v) for v in zip(s[m],l[m])],fill=(0,200,255))
    for s in range(s0-s0%50+50,s0+L,50): d.line([f(s,-H),f(s,-H+4)],fill=(255,255,255)); d.text((8,f(s,0)[1]-6),str(s),fill=(255,255,255))
    O.append(np.asarray(im))
Image.fromarray(np.hstack(O)).save(sys.argv[4] if len(sys.argv)>4 else 'data/strip.png'); print(len(O),'columns of',L,'m')

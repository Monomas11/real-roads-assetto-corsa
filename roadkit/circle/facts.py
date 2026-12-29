# facts.py : SEC=name ; everything the map data knows about a section -> out/sec/NAME/facts.txt, strip.jpg (straightened aerial photo) and views.json (Street View links, forward and back)
import sys,json; sys.path.insert(0,'circle'); from world import *; from sections import *; from tm3794 import tm; from views import url
osm=json.load(open('data/osm.json')); O=[]; w=open(OUT+'facts.txt','w',encoding='utf-8')
def P(*a): print(*a,file=w)
def g(o): z=o.get('geometry') or ([dict(lat=o['lat'],lon=o['lon'])] if 'lat' in o else []); a=np.array([(v['lat'],v['lon']) for v in z]); return d2w(np.c_[tm(a[:,0],a[:,1])]) if len(a) else None
P('section',NAME,S0,S1,'| s = loop metre, l = metres from the middle (right +), asphalt edges lo/hi, names from OpenStreetMap')
P('\nROAD every 100 m: s, left edge, right edge, height, slope %, bridge')
for s in range(S0,S1,100): P(s,'%.1f %.1f h%.0f %+.1f%s'%(lo[s],hi[s],RY[s],100*(RY[min(n-1,s+20)]-RY[max(0,s-20)])/40,' BRIDGE' if BR[s] else ''))
B=[]; R=[]; X=[]
for o in osm:
    t=o.get('tags') or {}; q=g(o)
    if q is None or not t: continue
    d,j=tr.query(q); 
    if d.min()>70: continue
    c=q.mean(0); s,l,dd=proj(q,8); i=int(np.argmin(d)); near=j[i]
    if not S0<=near<S1: continue
    nm=' '.join(str(t[k]) for k in('name','ref','operator') if k in t); ex={k:v for k,v in t.items() if k in('amenity','shop','building:levels','roof:shape','roof:colour','height','addr:housenumber','bridge','tunnel','surface','layer','barrier','man_made','historic','leisure','natural','waterway','landuse','crossing','shelter','lit','direction')}
    if 'building' in t and len(q)>3:
        e=q-c; u,sv,v=np.linalg.svd(e,full_matrices=False); z=e@v.T; B.append((int(s.min()),'%d-%d'%(s.min(),s.max()),'l %.1f..%.1f'%(l.min(),l.max()),'%.0fx%.0f m'%tuple(np.ptp(z,axis=0)),t['building'],'id',o['id'],nm,ex))
    elif 'highway' in t and o['type']=='way':
        if (dd<4).mean()>.5: continue
        R.append((int(near),t['highway'],'side','R' if l[int(np.argmax(dd))]>0 else 'L','nearest %.0f m'%d.min(),nm,ex,'crosses the road' if l.min()<-8 and l.max()>8 and d.min()<4 else ''))
    else: X.append((int(near),'l %.1f'%l[i],t.get('highway') or '',nm,ex))
for h,Z in(('BUILDINGS within 70 m (generic look is made automatically; describe the ones Street View shows)',B),('SIDE ROADS, tracks, paths',R),('OTHER: crossings, bus stops, stop signs, water, fences ..',X)):
    P('\n'+h); [P(*z) for z in sorted(Z,key=lambda z:z[0])]
V_=[dict(s=s,back=b,url=url(s,180 if b else 0,0,80)) for b,st,of in((0,80,0),(1,160,80)) for s in range(S0+of,S1,st)]; json.dump(V_,open(OUT+'views.json','w'),indent=0); w.close(); print(NAME,'buildings',len(B),'side ways',len(R),'other',len(X),'views',len(V_))

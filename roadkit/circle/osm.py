# osm.py : OpenStreetMap things beside the route (small map boxes, filtered here) -> data/osm.json ; prints bridges, tunnels, roundabouts on the route
import os,json,sys,urllib.request,time,xml.etree.ElementTree as ET,concurrent.futures as cf,numpy as np; sys.path.insert(0,'scripts'); from tm3794 import tm; from scipy.spatial import cKDTree
G=np.array(json.load(open('data/osrm.json'))['routes'][0]['geometry']['coordinates']); e=np.c_[tm(G[:,1],G[:,0])]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))]; u=np.arange(0,d[-1]); T=cKDTree(np.c_[np.interp(u,d,e[:,0]),np.interp(u,d,e[:,1])]); El={}; os.makedirs('data/osm',exist_ok=True)
DX,DY=.02,.014; v=np.arange(0,d[-1],20); x,y=np.interp(v,d,G[:,0]),np.interp(v,d,G[:,1])
B=sorted({(int((p+i)//DX),int((q+j)//DY)) for p,q in zip(x,y) for i in(-.002,0,.002) for j in(-.0014,0,.0014)})
def box(b):      # one small rectangle from the OpenStreetMap server, kept on disk
    f='data/osm/%d_%d.xml'%b; u='https://api.openstreetmap.org/api/0.6/map?bbox=%.4f,%.4f,%.4f,%.4f'%(b[0]*DX,b[1]*DY,(b[0]+1)*DX,(b[1]+1)*DY); err=''
    for t in range(6):
        if os.path.exists(f): return b,'ok'
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'generic-map-reader/1.0'}),timeout=40).read(); ET.fromstring(r); open(f,'wb').write(r); time.sleep(.5)
        except Exception as z: err=str(z)[:80]; time.sleep(8)
    return b,'FAILED '+err
with cf.ThreadPoolExecutor(2) as ex: R=list(ex.map(box,B))
bad=[r for r in R if r[1]!='ok']; print(len(B),'boxes, failed',bad)
if bad: sys.exit(1)
N={}; W={}
for b in B:
    t=ET.parse('data/osm/%d_%d.xml'%b)
    for n in t.iter('node'): N[n.get('id')]=(float(n.get('lat')),float(n.get('lon')),{q.get('k'):q.get('v') for q in n.findall('tag')})
    for w in t.iter('way'): W[w.get('id')]=({q.get('k'):q.get('v') for q in w.findall('tag')},[q.get('ref') for q in w.findall('nd')])
ids=list(N); P=np.array([N[i][:2] for i in ids]); DN=dict(zip(ids,T.query(np.c_[tm(P[:,0],P[:,1])],workers=4)[0]))
for i in ids:
    if N[i][2].get('highway') in('bus_stop','crossing','give_way','stop') and DN[i]<12: El['n'+i]=dict(type='node',id=int(i),lat=N[i][0],lon=N[i][1],tags=N[i][2])
for w,(t,r) in W.items():
    r=[i for i in r if i in N]; k=90 if 'highway' in t else 25 if 'barrier' in t else 150 if 'building' in t or 'waterway' in t or t.get('natural')=='water' else 0
    if k and len(r)>1 and min(DN[i] for i in r)<k: El['w'+w]=dict(type='way',id=int(w),nodes=[int(i) for i in r],tags=t,geometry=[dict(lat=N[i][0],lon=N[i][1]) for i in r])
json.dump(list(El.values()),open('data/osm.json','w'))
n=lambda k:sum(k in o.get('tags',{}) for o in El.values()); print('highways',n('highway'),'buildings',n('building'),'waterways',n('waterway'),'barriers',n('barrier'))
Z=[]
for o in El.values():
    t=o.get('tags',{})
    if o['type']=='way' and 'highway' in t and ('bridge' in t or 'tunnel' in t or t.get('junction')=='roundabout'):
        g=np.array([(p['lat'],p['lon']) for p in o['geometry']]); p=np.c_[tm(g[:,0],g[:,1])]; D,i=T.query(p)
        if np.median(D)<4: Z.append((i.min()/1000,i.max()/1000,round(float(np.hypot(*np.diff(p,axis=0).T).sum())),{k:t[k] for k in('ref','bridge','tunnel','junction','layer') if k in t}))
for z in sorted(Z,key=lambda z:z[0]): print('km %.2f-%.2f length %d'%z[:3],z[3])

# findtiles.py : which server folder (block) holds each 1 km height tile -> data/dem_index.json
import json,urllib.request; import concurrent.futures as cf
T=[tuple(t) for t in json.load(open('data/tiles.json'))['dem']]
def head(b,t):
    try: r=urllib.request.urlopen(urllib.request.Request('http://gis.arso.gov.si/lidar/dmr1/b_%02d/D96TM/TM1_%d_%d.txt'%(b,*t),method='HEAD',headers={'User-Agent':'generic-map-reader/1.0'}),timeout=15); return int(r.headers.get('Content-Length') or 0)
    except Exception: return None
F={}; order=[32]+[b for b in range(10,38) if b!=32]
def one(t):
    for b in list(order):
        r=head(b,t)
        if r:
            if order[0]!=b and b in order[4:]: order.remove(b); order.insert(1,b)
            return t,b,r
    return t,None,0
with cf.ThreadPoolExecutor(6) as ex:
    for t,b,r in ex.map(one,T): F['%d_%d'%t]=[b,r]
json.dump(F,open('data/dem_index.json','w')); import collections; print(collections.Counter(v[0] for v in F.values()),'MB',sum(v[1] for v in F.values())/1e6,'missing',[k for k,v in F.items() if not v[0]])

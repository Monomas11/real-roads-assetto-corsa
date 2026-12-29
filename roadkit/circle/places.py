# places.py : towns, villages and hamlets around the road (OpenStreetMap, names for the teleport places) -> data/places.json.  Server down: the names from the small map boxes and the two ends of the road
import sys,json,glob,urllib.request,urllib.parse,xml.etree.ElementTree as ET
def main():
    R=json.load(open('road.json',encoding='utf-8')); (a,b),(c,d)=R['box']; P={}; K=('town','village','hamlet','suburb')
    for u in('https://overpass-api.de/api/interpreter','https://overpass.kumi.systems/api/interpreter'):
        try:
            q='[out:json][timeout:20];node[place~"^(town|village|hamlet|suburb)$"][name](%f,%f,%f,%f);out;'%(a-.04,b-.06,c+.04,d+.06); r=json.load(urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'generic-map-reader/1.0'}),timeout=25))
            P={e['id']:dict(n=e['tags']['name'],p=e['tags']['place'],lat=e['lat'],lon=e['lon']) for e in r['elements']}; break
        except Exception as z: print('map server',u,str(z)[:80])
    for f in glob.glob('data/osm/*.xml'):
        for n in ET.parse(f).iter('node'):
            t={x.get('k'):x.get('v') for x in n.findall('tag')}
            if t.get('place') in K and 'name' in t: P[int(n.get('id'))]=dict(n=t['name'],p=t['place'],lat=float(n.get('lat')),lon=float(n.get('lon')))
    G=json.load(open('data/osrm.json'))['routes'][0]['geometry']['coordinates']; L=list(P.values()) or [dict(n=R[k],p='village',lat=g[1],lon=g[0]) for k,g in(('from',G[0]),('to',G[-1]))]
    json.dump(L,open('data/places.json','w',encoding='utf-8'),ensure_ascii=False,indent=0); print(len(L),'places',[x['n'] for x in L][:30])
sys.stdout.reconfigure(encoding="utf-8"); main()

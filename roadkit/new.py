# new.py NAME "Title" FROM TO [VIA ..] : makes the folder ../road_NAME for a new road, ready for circle/prep.sh.  Give the points in driving order as "lat,lon" or as a place name ("Predmeja, Slovenia"; a village name can mean its school or church, coordinates of the junction are safer).
#   --near  only shows the route (road numbers, length, place names) and writes nothing: check first that it is the road that was meant
# Needs: this repository, the building kit (python roadkit/getkit.py), Assetto Corsa for the game tests
import sys,os,json,re,shutil,subprocess,urllib.request,urllib.parse,datetime
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/'); REPO=os.path.dirname(HERE); sys.path.insert(0,REPO+'/scripts'); UA={'User-Agent':'generic-map-reader/1.0'}
def get(u): return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60))
def point(t):
    m=re.fullmatch(r'\s*(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)\s*',t)
    if m: return float(m[1]),float(m[2]),t
    r=get('https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode(dict(q=t,format='json',limit=1,countrycodes='si'))); assert r,'place not found: '+t; return float(r[0]['lat']),float(r[0]['lon']),r[0]['display_name']
def main():
    import numpy as np; from tm3794 import tm
    look='--near' in sys.argv; A=[a for a in sys.argv[1:] if a!='--near']; name,title=A[0],A[1]; P=[point(a) for a in A[2:]]; assert re.fullmatch('[a-z0-9_]+',name),'NAME: small letters, digits, _'; assert len(P)>1; W=os.path.dirname(REPO)+'/road_'+name
    for p in P: print('point %.5f,%.5f  %s'%p)
    q=get('https://router.project-osrm.org/route/v1/driving/'+';'.join('%f,%f'%(p[1],p[0]) for p in P)+'?overview=full&geometries=geojson&steps=true&continue_straight=true'); r=q['routes'][0]; km=0; L=[]
    for l in r['legs']:
        for s in l['steps']:
            k=' '.join(x for x in(s.get('ref',''),s.get('name','')) if x) or '(no name)'
            if L and L[-1][0]==k: L[-1][1]+=s['distance']
            else: L.append([k,s['distance']])
    print('route:',' > '.join('%s %.1f km'%(k,d/1000) for k,d in L if d>30))
    G=np.array(r['geometry']['coordinates']); R=np.c_[tm(G[:,1],G[:,0])]; keep=[]; seen={}      # there-and-back pieces at a via point beside the road are taken out
    for x in R:
        k=(round(x[0],1),round(x[1],1))
        if k in seen: del keep[seen[k]+1:]; seen={a:b for a,b in seen.items() if b<=seen[k]}; continue
        seen[k]=len(keep); keep.append(x)
    R=np.array(keep); d=np.diff(R,axis=0); s=np.r_[0,np.cumsum(np.hypot(*d.T))]; h=np.degrees(abs((np.diff(np.arctan2(d[:,1],d[:,0]))+np.pi)%(2*np.pi)-np.pi)); print('length %.2f km'%(s[-1]/1000),'| corners over 60 degrees at km (hairpin, junction, or a wrong turn):',[(round(float(s[i+1])/1000,2),int(h[i])) for i in np.where(h>60)[0]])
    la,lo=np.full(len(R),46.),np.full(len(R),14.5)
    for _ in range(9): e,n=tm(la,lo); la=la+(R[:,1]-n)/111150; lo=lo+(R[:,0]-e)/77300
    assert 45.35<la.min() and la.max()<46.95 and 13.3<lo.min() and lo.max()<16.7,'outside Slovenia: the height, photo and forest sources only cover Slovenia, see docs/02_HANDBOOK.md "Other countries"'
    if np.hypot(*(R[0]-R[-1]))<60: print('NOTE: the ends meet (a loop). This kit builds it as an open road with a barrier at both ends; docs/04_LOOPS_AND_JOINS.md tells how to close it')
    if look: return
    assert not os.path.exists(W),W+' exists already'; K=REPO+'/buildkit/materials/'; assert os.path.exists(K+'idrija_main.kn5'),'building kit missing: '+K+' ; run python roadkit/getkit.py in the repository'
    for x in('data/osm','dem','ortho','out/log','out/sec','out/track','survey','kit','scratchpad'): os.makedirs(W+'/'+x)
    shutil.copytree(HERE+'/circle',W+'/circle',ignore=shutil.ignore_patterns('__pycache__')); shutil.copytree(REPO+'/scripts',W+'/scripts',ignore=shutil.ignore_patterns('__pycache__')); shutil.copytree(REPO+'/shotapp',W+'/shotapp'); shutil.copytree(HERE+'/survey',W+'/survey',dirs_exist_ok=True); shutil.copytree(HERE+'/examples',W+'/examples')
    [shutil.copyfile(REPO+'/buildkit/'+os.path.basename(f),W+'/'+f) for f in('scripts/rr4.dll','data/v33_ground_look.pkl')]      # both come with the building kit
    n=0
    for f in sorted(os.listdir(K)):      # the kit files are only linked, they take no space; the parked game cars stay out
        if f.endswith('.kn5') and 'cars' not in f and not f.startswith('start_'):
            try: os.link(K+f,W+'/kit/v33_'+f)
            except OSError: shutil.copyfile(K+f,W+'/kit/v33_'+f)
            n+=1
    shutil.copytree(HERE+'/kit/extension',W+'/kit/extension'); shutil.copytree(REPO+'/buildkit/sounds',W+'/kit/extension/sounds'); shutil.copyfile(HERE+'/kit/surfaces.ini',W+'/kit/surfaces.ini'); [shutil.copyfile(HERE+'/kit/scratchpad/'+f,W+'/scratchpad/'+f) for f in os.listdir(HERE+'/kit/scratchpad')]; shutil.copyfile(HERE+'/kit/railtpl.pkl',W+'/data/railtpl.pkl'); shutil.copyfile(REPO+'/requirements.txt',W+'/requirements.txt')
    lj=next((p for p in(REPO+'/local.json',REPO+'/local.example.json') if os.path.exists(p))); shutil.copyfile(lj,W+'/local.json'); ac=json.load(open(lj))['ac']; os.path.isdir(ac+'/content/tracks') or print('NOTE: Assetto Corsa not found at',ac,'- correct local.json')
    O=(R.min(0)+R.max(0))/2; np.savez(W+'/scratchpad/reg.npz',p=np.array([0.,0.,0.,1.]),O=np.round(O)); np.save(W+'/data/route0.npy',R); json.dump({'routes':[{'geometry':{'coordinates':np.c_[lo,la].tolist()}}]},open(W+'/data/osrm.json','w'))
    v=np.arange(0,s[-1],20); Q=np.c_[np.interp(v,s,R[:,0]),np.interp(v,s,R[:,1])]; f=lambda w,S:sorted({(int((p[0]+a)//S),int((p[1]+b)//S)) for p in Q for a in(-w,0,w) for b in(-w,0,w)}); T=dict(dem=f(300,1000),photo=f(60,500)); json.dump(T,open(W+'/data/tiles.json','w'))
    a,b=[p.split(',')[0].strip() if not re.match(r'-?\d',p) else x for p,x in((P[0][2],'start'),(P[-1][2],'end'))]; sid=lambda t,z:re.sub('[^a-z0-9]','',t.lower().translate(str.maketrans('čšžćđ','cszcd')))[:12] or z; ia,ib=sid(a,'a'),sid(b,'b'); ib=ib if ib!=ia else ib+'2'
    road=dict(name=name,title=title,track=name,version='1.0',year=datetime.date.today().year,about='%.1f km of real road in Slovenia, built from official LiDAR data and compared with the real road. Side roads, bus stops and petrol stations are drivable. 24 places, made for online free drive.'%(s[-1]/1000),author='')
    road.update({'from':a,'to':b,'y0':None,'centre':[round(float(la.mean()),4),round(float(lo.mean()),4)],'box':[[float(la.min()),float(lo.min())],[float(la.max()),float(lo.max())]],'starts':[dict(id=ia,name=a,s=160,dir=1,text='Start in %s.'%a),dict(id=ib,name=b,s=-160,dir=-1,text='Start in %s.'%b)]}); json.dump(road,open(W+'/road.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
    print('folder',W,'| kit files',n,'| height tiles',len(T['dem']),'about %.1f GB'%(len(T['dem'])*.03),'| photo tiles',len(T['photo'])); print('next: correct names and starts in road.json, then  bash circle/prep.sh  in that folder')
sys.stdout.reconfigure(encoding="utf-8"); main()

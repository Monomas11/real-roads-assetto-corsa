# jn.py : every side road that meets loop km 0-36.3: place, side, angle, width, surface, map class, and a view point 12 m into it -> data/junctions.json
import sys,json; sys.path.insert(0,'circle'); from world import *; from tm3794 import tm; from scipy.optimize import fsolve
def ll(p): e=w2d(np.atleast_2d(p))[0]; return fsolve(lambda v:np.array(tm(np.array([v[0]]),np.array([v[1]]))).ravel()-e,[46.05,14.02])
O=[]
for e in json.load(open('data/osm.json',encoding='utf-8')):
    t=e.get('tags',{})
    if 'highway' in t and 'geometry' in e: O.append((d2w(np.array([tm(p['lat'],p['lon']) for p in e['geometry']],float)),t))
OP=np.vstack([o[0] for o in O]); OI=np.concatenate([[i]*len(o[0]) for i,o in enumerate(O)]); OT=cKDTree(OP); R=[]
for i,o in enumerate(SR):
    p=np.asarray(o['p'],float); s,l,d=proj(p,2); a=it(lo,s); b=it(hi,s); f=np.maximum(a-l,l-b)
    for e,q in((0,1),(-1,-1)):
        if f[e]>3.5 or not(5<s[e]<36300) or len(p)<4: continue
        r=p[::q]; dd=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; s2,l2,_=proj(r,2); g=np.maximum(it(lo,s2)-l2,l2-it(hi,s2)); k=np.argmax(g>4)
        if g.max()<=4: continue
        sd=1 if l2[k]>0 else -1; at_=lambda x:np.array([np.interp(x,dd,r[:,0]),np.interp(x,dd,r[:,1])]); v=at_(dd[k]+8)-at_(dd[k]); T=XP[min(n-1,int(s2[k])+2)]-XP[int(s2[k])]; an=np.degrees(np.arccos(np.clip(abs(v@T)/(np.linalg.norm(v)*np.linalg.norm(T)+1e-9),0,1))); t=O[OI[OT.query(at_(dd[k]+6))[1]]][1]; y=(dem(w2d(np.array([at_(dd[k]+x) for x in(0,10,20)])))-Y0)-roady(s2[k:k+1],l2[k:k+1])[0]
        R.append(dict(i=i,s=round(float(s2[k]),1),side=sd,w=float(o['w']),grav=bool(o['grav']),ang=round(float(an)),hw=t.get('highway'),sf=t.get('surface',''),name=t.get('name',''),dy=[round(float(z),1) for z in y],ll=[round(float(z),6) for z in ll(at_(0))],L=round(float(dd[-1])),h=round(float(np.degrees(np.arctan2(*(w2d(at_(dd[k]+10)[None])-w2d(at_(dd[k])[None]))[0]))%360))))
R.sort(key=lambda r:(r['s'])); U=[]
for r in R:
    if not any(abs(r['s']-u['s'])<5 and r['side']==u['side'] for u in U): U.append(r)
json.dump(U,open('data/junctions.json','w')); print(len(R),len(U))
from collections import Counter
print(Counter(r['hw'] for r in U)); print(Counter((r['hw'],r['w'],r['grav']) for r in U).most_common(14)); [print(r['s'],'LR'[r['side']>0],r['hw'],r['w'],'grav' if r['grav'] else '',r['sf'],r['ang'],r['dy'],r['name'],r['ll'],r['h']) for r in U if r['hw'] not in('service','track','footway','path','steps')]

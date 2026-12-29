# life.py : sounds of streams, forest and villages, chimney smoke, bells, cows and morning mist: fills the place tables of kit/extension/road_*.lua -> out/track/extension/.  Run after publish.sh
import sys,re,json,glob,os; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk; from tm3794 import tm; from matplotlib.path import Path
E='out/track/extension/'; V='kit/extension/'; r=np.random.default_rng(5)
os.makedirs(E,exist_ok=True)
Z=[np.load(f) for f in sorted(glob.glob('out/sec/c*/zgs.npz'))]; lo_=np.min([z['org'][:2] for z in Z],0); hi_=np.max([z['org'][:2]+np.array(z['id'].shape[::-1])*5 for z in Z],0); I_=np.zeros(((hi_-lo_)/5).round().astype(int)[::-1]+1,'u2')      # forest map of the road, put together from its sections
for z in Z: a,b_=((z['org'][:2]-lo_)/5).round().astype(int); h,w=z['id'].shape; I_[b_:b_+h,a:a+w]=np.maximum(I_[b_:b_+h,a:a+w],z['id'])
H=lambda q:np.asarray(dem(w2d(np.atleast_2d(q).astype(float)))-Y0,float)
ZI,ZO=I_,[*lo_,5.]
def wood(q): e=w2d(np.atleast_2d(q)); j=((e[:,0]-ZO[0])/ZO[2]).astype(int); i=((e[:,1]-ZO[1])/ZO[2]).astype(int); ok=(j>=0)&(i>=0)&(j<ZI.shape[1])&(i<ZI.shape[0]); o=np.zeros(len(e)); o[ok]=ZI[i[ok],j[ok]]>0; return o
osm=json.load(open('data/osm.json',encoding='utf-8')); geo=lambda w:d2w(np.array([tm(p['lat'],p['lon']) for p in w['geometry']],float))
def thin(q,d):      # keeps places at least d apart, in order
    k=[]; q=np.asarray(q,float)
    for i,p in enumerate(q):
        if not k or np.hypot(*(q[k][:,[0,1]]-p[:2]).T).min()>=d: k.append(i)
    return np.array(k,int)
# stream: every river and brook within 130 m
S=[]
for w in osm:
    t=w.get('tags',{})
    if t.get('waterway') not in('river','stream') or 'geometry' not in w or t.get('tunnel'): continue
    p=geo(w); L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.arange(0,L[-1],32.); q=np.c_[np.interp(u,L,p[:,0]),np.interp(u,L,p[:,1])]; q=q[tr.query(q,distance_upper_bound=130)[0]<130]; S+=q.tolist()
S=np.array(S).reshape(-1,2); y=H(S); S=np.c_[S,y][np.isfinite(y)]; S=S[thin(S,24.)] if len(S) else S
# forest: share of wood 8-55 m beside the road, every 60 m
s=np.arange(0,n-1,60.); F=np.c_[at(s,0*s),np.mean([wood(at(s,0*s+l)) for l in(-55,-40,-25,-14,-8,8,14,25,40,55)],0)]
# villages: houses within 120 m
B=[dict(q=geo(w).tolist()) for w in osm if w['type']=='way' and 'building' in w.get('tags',{}) and len(w.get('geometry',[]))>3]; C=np.array([np.mean(b['q'],0) for b in B]).reshape(-1,2); ar=np.array([abs(np.dot(*(lambda p:(p[:,0],np.roll(p[:,1],-1)))(np.array(b['q'])-np.mean(b['q'],0)))-np.dot(*(lambda p:(np.roll(p[:,0],-1),p[:,1]))(np.array(b['q'])-np.mean(b['q'],0))))/2 for b in B]); kt=cKDTree(np.vstack([C[ar>45],[[1e7,1e7]]])); s=np.arange(0,n-1,120.); q=at(s,0*s); c=np.array([len(k) for k in kt.query_ball_point(q,120)]); m=c>=4; G=np.c_[q,np.clip(c/18.,.25,1)][m]
# chimneys: highest corner of every house of 60-420 m2 near the road, taken from the built files
P=[]
for f in glob.glob('out/track/c*_houses.kn5')+glob.glob('out/track/c*_near.kn5'):
    for o,_,_ in walk(read(f,False).root):
        if o.type==2 and len(o.v): P.append(o.v[:,:3].astype(np.float32))
P=np.vstack(P or [np.zeros((1,3),'f4')]); tp=cKDTree(P[:,[0,2]]); K=[]
for b,c_,a in zip(B,C,ar):
    if not 60<a<420 or tr.query(c_)[0]>260: continue
    p=np.array(b['q'],float); k=np.array(tp.query_ball_point(c_,np.hypot(*(p-c_).T).max()+.5),int)
    if len(k)<20: continue
    k=k[Path(p).contains_points(P[k][:,[0,2]])]; yg=H(c_)[0]
    if len(k)<4 or not np.isfinite(yg): continue
    t=P[k[P[k][:,1].argmax()]]
    if 3.5<t[1]-yg<16: K.append([t[0],t[1]+.1,t[2]])
K=np.array(K)
# church bells, cows on open meadows away from houses
R=[]
for w in osm:
    t=w.get('tags',{})
    if (t.get('building') in('church','chapel') or t.get('amenity')=='place_of_worship'):
        p=geo(w).mean(0) if 'geometry' in w else d2w(np.array([tm(w['lat'],w['lon'])],float))[0] if 'lat' in w else None
        if p is not None and tr.query(p)[0]<700 and t.get('building')!='chapel': R.append(p)
R=np.array(R).reshape(-1,2); R=R[thin(R,350.)] if len(R) else R
s=r.uniform(0,n-1,6000); q=at(s,r.choice([-1,1],6000)*r.uniform(55,190,6000)); q=q[wood(q)<1]; a=np.linspace(0,2*np.pi,13)[:-1]; ring=np.array([[np.cos(x)*d,np.sin(x)*d] for d in(25,50) for x in a]); op=np.mean([wood(q+o) for o in ring],0); hs=np.array([H(q+o*1.) for o in ring[::3]]); m=(op<.05)&(np.ptp(hs,0)<16)&(kt.query(q)[0]>95)&(tr.query(q)[0]>45); W=q[m]; W=W[thin(W,2300.)]
# mist: open low ground, at least 14 m under its surroundings
g=[]; 
for l in range(-420,421,70): s=np.arange(35,n-1,90.); g.append(at(s,0*s+l))
g=np.vstack(g); g=g[wood(g)<1]; y=H(g); hr=np.nanmean([H(g+np.array([np.cos(x),np.sin(x)])*430) for x in a[::2]],0); lo8=np.nanmean([H(g+np.array([np.cos(x),np.sin(x)])*110) for x in a[::2]],0); de=hr-y; m=np.isfinite(y)&np.isfinite(hr)&(de>14)&(y<lo8+2.5); g,y,de=g[m],y[m],de[m]; o=np.argsort(-de); k=o[thin(g[o],115.)]; k=k[:1100]; M=np.c_[g[k][:,0],y[k]-.4,g[k][:,1],np.clip(.45+de[k]/90,.5,1),r.uniform(75,150,len(k)),r.uniform(8,15,len(k))]
def add(f,nm,A,fm):      # the table gets this road's places and nothing else
    p=E+f+'.new'; s=open(p if os.path.exists(p) else V+f,encoding='utf-8').read(); m=re.search(r'(local %s = \{)([^{}]*)\}'%nm,s); assert m,nm; A=np.asarray(A,float).reshape(-1,len(fm)); A=A[np.isfinite(A).all(1)]; t=', '.join(', '.join(q%v for q,v in zip(fm,a)) for a in A); open(p,'w',encoding='utf-8',newline='').write(s[:m.start(2)]+' '+t+' '+s[m.end(2):]); print('%-10s %d places'%(nm,len(A)))
for f in glob.glob(E+'*.new'): os.remove(f)
add('road_sounds.lua','gallery',[],('%.0f',)*3); add('road_sounds.lua','stream',S,('%.0f',)*3); add('road_sounds.lua','forest',F,('%.0f','%.0f','%.2f')); add('road_sounds.lua','village',G,('%.0f','%.0f','%.2f'))
add('road_life.lua','chimneys',K,('%.1f',)*3); add('road_life.lua','herds',W,('%.0f',)*2); add('road_life.lua','churches',R,('%.0f',)*2); add('road_mist.lua','banks',M,('%.0f','%.1f','%.0f','%.2f','%.0f','%.1f'))
for f in glob.glob(E+'*.new'): os.replace(f,f[:-4])

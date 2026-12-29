# jfix.py : corrections of the side roads of km 0-36.3 -> data/jfix.json (read by world.py).  Bridges level, no mouth steeper than the ground allows, widths from data/jn_notes.json when seen
import sys,json,os; sys.path.insert(0,'circle')
if os.path.exists('data/jfix.json'): os.remove('data/jfix.json')
from world import *; import world as W
J=json.load(open('data/junctions.json')); V=json.load(open('data/jn_views.json')); N={x['n']:x for x in json.load(open('data/jn_notes.json'))} if os.path.exists('data/jn_notes.json') else {}; num=lambda v:float(v) if isinstance(v,(int,float)) else None
NOTE={(v['km'],v['side']):N.get(v['n'],{}) for v in V}; LEVEL=[(90.8,-1),(4548.7,1),(8687.6,-1),(17543.8,-1),(17737.0,-1)]+[(r['s'],r['side']) for r in J if 9770<r['s']<9776]
F={}; say=[]; moved=[]
CLOSE={(3.626,1),(9.089,1),(10.417,-1),(10.52,1),(11.493,1),(16.76,1),(25.053,1),(26.59,1),(26.801,-1),(27.078,1),(31.274,-1)}      # Street View: wall, barrier or bank without an opening
SHIFT={(5.267,-1):-25,(13.753,1):-20,(17.604,1):-17,(22.003,1):10,(23.971,1):12,(24.043,1):12,(26.205,1):-15,(26.601,-1):12,(26.617,-1):12,(27.375,1):-15,(35.889,-1):-12}      # lane runs beside the road first; metres to the real mouth (first three seen, others E)
def shift(p,end,s0,g_,ds):      # keep the lane where it is 5 m or more off the asphalt, lead it along the road and turn it in at the real mouth
    q=p if end==0 else p[::-1]; q=np.vstack([np.c_[np.linspace(a[0],b[0],max(2,int(np.hypot(*(b-a))/2)+1))[:-1],np.linspace(a[1],b[1],max(2,int(np.hypot(*(b-a))/2)+1))[:-1]] for a,b in zip(q,q[1:])]+[q[-1:]]); s,l,_=proj(q,1); g=np.where(l<0,it(lo,s)-l,l-it(hi,s)); far=np.where(g>5.)[0]
    if not len(far): return None
    k=far[0]; s1=s0+ds; e=lambda x:g_*(float(abs(it(hi if g_>0 else lo,[x])[0])))
    x=np.linspace(s1,s[k],max(3,int(abs(s[k]-s1)/3)+1)); o=np.interp(np.arange(len(x)),[0,1,2,len(x)-1],[-1.5,2.5,4.6,max(g[k],4.6)]) if len(x)>3 else np.array([-1.5,3.,g[k]]); new=at(x,np.array([e(v)+g_*w for v,w in zip(x,o)])); r=np.vstack([at([s1],[0.]),new[:-1],q[k:]]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; t=np.arange(0,L[-1],1.); r=np.vstack([np.c_[np.interp(t,L,r[:,0]),np.interp(t,L,r[:,1])],r[-1:]]); return (r if end==0 else r[::-1]).round(3).tolist()
for r in J:
    if r['s'] in(18157.2,18982.8): continue
    o=SR[r['i']]; p=np.asarray(o['p'],float); s,l,d=proj(p,2); g=np.maximum(it(lo,s)-l,l-it(hi,s)); end=0 if g[0]<g[-1] else -1; x=NOTE.get((round(r['s']/1000,3),'right' if r['side']>0 else 'left'),{}); f=dict(end=end,g=.16 if r['hw'] in('tertiary','primary','secondary','residential','unclassified') else .22)
    key=(round(r['s']/1000,3),r['side'])
    if any(abs(r['s']-a)<1 and r['side']==b for a,b in LEVEL) or (x.get('bridge') is True or str(x.get('bridge')).lower().startswith(('true','yes'))): f['level']=1
    if str(x.get('slope')).startswith('flat'): f['g']=.06
    elif str(x.get('slope')).startswith(('up','down','slight')): f['g']=min(f['g'],.14)
    if x.get('confidence')!='poor' and (r['s']>2010 or key==(1.375,1)) and x.get('seen') not in(None,'no'):
        w,wm=num(x.get('width_in')),num(x.get('width_mouth'))
        if w and r['s']<2010: w,wm=6.5,None
        if w: f['w']=round(float(np.clip(w,2.4,9.)),2)
        if wm: f['wm']=round(float(np.clip(wm*.8,f.get('w',o['w']),f.get('w',o['w'])+6)),2)
    L_=float(np.hypot(*np.diff(p,axis=0).T).sum()); sf=str(x.get('surface')).lower(); g_=True if sf.startswith(('gravel','grass','dirt','earth')) else False if sf.startswith(('asphalt','concrete','paving','paved')) else None
    if g_ is not None and x.get('confidence')=='good' and g_!=bool(o['grav']) and (L_<90 or 'inside' in str(x.get('seen'))): f['grav']=g_
    key=(round(r['s']/1000,3),r['side'])
    if key in SHIFT:
        z=shift(p,end,r['s'],r['side'],SHIFT[key]); moved.append((key,z is not None))
        if z: f['p']=z
    if key in CLOSE: f['none']=[r['s'],9.]; say.append(key)
    if r['i'] in F: F[r['i']].setdefault('more',[]).append(f); 'p' in f and F[r['i']].update(p=f['p']); continue
    F[r['i']]=f
json.dump(F,open('data/jfix.json','w')); print('mouth moved',moved); print('closed',say,'surface changed',sum('grav' in f for f in F.values())); print('corrected junctions',len(F),'level',sum('level' in f for f in F.values()),'with width',sum('w' in f for f in F.values()))

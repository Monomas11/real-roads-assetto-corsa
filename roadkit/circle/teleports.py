# teleports.py : teleport places along the road for a server -> out/server/csp_extra_options.ini, welcome.txt and data/teleports.json : every 1.5 km (every 750 m under 6 km) a spot named after the nearest village, 6 places each, beside the lane where there is free level ground, else in the lane.  Run again after every build
import sys,os,glob,json,struct,re; sys.path[:0]=['circle','scripts']; from concurrent.futures import ProcessPoolExecutor
import numpy as np; from scipy.spatial import cKDTree; from kn5full import read,walk
O='out/track/'; ROAD=json.load(open('road.json',encoding='utf-8')); CLOSED=bool(ROAD.get('closed')); FW=next(x['id'] for x in ROAD['starts'] if x['dir']>0); REACH,SLOTS=330,6
d=open(O+FW+'/ai/fast_lane.ai','rb').read(); m=struct.unpack_from('<i',d,4)[0]; L3=np.frombuffer(d,'<f4',m*5,16).reshape(m,5)[:,:3].astype(float)-[0,.35,0]; L2=L3[:,[0,2]].copy(); PART=np.zeros(m,int); LT=cKDTree(L2); LEN=m*2; STEP=1500 if LEN>6000 else 750
T_=np.roll(L2,-3,0)-np.roll(L2,3,0) if CLOSED else np.gradient(L2,axis=0); T_/=np.hypot(*T_.T)[:,None]; N_=np.c_[-T_[:,1],T_[:,0]]      # N_ = right hand side when x east, z south
C=np.arange(0,m,STEP//2) if CLOSED else np.linspace(110,m-111,max(2,int(round((m-220)*2/STEP))+1)).astype(int)      # an open road is closed off 40 m before its ends
in_=lambda i:CLOSED or 45<i<m-46
near=np.zeros(m,bool)
for c in C: near[np.arange(c-REACH//2-8,c+REACH//2+9)%m]=True
def load(f):      # triangles near the spots: ground one can drive on, and points of everything that stands
    G,B=[],[]
    try: K=read(f,False)
    except Exception as e: return f,None,None
    for o,M,_ in walk(K.root):
        if o.type!=2 or not len(o.i) or not getattr(o,'rend',1) and not re.match('1',o.name): continue
        t=(o.v[:,:3].astype(float)@M[:3,:3]+M[3,:3])[o.i.reshape(-1,3)]; c=t.mean(1); D,i=LT.query(c[:,[0,2]],distance_upper_bound=16,workers=1); ok=np.isfinite(D); ok[ok]&=near[i[ok]]
        if not ok.any(): continue
        t=t[ok]; i=i[ok]
        if re.match(r'\d+ROAD|\d+GRAVEL|\d+KERB|\d+PIT',o.name): G.append(t); continue
        if re.search('WIRE|DECAL|PATCH|LINES|PAINT|SPILL|EDGE|SHOULDER|LEAVES|CRACK|SHADOW|WEAR|^XR_|^\\d+GRASS|^\\d+ROCK|SKY|HILL',o.name.upper()): continue
        q=np.vstack([t.mean(1),t.reshape(-1,3)]); D,i=LT.query(q[:,[0,2]]); h=q[:,1]-L3[i,1]; q=q[(h>-3)&(h<6)]; B.append(np.unique(np.round(q,1),axis=0).astype('f4'))
    return f,(np.vstack(G).astype('f4') if G else None),(np.unique(np.vstack(B),axis=0) if B else None)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='again' and os.path.exists('out/tele_cache.npz'): z_=np.load('out/tele_cache.npz'); G,B=z_['G'].astype(float),z_['B'].astype(float)      # same built files as last time
    else:
        F=sorted(f for f in glob.glob(O+'*.kn5') if not re.search('start_|landmark|hills|_far|sky',f)); G,B=[],[]
        with ProcessPoolExecutor(12) as ex:
            for f,g,b in ex.map(load,F,chunksize=2):
                if g is None and b is None: continue
                if g is not None: G.append(g)
                if b is not None: B.append(b)
        G=np.vstack(G).astype(float); B=np.vstack(B).astype(float); nn=np.cross(G[:,1]-G[:,0],G[:,2]-G[:,0]); up=abs(nn[:,1])/np.maximum(np.linalg.norm(nn,axis=1),1e-9); G=G[up>.9]; print('files',len(F),'drivable triangles',len(G),'points of standing things',len(B))
        np.savez('out/tele_cache.npz',G=G.astype('f4'),B=B.astype('f4'))
    # height map of the drivable ground, 0.25 m cells, as a dictionary of cells
    e=np.linalg.norm(G-np.roll(G,1,1),axis=2).max(1); P=[]
    for lo,hi,k in((0,.5,1),(.5,1.5,6),(1.5,4,16),(4,12,48),(12,60,160)):
        g=G[(e>=lo)&(e<hi)]
        if len(g): u=np.array([(a/k,b/k) for a in range(k+1) for b in range(k+1-a)]) if k>1 else np.array([(1/3,1/3)]); [P.append((g[j:j+20000,None,0]*(1-u.sum(1))[None,:,None]+g[j:j+20000,None,1]*u[None,:,:1]+g[j:j+20000,None,2]*u[None,:,1:]).reshape(-1,3)) for j in range(0,len(g),20000)]
    P=np.vstack(P); key=lambda q:(np.floor(q[...,0]*4).astype(np.int64)+400000)*4000000+np.floor(q[...,-1]*4).astype(np.int64)+400000
    k=key(P); o=np.lexsort((P[:,1],k)); k,y=k[o],P[o,1]; last=np.r_[k[1:]!=k[:-1],True]; k,y=k[last],y[last]
    def hgt(q): j=np.minimum(np.searchsorted(k,key(q)),len(k)-1); return np.where(k[j]==key(q),y[j],np.nan)
    BT=cKDTree(B[:,[0,2]]); fx,fz=np.meshgrid(np.linspace(-2.5,2.5,9),np.linspace(-1.05,1.05,6),indexing='ij'); fx,fz=fx.ravel(),fz.ravel(); FA=np.linalg.lstsq(np.c_[fx,fz,np.ones(len(fx))],np.eye(len(fx)),rcond=None)[0]
    def fit(p,t):      # car standing at p looking along t: middle height, tilt, unevenness, or None
        n_=np.array([-t[1],t[0]]); q=p+fx[:,None]*t+fz[:,None]*n_; h=hgt(q)
        if np.isnan(h).sum()>4: return
        g=np.isfinite(h); a=np.linalg.lstsq(np.c_[fx,fz,np.ones(len(fx))][g],h[g],rcond=None)[0]; r=abs(np.c_[fx,fz,np.ones(len(fx))][g]@a-h[g]).max()
        if np.hypot(a[0],a[1])>.13 or r>.12: return
        j=BT.query_ball_point(p,3.4)
        if j: v=B[j]; w=v[:,[0,2]]-p; x,z=w@t,w@n_; hh=v[:,1]-(a[0]*x+a[1]*z+a[2]); 
        if j and ((abs(x)<2.75)&(abs(z)<1.25)&(hh>.12)&(hh<2.4)).any(): return
        return a[2],np.hypot(a[0],a[1]),r
    PL=json.load(open('data/places.json',encoding='utf-8')); import base; from tm3794 import tm
    pq=base.d2w(np.c_[tm(np.array([x['lat'] for x in PL],float),np.array([x['lon'] for x in PL],float))])
    asc=lambda s:s.translate(str.maketrans('čšžČŠŽćđ','cszCSZcd')); w8=dict(town=.45,village=.8,hamlet=1.,suburb=.8).get; out=[]
    big=[(x,q) for x,q in zip(PL,pq) if x['p'] in('town','village') and LT.query(q)[0]<700]; bi=sorted((LT.query(q)[1],asc(x['n'])) for x,q in big)
    asc_=lambda k:asc(ROAD[k]); toward=lambda i,sg:next((n_ for j,n_ in (bi+[(a+m,b) for a,b in bi] if CLOSED else bi) if j-i>350),asc_('to')) if sg>0 else next((n_ for j,n_ in ([(a-m,b) for a,b in bi]+bi if CLOSED else bi)[::-1] if i-j>350),asc_('from'))      # name of the next place in that direction
    CI=np.flatnonzero(PART==0); IC={int(i):j for j,i in enumerate(CI)}
    for c in C:
        near_=int(np.argmin([np.hypot(*(q-L2[c]))*w8(x['p'],1.6) for x,q in zip(PL,pq)])); nm=asc(PL[near_]['n']); got=[]
        for off in(1,0):      # first beside the lane, then in the lane
            for st in sorted(range(-(REACH//2),REACH//2+1,1),key=abs):
                if len(got)>=SLOTS: break
                i=(c+st)%m
                if not in_(c+st): continue
                for l in (list(np.arange(4.9,13,.6))+[-x for x in np.arange(4.9,13,.6)] if off else(1.6,-1.6)):
                    p=L2[i]+N_[i]*l; sg=1 if l>0 else -1
                    if any(np.hypot(*(p-g['p']))<(6.6 if off else 9.) for g in got): continue
                    if off and LT.query(p)[0]<4.7: continue
                    f=fit(p,T_[i]*sg)
                    if f is None or abs(f[0]-L3[i,1])>1.2: continue      # not on a road that climbs away or runs below
                    got.append(dict(p=p,y=f[0],t=T_[i]*sg,sg=sg,off=off,tilt=f[1],i=int(i)))
                    if len(got)>=SLOTS: break
        got.sort(key=lambda g:(-g['sg'],g['i'])); out.append((c,nm,got))
    # without the rule the game throws everybody out who drives against the direction of the lap; heading: checked in the game, 0 looks to -z
    I=['; teleport places: copy into the cfg folder of the server (csp_extra_options.ini). Cars need the right to teleport in entry_list.ini (skin name followed by /ACA3).','[EXTRA_RULES]','ALLOW_WRONG_WAY = 1','','[TELEPORT_DESTINATIONS]']; J=[]; z=0
    for c,nm,got in out:
        k_=PART[c]; grp='%02d km %s'%(round(IC[int(c)]*2/1000),nm) if k_==0 else '%s road %02d km %s'%(('Dole','Osojnica')[k_-1],round(abs(c-np.flatnonzero(PART==k_)[0 if k_==1 else -1])*2/1000),nm)
        for a,g in enumerate(got):
            head=float(np.degrees(np.arctan2(-g['t'][0],-g['t'][1]))); I+=['POINT_%d = %s %d - to %s%s'%(z,nm,a+1,toward(g['i'],g['sg']),'' if g['off'] else ' (on the road)'),'POINT_%d_GROUP = %s'%(z,grp),'POINT_%d_POS = %.1f, %.1f, %.1f'%(z,g['p'][0],g['y']+.15,g['p'][1]),'POINT_%d_HEADING = %.0f'%(z,head)]; J.append(dict(id=z,group=grp,off=g['off'],pos=[float(g['p'][0]),float(g['y']),float(g['p'][1])],dir=[float(x) for x in g['t']],heading=head)); z+=1
    os.makedirs('out/server',exist_ok=True); open('out/server/csp_extra_options.ini','w',encoding='utf-8',newline='\r\n').write('\n'.join(I)+'\n'); json.dump(J,open('data/teleports.json','w'))
    import zlib,base64; w='%s. Teleport: chat window, light bulb button.'%ROAD['title']+'\t'*32+'$CSP0:'+base64.b64encode(zlib.compress('\n'.join(I[1:]).encode(),9)).decode().rstrip('='); open('out/server/welcome.txt','w',encoding='utf-8',newline='').write(w); print('welcome text for the standard server',len(w),'characters')
    print('spots',len(out),'places',z,'beside the lane',sum(j['off'] for j in J),'spots with fewer than 4:',[(round(c*2/1000,1),n_,len(g)) for c,n_,g in out if len(g)<4]); print([('%.1f'%(c*2/1000),n_,sum(x['off'] for x in g)) for c,n_,g in out])

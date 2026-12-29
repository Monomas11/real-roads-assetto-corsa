# oversheet.py [folder] : is anything lying on or hanging over a road?  All roads: circle, the v33 part, both extra roads; ground of any size, everything else with sides over 12 m.  Ends with an error if there is ground; install.py and release.py refuse without its stamp out/oversheet.ok
# check.py looks only at the nearest triangles and up to 3 m, huge triangles escape it.  Kilometres: 0.. circle, 100.. Osojnica, 200.. Dole, 300.. driving line of the whole track
import sys,os,glob,re,json,time; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.spatial import cKDTree; from concurrent.futures import ProcessPoolExecutor
ISGROUND=re.compile('^1?(GRASS|ROCK|SAND|TERRAIN)|^1GRAVEL_S|^UL_|GRSKIN'); OK_='out/oversheet.ok'
def stamp(F): return {os.path.basename(f):[os.path.getsize(f),round(os.path.getmtime(f),1)] for f in sorted(glob.glob(F+'*.kn5'))}
def passed(F='out/idrija_circle/'):      # True only if exactly these files were measured and found clean
    try: return json.load(open(OK_))==stamp(F)
    except OSError: return False
def pts():      # x, z, height, metre, is there asphalt
    from world import n,it,lo,hi,at,roady
    from join import roads
    s=np.arange(2,n-3,1.); R=[]; U=(.08,.29,.5,.71,.92)
    for u in U: l=it(lo,s)+(it(hi,s)-it(lo,s))*u; R.append(np.c_[at(s,l),roady(s,l),s])
    for r in roads():
        b=100000 if r.nm=='osojnica' else 200000
        for u in U: l=r.lo+(r.hi-r.lo)*u; R.append(np.c_[r.P+r.rt*l[:,None],r.ry+r.cf*l,b+np.arange(r.n)])
    a=open(sorted(glob.glob('out/idrija_circle/*/ai/fast_lane.ai'))[0],'rb').read(); m=np.frombuffer(a,'<i4',1,4)[0]; p=np.frombuffer(a,'<f4',m*5,16).reshape(m,5)[:,:3].astype(float); g=np.gradient(p[:,[0,2]],axis=0); g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; z=np.load('data/line_all.npz') if os.path.exists('data/line_all.npz') else None; ok=np.ones(m,bool) if z is None else z['part'][cKDTree(z['P'][:,[0,2]]).query(p[:,[0,2]])[1]]>=0      # without the hidden ways
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,[0,2]],axis=0).T))]
    for w in(-1.2,0,1.2): R.append(np.c_[p[:,[0,2]]+np.c_[-g[:,1],g[:,0]]*w,p[:,1]+.03,300000+s][ok])
    R=np.vstack(R); from roadclear import cover,gtri; from posts import Top; has=np.zeros(len(R),bool)
    for f in sorted(glob.glob('out/idrija_circle/*road.kn5')+glob.glob('out/idrija_circle/v33_*.kn5')+glob.glob('out/idrija_circle/c???_ground.kn5')):
        T=gtri(f,'1(ROAD|GRAVEL|KERB)')
        if len(T): y=cover(T,R[:,:2],R[:,2]+.5); has|=abs(y-R[:,2])<.5
    return np.c_[R,has]
def over(a):
    f,R=a; from kn5full import read,walk; t=cKDTree(R[:,:2]); out=[]; k=read(f,False)
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i) or o.lod[0]>5: continue      # what is drawn only from far away is never seen over a road
        gr=bool(ISGROUND.search(o.name)); I=np.asarray(o.i).reshape(-1,3); v=(np.c_[np.asarray(o.v)[:,:3].astype(float),np.ones(len(o.v))]@M)[:,:3]; T=v[I]; tri=np.arange(len(T))
        if not gr: big=np.linalg.norm(T-np.roll(T,1,1),axis=2).max(1)>12; T,tri=T[big],tri[big]
        if not len(T): continue
        c=T[:,:,[0,2]].mean(1); r=np.linalg.norm(T[:,:,[0,2]]-c[:,None],axis=2).max(1); m=t.query_ball_point(c,r,return_length=True); z=m>0
        if not z.any(): continue
        T,tri,c,r,m=T[z],tri[z],c[z],r[z],m[z]; q=np.concatenate(list(t.query_ball_point(c,r))).astype(int); i=np.repeat(np.arange(len(T)),m); A,B,C=T[i,0],T[i,1],T[i,2]; p=R[q,:2]; e=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2]); e=np.where(abs(e)<1e-9,np.nan,e)
        u=((B[:,2]-C[:,2])*(p[:,0]-C[:,0])+(C[:,0]-B[:,0])*(p[:,1]-C[:,2]))/e; w=((C[:,2]-A[:,2])*(p[:,0]-C[:,0])+(A[:,0]-C[:,0])*(p[:,1]-C[:,2]))/e; h=u*A[:,1]+w*B[:,1]+(1-u-w)*C[:,1]-R[q,2]; g=(u>=0)&(w>=0)&(u+w<=1)&(h>.08)&(h<60)&((R[q,4]>0)|(h>1))      # low ground counts only where there is asphalt below: beside a narrow road the grass bank may begin inside the measured width
        g=np.nan_to_num(g).astype(bool)
        if g.any(): s=R[q[g],3]/1000; out.append(dict(file=os.path.basename(f),mesh=o.name,ground=gr,km=(round(s.min(),2),round(s.max(),2)),points=int(g.sum()),height=(round(h[g].min(),2),round(h[g].max(),1)),tri=np.unique(tri[i[g]])))
    return out
if __name__=='__main__':
    F=([a for a in sys.argv[1:] if a[0]!='-'] or ['out/idrija_circle'])[0].rstrip('/')+'/'; t0=time.time(); os.path.exists(OK_) and os.remove(OK_); S=stamp(F); R=pts(); fs=sorted(glob.glob(F+'*.kn5'),key=lambda f:-os.path.getsize(f))
    with ProcessPoolExecutor(int(os.environ.get('WORK','6'))) as ex: r=[x for y in ex.map(over,[(f,R) for f in fs]) for x in y]
    r.sort(key=lambda x:(not x['ground'],x['km'])); bad=sum(x['ground'] for x in r)
    for x in r: print('GROUND OVER ROAD' if x['ground'] else 'other (wire, roof, bridge)',x['file'],x['mesh'],'km',*x['km'],'points',x['points'],'height',*x['height'],'triangles',len(x['tri']))
    print('files',len(fs),'points on the roads',len(R),'| ground over a road:',bad,'| %.0fs'%(time.time()-t0))
    if bad: sys.exit(1)
    if S==stamp(F): json.dump(S,open(OK_,'w'))

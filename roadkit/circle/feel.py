# feel.py [ROAD FROM TO] : what the wheels feel -> out/idrija_circle/feel_*.kn5.  After feeldata.py (reads out/feel).  With ROAD (c, vi, vk, o, d) and metres only that piece -> out/feel/test.kn5
# A thin invisible solid skin a few millimetres over the asphalt; the visible road stays as it is.  The game takes the highest surface under the wheel, so the skin carries the bumps and, by its name, grip, sound and vibration (kit surfaces: feelsurf.py)
# Short bumps only: nothing longer than 3 m, no dips, no waves (invented long bumps feel wrong at once).  How strong: the road classes of ISO 8608 cut to 0.5-3 m: new asphalt 0.6 mm rms, normal 1.0, old small road 1.6, webs of cracks 3.2; most bumps stay under 9 mm.  Where: exactly where the cracks, repairs, lids, joints are drawn
import sys,json,collections; from feellib import *; from concurrent.futures import ThreadPoolExecutor; from scipy.ndimage import maximum_filter1d
sys.path.insert(0,'scripts'); import struct; from knlib import st,mat,dds
NAMES=['1TARNEW','1TARMID','1TAROLD','1TARWEB','1TARDUST','1TARLEAF','1TARRIM']; NEW,MID_,OLD,WEB,DUST,LEAF,RIM=range(7); GUT,LINE_,SOFT='1TARGUTR','1TARLINE','1TARSOFT'      # no other solid mesh of the track may contain one of these keys, the game looks for them anywhere in the name
N=2048; RES=.1      # one square of random bumps 204.8 m wide, laid at an odd angle so that it never repeats along the road
def field(a,b,seed):      # isotropic bumps with waves from a to b metres, rms 1 along a line
    g=np.random.default_rng(seed); f=np.fft.fftfreq(N,RES); k=np.hypot(f[:,None],np.fft.rfftfreq(N,RES)[None]); A=np.where((k>1/b)&(k<1/a),np.maximum(k,1e-9)**-1.5,0); y=np.fft.irfft2(A*(g.normal(size=k.shape)+1j*g.normal(size=k.shape)),s=(N,N)); return (y/y.std()).astype('f4')
LONGW,SHORTW,TEN=field(1.,3.,1),field(.5,1.,2),field(4.,14.,3)
def pick(F,s,l):
    u=(s*.857-l*.515)/RES; v=(s*.515+l*.857)/RES; i=np.floor(u).astype(int); j=np.floor(v).astype(int); a=u-i; b=v-j; i%=N; j%=N; p=(i+1)%N; q=(j+1)%N; return F[i,j]*(1-a)*(1-b)+F[p,j]*a*(1-b)+F[i,q]*(1-a)*b+F[p,q]*a*b
import zlib
ASPH=np.array([zlib.crc32(x.encode())&0x7fffffff for x in('asphalt','asphalt_74','asphalt_87','asphalt_114','asphalt_128','X_TAR','JN_ASPH','ID_ASPH','KT_ASPH','CONCRETE')])
SOL=np.concatenate([TRI[x] for x in('road','pave','sgrav','grass')]); IS=np.zeros(len(SOL),bool); IS[:len(TRI['road'])]=np.isin(TRI['roadmat'],ASPH); _uv=TRI['crackuv'][:,1]%1; CR=TRI['crack']; PATCH=np.concatenate([CR[_uv>.63],TRI['patch']]); NET=np.concatenate([TRI['web'],CR[(_uv>.37)&(_uv<=.63)]]); CRACK=np.concatenate([TRI['long'],CR[_uv<=.37]])
def edges(r):      # the finished piece from v33: edges measured from the solid asphalt every metre
    L=np.arange(-4.6,4.61,.1); q=r.at(np.repeat(np.arange(r.n)*1.,len(L)),np.tile(L,r.n)); y,i=tops(SOL,q); y=y.reshape(r.n,-1); a=(np.where(i>=0,IS[i],False)).reshape(r.n,-1); c=len(L)//2; a&=abs(y-y[:,c:c+1]-(L[None]*0))<.55; R=[]
    for sd in(-1,1): w=a[:,c::sd]; k=np.where(w.all(1),w.shape[1],(~w).argmax(1))-1; R.append(np.maximum(k,0)*.1)
    f=lambda k: np.minimum(median_filter(k,25),k)      # wide mouths of side roads do not count
    r.lo,r.hi=-f(np.minimum(R[0],3.9)),f(np.minimum(R[1],3.9)); print(NM[r.k],'width median %.2f'%np.median(r.hi-r.lo),'none',int(((r.hi-r.lo)<2).sum()))
def cover(T,q): return tops(T,q)[1]>=0
def condition(r):      # 0 good .. 1 bad, from what is drawn: share of the road with cracks, smooth over 30 m
    s=np.arange(0,r.n,1.); u=np.linspace(.08,.92,9); q=np.stack([r.at(s,r.lo+(r.hi-r.lo)*x) for x in u],1).reshape(-1,2); w=cover(NET,q).reshape(r.n,-1).mean(1); c=cover(CRACK,q).reshape(r.n,-1).mean(1); p=cover(PATCH,q).reshape(r.n,-1).mean(1); return np.clip(g1(1.3*w+1.1*c+.6*p,14)/.42,0,1),w
def joints(r):
    b=r.br>.05; i=np.flatnonzero(np.diff(b.astype(int)))+.5; L=[float(x) for x in i]
    if r.k in('vi','vk'): L+=[float(x) for a in BRV.get(r.k,[]) for x in a]
    return sorted(L)
BRV=json.load(open('circle/feel_bridges_v33.json')) if __import__('os').path.exists('circle/feel_bridges_v33.json') else {}
class Out:
    def __init__(s): s.d={}
    def add(s,name,V,I):      # V n x 3, I m x 3 -> pieces of at most 60000 corners
        s.d.setdefault(name,[]).append((V.astype('f4'),I))
    def write(s,path):
        from scipy.spatial import cKDTree; s.tree=cKDTree(s.road.P)
        nodes=[]; cnt={}
        for name,L in sorted(s.d.items()):
            m=0
            def put(V,F,name=name):
                v=np.zeros((sum(map(len,V)),11),'<f4'); v[:,:3]=np.vstack(V); v[:,4]=1; v[:,8]=1; f=np.vstack(F).astype('<u2'); p=v[:,:3]; c=(p.min(0)+p.max(0))/2
                nodes.append(struct.pack('<i',2)+st('%s_%04d'%(name,len(nodes)))+struct.pack('<ib',0,1)+struct.pack('<3b',0,1,0)+struct.pack('<i',len(v))+v.tobytes()+struct.pack('<i',f.size)+f.tobytes()+struct.pack('<2i2f4fb',0,0,0.,1.,*map(float,c),float(np.linalg.norm(p-c,axis=1).max()),0))      # last 0: never drawn
            at=collections.defaultdict(list)      # pieces of 100 m of road: from longer solid meshes (kilometres) the game loses the wheels in many places
            for v,i in L:
                k=s.tree.query(v[i][:,:,[0,2]].mean(1),workers=4)[1]//100; o=np.argsort(k,kind='stable'); i=i[o]; k=k[o]; c=np.flatnonzero(np.diff(k))+1
                for x,j in zip(k[np.r_[0,c]],np.split(i,c)): at[int(x)].append((v,j))
            for x in sorted(at):
                V,F,n=[],[],0
                for v,i in at[x]:
                    for a in range(0,len(i),20000):
                        j=i[a:a+20000]; w,q=np.unique(j,return_inverse=True); q=q.reshape(-1,3); m+=len(j)
                        if n+len(w)>60000: put(V,F); V,F,n=[],[],0
                        V.append(v[w]); F.append(q+n); n+=len(w)
                put(V,F)
            cnt[name]=m
        from PIL import Image; t_=dds(Image.new('RGB',(16,16),(128,128,128)),'DXT1')
        data=b'sc6969'+struct.pack('<2i',5,1)+struct.pack('<i',1)+st(FTX)+struct.pack('<i',len(t_))+t_+struct.pack('<i',1)+mat('FEEL','ksPerPixel',0,.1,.1,0,1,FTX)+struct.pack('<i',1)+st('feel')+struct.pack('<ib',len(nodes),1)+np.eye(4).astype('<f4').tobytes()+b''.join(nodes); open(path,'wb').write(data); from kn5full import read; read(path); print(path,'MB %.0f meshes %d'%(len(data)/1e6,len(nodes)),cnt)
FTX='feel_dot.dds'
def build(k,a0=None,a1=None,skip=()):      # skip: roads that own the place already (their lanes are left out here)
    r=Road(k); 
    if r.lo is None: edges(r)
    a0=0 if a0 is None else a0; a1=r.n-1 if a1 is None else a1; cond,web=condition(r); small=k in('o','d'); W=r.hi-r.lo; J=joints(r); out=Out(); st_=[]
    base=1.05 if small else .85; A=(base+.75*cond)*(1-.35*(cond<.03)*(not small)); A=g1(A,6); BL=8; nb=int(np.ceil((a1-a0)/BL)); inter=lambda x,s: np.interp(s,np.arange(r.n),x)
    fine=np.array([(web[max(0,int(a0+b*BL)-2):int(a0+b*BL)+BL+3].max()>0)|(cond[min(r.n-1,int(a0+b*BL+4))]>.22)|small|any(a0+b*BL-1<j<a0+(b+1)*BL+1 for j in J) for b in range(nb)]); LIDC=TRI['lid'].mean(1)
    def block(chunk):
        res=[]
        for b in chunk:
            s0=a0+b*BL; s1=min(a1,s0+BL); w=float(np.median(W[int(s0):int(s1)+2]))
            if w<2.2 or s1-s0<1: continue
            ds,dl=(.3,.42) if fine[b] else (.5,.8); s=np.linspace(s0,min(s1+.015,r.n-1),int(round((s1-s0)/ds))+1); m=max(4,int(round((w-.7)/dl))); f=np.r_[0,np.linspace(.33,w-.33,m+1),w]/w; lo,hi=inter(r.lo,s)+.03,inter(r.hi,s)-.03; l=lo[:,None]+(hi-lo)[:,None]*f[None]; res.append((s,l,fine[b]))
        return res
    G=block(range(nb))
    if not G: return out
    S=np.concatenate([np.repeat(s,l.shape[1]) for s,l,_ in G]); LL=np.concatenate([l.ravel() for _,l,_ in G]); FI=np.concatenate([np.full(l.size,x) for _,l,x in G]); q=np.c_[r.at(S,LL)]
    y,i=tops(SOL,q); good=(i>=0)&IS[np.maximum(i,0)]
    n0=0; ym=np.where(np.isfinite(y),y,-1e6)
    for s,l,_ in G: c=l.size; z=ym[n0:n0+c].reshape(l.shape); y[n0:n0+c]=np.where(z>-1e5,np.minimum(z,median_filter(z,3,mode='nearest')+.012),np.nan).ravel(); n0+=c      # one point on a small lip would lift the skin around it
    for x in skip: good&=~x.inside(q)
    nw,cr,pa,du,le=[cover(T,q) for T in(NET,CRACK,PATCH,TRI['spill'],TRI['leaf'])]
    am=inter(A,S); h=am*(.90*pick(LONGW,S+7000*(ord(k[0])%7),LL)+.42*np.where(FI,pick(SHORTW,S,LL),0)); am2=np.where(nw,1.75,0)+np.where(cr&~nw,1.,0); h=h+am2*(.62*pick(LONGW,S+3111,LL)+.80*np.where(FI,pick(SHORTW,S+911,LL),0))
    h=np.clip(h,-3.*(am+am2),3.*(am+am2)); h=np.where(pa,h+3.5,h)
    ed=np.minimum(LL-inter(r.lo,S),inter(r.hi,S)-LL); out_=r.at(S,LL+np.where(LL-inter(r.lo,S)<inter(r.hi,S)-LL,-1,1)*(ed+.2)); du|=(ed<.31)&cover(TRI['spill'],out_); vis=cover(np.concatenate([TRI['rag'],TRI['spill']]),q); rim=(ed<.31)&vis&~du; h=np.where(du,h+2.*pick(SHORTW,S+205,LL),h); h=np.where(rim,h+2.6*pick(SHORTW,S+517,LL)*(1. if small else .7)+3.,h)      # crumbling rim
    h=np.clip(h,-9.,11.)
    for j in J: h=h+6.*(abs(S-j)<.13)+4.5*(abs(S-j-.5)<.13)      # joint of a bridge: a short double knock
    if len(LIDC):
        from scipy.spatial import cKDTree; d,ii=cKDTree(LIDC[:,[0,2]]).query(q,distance_upper_bound=.42); near=np.isfinite(d)&good; near&=abs(LIDC[np.minimum(ii,len(LIDC)-1),1]-y)<.12; h=np.where(near,h+np.where((np.round(LIDC[np.minimum(ii,len(LIDC)-1)][:,0]*3).astype(int)%3)>0,6.,-5.),h)
    h=np.clip(h,-7.5,11.)
    lift=2.5+2.2*np.clip(inter(g1(A+1.2*(web>0),10),S),0,4); Y=y+np.maximum(h+lift,.8)/1000      # stays above the visible road; the lift changes slowly
    CL=np.where(nw,WEB,np.where(rim,RIM,np.where(du,DUST,np.where(le,LEAF,np.where(inter(cond,S)>(.10 if small else .22),OLD,np.where((inter(cond,S)<.03)&(not small),NEW,MID_))))))
    V=np.c_[q[:,0],Y,q[:,1]]; FA=[[] for _ in NAMES]
    CEN=[]; n0=0
    for s,l,_ in G: a,b=l.shape; i=n0+(np.arange(a-1)[:,None]*b+np.arange(b-1)[None]).ravel(); n0+=a*b; CEN.append(np.stack([i,i+1,i+b+1,i+b],1))
    CQ=np.concatenate(CEN); red=np.zeros(len(V))
    for w in((.25,.25,.25,.25),(.5,.5,0,0),(0,.5,.5,0)): w=np.array(w)[None,:,None]; ok_=good[CQ].all(1); m=(V[CQ]*w).sum(1); g=tops(SOL,m[:,[0,2]])[0]; e_=np.where(ok_&np.isfinite(g),m[:,1]-g-.018,0); b_=e_>0; np.maximum.at(red,CQ[b_].ravel(),np.repeat(e_[b_]*1.5+.004,4))
    V[:,1]=np.where(red>0,np.maximum(V[:,1]-red,np.nan_to_num(y,nan=-1e6)+.0008),V[:,1]); flat=np.ones(len(CQ),bool); em=ed[CQ].min(1); nr=np.flatnonzero(em<.9)      # beside a kerb or step the skin would hang over it: no skin there.  Only at the edges, a hole in the lane would be a step itself
    for w in((.5,0,.5,0),(.5,.5,0,0),(0,.5,.5,0),(0,0,.5,.5),(.5,0,0,.5)): w=np.array(w)[None,:,None]; m=(V[CQ[nr]]*w).sum(1); g=tops(SOL,m[:,[0,2]])[0]; d_=m[:,1]-g; flat[nr]&=(d_>np.where(em[nr]<.3,-.004,-.02))&(d_<np.where(em[nr]<.3,.0165,.02))
    n1=0; n0=0
    for s,l,_ in G:
        a,b=l.shape; i=n0+(np.arange(a-1)[:,None]*b+np.arange(b-1)[None]).ravel(); n0+=a*b; Q=np.stack([i,i+1,i+b+1,i+b],1); ok=good[Q].all(1)&(np.ptp(y[Q],1)<.35)&flat[n1:n1+len(Q)]; n1+=len(Q); Q=Q[ok]; c=np.sort(CL[Q],1); c=np.where((c==RIM).sum(1)>=2,RIM,np.where((c==WEB).sum(1)>=2,WEB,np.where((c==DUST).sum(1)>=2,DUST,np.where((c==LEAF).sum(1)>=2,LEAF,c[:,0])))); I=np.stack([Q[:,[0,1,2]],Q[:,[0,2,3]]],1)
        for x in np.unique(c): FA[x].append(I[c==x].reshape(-1,3))
    t=FA[0] or FA[1] or FA[2]; e=V[t[0][0]]; up=np.cross(e[1]-e[0],e[2]-e[0])[1]>0
    for x,I in enumerate(FA):
        if I: I=np.concatenate(I); out.add(NAMES[x],V,I if up else I[:,::-1])
    out.road=r; out.info=dict(h=h[good],cls=CL[good],cond=cond,skin=(V,np.concatenate([z for I in FA for z in I]))); sh=np.bincount(CL[good],minlength=7)/good.sum(); print(NM[k],'%.1f km'%((a1-a0)/1000),'fine blocks %.0f%%'%(100*fine.mean()),'points',len(q),'left out %.1f%%'%(100*(~good).mean()),dict(zip([x[4:] for x in NAMES],(100*sh).round(1).tolist())),'bump mm rms %.2f p99 %.1f max %.1f'%(h[good].std(),np.percentile(abs(h[good]),99),abs(h[good]).max()),'joints',len(J))
    verge(r,out,a0,a1,skip); return out
def verge(r,out,a0,a1,skip):      # beside the asphalt, where gravel or bare soil is drawn: firm gravel instead of soft grass, with its own small unevenness
    s=np.arange(a0,a1+.01,.5); T=np.concatenate([TRI['gravel'],TRI['rag'],TRI['spill']])
    for sd in(-1,1):
        o=np.array([.06,.45,.85,1.25]); e=np.interp(s,np.arange(r.n),r.lo if sd<0 else r.hi); S=np.repeat(s,4); L=(e[:,None]+sd*o[None]).ravel(); q=r.at(S,L); y,i=tops(SOL,q); c=cover(T,q); g=(i>=len(TRI['road'])+len(TRI['pave'])); ok=g&c
        for x in skip: ok&=~x.inside(q)
        ye=np.repeat(y.reshape(-1,4)[:,0],4); ok&=abs(y-ye)<.5; h=np.maximum(4.*pick(LONGW,S+99,L)+3.*pick(SHORTW,S,L)+np.tile([1.,9,10,8],len(s)),.5); V=np.c_[q[:,0],y+h/1000,q[:,1]]; j=(np.arange(len(s)-1)[:,None]*4+np.arange(3)[None]).ravel(); Q=np.stack([j,j+1,j+5,j+4],1); Q=Q[ok[Q].all(1)]
        if len(Q): I=np.vstack([Q[:,[0,1,2]],Q[:,[0,2,3]]]); u=np.cross(V[I[0,1]]-V[I[0,0]],V[I[0,2]]-V[I[0,0]])[1]>0; out.add(SOFT,V,I if u else I[:,::-1]); out.v=getattr(out,'v',0)+len(Q)*.2
class Own:      # the lanes of a road as an area
    def __init__(s,r): from scipy.spatial import cKDTree; s.r=r; s.t=cKDTree(r.P)
    def inside(s,q): d,i=s.t.query(q,distance_upper_bound=9.); m=np.isfinite(d); i=np.minimum(i,s.r.n-1); e=q-s.r.P[i]; l=(e*s.r.rt[i]).sum(1); a=abs((e*np.c_[-s.r.rt[i][:,1],s.r.rt[i][:,0]]).sum(1)); return m&(l>s.r.lo[i])&(l<s.r.hi[i])&(a<1.2)
def lines(out):      # painted lines: 2 mm thick and a little more slippery; concrete gutters: hard
    V,I=out.info['skin']; T=TRI['line']; c=T.mean(1); r=out.road; from scipy.spatial import cKDTree; m=cKDTree(r.P).query(c[:,[0,2]],distance_upper_bound=7.)[0]<1e9; T=T[m].astype(float); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); m=abs(n[:,1])>.8*np.linalg.norm(n,axis=1)
    T=T[m]; q=T[...,[0,2]].reshape(-1,2); y,i=tops(V[I].astype(float),q); y=np.where((i>=0)&(abs(y-T[...,1].ravel())<.08),y,np.nan).reshape(-1,3); k=np.isfinite(y).all(1); T=T[k]; T[...,1]=y[k]+.002; put(out,LINE_,T)
    D=TRI['drain']; c=D.mean(1); D=D[cKDTree(r.P).query(c[:,[0,2]],distance_upper_bound=9.)[0]<1e9].astype(float); m=D.mean(1); y,i=tops(SOL,m[:,[0,2]]); D=D[~((i>=0)&IS[np.maximum(i,0)]&(m[:,1]-y>.012))]; put(out,GUT,D)      # a grate that stands out of the lane is only seen
def put(out,name,T):
    if not len(T): return
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]<0; T=T.copy(); T[n]=T[n][:,::-1]; X=T.reshape(-1,3); u,w=np.unique(np.round(X,4),axis=0,return_inverse=True); out.add(name,u,np.ravel(w).reshape(-1,3))
if __name__=='__main__':
    import time; t0=time.time()
    if len(sys.argv)>3: o=build(sys.argv[1],float(sys.argv[2]),float(sys.argv[3])); lines(o); o.write('out/feel/test.kn5'); print('%.0fs'%(time.time()-t0)); sys.exit()
    import subprocess,os
    G={'1':'','2':'c','3':'od'}; ALL=['c'] if KIT else ['vi','vk','c','o','d']; me=sys.argv[1] if len(sys.argv)>1 else ''
    if not me:      # three parts at the same time
        ps=[subprocess.Popen([sys.executable,'-W','ignore',__file__,x]) for x in ('2' if KIT else '123')]; bad=sum(p.wait()!=0 for p in ps); print('%.0fs'%(time.time()-t0)); sys.exit(bad)
    do=['vi','vk'] if me=='1' else list(G[me]); own=[]
    for k in ALL[:max(ALL.index(x) for x in do)+1]:
        if k not in do: r=Road(k); r.lo is None and edges(r); own.append(Own(r)); continue
        o=build(k,skip=own); lines(o); own.append(Own(o.road)); print('  verge m2 %.0f'%getattr(o,'v',0)); o.write(F+'feel_%s.kn5'%k); np.savez('out/feel/cond_%s.npz'%k,cond=o.info['cond'],lo=o.road.lo,hi=o.road.hi); del o

# osojbridge.py [dry] : the old concrete arch bridge in Idrija where the Osojnica road begins (its metres 0..42), after Street View and the aerial photo:
# two arches with uprights and cross beams, edge beams, the foot and cycle bridge on the north side, a paved corner at the crossing, clear lines at the mouth.  Runs after dolejn.py, once per build -> out/idrija_circle/c100_bridge.kn5
import sys,os,re,glob,struct; sys.path[:0]=['circle','scripts']; import numpy as np; from scipy.ndimage import gaussian_filter1d as g1
from kn5full import read,walk; from streamlib import head,root; from knlib import st,mat; from roadclear import save,put; from join import roads,comps; from dolejn import ears,fine,cut,fan,area; from feellib import top
O='out/idrija_circle/'; DRY='dry' in sys.argv; A_=lambda *p:np.array(p,float); BOX=(A_(-2192,-6016),A_(-2126,-5968))
r=roads()[0]; assert np.hypot(*(r.P[0]-A_(-2173.2,-5990.1)))<3,r.P[0]
S=np.arange(len(r.P)); d0=r.P[4]-r.P[0]; d0/=np.hypot(*d0)
def at(s,l):      # also a little before the road begins
    s,l=np.broadcast_arrays(np.asarray(s,float),np.asarray(l,float)); c=np.clip(s,0,None); p=np.stack([np.interp(c,S,r.P[:,k]) for k in(0,1)],-1); n=np.stack([np.interp(c,S,r.rt[:,k]) for k in(0,1)],-1); return p+n*l[...,None]+d0*np.minimum(s,0)[...,None]
if __name__=='__main__':
    F=[f for f in glob.glob(O+'*.kn5') if re.match(r'(c004|c100|circle)_(?!far|hills|mfar|houses|landmarks|bridge|trees|slope|rock)',os.path.basename(f))]; D={f:read(f) for f in F}; RT=[]
    for k in D.values():
        for o,M,_ in walk(k.root):
            if o.type==2 and len(o.i) and re.match('1ROAD(?!_KTPAVE|_BSIDE)',o.name):
                T=((np.c_[np.asarray(o.v)[:,:3],np.ones(len(o.v))]@M)[:,:3])[np.asarray(o.i).reshape(-1,3)]; q=T[:,:,[0,2]]; RT.append(T[((q.max(1)>BOX[0])&(q.min(1)<BOX[1])).all(1)&(T[:,:,1].mean(1)>-132)])
    RT=np.vstack(RT); Y=lambda q:top(RT,np.atleast_2d(np.asarray(q,float)))[0]
    s_=np.arange(0,52.); N=-1 if at(20.,-1.)[1]<at(20.,1.)[1] else 1; edge={sd:np.interp(s_,S,r.lo if sd<0 else r.hi) for sd in(-1,1)}      # N: the north side
    ye={}
    for sd in(-1,1): y=Y(at(s_,edge[sd]-sd*.3)); y=np.interp(s_,s_[np.isfinite(y)],y[np.isfinite(y)]); ye[sd]=g1(y,2)
    print('north side',N,'edge heights',{k:np.round(v[::9],2).tolist() for k,v in ye.items()})
    m=next(k for f,k in D.items() if f.endswith('c100_mroad.kn5')); names=[x.name for x in m.mats]; TX={t:m.tex[t] for t in('c_concrete.dds','c_stripe.dds')}; pk=next(k for f,k in D.items() if f.endswith('circle_paint.kn5')); pm=next(x for x in pk.mats if x.name=='paint'); [TX.__setitem__(t,pk.tex[t]) for t in pm.samp.values()]
    nk=next(k for f,k in D.items() if f.endswith('c004_near.kn5')); wm=next(x for x in nk.mats if x.name=='C0_WALK'); [TX.__setitem__(t,nk.tex[t]) for t in wm.samp.values()]
    ML=[mat('OB_CONC','ksPerPixel',0,.13,.105,.02,6,'c_concrete.dds'),mat('OB_PALE','ksPerPixel',0,.15,.14,.02,6,'c_concrete.dds'),mat('OB_STRIPE','ksPerPixel',0,.15,.16,.02,6,'c_stripe.dds'),pm.raw,wm.raw]; MESH=[]
    def mesh(name,mt,T,uv=None,lod=1500.,k=.5,fl=(1,1,0)):      # triangles n,3,3; flat faces; uv flat along the main direction of each face
        T=np.asarray(T,float).reshape(-1,3,3); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); l=np.linalg.norm(n,axis=1); g=l>1e-6; T,n=T[g],n[g]/l[g][:,None]; P=T.reshape(-1,3); N_=np.repeat(n,3,0)
        if uv is None: a=abs(N_).argmax(1); uv=np.where((a==1)[:,None],P[:,[0,2]],np.where((a==0)[:,None],P[:,[2,1]],P[:,[0,1]]))*k
        else: uv=np.asarray(uv,float).reshape(-1,3,2)[g].reshape(-1,2)
        t=np.cross(N_,[0,1,0]); l=np.linalg.norm(t,axis=1); t[l<1e-3]=[1,0,0]; t/=np.linalg.norm(t,axis=1)[:,None]; U,w=np.unique(np.c_[P,N_,uv,t].round(5),axis=0,return_inverse=True); w=np.ravel(w); assert len(U)<65536; v=U.astype('<f4'); c=(v[:,:3].min(0)+v[:,:3].max(0))/2
        MESH.append(struct.pack('<i',2)+st(name)+struct.pack('<ib',0,1)+struct.pack('<3b',*fl)+struct.pack('<i',len(v))+v.tobytes()+struct.pack('<i',len(w))+w.astype('<u2').tobytes()+struct.pack('<2i2f4fb',mt,0,0.,lod,*c,float(np.linalg.norm(v[:,:3]-c,axis=1).max()),1)); print('  %-18s corners %d triangles %d'%(name,len(v),len(w)//3))
    def out(T,c): T=np.array(T,float); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); f=(n*(T.mean(1)-c)).sum(1)<0; T[f]=T[f][:,::-1]; return T
    def loft(A):      # A: k sections of 4 corners (k,4,3), closed ends
        A=np.asarray(A,float); T=[]
        for a,b in zip(A[:-1],A[1:]): T.append(out([x for j in range(4) for x in((a[j],a[(j+1)%4],b[(j+1)%4]),(a[j],b[(j+1)%4],b[j]))],(a.mean(0)+b.mean(0))/2))
        for a,o in((A[0],A[1]),(A[-1],A[-2])): T.append(out([(a[0],a[1],a[2]),(a[0],a[2],a[3])],o.mean(0)))
        return np.vstack(T)
    def bar(p,q,w,h):      # straight box from p to q (3d), w wide, h high; upright bars: w along the bridge, h across
        p,q=np.asarray(p,float),np.asarray(q,float); d=(q-p)/np.linalg.norm(q-p); a=np.cross(d,[0,1,0]) if abs(d[1])<.9 else np.r_[AX[0],0,AX[1]]; a/=np.linalg.norm(a); b=np.cross(a,d); return loft([[e+a*x*w/2+b*y*h/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))] for e in(p,q)])
    def strip(s,a,b,up,down,yy):      # deck along the road from offset a to b (beyond the edge, side sd)
        P,Q=a,b; return loft([[np.r_[P[i][0],yy[i]+up,P[i][1]],np.r_[Q[i][0],yy[i]+up,Q[i][1]],np.r_[Q[i][0],yy[i]-down,Q[i][1]],np.r_[P[i][0],yy[i]-down,P[i][1]]] for i in range(len(s))])
    a0,a1=3.,39.5; RISE=5.7; C=[]; H=[]; BM=[]; STR=[]; UVS=[]; LINE={}
    for sd in(-1,1):
        u=np.arange(a0,a1+.01,.5); e=at(u,np.interp(u,s_,edge[sd])); p,q=e[0],e[-1]; d=(q-p)/np.hypot(*(q-p)); n=np.array([d[1],-d[0]]); n*=np.sign(n@(at(20.,sd*5.)-at(20.,0.))); off=((e-p)@n).max()+.35+.25; LINE[sd]=(p+n*off,q+n*off,n,d); print('side %d: arch %.2f..%.2f m from the asphalt, %.1f m long'%(sd,off-((e-p)@n).max()-.25,off-((e-p)@n).min()-.25,np.hypot(*(q-p))))
    AX=LINE[1][3]; crown={}
    for sd in(-1,1):
        p,q,n,d=LINE[sd]; t=np.linspace(0,1,37); y0=np.interp(a0+t*(a1-a0),s_,ye[sd]); x=p+(q-p)*t[:,None]; ax=y0-.1+RISE*4*t*(1-t); dep=.5-.2*np.minimum(1,np.minimum(t,1-t)*4); sl=np.gradient(ax,t*np.hypot(*(q-p))); dep=dep*np.sqrt(1+sl*sl)*.88
        C.append(loft([[np.r_[x[i]+n*w,ax[i]+h*dep[i]][[0,2,1]] for w,h in((-.25,-1),(.25,-1),(.25,1),(-.25,1))] for i in range(len(t))]))
        for z,dr in((0,1),(1,-1)): b=p+(q-p)*z; y=np.interp(a0 if z==0 else a1,s_,ye[sd]); C.append(bar([*(b-d*dr*1.1),0][:1]+[y+.35]+[(b-d*dr*1.1)[1]],[(b+d*dr*.9)[0],y+.35,(b+d*dr*.9)[1]],.62,1.5))
        for k in range(1,10):
            z=k/10; b=p+(q-p)*z; y=np.interp(a0+z*(a1-a0),s_,ye[sd]); top_=y-.1+RISE*4*z*(1-z); C.append(bar([b[0],y+.1,b[1]],[b[0],top_,b[1]],.3,.26)) if top_-y>1.2 else None; crown[sd,k]=np.r_[b[0],top_-.05,b[1]]
        s=np.arange(0,43.); f=np.clip((s-a0)/(a1-a0),0,1); ln=p+(q-p)*f[:,None]; e=at(s,np.interp(s,s_,edge[sd])); outer=np.maximum(((ln-e)@n)+.45,.7); In=e+n*.32; Ou=e+n*outer[:,None]; C.append(strip(s,In,Ou,.2,.65,np.interp(s,s_,ye[sd])))
        for zz in(a0-1.5,a1+1.5): b=at(zz,np.interp(zz,s_,edge[sd])+sd*.55); y=float(np.interp(zz,s_,ye[sd])); T=bar([b[0],y+.45,b[1]],[b[0],y+1.45,b[1]],.05,.26); STR.append(T); w=T@np.r_[n[0],0,n[1]]; UVS.append(np.stack([(w-b@n)*2+T[...,1]*2,(w-b@n)*2+T[...,1]*2],-1))
    for k in range(3,8): C.append(bar(crown[-1,k],crown[1,k],.26,.4))
    low=min(crown[sd,3][1]-.25-np.interp(a0+.3*(a1-a0),s_,ye[sd]) for sd in(-1,1)); print('free height under the lowest cross beam %.2f m'%low); mesh('1WALL_OB_ARCH','' or 0,np.vstack(C)); mesh('OB_BOARD',2,np.vstack(STR),np.vstack(UVS),400.)
    # foot and cycle bridge north of it
    n=LINE[N][2]; J0=5; s=np.arange(0.,47.1,1.); e=at(s,np.interp(s,s_,edge[N])); yn=np.interp(s,s_,ye[N]); p,q,_,d=LINE[N]; f=(s-a0)/(a1-a0); ln=p+(q-p)*f[:,None]; I_=ln+n*.62; X_=ln+n*3.1
    CR=np.vstack([fine(A_((-2173.7,-6000.9),(-2175.1,-6000.5),(-2176.2,-5999.4),(-2176.6,-5997.8),(-2176.4,-5996.2),(-2175.6,-5994.9),(-2174.4,-5994.1)),.35),at(1.9,float(edge[N][2])+N*.02)[None],I_[3:4],I_[J0:J0+1],X_[J0:J0+1],A_((-2171.6,-6002.0),(-2172.1,-6002.7))]); g=np.isfinite(Y(CR)); W=CR[g]; w=Y(W); w0=W.mean(0); co=np.linalg.lstsq(np.c_[W-w0,np.ones(len(W))],w,rcond=None)[0]; res=np.c_[W-w0,np.ones(len(W))]@co-w; print('corner: points on asphalt',len(W),'plane fits within mm',np.abs(res*1000).max().round())
    yc=lambda q:(np.atleast_2d(q)-w0)@co[:2]+co[2]+.105; T=[]; off=yc((I_[J0]+X_[J0])/2)[0]-yn[J0]-.11; yn=yn+off*np.clip(1-(s-J0)/8,0,1); print('path height at the corner corrected by %.3f m'%off)
    walk_=[strip(s[J0:],I_[J0:],X_[J0:],.11,.5,yn[J0:])]; j=s>=41.5; walk_.append(strip(s[j],e[j],I_[j]+n*.02,.11,.3,yn[j])); FOOT=[np.array([I_[i],I_[i+1],X_[i+1],X_[i]]) for i in range(J0,len(s)-1)]+[np.array([e[i],e[i+1],I_[i+1],I_[i]]) for i in range(42,len(s)-1)]+ears(CR); FOOT=[x if area(x)>0 else x[::-1] for x in FOOT]
    for t in ears(CR): T.append(np.c_[t[:,0],yc(t),t[:,1]])
    T=np.array(T); fl=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,1]<0; T[fl]=T[fl][:,::-1]; cen=np.r_[CR.mean(0)[0],yc(CR.mean(0))[0],CR.mean(0)[1]]; K=[]
    for a,b in zip(CR,np.roll(CR,-1,0)): ya,yb=yc(a)[0],yc(b)[0]; K+=out([((a[0],ya,a[1]),(b[0],yb,b[1]),(b[0],yb-.4,b[1])),((a[0],ya,a[1]),(b[0],yb-.4,b[1]),(a[0],ya-.4,a[1]))],cen).tolist()
    mesh('1ROAD_C0W_OB',4,np.vstack([T]),lod=900.,k=.13); mesh('1ROAD_KTPAVE_OB',1,np.vstack(walk_+[np.array(K)]),lod=1500.)
    print('corner at the old pavement',np.round(yc(A_((-2173.7,-6000.9),(-2172.1,-6002.7))),2).tolist())
    R=[]
    for L_,a,b in((ln+n*.72,J0,41),(ln+n*2.98,J0,44)):
        Pt=[np.r_[L_[i][0],yn[i]+.11,L_[i][1]] for i in range(a,min(b,len(s)))]; up=lambda v,h:v+A_(0,h,0)
        for i in range(0,len(Pt)-1,2): R.append(bar(Pt[i],up(Pt[i],1.1),.05,.05))
        for h in(1.1,.75,.4): R+=[bar(up(Pt[i],h),up(Pt[min(i+2,len(Pt)-1)],h),.05,.05) for i in range(0,len(Pt)-1,2)]
    mesh('1WALL_OB_RAIL',0,np.vstack(R),lod=600.)
    # lines
    PA=[]; UP=.013
    def quad(c,y=None):
        c=np.asarray(c,float); y=Y(c)+UP if y is None else y
        if not np.isfinite(y).all(): print('   line off the asphalt',c.mean(0).round(1).tolist()); return
        v=np.c_[c[:,0],y,c[:,1]]; t=np.array([v[[0,1,2]],v[[0,2,3]]]); f=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1]<0; t[f]=t[f][:,::-1]; PA.append(t)
    def line(K,w=.12,dash=None,yy=None):
        K=fine(np.asarray(K,float),.4); t=np.gradient(K,axis=0); t/=np.hypot(*t.T)[:,None]; o=np.c_[-t[:,1],t[:,0]]*w/2; L=np.arange(len(K))*np.hypot(*(K[1]-K[0]))
        for i in range(len(K)-1):
            if dash is None or L[i]%sum(dash)<dash[0]-1e-6: quad([K[i]-o[i],K[i+1]-o[i+1],K[i+1]+o[i+1],K[i]+o[i]],None if yy is None else np.full(4,0.)+yy(i/(len(K)-1)))
    eN=float(edge[N][0]); eS=float(edge[-N][0]); z=np.linspace(0,1,7)[:,None]
    for a,b in zip(z[:-1],z[1:]): g=lambda x,l:at(np.array([x]),np.array([l]))[0]; la,lb=[float(.06*N+(eN-N*.35-.06*N)*k) for k in(a[0],b[0])]; quad([g(-1.3,la),g(-1.3,lb),g(-.9,lb),g(-.9,la)])      # stop line of the lane that comes off the bridge
    line(at(np.arange(-.9,7.2,.5),0.)); line(at(np.arange(9.,40.,.5),0.),dash=(1.6,3.2)); line(np.vstack([A_((-2172.65,-5979.4),(-2173.4,-5981.6),(-2174.1,-5983.4),(-2174.1,-5985.1),(-2173.3,-5986.4)),at(np.arange(2.,3.6,.5),eS+N*.22)]))
    line([(-2177.6,-5993.4),(-2174.2,-5982.2)],.2,(.4,.4));
    mid=(I_+X_)/2; k=list(range(J0+1,45))
    for i in k[::2]: a,b=mid[i],mid[i+1]; o=n*.05; v=yn[i]+.11+.008; vb=yn[i+1]+.11+.008; quad([a-o,b-o,b+o,a+o],A_(v,vb,vb,v))
    mesh('ROADLINES_OB',3,np.vstack(PA),np.vstack(PA)[:,:,[0,2]]*.5,900.,fl=(0,1,0))
    from scipy.spatial import cKDTree as KD; DECK=np.vstack([np.c_[I_[J0:],yn[J0:]+.11],np.c_[X_[J0:],yn[J0:]+.11],np.c_[(I_+X_)[J0:]/2,yn[J0:]+.11],np.c_[CR,yc(CR)],np.c_[at(s[42:],np.interp(s[42:],s_,edge[N])),yn[42:]+.11]]); dk=KD(DECK[:,:2])
    def sink(L):
        L=[np.array(x,float) for x in L]
        for x in L: x[...,1]=np.minimum(x[...,1],DECK[dk.query(x[...,[0,2]])[1],2]-.3)
        return L
    def inside(q): return np.array([any(all((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])>=0 for a,b in zip(f,np.roll(f,-1,0))) for f in FOOT) for p in np.atleast_2d(q)])
    n_=0
    for f in sorted(glob.glob(O+'c004_*.kn5')+glob.glob(O+'c100_*.kn5')):      # plants that would stand in the path
        if not re.search('_(grass|slope|under|near|more)',f): continue
        k=D.get(f) or read(f); ch=0
        for o,M,_ in list(walk(k.root)):
            if o.type!=2 or not len(o.i) or not re.match('SG_|KP_|SU_|KT_STONES',o.name): continue
            v=np.asarray(o.v,float); I=np.asarray(o.i).reshape(-1,3); m=v[I][:,:,:3].mean(1); near=(dk.query(m[:,[0,2]])[0]<3)&(m[:,1]>-129.4)
            if not near.any(): continue
            cc=comps(I,len(v)); bad=np.zeros(len(I),bool)
            for j in np.unique(cc[near]):
                w=v[np.unique(I[cc==j])][:,:3]; c=(w.min(0)+w.max(0))/2; bad|=(cc==j)&bool(inside(c[[0,2]])[0] and w[:,1].max()>DECK[dk.query(c[[0,2]])[1],2]-.1)
            if bad.any(): put(o,np.zeros((0,3,v.shape[1])),bad); ch+=1; n_+=int(bad.sum())
        if ch and not DRY and f not in D: save(f,k)
        elif ch and f in D: D[f].touched=1
    print('plants on the path taken away, triangles',n_)
    ab=[]      # concrete abutments under both ends of the path: they close the steep step of the bank
    for i0,i1 in((J0,J0+2),(39,41)): ab.append(loft([[np.r_[q[0],h,q[1]] for q,h in((I_[i]-n*.5,yn[i]-.2),(X_[i]+n*.35,yn[i]-.2),(X_[i]+n*.35,-135.3),(I_[i]-n*.5,-135.3))] for i in(i0,i1)]))
    mesh('OB_ABUT',0,np.vstack(ab))
    def write():
        fo='scratchpad/dj/c100_bridge.kn5' if DRY else O+'c100_bridge.kn5'; open(fo,'wb').write(head(5,list(TX.items()),ML)+root('c100_bridge',len(MESH))+b''.join(MESH)); read(fo,False); print('BRIDGE',fo)
    if 'patch' in sys.argv:      # a finished build: writes the bridge again; with the word bank also the bank under the path (from the clean files)
        for f,k in D.items():
            if 'ground' not in f: 
                if getattr(k,'touched',0) and not DRY: save(f,k)
                continue
            if 'bank' not in sys.argv or not os.path.exists('out/base14/'+os.path.basename(f)): continue
            B={o.name:o for o,_,_ in walk(read('out/base14/'+os.path.basename(f)).root) if o.type==2 and len(o.i)}; ch=0
            for o,M,_ in list(walk(k.root)):
                if o.type!=2 or not len(o.i) or not re.match('^1(GRASS|ROCK|GRAVEL)|^UL_BASE',o.name) or o.name not in B: continue
                b=B[o.name]; v=np.asarray(b.v,float); I=np.asarray(b.i).reshape(-1,3); c=v[I][:,:,:3]; m=c.mean(1); L=[]
                for t in np.flatnonzero((m[:,1]>-130.5)&(c[:,:,0].max(1)>-2178)&(c[:,:,0].min(1)<-2126)&(c[:,:,2].max(1)>-6014)&(c[:,:,2].min(1)<-5992)):
                    a_,_b=cut([v[I[t]]],FOOT); L+=sink(fan(a_)) if a_ else []
                if L and 'bank' in sys.argv: put(o,np.array(L).reshape(-1,3,v.shape[1]),np.zeros(np.asarray(o.i).size//3,bool)); ch+=1; print('  bank back',os.path.basename(f),o.name,len(L))
            if ch and not DRY: save(f,k)
        write(); sys.exit()
    # what goes
    gone={}; Yd=re.compile('^1ROAD_SY|^XR_'); q0,q1=A_(-2173,-6012),A_(-2136,-5983)
    for f,k in D.items():
        ch=0
        for o,M,_ in list(walk(k.root)):
            if o.type!=2 or not len(o.i): continue
            v=np.asarray(o.v,float); I=np.asarray(o.i).reshape(-1,3); c=v[I][:,:,:3]; m=c.mean(1); bad=np.zeros(len(I),bool)
            if not ((m[:,0]>BOX[0][0])&(m[:,0]<BOX[1][0])&(m[:,2]>BOX[0][1])&(m[:,2]<BOX[1][1])).any(): continue
            inb=(m[:,[0,2]]>q0).all(1)&(m[:,[0,2]]<q1).all(1)
            if Yd.match(o.name): bad|=inb&(m[:,1]<-131)      # yards laid into the river
            if o.name.startswith('1ROAD_KTPAVE'): bad|=inb&(m[:,1]>-130)
            if re.match('ROADLINES|KT_DECAL',o.name):
                cc=comps(I,len(v))
                for j in np.unique(cc[(m[:,0]>-2186)&(m[:,0]<-2172)&(m[:,2]>-5997)&(m[:,2]<-5982)]):
                    t=cc==j; p=c[t].reshape(-1,3); a,b=p.min(0),p.max(0); w=(b-a)[[0,2]].max()
                    if o.name.startswith('ROADLINES_01') and w<1.3 and a[0]>-2186 and (b[2]<-5982.5) and a[2]>-5996.2 and not(b[0]<-2182.9 and a[2]>-5990): bad|=t
                    if 'c004_more' in f and k.mats[o.mat].name=='KT_FLAT' and a[2]>-5996 and b[2]<-5991: bad|=t      # red strip of the cycle crossing that led into the lane
            if o.name.startswith('1WALL_CB'):      # railing: out to the line of the uprights
                import copy; from scipy.spatial import cKDTree; dd,i=cKDTree(r.P[:44]).query(v[:,[0,2]]); m_=(dd<4.6)&(i<43)&(v[:,1]>-130); l=((v[:,[0,2]]-r.P[i])*r.rt[i]).sum(1); g=np.zeros((len(v),2))
                for sd in(-1,1): p,q,n_,d=LINE[sd]; w=m_&(l*sd>0); g[w]=n_*(((p-v[w][:,[0,2]])@n_)[:,None]).clip(0,1.2)
                if m_.any(): o.v=np.array(o.v); o.v[:,[0,2]]+=g; ch+=1; gone['railing corners moved']=int(m_.sum())
            if 'c004_more' in f and k.mats[o.mat].name=='KT_DECAL': bad|=(m[:,0]>-2177.2)&(m[:,0]<-2174)&(m[:,2]>-6000)&(m[:,2]<-5996)      # bars of the crossing under the new corner
            if re.match('^1(GRASS|ROCK|GRAVEL)|^UL_BASE',o.name):
                keep=[]
                for t in np.flatnonzero((m[:,1]>-130.5)&(c[:,:,0].max(1)>-2178)&(c[:,:,0].min(1)<-2126)&(c[:,:,2].max(1)>-6014)&(c[:,:,2].min(1)<-5992)):
                    a_,b_=cut([v[I[t]]],FOOT)
                    if a_: bad[t]=1; keep+=fan(b_)+sink(fan(a_))      # the bank goes on under the path, only lower: cut away one saw the sky through it
                if bad.any(): put(o,np.array(keep).reshape(-1,3,v.shape[1]),bad); ch+=1; gone['ground cut']=gone.get('ground cut',0)+int(bad.sum()); bad[:]=False
            if getattr(k,'touched',0): ch+=1
            if bad.any(): put(o,np.zeros((0,3,v.shape[1])),bad); ch+=1; nm=re.sub(r'[_\d]+$','',o.name); gone[nm]=gone.get(nm,0)+int(bad.sum())
        if ch and not DRY: save(f,k)
    if DRY:      # what is left, for a look without the game
        import pickle; L=[]
        for f,k in D.items():
            for o,M,_ in walk(k.root):
                if o.type==2 and len(o.i) and not hasattr(o,'dead'):
                    T=np.asarray(o.v,float)[:,:3][np.asarray(o.i).reshape(-1,3)]; q=T[:,:,[0,2]]; w=((q.max(1)>BOX[0]-25)&(q.min(1)<BOX[1]+25)).all(1); w.any() and L.append((os.path.basename(f),o.name,k.mats[o.mat].name,T[w],o.lod))
        pickle.dump(L,open('scratchpad/dj/ob.pkl','wb'))
    print('taken away',gone); write()

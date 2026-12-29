# mouthblend.py [dry] : where asphalt of a yard, side road or bay begins right at the edge of the road, the worn surface of the road stopped at a knife-sharp line.  Here the road's own asphalt (same tint) runs out over it with a ragged fading border, and on bad road some cracks run on into it.
# All of the circle, Osojnica, Dole.  Only to be seen, never solid.  Runs after feeldata.py (reads out/feel) -> out/idrija_circle/c000_blend.kn5, c100_blend.kn5, c200_blend.kn5; in the road kit c000_blend.kn5
import sys,os,glob,zlib,struct,io; sys.path[:0]=['circle','scripts']; import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter1d as g1,gaussian_filter,uniform_filter1d
from feellib import *; from kn5full import read; from knlib import st,dds,mat; from streamlib import head,root
DRY='dry' in sys.argv; RN={'c':('c000','circle_road'),'o':('c100','c100_mroad'),'d':('c200','c200_mroad')}; W=3.4; rng=np.random.default_rng(19); crc=lambda m:zlib.crc32(m.encode())&0x7fffffff
def picture(im):      # 7 m along x 3.5 m out: colour of the asphalt, alpha 1 at the road, ragged, 0 at the far side
    a=np.asarray(im.convert('RGB').resize((2048,2048),Image.LANCZOS))[:1024]; h,w=a.shape[:2]; d=(np.arange(h)[:,None]+.5)/h*3.5; n=sum(k*(lambda z:(z-z.mean())/z.std())(gaussian_filter(rng.normal(size=(h,w)),s,mode=('reflect','wrap'))) for s,k in((95,.42),(38,.26),(13,.14),(3,.07)))
    x=np.clip((d+n*np.clip(d/.5,0,1)-.35)/1.9,0,1); al=(1-x*x*(3-2*x))*np.clip((3.3-d)/.5,0,1); return Image.fromarray(np.dstack([a,(al*250).astype('u1')]),'RGBA')
def runs(m,gap=0):
    k=np.flatnonzero(m); return [(b[0],b[-1]) for b in np.split(k,np.flatnonzero(np.diff(k)>1+gap)+1)] if len(k) else []
def strips(MESH,name,mt,V,Q,lod):      # quads (n,4 corners, x y z u v), pieces of at most 60 m along the road
    V=np.asarray(V,float)
    for c in np.unique(Q):
        v=V[Q==c].reshape(-1,5); U,w=np.unique(v.round(4),axis=0,return_inverse=True); w=np.ravel(w).reshape(-1,4); T=np.vstack([w[:,[0,1,2]],w[:,[0,2,3]]]); p=U[:,:3]; f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); T[f[:,1]<0]=T[f[:,1]<0][:,::-1]; T=T[np.linalg.norm(f,axis=1)>1e-6]
        n=np.zeros((len(U),3)); n[:,1]=1; g=np.c_[p,n,U[:,3:5],np.tile([1.,0,0],(len(U),1))].astype('<f4'); m=(p.min(0)+p.max(0))/2; MESH.append(struct.pack('<i',2)+st('%s_%04d'%(name,len(MESH)))+struct.pack('<ib',0,1)+struct.pack('<3b',0,1,1)+struct.pack('<i',len(g))+g.tobytes()+struct.pack('<i',T.size)+T.astype('<u2').tobytes()+struct.pack('<2i2f4fb',mt,0,0.,lod,*map(float,m),float(np.linalg.norm(p-m,axis=1).max()),1))
def make(k):
    r=Road(k); f,src=RN[k]; K=read(F+src+'.kn5') if os.path.exists(F+src+'.kn5') else read(F+'track_road.kn5'); AS={crc(m.name):m for m in K.mats if m.name.startswith('asphalt')}; im=Image.open(io.BytesIO(K.tex['asphalt.dds'][1]))
    s=np.arange(0,r.n-1,.5); D=np.r_[0,.12,.3,.55,.9,1.35,1.9,2.5,3.1,W]; nd=len(D); from scipy.spatial import cKDTree; t=cKDTree(r.P)
    def close(T): c=T[...,[0,2]]; d,i=t.query(c.mean(1),distance_upper_bound=30); w=np.hypot(*(c.max(1)-c.min(1)).T); return np.where(np.isfinite(d)&(d<9+w),i,-1)      # nearest metre of this road, -1: far from it
    RT,RM=TRI['road'],TRI['roadmat']; c=close(RT); o=np.argsort(c,kind='stable'); o=o[c[o]>=0]; RT,RM,RS=RT[o],RM[o],c[o]; OT=np.concatenate([TRI['pave'],TRI['grass'],TRI['sgrav']]); OT=OT[close(OT)>=0]
    def here(q,lim,z): u,v=np.searchsorted(RS,[z-25,z+25]); return top(RT[u:v],q,lim)[0] if v>u else np.full(len(q),np.nan)
    bad=np.zeros(r.n)
    for g in('web','long','crack'):
        T=TRI[g]
        if len(T): c=T[...,[0,2]].mean(1); d,i=t.query(c,distance_upper_bound=4.5); a=abs(np.cross(np.c_[(T[:,1]-T[:,0])[:,[0,2]],np.zeros(len(T))],np.c_[(T[:,2]-T[:,0])[:,[0,2]],np.zeros(len(T))])[:,2])/2; m=np.isfinite(d); np.add.at(bad,i[m],a[m])
    bad=uniform_filter1d(bad/5.,31); MESH=[]; ML=[]; TX={}; ix={}; tot=0; ncr=0; VV={}; CV=[]; CQ=[]
    for sd,e in((-1,r.lo),(1,r.hi)):
        E=np.interp(s,np.arange(r.n),e); q=r.at(np.repeat(s,nd),(E[:,None]+sd*D[None]).ravel()); inn=r.at(s,E-sd*.6); y0,i0=tops(RT,inn); lane=np.where(i0>=0,RM[np.maximum(i0,0)],-1)
        lim=np.repeat(y0,nd)+.45; y,i=tops(RT,q,np.nan_to_num(lim,nan=-1e9)); ma=np.where(i>=0,RM[np.maximum(i,0)],-1).reshape(-1,nd); y=y.reshape(-1,nd); yg,_=tops(OT,q,np.nan_to_num(lim,nan=-1e9)); yg=yg.reshape(-1,nd)
        on=np.isfinite(y)&(abs(y-y0[:,None])<.12+.13*D[None])&~(yg>y-.004); on=np.logical_and.accumulate(on|(D[None]<.2)&np.isfinite(y),1)      # asphalt without a break from the edge outwards
        yard=on[:,6]; B=np.interp(s,np.arange(r.n),bad); dif=np.array([(ma[j,3:7]!=lane[j]).mean()>.4 for j in range(len(s))])&(ma[:,4]>=0); ok=yard&np.isin(lane,list(AS))&(dif|(B>.12)); ok&=~(np.interp(s,np.arange(r.n),r.br)>.05)
        if k!='c' and not KIT: ok&=(s>34)&(s<r.n-34)
        for a,b in runs(ok,4):
            if b-a<4 or b-a>240: continue      # not whole lanes beside the road
            x_,c_=np.unique(lane[a:b+1][lane[a:b+1]>=0],return_counts=True); tint=int(x_[c_.argmax()]); tot+=(b-a)/2; pq=q.reshape(-1,nd,2)[a:b+1]; yy=y[a:b+1]; oo=on[a:b+1]; nn=s[a:b+1]
            d0=np.zeros(b-a+1); m=dif[a:b+1]; 
            for j in range(b-a):
                for h in range(nd-1):
                    if oo[j,h] and oo[j+1,h] and oo[j,h+1] and oo[j+1,h+1]:
                        VV.setdefault(tint,[]).append(([[pq[x][z][0],yy[x][z]+.0055,pq[x][z][1],nn[x]/7.-int(nn[0]/7.),min(.995,D[z]/3.5)] for x,z in((j,h),(j+1,h),(j+1,h+1),(j,h+1))],int(nn[0])//60))
            z=nn[0]+rng.uniform(.4,1.5)
            while z<nn[-1]-.5:      # cracks that run on
                p=float(np.interp(z,np.arange(r.n),bad)); j=int((z-nn[0])*2)
                if rng.random()<min(.85,p*2.2) and oo[j].sum()>6:
                    L=rng.uniform(1.3,min(3.2,D[oo[j].sum()-1])); u=np.linspace(-.5,L,int(L/.35)+3); sk=rng.normal(0,.35); v0=(5.5,6.1,6.7)[rng.integers(3)]; c=[]; w_=np.clip(np.minimum(np.arange(len(u)),(len(u)-1-np.arange(len(u)))/2),.08,1)*.5; ph=rng.random()
                    zz=z+(u+.5)*sk+.1*np.sin(u*2.1+ph*6); e_=float(np.interp(z,s,E)); pl,pr=[r.at(zz+x*w_/2,e_+sd*u) for x in(-1,1)]; yl,yr=[here(p_,np.full(len(p_),yy[j,0]+.5),int(z)) for p_ in(pl,pr)]
                    if np.isfinite(yl).all() and np.isfinite(yr).all() and abs(np.diff(yl)).max()<.12:
                        for x in range(len(u)-1): A=lambda P_l,Y,x_,v_:[P_l[x_][0],Y[x_]+.009,P_l[x_][1],u[x_]/8+ph,(v0+v_)/8]; CV.append([A(pl,yl,x,.3-.3*w_[x]*2+.0),A(pl,yl,x+1,.3-.3*w_[x+1]*2),A(pr,yr,x+1,.3+.3*w_[x+1]*2),A(pr,yr,x,.3+.3*w_[x]*2)]); CQ.append(int(z)//60)
                        ncr+=1
                z+=rng.uniform(1.2,3.6)
    for tint,L in VV.items():
        m=AS[tint]; pr=m.props; ML.append(mat('BM_'+m.name,'ksPerPixel',1,pr['ksAmbient'],pr['ksDiffuse'],pr['ksSpecular'],pr['ksSpecularEXP'],'c_mouth.dds')); strips(MESH,'XR_MOUTH',len(ML)-1,[x[0] for x in L],np.array([x[1] for x in L]),240.)
    if VV: TX['c_mouth.dds']=(1,dds(picture(im),'DXT5',0))
    if CV:
        w=next((x for x in sorted(glob.glob(F+'*_wear.kn5')) if any(m.name=='WO_CRACK' for m in read(x,False).mats)),None); kw=read(w); m=next(m for m in kw.mats if m.name=='WO_CRACK'); ML.append(m.raw); [TX.__setitem__(t,kw.tex[t]) for t in m.samp.values()]; strips(MESH,'XR_CRACK_L',len(ML)-1,CV,np.array(CQ),170.)
    print(NM[k],'yards and side roads beside the lane: %.0f m, cracks run on %d, meshes %d, tints %s'%(tot,ncr,len(MESH),[AS[t].name for t in VV]),flush=True)
    if MESH: o=('out/feel/' if DRY else F)+f+'_blend.kn5'; open(o,'wb').write(head(5,list(TX.items()),ML)+root(f+'_blend',len(MESH))+b''.join(MESH)); read(o,False)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(make,[k for k in('c','o','d') if k in NM]))

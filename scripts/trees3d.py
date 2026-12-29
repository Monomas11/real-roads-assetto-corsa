# real 3D trees near the road (out/idrija_trees.kn5): each tree unique; flat versions only from far away. Base files get those trees removed (out/k_details.kn5, out/k_main.kn5)
import sys,io,contextlib,re,struct,math,pickle; sys.path.insert(0,'scripts')
with contextlib.redirect_stdout(io.StringIO()): from warp import *
from PIL import Image; from knlib import dds,mat,st
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from collections import defaultdict
NEAR,FARSW=40.,150.; r=np.random.default_rng(12)
def parts(k,rx):
    out=[]
    for o,_,_ in walk(k.root):
        if o.type!=2 or not re.match(rx,o.name): continue
        V=o.v.astype(float); I=o.i.astype(int); m=len(V); c=connected_components(coo_matrix((np.ones(len(I)*2),(np.r_[I[:,0],I[:,1]],np.r_[I[:,1],I[:,2]])),(m,m)))[1]; od=np.argsort(c,kind='stable'); cs=c[od]; b=np.r_[0,np.where(np.diff(cs))[0]+1,m]; tc=c[I[:,0]]; to=np.argsort(tc,kind='stable'); ts=tc[to]; lb=np.searchsorted(ts,np.arange(c.max()+1)); rb=np.searchsorted(ts,np.arange(c.max()+1),'right')
        for q in range(len(b)-1):
            j=od[b[q]:b[q+1]]
            if len(j)<4: continue
            cc=cs[b[q]]; out.append((o,j,to[lb[cc]:rb[cc]],V[j]))
    return out
def trees(k,rx):
    T=defaultdict(list)
    for p in parts(k,rx): v=p[3]; T[tuple(np.round([v[:,0].mean(),v[:,2].mean()],1))].append(p)
    return T
def off(o,buf0): return o.v.__array_interface__['data'][0]-buf0
kd,km=read('out/i_details.kn5'),read('out/j_main.kn5')
D,S=trees(kd,'DET_TREE'),trees(km,'TREES_SPRUCE'); print('broadleaf',len(D),'spruce',len(S))
from collections import Counter
CELLS=defaultdict(list)   # near tier meshes and far cards per 45 m cell
class M:                  # growing mesh
    def __init__(s): s.v=[];s.i=[];s.n=0
    def add(s,v,i): s.v.append(v.astype('f4')); s.i.append(np.asarray(i)+s.n); s.n+=len(v)
MS=defaultdict(M)
def V11(p,nn,uv,tg=None): 
    nn=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); t=np.cross(nn,[0,1,.01]) if tg is None else tg; t=t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9); return np.c_[p,nn,uv,t]
def tube(m,a,b,ra,rb,col,sides=6,vlen=None):      # tapered branch from a to b
    ax=b-a; L=np.linalg.norm(ax); ax/=L; u=np.cross(ax,[0,0,1.] if abs(ax[2])<.8 else [1.,0,0]); u/=np.linalg.norm(u); w=np.cross(ax,u); th=np.linspace(0,2*np.pi,sides+1); d=np.cos(th)[:,None]*u+np.sin(th)[:,None]*w; uv0=(col+.04+.92*np.linspace(0,1,sides+1))/4; k=max(ra*2.5,.12)*4
    p=np.r_[a+d*ra,b+d*rb]; uv=np.r_[np.c_[uv0,np.zeros(sides+1)],np.c_[uv0,np.full(sides+1,-L/k)]]; I=[]
    for q in range(sides): I+=[[q,sides+1+q,q+1],[q+1,sides+1+q,sides+2+q]]
    I=np.array(I); f=np.cross(p[I[0,1]]-p[I[0,0]],p[I[0,2]]-p[I[0,0]]); 
    if f@(d[0]+d[1])<0: I=I[:,::-1]
    m.add(V11(p,np.r_[d,d],uv),I)
def quads(m,c,ax,up,nrm,w,h,cell,flip):    # c = bottom middle; ax,up unit vectors; double sided
    n_=len(c); p=np.stack([c-ax*w[:,None]/2,c+ax*w[:,None]/2,c+ax*w[:,None]/2+up*h[:,None],c-ax*w[:,None]/2+up*h[:,None]],1).reshape(-1,3); cx,cy=cell%4,cell//4; a=np.where(flip,1-.012,.012); b=1-a; u=np.stack([a,b,b,a],1); v=np.tile([.99,.99,.01,.01],(n_,1)); uv=np.stack([(cx[:,None]+u)/4,(cy[:,None]+v)/4],2).reshape(-1,2)
    I=(np.arange(n_)[:,None,None]*4+np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]])).reshape(-1,3); m.add(V11(p,nrm.reshape(-1,3),uv),I)
_e=np.load('scratchpad/edge2.npz'); ELO,EHI=_e['lo'],_e['hi']
def clear(p,rad):      # True where a leaf fan stays out of the driving space (4.7 m high over the asphalt and 0.35 m beside it)
    d,s=tr.query(p[:,[0,2]]); l=np.einsum('ab,ab->a',p[:,[0,2]]-P[s][:,[0,2]],rt[s]); y=p[:,1]-P[s][:,1]; return ~((d<14)&(l>ELO[s]-.35-rad*.6)&(l<EHI[s]+.35+rad*.6)&(y-rad*.6<4.7)&(y>-1.5))
def rnd(n_): q=r.normal(size=(n_,3)); return q/np.linalg.norm(q,axis=1,keepdims=True)
KIND={0:0,1:1,2:0,3:4,4:3,5:5,6:2,7:3}; BK={0:0,1:1,2:1,3:1,4:3,5:0}
def broad(ml,mb,b,H,Wd,cell,nq):
    kind=KIND[cell]; bc=BK[kind]; R=min(Wd/2,H*.40)*1.02; lo=H*r.uniform(.10,.20); cy=(lo+H)/2; ry=(H-lo)/2; lean=r.normal(0,.025,2)*H; top=b+np.array([lean[0],H*.82,lean[1]]); r0=.045+.0135*H; mid=b+np.array([lean[0]*.3+r.normal(0,.12),H*.36,lean[1]*.3+r.normal(0,.12)])
    tube(mb,b-np.array([0,.5,0]),b+np.array([0,.35,0]),r0*1.55,r0*1.05,bc); tube(mb,b+np.array([0,.33,0]),mid,r0*1.05,r0*.74,bc); tube(mb,mid,top,r0*.74,r0*.16,bc,5)
    nq=int(np.clip(nq*R*H/60,nq*.35,nq*1.6)); nb=int(np.clip(9+R*H/9,10,22)); yy=np.linspace(-.94,.94,nb)+r.normal(0,.04,nb); az=np.arange(nb)*2.4+r.uniform(0,6)+r.normal(0,.3,nb); prof=np.sqrt(np.clip(1-np.abs(yy)**2.4,.02,1))*(1-.16*yy)
    q=r.uniform(.45,.80,nb); C=np.c_[np.cos(az)*R*prof*q,yy*ry*.90,np.sin(az)*R*prof*q]+b+np.array([lean[0]*.7,cy,lean[1]*.7]); sz=R*r.uniform(.32,.50,nb)*(1-.22*np.abs(yy)); fl_=np.array([1,r.uniform(.68,.9),1])
    for j in range(nb):
        yb=np.clip(C[j,1]-b[1]-R*r.uniform(.3,.7),lo*.8,H*.74); f=yb/(H*.82); s0=b+np.array([lean[0]*f,yb,lean[1]*f]); rb=r0*(.40-.24*f)
        if np.linalg.norm(C[j]-s0)>.4 and (j%2==0 or nq>200): tube(mb,s0,C[j],rb,rb*.25,bc,4)
    k=r.choice(nb,nq,p=sz**2/(sz**2).sum()); d=rnd(nq); d[:,1]=np.abs(d[:,1])*np.where(r.random(nq)<.72,1,-1); rad=r.uniform(.35,1.08,nq); p=C[k]+d*(sz[k]*rad)[:,None]*fl_; cen=b+np.array([lean[0]*.6,cy-ry*.2,lean[1]*.6]); out=p-cen; out/=np.linalg.norm(out,axis=1,keepdims=True)
    nn=out*.5+d*.6+rnd(nq)*.75; nn/=np.linalg.norm(nn,axis=1,keepdims=True); g=np.array([0,.45,0])+out*.3+rnd(nq)*.8; up=g-nn*(g*nn).sum(1,keepdims=True); up/=np.linalg.norm(up,axis=1,keepdims=True); ax=np.cross(up,nn); s=np.clip(R*r.uniform(.22,.40,nq)*(330/nq)**.33,.5,2.7)
    dark=(rad<.62)|(d[:,1]<-.15)|((d[:,1]<.25)&(r.random(nq)<.35)); sh=out*.35+d*.75+np.array([0,.30,0]); N4=np.repeat(sh[:,None],4,1)+np.stack([-ax*.25,ax*.25,ax*.25+up*.2,-ax*.25+up*.2],1)
    k_=clear(p,s*.5); quads(ml,(p-up*s[:,None]*.5)[k_],ax[k_],up[k_],N4[k_],s[k_],s[k_],np.where(dark,kind+8,kind)[k_],(r.random(nq)<.5)[k_])
def spruce(ml,mb,b,H,Wd,nf):
    R=min(Wd*.5,H*.23); r0=.04+.0125*H; tube(mb,b-np.array([0,.5,0]),b+np.array([0,H*.5,0]),r0*1.15,r0*.6,2); tube(mb,b+np.array([0,H*.5,0]),b+np.array([0,H*.99,0]),r0*.6,.012,2,4)
    nf=int(np.clip(nf*(R*H/60)**.6,nf*.5,nf*1.5)); t0=r.uniform(.03,.09); q=(np.arange(nf)+r.uniform(0,1,nf))/nf; t=1-(1-t0)*np.sqrt(1-q*.985)*1.0; t=np.clip(t0+(t-t.min())/(t.max()-t.min())*(.975-t0),t0,.975); az=np.arange(nf)*2.39996+r.normal(0,.25,nf)
    L=R*((1-t)/(1-t0))**.80*r.uniform(.72,1.16,nf)+.22; dr=np.radians(-30+58*t**1.3+r.normal(0,8,nf)); D_=np.c_[np.cos(az)*np.cos(dr),np.sin(dr),np.sin(az)*np.cos(dr)]; side=np.c_[-np.sin(az),np.zeros(nf),np.cos(az)]; o=b+np.c_[np.zeros(nf),H*t,np.zeros(nf)]; nrm=np.cross(D_,side); nrm*=np.sign(nrm[:,1:2]+1e-9)
    # brighter live tips above, dark undersides: second, slightly lower and shorter dark frond
    P_=[];AX=[];UP=[];NN=[];WW=[];HH=[];CE=[]; e=np.c_[np.cos(az),np.zeros(nf),np.sin(az)]
    for sg in(-1,1):
        ro=np.radians(r.uniform(18,58,nf)); wv=side*np.cos(ro)[:,None]*sg-nrm*np.sin(ro)[:,None]; w=L*r.uniform(.30,.44,nf)+.14; lw=r.random(nf)<.30; P_.append(o+wv*w[:,None]*.49-np.where(lw,.1*L,0)[:,None]*np.array([0,1,0])); AX.append(wv*sg); UP.append(D_); WW.append(w); HH.append(L*np.where(lw,.85,1)); CE.append((np.where(lw,14,6)+r.integers(0,2,nf))*10+(0 if sg<0 else 1)); up0=wv*.35+nrm*.55; NN.append(np.stack([up0+e*.2,up0+e*.2,up0+e*.7,up0+e*.7],1))
    c,ax,up,w,h,ce,N4=[np.concatenate(q) for q in(P_,AX,UP,WW,HH,CE,NN)]; k_=clear(c+up*h[:,None]*.6,h*.45); c,ax,up,w,h,ce,N4=[q[k_] for q in(c,ax,up,w,h,ce,N4)]; n_=len(c); p=np.stack([c-ax*w[:,None]/2,c+ax*w[:,None]/2,c+ax*w[:,None]/2+up*h[:,None],c-ax*w[:,None]/2+up*h[:,None]],1).reshape(-1,3); cl,hf=ce//10,ce%10; cx,cy=cl%4,cl//4; a=np.where(hf==0,.115,.5); b_=np.where(hf==0,.5,.885); u=np.stack([a,b_,b_,a],1); v=np.tile([.99,.99,.01,.01],(n_,1)); uv=np.stack([(cx[:,None]+u)/4,(cy[:,None]+v)/4],2).reshape(-1,2); I=(np.arange(n_)[:,None,None]*4+np.array([[0,1,2],[0,2,3],[0,2,1],[0,3,2]])).reshape(-1,3); ml.add(V11(p,N4.reshape(-1,3),uv),I)
if __name__=='__main__':
    LEAF=np.load('scratchpad/leaf_atlas.npy'); BARK=np.load('scratchpad/bark.npy'); cnt=Counter(); kill={'d':defaultdict(list),'m':defaultdict(list)}; turn={'d':defaultdict(list),'m':defaultdict(list)}; gone=[]; Pt=P[:,[0,2]]; tang=np.gradient(Pt,axis=0); tang/=np.linalg.norm(tang,axis=1)[:,None]
    for lab,TT,k in(('d',D,kd),('m',S,km)):
        for (x,zz),pp in TT.items():
            d,s=tr.query([x,zz]); allv=np.vstack([q[3] for q in pp]); b=np.array([x,allv[:,1].min(),zz]); H=np.ptp(allv[:,1]); Wd=max(np.hypot(np.ptp(q[3][:,0]),np.ptp(q[3][:,2])) for q in pp)
            ls=([x,zz]-Pt[s])@rt[s]
            if d<12 and ELO[s]-.9<ls<EHI[s]+.9 and abs(b[1]-P[s][1])<2.5:
                cnt[lab+' removed, stood in the road']+=1; gone.append((int(s),round(float(ls),1)))
                for o,j,ti,v in pp: kill[lab][id(o)].append((o,ti))
                continue
            if d>=NEAR:   # far trees keep their pictures, but no longer turn a thin edge to the road
                f=Pt[s]-[x,zz]; turn[lab][id(pp[0][0])].append((pp,math.atan2(f[1],f[0]))); cnt[lab+' turned']+=1; continue
            key=(int(x//45),int(zz//45)); tier=0 if d<20 else 1; ml,mb=MS[key,'L'],MS[key,'B']
            if lab=='d': cell=int(np.clip((pp[0][3][:,6].mean())*8,0,7.99)); broad(ml,mb,b,H,Wd,cell,(430,170)[tier])
            else: spruce(ml,mb,b,H,Wd,(230,105)[tier])
            cnt[lab+' 3D tier%d'%tier]+=1; g=math.atan2(tang[s][1],tang[s][0]); mc=MS[key,'C'+lab]; uniq={}
            for o,j,ti,v in pp: uniq.setdefault((round(v[:,0].min(),1),round(v[:,2].min(),1),round(v[:,6].min(),2)),[]).append((o,j,ti,v))
            for e,q in enumerate(uniq.values()):   # far card: planes turned towards somebody driving up or down the road
                v=q[0][3].copy(); a=g+(-1 if e%2 else 1)*math.radians(28)+math.pi/2; rel=np.hypot(v[:,0]-x,v[:,2]-zz)*np.sign((v[:,0]-x)*(v[:,0].max()-v[:,0].min()+1e-9)*np.sign(v[0,0]-v[1,0]+1e-9)+(v[:,2]-zz)*np.sign(v[0,2]-v[1,2]+1e-9)*(np.ptp(v[:,2])+1e-9)); hw=np.abs(rel).max(); sg=np.where(v[:,6]>v[:,6].mean(),1,-1); v[:,0]=x+math.cos(a)*hw*sg; v[:,2]=zz+math.sin(a)*hw*sg; v[:,3:6]=[0,.8,0]+np.c_[math.cos(a)*sg*.5,sg*0,math.sin(a)*sg*.5]; v[:,3:6]/=np.linalg.norm(v[:,3:6],axis=1)[:,None]; od=np.lexsort((v[:,6],-v[:,7])); v=v[od]; mc.add(v,[[0,1,3],[0,3,2],[0,3,1],[0,2,3]])
            for o,j,ti,v in pp: kill[lab][id(o)].append((o,ti))
    print(dict(cnt),gone[:30])
    # edit the base files in place: drop trees that are now 3D, turn the far cards
    for lab,k,src,dst in(('d',kd,'out/i_details.kn5','out/k_details.kn5'),('m',km,'out/j_main.kn5','out/k_main.kn5')):
        raw=bytearray(open(src,'rb').read()); base=None
        O=[o for o,_,_ in walk(k.root) if o.type==2]; o0=O[0]; a0=o0.v.__array_interface__['data'][0]; pos=raw.find(o0.v.tobytes()[:400]); buf0=a0-pos
        for o in O:
            of=off(o,buf0); 
            if id(o) in turn[lab]:
                v=o.v.copy()
                for pp,g in turn[lab][id(o)]:
                    x,zz=np.vstack([q[3] for q in pp])[:,[0,2]].mean(0); us=[]
                    for oo,j,ti,vv in pp:
                        ky=(round(vv[:,0].min(),1),round(vv[:,2].min(),1)); 
                        if ky not in us: us.append(ky)
                        a=g+(-1 if us.index(ky)%2 else 1)*math.radians(27)+math.pi/2; hw=np.hypot(vv[:,0]-x,vv[:,2]-zz).max(); sg=np.where(vv[:,6]>vv[:,6].mean(),1,-1); v[j,0]=x+math.cos(a)*hw*sg; v[j,2]=zz+math.sin(a)*hw*sg
                assert raw[of:of+64]==o.v.tobytes()[:64]; raw[of:of+v.nbytes]=v.tobytes()
            if id(o) in kill[lab]:
                I=o.i.copy(); I[np.concatenate([q[1] for q in kill[lab][id(o)]])]=0; at=of+o.v.nbytes+4; assert raw[at:at+32]==o.i.tobytes()[:32]; raw[at:at+I.nbytes]=I.tobytes()
        open(dst,'wb').write(raw); read(dst)
    imd=kd.tex[[m for m in kd.mats if m.name=='DET_TREE'][0].samp['txDiffuse']][1]; ims=km.tex[[m for m in km.mats if m.name=='tree_spruce'][0].samp['txDiffuse']][1]; pd_=[m for m in kd.mats if m.name=='DET_TREE'][0].props; ps_=[m for m in km.mats if m.name=='tree_spruce'][0].props; print('card brightness',{q:round(v,2) for q,v in pd_.items()},{q:round(v,2) for q,v in ps_.items()})
    TEX={'t3_leaf.dds':dds(Image.fromarray(LEAF,'RGBA'),'DXT5',1),'t3_bark.dds':dds(Image.fromarray(BARK),'DXT1'),'t3_cards_b.dds':imd,'t3_cards_s.dds':ims}
    MT=[mat('T3_LEAF','ksTree',0,.33,.12,0,10,'t3_leaf.dds'),mat('T3_BARK','ksPerPixel',0,.16,.22,.01,6,'t3_bark.dds'),mat('T3_CARDB','ksTree',0,pd_['ksAmbient'],pd_['ksDiffuse'],0,10,'t3_cards_b.dds'),mat('T3_CARDS','ksTree',0,ps_['ksAmbient'],ps_['ksDiffuse'],0,10,'t3_cards_s.dds')]
    MI={'L':0,'B':1,'Cd':2,'Cm':3}; nodes=[]; PK=[]; tot=Counter(); size=0
    cells=sorted({a for a,_ in MS})
    for key in cells:
        av=np.vstack([np.vstack(MS[key,q].v)[:,:3] for q in MI if (key,q) in MS and MS[key,q].n]); cc=(av.min(0)+av.max(0))/2; rr=np.linalg.norm(av-cc,axis=1).max()
        for q in MI:
            if (key,q) not in MS or not MS[key,q].n: continue
            V=np.vstack(MS[key,q].v).astype('<f4'); F=np.vstack(MS[key,q].i); assert np.isfinite(V).all(); at=part=0; lod=(0,FARSW) if q in 'LB' else (FARSW-4,700)
            while at<len(F):
                e=min(len(F),at+90000)
                while True:
                    w,inv=np.unique(F[at:e],return_inverse=True)
                    if len(w)<=65000: break
                    e=at+(e-at)*3//4//4*4
                f=inv.reshape(-1,3).astype('<u2'); v=V[w]; at=e; part+=1; tot[q]+=len(f); PK.append((MI[q],v,f.astype(int),lod,cc))
                nodes.append(struct.pack('<i',2)+st('T3_%s_%d_%d_%d'%(q,key[0]+99,key[1]+99,part))+struct.pack('<ib',0,1)+struct.pack('<3b',int(q in 'LB'),1,0)+struct.pack('<i',len(v))+v.tobytes()+struct.pack('<i',f.size)+f.tobytes()+struct.pack('<2i2f4fb',MI[q],0,*lod,*cc,rr,1))
    root=struct.pack('<i',1)+st('idrija_trees')+struct.pack('<ib',len(nodes),1)+np.eye(4).astype('<f4').tobytes()+b''.join(nodes)
    data=b'sc6969'+struct.pack('<2i',5,len(TEX))+b''.join(struct.pack('<i',1)+st(q)+struct.pack('<i',len(t))+t for q,t in TEX.items())+struct.pack('<i',len(MT))+b''.join(MT)+root; open('out/idrija_trees.kn5','wb').write(data); read('out/idrija_trees.kn5'); print('file MB %.0f meshes %d'%(len(data)/1e6,len(nodes)),dict(tot))
    pickle.dump((PK,LEAF[::4,::4],BARK),open('scratchpad/t3.pkl','wb'),protocol=4)
    N=[sum(len(i) for m,v,i,l,c in PK if l[0]<=np.linalg.norm(c-P[s])<l[1]) for s in range(0,n,100)]; print('triangles at one spot: typical %d most %d'%(np.median(N),max(N)))

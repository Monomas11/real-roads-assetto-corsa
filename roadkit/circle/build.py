# build.py : data/ground.npz -> game files in out/track (road, ground, bridges, lines, barriers).  "part" = the test piece
import sys,time; sys.path.insert(0,'circle'); from world import *; from kw import Kn,v11,weld; from knlib import dds; from kn5full import read; import os; from scipy.ndimage import uniform_filter1d as uf,median_filter as mf
PART='part' in sys.argv; g_=np.load('data/ground%s.npz'%('_part' if PART else '')); P3,T,cl,nn=[g_[k] for k in('P','T','cl','nn')]; O='out/%s/'%('part' if PART else 'track'); os.makedirs(O,exist_ok=True); LOOK=pickle.load(open('data/v33_ground_look.pkl','rb')); t0=time.time()
def mats(*ns): return {LOOK[a][1]:LOOK[a][2] for a in ns},[(a,'ksPerPixel',0,*[LOOK[a][0][k] for k in('ksAmbient','ksDiffuse','ksSpecular','ksSpecularEXP')],LOOK[a][1]) for a in ns]
r=np.random.default_rng(1); c_=np.clip(150+g1(g1(r.normal(0,40,(256,256)),2,axis=0,mode='wrap'),2,axis=1,mode='wrap')+r.normal(0,5,(256,256)),0,255); own=dict(CONCRETE=dds(Image.fromarray(np.stack([c_,c_*.985,c_*.95],-1).astype('u1')),'DXT1'),STRIPE=dds(Image.fromarray(np.where((np.arange(64)<32)[None,:,None],np.array([190,28,24]),np.array([225,225,220])).repeat(64,0).astype('u1')),'DXT1'))
# height of the finished road at any point
_c3=P3[T].mean(1); _w=np.where(np.isin(cl,['side','grav']))[0]; _s,_l,_d=proj(_c3[_w][:,[0,2]],16); _g=np.cross(P3[T[_w]][:,1]-P3[T[_w]][:,0],P3[T[_w]][:,2]-P3[T[_w]][:,0]); _ny=abs(_g[:,1])/np.maximum(np.linalg.norm(_g,axis=1),1e-9); _a=np.maximum(it(lo,_s)-_l,_l-it(hi,_s))
_u=(it(BR.astype(float),_s)>.05)&(_d<18)&(_c3[_w][:,1]<roady(_s,_l)-.5)&((_a<4.5)|(_ny<.88))|(it(BR.astype(float),_s)>.05)&(_d<18)&(_a<8)&(_c3[_w][:,1]<roady(_s,_l)-1.2); cl=cl.copy(); _nb=(it(BR.astype(float),_s)>.02)&(_d<30); _wn=_w[_nb]; _un,_iv=np.unique(np.round(P3[T[_wn]].reshape(-1,3)*100).astype(np.int64),axis=0,return_inverse=True); _iv=_iv.ravel().reshape(-1,3)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
_cc=connected_components(coo_matrix((np.ones(2*len(_iv)),(np.r_[_iv[:,0],_iv[:,1]],np.r_[_iv[:,1],_iv[:,2]])),shape=(len(_un),)*2),False)[1][_iv[:,0]]; _ar=np.bincount(_cc,np.linalg.norm(_g[_nb],axis=1)/2); _lo=np.zeros(len(_w),bool); _lo[np.where(_nb)[0]]=(_ar[_cc]<14)&(_c3[_wn][:,1]<roady(_s[_nb],_l[_nb])-.4); _u|=_lo
cl[_w[_u]]='under'; print('steep bank beside bridges back to ground',int(_u.sum()))      # pavement areas laid over the bank gave grey spikes
RT=T[np.isin(cl,['road','side','grav'])]; ctr=cKDTree(P3[RT][:,:,[0,2]].mean(1))
def gnd(q):
    q=np.atleast_2d(q); y=np.full(len(q),np.nan)
    for K in(8,40):
        t=np.where(np.isnan(y))[0]
        if not len(t): break
        J=ctr.query(q[t],k=K,workers=8)[1]; V=P3[RT[J]]; A,B,C=V[:,:,0],V[:,:,1],V[:,:,2]; x=q[t][:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); h=ok.any(1); w=ok.argmax(1); i=np.arange(len(t)); Y=u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1]; y[t[h]]=Y[i,w][h]
    s,l,d=proj(q,8); b=it(DECK,s)>.5; b&=d<9; y[b]=np.fmax(np.where(np.isnan(y[b]),-1e9,y[b]),roady(s[b],l[b])+.006); return y
sp=np.where(np.diff(np.r_[0,BR.astype(int),0]))[0].reshape(-1,2); DECK=np.zeros(n); 
for a,b in sp: DECK[max(0,a-3):b+3]=1


def strip(K,name,mt,A,B,fl=(0,1,0),lod=(0,3000),uv=.25):      # ribbon between two rows of 3D points, seen from both sides when asked
    m=len(A); V=np.vstack([A,B]); i=np.arange(m-1); I=np.vstack([np.c_[i,i+1,i+m],np.c_[i+1,i+m+1,i+m]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=1))]; w=np.linalg.norm(B-A,axis=1); U=np.vstack([np.c_[L,0*L],np.c_[L,w]])*uv; f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]]); N=np.zeros_like(V); [np.add.at(N,I[:,k],f) for k in range(3)]; K.add(name,mt,v11(V,N,U),I,lod,fl)
R=Kn(110); GK=Kn(220)
def put(K,name,mt,sel,uvf,cell,lod=(0,3000)):
    if not sel.any(): return
    if name in('1ROAD_CS','1GRAVEL_C'):      # side roads and yards: patches at different heights in one mesh are not drawn when seen from the lower one (km 6.65, sky through the ground)
        h=np.floor(P3[T[sel]][:,:,1].mean(1)/8).astype(int)
        if len(np.unique(h))>1:
            w=np.where(sel)[0]
            for u in np.unique(h): m_=np.zeros(len(T),bool); m_[w[h==u]]=1; K.cell=cell; nm_=name+'H%d'%(u%7); F=T[m_]; X=P3[F].reshape(-1,3); V,I=weld(np.c_[X,nn[F].reshape(-1,3),uvf(X)].reshape(-1,3,8)); K.add(nm_,mt,v11(V[:,:3],V[:,3:6],V[:,6:8]),I,lod)
            return
    K.cell=cell; F=T[sel]; X=P3[F].reshape(-1,3); V,I=weld(np.c_[X,nn[F].reshape(-1,3),uvf(X)].reshape(-1,3,8)); K.add(name,mt,v11(V[:,:3],V[:,3:6],V[:,6:8]),I,lod)
pl=lambda a:(lambda X:np.c_[X[:,0],X[:,2]]*a)
def uroad(X): s,l,_=proj(X[:,[0,2]],8); v=s/7.; return np.c_[l/7.,v-np.repeat(np.floor(v.reshape(-1,3).min(1)/64)*64,3)]
TONES={'dark':.74,'mid':.87,'normal':1.,'light':1.14,'pale':1.28}; tone_=np.ones(n)      # colour of the asphalt, from circle/roads_NAME.py
for a_,b_,k_ in RD.get('TONE'): tone_[int(a_):int(b_)]=TONES[k_]
def aname(v): return 'asphalt' if abs(v-1)<.01 else 'asphalt_%d'%round(v*100)
def amats():
    TX,MT=mats('asphalt'); m=MT[0]; return TX,[m]+[(aname(v),m[1],m[2],m[3]*v,m[4]*v,*m[5:]) for v in TONES.values() if v!=1.]
_ts=tone_[np.clip(tr.query(P3[T].mean(1)[:,[0,2]],workers=16)[1],0,n-1)]
P1_=P3; P3=np.array(P3,float); s_h,l_h,d_h=proj(P3[:,[0,2]],8); l_h=l_h-it(LC,s_h)
for a_,b_,l0_,l1_,y_ in(): m_=(s_h>a_)&(s_h<b_)&(l_h>l0_)&(l_h<l1_)&(d_h<12); P3[m_,1]=np.minimum(P3[m_,1],it(RY,s_h[m_])+y_)      # asphalt that climbed up beside a bridge end stays below the pavement
for v_ in TONES.values(): put(R,'1ROAD_C',aname(v_),(cl=='road')&(abs(_ts-v_)<.01),uroad,110);
put(R,'1ROAD_CS','asphalt',cl=='side',pl(1/7.),110); P3=P1_; put(R,'1GRAVEL_C','gravel_yard',cl=='grav',pl(.25),110)
cl0_=cl.copy(); import sections as SE_; done_=[k for k in SE_.SECTIONS if os.path.exists('out/track/%s_ground.kn5'%k)] if not PART else []      # finished sections bring their own ground
if done_:
    _d,_j=tr.query(P3[T].mean(1)[:,[0,2]],workers=16); own_g=SE_.insec(_j,_d,done_)&np.isin(cl,['grass','far','rock']); cl=np.where(own_g,'sect',cl); print('ground left to sections',done_,int(own_g.sum()))
P0_=P3; P3=tuck(np.array(P3,float)); put(GK,'1GRASS_C','FD_LUSH',np.isin(cl,['grass','under']),pl(1/14.4),220); put(GK,'1ROCK_C','rock',cl=='rock',pl(.2),220); put(GK,'1GRASS_CFAR','FD_LUSH',cl=='far',pl(1/40.),900,(0,20000)); P3=P0_      # everything after this measures the real surface
ISL_=np.zeros(n,bool)      # inner side of the roundabouts stays as it is
for x_,z_,r_ in RING: ISL_|=np.hypot(XP[:,0]-x_,XP[:,1]-z_)<r_+3
# smooth asphalt edge: a 0.6 m ribbon along both edges covers the notches where the triangles of ground and road meet unevenly
if not PART:
    for ed,sg in((lo,-1),(hi,1)):
        for a in range(0,n-2,400):
            s=np.arange(a,min(n-1.5,a+400.01),1.); e=it(ed,s); q0,q1=at(s,e-sg*.6),at(s,e); A=np.c_[q0[:,0],roady(s,e-sg*.6)+.004,q0[:,1]]; B=np.c_[q1[:,0],roady(s,e)+.008,q1[:,1]]; L_,H_=(A,B) if sg>0 else (B,A); k=len(s); i=np.arange(k-1); V=np.vstack([L_,H_]); I=np.vstack([np.c_[i,i+1,i+k],np.c_[i+1,i+k+1,i+k]]); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])[:,1]<0; I[f]=I[f][:,::-1]; l_=np.r_[e-sg*.6,e] if sg>0 else np.r_[e,e-sg*.6]
            I=I[~((sg<0)&ISL_[np.minimum(s[I[:,0]%k].astype(int),n-1)])]; R.cell=110; len(I) and [R.add('1ROAD_CE',aname(v_),v11(V,np.tile([0,1.,0],(len(V),1)),np.c_[l_/7.,np.r_[s,s]/7.-np.floor(s[0]/448)*64]),I[m_],(0,3000)) for v_ in TONES.values() for m_ in[abs(tone_[s[I.min(1)%k].astype(int)]-v_)<.01] if m_.any()]
# coarse ground of the strip beside the road for far views (the fine one is only drawn to 3 km, without this there are holes in far hills)
from scipy.spatial import Delaunay as _D
nf_=np.unique(T[~np.isin(cl0_,['far'])]); ed_=np.intersect1d(nf_,np.unique(T[cl0_=='far'])); q_=P3[nf_][:,[0,2]]; _,u_=np.unique(np.floor(q_/45).astype(int),axis=0,return_index=True); id_=np.unique(np.r_[nf_[u_],ed_]); x_=P3[id_][:,[0,2]]; tc_=_D(x_-x_.mean(0)).simplices; cc_=x_[tc_].mean(1); le_=np.max([np.hypot(*(x_[tc_[:,a]]-x_[tc_[:,b]]).T) for a,b in((0,1),(1,2),(2,0))],0); _dq,_jq=tr.query(cc_,workers=8); tc_=tc_[(_dq<214)&(le_<190)&(keep(cc_,8)>-8)&~(SE_.insec(_jq,_dq,done_) if done_ else np.zeros(len(cc_),bool))]; tc_=id_[tc_]; f_=np.cross(P3[tc_[:,1]]-P3[tc_[:,0]],P3[tc_[:,2]]-P3[tc_[:,0]])[:,1]<0; tc_[f_]=tc_[f_][:,::-1]; X_=P3[tc_].reshape(-1,3); V_,I_=weld(np.c_[X_,nn[tc_].reshape(-1,3),pl(1/40.)(X_)].reshape(-1,3,8)); GK.cell=450; GK.add('GRASS_CCOARSE','FD_LUSH',v11(V_[:,:3],V_[:,3:6],V_[:,6:8]),I_,(2750,20000),(0,1,0)); print('coarse far strip triangles',len(tc_))
# bridges
import glob; from bridges import spec as bspec; OWNR=[]      # pavements, railings and gaps of each bridge: circle/bridges.py
for f_ in glob.glob('circle/spec_c*.py'):
    d_={'np':np}
    try: exec(open(f_,encoding='utf-8').read(),d_)
    except NameError as e: assert 'RAILS' in d_,(f_,e)      # helpers of the game tools are not known here; the rail list is
    OWNR+=[x[:3] for x in list(d_.get('RAILS',[]))+list(d_.get('POSTS',[]))]
def gnd0(q):      # the ground itself, without bridge decks
    q=np.atleast_2d(q); y=np.full(len(q),np.nan)
    for K in(8,40):
        t=np.where(np.isnan(y))[0]
        if not len(t): break
        J=ctr.query(q[t],k=K,workers=8)[1]; V=P3[RT[J]]; A,B,C=V[:,:,0],V[:,:,1],V[:,:,2]; x=q[t][:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); h=ok.any(1); w=ok.argmax(1); i=np.arange(len(t)); Y=u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1]; y[t[h]]=Y[i,w][h]
    return y
def runs_(m): e=np.flatnonzero(np.diff(np.r_[0,np.asarray(m).astype(int),0])).reshape(-1,2); return [(int(a),int(b)) for a,b in e]
for a,b in sp:
    s=np.arange(max(0,a-3),min(n-1,b+3)+.1,1.); L0_,H0_=it(lo,s),it(hi,s); L_,H_=[(fn_(e_,np.interp(s,*np.array(i_).T)) if (i_:=bspec(int(a),g_)[0].get('inn')) else e_) for g_,e_,fn_ in((-1,L0_,np.minimum),(1,H0_,np.maximum))]; m=8; row=[]
    for j in range(m+1): l=L_+(H_-L_)*j/m; q=at(s,l); row.append(np.c_[q[:,0],roady(s,l)+.006,q[:,1]])
    for j in range(m): 
        A,B=row[j],row[j+1]; V=np.vstack([A,B]); k=len(s); i=np.arange(k-1); I=np.vstack([np.c_[i,i+1,i+k],np.c_[i+1,i+k+1,i+k]]); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])[:,1]<0; I[f]=I[f][:,::-1]; v=np.r_[s,s]/7.-np.floor(s[0]/448)*64; R.cell=110; R.add('1ROAD_CB',aname(tone_[(a+b)//2]),v11(V,np.tile([0,1.,0],(len(V),1)),np.c_[np.r_[L_+(H_-L_)*j/m,L_+(H_-L_)*(j+1)/m]/7.,v]),I,(0,3000))
    up=np.array([0,1.,0])
    for sg,E,ed in((-1,row[0],L_),(1,row[-1],H_)):
        o_,known=bspec(int(a),sg); W_=o_['w']; Wv=W_-sg*(ed-(L0_ if sg<0 else H0_));  q=at(s,ed+sg*Wv); out=np.c_[q[:,0],E[:,1],q[:,1]]; fl_=np.any([(s>=x)&(s<=y) for x,y in o_['flat']],0) if o_['flat'] else np.zeros(len(s),bool)
        if o_['own']: pts=[out-.06*up,out-.75*up]      # the section's pavement lies on top
        else: kh=np.where(fl_,.012,o_['h'])[:,None]*up; i_=at(s,ed+sg*.02); i_=np.c_[i_[:,0],E[:,1],i_[:,1]]; pts=[E,i_+kh,out+kh,out-.75*up]
        for i_n,(A,B) in enumerate(zip(pts[:-1],pts[1:])):
            nm_='1ROAD_BSIDE' if i_n==1 and not o_['own'] else 'BRIDGE_SIDE'
            for x_,y_ in runs_(np.ones(len(s)-1,bool)) if nm_[0]=='B' or W_<=1 else runs_(fl_[:-1])+runs_(~fl_[:-1]):
                z_=slice(x_,y_+1); mt_='asphalt' if nm_[0]=='1' and W_>1 and fl_[x_] else 'CONCRETE'; dn=.004 if mt_=='asphalt' else 0; strip(R,nm_,mt_,A[z_]-dn*up,B[z_]-dn*up,(0,1,0)); strip(R,'BRIDGE_SIDE' if nm_[0]=='B' else 'BRIDGE_SIDEU',mt_,B[z_]-dn*up,A[z_]-dn*up,(0,1,0))
        if not o_['own'] and W_>.5:      # raised end of the pavement
            for z in np.where(np.diff(np.r_[1,fl_.astype(int),1])!=0)[0]:
                z=min(z,len(s)-1); A,B=np.array([E[z],out[z]]),np.array([E[z],out[z]])+o_['h']*up; strip(R,'BRIDGE_SIDE','CONCRETE',A,B); strip(R,'BRIDGE_SIDE','CONCRETE',B,A)
        if not known and any(sd==sg and min(y,b)-max(x,a)>.4*(b-a) for sd,x,y in OWNR): continue      # the section brings the real railing
        for r0,r1,off,kd in o_['rail']:
            r0,r1=max(r0,s[0]),min(r1,s[-1]); u=np.unique(np.r_[np.arange(r0,r1,1.),r1]); 
            if len(u)<3: continue
            q=at(u,it(lo if sg<0 else hi,u)+sg*off); fu=np.any([(u>=x)&(u<=y) for x,y in o_['flat']],0) if o_['flat'] else np.zeros(len(u),bool); base=roady(u,it(lo if sg<0 else hi,u))+.006+np.where(fu,.0,.14 if o_['own'] else o_['h']); mid=np.c_[q[:,0],base,q[:,1]]; nn_=at(u,it(lo if sg<0 else hi,u)+sg*(off+1))-q; nn_=np.c_[nn_[:,0],0*u,nn_[:,1]]/np.maximum(np.linalg.norm(nn_,axis=1),1e-9)[:,None]; mt='GALV'
            def bar(y0,y1,th,o0=0.):      # long box along the line
                c=[mid+y0*up+nn_*(o0-th/2),mid+y1*up+nn_*(o0-th/2),mid+y1*up+nn_*(o0+th/2),mid+y0*up+nn_*(o0+th/2)]
                for A,B in zip(c,c[1:]+c[:1]): strip(R,'BRIDGE_RAIL',mt,A,B,(0,1,0)); strip(R,'BRIDGE_RAIL',mt,B,A,(0,1,0))
            def post(w,y0,y1,th,o0=0.):      # upright box at metre w along the railing
                m_=np.array([np.interp(w,u,mid[:,k]) for k in range(3)]); n_=np.array([np.interp(w,u,nn_[:,k]) for k in range(3)]); t_=np.cross(up,n_); c=[m_+n_*(o0+i*th/2)+t_*j*th/2 for i,j in((-1,-1),(-1,1),(1,1),(1,-1))]
                for A,B in zip(c,c[1:]+c[:1]): X=np.array([A,B]); strip(R,'BRIDGE_RAIL',mt,X+y0*up,X+y1*up,(0,1,0)); strip(R,'BRIDGE_RAIL',mt,X+y1*up,X+y0*up,(0,1,0))
            if kd=='beam':
                for y0,y1,th in((.47,.56,.05),(.56,.67,.02),(.67,.76,.05)): bar(y0,y1,th,-.09)
                [post(w,-.1,.74,.09) for w in np.linspace(r0+.1,r1-.1,max(2,int((r1-r0)/2)+1))]; top=.8
            else:
                bar(1.0,1.05,.05); [post(w,-.02,1.02,.05) for w in np.linspace(r0+.05,r1-.05,max(2,int((r1-r0)/2)+1))]; top=1.15
                if kd=='bars': bar(.12,.15,.03); [post(w,.14,1.01,.014) for w in np.arange(r0+.18,r1-.05,.14)]
                else: bar(.52,.56,.04)
            strip(R,'1WALL_CB','CONCRETE',mid+.1*up,mid+top*up,(0,0,0)); strip(R,'1WALL_CB','CONCRETE',mid+top*up,mid+.1*up,(0,0,0))
    for sg,ed_ in((-1,lo),(1,hi)):
        o_,_=bspec(int(a),sg)
        for x,y in o_['flat']:
            if x<=0 and y>=1e8: continue
            u=np.arange(max(x,a-9,0),min(y,b+16,n-2)+.01,.5)
            if len(u)<3: continue
            e_=it(ed_,u); ry=roady(u,e_); of=np.arange(.1,3.3,.1); Hh=np.stack([gnd0(at(u,e_+sg*z)) for z in of],1)-ry[:,None]; ok_=abs(Hh)<.22; ok_[:,:-2]&=ok_[:,1:-1]&ok_[:,2:]; j_=np.where(ok_.any(1),ok_.argmax(1),-1); w_=np.where(j_>=0,of[j_]+.12,.6); hh=np.where(j_>=0,Hh[np.arange(len(u)),j_],-.03)
            w_=np.maximum(w_,np.r_[w_[1:],w_[-1]]); w_=np.maximum(w_,np.r_[w_[0],w_[:-1]]); f_=np.array([np.interp(w_[z],of,np.nan_to_num(Hh[z],nan=-9)) for z in range(len(u))]); hh=np.where(abs(f_)<.3,f_,hh)
            q0,q1=at(u,e_-sg*.05),at(u,e_+sg*w_); A=np.c_[q0[:,0],ry+.007,q0[:,1]]; B=np.c_[q1[:,0],ry+hh+.012,q1[:,1]]; A,B=(A,B) if sg<0 else (B,A); m_=len(u); V=np.vstack([A,B]); i=np.arange(m_-1); I=np.vstack([np.c_[i,i+1,i+m_],np.c_[i+1,i+m_+1,i+m_]]); f=np.cross(V[I[:,1]]-V[I[:,0]],V[I[:,2]]-V[I[:,0]])[:,1]<0; I[f]=I[f][:,::-1]; R.cell=110; R.add('1ROAD_CSA','asphalt',v11(V,np.tile([0,1.,0],(len(V),1)),V[:,[0,2]]/7.),I,(0,3000))
    WL,WR=bspec(int(a),-1)[0]['w'],bspec(int(a),1)[0]['w']; A,B=[np.c_[(q:=at(s,e_+sg*w_))[:,0],roady(s,e_)-.75,q[:,1]] for sg,e_,w_ in((-1,L0_,WL),(1,H0_,WR))]; strip(R,'BRIDGE_SIDE','CONCRETE',A,B); strip(R,'BRIDGE_SIDE','CONCRETE',B,A)
# side roads: open for about 45 m, then a barrier
nb=0; done=[]
for o in SR:
    p=o['p']; d=tr.query(p)[0]; k=np.where((d[:-1]<45)!=(d[1:]<45))[0]
    for i in k:
        c=p[i]
        if done and np.hypot(*(np.array(done)-c).T).min()<5 or keep(c[None])[0]<0: continue
        done.append(c); t=p[min(i+2,len(p)-1)]-p[max(i-2,0)]; t/=np.hypot(*t); r_=np.array([-t[1],t[0]]); wd=o['ws'][i] if 'ws' in o else o['w']; w=np.linspace(-wd/2-1,wd/2+1,5); q=c+r_*w[:,None]; y=gnd(q); 
        if np.isnan(y).all(): continue
        y=np.where(np.isnan(y),np.nanmean(y),y); A=np.c_[q[:,0],y,q[:,1]]; nb+=1
        for x,z in((.35,.95),(.95,.35)): strip(R,'BARRIER','STRIPE',A+[0,x,0],A+[0,z,0],uv=1.)
        for x,z in((0,1.3),(1.3,0)): strip(R,'1WALL_SIDE','CONCRETE',A+[0,x,0],A+[0,z,0],(0,0,0))
if not ROAD.get('closed'):      # an open road ends at a barrier 40 m before its last metre, so that road is still seen behind it; the invisible wall is wide enough that nobody drives around it
    for i in(40,n-41):
        r_=rt[i]/np.linalg.norm(rt[i]); e_=np.linspace(lo[i]-.6,hi[i]+.6,7); q=XP[i]+r_*e_[:,None]; A=np.c_[q[:,0],roady(np.full(7,float(i)),e_),q[:,1]]; nb+=1
        for x,z in((.35,.95),(.95,.35)): strip(R,'BARRIER','STRIPE',A+[0,x,0],A+[0,z,0],uv=1.)
        e_=np.linspace(-26,26,27); q=XP[i]+r_*e_[:,None]; y=gnd(q); y=np.where(np.isnan(y),RY[i],y); A=np.c_[q[:,0],y,q[:,1]]
        for x,z in((-3,5),(5,-3)): strip(R,'1WALL_END','CONCRETE',A+[0,x,0],A+[0,z,0],(0,0,0))
print('barriers',nb,'%.0fs'%(time.time()-t0))
# lines: painted only where the photo shows them
zl=np.load('data/line.npz'); Q=zl['Q']; K=Kn(250); H=.012; ln=np.arange(-1.2,1.21,.1); C=[]
# what the photo shows is kept in data/linepaint.npz (reading the photos takes a minute); made again when data/line.npz is newer
PC='data/linepaint.npz'; PC=dict(np.load(PC)) if os.path.exists(PC) and os.path.getmtime(PC)>os.path.getmtime('data/line.npz') else None
for a in range(0,len(Q),4000) if PC is None else ():
    i=slice(max(0,a-20),min(len(Q),a+4020)); q=Q[i]; S=photo(q[:,None]+right(q,6)[:,None]*(ln[None,:]+zl['C'][i][:,None])[:,:,None]).mean(2); S=g1(S,1.2,axis=0); m=abs(ln)<.11; b=(abs(ln)>.45)&(abs(ln)<1.); C.append(((S[:,m].mean(1)-S[:,b].mean(1))/(S[:,b].mean(1)+12))[a-i.start:][:min(4000,len(Q)-a)])
C=np.concatenate(C) if PC is None else PC['C']; sq=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; f0=lambda a:np.interp(np.arange(n),sq,a); c=f0((C>.05).astype(float)); cov=uf(c,45); sol=mf((cov>.72).astype(int),41)>0; dash=mf((cov>.22).astype(int),41)>0
def settle(on,da,hole,least,flip):      # on = there is a line, da = it is broken.  Real markings do not change every few metres: short holes closed, lone short pieces out, short changes solid/broken taken from the neighbours
    on=np.array(on,bool); da=np.array(da,bool)&on; R_=runs_(~on)
    for a,b in R_:
        if b-a<hole and a>0 and b<len(on): on[a:b]=1; da[a:b]=da[max(0,a-1)]
    for a,b in runs_(on):
        if b-a<least: on[a:b]=0; da[a:b]=0; continue
        for _ in range(60):      # shortest piece first
            c_=np.r_[a,a+1+np.flatnonzero(np.diff(da[a:b].astype(int))),b]; w_=np.diff(c_)
            if len(w_)<2 or w_.min()>=flip: break
            k_=int(w_.argmin()); da[c_[k_]:c_[k_+1]]=~da[c_[k_]:c_[k_+1]]
    return on,da
on_,da_=settle(sol|dash,dash&~sol,90,60,110); sol=on_&~da_; dash=da_.copy()
import d0,lay
_u=np.arange(n); FC_=np.zeros(n,bool); _s,_d=settle(sol|dash,dash&~sol,1000,60,110); _n=FC_&~(sol|dash); sol=sol|(_n&_s&~_d); dash=dash|(_n&_s&_d)      # km 10-26: the middle line goes on where the photo is too dark to see it
for a_,b_ in d0.CUT+[(z_-2,z_+2) for z_ in lay.ZEB]: sol[int(a_):int(b_)+1]=0; dash[int(a_):int(b_)+1]=0
eL,eR=[mf((uf(f0((zl[k]>.04).astype(float)),81)>.45).astype(int),81)>0 for k in('tL','tH')]
for a_,b_ in d0.CUTE: eL[a_:b_]=0; eR[a_:b_]=0
def quads(q,mt='paint'):
    m=len(q)
    if not m: return
    y=gnd(q.reshape(-1,2)).reshape(m,4); ok=np.isfinite(y).all(1); q,y=q[ok],y[ok]; m=len(q); V=np.concatenate([q[:,:,:1],y[:,:,None]+H,q[:,:,1:]],2).reshape(-1,3); I=(np.arange(m)[:,None,None]*4+np.array([[0,1,2],[0,2,3]])).reshape(-1,3); X=V[I]; f=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])[:,1]<0; I[f]=I[f][:,::-1]; K.add('ROADLINES',mt,v11(V,np.tile([0,1.,0],(len(V),1)),V[:,[0,2]]*.5),I,(0,900))
def pieces(u0,u1,off,w=.12): A0,B0,A1,B1=at(u0,off(u0)-w/2),at(u0,off(u0)+w/2),at(u1,off(u1)-w/2),at(u1,off(u1)+w/2); quads(np.stack([A0,B0,B1,A1],1))
u=np.arange(0,n-1,1.)
def lay_line(m,on,of,off,w=.12,least=2.):      # whole marks only: the pattern is spread evenly over each stretch, no cut-off scraps; in half metres, so that curves are round
    U0=[]; U1=[]
    for a,b in runs_(m):
        if b-a<least: continue
        if of==0: T=[(a,b)]
        else:
            k=max(1,int(round((b-a+of)/(on+of)))); g_=(b-a+of)/k; f_=g_/(on+of); T=[(a+i_*g_,a+i_*g_+on*min(f_,1.15)) for i_ in range(k)] if b-a>=on*.6 else []
        for x,y in T: e=np.linspace(x,min(y,b),max(1,int(np.ceil((min(y,b)-x)/.5)))+1); U0.append(e[:-1]); U1.append(e[1:])
    if U0: pieces(np.concatenate(U0),np.concatenate(U1),off,w)
# are the edge lines solid or dashed?  share of the length with paint, measured on the line itself
SHR={}
def share(sg,w):
    if PC is not None: return PC['sh'+w]
    out=[]
    for a in range(0,len(Q),4000):
        i=slice(max(0,a-20),min(len(Q),a+4020)); q=Q[i]; S=photo(q[:,None]+right(q,6)[:,None]*(ln[None,:]+(zl['C'][i]+sg*zl[w][i])[:,None])[:,:,None]).mean(2); S=g1(S,1.,axis=0); m=abs(ln)<.16; b=(abs(ln)>.45)&(abs(ln)<.9); out.append(((S[:,m].mean(1)-S[:,b].mean(1))/(S[:,b].mean(1)+12))[a-i.start:][:min(4000,len(Q)-a)])
    SHR['sh'+w]=uf(f0((np.concatenate(out)>.045).astype(float)),81); return SHR['sh'+w]
dL,dR=[mf((share(sg,w)<.66).astype(int),121)>0 for sg,w in((-1,'L'),(1,'H'))]; print('edge lines dashed on %.0f%% and %.0f%% of their length'%(100*dL[eL].mean(),100*dR[eR].mean()))
if PC is None: np.savez_compressed('data/linepaint.npz',C=C,**SHR)
for e_,d_,v_ in((eL,dL,0),(eR,dR,1)): k_=np.zeros(n,bool); k_&=e_==0; e_[k_]=1; d_[k_]=v_      # valley: the photo is too dark there, Street View shows edge lines, broken on the bank side
eL,dL=settle(eL,dL&(eL>0),90,70,140); eR,dR=settle(eR,dR&(eR>0),90,70,140)
for e_,d_ in((eL,dL),(eR,dR)):      # edge lines without holes on the open road
    for a_,b_,h_ in(): x_,y_=settle(e_[a_:b_],d_[a_:b_],h_,70,140); e_[a_:b_]=x_; d_[a_:b_]=y_
for a_,b_ in d0.CUTE: eL[a_:b_]=0; eR[a_:b_]=0
import lines as LN      # Street View corrections
sol,dash,eL,eR,dL,dR=[np.array(x_).astype(bool) for x_ in(sol,dash,eL,eR,dL,dR)]
for a_,b_,k_ in[(int(round(x)),int(round(y)),k) for x,y,k in LN.C]: sol[a_:b_]=k_=='solid'; dash[a_:b_]=k_=='dash'
D3=set()      # 'dash3': 3 m paint, 3 m gap (else 5 and 5)
for a_,b_,sd_,k_ in[(int(round(x)),int(round(y)),v,k) for x,y,v,k in LN.E]: e_,d_=(eL,dL) if sd_<0 else (eR,dR); e_[a_:b_]=k_!='none'; d_[a_:b_]=k_[:4]=='dash'; (D3 if k_=='dash3' else set()).update((sd_,x_) for x_ in range(a_,b_)) if k_=='dash3' else None
for a_,b_,g_,w_ in lay.BAY:      # along a bus bay only the broken yellow line, no white one beside it
    if w_>2: (eL if g_<0 else eR)[a_+7:b_-7]=False
quads_c=u[sol[u.astype(int)]]; inring=np.zeros(n,bool)
q=at(np.arange(n),np.zeros(n)); inring=TB.query(q,workers=8)[0]<16
z0=lambda s:it(LC,s); sol=mf(sol.astype(int),5)>0; lay_line((sol&~inring)[:n-1],1,0,z0); dm_=(dash&~sol&~inring)[:n-1]
ds_=np.zeros(len(dm_),bool)      # a short opening in a solid line (mouth of a side road): short marks instead of a bare hole
for a_,b_ in runs_(dm_):
    if b_-a_<=24 and a_>3 and b_<len(dm_)-3 and sol[a_-3:a_].any() and sol[b_:b_+3].any(): ds_[a_:b_]=1
lay_line(ds_,1,1,z0,least=3); lay_line(dm_&~ds_,5,10,z0,least=8)
for E_,ed,sg,e_,da in((lL,lo,-1,eL,dL),(lR,hi,1,eR,dR)):
    fa=np.minimum.reduce([x-y for x,y in((TA.query(at(u,it(ed,u)+sg*1.),workers=8)[0],0),(TG.query(at(u,it(ed,u)+sg*1.),workers=8)[0],0),(TB.query(at(u,it(ed,u)+sg*1.),workers=8)[0],0))]); mouth=fa<2.6; mo=mf(mouth.astype(int),5)>0; f_=lambda s,E_=E_:it(E_,s); d3=np.array([(sg,int(x_)) in D3 for x_ in u]); e1=np.array(e_[:n-1]); 
    for a_,b_ in runs_(~e1): e1[a_:b_]|=b_-a_<4 and a_>0 and b_<n-1      # a hole of a few metres in the line is no real gap
    d1=np.array(da[:n-1]); lay_line(e1&~mo&~d1,1,0,f_,least=4); lay_line(e1&~mo&d1&~d3,5,5,f_,least=4); lay_line(e1&~mo&d1&d3,3,3,f_,least=3); lay_line(e1&mo,1,1,f_,least=3)      # across mouths short marks
# traced lines (circle/roads_NAME.py): (kind, points [(s,l),..], width); kind 'solid' or 'dash A B' (paint, gap in metres)
from calm import ruler
def soft(p):      # traced points -> calm line: follows the road between the points, bent like a ruler; real corners (hatches, arrows) stay corners
    q=slp(p)
    if any(len(x)!=2 for x in p) or len(p)<2: return q
    p=np.array(p,float); O=[]
    for (a,l),(b,m) in zip(p[:-1],p[1:]):
        k=max(1,int(np.ceil(np.hypot(b-a,m-l)))); O.append((np.linspace(a,b,k+1)[:-1],np.linspace(l,m,k+1)[:-1]))
    O.append((p[-1:,0],p[-1:,1])); S,Z=[np.concatenate(x) for x in zip(*O)]; d=at(S,Z+it(LC,S)*np.clip(1-abs(Z)/6.,0,1)); d[[0,-1]]=q[[0,-1]] if abs(p[[0,-1],1]).min()>.4 else d[[0,-1]]
    e=np.diff(p,axis=0); an=np.arctan2(e[:,1],e[:,0]); tu=abs((np.diff(an)+np.pi)%(2*np.pi)-np.pi); ix=np.cumsum([0]+[max(1,int(np.ceil(np.hypot(*v)))) for v in e]); cut_=[0]+[int(ix[i_+1]) for i_ in np.flatnonzero(tu>.42)]+[len(d)-1]
    for a,b in zip(cut_[:-1],cut_[1:]):
        if b-a>=8: x=ruler(d[a:b+1],min(36.,max(14.,(b-a)*.8)),pin=1); d[a:b+1]=x
    return d
nl=0
for k_,p_,w_ in RD.get('LINES'):
    q_=soft(p_); L_=np.r_[0,np.cumsum(np.hypot(*np.diff(q_,axis=0).T))]; on,of=(1e9,0) if k_=='solid' else map(float,k_.split()[1:]); t_=[]
    a_=0.
    while a_<L_[-1]-.05:
        b_=min(a_+on,L_[-1])
        if of>0 and a_>0 and b_-a_<.55*on: break      # no cut-off mark at the end
        g_=np.linspace(a_,b_,max(2,int(np.ceil((b_-a_)/.5))+1)); t_+=list(zip(g_[:-1],g_[1:])); a_=b_+of
    f_=lambda x:np.c_[np.interp(x,L_,q_[:,0]),np.interp(x,L_,q_[:,1])]; t_=np.array(t_); x0,x1=f_(t_[:,0]),f_(t_[:,1]); mid=(t_[:,0]+t_[:,1])/2; e_=f_(mid+.05)-f_(mid-.05); e_/=np.hypot(*e_.T)[:,None]; m_=np.c_[-e_[:,1],e_[:,0]]*w_/2; quads(np.stack([x0-m_,x0+m_,x1+m_,x1-m_],1)); nl+=1
print('traced lines',nl); print('centre line: solid %.1f km, dashed %.1f km, none %.1f km; edge lines left %.1f right %.1f km'%(sol.sum()/1e3,(dash&~sol).sum()/1e3,(~dash&~sol).sum()/1e3,eL.sum()/1e3,eR.sum()/1e3))
TX,MT=mats('gravel_yard'); _a=amats(); TX.update(_a[0]); MT+=_a[1]; TX.update({'c_concrete.dds':own['CONCRETE'],'c_stripe.dds':own['STRIPE']}); MT+=[('CONCRETE','ksPerPixel',0,.15,.14,.02,6.,'c_concrete.dds'),('GALV','ksPerPixel',0,.13,.12,.12,30.,'c_concrete.dds'),('STRIPE','ksPerPixel',0,.15,.16,.02,6.,'c_stripe.dds')]; R.write(O+'circle_road.kn5','circle_road',TX,MT)
TX,MT=mats('FD_LUSH','rock'); GK.write(O+'circle_ground.kn5','circle_ground',TX,MT); TX,MT=mats('paint'); K.write(O+'circle_paint.kn5','circle_paint',TX,MT); print('%.0fs'%(time.time()-t0))

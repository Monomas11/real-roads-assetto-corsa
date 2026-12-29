# skin.py : the ground of a section with its real covers (meadow, mown, forest floor, yards, rock) and the streams -> out/sec/NAME/NAME_ground.kn5.  build.py leaves the same triangles out
import sys,json,time; sys.path.insert(0,'circle'); from sec import *; from scipy.ndimage import gaussian_filter as g2,median_filter as mf; from tm3794 import tm; t0=time.time()
c=P[T].mean(1)[:,[0,2]]; d,j=tr.query(c,workers=16); m=insec(j,d,[NAME])&np.isin(cl,['grass','far','rock']); T0,K0,D0=T[m],cl[m],d[m]; V_=np.c_[P,nn]; print('triangles',len(T0))
edge_=lambda v:np.minimum.reduce([abs(land(k,v)-.5) for k in('tree','yard','mown')])
# rock is not decided by whole ground triangles (that gave hard-edged white triangles) but by a steepness that runs smoothly between the corners, in small steps along its border
ROCK=.56; steep=lambda v:v[...,4]/np.maximum(np.linalg.norm(v[...,3:6],axis=-1),1e-9)+.05*noise3(np.ascontiguousarray(v[...,:3].reshape(-1,3)),3.2,4).reshape(v.shape[:-1])
NYV=lambda v:v[...,4]/np.maximum(np.linalg.norm(v[...,3:6],axis=-1),1e-9); field_=lambda k,v:np.minimum(land(k,v[...,[0,2]].reshape(-1,2)).reshape(v.shape[:-1])-.5,(NYV(v)-(.955 if k=='yard' else .9))*8)      # flat enough and yard or mown: one smooth border
near=D0<165; Tn=T0[near]; rest=~near
for lv,(lim,dm) in enumerate(((2.6,165),(1.4,90),(.8,40),('yard',60),('mown',45))):      # halve the sides that lie on a border between covers; both neighbours split the same side, so no gaps
    E=np.sort(np.vstack([Tn[:,[0,1]],Tn[:,[1,2]],Tn[:,[2,0]]]),1); k=E[:,0].astype(np.int64)*(len(V_)+1)+E[:,1]; u,ix,inv,ct=np.unique(k,return_index=True,return_inverse=True,return_counts=True); e=E[ix]; a,b=V_[e[:,0]],V_[e[:,1]]; mid=(a+b)/2; cut=isinstance(lim,str); L=np.linalg.norm(a[:,[0,2]]-b[:,[0,2]],axis=1); q=mid[:,[0,2]]; sp=(ct==2)&(L>(.12 if cut else lim))&(trs.query(q,distance_upper_bound=dm+1,workers=16)[0]<dm)
    if cut:      # last: cut exactly along the outline, no steps from triangle to triangle
        fa,fb=field_(lim,a),field_(lim,b); sp&=fa*fb<0; tt=np.clip(fa/np.where(abs(fa-fb)<1e-9,1e-9,fa-fb),.04,.96)[:,None]; mid=a+(b-a)*tt
    else: q4=[edge_(q[sp]),edge_(a[sp][:,[0,2]]),edge_(b[sp][:,[0,2]])]; df=np.any([(land(k_,a[sp][:,[0,2]])>.5)!=(land(k_,b[sp][:,[0,2]])>.5) for k_ in('tree','yard','mown')],0); ra_,rb_=steep(a[sp]),steep(b[sp]); rk=((ra_<ROCK)!=(rb_<ROCK))|(np.minimum(abs(ra_-ROCK),abs(rb_-ROCK))<.05); sp[np.where(sp)[0]]=(np.minimum.reduce(q4)<.3)|df|rk
    new=np.full(len(u),-1); new[sp]=np.arange(sp.sum())+len(V_); V_=np.vstack([V_,mid[sp]]); w=new[inv].reshape(3,-1).T; A,B,C=Tn.T; x,y,z=w.T; n_=(w>=0).sum(1); O=[Tn[n_==0]]
    for r_ in range(3):      # rotate until the pattern fits
        s_=(n_==1)&(x>=0); O+=[np.c_[A,x,C][s_],np.c_[x,B,C][s_]]; s_=(n_==2)&(x>=0)&(y>=0); O+=[np.c_[x,B,y][s_],np.c_[A,x,y][s_],np.c_[A,y,C][s_]]; A,B,C,x,y,z=B,C,A,y,z,x
    s_=n_==3; O+=[np.c_[A,x,z][s_],np.c_[x,B,y][s_],np.c_[z,y,C][s_],np.c_[x,y,z][s_]]; Tn=np.vstack(O); print('split',lv,len(Tn))
X=V_[Tn][:,:,:3]; c=X.mean(1)[:,[0,2]]; A,G,s,l,d,f=fields(c,16)[:6]; ra=np.minimum(A,G); nz=noise3(np.c_[c[:,0],0*c[:,0],c[:,1]],9.,3); g=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); ny=abs(g[:,1])/np.linalg.norm(g,axis=1)
K=np.full(len(Tn),'grass',dtype='U6'); K[ra>2.2+.6*nz]='LUSH'; _cv=V_[Tn].mean(1); K[(ra>3.4)&(field_('mown',_cv)>0)]='MOWN'; K[(land('tree',c)>.45)&(ra>1.)]='wood'; ya=(field_('yard',_cv)>0)&(ra>0); K[ya]='yard'; K[ya&(land('lum',c)<150)]='yasp'; _rk=(steep(V_[Tn]).mean(1)<ROCK)&(ra>.5)
if NAME in BPART:      # there every steep bank was looked at: bare rock only where the ground itself says rock
    _r=P[T[(cl=='rock')&(TD<200)]].mean(1)[:,[0,2]]; _rk&=(cKDTree(_r).query(c,distance_upper_bound=3.)[0]<2.5) if len(_r) else False

from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as ccomp
_ar=np.linalg.norm(g,axis=1)/2; _e=np.sort(np.vstack([Tn[:,[0,1]],Tn[:,[1,2]],Tn[:,[2,0]]]),1); _w=np.tile(np.arange(len(Tn)),3); _k=_e[:,0].astype(np.int64)*(len(V_)+1)+_e[:,1]; _o=np.argsort(_k,kind='stable'); _m=_k[_o][1:]==_k[_o][:-1]; _a,_b=_w[_o][1:][_m],_w[_o][:-1][_m]
for small,val in((14.,False),(45.,True)):      # no small holes in a face, no single small patches on a bank
    q=_rk[_a]==_rk[_b]; lab=ccomp(coo_matrix((np.ones(q.sum()),(_a[q],_b[q])),shape=(len(Tn),)*2),False)[1]; sz=np.bincount(lab,_ar)[lab]; _rk=np.where((_rk==val)&(sz<small)&(ra>.5),~_rk,_rk)
print('rock m2: whole triangles %.0f, smooth %.0f'%(_ar[(ny<.45)&(ra>.5)].sum(),_ar[_rk].sum())); K[_rk]='rock'
for _g,_s0,_s1 in (json.load(open('data/noyard.json')) if os.path.exists('data/noyard.json') else []):      # places where Street View shows grass, not a yard: side, from, to
    K[np.isin(K,['yard','yasp'])&(s>_s0-3)&(s<_s1+3)&(l*_g>0)]='grass'
for _g,_s0,_s1 in (json.load(open('data/fringe.json')) if os.path.exists('data/fringe.json') else []):      # ragged asphalt strips along the road (circle/fringe.py) become grass
    _ff=np.isin(K,['yard','yasp'])&(s>_s0-1.5)&(s<_s1+1.5)&(l*_g>0)&(abs(l)<np.abs(it(hi if _g>0 else lo,s))+3.4); K[_ff]='grass'
# yards: no slivers up a bank, no small islands, no small holes (they gave hard triangles and smeared gravel)
_yd=np.isin(K,['yard','yasp'])
for small,val in((30.,True),(20.,False)):
    q=_yd[_a]==_yd[_b]; lab=ccomp(coo_matrix((np.ones(q.sum()),(_a[q],_b[q])),shape=(len(Tn),)*2),False)[1]; sz=np.bincount(lab,_ar)[lab]; ch=(_yd==val)&(sz<small)&(ra>0)&(K!='rock')
    if val: K[ch]=np.where(ra[ch]>2.2,'LUSH','grass')
    else: ch&=ny>.93; K[ch]='yard'
    _yd=np.where(ch,~_yd,_yd)
# gravel or asphalt is one decision for a whole place, not one per triangle (shadows in the aerial photo gave jagged patches).  Beside the road in a village it is asphalt; places marked 'grav' in LAND stay gravel
_i=np.where(np.isin(K,['yard','yasp']))[0]
if len(_i):
    _q=c[_i]; _o0=_q.min(0)-40; _n=((_q.max(0)+40-_o0)/2).astype(int)+1; _ix=tuple(((_q-_o0)/2).astype(int).T); _H=lambda w:g2(np.bincount(np.ravel_multi_index(_ix,_n),w,_n.prod()).reshape(_n),4.)[_ix]; _fr=_H(_ar[_i]*(K[_i]=='yasp'))/np.maximum(_H(_ar[_i]),1e-9)
    _bh=np.array([d2w(np.array([tm(np.mean([p['lat'] for p in e['geometry']]),np.mean([p['lon'] for p in e['geometry']]))],float))[0] for e in json.load(open('data/osm.json')) if 'building' in e.get('tags',{}) and 'geometry' in e]+[np.array([1e7,1e7])]*4); _tw=cKDTree(_bh).query(_q,k=4)[0][:,3]<75
    _as=(_fr>.5)|(_tw&(ra[_i]<14)); _as&=~(land('hgrav',_q)>.5); print('yards: triangles changed',int((_as!=(K[_i]=='yasp')).sum()),'of',len(_i)); K[_i]=np.where(_as,'yasp','yard')
for _x,_z,_r in RING:      # roundabouts: the middle and the kerbed islands are lawn
    _dd=np.hypot(c[:,0]-_x,c[:,1]-_z); K[np.isin(K,['yard','yasp'])&(_dd<_r-3.1 if _r<7 else (_dd<_r))]='MOWN'
# specks of grass or gravel in the middle of asphalt
_pv=cKDTree(np.vstack([c[K=='yasp'],P[T[(cl=='side')&(TD<200)]].mean(1)[:,[0,2]]]))
for nm_s,small in((('grass','LUSH','MOWN','wood'),7.),(('yard',),12.)):
    _y=np.isin(K,nm_s); q=_y[_a]&_y[_b]; lab=ccomp(coo_matrix((np.ones(q.sum()),(_a[q],_b[q])),shape=(len(Tn),)*2),False)[1]; sz=np.bincount(lab,_ar)[lab]; ch=np.where(_y&(sz<small)&(ra>-3)&(ra<40)&(ny>.93)&~(land('hgrav',c)>.5))[0]
    ch=ch[_pv.query(c[ch])[0]<2.]; ch=ch[~np.any([np.hypot(c[ch][:,0]-x_,c[ch][:,1]-z_)<r_ for x_,z_,r_ in RING],0)]; K[ch]='yasp'; print('specks in asphalt',nm_s[0],len(ch))
import collections; print(collections.Counter(K.tolist())); _o=np.isin(cl,['road','side','grav'])&(TD<200); _DP,_DT=[],[]; _bs=np.where(np.diff(np.r_[0,BR.astype(int),0]))[0].reshape(-1,2)
for a_,b_ in _bs:
    if a_>=S1 or b_<=S0: continue
    s_=np.arange(max(a_-1,S0),min(b_+1,S1)+.1,1.); m_=9; q_=np.stack([np.c_[(z:=at(s_,it(lo,s_)+(it(hi,s_)-it(lo,s_))*j_/(m_-1)))[:,0],roady(s_,it(lo,s_)+(it(hi,s_)-it(lo,s_))*j_/(m_-1))+.007,z[:,1]] for j_ in range(m_)],1); i_=np.arange((len(s_)-1)*m_).reshape(-1,m_)[:,:-1].ravel(); t_=np.vstack([np.c_[i_,i_+1,i_+m_],np.c_[i_+1,i_+m_+1,i_+m_]]); p_=q_.reshape(-1,3); f_=np.cross(p_[t_[:,1]]-p_[t_[:,0]],p_[t_[:,2]]-p_[t_[:,0]])[:,1]<0; t_[f_]=t_[f_][:,::-1]; _DT.append(t_+len(V_)+sum(map(len,_DP))); _DP.append(p_)
_DP=np.vstack(_DP) if _DP else np.zeros((0,3)); _DT=np.vstack(_DT) if _DT else np.zeros((0,3),int)
np.savez(OUT+'skin.npz',P=np.vstack([V_[:,:3],_DP]),nn=np.vstack([V_[:,3:],np.tile([0,1.,0],(len(_DP),1))]),T=np.vstack([Tn,T[_o],_DT]),cl=np.r_[K,cl[_o],np.full(len(_DT),'road')])
V_=tuck(np.array(V_,float)); use('idrija_main','grass','rock','gravel_yard','asphalt'); use('kalce_ground','FD_MOWN','FD_LUSH','FF_FLOOR'); use('idrija_start','ID_WATER'); N=Kn(150)
def put(nm,mt,F,uvf,cell=150,lod=(0,3000)):
    if not len(F): return
    N.cell=cell; Y=V_[F].reshape(-1,6); W,I=weld(np.c_[Y,uvf(Y)].reshape(-1,3,8)); N.add(nm,mt,v11(W[:,:3],W[:,3:6],W[:,6:8]),I,lod)
pl=lambda a:(lambda Y:np.c_[Y[:,0],Y[:,2]]*a)
def urock(Y): t=Y[:,:3].reshape(-1,3,3); g=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); ax=np.repeat(abs(g[:,0])>abs(g[:,2]),3); return np.where(ax[:,None],np.c_[Y[:,2]*.2,-Y[:,1]*.2],np.c_[Y[:,0]*.2,-Y[:,1]*.2])
for k,nm,mt,u in(('grass','1GRASS_S','grass',pl(.25)),('LUSH','1GRASS_SL','FD_LUSH',pl(1/14.4)),('MOWN','1GRASS_SM','FD_MOWN',pl(1/14.4)),('wood','1GRASS_SW','FF_FLOOR',pl(1/11.)),('yard','1GRAVEL_S','gravel_yard',pl(.25)),('yasp','1ROAD_SY','asphalt',pl(1/7.)),('rock','1ROCK_S','rock',urock)): put(nm,mt,Tn[K==k],u)
R=T0[rest]; kr=K0[rest]; put('1ROCK_S','rock',R[kr=='rock'],urock)
# distance: one painted picture, 2 m per dot
R=R[kr!='rock']; q=XS.mean(0); W=max(np.ptp(V_[R][:,:,[0,2]].reshape(-1,3)[:,0]),1); lo_=V_[np.unique(R)][:,[0,2]].min(0)-20; W=float((V_[np.unique(R)][:,[0,2]].max(0)-lo_).max()+20); M=2048; r=np.random.default_rng(9); xs=(np.arange(M)+.5)*W/M; Z,X_=np.meshgrid(xs,xs,indexing='ij'); q=np.c_[X_.ravel(),Z.ravel()]+lo_
tv=landfar('far',q).reshape(M,M); co=landfar('fcon',q).reshape(M,M); e=w2d(q)-CO['org']; H_,W_=CO['tree'].shape; ins=(trs.query(q,distance_upper_bound=235,workers=16)[0]<235).reshape(M,M); tn_=land('tree',q).reshape(M,M); tv=np.where(ins,tn_,tv); n1=lambda s:(lambda a:a/a.std())(g2(r.normal(0,1,(M,M)),s)); w=np.clip((tv-.5)*4+.5,0,1)[...,None]; cr,cu=n1(.8),n1(4.)
fo=(np.array([43,56,30.])*co[...,None]+np.array([64,79,33.])*(1-co[...,None]))*np.clip(1+.2*cr+.12*cu,.4,1.7)[...,None]; gr=np.array([80,95,42.])*(1+.05*cr+.06*cu)[...,None]; im=Image.fromarray(np.clip(fo*w+gr*(1-w),0,255).astype('u1')); own('%s_FAR'%NAME.upper(),'FD_LUSH',im); put('1GRASS_SFAR','%s_FAR'%NAME.upper(),R,lambda Y:(Y[:,[0,2]]-lo_)/W,500,(0,0))
# streams: flat sheets cut by the ground
osm=json.load(open('data/osm.json')); tot=0
for w in osm:
    t=w.get('tags',{})
    if t.get('waterway') not in('river','stream') or 'geometry' not in w or t.get('tunnel'): continue
    gm=np.array([(p['lat'],p['lon']) for p in w['geometry']]); c=resample(d2w(np.c_[tm(gm[:,0],gm[:,1])]),3.); dd,jj=tr.query(c); c=c[(jj>=S0-3)&(jj<S1+3)&(dd<330)]
    if len(c)<6: continue
    big=t['waterway']=='river'; h=np.arange(-16,16.1,1.) if big else np.arange(-4,4.1,.8)
    for i_ in np.split(np.arange(len(c)),np.where(np.hypot(*np.diff(c,axis=0).T)>8)[0]+1):
        if len(i_)<6: continue
        a=np.c_[g1(c[i_][:,0],2),g1(c[i_][:,1],2)]; e=np.gradient(a,axis=0); e/=np.hypot(*e.T)[:,None]; Q=a[:,None]+np.c_[-e[:,1],e[:,0]][:,None]*h[None,:,None]; y=(dem(w2d(Q.reshape(-1,2)))-Y0).reshape(len(a),-1); yg=gnd(Q.reshape(-1,2)).reshape(y.shape); b=np.nanpercentile(np.fmin(y,yg),8,axis=1)
        if np.isnan(b).any(): continue
        b=g1(mf(b,9,mode='nearest'),3,mode='nearest'); b=np.minimum.accumulate(b) if b[0]>b[-1] else np.minimum.accumulate(b[::-1])[::-1]; b+=.16 if big else .10; kk=len(h); wet=np.nan_to_num(yg,nan=1e9)<b[:,None]+.05; cc=kk//2; 
        # connected wet strip around the deepest place, one column wider
        ok=np.zeros_like(wet); dp=np.nan_to_num(yg,nan=1e9).argmin(1)
        for z in range(len(a)):
            p=q_=dp[z]
            while p>0 and wet[z,p-1]: p-=1
            while q_<kk-1 and wet[z,q_+1]: q_+=1
            ok[z,max(p-1,0):q_+2]=1
        _sb,_lb,_db=proj(Q.reshape(-1,2),40); _ub=((it(BR.astype(float),_sb)>.05)&(_db<14)&(np.maximum(it(lo,_sb)-_lb,_lb-it(hi,_sb))<2.6)&(np.repeat(b,kk)<roady(_sb,_lb)-.9)).reshape(y.shape); _rb=_ub[:,kk//2]      # rows that cross under a bridge: as wide as the river before and after it
        _go=np.where(~_rb&ok.any(1))[0]
        for z in np.where(_rb)[0]:
            for w_ in(_go[_go<z][-1:],_go[_go>z][:1]):
                if len(w_) and abs(w_[0]-z)*3<30: ok[z]|=ok[w_[0]]
        F=[];
        for z in range(len(a)-1):
            for v in np.where((ok[z]&np.roll(ok[z],-1))[:-1]|(ok[z+1]&np.roll(ok[z+1],-1))[:-1])[0]: F+=[(z*kk+v,z*kk+v+1,z*kk+kk+v),(z*kk+v+1,z*kk+kk+v+1,z*kk+kk+v)]
        if not F: continue
        F=np.array(F); Y=np.c_[Q[:,:,0].ravel(),np.repeat(b,kk),Q[:,:,1].ravel()]; bad=(np.repeat(b,kk)-np.nan_to_num(yg.ravel(),nan=-99)>1.6)[F].any(1); _dp=np.repeat(b,kk)-np.nan_to_num(yg.ravel(),nan=-99); bad|=(_dp[F].min(1)>(1.2 if big else .5))      # a sheet that hangs over the ground (steep brooks)
        _s,_l,_d=proj(Y[:,[0,2]],60); _a=np.maximum(it(lo,_s)-_l,_l-it(hi,_s)); _u=Y[:,1]-roady(_s,_l); bad|=((_d<60)&(_a<2.5)&(_u>-.6))[F].any(1)      # at the road a brook runs in a pipe
        if not big: _g=fields(Y[:,[0,2]],16)[1]; bad|=((_d<45)&(_dp>.45))[F].any(1)|((_d<60)&(_g<1.)&(_dp>-.3))[F].any(1)      # seen from the road: only in its own bed, and never over a side road
        bad&=~_rb[np.minimum(F.min(1)//kk,len(a)-1)]&~_rb[np.minimum(F.max(1)//kk,len(a)-1)]
        F=F[~bad]
        if bad.any() and len(F):      # no loose scraps where a sheet was cut
            _c=ccomp(coo_matrix((np.ones(2*len(F)),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),shape=(len(Y),)*2),False)[1][F[:,0]]; _q=.5*np.linalg.norm(np.cross(Y[F[:,1]]-Y[F[:,0]],Y[F[:,2]]-Y[F[:,0]]),axis=1); F=F[np.bincount(_c,_q)[_c]>40]
        if not len(F): continue
        n_=np.cross(Y[F[:,1]]-Y[F[:,0]],Y[F[:,2]]-Y[F[:,0]])[:,1]<0; F[n_]=F[n_][:,::-1]; L=np.arange(len(a))*3.; N.cell=150; N.add('ID_WATER','ID_WATER',v11(Y,np.tile([0,1.,0],(len(Y),1)),np.c_[np.repeat(L,kk),np.tile(h,len(a))]*.11),F,(0,900),(0,1,0)); tot+=1; print(t['waterway'],t.get('name','').encode('ascii','replace'),'%d m'%L[-1],'wet width %.1f'%np.median(ok.sum(1)*(h[1]-h[0])),'height %.1f..%.1f'%(b[0],b[-1]))
write(N,OUT+NAME+'_ground.kn5',NAME+'_ground'); print('%.0fs'%(time.time()-t0))

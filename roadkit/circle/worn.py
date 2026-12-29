# worn.py : run by wear.py.  Lays the real condition of the asphalt (web cracks, long cracks, cracks across, dark repairs) and a ragged edge of soil, gravel, leaves and grass.  Pictures: worntex.py
# How bad each metre is comes from the notes made in Street View: lane_cracks(h,from,to,density,webs) in circle/spec_NAME.py, corrected by COND below after a second look.  Only to be seen, never solid.
import re as re_; from PIL import Image as Im_
COND={}      # corrections after a second look: {'c004':[(from,to,density 0-1.6,share of webs 0-.65)], ..} in metres
own('WO_CRACK','DET_ROAD',Im_.open('data/worn_crack.png'),'DXT5',1); own('WO_EDGE','BL_EDGE',Im_.open('data/worn_edge.png'),'DXT5',1); rw=np.random.default_rng(1800+S0); EXTRA=True      # small roads: ragged edge everywhere, outside the line where an edge line is painted
m_=S1-S0+2; Dn,Wb=np.zeros(m_),np.zeros(m_); tx_=re_.sub(r'#.*','',open('circle/spec_%s.py'%NAME,encoding='utf-8').read())
LST=[tuple(map(float,x)) for x in re_.findall(r'lane_cracks\(h,([\d.]+),([\d.]+)(?:,([\d.]*)(?:,([\d.]*))?)?\)',tx_) for x in[[v or '0' for v in x]]]+[q for x in re_.findall(r'for a,b,d,w in(\(.*?\)): lane_cracks',tx_) for q in eval(x)]
for a_,b_,d_,w_ in LST+COND.get(NAME,[]): i=slice(max(0,int(a_-S0)),max(0,int(b_-S0))); Dn[i]=d_; Wb[i]=w_
for a_,b_ in(eval(re_.search(r'^NOCRACK=(.*)$',tx_,re_.M)[1]) if re_.search(r'^NOCRACK=',tx_,re_.M) else []): i=slice(max(0,int(a_-S0)),max(0,int(b_-S0))); Dn[i]=Wb[i]=0
at_m=lambda A,z: A[np.clip(np.asarray(z-S0,int),0,m_-1)]; KM_=np.zeros(4)
def lay(name,z,Lc,wd,v0,vh,h,far=200,end=1.6,mt='WO_CRACK',flip=False,ph=0.):      # strip along the road round the line Lc; it gets narrower at both ends, the picture is not squeezed
    f=np.clip(np.minimum(z-z[0],z[-1]-z)/end,.02,1)[:,None]; b=np.linspace(-.5,.5,max(3,int(wd/.55)+2))[None]*f; Q=np.stack([at(z,Lc+b[:,j]*wd) for j in range(b.shape[1])],1); V=(v0+(.5+(-b if flip else b))*vh)/8; U=z/8+ph; strip(name,mt,Q,U-np.floor(U[0]),V,h,far)
for a0 in [None]:      # along the road
    for nm_,ps,rows,wd,h in(('W',(-.24,.24),((2.5,1.4),(4.,1.4)),1.35,.0085),('L',(-.36,-.05,.33),((5.5,.6),(6.1,.6),(6.7,.6)),.6,.010)):
        for p_ in ps:
            z=S0+rw.uniform(0,6)
            while z<S1-4:
                d_,w_=float(at_m(Dn,z)),float(at_m(Wb,z)); L_=min(rw.uniform(7,22),S1-1-z); sh_=(0 if w_>=.35 else min(.8,w_*1.7)) if nm_=='W' else min(.92,d_*.72)*(.55 if p_==-.05 else 1)
                if L_<3: break
                if rw.random()<sh_ and at_m(Dn,z+L_)>0:
                    q=np.linspace(z,z+L_,max(4,int(L_)+1)); w=it(hi,q)-it(lo,q); c_=(it(hi,q)+it(lo,q))/2+(p_+rw.normal(0,.03))*np.clip(w,3,7)+.14*np.sin(q/rw.uniform(3,6)+rw.uniform(0,6)); g_=min(wd,.42*float(np.median(w))); v0,vh=rows[rw.integers(len(rows))]; lay('XR_CRACK_'+nm_,q,c_,g_,v0,vh,h,flip=rw.random()<.5,ph=rw.random()); KM_[0 if nm_=='W' else 1]+=L_
                z+=L_*(1.02 if nm_=='W' else .93)
    z=float(S0)      # the worst places: nearly the whole width is one net
    while z<S1-4:
        if at_m(Wb,z)<.35: z+=1; continue
        L_=min(rw.uniform(14,34),S1-1-z); e_=z
        while e_<z+L_ and at_m(Wb,e_)>=.35: e_+=1
        L_=e_-z; w_=float(at_m(Wb,z))
        if L_>4 and rw.random()<min(.96,.45+w_*.9): q=np.linspace(z,e_,int(L_)+1); w=it(hi,q)-it(lo,q); g_=float(np.clip(np.median(w)*rw.uniform(.62,.86),2.,3.7)); lay('XR_CRACK_W',q,(it(hi,q)+it(lo,q))/2+rw.normal(0,.12)*np.median(w),g_,0,2.4,.0085,flip=rw.random()<.5,ph=rw.random()); KM_[0]+=L_
        z=e_+rw.uniform(0,2)
    z=S0+3.
    while z<S1-4:      # across the road
        d_=float(at_m(Dn,z))
        if d_>.15 and rw.random()<min(.9,d_*.6):
            w=float(it(hi,z)-it(lo,z)); a_=rw.uniform(0,.45); b_=min(.97,a_+rw.uniform(.35,.95)); x=np.linspace(it(lo,z)+.12+a_*(w-.24),it(lo,z)+.12+b_*(w-.24),max(4,int((b_-a_)*w/.6)+1)); v0=(5.5,6.7)[rw.integers(2)]; sk=rw.normal(0,.22); f=np.clip(np.minimum(np.arange(len(x)),np.arange(len(x))[::-1])/1.,.05,1)[:,None]; b=np.linspace(-.5,.5,3)[None]*f; zz=z+(x-x[0])*sk; Q=np.stack([at(zz+b[:,j]*.6,x) for j in range(3)],1)
            strip('XR_CRACK_L','WO_CRACK',Q,(x-x[0])/8+rw.random(),(v0+(.5+b)*.6)/8,.0115,170); KM_[2]+=1
        z+=rw.uniform(5,13)
    for _ in range(int((Wb>.18).sum()/45)):      # repairs, mostly on the bad stretches
        z=S0+float(rw.choice(np.where(Wb>.18)[0])); crack(z,float((it(hi,z)+it(lo,z))/2)+rw.normal(0,.8),int(rw.choice([2,3])))
# ragged edge: gravel where gravel lies beside the road, leaves and earth in the wood, earth with grass elsewhere; stays outside a painted edge line; on the circle only where no edge line is painted
import lines as LN_
eg={-1:np.zeros(m_,int)-(0 if EXTRA else 1),1:np.zeros(m_,int)-(0 if EXTRA else 1)}      # -1 unknown, 0 no line, 1 line
for a_,b_,sd_,k_ in LN_.E: eg[1 if sd_>0 else -1][slice(max(0,int(a_-S0)),max(0,int(b_-S0)))]=int(k_!='none')
def smooth_(b,L=9.): return fade_(np.asarray(b,bool),L)
u=np.arange(S0,S1,1.)
for sg,ed in((-1,lo),(1,hi)):
    e=it(ed,u); A,G,*_=fields(at(u,e+sg*.7),8); vil=np.any([(u>a)&(u<b)&(sg*c>0) for a,b,c in VIL],0) if VIL else np.zeros(len(u),bool); ln=at_m(eg[sg],u); ok=(A>.35)&(ln>=0 if EXTRA else ln==0)&(~vil if not EXTRA else True)
    q2=at(u,e+sg*2.); tn=np.array([len(x) for x in tt.query_ball_point(q2,9.)]); nz=noise3(np.c_[q2[:,0],0*u,q2[:,1]],38.,77+sg); kind=np.where((G<.3)|(nz>.42),0,np.where(tn>=2,1,2)); 
    for i_ in range(0,len(u),10): kind[i_:i_+10]=np.bincount(kind[i_:i_+10],minlength=3).argmax()      # no change more often than every 10 m
    bad=np.clip(at_m(Dn,u)*.8,0,1); base=(.0 if EXTRA else .08)+.24*(ln==1)-.05*bad+.05*noise3(np.c_[q2[:,0],0*u,q2[:,1]],17.,5+sg)
    for kd in(0,1,2,3):
        m=ok&(kind==kd) if kd<3 else ok&(bad>.45)&(ln!=1); f=smooth_(m,5.); sh=base+.45*(1-f) if kd<3 else .02+.2*(1-f); m&=np.r_[m[1:],m[-1:]]|np.r_[m[:1],m[:-1]]
        for a0 in range(0,len(u)-1,24):
            i=slice(a0,min(len(u),a0+25))
            if not m[i].any(): continue
            o=np.array([-.55,-.38,-.24,-.12,0.,.14,.32,.55]) if kd<3 else np.array([-.4,-.2,-.05,.08]); Q=np.stack([at(u[i],e[i]+sg*(d+sh[i])) for d in o],1); V=(kd+np.clip((o+.55)/1.1,.004,.996))/4; hh=(np.array([.013,.014,.015,.016,.018,.020,.022,.022]) if kd<3 else .012); strip('XR_EDGE_RAG','WO_EDGE',Q,u[i]/8-np.floor(u[a0]/8)+(.37 if sg>0 else 0),V,hh,230 if kd<3 else 150,m[i]); KM_[3]+=m[i].sum()
print('worn: webs %.0f m, long cracks %.0f m, across %d, ragged edge %.0f m; noted stretches %d'%(*KM_,len(LST)))

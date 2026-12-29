# things.py : walls, signs, lamps, bus stops, chapels, cracks of a section (things() in its spec) -> NAME_near.kn5, NAME_far.kn5
import sys,os; sys.path.insert(0,'circle'); from shim import *; m3=kit(); globals().update({k:v for k,v in m3.__dict__.items() if not k.startswith('__')}); use=xuse; use('main','paint_yellow'); from kit32 import borrow; borrow('KT_ASPH',IX['VG_ASPH']+'.kn5','VG_ASPH'); GLY.update(B=[(0,.16,0,1),(0,.54,0,.13),(0,.54,.44,.57),(0,.54,.87,1),(.46,.62,.1,.46),(.46,.62,.55,.9)],U=[(0,.16,0,1),(.46,.62,0,1),(0,.62,0,.14)])
def yellow(s0,s1,l0,l1): p=np.vstack([at('C',s,l) for s,l in((s0,l0),(s1,l0),(s1,l1),(s0,l1))]); y=gnd(p); K.quad('KT_DECAL','paint_yellow',np.c_[p[:,0],y+.013,p[:,1]],1.,lod=400,out=(0,1,0),cast=0)
def busword(s,l,ht=3.,w=1.05,d=1):      # BUS on the road, read driving in direction d
    x=-1.5*w
    for c in 'BUS':
        for a,b,e,f in GLY[c]: q=sorted((l+d*(x+a*w/.72),l+d*(x+b*w/.72))); t=sorted((s+d*e*ht,s+d*f*ht)); yellow(t[0],t[1],q[0],q[1])
        x+=w
def edge(a,b,side,d): s=np.arange(a,b+1.,2.); return [(x,float((it(hi,x) if side>0 else it(lo,x))+side*d)) for x in s]      # line at d metres outside the asphalt
from calm import ruler
def z_fill(s0,s1,g=1,kind='green',ht=.12):      # raised strip with a kerb between the real edge of the lane and the pavement behind it: 'green' lawn, 'pave' the pavement reaches to the lane.  g=1 right, -1 left
    s=np.arange(s0,s1+.01,1.); of=np.arange(2.5,10.,.1); k=np.load('data/lay.npz')['KI'+('R' if g>0 else 'L')][s.astype(int)]; ok=np.isfinite(k)
    if not ok.any(): note('no pavement for strip',s0,s1); return
    k=np.interp(s,s[ok],k[ok]); F=fields(at('C',np.repeat(s,len(of)),(g*of[None]*np.ones((len(s),1))).ravel()),8); A=np.minimum(F[0],F[1]).reshape(len(s),-1); e=np.abs(it(hi if g>0 else lo,s)); inn=(A<.03)|(of[None]<e[:,None]); m=~inn; a=np.where(m.any(1),of[m.argmax(1)],e)
    a=np.maximum(g1(np.maximum(a,e),3.,mode='nearest'),e)+.06; b=np.maximum(k-.02,a+.3); w=np.clip(np.minimum(s-s0,s1-s)/2.,.25,1); a=b-(b-a)*w; V=lambda l,h_:np.c_[at('C',s,g*l)[:,0],roady(s,g*l)+h_,at('C',s,g*l)[:,1]]
    P,Q=V(a+.15,ht),V(b+(.12 if kind=='pave' else 0),ht); i=np.arange(len(s)-1)*2; T=np.stack([P,Q],1).reshape(-1,3); I=np.vstack([np.c_[i,i+1,i+3],np.c_[i,i+3,i+2]]); f=np.cross(T[I[:,1]]-T[I[:,0]],T[I[:,2]]-T[I[:,0]])[:,1]<0; I[f]=I[f][:,::-1]
    K.tri(*(('1GRASS_KTG','RS_GRASS') if kind=='green' else ('1ROAD_KTPAVE','KT_ASPH')),T,I,T[:,[0,2]]/2.,900,cast=0); K.run('1ROAD_KTPAVE','KT_CONCMID',at('C',s,g*a),[(0,-.15),(0,ht-.02),(.02,ht+.01),(.15,ht+.01)],roady(s,g*a),2.,side=at('C',s,g*(a+1))-at('C',s,g*a)); note('strip',kind,s0,s1,g)
def rnd(l):      # line [(s,l),..] with round corners
    a=np.array(l,float); s=np.arange(a[0,0],a[-1,0]+.01,.25); return list(zip(s,g1(np.interp(s,a[:,0],a[:,1]),8.,mode='nearest'))) if len(a)>2 and len(s)>20 else l
def low(h,s,L,y,ht=.12):      # the kerb goes down to the road where a side road or drive begins at its end, very short pieces lie flat
    s=np.asarray(s,float); L=np.asarray(L,float); y=np.array(y,float); g=np.sign(np.median(L)) or 1.; ln=s[-1]-s[0]; f=np.ones(len(s))
    for e,x in((s[0],-1.),(s[-1],1.)):
        l=float(np.interp(e,s,L))+g*.6
        if min(float(np.minimum(*fields(at(h,np.array([e+x*q]),np.array([l])))[:2])[0]) for q in(.8,1.6))<.35: f=np.minimum(f,np.clip(abs(s-e)/1.3,0,1))
    return y-(ht-.018)*(1-f*f*(3-2*f)*np.clip((ln-3)/2.,0,1))
m3.LOW=low; PV=[]
def across():      # narrow drives between two pieces of the same pavement: the pavement goes on, flush with the ground
    for sd in(-1,1):
        P=sorted(p for p in PV if p[2]==sd)
        for p,q in zip(P[:-1],P[1:]):
            a,b=p[1],q[0]
            if not .8<b-a<9.5 or abs(p[3]-q[3])>.4: continue
            t=np.linspace(a,b,int(b-a)+2); e=np.abs(it(hi if sd>0 else lo,t)); W=np.linspace(p[3],q[3],len(t)); mid=at('C',t,sd*(e+1.5)); dd,j=TA.query(mid)
            if (WA[j][dd<WA[j]+.5]>2.3).any(): note('gap stays, side road',a,b); continue
            Z=[at('C',t,sd*(e+.05+W*q_)) for q_ in(0,.5,1)]; Y=[g_(z)+.022 for z in Z]; m_=p[4]
            for i in range(len(t)-1):
                for j_ in(0,1): c=[(j_,i),(j_,i+1),(j_+1,i+1),(j_+1,i)]; K.quad('KT_PATCH',m_,[np.array([Z[x][k_,0],Y[x][k_],Z[x][k_,1]]) for x,k_ in c],2.,uv=np.array([Z[x][k_] for x,k_ in c])/2.,out=(0,1,0),cast=0)
            note('pavement goes on over a drive',round(a,1),round(b,1),sd)
def pave(s0,s1,side,W,d=.05,ht=.12,m='KT_CONCMID'):      # raised pavement with kerb along the asphalt, W wide
    if s1-s0<4.5: note('too short for a pavement',s0,s1,side); return
    s,L,P=K.line('C',s0,s1,edge(s0,s1,side,d),1.); n=out('C',s,L); y=low('C',s,L,g1(g_(P-n*.15),2,mode='nearest'),ht); PV.append((s0,s1,side,W,m)); K.run('1ROAD_KTPAVE',m,P,[(0,-.15),(0,ht-.02),(.02,ht),(.14,ht)],y,2.,side=n); K.run('1ROAD_KTPAVE',m,P,[(.14,ht),(W,ht+.02),(W,-.03),(W+.4,-.45)],y,2.,side=n); note('pavement',s0,s1,side)
def capfence(s0,s1,l,wh,ht,m='KT_WDARK',step=2.6):      # timber fence standing on a wall's concrete cap
    s,L,P=K.line('C',s0,s1,l,step); n=out('C',s,L); L=outward('C',s,L,P,n); P=at('C',s,L); y=g1(np.minimum(g_(P-n*.1),g_(P-n)+.5)+wh,2,mode='nearest')+.1; P=P+n*.25; v=lambda i,u:np.array([P[i,0],y[i]+u,P[i,1]]); [K.beam('KT_FENCE',m,v(i,-.1),v(i,ht),.14,lod=500) for i in range(len(s))]; [K.beam('KT_FENCE',m,v(i,u),v(i+1,u),.05,.15,lod=600) for i in range(len(s)-1) for u in(ht*.25,ht*.57,ht*.9)]
def z_isle(s0,s1,g=1,d=.45,w=1.3,ht=.13):      # kerbed grass strip between the lane and a car park; d from the edge of the lane, w wide, narrow round ends.  g=1 right, -1 left
    s=np.arange(s0,s1+.01,.5); e=np.abs(it(hi if g>0 else lo,s)); f=np.sqrt(np.clip(1-(1-np.clip(np.minimum(s-s0,s1-s)/(w/2),0,1))**2,.02,1)); m=e+d+w/2; a,b=m-w/2*f,m+w/2*f; V=lambda l,h_:np.c_[at('C',s,g*l)[:,0],roady(s,g*l)+h_,at('C',s,g*l)[:,1]]
    P,Q=V(a+.1,ht),V(b-.1,ht); i=np.arange(len(s)-1)*2; T=np.stack([P,Q],1).reshape(-1,3); I=np.vstack([np.c_[i,i+1,i+3],np.c_[i,i+3,i+2]]); n_=np.cross(T[I[:,1]]-T[I[:,0]],T[I[:,2]]-T[I[:,0]])[:,1]<0; I[n_]=I[n_][:,::-1]; K.tri('1GRASS_KTG','RS_GRASS',T,I,T[:,[0,2]]/2.,900,cast=0)
    for l,o in((a,1),(b,-1)): K.run('1ROAD_KTPAVE','KT_CONCMID',at('C',s,g*l),[(0,-.15),(0,ht-.02),(.02,ht+.01),(.12,ht+.01)],roady(s,g*l),2.,side=at('C',s,g*(l+o))-at('C',s,g*l))
    note('kerbed strip',s0,s1,g)
def lowered(ht=.03):      # pavement with a lowered kerb across drives and yards, from data/lowwalk.json (circle/lowwalk.py)
    if not os.path.exists('data/lowwalk.json'): return
    for g,P_,ht,line in json.load(open('data/lowwalk.json')):
        c=np.array(P_,float)
        if not S0<=c[0,0]<S1: continue
        s=np.arange(c[0,0],c[-1,0]+.01,.5); l=np.interp(s,c[:,0],c[:,1]); w=np.interp(s,c[:,0],c[:,2]); q=[at('C',s,g*(l+x)) for x in(.0,.02,.14)]+[at('C',s,g*(l+.14+(w-.14)*x)) for x in(.33,.66,1.)]; Y=[g1(g_(p),1.,mode='nearest') for p in q]; ht=ht if ht>.05 else ht+(.115-ht)*np.clip(1.6-np.minimum(s-s[0],s[-1]-s)/min(1.5,(s[-1]-s[0])/3),0,1); Y=[Y[0]-.05,Y[0]+ht,Y[2]+ht]+[y+ht for y in Y[3:]]
        nb=[x[4] for x in PV if x[2]==g and (abs(x[0]-c[-1,0])<3 or abs(x[1]-c[0,0])<3)]; top=nb[0] if nb else 'KT_ASPH'      # same surface as the pavement it joins
        for j in range(5):
            mt='KT_CONCMID' if j<2 else top; T=np.stack([np.c_[q[j][:,0],Y[j],q[j][:,1]],np.c_[q[j+1][:,0],Y[j+1],q[j+1][:,1]]],1).reshape(-1,3); i=np.arange(len(s)-1)*2; I=np.vstack([np.c_[i,i+1,i+3],np.c_[i,i+3,i+2]]); n=np.cross(T[I[:,1]]-T[I[:,0]],T[I[:,2]]-T[I[:,0]])[:,1]<0; I[n]=I[n][:,::-1]; K.tri('1ROAD_KTPAVE',mt,T,I,T[:,[0,2]]/2.,900,cast=0)
        if line and S0>=68000 and np.median(w)>2.4:      # the white line of the foot and cycle path goes on
            o0,o1=json.load(open('data/lineoff.json')).get('%d_%.1f'%(g,c[0,0]),(1.59,1.59)); a,b=[at('C',s,g*(l+np.interp(s,[c[0,0],c[-1,0]],[o0,o1])+x)) for x in(-.05,.05)]; ya,yb=[g1(g_(p),1.,mode='nearest')+ht+.025 for p in(a,b)]
            for i in range(len(s)-1): K.quad('KT_DECAL','KT_DECAL',[np.array([p[k_,0],y_[k_],p[k_,1]]) for p,y_,k_ in((a,ya,i),(a,ya,i+1),(b,yb,i+1),(b,yb,i))],1.,uv=np.array([[.3,.8],[.3,.8],[.4,.8],[.4,.8]]),out=(0,1,0),lod=250,cast=0)
        note('lowered pavement',c[0,0],c[-1,0],g)
    for g,P_ in json.load(open('data/curbfill.json')):
        c=np.array(P_,float)
        if not S0<=c[0,0]<S1: continue
        s=c[:,0]; e=np.abs(it(hi if g>0 else lo,s)); a,b=g*(e-.12),g*(g1(c[:,1],1.,mode='nearest')+.06); T=np.stack([np.c_[at('C',s,l)[:,0],roady(s,l)+.014,at('C',s,l)[:,1]] for l in(a,b)],1).reshape(-1,3); i=np.arange(len(s)-1)*2; I=np.vstack([np.c_[i,i+1,i+3],np.c_[i,i+3,i+2]]); n=np.cross(T[I[:,1]]-T[I[:,0]],T[I[:,2]]-T[I[:,0]])[:,1]<0; I[n]=I[n][:,::-1]; K.tri('1ROAD_KTFILL','KT_ASPH',T,I,T[:,[0,2]]/2.,900,cast=0)
_LW=[(g,c[0][0],c[-1][0]) for g,c,ht_,_ in json.load(open('data/lowwalk.json'))] if os.path.exists('data/lowwalk.json') else []; _kb=kerb
def kerb(h,s0,s1,l,*a,**k):      # no stub of high kerb where the pavement is lowered or ends anyway
    g=np.sign(l[0][1] if isinstance(l,(list,tuple)) else np.ravel(l)[-1]); m=(s0+s1)/2
    if s1-s0<4 and any(x==g and p-.5<=m<=q+.5 for x,p,q in _LW): note('kerb stub left out',s0,s1); return
    return _kb(h,s0,s1,l,*a,**k)
exec(open('circle/spec_%s.py'%NAME,encoding='utf-8').read(),globals()); things(); across(); lowered(); print(len(LOG),'findings placed'); [print('  ',*x) for x in LOG if x[0] in('forward','steep box')]
_n=('_near','_far')
K.save(NAME+_n[0]+'.kn5',NAME+_n[0]); F.d and F.save(NAME+_n[1]+'.kn5',NAME+_n[1])

# world.py : the finished axis and side roads as fields: where is asphalt, how high is it, whose ground is it
import sys,pickle; sys.path.insert(0,'circle'); sys.path.insert(0,'scripts'); from base import *; from scipy.spatial import cKDTree
_z=np.load('data/axis.npz'); XP=_z['P'].astype(float); rt=_z['rt']; lo,hi,lL,lR,RY,CF,BR=[_z[k] for k in('lo','hi','lL','lR','ry','cf','br')]; RING=_z['ring']; MID=_z['mid'] if 'mid' in _z.files else 0*lo; LC=_z['lC'] if 'lC' in _z.files else 0*lo      # LC: the painted centre line (calm.py)
#      # MID: true middle of the asphalt beside the measuring line
n=len(XP); I_=np.arange(n); tr=cKDTree(XP)
told=cKDTree(np.array([[1e7,1e7]]))      # points of an older track that borders on this one: none
it=lambda a,s:np.interp(s,I_,a)
def step(x): t=np.clip(x,0,1); return t*t*(3-2*t)
def proj(q,W=4):      # -> s, l (right +), distance
    q=np.asarray(q,float); d,j=tr.query(q,workers=W); best=np.full(len(q),1e18); S=j.astype(float)
    for a in(j-1,j):
        a=np.clip(a,0,n-2); e=XP[a+1]-XP[a]; t=np.clip(((q-XP[a])*e).sum(1)/(e*e).sum(1),0,1); dd=((q-XP[a]-e*t[:,None])**2).sum(1); m=dd<best; best=np.where(m,dd,best); S=np.where(m,a+t,S)
    N=np.c_[it(rt[:,0],S),it(rt[:,1],S)]; c=np.c_[it(XP[:,0],S),it(XP[:,1],S)]; return S,((q-c)*N).sum(1),np.sqrt(best)
def at(s,l): s=np.asarray(s,float); return np.c_[it(XP[:,0],s)+it(rt[:,0],s)*l,it(XP[:,1],s)+it(rt[:,1],s)*l]
def roady(s,l): return it(RY,s)+it(CF,s)*np.clip(l,it(lo,s)-.4,it(hi,s)+.4)
SR=pickle.load(open('data/side.pkl','rb'))
for _i,_o in enumerate(SR): _o['_i']=_i      # number in side.pkl, data/jfix.json uses it
import roads as RD      # traced side roads and areas of the sections (circle/roads_NAME.py)
_off={str(x) for x in RD.get('OSM_OFF')}; SR=[o for o in SR if str(o['id']) not in _off]
def slp(v): return np.vstack([at(np.array([float(p[0])]),float(p[1])) if len(p)==2 else d2w(w2d(XP[int(p[0])][None])+np.array([[float(p[1]),float(p[2])]])) for p in v])      # a point is (s,l) or (s,east,north): metres from the road middle at s
for _k,_v in enumerate(RD.get('SIDE')):      # (points [(s,l),..] from the road outwards, width or list of widths, 'asph'|'grav')
    _p=slp(_v[0]); _L=np.r_[0,np.cumsum(np.hypot(*np.diff(_p,axis=0).T))]; _w=np.full(len(_p),float(_v[1])) if np.isscalar(_v[1]) else np.array(_v[1],float); assert len(_w)==len(_p) and _L[-1]>2 and _v[2] in('asph','grav'),('SIDE',_v); _t=np.linspace(0,_L[-1],max(5,int(_L[-1])+1)); _q=np.c_[np.interp(_t,_L,_p[:,0]),np.interp(_t,_L,_p[:,1])]
    if len(_q)>12: _e=np.clip(np.minimum(np.arange(len(_q)),np.arange(len(_q))[::-1])/3.,0,1)[:,None]; _q=_q*(1-_e)+np.c_[g1(_q[:,0],1.5),g1(_q[:,1],1.5)]*_e
    _d=tr.query(_q)[0]; SR.append(dict(p=_q,w=float(np.median(_w)),ws=np.interp(_t,_L,_w),h='traced',grav=_v[2]=='grav',id='t%d'%_k,s=int(_v[0][0][0]),d=float(_d.min()),rb=False))
def _dense(p,k=3): t=np.arange(0,len(p)-1+1e-9,1/k); i=np.arange(len(p)); return np.c_[np.interp(t,i,p[:,0]),np.interp(t,i,p[:,1])]
# junction corrections (Street View, aerial photo): data/jfix.json  {side road number: {end 0/-1, w, wm width at the mouth, level (bridge), g steepest allowed}} ; made by jfix.py
import os,json; JF={int(k):v for k,v in json.load(open('data/jfix.json')).items()} if os.path.exists('data/jfix.json') else {}
def jheight(o,q,y,f):      # height along a joining side road: starts at the main road's edge, no steeper than allowed while it is near
    s,l,d=proj(q,1); a,b=it(lo,s),it(hi,s); g=np.maximum(a-l,l-b); k=np.where(g<=.6)[0]
    if not len(k): k=np.array([int(np.argmin(g+d*.01))])
    j=k.max() if f['end']==0 else k.min(); ye=float(roady(s[[j]],l[[j]])[0]); D=abs(np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]-np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))][j]); out=(np.arange(len(q))>=j) if f['end']==0 else (np.arange(len(q))<=j)
    if f.get('level'): z=np.full(len(q),ye)
    else: L_=np.where(D<4,D*f['g']*.35,4*f['g']*.35+(D-4)*f['g']); z=np.clip(y,ye-L_,ye+L_)
    w_=np.clip((D-60)/60,0,1); z=z*(1-w_)+y*w_; return np.where(out,z,y),D      # fades back to the measured ground between 60 and 120 m
from fixes import ISL,LEVEL
RING=np.reshape(RING,(-1,3))
_at={o_['_i']:o_ for o_ in SR if '_i' in o_}      # by number in side.pkl, not by place in the shortened list
for i_,f_ in JF.items():
    if i_ not in _at: continue
    if 'p' in f_: _at[i_]['p']=np.array(f_['p'],float)      # mouth moved to where Street View shows it
    if 'grav' in f_: _at[i_]['grav']=f_['grav']      # surface as seen in Street View
def _mk(sel):
    P=[];W=[];Y=[]
    for i,o in enumerate(SR):
        if sel(o):
            q=_dense(o['p']); y=dem(w2d(q))-Y0; y=np.interp(np.arange(len(y)),np.where(np.isfinite(y))[0],y[np.isfinite(y)]) if np.isfinite(y).any() else np.zeros(len(y)); w=np.interp(np.linspace(0,1,len(q)),np.linspace(0,1,len(o['p'])),o['ws'])/2 if 'ws' in o else np.full(len(q),o['w']/2); y=g1(y,9,mode='nearest')
            for f in([JF[o['_i']]]+JF[o['_i']].get('more',[]) if o.get('_i') in JF else []):      # a lane can join the main road at both ends
                y,D=jheight(o,q,y,f); y=g1(y,3,mode='nearest'); w0=f.get('w',o['w']); w=np.where(D<max(20,D.max()/2),(w0+(f.get('wm',w0)-w0)*step((15-D)/9))/2,w)
            for f in([JF[o['_i']]]+JF[o['_i']].get('more',[]) if o.get('_i') in JF else []):      # no opening here in reality: the side road stays away from the main road
                if not f.get('none') or not len(q): continue
                s_,l_,_=proj(q,1); k_=(np.maximum(it(lo,s_)-l_,l_-it(hi,s_))>f['none'][1])|(abs(s_-f['none'][0])>70); q,w,y=q[k_],w[k_],y[k_]
            if len(q)<4: continue
            P.append(q); W.append(w); Y.append(y)
    if not P: return cKDTree(np.array([[1e6,1e6]])),np.array([1.]),np.array([0.])
    return cKDTree(np.vstack(P)),np.concatenate(W),np.concatenate(Y)
TA,WA,YA=_mk(lambda o:not o['grav'] and not o['rb']); TG,WG,YG=_mk(lambda o:o['grav']); TB,WB,YB=_mk(lambda o:o['rb'])
RC_,RP_,RO_=np.array([1e6,1e6]),np.zeros(3),np.zeros(2)
# drivable areas: bus bays, petrol station forecourts, car parks, wide mouths; (kind 'asph'|'grav', corners [(s,l),..])
from matplotlib.path import Path as _MP
AREAS=[]
def _along(v):      # the border of an area that runs along the lane follows its bends (a straight line there would leave a strip of grass between them)
    o=[]
    for a,b in zip(v,list(v[1:])+[v[0]]):
        o.append(a)
        if len(a)==2==len(b) and abs(b[0]-a[0])>6 and a[1]*b[1]>0:
            e=lambda p:abs(p[1])-float(it(hi,p[0]) if p[1]>0 else -it(lo,p[0]))
            if e(a)<1.2 and e(b)<1.2:
                k=int(abs(b[0]-a[0])/2.5); o+=[(a[0]+(b[0]-a[0])*j/k,np.sign(a[1])*(float(it(hi,a[0]+(b[0]-a[0])*j/k) if a[1]>0 else -it(lo,a[0]+(b[0]-a[0])*j/k))+min(e(a)+(e(b)-e(a))*j/k,-.3 if e(a)<.25 and e(b)<.25 else 9))) for j in range(1,k)]
    return o
for _k,_v in RD.get('AREA'):
    _p=slp(_along(_v)); _p=np.vstack([_p,_p[:1]]); _L=np.r_[0,np.cumsum(np.hypot(*np.diff(_p,axis=0).T))]; _t=np.arange(0,_L[-1],.2); _b=np.c_[np.interp(_t,_L,_p[:,0]),np.interp(_t,_L,_p[:,1])]; AREAS.append((_k,_MP(_p),cKDTree(_b),_b.min(0),_b.max(0)))
def _area(q,kind,far=30.):      # signed distance to the nearest area of that kind, negative inside
    o=np.full(len(q),99.)
    for k,mp,t,a,b in AREAS:
        if k!=kind: continue
        i=np.where(((q>a-far)&(q<b+far)).all(1))[0]
        if len(i): d=t.query(q[i])[0]; o[i]=np.minimum(o[i],np.where(mp.contains_points(q[i]),-d,d))
    return o
_D1=None
def _yard0(q):      # smooth real ground height under an area
    e=w2d(q); y=np.nanmean([dem(e+np.array(o)) for o in((0,0),(1.2,0),(-1.2,0),(0,1.2),(0,-1.2),(2,2),(-2,2),(2,-2),(-2,-2))],0)-Y0; return np.nan_to_num(y)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
_side={}
def _far(v,T_,j,s,l,f):      # a wide mouth must not push the asphalt out on the other side of the main road
    k=id(T_)
    if k not in _side: S_,L_,_=proj(np.asarray(T_.data),8); _side[k]=(S_,L_)
    S_,L_=_side[k]; return np.where((f>0)&(abs(l)<16)&(abs(s-S_[j])<30)&(l*L_[j]<0)&(abs(L_[j])<16),v+99.,v)
def _yard(q):      # on the newer roundabout: the plane of its ring
    y=_yard0(q); d=np.hypot(*(np.asarray(q)-RC_).T); w=np.clip((45-d)/12.,0,1); return y*(1-w)+((np.asarray(q)-RO_)@RP_[:2]+RP_[2])*w
def fields(q,W=4):      # A: asphalt (all roads), G: gravel roads, f: main road; negative = inside
    s,l,d=proj(q,W); a,b=it(lo,s),it(hi,s); f=np.maximum(a-l,l-b); f=np.where(d>abs(l)+.3,np.maximum(f,d-3),f); da,ja=TA.query(q,workers=W); dg,jg=TG.query(q,workers=W); db,jb=TB.query(q,workers=W); fa=da-WA[ja]; fg=dg-WG[jg]; fa,fg=_far(fa,TA,ja,s,l,f),_far(fg,TG,jg,s,l,f); fb=db-WB[jb]; ha=_area(q,'asph') if AREAS else np.full(len(q),99.); hg=_area(q,'grav') if AREAS else ha
    A=np.where(abs(f)+abs(fa)>14,np.minimum(f,fa),smin(f,fa,5.)); A=np.where(db<45,np.minimum(np.minimum(f,fa),fb),A); G=np.where(abs(f)+abs(fg)>10,np.minimum(f,fg),smin(np.minimum(f,fa),fg,4.)); G=np.where(G>f,G,np.minimum(G,fg)); A=np.minimum(A,ha); G=np.minimum(G,hg)
    for x,z,r in RING: isl=r-3.4-np.hypot(q[:,0]-x,q[:,1]-z); A,G,f=np.maximum(A,isl),np.maximum(G,isl),np.maximum(f,isl)      # islands stay green
    return A,G,s,l,d,f,(fa,ja,fg,jg,fb,jb)
def surface(q,W=4,F=None):      # height of the drivable surface, continued a little beyond its edges, and distance outside of it
    A,G,s,l,d,f,(fa,ja,fg,jg,fb,jb)=F or fields(q,W); ym=roady(s,l); fs=np.minimum(np.minimum(fa,fg),fb); ys=np.where(fb<=np.minimum(fa,fg),YB[jb],np.where(fa<=fg,YA[ja],YG[jg])); w=step(np.maximum(f,0)/9)*step((14-fs)/12); w=np.where(f<=0,0,w); 
    if AREAS:
        ha=np.minimum(_area(q,'asph'),_area(q,'grav')); i=np.where((ha<4)&(f>0))[0]
        if len(i): k=step(1-np.maximum(ha[i],0)/4); wa=step(f[i]/9); y1=ym[i]*(1-wa)+_yard(q[i])*wa; y0=ym[i]*(1-w[i])+ys[i]*w[i];
        if len(i):
            for a_,b_,g_,r_ in LEVEL: m_=(s[i]>a_)&(s[i]<b_)&(l[i]*g_>0); y1[m_]=ym[i][m_]+np.clip(y1[m_]-ym[i][m_],-r_*f[i][m_]-.02,r_*f[i][m_]+.02)
            o=ym*(1-w)+ys*w; o[i]=y0*(1-k)+y1*k; return o,np.minimum(A,G)
    return ym*(1-w)+ys*w,np.minimum(A,G)
def keep(q,W=4):      # >0: ground of the circle, <0: ground of v33
    a,i=tr.query(q,workers=W); b,_=told.query(q,workers=W); k=b-a
    for e,g in((XP[0],XP[3]-XP[0]),(XP[-1],XP[-4]-XP[-1])):
        g=g/np.linalg.norm(g); v=(q-e)@g; m=np.hypot(*(q-e).T)<400; k=np.where(m&(abs(k)<1.5),v,k)
    return k
def tuck(V):      # ground corners that reach under the asphalt edge go 2 cm below it (not on the roundabout islands); changes and returns V (x y z first)
    q=V[:,[0,2]].astype(float); m=np.where(tr.query(q,distance_upper_bound=12,workers=16)[0]<12)[0]
    if not len(m): return V
    s,l,d=proj(q[m],8); i=np.zeros(n,bool)
    for x,z,r in RING: i|=np.hypot(XP[:,0]-x,XP[:,1]-z)<r+3
    k=(l>it(lo,s)+.02)&(l<it(hi,s)-.02)&~(i[np.clip(s.astype(int),0,n-1)]&(l<0)); m=m[k]; V[m,1]=np.minimum(V[m,1],roady(s[k],l[k])-.02); return V

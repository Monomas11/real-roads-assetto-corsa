import sys,io,contextlib,re,math; sys.path.insert(0,'scripts')
with contextlib.redirect_stdout(io.StringIO()): from warp import *
from kw import *; from PIL import Image; import housetex as HT; import json
from collections import defaultdict
r=np.random.default_rng(44); K=Kn(120); km=read('out/k_main.kn5'); mn=[m.name for m in km.mats]; e_=np.load('scratchpad/edge2.npz'); lo,hi=e_['lo'],e_['hi']; UP=np.array([0,1.,0]); LOD=(0,900)
# ground lookup
GT=np.vstack([o.v[o.i][:,:,:3] for o,_,_ in walk(km.root) if o.type==2 and re.match(r'1GRASS|1ROCK|1ROAD',o.name)]).astype(float)
class Ground:
    def __init__(s,c,R): m=np.hypot(GT[:,:,0].mean(1)-c[0],GT[:,:,2].mean(1)-c[1])<R; s.t=GT[m]
    def y(s,x,z):
        a,b,c=s.t[:,0],s.t[:,1],s.t[:,2]; e=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((b[:,2]-c[:,2])*(x-c[:,0])+(c[:,0]-b[:,0])*(z-c[:,2]))/e; v=((c[:,2]-a[:,2])*(x-c[:,0])+(a[:,0]-c[:,0])*(z-c[:,2]))/e; m=(u>=-1e-5)&(v>=-1e-5)&(u+v<=1.00001); return (u*a[:,1]+v*b[:,1]+(1-u-v)*c[:,1])[m].max() if m.any() else np.nan
class House:
    def __init__(s,nm,cx,cz,y0,front): f=np.array(front,float); f/=np.linalg.norm(f); s.nm=nm; s.f=np.array([f[0],0,f[1]]); s.r=np.cross(-s.f,UP); s.o=np.array([cx,y0,cz])
    def w(s,p): p=np.asarray(p,float); return s.o+p[...,:1]*s.r+p[...,1:2]*UP+p[...,2:3]*s.f     # local: x right (seen from the road), y up, z towards the road
    def poly(s,m,p,scale=3.,uv=None,out=None,name='HX_BODY',fl=(1,1,0),lod=LOD,phys=False):   # convex planar polygon
        q=s.w(p); n_=np.cross(q[1]-q[0],q[2]-q[0]); 
        if np.linalg.norm(n_)<1e-9: n_=np.cross(q[2]-q[0],q[3]-q[0])
        n_/=np.linalg.norm(n_); 
        if out is not None and n_@(s.r*out[0]+UP*out[1]+s.f*out[2])<0: q=q[::-1]; n_=-n_; uv=None if uv is None else uv[::-1]; p=np.asarray(p)[::-1]
        p=np.asarray(p,float)
        if uv is None:
            ln=np.array([n_@s.r,n_[1],n_@s.f]); a=np.abs(ln); 
            if a[1]>.35 and a[1]<.985: t=np.array([ln[2],0,-ln[0]]); t/=np.linalg.norm(t); b=np.cross(ln,t); uv=np.c_[p@t,-(p@b)*np.sign(b[1])]/scale
            elif a[1]>=.985: uv=p[:,[0,2]]/scale
            else: uv=np.c_[p[:,0] if a[2]>a[0] else p[:,2],-p[:,1]]/scale
        K.add(('1WALL_' if phys else '')+name,m,v11(q,np.repeat(n_[None],len(q),0),np.asarray(uv,float)),[[0,i,i+1] for i in range(1,len(q)-1)],lod,fl)
    def box(s,m,a,b,scale=3.,name='HX_TRIM',lod=(0,350),fl=(1,1,0),skip=''):
        a,b=np.minimum(a,b),np.maximum(a,b); x0,y0,z0=a; x1,y1,z1=b; F={'f':([(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],(0,0,1)),'b':([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,-1)),'l':([(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],(-1,0,0)),'r':([(x1,y0,z0),(x1,y0,z1),(x1,y1,z1),(x1,y1,z0)],(1,0,0)),'t':([(x0,y1,z0),(x1,y1,z0),(x1,y1,z1),(x0,y1,z1)],(0,1,0)),'d':([(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)],(0,-1,0))}
        for q,(p,o) in F.items():
            if q not in skip: s.poly(m,p,scale,out=o,name=name,lod=lod,fl=fl)
    def body(s,wall,x0,x1,z0,z1,eave,ridge,roof,axis='x',eaveR=None,over=.7,gable=None,plinth=None,wside=None,ridgex=None,y0=-1.5):
        er=eave if eaveR is None else eaveR; zm=(z0+z1)/2; xm=(x0+x1)/2 if ridgex is None else ridgex; ph=dict(name='HX_WALL',phys=True); ws=wside or wall; S=lambda m,p,o:s.poly(m,p,out=o,**ph)
        if axis=='x':
            S(wall,[(x0,y0,z1),(x1,y0,z1),(x1,eave,z1),(x0,eave,z1)],(0,0,1)); S(wall,[(x0,y0,z0),(x1,y0,z0),(x1,eave,z0),(x0,eave,z0)],(0,0,-1))
            for x,o in((x0,-1),(x1,1)): S(ws,[(x,y0,z0),(x,y0,z1),(x,eave,z1),(x,eave,z0)],(o,0,0)); S(gable or ws,[(x,eave,z0),(x,eave,z1),(x,ridge,zm)],(o,0,0))
            k=(ridge-eave)/(z1-zm); a,b=x0-over,x1+over; R=[[(a,ridge,zm),(b,ridge,zm),(b,eave-k*over,z1+over),(a,eave-k*over,z1+over)],[(a,ridge,zm),(b,ridge,zm),(b,eave-k*over,z0-over),(a,eave-k*over,z0-over)]]
        else:
            S(ws,[(x0,y0,z0),(x0,y0,z1),(x0,eave,z1),(x0,eave,z0)],(-1,0,0)); S(ws,[(x1,y0,z0),(x1,y0,z1),(x1,er,z1),(x1,er,z0)],(1,0,0)); mn_=min(eave,er)
            for z,o in((z1,1),(z0,-1)): S(wall,[(x0,y0,z),(x1,y0,z),(x1,mn_,z),(x0,mn_,z)],(0,0,o)); S(gable or wall,[(x0,mn_,z),(x1,mn_,z),(x1,er,z),(xm,ridge,z),(x0,eave,z)],(0,0,o))
            kl,kr=(ridge-eave)/(xm-x0),(ridge-er)/(x1-xm); a,b=z0-over,z1+over; R=[[(xm,ridge,a),(xm,ridge,b),(x0-over,eave-kl*over,b),(x0-over,eave-kl*over,a)],[(xm,ridge,a),(xm,ridge,b),(x1+over,er-kr*over,b),(x1+over,er-kr*over,a)]]
        for q in R:
            q=np.array(q,float)+[0,.16,0]; s.poly(roof,q,out=(0,1,0),name='HX_ROOF'); u=q-[0,.15,0]; s.poly('HX_RAIL',u,out=(0,-1,0),name='HX_ROOF',scale=1.6)
            for i in range(4): j=(i+1)%4; c=q.mean(0); m_=(q[i]+q[j])/2-c; s.poly('HX_RAIL',[u[i],u[j],q[j],q[i]],out=tuple(m_),name='HX_ROOF',scale=1.6)
        # gutters and downpipes at the low edges
        for q in R:
            q=np.array(q); g0,g1=q[2]+[0,.03,0],q[3]+[0,.03,0]; d=np.sign(q[2]-q[1]); w_=np.array([.07 if axis!='x' else 0,0,.07 if axis=='x' else 0]); s.box('HX_METAL',np.minimum(g0,g1)-w_+[0,0,0],np.maximum(g0,g1)+w_+[0,.11,0],1.)
        if plinth: s.box(plinth[0],(x0-.03,y0,z0-.03),(x1+.03,plinth[1],z1+.03),name='HX_BODY',lod=LOD,skip='td')
        s.dim=(x0,x1,z0,z1)
    def op(s,cell,x,y,w,h,side='f',z=None,frame='HX_TRIMW',sill=True,lit=False,flowers=False,fw=.09):   # opening on a wall; x along the wall, y bottom
        x0,x1,z0,z1=s.dim; m='HX_LIT' if lit else 'HX_OPEN'; c=cell; u0,v0=(c%4)/4+.003,(c//4)/4+.003; u1,v1=u0+.244,v0+.244
        if side=='f': zz=(z1 if z is None else z)+.045; p=[(x-w/2,y,zz),(x+w/2,y,zz),(x+w/2,y+h,zz),(x-w/2,y+h,zz)]; o=(0,0,1); B=lambda a,b,d0,d1:((a,d0,zz-.04),(b,d1,zz+.045))
        elif side=='l': xx=x0-.045; p=[(xx,y,x-w/2),(xx,y,x+w/2),(xx,y+h,x+w/2),(xx,y+h,x-w/2)]; o=(-1,0,0); B=lambda a,b,d0,d1:((xx+.04,d0,a),(xx-.045,d1,b))
        elif side=='b': zz=z0-.045; p=[(x+w/2,y,zz),(x-w/2,y,zz),(x-w/2,y+h,zz),(x+w/2,y+h,zz)]; o=(0,0,-1); B=lambda a,b,d0,d1:((a,d0,zz-.045),(b,d1,zz+.04))
        else: xx=x1+.045; p=[(xx,y,x+w/2),(xx,y,x-w/2),(xx,y+h,x-w/2),(xx,y+h,x+w/2)]; o=(1,0,0); B=lambda a,b,d0,d1:((xx-.04,d0,a),(xx+.045,d1,b))
        s.poly(m,p,uv=np.array([(u0,v1),(u1,v1),(u1,v0),(u0,v0)]),out=o,name='HX_OPEN',lod=(0,600))
        if frame:
            for a,b,d0,d1 in((x-w/2-fw,x-w/2,y-.02,y+h+fw),(x+w/2,x+w/2+fw,y-.02,y+h+fw),(x-w/2,x+w/2,y+h,y+h+fw)): s.box(frame,*B(a,b,d0,d1),scale=1.)
        if sill: q0,q1=B(x-w/2-.12,x+w/2+.12,y-.10,y); q1=np.array(q1)+np.array(o)*.10; s.box('HX_CONC',q0,q1,1.5)
        if flowers and side=='f': s.box('HX_RAIL',(x-w/2,y-.05,zz+.04),(x+w/2,y+.14,zz+.26),1.); s.cards((x-w/2,y+.05,zz+.16),(x+w/2,y+.05,zz+.16),.42,1)
        elif flowers: pass
    def cards(s,a,b,h,cell,n=None,two=True):      # leafy strip between two points
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=n or max(1,int(L/.45))
        for i in range(n):
            t=(i+.5)/n; c=a+(b-a)*t; w=L/n*1.35; d=(b-a)/L; 
            for e in(-1,1): an=e*r.uniform(.2,.7); dd=np.array([d[0]*math.cos(an)-d[2]*math.sin(an),0,d[0]*math.sin(an)+d[2]*math.cos(an)])*w/2; hh=h*r.uniform(.85,1.15); q=s.w(np.array([c-dd,c+dd,c+dd+[0,hh,0],c-dd+[0,hh,0]])); nn=np.repeat((s.f*.4+UP*.8)[None],4,0); K.add('HX_PLANTS','HX_GREEN',v11(q,nn,np.array([(cell/2+.01,.99),(cell/2+.49,.99),(cell/2+.49,.01),(cell/2+.01,.01)])),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(0,260),(1,1,0))
    def balcony(s,x0,x1,y,dep=1.3,z=None,side='f',mat_='HX_RAIL'):
        z1=s.dim[3] if z is None else z; s.box('HX_CONC',(x0,y-.18,z1),(x1,y,z1+dep),2.)
        for q in range(4): s.box(mat_,(x0,y+.10+q*.24,z1+dep-.05),(x1,y+.28+q*.24,z1+dep-.01),1.2); s.box(mat_,(x0,y+.10+q*.24,z1),(x0+.04,y+.28+q*.24,z1+dep),1.2); s.box(mat_,(x1-.04,y+.10+q*.24,z1),(x1,y+.28+q*.24,z1+dep),1.2)
        for x in np.linspace(x0+.05,x1-.05,max(3,int((x1-x0)/1.6)+1)): s.box(mat_,(x-.05,y,z1+dep-.12),(x+.05,y+1.05,z1+dep-.05),1.2)
        s.box(mat_,(x0-.03,y+1.02,z1+dep-.14),(x1+.03,y+1.08,z1+dep+.03),1.2)
    def chimney(s,x,z,y0,y1,w=.65,m='HX_BRICK'): s.box(m,(x-w/2,y0,z-w/2),(x+w/2,y1,z+w/2),2.,name='HX_ROOF',lod=LOD); s.box('HX_CONC',(x-w/2-.08,y1,z-w/2-.08),(x+w/2+.08,y1+.1,z+w/2+.08),2.,name='HX_ROOF',lod=LOD)
    def hedge(s,a,b,h,wd,G):     # clipped hedge on the ground, a,b local x,z
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=max(2,int(L/.55)); d=(b-a)/L; nrm=np.array([-d[1],d[0]]); 
        for i in range(n):
            c=a+(b-a)*(i+.5)/n; w0=s.w(np.array([c[0],0,c[1]])); y=G.y(w0[0],w0[2])
            if not np.isfinite(y): continue
            yl=y-s.o[1]
            for sg in(-1,1):
                for t in(.0,.5):
                    q=c+nrm*sg*wd/2; hw=L/n*.72; hh=h*(.62); P0=np.array([q[0]-d[0]*hw,yl+h*t*.8-.05,q[1]-d[1]*hw]); P1=np.array([q[0]+d[0]*hw,yl+h*t*.8-.05,q[1]+d[1]*hw]); up=np.array([-nrm[0]*sg*.05,hh,-nrm[1]*sg*.05]); Q=s.w(np.array([P0,P1,P1+up,P0+up])); out=s.r*nrm[0]*sg+s.f*nrm[1]*sg; K.add('HX_PLANTS','HX_GREEN',v11(Q,np.array([out*.7+UP*.25]*2+[out*.5+UP*.8]*2),np.array([(.01,.99),(.49,.99),(.49,.01),(.01,.01)])),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(0,260),(1,1,0))
            hw=L/n*.72; tp=s.w(np.array([[c[0]-d[0]*hw-nrm[0]*wd*.6,yl+h,c[1]-d[1]*hw-nrm[1]*wd*.6],[c[0]+d[0]*hw-nrm[0]*wd*.6,yl+h,c[1]+d[1]*hw-nrm[1]*wd*.6],[c[0]+d[0]*hw+nrm[0]*wd*.6,yl+h,c[1]+d[1]*hw+nrm[1]*wd*.6],[c[0]-d[0]*hw+nrm[0]*wd*.6,yl+h,c[1]-d[1]*hw+nrm[1]*wd*.6]])); K.add('HX_PLANTS','HX_GREEN',v11(tp,np.repeat(UP[None],4,0),np.array([(.01,.99),(.49,.99),(.49,.01),(.01,.01)])),[[0,1,2],[0,2,3],[0,2,1],[0,3,2]],(0,260),(1,1,0))
AX={}   # name: centre, axis angle, base, size
def fr(a,uv): c,s=math.cos(math.radians(a)),math.sin(math.radians(a)); return (uv[0]*c-uv[1]*s,uv[0]*s+uv[1]*c)
def yard(poly,G_c,R,y_off=.025,mat_='HX_GRAVEL'):   # gravel laid on the real ground inside a polygon (world x,z), ragged border
    g=GT[np.hypot(GT[:,:,0].mean(1)-G_c[0],GT[:,:,2].mean(1)-G_c[1])<R]; t,_=subdiv(np.concatenate([g,np.zeros((len(g),3,5))],2),.6); c=t[:,:,[0,2]].mean(1); poly=np.array(poly,float); inside=np.zeros(len(c),bool); dm=np.full(len(c),1e9)
    for i in range(len(poly)):
        a,b=poly[i],poly[(i+1)%len(poly)]; k=(a[1]>c[:,1])!=(b[1]>c[:,1]); x=(b[0]-a[0])*(c[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0]; inside^=k&(c[:,0]<x); q=np.clip(((c-a)@(b-a))/((b-a)@(b-a)),0,1); dm=np.minimum(dm,np.linalg.norm(c-a-q[:,None]*(b-a),axis=1))
    d,s=tr.query(c); l=np.einsum('ab,ab->a',c-P[s][:,[0,2]],rt[s]); onroad=(l>lo[s]-.05)&(l<hi[s]+.05); k=inside&~onroad&(dm>.5*(1+noise3(np.c_[c[:,0],c[:,0]*0,c[:,1]],1.1,3))); t=t[k]; fn=np.cross(t[:,1,:3]-t[:,0,:3],t[:,2,:3]-t[:,0,:3]); fl_=fn[:,1]<0; t[fl_]=t[fl_][:,::-1]; X=t.reshape(-1,8); _,u,inv=np.unique(np.round(X[:,:3],3),axis=0,return_index=True,return_inverse=True); X=X[u]; K.add('HX_YARD',mat_,v11(X[:,:3]+[0,y_off,0],np.repeat(UP[None],len(X),0),X[:,[0,2]]/2.6),inv.reshape(-1,3),(0,0),(0,1,0)); print('yard triangles',len(t),'area %.0f'%(np.linalg.norm(fn,axis=1).sum()/2))
BOX=[]    # footprints (trees and bushes must stay out)
def foot(h,x0,x1,z0,z1,m=1.2): BOX.append((h.w(np.array([[x0-m,0,z0-m],[x1+m,0,z0-m],[x1+m,0,z1+m],[x0-m,0,z1+m]]))[:,[0,2]].tolist()))
# 7.48 km: old farmhouse, bare plaster, brick wing on the left
h=House('H04',1776.40,341.97,137.19,fr(3.5,(0,1))); G=Ground((1776,342),45)
h.body('HX_BRICK',-12.2,-5.6,-4.4,3.9,5.3,8.2,'HX_ROOFBR',y0=-1.5); h.op(8,-10.6,.15,1.15,2.1,sill=False,frame=None); h.op(8,-7.6,.1,2.5,2.4,sill=False,frame='HX_CONC'); h.op(11,-7.2,3.5,1.3,1.1,frame=None,sill=False)
h.body('HX_OLD',7.6,12.2,-4.2,3.6,4.3,6.9,'HX_ROOFBR'); h.op(9,10.2,1.1,1.0,1.1)
h.body('HX_OLD',-5.6,7.6,-4.7,4.7,6.3,9.6,'HX_ROOFBR',over=1.1,plinth=('HX_GREY',.45)); h.box('HX_CONC',(-5.7,2.95,4.7),(7.7,3.12,5.6),2.)
for x in(-3.4,4.7): h.op(9,x,.95,1.25,1.25); h.op(9,x,3.75,1.25,1.35)
h.op(4,.9,.2,1.05,2.15,sill=False); h.op(3,.9,3.35,.9,1.95,frame='HX_RAIL'); h.op(9,-1.5,1.2,1.0,1.2,'l'); h.chimney(1.5,-.5,8.4,10.6); [h.box('HX_RAIL',(5.9,.1+q*.16,4.75),(7.4,.22+q*.16,5.3),1.) for q in range(5)]; h.cards((6.4,-.1,5.6),(9.6,-.1,4.6),1.9,0,7); foot(h,-12.2,12.2,-4.7,4.7)
# 7.56 km: white house with dark timber gable and balconies ; yellow house beside it
c=fr(86,(-6.2,0)); a_=fr(86,(0,1)); h=House('H10W',1854.76+c[0],397.31+c[1],141.4,a_); h.body('HX_WHITE',-5.3,5.3,-4.8,4.2,3.6,8.8,'HX_ROOFBR',axis='z',over=1.5,gable='HX_WOOD'); h.balcony(-4.9,4.9,2.95); h.balcony(-3.6,3.6,5.55,1.1)
for x in(-3.4,0,3.4): h.op(1,x,3.15,1.3,1.9 if x==0 else 1.25,lit=x==3.4,sill=False,frame=None) if x==0 else h.op(14 if x>0 else 1,x,3.75 if x else 3.15,1.3,.0+1.2,lit=x>0,frame='HX_RAIL')
for x in(-1.6,1.6): h.op(1,x,5.65,1.2,1.9,frame='HX_RAIL',sill=False)
for x in(-3.2,.2,3.3): h.op(1 if x>1 else 0,x,.8,1.3,1.25)
for x in(-3.6,-1.2,1.2,3.6): h.cards((x-.9,3.6,5.5),(x+.9,3.6,5.5),.5,1)
h.chimney(1.9,-1,6.8,9.6); foot(h,-5.3,5.3,-4.8,4.2,1.8)
c=fr(86,(6.6,0)); h=House('H10Y',1854.76+c[0],397.31+c[1],141.4,a_); h.body('HX_YELLOW',-5.0,5.0,-4.8,4.4,7.0,10.2,'HX_ROOFBR',axis='z',over=1.0,plinth=('HX_GREY',.8))
for y in(1.2,4.1): 
    for x in(-3.0,0.2,3.1): h.op(1,x,y,1.25,1.35,lit=(x<0 and y>2))
h.op(3,0,7.5,.9,1.1); h.balcony(1.3,4.8,4.0,1.2); [h.op(1,z_,y,1.1,1.3,sd) for sd in'lr' for z_ in(-2.4,1.6) for y in(1.2,4.1)]; h.chimney(-1.7,-1.5,8.4,11); foot(h,-5,5,-4.8,4.4)
# 7.62 km: white house, brown roof, balcony, hedge
h=House('H11',1891.90,408.94,146.50,fr(3,(0,1))); G=Ground((1892,409),45); h.body('HX_WHITE',-10.2,-6.6,-4.2,3.4,2.9,4.0,'HX_ROOFBR',plinth=('HX_GREY',.4)); h.op(1,-8.3,1.0,1.4,1.3,frame=None)
h.body('HX_WHITE',-6.6,8.0,-4.9,4.9,5.5,9.0,'HX_ROOFBR',over=1.3,gable='HX_WOOD',plinth=('HX_GREY',.35)); h.balcony(.2,5.2,2.75,1.3)
for x,l_ in((-4.6,0),(-1.6,0),(6.7,1)): h.op(14 if l_ else 1,x,3.5,1.3,1.25,frame=None,lit=l_)
h.op(1,1.5,2.95,1.3,2.0,frame=None,sill=False); h.op(1,4.0,3.5,1.4,1.25,frame=None); h.op(1,-3.4,.9,1.3,1.2,frame=None); h.op(3,1.5,.1,1.0,2.05,frame=None,sill=False); h.op(1,4.1,.9,1.5,1.2,frame=None); [h.op(1,z_,y,1.2,1.25,sd,frame=None) for sd in'lr' for z_ in(-2.3,1.9) for y in(.9 if sd=='r' else 3.5,3.6)]
h.chimney(3.4,-.9,7.8,10.3); h.chimney(-2.8,.7,8.0,10.1); h.hedge((-12,13.2),(16,13.6),.8,.7,G); foot(h,-10.2,8,-4.9,4.9)
# 7.78 km left: long old farmhouse with flower boxes
h=House('H12',2054.07,417.27,149.85,fr(44,(0,1))); G=Ground((2050,420),45); h.body('HX_CREAM',-15.2,6.2,-4.9,4.6,5.7,9.7,'HX_TILEOLD',over=1.0,plinth=('HX_GREY',.35)); h.op(10,.9,.15,1.9,2.4,sill=False); h.box('HX_CONC',(-.4,2.65,4.6),(2.2,2.78,6.0),2.)
for x,fw_ in((-13.6,0),(-10.9,0),(-7.9,0),(-4.9,0),(-1.2,0),(.9,1),(3.3,1),(5.1,1)): h.op(13 if fw_ and x>3 else 0 if fw_ else 2,x,3.7,1.0 if fw_ else .75,1.25 if fw_ else 1.0,flowers=bool(fw_),lit=bool(fw_ and x>3))
for x in(-12.6,-9.2): h.op(8,x,.35,1.6,1.7,sill=False,frame='HX_CONC')
for x in(-5.6,3.7,5.2): h.op(0,x,.95,.95,1.2)
[h.op(0,z_,y,1.0,1.2,'r') for z_ in(-2.6,1.4) for y in(.95,3.8)]; h.cards((-2.6,-.1,5.2),(-.8,-.1,5.0),2.8,0,5); h.cards((2.6,-.1,5.0),(3.2,-.1,5.0),1.4,0,3); h.chimney(2.5,.6,8.6,10.8); foot(h,-15.2,6.2,-4.9,4.6)
hx=h; yard([hx.w(np.array([x,0,z_]))[[0,2]] for x,z_ in((-3.5,4.7),(5.5,4.7),(7.5,15.5),(-6,15.5))],(2054,428),26)
# 7.77 km right: long white house with garage
h=House('H14',2022.35,440.76,148.47,fr(56.5,(0,-1))); G=Ground((2022,440),45); h.body('HX_WHITE',-11.9,11.9,-4.85,4.85,7.4,11.0,'HX_TILE',over=1.1,plinth=('HX_GREY',2.95)); h.box('HX_TRIMW',(-11.95,5.05,4.8),(11.95,5.17,4.88),2.)
for x in(-10.6,-8.6,-6.3,-4.2): h.op(1,x,5.6,1.25,1.2,lit=False)
h.op(14,-4.3,3.0,1.2,1.25,lit=True); h.op(1,-6.2,3.0,1.25,1.25); h.op(6,1.6,2.05,2.9,2.45,sill=False,frame='HX_BRICK',fw=.16); h.op(11,.3,5.3,1.4,1.75,frame='HX_RAIL',sill=False); h.op(15,8.2,2.45,2.9,1.9); h.op(1,6.4,5.7,1.35,1.3); h.op(1,10.6,5.7,1.35,1.3)
h.box('HX_WHITE',(-12.3,1.5,4.85),(-8.3,4.6,6.5),3.,name='HX_BODY',lod=LOD); h.box('HX_ROOFBR',(-12.6,4.6,4.85),(-8.0,4.78,6.9),3.,name='HX_ROOF',lod=LOD); h.op(4,-9.4,2.05,1.7,2.15,z=6.5,sill=False,frame=None); h.op(12,-11.4,2.8,.9,1.2,z=6.5); [h.op(1,z_,y,1.2,1.25,'l') for z_ in(-2.6,1.4) for y in(3.0,5.6)]; [h.op(1,z_,y,1.2,1.25,'r') for z_ in(-2.6,1.8) for y in(3.6,5.7)]; h.op(3,-.4,8.4,.8,1.0,'r'); h.chimney(-6.5,-1,9.6,12.1); foot(h,-12.3,11.9,-4.85,6.5)
yard([h.w(np.array([x,0,z_]))[[0,2]] for x,z_ in((-13,6.4),(-13,16),(14,16),(12.5,4.9),(-8,4.9))],(2016,448),26)
# 7.83 km right: white two-storey house, brown base
h=House('H15',2073.54,480.49,149.83,fr(37.5,(0,-1))); G=Ground((2073,480),45); h.body('HX_WHITE',-6.6,6.6,-5.3,5.3,7.2,9.3,'HX_ROOFGR',over=1.4,plinth=('HX_PLINTH',2.75))
for y in(3.35,5.55):
    for x,w_ in((-4.2,1.25),(-1.75,.7),(0,.7),(2.4,1.25)): h.op((14 if (x==2.4 and y<5) else 1) if w_>1 else 3,x,y,w_,1.3,frame=None,lit=(x==2.4 and y<5))
for x in(-4.2,-1.2): h.op(12,x,1.95,1.3,.55,frame=None)
[h.op(1,z_,y,1.25,1.3,sd,frame=None) for sd in'lr' for z_ in(-2.4,2.0) for y in(3.35,5.55)]; h.chimney(-1.9,.8,8.4,10.8,.45,'HX_METAL'); h.hedge((-19,3.5),(-7.6,8.5),1.5,1.1,G); foot(h,-8.3,8.3,-5.3,5.3)
# 4.44 km right: white house under a steep brown metal roof
h=House('H51',345.26,-187.65,9.8,fr(75.5,(-1,0))); h.body('HX_WHITE',-6.7,6.7,-5.8,5.8,8.6,13.3,'HX_CORR',over=.75,gable='HX_WOOD',plinth=('HX_CONC',5.9)); h.op(5,.1,6.0,1.25,2.05,sill=False,frame=None)
for x,l_ in((-4.4,0),(2.8,1),(5.0,0)): h.op(14 if l_ else 3,x,6.75,.85,1.1,frame=None,lit=l_)
h.box('HX_RAIL',(3.0,6.35,5.95),(5.6,6.45,6.35),1.); [h.box('HX_RAIL',(x,5.85,6.0),(x+.1,6.35,6.3),1.) for x in(3.2,5.3)]
[h.op(3,z_,y,.85,1.1,sd,frame=None) for sd in'lr' for z_ in(-3.2,0,3.2) for y in(3.6,6.7)]; [h.op(3,0,9.6,.9,1.0,sd,frame='HX_RAIL') for sd in'lr']; h.chimney(-2.6,-.8,11.9,14.1); foot(h,-6.7,6.7,-5.8,5.8)
# 4.54 km left: dark timber barn, roof reaching low on the left
h=House('H52',437.43,-237.78,11.40,fr(27,(0,1))); h.body('HX_GREY',-7.5,7.5,-6.1,6.1,5.3,11.0,'HX_TILE',axis='z',eaveR=8.1,ridgex=2.4,over=.7,gable='HX_WOOD')
q_=.05; h.poly('HX_WOOD',[(-7.5,5.3,6.1+q_),(-7.5,4.6,6.1+q_),(2.0,4.6,6.1+q_),(2.0,8.0,6.1+q_),(-3.2,8.0,6.1+q_)],out=(0,0,1),name='HX_BODY'); h.box('HX_WOOD',(-1.9,5.5,6.15),(2.2,8.05,6.25),3.); h.box('HX_RAIL',(-2.0,8.05,6.12),(6.8,8.2,6.32),1.2); h.op(9,6.0,6.15,.95,.95); h.op(11,2.9,9.1,.8,.75,frame='HX_RAIL',sill=False); h.op(8,1.8,5.55,2.5,2.35,'r',sill=False,frame='HX_CONC'); h.op(8,-2.6,5.55,1.4,2.2,'r',sill=False,frame='HX_CONC'); foot(h,-7.5,7.5,-6.1,6.1)
# 0.25 km left: cream office building with portico and garages
h=House('H2',-1738.63,-2036.17,-98.85,fr(88,(0,1))); h.body('HX_PALE',-8.85,8.85,-7.6,5.6,6.9,9.4,'HX_ROOFBR',over=.7,plinth=('HX_GREY',.55))
for x in(-7.0,-4.9,3.0,5.0,7.2): h.op(9 if 0 else 1,x,4.35,1.15,1.35,frame='HX_TRIMW'); h.op(14 if x==3 else 1,x,1.25,1.15,1.35,lit=x==3)
h.box('HX_PALE',(-3.4,3.3,5.6),(1.4,3.6,8.0),3.,name='HX_BODY',lod=LOD); h.box('HX_ROOFBR',(-3.6,6.75,5.6),(1.6,6.95,8.3),3.,name='HX_ROOF',lod=LOD); [h.box('HX_PALE',(x-.2,-.8,7.5),(x+.2,6.8,7.9),3.,name='HX_BODY',lod=LOD) for x in(-3.1,-1.0,1.1)]; h.box('HX_RAIL',(-3.3,3.7,7.85),(1.3,4.6,7.92),1.2); h.op(10,-1.0,.25,2.2,2.6,sill=False); h.op(1,-1.0,3.65,1.5,2.2,sill=False); foot(h,-8.85,8.85,-7.6,8.3)
h=House('H2G',-1737.25,-2018.41,-98.85,fr(88,(0,1)));  h.o=h.o+h.f*0; h.body('HX_PALE',-8.9,8.9,-6.7,6.7,4.6,6.0,'HX_TILE',over=.5,plinth=('HX_GREY',.35)); [h.op(7,x,.2,3.7,3.6,sill=False,frame='HX_CONC') for x in(-6.4,-1.9,2.6)]; h.op(1,6.7,1.2,1.4,1.4); foot(h,-8.9,8.9,-6.7,6.7)
# 7.59 km left: tall mossy concrete retaining wall
W_=[]; G=Ground((P[7590][0],P[7590][2]),60)
for s_ in range(7574,7607,3):
    l=lo[s_]-1.25; b=P[s_]+np.array([rt[s_][0],0,rt[s_][1]])*l; t=min(1,(s_-7574)/6+.45,(7604-s_)/5+.35); W_.append((b,P[s_][1]-.6,P[s_][1]+2.3*t))
sdv=-rt[7590]; 
for i in range(len(W_)-1):
    (a,y0,y1),(b,z0,z1)=W_[i],W_[i+1]; L0=i*3.; back=np.array([-rt[7574+3*i][0],0,-rt[7574+3*i][1]])*.42; f_=[np.array([a[0],y0,a[2]]),np.array([b[0],z0,b[2]]),np.array([b[0],z1,b[2]]),np.array([a[0],y1,a[2]])]; n_=np.array([rt[7574+3*i][0],0,rt[7574+3*i][1]]); uv=[(L0/4,1),(L0/4+.75,1),(L0/4+.75,1-(z1-z0)/3),(L0/4,1-(y1-y0)/3)]
    for q,nn,uu in((f_,n_,uv),([f_[3],f_[2],f_[2]+back,f_[3]+back],UP,[(0,0),(1,0),(1,.12),(0,.12)]),([f_[1]+back,f_[0]+back,f_[3]+back,f_[2]+back],-n_,uv)):
        q=np.array(q); g=np.cross(q[1]-q[0],q[2]-q[0]); I=[[0,1,2],[0,2,3]] if g@nn>0 else [[0,2,1],[0,3,2]]; K.add('1WALL_HX_RETAIN','HX_CONC',v11(q,np.repeat(nn[None],4,0),np.array(uu,float)),I,(0,0),(1,1,0))
json.dump(BOX,open('scratchpad/houseboxes.json','w'))
if __name__=='__main__':
    TEX={k.lower()+'.dds':dds(HT.img(f()),'DXT1') for k,f in HT.TEXS.items()}; op=HT.openings(); op.save('scratchpad/open.png'); TEX['hx_open.dds']=dds(op,'DXT1'); TEX['hx_green.dds']=dds(HT.greens(),'DXT5',1); flat=lambda c:dds(Image.new('RGB',(16,16),c),'DXT1'); TEX['hx_metal.dds']=flat((96,92,88)); TEX['hx_trimw.dds']=flat((206,203,194))
    MT=[(k,'ksPerPixel',0,.16,.22,.02 if 'ROOF' in k or 'TILE' in k or 'CORR' in k else 0,8,k.lower()+'.dds') for k in HT.TEXS]+[('HX_OPEN','ksPerPixel',0,.16,.22,.12,40,'hx_open.dds'),('HX_LIT','ksPerPixel',0,.12,.16,.05,30,'hx_open.dds'),('HX_GREEN','ksTree',0,.33,.12,0,10,'hx_green.dds'),('HX_METAL','ksPerPixel',0,.16,.22,.08,20,'hx_metal.dds'),('HX_TRIMW','ksPerPixel',0,.16,.22,.02,10,'hx_trimw.dds')]
    K.write('out/idrija_houses.kn5','idrija_houses',TEX,MT)
    # old versions of these houses: walls stay only as invisible collision, everything else goes
    raw=bytearray(open('out/k_main.kn5','rb').read()); O=[o for o,_,_ in walk(km.root) if o.type==2]; pos=raw.find(O[0].v.tobytes()[:400]); b0=O[0].v.__array_interface__['data'][0]-pos; nh=nk=0
    for o in O:
        if not re.match(r'(1WALL_)?(AUTO_(04|10|11|12|14|15)|D5_HOUSE[12]|D2_HOUSE|D2_GARAGE)_',o.name): continue
        at=o.v.__array_interface__['data'][0]-b0+o.v.nbytes+4
        if o.name.startswith('1WALL_'): e=at+o.i.nbytes+4+4+8+16; assert raw[e]==1; raw[e]=0; nh+=1
        else: assert raw[at:at+6]==o.i.tobytes()[:6]; raw[at:at+o.i.nbytes]=bytes(o.i.nbytes); nk+=1
    open('out/l_main.kn5','wb').write(raw); k2=read('out/l_main.kn5'); print('old walls made invisible',nh,'old parts removed',nk,'check',sum(o.type==2 and o.rend==0 for o,_,_ in walk(k2.root)))

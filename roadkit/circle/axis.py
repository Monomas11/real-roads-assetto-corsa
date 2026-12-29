# axis.py : final axis every 1 m in map coordinates: widths, height profile, crossfall, bridges -> data/axis.npz ; side roads -> data/side.pkl
import sys,json,pickle; sys.path.insert(0,'circle'); sys.path.insert(0,'scripts'); from line import *; from heights import dips; from tm3794 import tm; from scipy.spatial import cKDTree
z=np.load('data/line.npz'); Q=z['Q']; f0=lambda a:np.interp(u,s0,a)
s0=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; u=np.arange(0,s0[-1],1.); E=np.c_[f0(Q[:,0]),f0(Q[:,1])]; n=len(E)
_o=json.load(open('data/osm.json')); RI=[]      # roundabouts: centre and radius; the axis stays on the ring
for o in _o:
    if o.get('tags',{}).get('junction')=='roundabout': g=np.array([(p['lat'],p['lon']) for p in o['geometry']]); RI.append(np.c_[tm(g[:,0],g[:,1])])
_c=[]
for g in RI:
    A_=np.c_[2*g,np.ones(len(g))]; v=np.linalg.lstsq(A_,(g*g).sum(1),rcond=None)[0]; r_=float(np.sqrt(v[2]+v[0]**2+v[1]**2))
    if r_<40 and not any(np.hypot(v[0]-a,v[1]-b)<6 for a,b,_ in _c): _c.append((float(v[0]),float(v[1]),r_))
RING=np.array(_c).reshape(-1,3); RING=RING[[bool(np.hypot(*(E-r_[:2]).T).min()<r_[2]+2) for r_ in RING]] if len(RING) else RING      # only on this road
for x,y,r_ in RING:
    v=E-[x,y]; d_=np.hypot(*v.T); m_=d_<r_
    if m_.any(): print('roundabout at km %.2f radius %.1f, axis was %.1f m inside'%(np.where(m_)[0].mean()/1000,r_,(r_-d_).max())); t_=v/np.maximum(d_,.1)[:,None]*np.maximum(r_-d_,0)[:,None]; E=E+t_; i_=np.where(m_)[0]; a_,b_=max(0,i_[0]-30),i_[-1]+31; E[a_:b_]=smooth(E[max(0,a_-70):b_+70],2.)[a_-max(0,a_-70):][:b_-a_]
s_=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]; E=np.c_[np.interp(np.linspace(0,s_[-1],n),s_,E[:,0]),np.interp(np.linspace(0,s_[-1],n),s_,E[:,1])]
rE=right(E,2.5); X=d2w(E); rt=d2w(E+rE)-X; rt/=np.linalg.norm(rt,axis=1)[:,None]
# widths: photo edge lines where they are clearly seen, otherwise carried over from the neighbourhood
_e=np.load('data/edges.npz')
def width(w,t,e):      # e: asphalt edge from colour and heights, measured .8 m wider than the painted line on average
    w,t,e=f0(w),np.clip((f0(t)-.03)/.05,0,1),np.clip(mf(f0(e),41)-.8,2.1,4.4); tt=uf(t,61); k=np.clip((tt-.15)/.3,0,1); w=w*k+e*(1-k); t=np.maximum(t,.6*(1-k)); c=np.where(t>.3,w,np.nan); out=np.empty(n)
    for a in range(0,n,1000):
        i=slice(max(0,a-1000),a+2000); v=c[i]; out[a:a+1000]=np.nanmedian(v) if np.isfinite(v).sum()>60 else 2.9
    out=g1(out,300); d=np.clip(mf(w,81),out-.45,out+.6); W=np.clip(uf(t,81),0,1); return g1(out*(1-W)+d*W,8)
L,R=width(z['L'],z['tL'],_e['L']),width(z['H'],z['tH'],_e['R'])
def flatside(E,rE,sg):      # how far the level ground reaches from the road middle to one side
    l=np.arange(0,11.01,.25); Hh=g1(dem(E[:,None]+rE[:,None]*(sg*l)[None,:,None]),1.5,axis=0); sl=abs(np.gradient(Hh,.25,axis=1)); bad=sl>.45; bad[:,l<1.5]=False; return np.where(bad.any(1),l[bad.argmax(1)],11.)
_h=np.unwrap(np.arctan2(*np.gradient(E,axis=0).T)); _t=_h[np.clip(np.arange(n)+16,0,n-1)]-_h[np.clip(np.arange(n)-16,0,n-1)]; _pk=np.zeros(n); _c=abs(_t).copy(); PINS=[]      # turn within 32 m
while _c.max()>1.75: _i=int(_c.argmax()); PINS.append(_i); _c[max(0,_i-34):_i+35]=0
for _i in sorted(PINS):      # metre by metre: the lane lies in the middle of the level ground, at most 10.4 m wide
    j=np.arange(max(0,_i-30),min(n,_i+31)); og=-1 if _t[_i]>0 else 1; o_=g1(mf(np.minimum(flatside(E[j],rE[j],og),8.5),9),2.5)-.45; i_=g1(mf(np.clip(flatside(E[j],rE[j],-og),1.5,3.6),9),2.5)-.25; tot=np.clip(o_+i_,5.4,10.4); o_=np.minimum(o_,tot-i_); b_=np.exp(-(abs(j-_i)/21.)**4); sh=np.clip((o_-i_)/2,-.5,3.6)*b_
    print('hairpin km %.3f total width %.1f, middle moved %.1f'%(_i/1000,tot[abs(j-_i)<8].mean(),sh.max())); E[j]=E[j]+rE[j]*(og*sh)[:,None]; w_=np.clip(tot/2,2.7,5.2)-.35; L[j]=L[j]*(1-b_)+w_*b_; R[j]=R[j]*(1-b_)+w_*b_
E=smooth(E,1.5)
_q=np.r_[0,np.cumsum(np.hypot(*np.diff(E,axis=0).T))]; _m=int(_q[-1])+1; _g=np.linspace(0,_q[-1],_m); L,R=np.interp(_g,_q,L),np.interp(_g,_q,R); E=np.c_[np.interp(_g,_q,E[:,0]),np.interp(_g,_q,E[:,1])]; n=_m; u=np.arange(n)*1.; E=np.r_[E[:1],E[1:-1],E[-1:]]; rE=right(E,2.); X=d2w(E); rt=d2w(E+rE)-X; rt/=np.linalg.norm(rt,axis=1)[:,None]; lo,hi=-(L+.35),R+.35
# bridges: OpenStreetMap and places where the ground data drops away under the road
T=cKDTree(E); br=np.zeros(n,bool); soft=br.copy(); O=json.load(open('data/osm.json')); G_={}
for o in O:
    if o['type']=='way': g=np.array([(p['lat'],p['lon']) for p in o['geometry']]); G_[o['id']]=np.c_[tm(g[:,0],g[:,1])]
for o in O:
    t=o.get('tags',{})
    if o['type']=='way' and t.get('highway') in('primary','secondary','tertiary') and ('bridge' in t or 'tunnel' in t):
        D,i=T.query(G_[o['id']])
        if D.max()<8: br[max(0,i.min()-3):i.max()+4]=1
l=np.arange(-9,9.01,.5); H=dem(E[:,None]+rE[:,None]*l[None,:,None])-Y0; c=abs(l)<=2.5; m=H[:,c].mean(1); cf=(H[:,c]*l[c]).sum(1)/(l[c]**2).sum(); i=np.arange(n)
d=dips(np.interp(np.arange(0,n,.5),i,m))[::2][:n]; g=np.where(d)[0]
for q in np.split(g,np.where(np.diff(g)>6)[0]+1):
    if not len(q): continue
    k=min(m[max(0,q[0]-3)],m[min(n-1,q[-1]+3)])-g1(m,1.5)[q].min()
    if k>1.: br[max(0,q[0]-5):q[-1]+6]=1      # a real gap under the road
    elif k>.25: soft[max(0,q[0]-3):q[-1]+4]=1      # only a dent in the data: bridged over, no bridge built
from fixes import NO_BRIDGE,BRIDGE
for a,b in NO_BRIDGE: soft[a:b]|=br[a:b]; br[a:b]=0      # looked at: no bridge there, only a dip in the height data (culvert, gully beside the road)
for a,b in BRIDGE: br[a:b]=1      # a bridge the map does not know
odd=lambda a,sg: g1(np.r_[2*a[0]-a[60:0:-1],a,2*a[-1]-a[-2:-62:-1]],sg)[60:-60]; e=abs(m-odd(m,5))>.12; bad=br|soft|(mf(e.astype(int),5)>0); m=np.interp(i,i[~bad],m[~bad]); cf=np.interp(i,i[~bad],cf[~bad]); ry=odd(m,3.2); cf=g1(np.clip(cf,-.11,.11),5)
for x,y,r_ in RING:
    k_=(np.hypot(*(E-[x,y]).T)<r_+55); osm_=np.zeros(n,bool)
    for q in np.split(np.where(br&k_)[0],np.where(np.diff(np.where(br&k_)[0])>1)[0]+1):
        if len(q) and not any(o['type']=='way' and 'bridge' in o.get('tags',{}) and o['tags'].get('highway') in('primary','secondary','tertiary') and T.query(G_[o['id']])[0].max()<8 and np.hypot(*(G_[o['id']].mean(0)-E[int(q.mean())])) <40 for o in O): br[q[0]:q[-1]+1]=0; print('no bridge at the roundabout, km',q[0]/1000)
P=np.where(np.diff(np.r_[0,br.astype(int),0]))[0].reshape(-1,2); print('length',n,'bridges',[(round(a/1000,2),int(b-a)) for a,b in P])
h=np.unwrap(np.arctan2(*np.gradient(X,axis=0).T)); k=g1(np.gradient(h),3); print('tightest radius',(1/abs(k).max()).round(1),'at km',abs(k).argmax()/1000); gr=g1(np.gradient(ry),8); print('grade',gr.min().round(3),gr.max().round(3),'2nd diff',np.diff(ry,2).std().round(5)); w=hi-lo
for a in range(0,n,5000): print('km %d width median %.2f (%.2f-%.2f)'%(a//1000,np.median(w[a:a+5000]),*np.percentile(w[a:a+5000],[5,95])))
np.savez('data/axis.npz',P=X,rt=rt,lo=lo,hi=hi,lL=-L,lR=R,ry=ry,cf=cf,br=br,E=E,ring=np.c_[d2w(RING[:,:2]),RING[:,2]])
# side roads
WD={'primary':7.,'secondary':6.4,'tertiary':5.4,'primary_link':4.6,'secondary_link':4.6,'unclassified':4.4,'residential':4.2,'service':3.4,'living_street':4.,'track':2.6}; out=[]; TX=cKDTree(X)
for o in O:
    t=o.get('tags',{}); hw=t.get('highway')
    if o['type']!='way' or hw not in WD or 'tunnel' in t or 'bridge' in t or t.get('layer','0')!='0': continue
    p=d2w(G_[o['id']]); k=np.r_[True,np.hypot(*np.diff(p,axis=0).T)>.05]; p=p[k]
    if len(p)<2: continue
    q=resample(p,1.); 
    if len(q)<4: continue
    rb=t.get('junction')=='roundabout'; q0=q
    if not rb: w_=np.clip(np.minimum(np.arange(len(q)),np.arange(len(q))[::-1])/6,0,1)[:,None]; q=q*(1-w_)+smooth(q,2.5)*w_ if len(q)>61 else q
    D,s=TX.query(q)
    if D.min()>90 or (not rb and (D<4.5).mean()>.75): continue
    grav=t.get('surface') in('gravel','fine_gravel','unpaved','compacted','ground','dirt','grass') or hw=='track'
    out.append(dict(p=q,w=7. if rb else WD[hw],h=hw,grav=grav,id=o['id'],s=int(s[D.argmin()]),d=float(D.min()),rb=rb))
pickle.dump(out,open('data/side.pkl','wb')); print('side roads',len(out),'joining',sum(o['d']<6 for o in out),'gravel',sum(o['grav'] for o in out),'roundabout pieces',[(o['s'],len(o['p'])) for o in out if o['rb']])
# detail sections of 2 km, a short rest goes to the last one
S={}; a=0
while a<n: b=a+2000 if n-a>3000 else n; S['c%03d'%(a//1000)]=(a,b); a=b
json.dump(S,open('data/sections.json','w')); print('sections',S)

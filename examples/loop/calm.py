# calm.py : calm lines.  Runs after refine.py and seam36.py; changes data/axis.npz (may run again, the traced values stay in it as raw_*).
# The traced middle, asphalt edges and edge lines swing by 5-20 cm within a few metres, which looks like a crooked line.  Each is bent like a flexible ruler in map coordinates: swings shorter than about 40 m go, curves and hairpins stay (error under 3 cm at 20 m radius).
# lC = centre line beside the axis (new).  Edge lines go straight past mouths and bays instead of round them.  Real widenings of the asphalt stay.
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.ndimage import gaussian_filter1d as g1,median_filter as mf,maximum_filter1d as mx
def ruler(q,wave=40.,step=1.,pin=0,w=None):      # q (n,2) or (n,): smooth, swings shorter than wave metres go; pin = that many points at both ends stay
    q=np.asarray(q,float); n=len(q)
    if n<8: return q
    lam=(wave/(2*np.pi*step))**6; w=np.ones(n) if w is None else w.astype(float).copy()
    if pin: w[:pin]=w[-pin:]=1e6
    D=sp.diags([-1.,3.,-3.,1.],[0,1,2,3],shape=(n-3,n)); lu=splu((sp.diags(w)+lam*(D.T@D)).tocsc()); o=q.mean(0)
    return lu.solve((q-o)*(w[:,None] if q.ndim>1 else w))+o
def main():
    z=dict(np.load('data/axis.npz')); n=len(z['lo'])
    for k in('lo','hi','lL','lR'):
        if 'raw_'+k not in z: z['raw_'+k]=z[k].astype(float).copy()
    X,r=z['P'].astype(float),z['rt'].astype(float); i=np.arange(n); hold=np.clip(np.minimum((i-10)/40.,(n-1-46-i)/40.),0,1); hold=hold*hold*(3-2*hold)
    side=lambda l,wave,w=None:((ruler(X+r*l[:,None],wave,w=w)-X)*r).sum(1)
    lo,hi,L,R=[z['raw_'+k] for k in('lo','hi','lL','lR')]; new={}
    for k,v in(('lo',lo),('hi',hi)):
        f=side(v,26.); d=mx(abs(f-v),7); keep=np.clip((d-.22)/.25,0,1); keep=g1(keep*keep*(3-2*keep),2.); a=f*(1-keep)+g1(v,1.2)*keep; new[k]=v*(1-hold)+a*hold
    T=np.gradient(np.c_[g1(X[:,0],4.),g1(X[:,1],4.)],axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; bend=g1(abs(T[:-1,0]*T[1:,1]-T[:-1,1]*T[1:,0]),6.); bend=np.r_[bend,bend[-1]]      # 1/radius
    def calm(v):      # the stiffer ruler where it stays within 25 cm of the traced line, a softer one in corners of junctions
        a,b,c=side(v,38.),side(v,22.),side(v,10.); m=lambda f,t:g1(np.clip((mx(abs(f-v),15)-t)/.15,0,1),4.); p,q=m(a,.22),m(b,.22); return (a*(1-p)+b*p)*(1-q)+c*q
    C=calm(np.zeros(n))
    import os
    if os.path.exists('data/lay.npz'):      # km 0-36.3: the edge read from the photo swings beside the kerbs, real kerbs run straight; bays (over 0.7 m) stay
        Y=np.load('data/lay.npz'); from scipy.ndimage import binary_dilation as bd
        for k,nm,v in(('lo','L',lo),('hi','R',hi)):
            kb=np.isfinite(Y['KI'+nm]) if 'KI'+nm in Y else np.zeros(n,bool); kb[:]=False; kb[:2010]=True; kb[3480:3980]=True; kb[4650:5870]=k=='hi'; kb=bd(kb,iterations=12); f=C+ruler(v-C,90.); f2=C+ruler(v-C,260.); f=np.where((np.arange(n)>4640)&(np.arange(n)<5880),f2,f); d=mx(abs(f-v),21); q=g1(np.clip((d-.6)/.3,0,1),5.); w=g1(kb.astype(float),6.)*(1-q)*hold; new[k]=new[k]*(1-w)+f*w
    def path(f): j=np.arange(n); wv=g1(((j>4650)&(j<5870)).astype(float),12.); return f*(1-wv)+(C+ruler(np.minimum(f,new['hi']-.2)-C,500.))*wv      # one calm line beside the shared path
    for k,v,ed,g,op in(('lL',L,'lo',-1,R),('lR',R,'hi',1,L)):
        w=g*(v-C); med=mf(w,161,mode='nearest'); wo=g*(op-C); far=mx((w>med+.45).astype(int),9)>0; same=wo-mf(wo,161,mode='nearest')      # same: the other edge goes the same way, then the whole road bends and this is no bay
        e=np.flatnonzero(np.diff(np.r_[0,far.astype(int),0])).reshape(-1,2); u=w.copy()
        for a,b in e:
            if b-a<=75 and a>3 and b<n-3 and bend[a:b].mean()<1/80. and same[a:b].max()<.35*(w-med)[a:b].max(): u[a:b]=np.interp(np.arange(a,b),[a-1,b],[u[a-1],u[b]])
        f=calm(C+g*u); f=f if k!="lR" else path(f); lim=g*new[ed]-.13; f=g*np.minimum(g*f,lim); new[k]=v*(1-hold)+f*hold
    z['lC']=C*hold; z.update(new); np.savez('data/axis.npz',**z)
    rough=lambda l:abs(np.diff(X+r*l[:,None],3,axis=0)).max(1)
    for k in('lo','hi','lL','lR'): d=abs(new[k]-z['raw_'+k]); print(k,'moved: middle %.3f, 95%% %.2f, most %.2f m at km %.3f | roughness %.4f -> %.4f'%(np.median(d),np.percentile(d,95),d.max(),d.argmax()/1000,np.percentile(rough(z['raw_'+k]),99),np.percentile(rough(new[k]),99)))
    q=np.flatnonzero(np.diff(np.r_[0,(abs(z['lC'])>.15).astype(int),0])).reshape(-1,2); print('centre line moved over 15 cm at km',[(round(a/1000,2),int(b-a)) for a,b in q])
    print('centre line moved: 95%% %.2f, most %.2f m at km %.3f'%(np.percentile(abs(z['lC']),95),abs(z['lC']).max(),abs(z['lC']).argmax()/1000),'| narrowest asphalt',round(float((new['hi']-new['lo']).min()),2),'before',round(float((hi-lo).min()),2))
if __name__=='__main__': main()

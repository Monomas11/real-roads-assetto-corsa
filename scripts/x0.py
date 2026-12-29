# base of the extension: axis u (1 m steps), edges, heights, side roads, land cover, ownership
import sys,os; sys.path.insert(0,'scripts'); from ex0 import *; import pickle
_z=np.load('scratchpad/xaxis.npz'); XP=_z['P'].astype(float); rt=_z['rt']; lo,hi,lL,lR,RY,CF,DD=[_z[k] for k in('lo','hi','lL','lR','ry','cf','D')]; n=len(XP); n0=int(_z['n0']); tr=cKDTree(XP); CR=np.array([2565.5,972.5]); I_=np.arange(n)
OP=np.load('scratchpad/oldP.npy').astype(float); told=cKDTree(OP[:,[0,2]])
it=lambda a,s:np.interp(s,I_,a)
def proj(q,W=4):      # -> s, l, distance
    q=np.asarray(q,float); d,j=tr.query(q,workers=W); best=np.full(len(q),1e18); S=j.astype(float)
    for a in(j-1,j):
        a=np.clip(a,0,n-2); e=XP[a+1]-XP[a]; t=np.clip(((q-XP[a])*e).sum(1)/(e*e).sum(1),0,1); dd=((q-XP[a]-e*t[:,None])**2).sum(1); m=dd<best; best=np.where(m,dd,best); S=np.where(m,a+t,S)
    N=np.c_[it(rt[:,0],S),it(rt[:,1],S)]; c=np.c_[it(XP[:,0],S),it(XP[:,1],S)]; return S,((q-c)*N).sum(1),np.sqrt(best)
def at(s,l): s=np.asarray(s,float); return np.c_[it(XP[:,0],s)+it(rt[:,0],s)*l,it(XP[:,1],s)+it(rt[:,1],s)*l]
def lift(q): r=np.linalg.norm(q-CR,axis=1); t=np.clip((r-50)/75,0,1); y=-.155*(1-t*t*(3-2*t)); return y+_lip(q,r)
def _lip(q,r):       # last centimetres at the roundabout's asphalt joint, eased out over 25 m
    if not os.path.exists('scratchpad/xlip.npz'): return 0.
    z=np.load('scratchpad/xlip.npz'); a=np.degrees(np.arctan2(q[:,1]-CR[1],q[:,0]-CR[0]))%360; t=np.clip((r-48)/25,0,1); return np.clip(np.interp(a,z['an'],z['d']),-.09,.09)*(1-t*t*(3-2*t))
def roady(s,l,q=None):
    s=np.asarray(s,float); l=np.asarray(l,float); y=it(RY,s)+it(CF,s)*np.clip(l,-9,9)+mc(DD,[s,(np.clip(l,-9,9)+9)/.5],order=1,mode='nearest'); return y+lift(at(s,l) if q is None else q)
SR=pickle.load(open('scratchpad/xside.pkl','rb'))
for o in SR:
    if o['h']=='tertiary' and o['s']>11200: o['w']=7.
    if o['id'] in('1216930952',): o['w']=8.
def _dense(p,k=4): t=np.arange(0,len(p)-1+1e-9,1/k); i=np.arange(len(p)); return np.c_[np.interp(t,i,p[:,0]),np.interp(t,i,p[:,1])]
def _mk(g):
    P_=[];W_=[];K_=[]
    for k,o in enumerate(SR):
        if o['grav']==g: q=_dense(o['p']); P_.append(q); W_.append(np.full(len(q),o['w']/2)); K_.append(np.full(len(q),k))
    return cKDTree(np.vstack(P_)),np.concatenate(W_),np.concatenate(K_)
TA,WA,KA=_mk(False); TG,WG,KG=_mk(True)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def fmain(s,l,d): a,b=it(lo,s),it(hi,s); m=np.maximum(a-l,l-b); return np.where(d>abs(l)+.3,np.maximum(m,d-3),m)
def fields(q,W=4):    # signed distances: asphalt, gravel road; plus s,l,d
    s,l,d=proj(q,W); f=fmain(s,l,d); da,ja=TA.query(q,workers=W); dg,jg=TG.query(q,workers=W); r=np.linalg.norm(q-CR,axis=1); fa=da-WA[ja]; fg=dg-WG[jg]; A=np.where(np.abs(f)+np.abs(fa)>14,np.minimum(f,fa),smin(f,fa,7.)); G=np.where(np.abs(f)+np.abs(fg)>10,np.minimum(f,fg),smin(np.minimum(f,fa),fg,5.)); return A,np.where(G>f,G,np.minimum(G,fg)),s,l,d,f
_L=np.load('scratchpad/xland.npz') if __import__('os').path.exists('scratchpad/xland.npz') else None
def land(name,q,order=1): E=(w2d(q)-[428000,82000]); S=_L[name+'_s'] ; return mc(LAND[name],[E[:,1]/S,E[:,0]/S],order=order,mode='nearest')
LAND={k:_L[k] for k in _L.files if not k.endswith('_s')} if _L is not None else {}
def owned(q): d,_=tr.query(q,workers=4); e,_=told.query(q,workers=4); v=q-CR; r=np.linalg.norm(v,axis=1); a=np.degrees(np.arctan2(v[:,1],v[:,0]))%360; return e-d-4*np.clip((a-229)/4,0,1)*np.clip((268-a)/4,0,1)*np.clip((85-r)/15,0,1)       # >0: the extension's ground (the Idrija arm stays with the old map)

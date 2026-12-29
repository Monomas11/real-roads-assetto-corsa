# base.py : shared base of a road: map coordinates <-> D96, heights, aerial photo, strips along a line. Heights in the map = real height - y0 of road.json
import os,sys,numpy as np; sys.stdout.reconfigure(encoding="utf-8"); from PIL import Image; from scipy.ndimage import map_coordinates as mc,gaussian_filter1d as g1
import json; ROAD=json.load(open('road.json',encoding='utf-8')); Y0=float(ROAD['y0'])      # road.json: written by roadkit/new.py (y0 by demgrid.py)
_g=np.load('scratchpad/reg.npz'); _p=_g['p']; _c,_d=_p[2],_p[3]; _O=_g['O']; _M=np.array([[_d,_c],[_c,-_d]]); SCALE=float(np.hypot(_c,_d))
def w2d(q): return (np.asarray(q,float)-_p[:2])@np.linalg.inv(_M).T+_O      # map x,z -> E,N
def d2w(z): z=np.asarray(z,float)-_O; so=-z[...,1]; return np.stack([_d*z[...,0]-_c*so+_p[0],_c*z[...,0]+_d*so+_p[1]],-1)
_D=None
def dem(e,order=1):      # real height at E,N (bilinear, nan outside)
    global _D
    if _D is None: _D=(np.load('dem/G.npy',mmap_mode='r'),np.load('dem/Go.npy'))
    G,o=_D; e=np.asarray(e,float); sh=e.shape[:-1]; y=e[...,1].ravel()-o[1]; x=e[...,0].ravel()-o[0]; i=np.floor(y).astype(int); j=np.floor(x).astype(int); ok=(i>=0)&(j>=0)&(i<G.shape[0]-1)&(j<G.shape[1]-1); out=np.full(len(y),np.nan); i,j=i[ok],j[ok]; a=y[ok]-i; b=x[ok]-j; f=lambda m,k:np.asarray(G[m,k],float); out[ok]=(f(i,j)*(1-b)+f(i,j+1)*b)*(1-a)+(f(i+1,j)*(1-b)+f(i+1,j+1)*b)*a; 
    if FARDEM and not np.isfinite(out).all():      # single far tiles (ski jumps of Ziri), dem/far/E_N.npy
        for f_ in FARDEM:
            e0,n0=map(int,os.path.basename(f_)[:-4].split('_')); G2=FARDEM[f_]; k=np.where(~np.isfinite(out))[0]; out[k]=mc(G2,[e[...,1].ravel()[k]-n0,e[...,0].ravel()[k]-e0],order=1,cval=np.nan)
    return out.reshape(sh)
import glob; FARDEM={f_:np.load(f_) for f_ in glob.glob('dem/far/[0-9]*_[0-9]*.npy')}
_T={}
def _tile(e,n):
    if (e,n) not in _T:
        if len(_T)>14: _T.pop(next(iter(_T)))
        f='ortho/N_%d_%d.png'%(e,n); _T[e,n]=np.asarray(Image.open(f).convert('RGB')) if os.path.exists(f) else None
    return _T[e,n]
def photo(E):      # rgb at E,N
    s=E.shape[:-1]; E=E.reshape(-1,2); out=np.zeros((len(E),3),'f4'); t=np.floor(E/500).astype(int)*500; K=t[:,0]*1000000+t[:,1]
    for k in np.unique(K):
        m=K==k; e,n=map(int,t[m][0]); T=_tile(e,n)
        if T is None: continue
        x=(E[m,0]-e)*4-.5; y=(500-(E[m,1]-n))*4-.5
        for c in range(3): out[m,c]=mc(T[:,:,c].astype('f4'),[y,x],order=1,mode='nearest')
    return out.reshape(s+(3,))
def resample(R,ds=1.):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(R,axis=0).T))]; k=np.r_[True,np.diff(s)>1e-6]; R,s=R[k],s[k]; u=np.arange(0,s[-1],ds); return np.c_[np.interp(u,s,R[:,0]),np.interp(u,s,R[:,1])]
def smooth(Q,sg): b=np.pad(Q,((60,60),(0,0)),'reflect',reflect_type='odd'); return np.c_[g1(b[:,0],sg),g1(b[:,1],sg)][60:-60]
def right(Q,sg=0): d=np.gradient(Q,axis=0); d=np.c_[g1(d[:,0],sg),g1(d[:,1],sg)] if sg else d; d/=np.linalg.norm(d,axis=1)[:,None]; return np.c_[d[:,1],-d[:,0]]      # unit vector to the right, in E,N

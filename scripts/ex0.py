# shared base for the extension: coordinates, heights, axis
import sys; sys.path.insert(0,'scripts'); import numpy as np; from scipy.spatial import cKDTree; from scipy.ndimage import map_coordinates as mc,gaussian_filter1d as g1
_g=np.load('scratchpad/reg.npz'); _p=_g['p']; _c,_d=_p[2],_p[3]; _O=_g['O']
def w2d(q): q=np.asarray(q,float)-_p[:2]; m=np.array([[_d,_c],[_c,-_d]]); return q@np.linalg.inv(m).T+_O      # world xz -> D96 E,N
def d2w(z): z=np.asarray(z,float)-_O; so=-z[...,1]; return np.stack([_d*z[...,0]-_c*so+_p[0],_c*z[...,0]+_d*so+_p[1]],-1)
_D=None
def dem(q,order=1):    # raw D96 height at world xz
    global _D
    if _D is None: _D=(np.load('dem/G.npy',mmap_mode='r'),np.load('dem/Go.npy'))
    e=w2d(q); return _smp(_D[0],e[...,1]-_D[1][1],e[...,0]-_D[1][0])
def _smp(G,y,x):     # bilinear on the memory-mapped grid, nan outside
    sh=y.shape; y=y.ravel(); x=x.ravel(); i=np.floor(y).astype(int); j=np.floor(x).astype(int); ok=(i>=0)&(j>=0)&(i<G.shape[0]-1)&(j<G.shape[1]-1); out=np.full(len(y),np.nan); i,j=i[ok],j[ok]; a=y[ok]-i; b=x[ok]-j; f=lambda m,k:np.asarray(G[m,k],float); out[ok]=(f(i,j)*(1-b)+f(i,j+1)*b)*(1-a)+(f(i+1,j)*(1-b)+f(i+1,j+1)*b)*a; return out.reshape(sh)

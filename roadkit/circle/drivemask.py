# drivemask.py : map of the drivable ground beside the lane (side roads, bus bays, forecourts) of a section, half metre cells, with its height.  hit(q) -> is it drivable, height
from sec import np,at,fields,gnd,S0,S1,XP
_s,_l=np.meshgrid(np.arange(S0-6,S1+6,.5),np.arange(-48,48.1,.5),indexing='ij'); _s=np.clip(_s,0,len(XP)-1.01); _q=at(_s.ravel(),_l.ravel()); _o=_q.min(0)-2; _c=((_q-_o)*2).astype(int); _W=_c.max(0)+4; _k=np.unique(_c[:,0]*_W[1]+_c[:,1])
_e=np.concatenate([_k+a*_W[1]+b for a in(-1,0,1) for b in(-1,0,1)]); _k=np.unique(_e[(_e>=0)&(_e<_W[0]*_W[1])]); _p=np.c_[_k//_W[1],_k%_W[1]]/2.+_o+.25; F=fields(_p,8); _g=(F[0]<-.2)&(F[5]>.25)&(abs(F[3])<48); _k,_p,_f=_k[_g],_p[_g],[x[_g] for x in F[:6]]; _y=gnd(_p); D=np.zeros(_W[0]*_W[1],bool); H=np.zeros(_W[0]*_W[1],'f4'); D[_k]=np.isfinite(_y); H[_k]=np.nan_to_num(_y)
def hit(q): c=np.floor((np.asarray(q,float)-_o)*2).astype(int); ok=(c>=0).all(1)&(c<_W).all(1); i=np.where(ok,c[:,0]*_W[1]+c[:,1],0); return D[i]&ok,H[i]

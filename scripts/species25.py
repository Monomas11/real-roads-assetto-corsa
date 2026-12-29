# species of every tree from the forest service's stand map (volume shares per stand); kinds 0 beech 1 maple 2 ash 3 hornbeam 4 oak 5 spruce 6 fir 7 pine
import numpy as np; from ex0 import w2d; from kw import noise3; from scipy.stats import norm,rankdata; from scipy.ndimage import distance_transform_edt as edt
_z=np.load('out/sec/%s/zgs.npz'%__import__('os').environ['SEC']); ID=_z['id'].astype(int); R=_z['R']; e0,n0,c=_z['org']; _ok=(ID>0)&(R[ID][...,-1]>0) if ID.size<2e7 else None; _d,_j=edt(~_ok,return_indices=True); IDN=np.where(_d*c<150,ID[_j[0],_j[1]],0)
def stand(q): e=w2d(q); i=np.clip(((e[:,1]-n0)/c).astype(int),0,ID.shape[0]-1); j=np.clip(((e[:,0]-e0)/c).astype(int),0,ID.shape[1]-1); return IDN[i,j]
def assign(q,H,isc,seed=5,add=True):      # q x,z ; H height ; isc = already a conifer.  returns kind
    r=np.random.default_rng(seed); q=np.asarray(q,float); n=len(q); st=stand(q); vol=H**2.6; isc=isc.astype(bool).copy(); p3=np.c_[q[:,0],0*q[:,0],q[:,1]]; wave=lambda s,k:(lambda a:(a-a.mean())/a.std())(noise3(p3,s,k)); U=norm.cdf((.75*wave(22.,31)+.66*r.normal(size=n))); U2=norm.cdf(.6*wave(35.,32)+.8*r.normal(size=n)); K=np.zeros(n,int); ch=[0,0]
    for s in np.unique(st):
        j=np.where(st==s)[0]; w=R[s][:10].copy()
        if s==0 or w.sum()<1: w=np.array([22,0,3,0,0,18,8,34,10,5.])      # gardens and valley floor: mixed broadleaves
        w/=w.sum(); con=w[0]+w[1]+w[2]+w[3]+w[4]; tot=vol[j].sum()
        if s and add:
            o=j[np.argsort(-(np.log(H[j])+.35*r.normal(size=len(j))-9*isc[j]*-1))]; have=vol[j][isc[j]].sum()
            if have<con*tot:
                for i in o:
                    if isc[i]: continue
                    if have>=con*tot: break
                    if H[i]<5.5: continue
                    isc[i]=True; have+=vol[i]; ch[0]+=1
            elif con<.30:
                for i in j[isc[j]][np.argsort(H[j[isc[j]]])]:
                    if have<=con*1.35*tot: break
                    isc[i]=False; have-=vol[i]; ch[1]+=1
        a=j[isc[j]]; b=j[~isc[j]]
        if len(a): pc=np.array([w[0]+w[3]+w[4]+1e-6,w[1],w[2]]); K[a]=5+np.searchsorted(np.cumsum(pc/pc.sum())[:2],U[a])
        if len(b): pb=np.array([w[5]+1e-6,w[7]*.62,w[7]*.38,w[8]+w[9]*.6,w[6]+w[9]*.4]); K[b]=np.searchsorted(np.cumsum(pb/pb.sum())[:4],U2[b])
    print('species: turned into conifers',ch[0],'into broadleaves',ch[1],'share by volume',dict(zip('beech maple ash hornbeam oak spruce fir pine'.split(),(100*np.bincount(K,vol,8)/vol.sum()).round(1).tolist()))); return K
CELLB={0:(0,1),1:(2,),2:(3,),3:(4,),4:(2,4),5:(5,),6:(6,),7:(7,)}
def cellb(K,r): return np.array([r.choice(CELLB[int(k)]) for k in K],int)
def cells(K,r): return np.where(K==6,2,np.where(K==7,3,r.integers(0,2,len(K))))

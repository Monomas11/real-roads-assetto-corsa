import sys,io,contextlib,re; sys.path.insert(0,'scripts')
with contextlib.redirect_stdout(io.StringIO()): from warp import *
from collections import Counter
e_=np.load('scratchpad/edge2.npz'); lo,hi=e_['lo'],e_['hi']
def tri(k,rx): return np.vstack([o.v[o.i][:,:,:3] for o,_,_ in walk(k.root) if o.type==2 and re.match(rx,o.name) and len(o.i)]).astype(float)
def surf(R,q,y0=None):
    kt=cKDTree(R[:,:,[0,2]].mean(1)); K_=min(12,len(R)); j=kt.query(q,k=K_)[1]; y=np.full(len(q),np.nan)
    for z in range(K_):
        a,b,c=R[j[:,z]].transpose(1,0,2); e=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2]); e=np.where(abs(e)<1e-12,1e-12,e); u=((b[:,2]-c[:,2])*(q[:,0]-c[:,0])+(c[:,0]-b[:,0])*(q[:,1]-c[:,2]))/e; v=((c[:,2]-a[:,2])*(q[:,0]-c[:,0])+(a[:,0]-c[:,0])*(q[:,1]-c[:,2]))/e; m=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); y=np.where(m&np.isnan(y),u*a[:,1]+v*b[:,1]+(1-u-v)*c[:,1],y)
    return y
if __name__=='__main__':
    M0=read('out/n_main.kn5'); R=tri(M0,r'1ROAD_\d'); from scipy.ndimage import gaussian_filter1d as g1
    Y={}
    for off in(-2.2,-.8,.8,2.2):
        s=np.arange(5,n-5,.5); i=s.astype(int); f=(s-i)[:,None]; q=(P[i]*(1-f)+P[i+1]*f)[:,[0,2]]+rt[i]*off; y=surf(R,q); bad=np.isnan(y); y=np.interp(s,s[~bad],y[~bad]); Y[off]=y
    s=np.arange(5,n-5,.5); D={o:(Y[o]-g1(Y[o],16))*1e3 for o in Y}   # deviation from an 8 m smooth line, mm
    rms=np.sqrt(np.mean([g1(D[o]**2,20) for o in D],0)); print('roughness mm by 100 m:',[(int(a),round(float(np.sqrt(np.mean([(D[o][(s>=a)&(s<a+100)]**2).mean() for o in D]))),1)) for a in range(0,n-100,100)])
    pk=[]; r2=rms.copy()
    for _ in range(25): j=r2.argmax(); pk.append((int(s[j]),round(float(rms[j]),1))); r2[abs(s-s[j])<30]=0
    print('worst spots',pk)
    for a,b in((3945,4010),(8480,n-12)): 
        print('profile',a,b); 
        for x in range(a,b,3): j=int((x-5)*2); print(x,'gradient%% %.1f'%((Y[.8][j+4]-Y[.8][j-4])/4*100),[round(float(Y[o][j]-P[x][1]),3) for o in Y],end=' ; ')
        print()
    names=Counter()
    for o,_,_ in walk(M0.root):
        if o.type==2 and re.match(r'1ROAD_[A-Z]|1GRASS_GRAVEL|D\d_|DECAL|KERB|ROUND|RB|signcut',o.name):
            p=o.v[:,:3].astype(float); d,k=tr.query(p[:,[0,2]]); l=np.einsum('ab,ab->a',p[:,[0,2]]-P[k][:,[0,2]],rt[k]); print(o.name,M0.mats[o.mat].name,'tris',len(o.i),'s %d-%d l %.0f..%.0f'%(k.min(),k.max(),l.min(),l.max()))

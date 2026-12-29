# check_sec.py : checks the files of one section (SEC=name): file health, things on the lane, floating or buried ground joint, size
import sys; sys.path.insert(0,'circle'); from sections import *; from world import *; from kn5full import read,walk; import glob
from concurrent.futures import ThreadPoolExecutor as Pool
def one(f):
    k=read(f,False); bad=[]; P=[]; tri=0
    for m in k.mats:
        if m.props.get('ksSpecularEXP',1)<=0: bad.append('zero exponent '+m.name)
    for o,_,_ in walk(k.root):
        if o.type!=2: continue
        tri+=len(o.i)
        if not np.isfinite(o.v).all(): bad.append('nan '+o.name)
        if len(o.v)>65535: bad.append('too many corners '+o.name)
        if len(o.i) and o.i.max()>=len(o.v): bad.append('index '+o.name)
        if any(q in o.name for q in('DECAL','CRACK','LINES','GRASS','PATCH','GRAVEL','ZEBRA')) : continue
        t=o.v[o.i][:,:,:3].astype(float) if len(o.i) else np.zeros((0,3,3)); w=np.array([[1,0,0],[0,1,0],[0,0,1],[1/3,1/3,1/3],[.5,.5,0],[0,.5,.5],[.5,0,.5]]); p=np.einsum('kj,tjc->tkc',w,t).reshape(-1,3); near=tr.query(p[:,[0,2]],distance_upper_bound=9)[0]<9; P+= [(o.name,p[near])] if near.any() else []
    hit={}
    for nm,p in P:
        S,l,d=proj(p[:,[0,2]],8); y=roady(S,l); z=(l>it(lo,S)+.15)&(l<it(hi,S)-.15)&(p[:,1]>y+.06)&(p[:,1]<y+4.3)
        if z.any(): hit[re.sub(r'_-?\d.*$','',nm)]=(int(z.sum()),sorted(set((np.round(S[z]/10)*10/1000).tolist()))[:6])
    return os.path.basename(f),round(os.path.getsize(f)/1e6,1),tri,bad,hit
import re,os
F=sorted(glob.glob(OUT+NAME+'_*.kn5'))
for r in Pool(5).map(one,F): print(*r)

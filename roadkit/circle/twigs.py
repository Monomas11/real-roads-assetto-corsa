# twigs.py : SEC=NAME ; loose leaf tufts that hang in the air near the road (left over when clearlane.py cut a branch) are taken out of NAME_trees.kn5.  Runs after clearlane.py, may run again at any time
import sys,struct; sys.path[:0]=['circle','scripts']; from sec import *; from v33part import ser; from knlib import st; from kn5full import read as _read
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
THIN=60; R,DO=1.1,'dry' not in sys.argv; p=OUT+NAME+'_trees.kn5'; k=_read(p,True); C=[]; Y=[]; W=[]; M_=[o for o,_,_ in walk(k.root) if o.type==2 and len(o.i) and o.lod[0]<=100]
for a,o in enumerate(M_):
    t=np.asarray(o.v)[o.i][:,:,:3].astype(float); c=t.mean(1); m=np.where(trs.query(c[:,[0,2]],distance_upper_bound=30)[0]<30)[0]; C.append(c[m]); Y.append(t[m]); W.append(np.c_[np.full(len(m),a),m])
C,T_,W=np.vstack(C),np.vstack(Y),np.vstack(W)
# every triangle by its corners and middle, so that long trunks and big cards hold on to their neighbours
q=np.concatenate([T_.reshape(-1,3),C,(T_[:,0]+T_[:,1])/2,(T_[:,1]+T_[:,2])/2,(T_[:,0]+T_[:,2])/2]); own_=np.concatenate([np.repeat(np.arange(len(C)),3)]+[np.arange(len(C))]*4)
g=np.floor(q/(R/2)).astype(np.int64); g-=g.min(0); key=(g[:,0]*(g[:,1].max()+3)+g[:,1])*(g[:,2].max()+3)+g[:,2]; u,iv=np.unique(key,return_inverse=True); G=np.stack([u//((g[:,1].max()+3)*(g[:,2].max()+3)),u//(g[:,2].max()+3)%(g[:,1].max()+3),u%(g[:,2].max()+3)],1)
pr=cKDTree(G).query_pairs(1.75,output_type='ndarray'); nv=len(u); a=np.r_[pr[:,0],iv]; b=np.r_[pr[:,1],own_+nv]; n_,lab=cc(coo_matrix((np.ones(len(a),'i1'),(a,b)),shape=(nv+len(C),)*2),directed=False); lab=lab[nv:]
cnt=np.bincount(lab,minlength=n_); lowest=np.full(n_,1e9); np.minimum.at(lowest,lab,T_[:,:,1].min(1)); far=np.full(n_,1e9); mid=np.c_[[np.bincount(lab,C[:,j],minlength=n_) for j in range(3)]].T/np.maximum(cnt,1)[:,None]
cand=np.where((cnt>0)&(cnt<2500))[0]; y=gnd(mid[cand][:,[0,2]]); y=np.where(np.isfinite(y),y,roady(*proj(mid[cand][:,[0,2]],8)[:2])); bad=cand[lowest[cand]>y+2.]; drop=np.isin(lab,bad)
# over the road: leaf cards with no branch within 1 m and thin foliage around them look loose too (their branch was cut away)
leaf=np.array(['ST_L' in o.name for o in M_])[W[:,0]]; bark=np.array(['ST_B' in o.name for o in M_])[W[:,0]]; s_,l_,d_=proj(C[:,[0,2]],8); over=leaf&(l_>it(lo,s_)-2.5)&(l_<it(hi,s_)+2.5)&(d_<14); ov=np.where(over)[0]; thin=0
bp=np.vstack([T_[bark].reshape(-1,3),C[bark]]) if bark.any() else np.full((1,3),1e6); db=cKDTree(bp).query(C[ov],workers=8)[0]
for _ in range(4):
    live=np.where(leaf&~drop)[0]; nb=cKDTree(C[live]).query_ball_point(C[ov],2.,return_length=True,workers=8); z=(nb<THIN)&(db>1.)&~drop[ov]; thin+=int(z.sum()); drop[ov[z]]=1
    if not z.any(): break
print(NAME,'thin over the road',thin,'of',len(ov),'at km',sorted({round(float(x)/1000,2) for x in s_[over&drop]})[:12])
print(NAME,'groups',int((cnt>0).sum()),'loose in the air',len(bad),'faces',int(drop.sum()),'at km',sorted({round(float(x)/1000,2) for x in proj(mid[bad][:,[0,2]],8)[0]})[:20] if len(bad) else '')
if drop.any() and DO:
    for a,o in enumerate(M_):
        m=W[drop&(W[:,0]==a),1]
        if len(m): z=np.ones(len(o.i),bool); z[m]=0; i=np.asarray(o.i)[z]; o.i=i if len(i) else np.zeros((1,3),int)
    raw=open(p,'rb').read(6+4+(4 if k.ver>5 else 0)); open(p,'wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(q)+struct.pack('<i',len(b))+b for q,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(k.root)); _read(p,False)

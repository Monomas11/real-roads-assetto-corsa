# tuftcut.py : takes out grass tufts and weeds of a section (SEC) that stand on asphalt or a pavement, more than 25 cm from its edge.  Runs after clearlane.py
import sys,os,struct,time; sys.path[:0]=['circle','scripts']; import numpy as np; from v33part import ser; from knlib import st; from kn5full import read,walk; from posts import Top; from world import proj; from sections import SECTIONS
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
NAME=os.environ['SEC']; OUT='out/sec/%s/'%NAME; S0,S1=SECTIONS[NAME]; A,G=[],[]; t0=time.time()
def world(o,M): return np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]
for p in [OUT+NAME+'_%s.kn5'%w for w in('ground','near','more')]+['out/track/circle_road.kn5','out/track/circle_ground.kn5']:
    if not os.path.exists(p): continue
    for o,M,_ in walk(read(p,False).root):
        n=o.name
        if o.type!=2 or not len(o.i) or not n.startswith('1') or 'WALL' in n: continue
        V=world(o,M); s=proj(V[::max(1,len(V)//4)][:,[0,2]],1)[0]
        if s.max()<S0-90 or s.min()>S1+90: continue
        (A if 'ROAD' in n else G).append(V[np.asarray(o.i).reshape(-1,3)])
A,G=Top(np.vstack(A)),Top(np.vstack(G) if G else np.zeros((0,3,3)))
F={}; C=[]      # all tufts of both files first, one look-up for all of them
for w in('under','grass'):
    p=OUT+NAME+'_%s.kn5'%w
    if not os.path.exists(p): continue
    F[w]=k=read(p,True)
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i): continue
        V=world(o,M); I=np.asarray(o.i).reshape(-1,3); _,inv=np.unique(np.round(V,2),axis=0,return_inverse=True); inv=inv.ravel(); J=inv[I]; N=inv.max()+1
        g=cc(coo_matrix((np.ones(2*len(J)),(np.r_[J[:,0],J[:,1]],np.r_[J[:,1],J[:,2]])),shape=(N,N)),False)[1][inv]; N=g.max()+1; ct=np.maximum(np.bincount(g,minlength=N),1); y=np.full(N,1e9); np.minimum.at(y,g,V[:,1]); dr=np.zeros(N,bool); dr[g[I.ravel()]]=True; y[~dr]=1e6; C.append((w,o,I,g,np.c_[np.bincount(g,V[:,0],N)/ct,y,np.bincount(g,V[:,2],N)/ct]))
P_=np.vstack([c[4] for c in C]); q=np.flatnonzero((proj(P_[:,[0,2]],4)[2]<24)&(P_[:,1]<1e5))
for dx,dz in((0,0),(.25,0),(-.25,0),(0,.25),(0,-.25)):
    if len(q): e=P_[q][:,[0,2]]+(dx,dz); y=P_[q,1]; a=A(e,y+.9); q=q[(a>G(e,y+.9)+.004)&(abs(a-y)<.6)]
bad=np.zeros(len(P_),bool); bad[q]=True; cnt={w:0 for w in F}; j=0
for w,o,I,g,c in C:
    b=bad[j:j+len(c)]; j+=len(c)
    if not b.any(): continue
    cnt[w]+=int(b.sum()); i=I[~b[g[I[:,0]]]]; sh=np.asarray(o.i).shape; i=i if len(i) else np.zeros((1,3),int); o.i=i.ravel().astype(np.asarray(o.i).dtype) if len(sh)==1 else i.astype(np.asarray(o.i).dtype)
for w,k in F.items():
    if not cnt[w]: print(w,'no tufts on asphalt'); continue
    p=OUT+NAME+'_%s.kn5'%w; raw=open(p,'rb').read(6+4+(4 if k.ver>5 else 0)); open(p+'.new','wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(n)+struct.pack('<i',len(b))+b for n,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(k.root)); read(p+'.new',False); os.replace(p+'.new',p); print(w,'tufts taken off the asphalt',cnt[w],'of',sum(len(c[4]) for c in C if c[0]==w))
print('%.0f s'%(time.time()-t0))

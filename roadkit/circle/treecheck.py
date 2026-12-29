# treecheck.py [NAME ..] : trees whose trunk stands on asphalt or a pavement near the road, or in water
import sys,os,glob; sys.path[:0]=['circle','scripts']; import numpy as np; from posts import Top
def job(nm):
    from kn5full import read,walk; from world import proj,it,lo,hi,at; from sections import SECTIONS
    f='out/sec/%s/trees.npy'%nm
    if not os.path.exists(f): return [],[]
    t=np.load(f); t=t[t[:,7]<16]; 
    if not len(t): return [],[]
    S0,S1=SECTIONS[nm]; S=dict(road=[],pave=[],grass=[],water=[])
    for p in glob.glob('out/sec/%s/%s_*.kn5'%(nm,nm))+glob.glob('out/track/circle_*.kn5'):
        if any(x in p for x in('trees','under','_grass','slope','rock','hills','_far','houses','wear','paint')): continue
        k=read(p,False)
        for o,M,_ in walk(k.root):
            if o.type!=2 or not len(o.i): continue
            w='WATER' in k.mats[o.mat].name.upper(); n=o.name
            if not w and (not n.startswith('1') or 'WALL' in n): continue
            V=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]
            s_=proj(V[::max(1,len(V)//4)][:,[0,2]],1)[0]
            if s_.max()<S0-60 or s_.min()>S1+60: continue
            S['water' if w else 'grass' if 'GRASS' in n or 'ROCK' in n else 'pave' if any(x in n for x in('KTPAVE','KERB','C0W','BSIDE')) else 'road'].append(V[np.asarray(o.i).reshape(-1,3)])
    q=t[:,[0,2]]; s,l,_=proj(q,1); z=np.zeros((0,3,3)); T_={k:Top(np.vstack(v) if v else z) for k,v in S.items()}; H={k:v(q,t[:,1]+2.5) for k,v in T_.items()}; BAD=[]; al=np.where(l>0,l-it(hi,s),it(lo,s)-l); o=[]
    for i in np.flatnonzero((s>=S0)&(s<S1)):
        b=max(H,key=lambda k:H[k][i]); 
        if H[b][i]>-1e8 and b!='grass' and abs(H[b][i]-t[i,1])<1.5:
            g=1 if l[i]>0 else -1; ds,dl=[x.ravel() for x in np.meshgrid(np.arange(-3,3.1,.5),np.arange(-1.,3.6,.5))]; Q=at(s[i]+ds,l[i]+g*dl); h={k:T_[k](Q,np.full(len(Q),t[i,1]+1.5)) for k in T_}; ok=(h['grass']>-1e8)&(h['grass']>np.maximum(np.maximum(h['road'],h['pave']),h['water'])+.0)&(abs(h['grass']-t[i,1])<1.2)&(al[i]+dl>1.4); j=np.flatnonzero(ok); j=j[np.argsort(np.hypot(ds,dl)[j])][:1]; mv=[round(float(v),2) for v in(Q[j[0],0],h['grass'][j[0]],Q[j[0],1])] if len(j) else None
            BAD.append([round(float(t[i,0]),2),round(float(t[i,2]),2),mv]); o.append((nm,b,round(float(s[i]),1),round(float(l[i]),1),'beside lane %.1f'%al[i],'height %.0f'%t[i,3]))
    return o,BAD
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS
    with ProcessPoolExecutor(int(os.environ.get('WORK',6))) as ex: R=list(ex.map(job,[x for x in sys.argv[1:] if x!='write'] or list(SECTIONS))); O=sum([r[0] for r in R],[]); B=sum([r[1] for r in R],[])
    print('trees on hard ground or in water',len(O)); [print(*x) for x in O]
    if 'write' in sys.argv:
        import json; f='data/treesoff.json'; D=json.load(open(f)) if os.path.exists(f) else []; json.dump(D+B,open(f,'w')); print('treesoff.json',len(D)+len(B),'moved',sum(b[2] is not None for b in B))

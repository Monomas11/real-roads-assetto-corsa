# fringe.py [NAME ..] : thin ragged strips of yard asphalt or gravel along the edge of the road in the finished ground (no yard, no drive, no pavement): side, from, to, mean width, asphalt or gravel.  "write" puts the asphalt ones into data/fringe.json, skin.py makes grass of them (gravel shoulders look right and stay)
import sys,os,json; sys.path[:0]=['circle','scripts']; import numpy as np
def job(k):
    from kn5full import read,walk; from world import proj,at,it,lo,hi; from posts import Top; from sections import SECTIONS; S0,S1=SECTIONS[k]; Y,P,YS=[],[],[]
    for w in('ground','near','more'):
        p='out/sec/%s/%s_%s.kn5'%(k,k,w)
        if not os.path.exists(p): continue
        for o,M,_ in walk(read(p,False).root):
            if o.type!=2 or not len(o.i): continue
            y=o.name.startswith(('1ROAD_SY','1GRAVEL_S')); sy=o.name.startswith('1ROAD_SY'); v=any(x in o.name for x in('KTPAVE','C0W','KTFILL','WALL'))
            if y or v: (Y if y else P).append((np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3])[np.asarray(o.i).reshape(-1,3)]); y and YS.append(np.full(len(Y[-1]),sy))
    if not Y: return k,[]
    s=np.arange(S0,S1,1.); o=np.arange(.2,3.3,.15); T=Top(np.vstack(Y)); YS=np.concatenate(YS); TS=Top(np.vstack(Y)[YS]) if YS.any() else None; V=Top(np.vstack(P)) if P else None; R=[]
    for g in(-1,1):
        e=np.abs(it(hi if g>0 else lo,s)); q=at(np.repeat(s,len(o)),(g*(e[:,None]+o)).ravel()); y=(T(q)>-1e8).reshape(len(s),-1); w=y.sum(1)*.15; sy=(TS(q)>-1e8).reshape(len(s),-1).sum(1)*.15 if TS else 0*w; pv=(V(q)>-1e8).reshape(len(s),-1).any(1) if V else np.zeros(len(s),bool); wide=w>2.2; m=(w>.1)&~wide&~pv; i=0
        while i<len(s):
            if not m[i]: i+=1; continue
            j=i
            while j<len(s) and m[j]: j+=1
            if j-i>=8: R.append((g,int(s[i]),int(s[j-1]),round(float(w[i:j].mean()),1),'asphalt' if sy[i:j].sum()>.5*w[i:j].sum() else 'gravel'))
            i=j
    return k,R
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS
    with ProcessPoolExecutor(int(os.environ.get('WORK',8))) as ex: O=list(ex.map(job,[x for x in sys.argv[1:] if x!='write'] or [k for k in SECTIONS if k!='v33']))
    [print(k,len(r),*r) for k,r in O if r]
    if 'write' in sys.argv:
        f='data/fringe.json'; D=json.load(open(f)) if os.path.exists(f) else []; n=len(D); D+=[list(x[:3]) for _,r in O for x in r if x[4]=='asphalt' and x[3]<=1.6 and list(x[:3]) not in D]; json.dump(sorted(D),open(f,'w')); print('fringe.json',n,'->',len(D),'pieces',*[k for k,r in O if any(x[4]=='asphalt' and x[3]<=1.6 for x in r)])

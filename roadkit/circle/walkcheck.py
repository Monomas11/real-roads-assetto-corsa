# walkcheck.py : pavements of OpenStreetMap beside the main road against the built ones; also places where the built pavement stops and goes on again within 40 m without a side road
import sys,os,glob,json; sys.path[:0]=['circle','scripts']; import numpy as np; from posts import Top
def osm():
    from world import proj,it,lo,hi,d2w; from tm3794 import tm
    o=[]; tags=[]
    for e in json.load(open('data/osm.json',encoding='utf-8')):
        t=e.get('tags') or {}
        if 'geometry' not in e or t.get('highway') not in('footway','cycleway','path') : continue
        if not(t.get('footway')=='sidewalk' or t.get('cycleway')=='track' or (t.get('highway')=='cycleway' and t.get('cycleway')!='crossing')): continue
        q=d2w(np.array([tm(p['lat'],p['lon']) for p in e['geometry']],float)); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        if d[-1]<8: continue
        u=np.arange(1,d[-1],2.); q=np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]; s,l,_=proj(q,2); al=np.where(l>0,l-it(hi,s),it(lo,s)-l); k=(al<9)&(al>-1.5); o+=[(a,b,e['id']) for a,b in zip(s[k],l[k])]
    return np.array(o,float).reshape(-1,3)
def job(a):
    nm,O=a
    from kn5full import read,walk; from world import proj,it,lo,hi,at,roady; from sections import SECTIONS; S0,S1=SECTIONS[nm]; O=O[(O[:,0]>=S0)&(O[:,0]<S1)]
    if not len(O): return []
    S=dict(road=[],pave=[])
    for p in glob.glob('out/sec/%s/%s_*.kn5'%(nm,nm))+glob.glob('out/track/circle_*.kn5'):
        if any(x in p for x in('trees','under','_grass','slope','rock','hills','_far','houses','wear','paint')): continue
        k=read(p,False)
        for o,M,_ in walk(k.root):
            n=o.name
            if o.type!=2 or not len(o.i) or not n.startswith('1') or 'WALL' in n or 'GRASS' in n: continue
            V=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; s_=proj(V[::max(1,len(V)//4)][:,[0,2]],1)[0]
            if s_.max()<S0-60 or s_.min()>S1+60: continue
            S['pave' if any(x in n for x in('KTPAVE','KERB','C0W')) else 'road'].append(V[np.asarray(o.i).reshape(-1,3)])
    z=np.zeros((0,3,3)); H={k:Top(np.vstack(v) if v else z) for k,v in S.items()}; s,l=O[:,0],O[:,1]; g=np.sign(l); e=np.where(g>0,it(hi,s),-it(lo,s)); of=np.arange(.2,8.,.4); Q=at(np.repeat(s,len(of)),(g[:,None]*(e[:,None]+of)).ravel()); p=H['pave'](Q).reshape(len(s),-1); r=H['road'](Q).reshape(len(s),-1); y=roady(s,l*0); near=np.abs(of[None]+e[:,None]-abs(l)[:,None])<2.6
    ok=((p>r+.02)&(abs(p-y[:,None])<2)&near).any(1); hard=((r>-1e8)&near).any(1); return [(nm,float(a),float(b),int(i),bool(k),bool(h)) for a,b,i,k,h in zip(s,l,O[:,2],ok,hard)]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS; O=osm()
    with ProcessPoolExecutor(int(os.environ.get('WORK',6))) as ex: R=sum(ex.map(job,[(n,O) for n in(sys.argv[1:] or SECTIONS)]),[])
    print('samples',len(R),'without a built pavement',sum(not r[4] for r in R)); D={}
    for r in R:
        if not r[4]: D.setdefault((r[3],r[2]>0),[]).append(r)
    for (i,g),v in sorted(D.items(),key=lambda x:x[1][0][1]):
        v.sort(key=lambda r:r[1]); b=[v[0]]
        for r in v[1:]+[None]:
            if r is None or r[1]-b[-1][1]>9:
                if b[-1][1]-b[0][1]>=10: print('missing %8.0f..%-8.0f %s l %.1f  %s'%(b[0][1],b[-1][1],'R' if g else 'L',np.median([x[2] for x in b]),'asphalt there' if np.mean([x[5] for x in b])>.5 else 'ground there'))
                b=[]
            if r is not None: b.append(r)

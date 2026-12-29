# forest / open land / houses of Godovic from OpenStreetMap, in map coordinates
import sys,json; sys.path.insert(0,'scripts'); import numpy as np; from PIL import Image,ImageDraw; from satmap import toxz
N,W,R=json.load(open('scratchpad/osm/vil.json')); xy=lambda refs:np.array([toxz(N[a][0],N[a][1]) for a in refs if a in N])
def rings(ws):
    ws=[list(w) for w in ws if len(w)>1]; out=[]
    while ws:
        c=ws.pop()
        while c[0]!=c[-1]:
            for i,w in enumerate(ws):
                if w[0]==c[-1]: c+=w[1:]; ws.pop(i); break
                if w[-1]==c[-1]: c+=w[::-1][1:]; ws.pop(i); break
                if w[-1]==c[0]: c=w[:-1]+c; ws.pop(i); break
                if w[0]==c[0]: c=w[::-1][:-1]+c; ws.pop(i); break
            else: break
        if len(c)>3: out.append(xy(c))
    return out
def polys(test):
    P=[[xy(r)] for t,r in W.values() if test(t) and len(r)>3 and r[0]==r[-1]]
    for t,m in R:
        if test(t): P.append(rings([W[b][1] for a,b,_ in m if a=='way' and b in W]))
    return P
def mask(P,gx,gz):
    S=gx[1]-gx[0]; M=np.zeros((len(gz),len(gx)),bool)
    for rs in P:
        a=np.zeros_like(M)
        for r in rs: im=Image.new('1',(len(gx),len(gz))); ImageDraw.Draw(im).polygon([((x-gx[0])/S,(z-gz[0])/S) for x,z in r],fill=1); a^=np.asarray(im)
        M|=a
    return M
def cover(gx,gz): c=toxz(np.array([45.9515,45.9515,45.9675,45.9675]),np.array([14.0785,14.1075,14.1075,14.0785])); return mask([[c]],gx,gz)
forest=lambda t:t.get('landuse')=='forest' or t.get('natural')=='wood'
scrub=lambda t:t.get('natural')=='scrub'

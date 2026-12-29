# lowwalk.py [write] : where a raised pavement stops at a drive, a yard or a car park and goes on behind it, it goes on there with a lowered kerb (as in real life), except across real streets.
# Looks at the built pavements, metre by metre -> data/lowwalk.json [side, [[s, inner edge l, width],..]]; things.py builds them.
import sys,os,glob,json; sys.path[:0]=['circle','scripts']; import numpy as np; from posts import Top
from scipy.ndimage import gaussian_filter1d as g1
MAN=[(-1,68913,68944,.12,3.2,.06),(-1,68950,68957,.12,3.2,.06)]      # side, from, to, height, width, distance from the edge: exit of the roundabout in Logatec
PUSH=[(1,[(45403,3.4),(45413,6.),(45437,6.),(45446,4.2)])]      # bus bays without a pavement of their own: the lowered pavement goes behind them
OF=np.arange(-.4,11.,.2)
def job(nm):
    from kn5full import read,walk; from world import proj,it,lo,hi,at,roady; from sections import SECTIONS; S0,S1=SECTIONS[nm]; S=dict(road=[],pave=[])
    for p in glob.glob('out/sec/%s/%s_*.kn5'%(nm,nm))+glob.glob('out/track/circle_*.kn5'):
        if any(x in p for x in('trees','under','_grass','slope','rock','hills','_far','houses','wear','paint')): continue
        k=read(p,False)
        for o,M,_ in walk(k.root):
            n=o.name
            if o.type!=2 or not len(o.i) or not n.startswith('1') or 'WALL' in n or 'GRASS' in n: continue
            V=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; s_=proj(V[::max(1,len(V)//4)][:,[0,2]],1)[0]
            if s_.max()<S0-60 or s_.min()>S1+60: continue
            S['pave' if any(x in n for x in('KTPAVE','KERB','C0W')) else 'road'].append(V[np.asarray(o.i).reshape(-1,3)])
    z=np.zeros((0,3,3)); H={k:Top(np.vstack(v) if v else z) for k,v in S.items()}; s=np.arange(S0,S1,1.); R=[]
    for g in(1,-1):
        e=np.abs(it(hi if g>0 else lo,s)); l=e[:,None]+OF[None]; Q=at(np.repeat(s,len(OF)),(g*l).ravel()); y=roady(s,0*s)[:,None]; p=H['pave'](Q).reshape(len(s),-1); r=H['road'](Q).reshape(len(s),-1); ok=(p>r+.02)&(abs(p-y)<1.6)
        hard=(r>-1e8)&(abs(r-y)<1.2)
        for i in range(len(s)):
            j=np.flatnonzero(ok[i][:35]); a=b=np.nan      # begins within 6.6 m of the lane
            if len(j):
                k=j[0]; m=k
                while m+1<len(OF) and ok[i][m+1]: m+=1
                if m-k>=3: a,b=l[i,k],OF[m]-OF[k]+.2
            R.append((g,s[i],a,b,hard[i][4:20].mean(),e[i]))
    return R
def streets():      # places where a real street (not a drive) meets the road, with the side
    from world import d2w,proj; from tm3794 import tm; o=[]
    for e in json.load(open('data/osm.json',encoding='utf-8')):
        t=e.get('tags') or {}; h=t.get('highway')
        if 'geometry' not in e or h not in('residential','tertiary','unclassified','secondary','primary','tertiary_link','secondary_link','living_street') or t.get('junction')=='roundabout': continue
        q=d2w(np.array([tm(p['lat'],p['lon']) for p in e['geometry']],float)); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
        if d[-1]<4: continue
        u=np.arange(0,d[-1],1.); q=np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]; s,l,_=proj(q,2); k=(abs(l)>5)&(abs(l)<8.5)
        far=lambda g:(l*g>11).any()
        for g in(1,-1):
            m=k&(l*g>0)
            if m.any() and far(g):
                v=np.sort(s[m]); c=np.split(v,np.flatnonzero(np.diff(v)>6)+1); o+=[(g,float(x.min()),float(x.max())) for x in c if x.max()-x.min()<14]
    return o
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS; from walkcheck import osm; from world import RING,proj,it,lo,hi
    if 'old' in sys.argv: R=np.load('data/walkbuilt.npy')      # as measured last time
    else:
        with ProcessPoolExecutor(int(os.environ.get('WORK',6))) as ex: R=np.array(sum(ex.map(job,list(SECTIONS)),[]))
        np.save('data/walkbuilt.npy',R)
    ST=streets(); OW=osm(); out=[]; tot=0; print('streets',len(ST))
    for g in(1,-1):
        r=R[R[:,0]==g]; r=r[np.argsort(r[:,1])]; s,a,w,hd,e=r[:,1],r[:,2],r[:,3],r[:,4],r[:,5]; f=np.isfinite(a); real=np.zeros(len(s),bool)
        for x in OW[OW[:,1]*g>0]: real[np.searchsorted(s,x[0]-1.5):np.searchsorted(s,x[0]+1.5)]=1
        st=np.zeros(len(s),bool)
        for g_,x,y in ST:
            if g_==g: c=(x+y)/2; h_=max(4.5,(y-x)/2+3.5); st[np.searchsorted(s,c-h_):np.searchsorted(s,c+h_)]=1
        q=np.flatnonzero(np.diff(np.r_[1,f.astype(int),1])).reshape(-1,2)
        for i,j in q:
            n=j-i
            if i==0 or j>=len(s) or n<2 or s[j]-s[i-1]>n+1.5 or s[j]>72300: continue
            if n>(130 if real[i:j].mean()>.6 else 45): continue
            A0,A1=(a-e)[i-1],(a-e)[j]; W0,W1=w[i-1],w[j]
            if not np.isfinite(A0+A1+W0+W1): continue
            i0,j0=i-1,j; k=np.arange(i0,j0+1); t=(k-i0)/(j0-i0); L=e[k]+A0+(A1-A0)*t; W=np.clip(W0+(W1-W0)*t,1.,3.6); L=np.maximum(g1(L,2.,mode='nearest'),e[k]+.03); ok=~st[k]
            if min(W0,W1)<1.05 and real[i:j].mean()<.6: continue      # only a kerb or drain, no pavement
            for g_,p in PUSH:
                if g_==g: L=np.maximum(L,np.interp(s[k],*zip(*p),left=0,right=0))
            for x_,z_,rr in RING:
                sr,_l,_d=proj(np.array([[x_,z_]]),1); ok&=abs(s[k]-sr[0])>rr+22
            c=np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])).reshape(-1,2); q0=lambda u,v:v-u>=2
            for x,y in c:
                if y-x>=3 and (y-x>=5 or (x==0 and y==len(k))):
                    tot+=y-x; h_=hd[k[x:y]]<.35; bd=[x]+[x+v+1 for v in np.flatnonzero(np.diff(h_.astype(int)))]+[y]; bd=[v for q_,v in enumerate(bd) if q_ in(0,len(bd)-1) or (v-x>=4 and y-v>=4)]      # over ground at full height, over asphalt lowered
                    for x0,y0 in zip(bd[:-1],bd[1:]):
                        if q0(x0,y0): out.append([g,[[float(s[k[m]]),round(float(L[m]),2),round(float(W[m]),2)] for m in range(x0,min(y0+1,y))],.12 if h_[x0-x:y0-x].mean()>.5 else .03,int(n>=13)])
    for g,a,b,ht,W,d in MAN:      # traced on the aerial photo and Street View: real raised path where the built one is missing
        o2=[]
        for v in out:
            if v[0]!=g or v[1][-1][0]<=a or v[1][0][0]>=b: o2.append(v); continue
            for q in([x for x in v[1] if x[0]<=a],[x for x in v[1] if x[0]>=b]):
                if len(q)>=3: o2.append([g,q,*v[2:]])
        e=lambda s:float(abs(it(hi if g>0 else lo,s))); out=o2+[[g,[[float(s),round(e(s)+d,2),W] for s in np.arange(a,b+.1,1.)],ht,1]]
    out.sort(key=lambda v:v[1][0][0]); print('lowered pieces',len(out),'metres',tot); [print('%.0f..%.0f %s l %.1f w %.1f'%(v[1][0][0],v[1][-1][0],'R' if v[0]>0 else 'L',v[1][len(v[1])//2][1],v[1][len(v[1])//2][2])) for v in out]
    from scipy.ndimage import gaussian_filter1d as gg      # pieces that touch become one run without a step sideways: both far ends stay, between them the kerb and the width are smoothed
    for g in(1,-1):
        ch=[]
        for v in sorted((v for v in out if v[0]==g),key=lambda v:v[1][0][0]):
            if ch and abs(v[1][0][0]-ch[-1][-1][1][-1][0])<1.1: ch[-1].append(v)
            else: ch.append([v])
        for c_ in ch:
            if len(c_)<2: continue
            q=np.array(sum([v[1] for v in c_],[]),float); x=np.arange(q[0,0],q[-1,0]+.01,.5); jj=np.unique(q[:,0]); f=[np.interp(x,jj,[q[q[:,0]==u,k].mean() for u in jj]) for k in(1,2)]; t=np.linspace(0,1,len(x)); f=[y+0 for y in f]; o_=[]
            for y in f: b=y[0]+(y[-1]-y[0])*t; o_.append(b+gg(np.r_[-(y-b)[::-1],y-b,-(y-b)[::-1]],7.)[len(x):2*len(x)])
            for v in c_: v[1]=[[u,round(float(np.interp(u,x,o_[0])),2),round(float(np.interp(u,x,o_[1])),2)] for u,_,_ in v[1]]
    ext=[]      # the far ends reach 1 m under the built pavement, so that no strip of ground shows between them
    for g in(1,-1):
        vs=sorted((v for v in out if v[0]==g),key=lambda v:v[1][0][0])
        for i,v in enumerate(vs):
            a_=i==0 or abs(v[1][0][0]-vs[i-1][1][-1][0])>=1.1; b_=i==len(vs)-1 or abs(vs[i+1][1][0][0]-v[1][-1][0])>=1.1; p_=[list(x) for x in v[1]]; n_=min(4,len(p_)-1); e_=lambda j,k:[p_[j][0]+k,*(round(p_[j][m]+(p_[j][m]-p_[j+n_ if j==0 else j-n_][m])/n_*.5,2) for m in(1,2))]
            ext.append([g,([e_(0,-1.)] if a_ else [])+p_+([e_(-1,1.)] if b_ else []),*v[2:]])
    fill=[]      # thin strips of grass left between the lane and a kerb: asphalt up to the kerb
    for g in(1,-1):
        r=R[R[:,0]==g]; r=r[np.argsort(r[:,1])]; s,a,e=r[:,1],r[:,2].copy(),r[:,5]
        for v in out:
            if v[0]==g:
                for x,l,w in v[1]:
                    i=int(np.searchsorted(s,x)); a[i]=l if np.isnan(a[i]) else a[i]
        f=np.isfinite(a)&(a-e>.27)&(a-e<1.1)&(s<72300); q=np.flatnonzero(np.diff(np.r_[0,f.astype(int),0])).reshape(-1,2); fill+=[[g,[[float(s[k]),round(float(a[k]),2)] for k in range(x,y)]] for x,y in q if y-x>=3]
    print('strips filled',len(fill),'metres',sum(len(v[1]) for v in fill))
    if 'write' in sys.argv: out=sorted(ext,key=lambda v:v[1][0][0]); json.dump(out,open('data/lowwalk.json','w')); json.dump(fill,open('data/curbfill.json','w'))

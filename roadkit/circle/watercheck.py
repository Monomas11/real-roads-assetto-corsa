# watercheck.py : every water surface of the built track against the road: lists the places where water lies beside the road at nearly road height
import sys,glob,os; sys.path.insert(0,'circle'); from world import *; from kn5full import read,walk
R=[]
for f in sorted(glob.glob('out/track/*.kn5')):
    k=read(f,False); M={i for i,m in enumerate(k.mats) if 'WATER' in m.name.upper() or 'WATER' in m.samp.get('txDiffuse','').upper()}
    for o,_,_ in walk(k.root):
        if o.type!=2 or o.mat not in M: continue
        t=o.v[o.i][:,:,:3].astype(float); m=t.mean(1); S,l,d=proj(m[:,[0,2]],60); a=np.maximum(it(lo,S)-l,l-it(hi,S)); up=m[:,1]-roady(S,l); g=(d<60)&(a<8)&(up>-1.); A=.5*np.abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])
        for s_,l_,a_,u_,q in zip(S[g],l[g],a[g],up[g],A[g]): R.append((s_,l_,a_,u_,q,os.path.basename(f)[:-4]))
R.sort(key=lambda r:r[0]); G=[]
for r in R:
    if G and r[0]-G[-1][-1][0]<15: G[-1].append(r)
    else: G.append([r])
print('places',len(G))
for g in G: z=np.array([r[:5] for r in g],float); print('km %.3f-%.3f  side %.1f..%.1f  nearest edge %.1f m  height against road %.2f..%.2f  area %.0f m2  %s'%(z[0,0]/1000,z[-1,0]/1000,z[:,1].min(),z[:,1].max(),z[:,2].min(),z[:,3].min(),z[:,3].max(),z[:,4].sum(),sorted({r[5] for r in g})))

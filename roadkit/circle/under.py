# under.py km:l [km:l ..] : everything that lies at a point of the track, from top to bottom: height against the road, object, material, file.  l = metres right of the painted middle line
import sys,os,glob; sys.path[:0]=['circle','scripts']; import numpy as np
def job(a):
    nm,Q=a; from kn5full import read,walk; from world import at,it,LC,RY; s,l=np.array(Q).T; q=at(s,l+it(LC,s)); y0=it(RY,s); R=[]
    for p in glob.glob('out/sec/%s/%s_*.kn5'%(nm,nm))+['out/track/circle_%s.kn5'%w for w in('road','paint','ground')]:
        if any(w in p for w in('trees','under','grass.','hills','houses')): continue
        k=read(p,False)
        for o,M,_ in walk(k.root):
            if o.type!=2 or not len(o.i): continue
            V=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]
            if (V[:,[0,2]].min(0)>q.max(0)).any() or (V[:,[0,2]].max(0)<q.min(0)).any(): continue
            t=V[np.asarray(o.i).reshape(-1,3)]; a_,b,c=t[:,0],t[:,1],t[:,2]; e=(b[:,2]-c[:,2])*(a_[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a_[:,2]-c[:,2]); e=np.where(abs(e)<1e-9,np.nan,e)
            for i,x in enumerate(q):
                u=((b[:,2]-c[:,2])*(x[0]-c[:,0])+(c[:,0]-b[:,0])*(x[1]-c[:,2]))/e; v=((c[:,2]-a_[:,2])*(x[0]-c[:,0])+(a_[:,0]-c[:,0])*(x[1]-c[:,2]))/e
                for j in np.flatnonzero((u>=0)&(v>=0)&(u+v<=1)): R.append((s[i],l[i],round(float(u[j]*a_[j,1]+v[j]*b[j,1]+(1-u[j]-v[j])*c[j,1]-y0[i]),3),o.name,k.mats[o.mat].name,os.path.basename(p)))
    return R
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; from sections import SECTIONS; D={}
    for x in sys.argv[1:]: a,b=x.split(':'); s=float(a)*1000; nm=[k for k,(u,v) in SECTIONS.items() if u<=s<v][0]; D.setdefault(nm,[]).append((s,float(b)))
    with ProcessPoolExecutor(8) as ex: R=sum(ex.map(job,D.items()),[])
    for z in sorted({r[:2] for r in R}): print('== km %.4f  l %.2f'%(z[0]/1000,z[1])); [print('  %7.3f %-18s %-14s %s'%r[2:]) for r in sorted([r for r in R if r[:2]==z],key=lambda r:-r[2])[:7]]

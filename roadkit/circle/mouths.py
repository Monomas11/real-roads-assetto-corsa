# mouths.py [NAME ..] : what stands on drivable ground beside the lane: side roads, bus bays, forecourts (0.07-2.3 m above it) and what is a step of more than 7 cm.  Lists place, size, object and file
import sys,os,glob; sys.path[:0]=['circle','scripts']; from concurrent.futures import ProcessPoolExecutor
def one(nm):
    os.environ['SEC']=nm; from sec import read,walk,fields,gnd,np,proj,tr,S0,S1; import re; import drivemask as DM; out={}
    for f in glob.glob('out/sec/%s/%s_*.kn5'%(nm,nm)):
        w=os.path.basename(f)[len(nm)+1:-4]
        if w in("ground","grass","hills","wear") or (w=="houses" and not os.environ.get("HOUSES")): continue
        k=read(f,False) if False else read(f)
        for o,_,_ in walk(k.root):
            if o.type!=2 or not len(o.i) or re.search('WIRE|DECAL|PATCH|CANOPY|LINES|PAINT|^1GRASS',o.name): continue
            t=o.v[:,:3].astype(float)[o.i]; q=np.vstack([t.mean(1),t[:,0]*.8+t[:,1]*.1+t[:,2]*.1,t[:,1]*.8+t[:,0]*.1+t[:,2]*.1,t[:,2]*.8+t[:,0]*.1+t[:,1]*.1]); m,y0=DM.hit(q[:,[0,2]]); q=q[m&(abs(q[:,1]-y0)<3)]
            if not len(q): continue
            F=fields(q[:,[0,2]],2); A,s,l,f_=F[0],F[2],F[3],F[5]; m=(A<-.2)&(f_>.25)
            if not m.any(): continue
            q,s,l=q[m],s[m],l[m]; h=q[:,1]-gnd(q[:,[0,2]]); m=(h>.07)&(h<2.3)
            for a,b,c in zip(s[m],l[m],h[m]): z=out.setdefault((int(a)//10*10,int(b//4)*4,re.sub(r'[_\d]+$','',o.name),w),[0,0.]); z[0]+=1; z[1]=max(z[1],c)
    return nm,out
if __name__=='__main__':
    from sections import SECTIONS; N=sys.argv[1:] or list(SECTIONS)
    with ProcessPoolExecutor(10) as ex:
        for nm,o in ex.map(one,N): print('==',nm,len(o)); [print('  s %d l %+d  %s (%s) %d pieces up to %.2f m'%(*k,*v)) for k,v in sorted(o.items())[:int(os.environ.get('MAX',12))]]

# look.py NAME files km[:angle[:side[:height[:back m]]]] ... : pictures of the built files (no game needed) -> out/NAME.png.  Files are paths inside out/ without .kn5
import sys,types; sys.path.insert(0,'circle'); from world import *; g_=types.ModuleType('geo'); g_.np=np; g_.P=np.c_[XP[:,0],RY,XP[:,1]]; g_.n=n; sys.modules['geo']=g_
import importlib.util; sp_=importlib.util.spec_from_file_location('v33look','scripts/look.py'); V=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(V)
if __name__=='__main__':
    ME=V.load(sys.argv[2].split(',')); G=[]
    for a in sys.argv[3:]:
        v=[float(x or 0) for x in a.split(':')]+[0]*5; s=int(v[0]*1000); lat=v[2] or 1.6; ht=v[3] or 1.25; b=max(0,s-int(v[4])); f=np.array([XP[min(s+25,n-1),0],RY[min(s+25,n-1)]+.6,XP[min(s+25,n-1),1]]) if not v[1] else None; e=at([b],np.array([lat]))[0]; G.append(V.shot(ME,s,v[1],eye=np.array([e[0],RY[b]+ht,e[1]]),to=f)[0])
    c=2; W,H=G[0].size; o=Image.new('RGB',(W*c,H*((len(G)+1)//2))); [o.paste(i,(W*(q%c),H*(q//c))) for q,i in enumerate(G)]; o.save('out/%s.png'%sys.argv[1])

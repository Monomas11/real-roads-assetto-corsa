# views.py km[:angle[:pitch[:fov]]] ... : Google Street View links at places on the road (look only, never save pictures).  angle 0 = driving direction, + right
import sys; sys.path.insert(0,'circle'); from world import *; from tm3794 import tm
def ll(q):
    x=np.array([46.03,14.12]); f=lambda x:np.array([float(a[0]) for a in tm(np.array([x[0]]),np.array([x[1]]))])-q
    for _ in range(8): y=f(x); J=np.c_[(f(x+[1e-5,0])-y)/1e-5,(f(x+[0,1e-5])-y)/1e-5]; x=x-np.linalg.solve(J,y)
    return x
def url(s,ang=0,pitch=0,fov=90,l=0.): e=w2d(at([s-6,s,s+14],np.full(3,l))); a=ll(e[1]); d=e[2]-e[0]; return 'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=%.6f,%.6f&heading=%.0f&pitch=%d&fov=%d'%(a[0],a[1],(np.degrees(np.arctan2(d[0],d[1]))+ang)%360,pitch,fov)
if __name__=='__main__':
    for z in sys.argv[1:]: v=[float(x) for x in z.split(':')]+[0]*3; print(z,url(v[0]*1000,v[1],v[2],v[3] or 90))

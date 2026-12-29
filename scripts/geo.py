import struct,sys,math,numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
T=__import__('where').AC+'/content/tracks/idrija_godovic_proto'
b=open(__import__('where').ROOT+'/scratchpad/lanes16/uphill.ai','rb').read(); n=struct.unpack_from('<i',b,4)[0]
P=np.array([struct.unpack_from('<4fi',b,16+20*i)[:3] for i in range(n)]); tr=cKDTree(P[:,[0,2]])
Q=np.array([(45.9848609,14.0349181),(45.9781181,14.0431109),(45.9694758,14.0529508),(45.9755837,14.0493384),(45.9668353,14.0556261),(45.9685589,14.0599361),(45.9687656,14.0686252),(45.9695438,14.0697713),(45.9680176,14.071647),(45.9645163,14.0787072),(45.9627298,14.0868906),(45.9593852,14.0911547)])
def tr2(p,q=Q):
    e=(q[:,1]-14.058)*77420; s=-(q[:,0]-45.9676)*111150; c,d=math.cos(p[2]),math.sin(p[2]); return np.c_[c*e-d*s,d*e+c*s]+p[:2]
p0=np.array([-1.30540849e+01,-1.17886819e+01,1.07389813e-02])
def ll(x,z):
    x,z=x-p0[0],z-p0[1]; c,d=math.cos(p0[2]),math.sin(p0[2]); e=c*x+d*z; s=-d*x+c*z; return 45.9676-s/111150,14.058+e/77420
def url(s,off=0):
    p,q=P[s],P[min(n-1,s+12)]; la,lo=ll(p[0],p[2]); h=(math.degrees(math.atan2(q[0]-p[0],-(q[2]-p[2])))-math.degrees(p0[2])+off)%360
    return 'https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=%.6f,%.6f&heading=%.0f&fov=90'%(la,lo,h)
if __name__=='__main__':
    d,i=tr.query(tr2(p0)); print('shift %.1f %.1f rot %.2f deg'%(p0[0],p0[1],math.degrees(p0[2]))); print('error m',d.round(1)); print('at s',i)
    for s in map(int,sys.argv[1:]): print(s,url(s))

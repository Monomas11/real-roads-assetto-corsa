# ride.py : how the road feels: height of the solid road under both wheel tracks every 0.25 m -> unevenness per 50 m in several wavelengths, and what a wheel feels at 90 km/h (vertical acceleration)
import sys,os; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk; import glob
from scipy.ndimage import gaussian_filter1d as g1
A0,A1=[float(v)*1000 for v in(sys.argv[1:3] if len(sys.argv)>2 else (0,n/1000))]; F='out/track/'
T=[]
for f in glob.glob(F+'*.kn5'):
    b=os.path.basename(f)
    if not ('road' in b or 'ground' in b or 'near' in b or 'v33_' in b): continue
    for o,M,_ in walk(read(f,False).root):
        if o.type==2 and o.name.startswith('1ROAD') and len(o.i):
            t=np.asarray(o.v)[o.i][:,:,:3].astype(float); c=t.mean(1)[:,[0,2]]; d,i=tr.query(c); k=(d<9)&(i>A0-20)&(i<A1+20)
            if k.any(): T.append(t[k])
T=np.vstack(T); C=T.mean(1)[:,[0,2]]; K=cKDTree(C); print('road triangles',len(T))
def height(q,ref):
    y=np.full(len(q),np.nan); j=K.query(q,k=48,workers=16)[1]
    for a in range(0,len(q),20000):
        J=j[a:a+20000]; V=T[J]; x=q[a:a+20000][:,None]; A,B,D=V[:,:,0],V[:,:,1],V[:,:,2]; e=(B[...,2]-D[...,2])*(A[...,0]-D[...,0])+(D[...,0]-B[...,0])*(A[...,2]-D[...,2]); e=np.where(abs(e)<1e-9,1e-9,e); u=((B[...,2]-D[...,2])*(x[...,0]-D[...,0])+(D[...,0]-B[...,0])*(x[...,1]-D[...,2]))/e; v=((D[...,2]-A[...,2])*(x[...,0]-D[...,0])+(A[...,0]-D[...,0])*(x[...,1]-D[...,2]))/e; ok=(u>-1e-4)&(v>-1e-4)&(u+v<1.0002); Y=np.where(ok,u*A[...,1]+v*B[...,1]+(1-u-v)*D[...,1],np.nan); r=ref[a:a+20000][:,None]; Y=np.where(abs(Y-r)<1.5,Y,np.nan); y[a:a+20000]=np.nanmax(Y,1) if len(Y) else 0
    return y
import warnings; warnings.filterwarnings('ignore')
s=np.arange(A0,min(A1,n-2),.25); R={}
M_=it(MID,s)
for l in(-2.6,-1.2,0,1.2,2.6): hw_=(it(hi,s)-it(lo,s))/2-.45; k_=np.clip(l,-hw_,hw_); y=height(at(s,M_+k_),roady(s,M_+k_)); R[l]=y      # narrow roads: the outer track stays .45 m inside the asphalt
np.savez('scratchpad/ride.npz',s=s,**{'l%d'%i:R[l] for i,l in enumerate(R)})
print('no road under',{l:int(np.isnan(R[l]).sum()) for l in R})
W=25/90*3.6  # m/s at 90 km/h
rows=[]
for l in R:
    y=R[l]; y=np.interp(s,s[~np.isnan(y)],y[~np.isnan(y)]); sm=g1(y,1.2); acc=np.gradient(np.gradient(sm,.25),.25)*25**2      # tyre smooths about 0.3 m
    b1=y-g1(y,8); b2=g1(y,4)-g1(y,40)      # short: under about 10 m; long: about 10-50 m
    for a in range(0,len(s)-200,200): rows.append((s[a],l,b1[a:a+200].std()*1000,b2[a:a+200].std()*1000,np.percentile(abs(acc[a:a+200]),95),abs(np.diff(y[a:a+200])).max()*1000))
r=np.array(rows); print('per 50 m   median / 90 % / max:  short mm',np.percentile(r[:,2],[50,90,100]).round(1),' long mm',np.percentile(r[:,3],[50,90,100]).round(1),' accel m/s2',np.percentile(r[:,4],[50,90,100]).round(2),' step per 0.25 m mm',np.percentile(r[:,5],[50,90,100]).round(1))
m={}
for a,l,b,c,d,e in r: m[a]=max(m.get(a,(0,))[0:1]+(d,)),l,b,c,e
print('worst 40 stretches (km, accel, side, short, long, step):'); [print('%.2f'%(a/1000),*[round(float(v),1) for v in x]) for a,x in sorted(m.items(),key=lambda z:-z[1][0])[:40]]

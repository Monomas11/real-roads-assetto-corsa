# check.py [part] : measures the finished road like a car would: holes, steps, bumps, things over the lane, joints, file health
import sys,os; sys.path.insert(0,'circle'); from world import *; from kn5full import read,walk
F='out/%s/'%('part' if 'part' in sys.argv else 'track'); S1=4000 if 'part' in sys.argv else n; RT=[];GT=[];X=[];LN_=[];bad=0
import glob; SG=[os.path.basename(f)[:-4] for f in glob.glob(F+'*_ground.kn5') if 'circle_' not in f and 'v33' not in f]
for f in['circle_road','circle_ground','circle_paint']+SG:
    k=read(F+f+'.kn5',False)
    for o,_,_ in walk(k.root):
        if o.type!=2: continue
        bad+=(not np.isfinite(o.v).all())+(len(o.v)>65535)+(k.mats[o.mat].props['ksSpecularEXP']<=0); t=o.v[o.i][:,:,:3].astype(float)
        if o.name.startswith('1ROAD') or o.name.startswith('1GRAVEL'): RT.append(t)
        elif o.name.startswith('1GRASS') or o.name.startswith('1ROCK'): GT.append(t[tr.query(t[:,:,[0,2]].mean(1))[0]<30])
        elif 'LINES' not in o.name: X.append(t)
        else: LN_.append(t.mean(1))
def hit(TT,q,low,k=30):      # highest surface at q (below "low" + 3 m)
    c=cKDTree(TT[:,:,[0,2]].mean(1)); J=c.query(q,k=min(k,len(TT)),workers=8)[1]; V=TT[J]; A,B,C=V[:,:,0],V[:,:,1],V[:,:,2]; x=q[:,None]; e=(B[...,2]-C[...,2])*(A[...,0]-C[...,0])+(C[...,0]-B[...,0])*(A[...,2]-C[...,2]); e=np.where(abs(e)<1e-7,np.nan,e); u=((B[...,2]-C[...,2])*(x[...,0]-C[...,0])+(C[...,0]-B[...,0])*(x[...,1]-C[...,2]))/e; v=((C[...,2]-A[...,2])*(x[...,0]-C[...,0])+(A[...,0]-C[...,0])*(x[...,1]-C[...,2]))/e; ok=(u>-1e-4)&(v>-1e-4)&(u+v<1.0001); y=np.where(ok,u*A[...,1]+v*B[...,1]+(1-u-v)*C[...,1],-1e9); y=np.where(y<low[:,None]+3,y,-1e9).max(1); return np.where(y>-1e8,y,np.nan)
RT=np.vstack(RT); GT=np.vstack(GT); s=np.arange(2,S1-3,.5); print('odd meshes',bad,'road triangles',len(RT))
show=lambda i:[round(float(v)/1000,2) for v in s[i][np.r_[True,np.diff(s[i])>15]][:14]] if len(i) else []
for nm,l in(('left wheel',(it(lo,s)+it(MID,s))/2-.7),('middle',it(MID,s)),('right wheel',(it(hi,s)+it(MID,s))/2+.7),('left edge',it(lo,s)+.25),('right edge',it(hi,s)-.25)):
    q=at(s,l); base=roady(s,l); y=hit(RT,q,base); g=hit(GT,q,base); h=np.where(np.isnan(y))[0]; d=np.diff(y); st=np.where(abs(d-g1(np.nan_to_num(d),6))>.035)[0]; over=np.where(g>np.nan_to_num(y,nan=1e9)+.01)[0]; off=np.where(abs(y-base)>.08)[0]; dd=y[2:]-2*y[1:-1]+y[:-2]; print('%-11s not asphalt %d %s | steps %d %s | grass over road %d %s | off the profile %d %s | roughness mm %.1f'%(nm,len(h),show(h),len(st),show(st),len(over),show(over),len(off),show(off),1000*np.nanstd(dd)))
for nm,l in(('left edge',it(lo,s)+.25),('right edge',it(hi,s)-.25)): q=at(s,l); y=roady(s,l); a=np.isnan(hit(RT,q,y)); g=hit(GT,q[a],y[a],60)-y[a]; print(nm,'open holes',int(np.isnan(g).sum()),show(np.where(a)[0][np.isnan(g)]),'| ground more than 5 cm off the road there',int((abs(g)>.05).sum()),show(np.where(a)[0][abs(g)>.05]))
l_=np.vstack(LN_ or [np.zeros((0,3))])[::3]; b=hit(RT,l_[:,[0,2]],l_[:,1]); u=l_[:,1]-b; print('paint pieces',len(l_),'paint buried',int((u<.001).sum()),'floating over 4 cm',int((u>.04).sum()))
C=np.vstack([x.reshape(-1,3) for x in X]); S,l,d=proj(C[:,[0,2]],8); m=(d<20)&(l>it(lo,S)+.1)&(l<it(hi,S)-.1)&(C[:,1]>roady(S,l)+.03)&(C[:,1]<roady(S,l)+5)&(S<S1); u=np.unique(np.round(S[m]/20)*20/1000); print('things standing on the lane at km',u.tolist())

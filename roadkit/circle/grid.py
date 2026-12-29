# server places: enough of them, on the asphalt, level enough, far enough apart
import sys,glob,re,os; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk
O='out/track/'; 
bad=0
for f in sorted(glob.glob(O+'start_*.kn5')):
    N={o.name:M for o,M,_ in walk(read(f).root) if o.name.startswith('AC_')}
    for kind in('PIT','START'):
        P=np.array([N['AC_%s_%d'%(kind,i)][3,:3] for i in range(sum(bool(re.fullmatch('AC_%s_\\d+'%kind,k)) for k in N))]); s,l,_=proj(P[:,[0,2]],1); s=np.asarray(s,float)
        D=np.linalg.norm(P[:,None]-P[None],axis=2)+np.eye(len(P))*99; m=np.minimum(np.interp(s,np.arange(n),hi)-l,l-np.interp(s,np.arange(n),lo)); y=P[:,1]-np.interp(s,np.arange(n),RY); g=abs(np.interp(s+2,np.arange(n),RY)-np.interp(s-2,np.arange(n),RY))/4*100
        ok=len(P)>=10 and D.min()>4.5 and m.min()>.9 and abs(y-.5).max()<.25; bad+=not ok
        print(os.path.basename(f)[6:-4],kind,len(P),'closest %.1f m'%D.min(),'car middle to asphalt edge at least %.1f m'%m.min(),'height over road %.2f..%.2f'%(y.min(),y.max()),'slope up to %.1f%%'%g.max(),'s %d..%d'%(s.min(),s.max()),'OK' if ok else 'BAD')
print('server places bad:',bad)

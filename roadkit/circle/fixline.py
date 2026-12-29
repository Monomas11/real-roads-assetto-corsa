# fixline.py : corrections of the found road line, from circle/fixes.py (FIX_LINE, TRACE_LINE); base.sh runs it on a fresh copy of data/line0.npz every time
import sys; sys.path.insert(0,'circle'); from line import *; from fixes import FIX_LINE,TRACE_LINE; from scipy.spatial import cKDTree
z=dict(np.load('data/line.npz')); assert 'fixed' not in z,'copy data/line0.npz over data/line.npz first'
Q=z['Q'].copy(); R=smooth(resample(np.load('data/route0.npy'),.25),6); T=cKDTree(R); FIX=FIX_LINE
for a,b in FIX:
    i,j=int(a*2000),min(int(b*2000),len(Q)-1); p,q=T.query(Q[i])[1],T.query(Q[j])[1]; w=np.linspace(0,1,j-i+1); k=p+(q-p)*w; B=np.c_[np.interp(k,np.arange(len(R)),R[:,0]),np.interp(k,np.arange(len(R)),R[:,1])]; o0,o1=Q[i]-R[p],Q[j]-R[q]; N=B+o0*(1-w)[:,None]+o1*w[:,None]; print(a,b,'moved by up to %.1f m, ends off the map %.1f %.1f'%(np.hypot(*(N-Q[i:j+1]).T).max(),np.hypot(*o0),np.hypot(*o1))); Q[i:j+1]=N
    s=slice(max(0,i-40),j+41); Q[s]=np.where(((np.arange(s.start,s.stop)>i-30)&(np.arange(s.start,s.stop)<j+30))[:len(Q[s]),None],smooth(Q[max(0,i-140):j+141],5)[s.start-max(0,i-140):][:len(Q[s])],Q[s]); [z.__setitem__(k,np.r_[z[k][:i],0*z[k][i:j],z[k][j:]]) for k in('C','tL','tH')]
z['Q']=Q
for P in TRACE_LINE:
    Q=z['Q']; P=np.array(P,float); i,j=[int(np.hypot(*(Q-e).T).argmin()) for e in(P[0],P[-1])]; assert i<j,'points in driving order, please'; N=resample(np.vstack([P[0] if i<4 else Q[i],P[1:-1],P[-1] if j>len(Q)-5 else Q[j]]),DS); m=len(N); f=lambda k:np.linspace(z[k][i],z[k][j],m); new=dict(Q=N,flat=N,C=np.zeros(m),L=f('L'),H=f('H'),tc=np.zeros(m),tL=np.zeros(m),tH=np.zeros(m),rough=f('rough')); print('traced km %.2f-%.2f, length %+.0f m'%(i/2000,j/2000,(m-(j-i))*DS))
    z={k:(np.concatenate([z[k][:i],new[k],z[k][j:] if j<=len(Q)-5 else z[k][:0]]) if k in new else z[k]) for k in z}; a,b=max(0,i-120),i+m+120; z['Q'][a:b]=smooth(z['Q'][a:b],6)
z['fixed']=1; np.savez('data/line.npz',**z)

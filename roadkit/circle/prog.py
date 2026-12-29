# prog.py : where the game thinks a point of the AI line lies (0..1).  It adds up 1000 tiny single precision steps between two points, so a metre far from the map centre counts for up to 1.3 of one near it.
# Compared with what was read out in the game on the v33 track: at most 10 m off on 20 km (plain length: 680 m)
import numpy as np
f4=np.float32
def lengths(p,K=1000):      # closed line: length the game finds from each point to the next one
    p=np.asarray(p,'<f4'); m=len(p); T=(np.arange(K+1)/K).astype(f4)[None,:,None]; T2=T*T; T3=T2*T; w=(f4(-.5)*T3+T2-f4(.5)*T,f4(1.5)*T3-f4(2.5)*T2+f4(1),f4(-1.5)*T3+f4(2)*T2+f4(.5)*T,f4(.5)*T3-f4(.5)*T2); o=np.zeros(m)
    for a in range(0,m,400):
        i=np.arange(a,min(a+400,m)); q=sum(p[(i+d)%m][:,None]*w[d+1] for d in(-1,0,1,2)); assert q.dtype==f4; o[i]=np.sqrt((np.diff(q,axis=1).astype('f8')**2).sum(2)).sum(1)
    return o

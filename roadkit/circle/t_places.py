# t_places.py OUT km ... : camera places on the road middle, looking along the road ("r" after the number = looking back)
import sys,os; import numpy as np; os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); A=np.load('data/axis.npz'); P,y=A['P'].astype(float),A['ry'].astype(float); L=[]
for k,x in enumerate(sys.argv[2:]):
    b=x.endswith('r'); s=float(x.rstrip('r'))*1000; i=int(s); j=min(len(P)-1,i+12) if not b else max(0,i-12); d=np.array([P[j][0]-P[i][0],y[j]-y[i],P[j][1]-P[i][1]]); d/=np.linalg.norm(d); L.append('p%03d_%05d%s,%.3f,%.3f,%.3f,%.4f,%.4f,%.4f'%(k,i,'r' if b else '',P[i][0],y[i],P[i][1],*d))
open(sys.argv[1],'w').write('\n'.join(L)); print(len(L),'places')

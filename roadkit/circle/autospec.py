# autospec.py : first description of every section from the height scan; only where circle/spec_NAME.py does not exist yet
import sys,json,os; sys.path.insert(0,'circle'); from world import *; from sections import SECTIONS
J=json.load(open('data/lay.json')); 
for k,(a,b) in SECTIONS.items():
    f='circle/spec_%s.py'%k
    if os.path.exists(f): continue
    R=[(-1 if q[0]=='L' else 1,max(a,q[1]),min(b,q[2])) for q in J['rail'] if min(b,q[2])-max(a,q[1])>=14 and q[3]<-2.2]; W=[(-1 if q[0]=='L' else 1,max(a,q[1]),min(b,q[2])) for q in J['walk'] if min(b,q[2])-max(a,q[1])>=8]
    open(f,'w',encoding='utf-8',newline='\n').write('''# spec_%s.py : loop metres of this road.  RAILS measured from the height scan, not yet compared with Street View
OPEN_=[(%d,%d,-1,1.6),(%d,%d,1,1.6)]
BU=[]
EX=[]
VIL=[]
SIGNS=[]
RAILS=%r
def houses(): return {}
def yards(): pass
def things():
    h='C'; R=lambda a,b,d:edge(a,b,1,d); L=lambda a,b,d:edge(a,b,-1,d)
%s    lane_cracks(h,%d,%d,.5,.1)
'''%(k,a,b,a,b,R,''.join('    pave(%d,%d,%d,1.4)\n'%(x,y,g) for g,x,y in W),a,b))
    print(k,'rails',len(R),sum(q[2]-q[1] for q in R),'m walks',W)

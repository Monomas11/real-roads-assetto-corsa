# jnlist.py : every junction with a real street, roundabout and bus bay of the loop up to km 72.3 -> data/jnlist.json [[metre, kind, side]..], neighbours within 35 m joined
import sys,json; sys.path[:0]=['circle','scripts']; import numpy as np; from lowwalk import streets; from world import RING,proj; import lay
L=[(((a+b)/2),'street',g) for g,a,b in streets()]+[(float(proj(np.array([[x,z]]),1)[0][0]),'ring',1) for x,z,r in RING]+[((a+b)/2,'bus',g) for a,b,g,w in lay.BAY]
L=sorted(x for x in L if x[0]<72300); o=[]
for x in L:
    if o and x[0]-o[-1][0]<35: o[-1][1]+='+'+x[1]
    else: o.append([round(x[0]),x[1],x[2]])
json.dump(o,open('data/jnlist.json','w')); print(len(o)); print(' '.join('%.3f'%(x[0]/1000) for x in o))

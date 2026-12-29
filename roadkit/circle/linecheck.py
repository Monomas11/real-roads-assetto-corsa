# linecheck.py [paint.kn5] : how calm the painted lines are, read from the finished file.  Follows every line piece by piece: kinks (turn per metre beyond what the road itself does), scraps shorter than 0.7 m
import sys; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk
def main(p):
    T=[]
    for o,M,_ in walk(read(p,False).root):
        if o.type==2 and 'ROADLINES' in o.name: v=np.asarray(o.v)[:,:3].astype(float)@M[:3,:3]+M[3,:3]; T.append(v[np.asarray(o.i).reshape(-1,3)][:,:,[0,2]])
    if not T: print('no painted lines'); return
    q=np.vstack(T); E=np.stack([q[:,1]-q[:,0],q[:,2]-q[:,1],q[:,0]-q[:,2]],1); L=np.linalg.norm(E,axis=2); o=np.argsort(L,axis=1); r=np.arange(len(q)); d=E[r,o[:,1]]; ln=L[r,o[:,1]]; k=o[:,2]; C=(q[r,k]+q[r,(k+1)%3])/2; e=np.c_[d/np.maximum(ln,1e-9)[:,None],ln,L[r,o[:,0]]]; u=np.unique(np.round(C,2),axis=0,return_index=True)[1]; C,e=C[u],e[u]      # the long side of each triangle, the middle of its diagonal is the middle of the piece
    e=np.array(e); m=(e[:,3]<.2)&(e[:,2]>.15)&(e[:,2]>1.5*e[:,3]); C,e=C[m],e[m]; t=cKDTree(C); s,l,_=proj(C); i=np.clip(s.astype(int),2,n-4); h=XP[i+3]-XP[i-2]; rh=np.arctan2(h[:,1],h[:,0]); a=np.arctan2(e[:,1],e[:,0]); K=[]
    for x,y in t.query_pairs(1.15,output_type='ndarray'):
        d=C[y]-C[x]; L=np.hypot(*d)
        if L<.8 or abs(d@[-e[x,1],e[x,0]])>.12: continue      # pieces a metre apart on the same line
        f=lambda z:(z+np.pi/2)%np.pi-np.pi/2; K.append((s[x],l[x],abs(f(f(a[y]-a[x])-(((rh[y]-rh[x])+np.pi)%(2*np.pi)-np.pi)))/L))
    K=np.array(K); lon=K[abs(K[:,1])<6]; g=np.degrees(lon[:,2]); lk=t.query(C,k=2)[0][:,1]; sc=(e[:,2]<.7)&(lk>e[:,2]+.25); print(p,'line pieces',len(C),'| kink degrees per metre 90/99/99.9%%: %s'%np.percentile(g,[90,99,99.9]).round(2),'| over 4: %d'%(g>4).sum(),'| scraps %d'%sc.sum()); b=lon[g>4]; os.environ.get('LIST') and [print('   ',round(x[0],1),round(x[1],2),round(np.degrees(x[2]),1)) for x in b[np.argsort(b[:,0])]]; u,c=np.unique((b[:,0]/50).astype(int),return_counts=True); o=np.argsort(-c)[:30]; print('  most at km',[(round(u[x]*.05,2),int(c[x])) for x in o]); u,c=np.unique((s[sc]/50).astype(int),return_counts=True); o=np.argsort(-c)[:15]; print('  scraps at km',[(round(u[x]*.05,2),int(c[x])) for x in o])
for p in sys.argv[1:] or['out/track/circle_paint.kn5']: main(p)

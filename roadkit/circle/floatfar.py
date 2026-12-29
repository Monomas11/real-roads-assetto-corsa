# floatfar.py SEC .. : things and trees standing clearly above or below the real ground (height tiles); lists the worst places.  Cause to look for: g_() in things32.py gives an average height outside the loaded ground
import sys,os; sys.path[:0]=['circle','scripts']; from world import *; from kn5full import read,walk; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
for S in sys.argv[1:]:
    for w in('near','far','houses','trees','under','hills'):
        f='out/sec/%s/%s_%s.kn5'%(S,S,w); D=[]
        if not os.path.exists(f): continue
        for o,_,_ in walk(read(f,False).root):
            if o.type!=2 or not len(o.i): continue
            v=np.asarray(o.v)[:,:3].astype(float); t=np.asarray(o.i).reshape(-1,3).astype(int); u,k=np.unique(np.round(v,1),axis=0,return_inverse=True); e=k.ravel()[t]; g=cc(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(len(u),)*2))[1]; r=np.lexsort((u[:,1],g)); D.append(u[r][np.r_[True,np.diff(g[r])>0]])
        if not D: continue
        q=np.vstack(D); d,j=tr.query(q[:,[0,2]],workers=2); y=dem(w2d(q[:,[0,2]]))-Y0; e=q[:,1]-y; ok=np.isfinite(e); b=ok&((e<-12)|((e>12)&(d>60)&(w!='trees')&(w!='houses'))|((e>12)&(d>150)&(w=='trees')))
        print(S,w,'pieces',len(e),'middle %.1f'%np.median(e[ok]),'off by over 12 m:',int(b.sum()),[(int(j[i]),int(d[i]),round(e[i])) for i in np.where(b)[0][:4]])

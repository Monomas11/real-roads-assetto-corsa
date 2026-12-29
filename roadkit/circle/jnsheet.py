# jnsheet.py : close-up of every junction (44 m, main road left to right, side road upwards) with our edges -> survey/jN.png
import sys,json; sys.path.insert(0,'circle'); from world import *; from PIL import ImageDraw; from concurrent.futures import ProcessPoolExecutor
def cell(r):
    s,g=r['s'],r['side']; e=it(hi if g>0 else lo,s); c=at([s],[0.])[0]; i_=min(max(int(s),1),len(XP)-2); t=XP[i_+1]-XP[i_-1]; t/=np.linalg.norm(t); u=np.array(at([s],[g*1.])[0]-c); u/=np.linalg.norm(u); px=.17; k=np.arange(260)*px; X,Y=np.meshgrid(k-22.1,38-k); q=c+X[...,None]*t*g*-1+Y[...,None]*u; q=c+X[...,None]*t+Y[...,None]*u; V=photo(w2d(q.reshape(-1,2))).reshape(260,260,-1)[:,:,:3].astype(float); m=V.mean(); V=V*min(2.4,105/max(m,20)); F=fields(q.reshape(-1,2),1); A=F[0].reshape(260,260); G=F[1].reshape(260,260); ed=lambda Z:(np.abs(np.gradient((Z<0).astype(float))[0])+np.abs(np.gradient((Z<0).astype(float))[1]))>0; V[ed(A)]=(255,255,0); V[ed(G)&~ed(A)]=(255,120,0); im=Image.fromarray(np.clip(V,0,255).astype('u1')); d=ImageDraw.Draw(im); d.text((4,3),'%d%s %s'%(s,'LR'[g>0],(r['hw'] or '?')[:9]),fill=(255,255,255)); return np.asarray(im)
if __name__=='__main__':
    R=json.load(open('data/junctions.json')); 
    with ProcessPoolExecutor(7) as ex: C=list(ex.map(cell,R,chunksize=4))
    for k in range(0,len(C),30):
        o=np.zeros((5*264,6*264,3),'u1'); [o.__setitem__((slice(i//6*264,i//6*264+260),slice(i%6*264,i%6*264+260)),c) for i,c in enumerate(C[k:k+30])]; Image.fromarray(o).save('survey/j%d.png'%(k//30))
    print(len(C))

# demgrid.py : height tiles -> dem/G.npy (float32, 1 m, row = north, column = east, nan = no data) and dem/Go.npy (origin E,N)
import glob,re,sys,numpy as np; import concurrent.futures as cf
def one(p):
    e,n=map(int,re.findall(r'TM1_(\d+)_(\d+)',p)[0]); a=np.array(open(p).read().replace(';',' ').split(),dtype='f8').reshape(-1,3)
    g=np.full((1001,1001),np.nan,'f4'); j=np.round(a[:,0]-e*1000).astype(int); i=np.round(a[:,1]-n*1000).astype(int); g[i,j]=a[:,2]; return e,n,g
if __name__=='__main__':
    F=glob.glob('dem/TM1_*.txt'); t=np.array([list(map(int,re.findall(r'TM1_(\d+)_(\d+)',f)[0])) for f in F]); e0,n0=t.min(0); e1,n1=t.max(0)+1
    G=np.lib.format.open_memmap('dem/G.npy','w+','f4',(int(n1-n0)*1000+1,int(e1-e0)*1000+1)); G[:]=np.nan; bad=[]
    with cf.ProcessPoolExecutor(8) as ex:
        for e,n,g in ex.map(one,F):
            a,b=(n-n0)*1000,(e-e0)*1000; T=G[a:a+1001,b:b+1001]; m=np.isfinite(g); T[m]=g[m]; f=m[:1000,:1000].mean()
            if f<.98: bad.append((e,n,round(float(f),3)))
    G.flush(); np.save('dem/Go.npy',np.array([e0*1000,n0*1000])); print(G.shape,'origin',e0*1000,n0*1000,'tiles',len(F),'not full',bad)
    # height zero of the map: a little under the lowest point of the route, whole metres; stays the same once it is set
    import json; r=json.load(open('road.json',encoding='utf-8'))
    if r.get('y0') is None: q=np.load('data/route0.npy'); y=G[np.round(q[:,1]-n0*1000).astype(int),np.round(q[:,0]-e0*1000).astype(int)]; r['y0']=float(np.floor(np.nanmin(y))); json.dump(r,open('road.json','w',encoding='utf-8'),indent=1,ensure_ascii=False); print('height zero',r['y0'],'route from',np.nanmin(y),'to',np.nanmax(y))

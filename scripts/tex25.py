# the new plant pictures as DDS, small versions keep the leaf cover of the full picture (no solid blades, no vanishing leaves)
import sys,io,struct,os,numpy as np; sys.path.insert(0,'scripts'); from PIL import Image
def ddsc(A,cells,ref=.30):
    A=np.asarray(A).astype('f4'); h,w=A.shape[:2]; ny,nx=cells; a=A[...,3]/255; rgb=A[...,:3]; out=b''; hd=None; k=0; tgt=None
    while True:
        if k:
            r2=lambda x:(x[0::2,0::2]+x[1::2,0::2]+x[0::2,1::2]+x[1::2,1::2])/4
            if min(a.shape)>1: wt=a+.02; s=r2(wt); rgb=np.dstack([r2(rgb[...,q]*wt)/s for q in range(3)]); a=r2(a)
            else: rgb=rgb[:max(1,h>>k),:max(1,w>>k)]; a=a[:max(1,h>>k),:max(1,w>>k)]
        al=a
        H_,W_=a.shape; ch,cw=H_//ny,W_//nx
        if k==0: tgt=(a.reshape(ny,ch,nx,cw)>ref).mean((1,3)); al=np.clip((a-ref)*5+.5,0,1)
        elif min(ch,cw)>=8:       # leaf edges stay hard at every distance: the game draws half values as see-through leaves
            al=a.copy(); grow=min(1.45,1+.075*k)
            for i in range(ny):
                for j in range(nx):
                    b=a[i*ch:i*ch+ch,j*cw:j*cw+cw]; t=max(.16,np.quantile(b,1-min(.9,tgt[i,j]*grow))); al[i*ch:i*ch+ch,j*cw:j*cw+cw]=np.clip((b-t)*np.clip(.9/max(b.std(),.01),5,40)+.5,0,1)
        else: al=np.clip((a-.25)*6+.5,0,1)
        m=Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype('u1'),'RGBA')
        if min(m.size)<4: m=m.resize((max(4,m.size[0]),max(4,m.size[1])))
        b=io.BytesIO(); m.save(b,'DDS',pixel_format='DXT5'); q=b.getvalue(); hd=hd or q[:128]; out+=q[128:]; k+=1
        if w>>k==0 and h>>k==0: break
    H=bytearray(hd); struct.pack_into('<I',H,8,0x000A1007); struct.pack_into('<I',H,20,w*h); struct.pack_into('<I',H,28,k); struct.pack_into('<I',H,108,0x401008); return bytes(H)+out
N={'leaf':('leaf25',(4,8)),'b':('c25_b',(1,8)),'s':('c25_s',(1,4)),'u':('c25_u',(1,4)),'h':('c25_h',(1,4)),'v':('c25_v',(1,1)),'id':('leafid',(4,4))}
def get(k): return open('out/v25/%s.dds'%k,'rb').read()
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor; from knlib import dds
    L=np.load('scratchpad/leaf25.npy'); g=lambda r_,c:np.asarray(Image.fromarray(L[r_*1024:r_*1024+1024,c*1024:c*1024+1024]).resize((512,512),Image.BOX)); T=[(0,0),(0,1),(0,2),(0,3),(1,3),(1,0),(0,5),(0,6)]; np.save('scratchpad/leafid.npy',np.vstack([np.hstack([g(a+d,b) for a,b in T[q:q+4]]) for d in(0,2) for q in(0,4)]))
    def one(k): f,c=N[k]; b=ddsc(np.load('scratchpad/%s.npy'%f),c); open('out/v25/%s.dds'%k,'wb').write(b); return k,len(b)
    with ThreadPoolExecutor(5) as ex: print(list(ex.map(one,N)))
    u=Image.fromarray(np.load('scratchpad/c25_u.npy')).resize((2048,512),Image.BOX); open('out/v25/f.dds','wb').write(ddsc(np.asarray(u),(1,4))); open('out/v25/bark.dds','wb').write(dds(Image.fromarray(np.load('scratchpad/bark25.npy')),'DXT1'))

import io,struct,numpy as np
from PIL import Image
MIPS=[]; B={}
st=lambda s:struct.pack('<i',len(s))+s.encode()
def dds(im,fmt,cov=None):
    w,h=im.size; out=b''; k=0; hd=None
    while True:
        b=io.BytesIO(); m=im.resize((max(1,w>>k),max(1,h>>k)),Image.BOX) if k else im
        if cov: a=m.getchannel('A').point(lambda v,g=min(1.18**k,1.8):int(min(255,v*g))); m=m.copy(); m.putalpha(a); MIPS.append(np.asarray(m))
        m2=m
        if min(m.size)<4: m2=m.resize((max(4,m.size[0]),max(4,m.size[1])))
        m2.save(b,'DDS',pixel_format=fmt); r=b.getvalue(); hd=hd or r[:128]; out+=r[128:]; k+=1
        if w>>k==0 and h>>k==0: break
    H=bytearray(hd); struct.pack_into('<I',H,8,0x000A1007); struct.pack_into('<I',H,20,w*h//(2 if fmt=='DXT1' else 1)); struct.pack_into('<I',H,28,k); struct.pack_into('<I',H,108,0x401008); return bytes(H)+out
def add(grp,mat,pts,uvs,I,s,lod=0,fl=(1,1,0),smooth=None):
    pts=np.asarray(pts,float); I=np.asarray(I); t=pts[I]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-12
    if smooth is None: v=t.reshape(-1,3); nn=np.repeat(fn,3,0); u=np.asarray(uvs,float)[I].reshape(-1,2); I=np.arange(len(v)).reshape(-1,3)
    else: v,nn,u=pts,smooth,np.asarray(uvs,float)
    ax=np.cross(nn,[0,1,0]); l=np.linalg.norm(ax,axis=1); ax[l<1e-4]=[1,0,0]; ax/=np.linalg.norm(ax,axis=1)[:,None]
    V,F,_=B.setdefault((grp,int(s)//400,mat,lod,fl),([],[],[0])); o=B[(grp,int(s)//400,mat,lod,fl)][2]; V.append(np.c_[v,nn,u,ax]); F.append(I+o[0]); o[0]+=len(v)
def mat(nm,sh,bl,am,di,sp,ex,tx): 
    pr=(('ksAmbient',am),('ksDiffuse',di),('ksSpecular',sp),('ksSpecularEXP',ex),('ksEmissive',0),('ksAlphaRef',.3 if sh=='ksTree' else 0)); return st(nm)+st(sh)+struct.pack('<2bi',bl,1 if sh=='ksTree' else 0,1 if nm in('KT_DECAL',) else 0)+struct.pack('<i',6)+b''.join(st(a)+struct.pack('<10f',b,*[0]*9) for a,b in pr)+struct.pack('<i',1)+st('txDiffuse')+struct.pack('<i',0)+st(tx)

# Lossless-enough KN5 reader/writer: textures, materials and nodes stay as raw chunks
import struct,numpy as np
class N: pass
def read(path,want_tex=True):
    d=open(path,'rb').read(); p=[6]
    assert d[:6]==b'sc6969','not a plain kn5'
    def u(f): v=struct.unpack_from(f,d,p[0]); p[0]+=struct.calcsize(f); return v
    def s():
        n,=u('<i'); assert 0<=n<4096,'odd string'; v=d[p[0]:p[0]+n]; p[0]+=n; return v.decode('utf8','replace')
    k=N(); k.ver,=u('<i'); k.extra=u('<i')[0] if k.ver>5 else 0
    k.tex={}
    for _ in range(u('<i')[0]):
        a,=u('<i')
        if a==0: continue
        nm=s(); z,=u('<i'); k.tex[nm]=(a,d[p[0]:p[0]+z]); p[0]+=z
    k.mats=[]
    for _ in range(u('<i')[0]):
        b=p[0]; m=N(); m.name=s(); m.shader=s(); m.blend,m.atest=u('<2b')
        if k.ver>4: u('<i')
        m.props={}
        for _ in range(u('<i')[0]): q=s(); m.props[q]=u('<f')[0]; p[0]+=36
        m.samp={}
        for _ in range(u('<i')[0]): q=s(); u('<i'); m.samp[q]=s()
        m.raw=d[b:p[0]]; k.mats.append(m)
    def node():
        o=N(); o.type,=u('<i'); o.name=s(); c,=u('<i'); o.active,=u('<b'); o.ch=[]
        if o.type==1: o.m=np.array(u('<16f')).reshape(4,4)
        elif o.type in(2,3):
            b=p[0]; o.flags=u('<3b')
            if o.type==3:
                for _ in range(u('<i')[0]): s(); p[0]+=64
            vc,=u('<i'); st=44 if o.type==2 else 76
            o.v=np.frombuffer(d,'<f4',vc*st//4,p[0]).reshape(vc,-1); p[0]+=vc*st
            ic,=u('<i'); o.i=np.frombuffer(d,'<u2',ic,p[0]).reshape(-1,3); p[0]+=ic*2
            o.mat,o.layer=u('<2i'); o.lod=u('<2f')
            if o.type==2: o.sphere=u('<4f'); o.rend,=u('<b')
            else: o.rend=1
        else: raise Exception('node type %d'%o.type)
        o.ch=[node() for _ in range(c)]
        return o
    k.root=node(); return k
def walk(o,M=np.eye(4),path=()):
    M2=o.m@M if o.type==1 else M
    yield o,M2,path
    for c in o.ch: yield from walk(c,M2,path+(o.name,))

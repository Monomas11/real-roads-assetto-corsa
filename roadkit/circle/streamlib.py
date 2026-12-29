# streamlib.py : the parts of stream.py that run in several processes at once
import sys,os,re,struct,hashlib,functools; sys.path[:0]=['circle','scripts']; import numpy as np
from scipy.spatial import cKDTree; from kn5full import read,walk; from v33part import ser; from knlib import st
FAR=950.; NEAR=360.; STEP=250; ADJ={}
pname=lambda h:'near_%s.dds'%h[:12]
def picfile(tmp,h,by):      # every picture once, named after its content
    p=tmp+h+'.pic'
    if not os.path.exists(p):
        q='%s.%d'%(p,os.getpid()); open(q,'wb').write(by)
        try: os.replace(q,p)
        except OSError: os.remove(q)
@functools.lru_cache(None)
def line(ai):      # the driving line, one point per metre
    a=open(ai,'rb').read(); m=struct.unpack_from('<i',a,4)[0]; p=np.frombuffer(a,'<f4',m*5,16).reshape(m,5)[:,:3].astype(float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,[0,2]],axis=0).T))]; u=np.arange(0,s[-1],1.); q=np.c_[np.interp(u,s,p[:,0]),np.interp(u,s,p[:,2])]; z=np.load('data/line_all.npz') if os.path.exists('data/line_all.npz') else None; return cKDTree(q if z is None else q[z['part'][cKDTree(z['P'][:,[0,2]]).query(q)[1]]>=0])      # without the hidden ways (extra.py)
SHADE={**dict.fromkeys(('DET_BUSH','FF_BUSH','UG_SHRUB','FF_FLOOR','RE_PLANT','RE_COVER','T3_BARK','T3_CARDB','T3_CARDS'),.76),**dict.fromkeys(('T3_LEAF','DET_TREE','tree_spruce'),.86),**dict.fromkeys(('DET_TUFT','FD_WEED','BL_WEED'),.9)}      # the game bakes soft shade under trees only for what is there when it loads; shapes made later get less light from the sky instead (compared in the game, 24.12.2026)
def matraw(m,pn):      # the same material with new picture names and the settings of ADJ
    d=m.raw; p=0; I=lambda q:struct.unpack_from('<i',d,q)[0]; o=b''; l=I(0); p=4+l; l=I(p); p+=4+l; p+=2+4; o=d[:p]; c=I(p); o+=d[p:p+4]; p+=4
    for _ in range(c):
        l=I(p); nm=d[p+4:p+4+l].decode(); o+=d[p:p+4+l]; p+=4+l; v=ADJ.get(m.name,{}).get(nm); v=(v if v is not None else struct.unpack_from('<f',d,p)[0])*SHADE[m.name] if nm=='ksAmbient' and m.name in SHADE else v; o+=(struct.pack('<f',v) if v is not None else d[p:p+4])+d[p+4:p+40]; p+=40
    c=I(p); o+=d[p:p+4]; p+=4
    for _ in range(c): l=I(p); o+=d[p:p+4+l]; p+=4+l; o+=d[p:p+4]; p+=4; l=I(p); nm=d[p+4:p+4+l].decode('utf8','replace'); p+=4+l; o+=st(pn[nm])
    assert p==len(d),m.name; return o
def head(ver,tex,mats): return b'sc6969'+struct.pack('<i',ver)+(struct.pack('<i',0) if ver>5 else b'')+struct.pack('<i',len(tex))+b''.join(struct.pack('<i',a)+st(n_)+struct.pack('<i',len(b))+b for n_,(a,b) in tex)+struct.pack('<i',len(mats))+b''.join(mats)
root=lambda nm,c: struct.pack('<i',1)+st(nm)+struct.pack('<ib',c,1)+np.eye(4).astype('<f4').tobytes()
def whole(v):      # address of the file's first byte in memory
    while not isinstance(v,bytes): v=v.base
    return np.frombuffer(v,'u1').__array_interface__['data'][0]
def one(a_):      # one file, in a process of its own: for its shapes only their place in the file is noted, what stays is written as a normal model
    fi,f,DST,ADJ_,KEEP_,LINE=a_; tmp=DST+'extension/stream/'; ADJ.update(ADJ_); tr=line(LINE); k=read(f,True); b=os.path.basename(f); NM=re.compile('|'.join(re.escape(x[5:]).replace(r'\?','.*').replace(r'\*','.*') for x in KEEP_ if x[:5]=='mesh:') or '(?!)'); hs={}; pics={}; mats={}; rows=[]; n1=0; W0=None
    if not b.startswith('start_'):
        for o,M,_ in list(walk(k.root)):
            if o.type!=2 or not len(o.i) or o.name[0].isdigit() or o.name.startswith('AC_') or not o.rend or not 0<o.lod[1]<=FAR or k.mats[o.mat].name in KEEP_ or NM.fullmatch(o.name): continue
            if M is not None and np.abs(np.asarray(M,float)-np.eye(4)).max()>1e-5: continue
            v_=np.asarray(o.v,'<f4'); x=v_[:,[0,2]].astype(float); a,e=x.min(0),x.max(0); s=int(tr.query((a+e)/2)[1]); key=(0 if o.lod[1]<=NEAR else 1,s//STEP); m=k.mats[o.mat]; o.go=1
            if o.mat not in mats:
                pn={}
                for nm in m.samp.values():
                    if nm not in hs: ty,by=k.tex.get(nm) or next(v for q,v in k.tex.items() if q.lower()==nm.lower()); h=hashlib.md5(by).hexdigest(); hs[nm]=h; pics[h]=ty; picfile(tmp,h,by)
                    pn[nm]=hs[nm]
                mats[o.mat]=(m.name,matraw(m,{q:pname(h) for q,h in pn.items()}))
            sm=(v_[:,:3].min(0)+v_[:,:3].max(0))/2; W0=W0 or whole(o.v); p0=o.v.__array_interface__['data'][0]-W0; nv=len(v_); assert o.i.__array_interface__['data'][0]-W0==p0+nv*44+4
            rows.append((key,o.mat,nv,o.i.size,(1 if o.flags[0] else 0)|(2 if o.flags[2] else 0),*[float(z) for z in sm],float(np.linalg.norm(v_[:,:3]-sm,axis=1).max()),*o.lod,p0,nv*44+(o.i.size*2+3)//4*4,*a,*e)); n1+=len(o.v)*44+len(o.i)*6
    if not rows: os.link(f,DST+b); return fi,b,True,os.path.getsize(f),0,rows,mats,pics
    def cut(o): o.ch=[cut(c) for c in o.ch if not getattr(c,'go',0)]; return o
    cut(k.root); us=sorted({o.mat for o,_,_ in walk(k.root) if o.type==2})
    if not any(o.type==2 or o.name.startswith('AC_') for o,_,_ in walk(k.root)): return fi,b,False,0,n1,rows,mats,pics
    mi={a:i for i,a in enumerate(us)}
    for o,_,_ in walk(k.root):
        if o.type==2: o.mat=mi[o.mat]
    need={n_.lower() for a in us for n_ in k.mats[a].samp.values()}; open(DST+b,'wb').write(head(k.ver,[(n_,v) for n_,v in k.tex.items() if n_.lower() in need],[k.mats[a].raw for a in us])+ser(k.root)); read(DST+b,False); return fi,b,True,os.path.getsize(DST+b),n1,rows,mats,pics
def piece(a_):      # puts one piece together from the shapes of all files
    (r,c),R,tmp,FI=a_; nm='%s%03d.bin'%('nf'[r],c); off=0; H=[]
    for x in R: H.append('%d,%d,%d,%d,%.2f,%.2f,%.2f,%.2f,%g,%g,%d\n'%(*x[1:11],off)); off+=x[12]
    H=''.join(H).encode(); H=('STRM,%d,%d\n'%(len(R),len(H))).encode()+H      # first line: mark, meshes, length of the list; then a line per mesh: material, corners, indices, flags (1 shadow, 2 transparent), centre, radius, seen from, seen to, place of its data
    F={}
    with open(tmp+nm,'wb',1<<22) as o:
        o.write(H)
        for x in R:
            if x[0] not in F: F[x[0]]=open(FI[x[0]],'rb')
            q=F[x[0]]; q.seek(x[11]); y=q.read(x[2]*44); n_=struct.unpack('<i',q.read(4))[0]; assert n_==x[3] and len(y)==x[2]*44; y+=q.read(n_*2); o.write(y+bytes(x[12]-len(y)))      # corners, then indices, filled up to 4 bytes
    [q.close() for q in F.values()]; B=np.array([x[13:17] for x in R]); return nm,*B[:,:2].min(0),*B[:,2:].max(0),max(x[10] for x in R),os.path.getsize(tmp+nm)/1e6

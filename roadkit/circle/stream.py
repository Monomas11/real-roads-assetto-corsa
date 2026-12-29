# stream.py [SRC DST] : splits a finished track so that the game keeps only what is near the car in graphics memory.  Nothing is thinned out.
# Always loaded (normal models): everything drivable or solid (names that begin with a digit), start places, far things (seen from over 950 m), glass that glows at night, and one file with all materials and pictures of the pieces.
# Read near the camera by extension/stream.lua and removed behind it: the shapes of the rest, in pieces of 250 m, in two rings (extension/stream/*.bin).
# The game never gives back the memory of track files loaded by a script (measured 24.12.2026: loadKN5Async + dispose), so the script creates the meshes itself (createMesh + dispose gives the memory back).
import sys,os,glob,re,struct,time,shutil,collections; sys.path[:0]=['circle','scripts']; import numpy as np; from streamlib import *
from concurrent.futures import ProcessPoolExecutor
def nearnight(c):      # the settings that change at dusk, once more for the parts near the car (their materials have their own names and less light from the sky)
    o=[]; n=1+max(int(x) for x in re.findall(r'\[MATERIAL_ADJUSTMENT_(\d+)\]',c))
    for b in re.split(r'\n(?=\[|; ---)',c):
        if not b.startswith('[MATERIAL_ADJUSTMENT') or 'CONDITION=PLANTS_DARK' not in b: continue
        for m in re.search(r'^MATERIALS\s*=\s*(.*)$',b,re.M)[1].split(','):
            m=m.strip()
            if m not in SHADE: continue
            v=dict(re.findall(r'^(VALUE_\d+(?:_OFF)?)\s*=\s*(\S+)',b,re.M)); o.append('[MATERIAL_ADJUSTMENT_%d]\nACTIVE=1\nMATERIALS=near_%s\nKEY_0=ksAmbient\nVALUE_0=%.4f\nVALUE_0_OFF=%.4f\nKEY_1=ksDiffuse\nVALUE_1=%s\nVALUE_1_OFF=%s\nCONDITION=PLANTS_DARK\n'%(n,m,float(v['VALUE_0'])*SHADE[m],float(v['VALUE_0_OFF'])*SHADE[m],v['VALUE_1'],v['VALUE_1_OFF'])); n+=1
    return '\n\n; --- plants near the car at dusk\n'+'\n'.join(o)
def main():
    SRC=(sys.argv[1] if len(sys.argv)>1 else 'out/track').rstrip('/')+'/'; DST=(sys.argv[2] if len(sys.argv)>2 else 'out/stream/track').rstrip('/')+'/'; W=int(os.environ.get('WORK','6')); t0=time.time(); tmp=DST+'extension/stream/'
    os.makedirs(tmp,exist_ok=True); [os.remove(f) for f in glob.glob(DST+'*.kn5')+glob.glob(tmp+'*')]; AI=sorted(glob.glob(SRC+'*/ai/fast_lane.ai'))[0]; tr=line(AI)
    cfg=open(SRC+'extension/ext_config.ini',encoding='utf-8').read().replace('\r',''); ADJ={}; KEEP=set()      # settings of the graphics patch by material: plain numbers are written into the piece itself, glowing ones stay in the normal models
    for b in re.split(r'\n(?=\[)',cfg):
        m=re.search(r'^MESHES\s*=\s*(.*)$',b,re.M)
        if m: KEEP|={'mesh:'+x.strip() for x in m[1].split(',')}      # meshes that the settings call by name stay in the normal models
        m=re.search(r'^MATERIALS\s*=\s*(.*)$',b,re.M)
        if not m: continue
        names=[x.strip() for x in m[1].split(',')]; kv=dict(re.findall(r'^KEY_(\d+)\s*=\s*(\S+)',b,re.M)); va=dict(re.findall(r'^VALUE_(\d+)\s*=\s*(\S+)',b,re.M)); va.update(re.findall(r'^VALUE_(\d+)_OFF\s*=\s*(\S+)',b,re.M)) if 'PLANTS_DARK' in b else 0
        if b.startswith('[LIGHT_SERIES') or 'ksEmissive' in kv.values(): KEEP|=set(names)
        elif b.startswith('[MATERIAL_ADJUSTMENT'): [ADJ.setdefault(n_,{}).update({kv[i]:float(va[i]) for i in kv}) for n_ in names]
    print('settings written into pieces for',len(ADJ),'materials, kept in the normal models:',sorted(x for x in KEEP if x[:5]!='mesh:'),'and',sum(x[:5]=='mesh:' for x in KEEP),'meshes by name')
    PIC={}; MATS={}; ML=[]; USED=collections.Counter(); PC=collections.defaultdict(list); tot=collections.Counter(); kept=[]; files=sorted(glob.glob(SRC+'*.kn5'))
    def own(r,nm):      # the script finds materials by name: every different material needs its own name
        USED[nm]+=1; return r if USED[nm]==1 else st('%s_v%d'%(nm,USED[nm]))+r[4+len(nm.encode('utf8')):]
    with ProcessPoolExecutor(W) as ex:
        for fi,b,k_,z,n1,rows,mats,pics in ex.map(one,[(i,f,DST,ADJ,KEEP,AI) for i,f in enumerate(files)]):
            PIC.update(pics); loc={}; tot['base']+=z; tot['mesh']+=len(rows); k_ and kept.append(b)
            for q,(nm,r) in mats.items():
                if nm in SHADE: r=st('near_'+nm)+r[4+len(nm.encode('utf8')):]; nm='near_'+nm      # own name, otherwise the settings file puts the old brightness back
                loc[q]=MATS.setdefault(r,len(MATS)); len(ML)<len(MATS) and ML.append(own(r,nm))
            for x in rows: PC[x[0]].append((fi,loc[x[1]]+1,*x[2:]))
        L=list(ex.map(piece,[(q,R,tmp,files) for q,R in sorted(PC.items())]))
    # the lists models_*.ini stay byte for byte those of the full track, otherwise a server with the full track throws the driver out: the material store takes the name of a file that is gone completely, the other gone ones are empty models
    lists=[re.findall(r'^FILE=(.+?)\s*$',open(m,encoding='utf-8').read(),re.M) for m in glob.glob(SRC+'models_*.ini')]; gone=[x for x in lists[0] if x not in kept and all(x in l for l in lists)]; STORE=gone[0]
    for x in {y for l in lists for y in l}-set(kept)-{STORE}: open(DST+x,'wb').write(head(5,[],[])+root(x,0))
    # picture store: every material once on a tiny hidden triangle, so that all pictures are really used by a mesh
    v=np.zeros((3,11),'f4'); v[1,0]=v[2,2]=.01; v[:,4]=1; v[:,1]=-900
    with open(DST+STORE,'wb') as o:
        o.write(head(5,[(pname(h),(ty,open(tmp+h+'.pic','rb').read())) for h,ty in sorted(PIC.items())],ML)+root('near_materials',len(ML)))
        for i in range(len(ML)): o.write(struct.pack('<i',2)+st('STREAMMAT_%d'%i)+struct.pack('<ib',0,1)+struct.pack('<3b',0,1,0)+struct.pack('<i',3)+v.tobytes()+struct.pack('<i',3)+np.array([0,1,2],'<u2').tobytes()+struct.pack('<2i2f4fb',i,0,0,1.,0,-900,0,.02,1))
    read(DST+STORE,False); [os.remove(f) for f in glob.glob(tmp+'*.pic')+glob.glob(tmp+'*.tmp')]
    for r,_,fs in os.walk(SRC):
        for x in fs:
            if not x.endswith('.kn5') and not(r.rstrip('/')==SRC.rstrip('/') and x.startswith('models_')): q=os.path.join(DST,os.path.relpath(os.path.join(r,x),SRC)); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copyfile(os.path.join(r,x),q)
    for m in glob.glob(SRC+'models_*.ini'): shutil.copyfile(m,DST+os.path.basename(m))
    NAMES=[]
    for r in ML: l_=struct.unpack_from('<i',r)[0]; NAMES.append(r[4:4+l_].decode())
    assert len(set(NAMES))==len(NAMES)
    lua=open('circle/stream.lua',encoding='utf-8').read().replace('--MATERIALS--',', '.join("'%s'"%x for x in NAMES)).replace('--PIECES--',',\n'.join("  {'%s',%.0f,%.0f,%.0f,%.0f,%.0f}"%a[:6] for a in L)); open(DST+'extension/stream.lua','w',encoding='utf-8',newline='\n').write(lua)
    c=re.sub(r'\n; --- parts near the car.*\Z','',cfg.rstrip()); c=re.sub(r'^\w+_MATERIALS\s*=.*$',lambda m:m[0]+''.join(', near_'+x for x in SHADE if re.search(r'[=,]\s*%s\s*(,|$)'%re.escape(x),m[0])),c,flags=re.M); c+=nearnight(c); n_=1+max([int(x) for x in re.findall(r'\[SCRIPT_(\d+)\]',c)] or [-1]); open(DST+'extension/ext_config.ini','w',encoding='utf-8').write(c+'\n\n; --- parts near the car are loaded while driving, parts far behind it are taken away\n[SCRIPT_%d]\nACTIVE=1\nSCRIPT=stream.lua\n'%n_)
    g=np.array([a[1:7] for a in L]); w=[sum(x[5] for x in g if np.hypot(max(x[0]-p[0],0,p[0]-x[2]),max(x[1]-p[1],0,p[1]-x[3]))<x[4]+300) for p in tr.data[::200]]
    print('materials and pictures in',STORE,'| empty models',len(gone)-1,'|','always loaded %.2f GB in %d files | pieces %d, %.2f GB, %d meshes | pictures %.2f GB, %d materials | near the car at once: middle %.0f MB, most %.0f MB at km %.1f | %.0fs'%(tot['base']/1e9,len(kept),len(L),sum(a[6] for a in L)/1e3,tot['mesh'],os.path.getsize(DST+STORE)/1e9,len(ML),np.median(w),max(w),np.argmax(w)*.2,time.time()-t0))
if __name__=='__main__': main()

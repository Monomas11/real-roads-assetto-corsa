# getkit.py [ZIP] : gets the building kit (materials, plant pictures, sounds) from the Releases page of this repository, checks it and puts it into buildkit/.  No sign-in needed.  Safe to run again
import sys,os,json,struct,hashlib,zipfile,urllib.request,subprocess,shutil
URL='https://github.com/Monomas11/real-roads-assetto-corsa/releases/download/kit-1/building_kit_1.zip'; SHA='1ec8fc5e9498c8cf73e718270e24a519b1c9345138d5145f22a8a0cbf26a875b'
REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/'); D=REPO+'/buildkit/'; Z=sys.argv[1] if len(sys.argv)>1 else D+'building_kit_1.zip'; os.makedirs(D+'materials',exist_ok=True)
def sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
if not(os.path.exists(Z) and sha(Z)==SHA):
    if len(sys.argv)>1: sys.exit('not the right file: '+Z)
    print('downloading the building kit ..',flush=True)
    with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'getkit'}),timeout=120) as r,open(Z+'.part','wb') as o:
        n=int(r.headers.get('Content-Length',0)); d=0; k=0
        while b:=r.read(1<<20):
            o.write(b); d+=len(b)
            if n and d*10//n>k: k=d*10//n; print('%d %%'%(k*10),flush=True)
    if sha(Z+'.part')!=SHA: os.remove(Z+'.part'); sys.exit('the download is damaged, run again')
    os.replace(Z+'.part',Z)
z=zipfile.ZipFile(Z); L=json.loads(z.read('kit.json')); s=lambda t:struct.pack('<i',len(t.encode()))+t.encode(); pic={}
for f,e in L.items():      # every picture lies in the zip once; here the material files are put together again
    b=b'sc6969'+struct.pack('<i',e['ver'])+(struct.pack('<i',e['extra']) if e['ver']>5 else b'')+struct.pack('<i',len(e['tex']))
    for a,nm,h in e['tex']:
        if h not in pic: pic[h]=z.read('pictures/'+h+'.dds')
        b+=struct.pack('<i',a)+s(nm)+struct.pack('<i',len(pic[h]))+pic[h]
    b+=z.read('materials/'+f+'.bin')
    if hashlib.sha256(b).hexdigest()!=e['sha']: sys.exit('damaged: '+f)
    with open(D+'materials/'+f,'wb') as o: o.write(b)
for i in z.infolist():
    if i.filename.startswith('sounds/') or i.filename in('v33_ground_look.pkl','LICENCE.txt'): z.extract(i,D)
dll=D+'rr4.dll'      # the small preview renderer, built from scripts/rr.c; a ready one for Windows is in the kit
if not os.path.exists(dll):
    g=shutil.which('gcc')
    if not(g and subprocess.run([g,'-O3','-fopenmp','-shared','-static','-o',dll,REPO+'/scripts/rr.c'],capture_output=True).returncode==0): z.extract('rr4.dll',D)
if not os.path.exists(REPO+'/local.json'): shutil.copyfile(REPO+'/local.example.json',REPO+'/local.json')
print('building kit ready:',len(L),'material files,',len(pic),'pictures')

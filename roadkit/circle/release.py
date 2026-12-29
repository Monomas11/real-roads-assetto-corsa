# release.py : the zip to share -> out/zip/ : the track, the server pack, credits and a guide.  Stops if game cars, backups or private words are inside.  After final.sh and stream.py
import json,os,sys,subprocess,shutil,zipfile,glob,re,time
W='(?i)'+'|'.join([re.escape(x) for x in json.load(open('local.json')).get('private',[])]+[r'users[/\\]\w+',r'76561\d{12}'])      # own words that must not be shared: list "private" in local.json
ROAD=json.load(open('road.json',encoding='utf-8')); K=ROAD['version']; S='out/stream/track'; N=ROAD['track']; R=os.environ.get('RELEASE','out/zip').rstrip('/')+'/'; Z=R+'%s_%s.zip'%(N,K); G='out/release/'+K+'/'; t0=time.time()
os.makedirs(R,exist_ok=True); shutil.rmtree(G,ignore_errors=True); fs=[]      # G holds only links to the files, no second copy
for a,b in((S,'content/tracks/'+N),('out/server/pack','server_pack')):
    for r,_,f in os.walk(a):
        for x in f: p=os.path.join(r,x); q=os.path.join(G+b,os.path.relpath(p,a)); os.makedirs(os.path.dirname(q),exist_ok=True); os.link(p,q); fs.append(q)
shutil.copyfile('circle/CREDITS.txt',G+'CREDITS.txt'); open(G+'READ ME.txt','w',encoding='utf-8',newline='\r\n').write('''%s %s for Assetto Corsa
%s

INSTALL
1. Remove an older version of the track first (folder content/tracks/%s).
2. Drag this zip into Content Manager and install it, or copy the folder "content" into your assettocorsa folder.
3. You need Custom Shaders Patch 0.2.11 or newer (older ones can crash when teleporting).
4. Pick the track "%s". Starts: %s.

TRAFFIC
The track holds the lanes and speeds for the Traffic modes of Content Manager. About 20 cars feels right for a road like this. Traffic cars are not in this zip.

ONLINE
Everybody on a server needs this same version. Teleport: chat window, light bulb button. To run a server for up to 24 players see server_pack/%s/README.txt.

Free, not for commercial use. Sources and licences: CREDITS.txt.
'''%(ROAD['title'],K,ROAD['about'],N,ROAD['title'],', '.join(x['name'] for x in ROAD['starts']),N))
bad=[q for q in fs if re.search(r'cars?\.kn5|\.(bak|tmp|py|log|psd|blend)$|crash',q,re.I)]; assert not bad,bad
for q in fs:
    if q.endswith(('.ini','.lua','.json','.txt','.bat')): w=re.findall(W,open(q,encoding='utf-8',errors='replace').read()); assert not w,(q,len(w))
os.path.exists(Z) and os.remove(Z); z7='C:/Program Files/7-Zip/7z.exe'; r=subprocess.run([z7,'a','-tzip','-mx=3','-mmt=12','-bso0','-bsp0',os.path.abspath(Z),'*'],cwd=G); assert r.returncode==0
L=zipfile.ZipFile(Z).infolist(); assert sum(not i.is_dir() for i in L)==len(fs)+2; shutil.rmtree(G); print(K,'files',len(fs)+2,'unpacked GB %.1f zip GB %.1f'%(sum(i.file_size for i in L)/1e9,os.path.getsize(Z)/1e9),'%.0fs'%(time.time()-t0))

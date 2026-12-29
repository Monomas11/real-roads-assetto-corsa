# install.py [SRC] : copies out/stream/track into the game as its own track (name: "track" in road.json).  Refuses while the game runs.  Touches no other track
import json,os,shutil,filecmp,subprocess,sys; T=json.load(open('local.json'))['ac']+'/content/tracks/'; S=(sys.argv[1].rstrip('/') if len(sys.argv)>1 else 'out/stream/track')+'/'; ROAD=json.load(open('road.json',encoding='utf-8')); D=T+ROAD['track']+'/'; other=lambda:sorted((x,os.path.getmtime(T+x)) for x in os.listdir(T) if x!=ROAD['track'])
if 'acs.exe' in subprocess.run(['tasklist'],capture_output=True,text=True).stdout.lower(): sys.exit('the game is running, nothing copied')
sig=lambda p:sorted((os.path.relpath(os.path.join(r,f),p),os.path.getsize(os.path.join(r,f)),os.path.getmtime(os.path.join(r,f))) for r,_,fs in os.walk(p) for f in fs); v=other(); new=not os.path.exists(D); k=0
for r,_,fs in os.walk(S):
    for f in fs:
        a=os.path.join(r,f); b=D+os.path.relpath(a,S); os.makedirs(os.path.dirname(b),exist_ok=True)
        if os.path.exists(b) and (os.path.samefile(a,b) or not f.endswith('.bin') and os.path.getsize(a)==os.path.getsize(b) and filecmp.cmp(a,b,False)): continue      # the pieces always share their space with the build folder
        os.path.exists(b) and os.remove(b); os.link(a,b) if f.endswith('.bin') else shutil.copyfile(a,b); assert filecmp.cmp(a,b,False),b; k+=1
import re
old=[q for q in (os.path.join(r,f) for r,_,fs in os.walk(D) for f in fs) if not os.path.exists(S+os.path.relpath(q,D))]; [os.remove(q) for q in old if q.endswith(('.kn5','.bin'))]; print('files of an older build removed',len(old))
miss=[f for l in[x['id'] for x in ROAD['starts']] for f in re.findall(r'FILE=(\S+)',open(D+'models_%s.ini'%l).read()) if not os.path.exists(D+f)]
print('new track' if new else 'updated','files copied',k,'GB %.2f'%(sum(x[1] for x in sig(D))/1e9),'missing',miss,'| other tracks untouched:',other()==v)

# share.py : gives what was learned on a road back to everybody.  Nothing is sent by this tool; the person sends it.
#   new "short title"        makes lessons/DATE_title.md to fill in
#   tools ../road_NAME       lists shared tools that were changed in that road folder (candidates for everybody)
#   check [--strict] FILE .. finds private data, game files and risky code before anything becomes public
#   link lessons/FILE.md     checks the lesson and prints a link that opens it on GitHub, filled in; the person reads it and presses the button
import sys,os,re,json,datetime,filecmp,getpass,subprocess,urllib.parse,unicodedata
PAGE='https://github.com/Monomas11/real-roads-assetto-corsa'; REPO=os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\','/')
OKNAME=re.compile(r'(?i)(noreply@anthropic\.com|users\.noreply\.github\.com)')
BAD=[('e-mail address',r'(?<![\w.+-])[A-Za-z0-9][\w.+-]*@(?!np\.)(?:[\w-]+\.)+(?!(?:astype|reshape|transpose|dot|sum|copy|real|vertex|sample|normal|position)\b)[a-z]{2,}(?![\w(\[])'),('path with a user name',r'(?i)(?:[a-z]:)?[\\/]+(?:users|home)[\\/]+(?!name\b|you\b|user\b|<)[\w.-]+'),('Steam id',r'\b7656119\d{10}\b'),('internet address of a computer',r'(?<![\d.])(?!127\.0\.0\.1|0\.0\.0\.0)(?:\d{1,3}\.){3}\d{1,3}(?![\d.])'),
 ('key or token',r'gh[pousr]_\w{20,}|github_pat_\w{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY'),('password',r'(?i)\bpassword\s*(?:=\s*|"\s*:\s*")(?!change_me|\W|$)\S+')]
RISK=[('runs text as a program',r'\b(?:exec|eval)\s*\('),('hidden code',r'(?i)b64decode|frombase64|encodedcommand|\\x[0-9a-f]{2}(?:\\x[0-9a-f]{2}){12}'),('starts programs',r'subprocess|os\.system|Start-Process|Invoke-Expression|\biex\b'),('deletes files',r'rmtree|Remove-Item|rm -rf|os\.remove'),('sends data',r'(?i)\.post\(|method=.POST|--data|Invoke-WebRequest'),('changes how Claude behaves',r'(?i)ignore (?:all|the|previous)|without (?:asking|telling)|do not tell')]
GAME=('.kn5','.exe','.dll','.zip','.7z','.rar','.acd','.wav','.bank','.fbx'); TEXT=('.py','.md','.txt','.sh','.ps1','.lua','.ini','.json','.yml','.yaml','.c','.csv','')
def own():      # words of this computer that must never appear
    W=[getpass.getuser()]
    for p in(REPO+'/local.json',):
        if os.path.exists(p): W+=json.load(open(p,encoding='utf-8')).get('private',[])
    for k in('user.name','user.email'):
        try: W.append(subprocess.run(['git','-C',REPO,'config',k],capture_output=True,text=True).stdout.strip())
        except OSError: pass
    return {w for w in W if len(w)>3 and w.lower() not in('user','runner','admin','root','monomas11')}
def check(files,strict=False):
    stop=look=0; words=own()
    for f in files:
        if not os.path.isfile(f): continue
        e=os.path.splitext(f)[1].lower(); n=os.path.getsize(f)
        if e in GAME or n>2_000_000: print('STOP',f,'game, program or big file (%.1f MB): does not belong here'%(n/1e6)); stop+=1; continue
        if e not in TEXT: print('LOOK',f,'not a text file, look at it by hand'); look+=1; continue
        t=open(f,encoding='utf-8',errors='replace').read()
        for i,l in enumerate(t.split('\n'),1):
            for w,r in BAD:
                m=re.search(r,l)
                if m and not OKNAME.search(m[0]) and not(w.startswith('internet') and any(int(x)>255 for x in m[0].split('.'))): print('STOP %s:%d %s'%(f,i,w)); stop+=1      # the found text itself is not printed
            for w in words:
                if re.search(r'(?<!\w)'+re.escape(w)+r'(?!\w)',l,re.I): print('STOP %s:%d a private word of this computer'%(f,i)); stop+=1
            if any(unicodedata.category(c)=='Cf' and c!='\ufeff' for c in l): print('STOP %s:%d invisible characters'%(f,i)); stop+=1
            if strict or e!='.md':
                for w,r in RISK:
                    if re.search(r,l): print('LOOK %s:%d %s'%(f,i,w)); look+=1
            if strict:
                for h in re.findall(r'https?://([\w.-]+)',l): print('LOOK %s:%d goes to %s'%(f,i,h)); look+=1
    print('checked',len(files),'files | STOP',stop,'| LOOK',look); return stop
def new(title):
    s=re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',title).encode('ascii','ignore').decode().lower()).strip('-')[:50] or 'lesson'; p=REPO+'/lessons/%s_%s.md'%(datetime.date.today(),s); assert not os.path.exists(p),p+' exists'
    t=open(REPO+'/lessons/TEMPLATE.md',encoding='utf-8').read(); open(p,'w',encoding='utf-8',newline='\n').write(t.replace('TITLE',title,1)); print(p)
def tools(road):
    n=0
    for a,b in((REPO+'/roadkit/circle',road+'/circle'),(REPO+'/scripts',road+'/scripts')):
        for f in sorted(os.listdir(a)):
            if os.path.isfile(a+'/'+f) and os.path.isfile(b+'/'+f) and not filecmp.cmp(a+'/'+f,b+'/'+f,False) and open(a+'/'+f,'rb').read().replace(b'\r',b'')!=open(b+'/'+f,'rb').read().replace(b'\r',b''): n+=1; print('changed:',b+'/'+f)
    print(n,'shared tools changed'+('. Which of these changes help on every road? Only those go back' if n else ''))
def link(f):
    if check([f]): sys.exit('not ready: take the marked lines out first')
    t=open(f,encoding='utf-8').read(); assert '...' not in t,'the lesson still has empty places (...)'; m=re.search(r'^# (.+)',t,re.M); u=PAGE+'/issues/new?'+urllib.parse.urlencode(dict(title='Lesson: '+m[1],body=t))
    if len(u)>7500: sys.exit('too long for a link: shorten it, or open %s/issues/new and paste the file'%PAGE)
    print(u)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); A=sys.argv[1:]; c=A[0] if A else ''
    if c=='new' and len(A)==2: new(A[1])
    elif c=='tools' and len(A)==2: tools(A[1].rstrip('/\\'))
    elif c=='link' and len(A)==2: link(A[1])
    elif c=='check': sys.exit(1 if check([a for a in A[1:] if a!='--strict'],'--strict' in A) else 0)
    else: print(*[l[2:].rstrip() for l in open(__file__,encoding='utf-8').readlines()[:5]],sep='\n')

# roadcheck.py NAME : checks circle/roads_NAME.py and lists what is still untraced
import sys; sys.path[:0]=['circle','scripts']; from world import *; from sections import SECTIONS; import re
N=sys.argv[1]; s0,s1=SECTIONS[N]; v=RD.ALL.get(N); v or sys.exit('circle/roads_%s.py does not exist: nothing traced in this section'%N); bad=0
def b(*a): global bad; bad+=1; print('PROBLEM',*a)
for k,sg in(('EDGE_L',-1),('EDGE_R',1)):
    q=np.array(sorted(v[k]),float)
    if len(q)<2: b(k,'empty'); continue
    if (q[:,1]*sg<=-1.5).any() or (abs(q[:,1])>9).any(): b(k,'odd values',q[(q[:,1]*sg<=-1.5)|(abs(q[:,1])>9)][:5].tolist())
    if q[0,0]>s0+1 or q[-1,0]<s1-1: b(k,'must cover',s0,s1,'is',q[0,0],q[-1,0])
    if (np.diff(q[:,0])<=0).any(): b(k,'same metre twice',q[1:][np.diff(q[:,0])<=0][:5].tolist())
    g=np.diff(q[:,0]); 
    if g.max()>60: b(k,'gap of',g.max(),'m after',q[g.argmax(),0])
    j=abs(np.diff(q[:,1]))/np.maximum(g,.5); 
    if (j>.5).any(): print('  look:',k,'jumps at',q[1:][j>.5][:12,0].tolist())
for k in('SIDE','AREA','LINES','TONE'): print(k,len(v[k]))
for e in v['SIDE']:
    p=slp(e[0]); s,l,d=proj(p[:1]); a=max(-float(it(lo,s)[0]),float(it(hi,s)[0]))
    if d[0]>a+3: print('  look: SIDE starting',e[0][0],'begins %.1f m from the road middle (fine only if it leaves another side road)'%d[0])
for a,c,k in v['TONE']:
    if k not in('dark','mid','normal','light','pale') or c<=a: b('TONE',a,c,k)
for k,p in v['AREA']:
    if k not in('asph','grav') or len(p)<3: b('AREA',k,p)
for k,p,w in v['LINES']:
    if not re.match(r'solid$|dash [\d.]+ [\d.]+$',k) or len(p)<2: b('LINES',k,p)
exec(compile(open('circle/lines_%s.py'%N,encoding='utf-8').read(),'l','exec')) if os.path.exists('circle/lines_%s.py'%N) else None; compile(open('circle/spec_%s.py'%N,encoding='utf-8').read(),'spec','exec'); print('problems',bad)

# rails.py : guardrails of a section (RAILS in the spec: side, from, to[, distance from the edge]) with the v33 rail -> out/sec/NAME/NAME_rails.kn5
import sys,pickle; sys.path.insert(0,'circle'); from shim import *; use=xuse; exec(open('circle/spec_%s.py'%NAME,encoding='utf-8').read(),globals()); _s=open('scripts/xrail.py',encoding='utf-8').read(); G_=globals()
exec(_s[_s.index('from xdl import *'):_s.index('RL=[')].replace('scratchpad/railtpl.pkl','data/railtpl.pkl'),G_); RL=RAILS; [rail(*x) for x in RL]
exec(_s[_s.index('def posts('):_s.index('posts(-1,5259')],G_); [posts(*x[:-1],dict(pipe=pipe,wood=wood,beam=beam)[x[-1]]) for x in G_.get('POSTS',[])]
exec(_s[_s.index('for C,H in PH:'):_s.index("write(K,")],G_); write(K,OUT+NAME+'_rails.kn5',NAME+'_rails')

# roads.py : reads circle/roads_NAME.py, the exact road data of the sections traced on the aerial photo and checked in Street View.  Format: survey/HOWTO_ROADS.md
import glob,os
KEYS=('EDGE_L','EDGE_R','LINES','SIDE','AREA','OSM_OFF','TONE','LINE_L','LINE_R'); ALL={}
for _f in sorted(glob.glob('circle/roads_c*.py')):
    if os.environ.get('ONLY') and os.path.basename(_f)[6:-3] not in os.environ['ONLY'].split(','): continue      # while tracing: ONLY=NAME
    _d={}; exec(compile(open(_f,encoding='utf-8').read(),_f,'exec'),_d); ALL[os.path.basename(_f)[6:-3]]={k:list(_d.get(k,[])) for k in KEYS}
def get(k): return [x for v in ALL.values() for x in v[k]]
def done(): return list(ALL)

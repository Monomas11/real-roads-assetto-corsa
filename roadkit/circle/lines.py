# lines.py : road lines corrected after Street View; build.py uses them over what the aerial photo shows
C=[]; E=[]

# every section keeps its own corrections in circle/lines_NAME.py (same two lists)
import glob
for _f in sorted(glob.glob('circle/lines_c*.py')): _d={}; exec(open(_f,encoding='utf-8').read(),_d); C+=_d.get('C',[]); E+=_d.get('E',[])

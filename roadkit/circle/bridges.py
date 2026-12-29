# bridges.py : what stands along the edges of each bridge of the loop, compared with Street View.  Used by build.py
# BT[(first metre of the bridge, side)] = dict(w=width of the concrete strip beyond the asphalt edge, h=height of it over the asphalt, flat=[(from,to)] no kerb and no railing there (side road mouths),
#   inn=[(s,l)..] inner edge of the pavement where the lanes widen on the bridge (w still counts from the normal asphalt edge),
#   rail=[(from,to,metres from the asphalt edge,kind)], own=True: the pavement on top belongs to the section, here only its outer face is made)
# kind: 'bars' steel railing with upright bars, 'pipe' two plain rails, 'beam' guardrail plank on posts.   Not listed: strip .35 m wide, two plain rails
E=1e9
BT={}
def spec(a,g): return dict(dict(w=.35,h=.16,flat=[],own=False,rail=[(0,E,.2,'pipe')]),**BT.get((a,g),{})),(a,g) in BT

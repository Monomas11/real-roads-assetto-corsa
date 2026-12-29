# lmzones.py : clear ground around far landmarks (hill churches, masts, ski jumps, flags): no trees there.  data/clear.json: [[latitude, longitude, radius in m], ..], written by hand; empty or missing = none
import json,os,numpy as np; from base import d2w; from tm3794 import tm; from scipy.spatial import cKDTree
SKIPB=set()      # OpenStreetMap ids of buildings that a landmarks script of this road builds itself
_L=json.load(open('data/clear.json')) if os.path.exists('data/clear.json') else []; _T=[(cKDTree(d2w(np.c_[tm(np.array([a]),np.array([b]))])),r) for a,b,r in _L]
def clear(q):      # True: no tree here
    q=np.asarray(q,float); sh=q.shape[:-1]; q=q.reshape(-1,2); o=np.zeros(len(q),bool)
    for t,r in _T: o|=np.isfinite(t.query(q,distance_upper_bound=r,workers=8)[0])
    return o.reshape(sh)

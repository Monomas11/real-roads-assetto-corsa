# sections.py : the detail sections (loop metres along the frozen axis).  SEC=c042 python circle/...  chooses one
import os
BPART={}
import json; SECTIONS={k:tuple(v) for k,v in json.load(open('data/sections.json')).items()}      # cut by axis.py
SKIN=2300.     # so far from the road a section brings its own ground pictures
def insec(s,d,names):      # triangles (metre and distance of their centre) that belong to finished sections
    import numpy as np; m=np.zeros(len(s),bool)
    for k in names: a,b=SECTIONS[k]; m|=(s>=a)&(s<b)&(d<SKIN)
    return m
NAME=os.environ.get('SEC',next(iter(SECTIONS))); S0,S1=SECTIONS[NAME]; OUT='out/sec/%s/'%NAME; os.makedirs(OUT,exist_ok=True)

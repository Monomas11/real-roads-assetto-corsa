# materials and pictures taken unchanged from the finished map
import sys; sys.path.insert(0,'scripts'); from kn5full import read; from kw import Kn,v11,weld,subdiv,noise3; from knlib import dds; import numpy as np
import tex25; NEW25={'t3_leaf.dds':'leaf','t3_bark.dds':'bark','t3_cards_b.dds':'b','t3_cards_s.dds':'s','ug_shrub.dds':'u','ff_bush.dds':'f','hill_trees.dds':'h','det_bush.dds':'f'}
_C={}; TEX={}; MT={}
def src(f):
    if f not in _C: _C[f]=read('out/v22/%s.kn5'%f)
    return _C[f]
def use(f,*names):
    k=src(f)
    for nm in names:
        m=[m for m in k.mats if m.name==nm][0]; t=m.samp['txDiffuse']; p=m.props; MT[nm]=(nm,m.shader,m.blend,p['ksAmbient'],p['ksDiffuse'],p['ksSpecular'],p['ksSpecularEXP'],t); TEX[t]=k.tex[t][1] if t not in NEW25 else tex25.get(NEW25[t])
        if nm=='T3_LEAF': MT[nm]=MT[nm][:3]+(.18,.15)+MT[nm][5:]
def own(nm,like,im,fmt='DXT1',cov=None): t='x_'+nm.lower()+'.dds'; a=MT[like]; MT[nm]=(nm,)+a[1:7]+(t,); TEX[t]=dds(im,fmt,cov)
def write(K,out,root,keepn=None):
    u={k[1] for k in K.d}; mt=[MT[m] for m in MT if m in u]; K.write(out,root,{t:TEX[t] for t in {m[7] for m in mt}},mt)

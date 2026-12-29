# top.py km ... [ground file]: the built surfaces from above on the photo: asphalt outline red, gravel yellow, bridge blue -> data/top.png (120 m wide)
import sys; sys.path.insert(0,'circle'); from world import *; from PIL import ImageDraw
g=np.load('data/ground_part.npz' if 'part' in sys.argv else 'data/ground.npz'); P=g['P'][:,[0,2]]; T=g['T']; cl=g['cl']; c=P[T].mean(1); W=620; m=120.; O=[]
for a in [x for x in sys.argv[1:] if x!='part']:
    p=XP[int(float(a)*1000)]; e=(np.arange(W)+.5)/W*m-m/2; o=w2d(p); X,Y=np.meshgrid(o[0]+e,o[1]-e); S=photo(np.stack([X,Y],-1)); I=Image.fromarray(np.clip(S*110/max(45,S.mean()),0,255).astype('u1')); L=Image.new('RGBA',(W,W)); d=ImageDraw.Draw(L)
    for k in np.where(abs(c-p).max(1)<m*.75)[0]:
        col={'road':(255,40,40,70),'side':(255,120,0,70),'grav':(255,240,0,70),'under':(60,90,255,110),'rock':(0,0,0,60)}.get(cl[k])
        if col: q=w2d(P[T[k]])-o; d.polygon([tuple(v) for v in (q*[1,-1]*W/m+W/2).tolist()],fill=col,outline=None)
    I=Image.alpha_composite(I.convert('RGBA'),L).convert('RGB'); ImageDraw.Draw(I).text((4,4),'km '+a,fill=(255,255,0)); O.append(np.asarray(I))
c_=3; O+=[np.zeros_like(O[0])]*(-len(O)%c_); Image.fromarray(np.vstack([np.hstack(O[i:i+c_]) for i in range(0,len(O),c_)])).save('data/top.png')

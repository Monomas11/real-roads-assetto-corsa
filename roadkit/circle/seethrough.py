# seethrough.py SEC [step] : places where the sky shows through the ground: small patches of sky below the skyline in driver views, both ways
import sys,os; sys.argv,A=sys.argv[:1],sys.argv; sys.path[:0]=['circle','scripts']; import numpy as np, glob; import look; from look import V; from world import *; from sections import SECTIONS; from scipy.ndimage import label,find_objects
k=A[1]; st=int(A[2]) if len(A)>2 else 40; a,b=SECTIONS[k]; S=[x for x,(p,q) in SECTIONS.items() if p<b+300 and q>a-300]
F=[f[4:-4].replace(os.sep,'/') for f in glob.glob('out/track/circle_*.kn5') if 'far' not in f]+[f[4:-4].replace(os.sep,'/') for x in S for f in glob.glob('out/sec/%s/%s_*.kn5'%(x,x)) if any(q in f for q in('_ground','_near','_more','_houses','_rock','_special','_slope') if x==k or q in('_ground','_near','_rock'))]
ME=V.load(F); n_=0
for s in range(a+10,min(b,n-60),st):
    for g in(0,180):
        t=min(max(s+(25 if g==0 else -25),0),n-1); im=np.asarray(V.shot(ME,s,0,eye=np.array([XP[s,0],RY[s]+1.6,XP[s,1]]),to=np.array([XP[t,0],RY[t]+.4,XP[t,1]]))[0].convert('RGB')).astype(int); sky=(im[...,2]>150)&(im[...,2]>im[...,0]+35)&(im[...,1]>im[...,0]+10); h=im.shape[0]; sky[:12]=0; L,m=label(sky)
        for j,o in enumerate(find_objects(L)):
            y0,y1=o[0].start,o[0].stop; w=o[1].stop-o[1].start; c=(L[o]==j+1).sum()
            if y0>h*.52 and 4<=c<4000: n_+=1; print('%s km %.3f %s at picture x %.2f y %.2f size %d'%(k,s/1000,'ahead' if g==0 else 'back',(o[1].start+w/2)/im.shape[1],(y0+y1)/2/h,c),flush=True)
print(k,'views',2*len(range(a+10,min(b,n-60),st)),'patches',n_)

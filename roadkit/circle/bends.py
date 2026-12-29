# bends.py : tight bends of the finished axis: radius, width, and a picture from above -> out/bends.jpg
import sys; sys.path.insert(0,'circle'); from line import *; from PIL import ImageDraw,Image
z=np.load('data/axis.npz'); E=z['E'].astype(float); X=z['P']; n=len(E); h=np.unwrap(np.arctan2(*np.gradient(E,axis=0).T)); k=abs(g1(np.gradient(h),1.5)); I=[]; q=k.copy()
while q.max()>1/14. and len(I)<20: i=int(q.argmax()); I.append(i); q[max(0,i-25):i+26]=0
I=sorted(I); O=[]; W=380; m=44; nn=np.c_[z['rt']]; from base import w2d
for i in I:
    a=slice(max(0,i-4),i+5); print('km %.3f radius %.1f width %.1f (left %.1f right %.1f) grade %.2f cross %.3f'%(i/1000,1/k[i],z['hi'][i]-z['lo'][i],-z['lo'][i],z['hi'][i],np.gradient(z['ry'])[a].mean(),z['cf'][i]))
    c=E[i]; g=(np.arange(W)+.5)/W*m-m/2; A,B=np.meshgrid(c[0]+g,c[1]-g); S=photo(np.stack([A,B],-1)); S=S*(120/max(30,S.mean())); im=Image.fromarray(np.clip(S,0,255).astype('u1')); H=dem(np.stack([A,B],-1)); gy,gx=np.gradient(H,m/W); sl=np.clip(255-np.hypot(gx,gy)*300,0,255).astype('u1'); hm=Image.fromarray(np.dstack([sl]*3))
    for J in(im,hm):
        d=ImageDraw.Draw(J); f=lambda P:[tuple(v) for v in((P-c)*[1,-1]*W/m+W/2)[np.abs(P-c).max(1)<m*.7].tolist()]; b=slice(max(0,i-60),i+61)
        d.line(f(E[b]),fill=(255,0,255)); d.line(f(w2d(X[b]+nn[b]*z['lo'][b][:,None])),fill=(255,230,0)); d.line(f(w2d(X[b]+nn[b]*z['hi'][b][:,None])),fill=(0,230,255)); d.text((4,4),'km %.3f R%.1f'%(i/1000,1/k[i]),fill=(255,60,0))
    O.append(np.hstack([np.asarray(im),np.asarray(hm)]))
if not O: sys.exit('no bend under 14 m radius')
c=2; O+=[np.zeros_like(O[0])]*(-len(O)%c); Image.fromarray(np.vstack([np.hstack(O[i:i+c]) for i in range(0,len(O),c)])).save('out/bends.jpg',quality=88)

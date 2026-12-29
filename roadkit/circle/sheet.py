# sheet.py km km ... : straightened aerial photo, 150 m each, with the found lines (magenta middle, red left, yellow right) -> data/sheet.png
import sys; sys.path.insert(0,'circle'); from line import *; from PIL import ImageDraw
z=np.load('data/line.npz'); Q=z['Q']; l=np.arange(-8,8.01,.1); O=[]
for a in sys.argv[1:]:
    i=int(float(a)*2000); i=slice(i,min(len(Q),i+300)); q=Q[max(0,i.start-20):i.stop+20]; r=right(q,6)[20 if i.start>=20 else i.start:][:i.stop-i.start]; S=photo(Q[i][:,None]+r[:,None]*l[None,:,None]); S=S*(105/max(40,S[:,60:100].mean())); n=len(S)
    for v,c in((z['C'][i],(255,0,255)),(-z['L'][i]+z['C'][i],(255,0,0)),(z['H'][i]+z['C'][i],(255,255,0))): j=np.clip(np.searchsorted(l,v),0,len(l)-1); w=np.arange(n)%12<3; S[np.arange(n)[w],j[w]]=c
    I=Image.fromarray(np.clip(S[::-1],0,255).astype('u1')).resize((len(l)*2,n*3)); ImageDraw.Draw(I).text((4,4),'km '+a,fill=(255,255,255)); O.append(np.pad(np.asarray(I),((0,0),(0,8),(0,0))))
h=max(o.shape[0] for o in O); Image.fromarray(np.hstack([np.pad(o,((h-o.shape[0],0),(0,0),(0,0))) for o in O])).save('data/sheet.png')

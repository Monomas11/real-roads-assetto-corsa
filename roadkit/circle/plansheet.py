# plansheet.py [km0 km1] : the found road line (magenta) and the map line (cyan) on the aerial photo from above, a picture every 60 m, 80 m wide -> out/look_01.png .. (with km0 km1: out/part_KM_01.png).  Look at all of them before base.sh: magenta must sit on the middle of the road everywhere
import sys; sys.path.insert(0,'circle'); from line import *; from PIL import ImageDraw
def main():
    Q=np.load('data/line.npz')['Q']; R=resample(np.load('data/route0.npy'),1.); n=len(Q); a0,a1=[float(x)*1000 for x in sys.argv[1:3]] if len(sys.argv)>2 else (0,n*DS); W=300; m=80; O=[]; nm='look' if len(sys.argv)<3 else 'part_%.2f'%(a0/1000); c_=6; r_=6; N=0
    for a in np.arange(a0+30,a1,60):
        c=Q[min(n-1,int(a/DS))]; g=(np.arange(W)+.5)/W*m-m/2; X,Y=np.meshgrid(c[0]+g,c[1]-g); S=photo(np.stack([X,Y],-1)); S=S*(110/max(45,S.mean())); I=Image.fromarray(np.clip(S,0,255).astype('u1')); d=ImageDraw.Draw(I); f=lambda P:[tuple(v) for v in((P-c)*[1,-1]*W/m+W/2)[np.abs(P-c).max(1)<m*.8].tolist()]
        q=f(R); len(q)>1 and d.line(q,fill=(0,230,255),width=1); d.point(f(Q),fill=(255,0,255)); d.text((4,4),'km %.2f'%(a/1000),fill=(255,255,0)); O.append(np.pad(np.asarray(I),((0,3),(0,3),(0,0))))
    for i in range(0,len(O),c_*r_): P=O[i:i+c_*r_]; P+=[np.zeros_like(O[0])]*(-len(P)%c_); N+=1; Image.fromarray(np.vstack([np.hstack(P[j:j+c_]) for j in range(0,len(P),c_)])).save('out/%s_%02d.png'%(nm,N))
    print('pictures out/%s_01.png ..'%nm,N)
if __name__=='__main__': main()

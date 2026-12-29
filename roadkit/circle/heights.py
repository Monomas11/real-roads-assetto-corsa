# heights.py : first look at the road's height along the height-data line; finds bridges and other odd places -> prints only
import sys; sys.path.insert(0,'circle'); from line import *
def hp(Q,sg=6): l=np.arange(-2.5,2.51,.5); H=dem(Q[:,None]+right(Q,sg)[:,None]*l[None,:,None]); m=np.nanmean(H,1); cf=np.nansum((H-m[:,None])*l,1)/(l*l).sum(); return m,cf,np.sqrt(np.nanmean((H-m[:,None]-cf[:,None]*l)**2,1))
def dips(m,ds=.5):      # stretches where the ground drops away below a straight line between both sides (bridge, culvert)
    n=len(m); bad=np.zeros(n,bool); s=g1(m,3)
    for half in(8,16,30,50,80):      # points on either side, .5 m each
        a=np.r_[np.full(half,s[0]),s[:-half]]; b=np.r_[s[half:],np.full(half,s[-1])]; line=(a+b)/2; aa=np.r_[np.full(2*half,s[0]),s[:-2*half]]; bb=np.r_[s[2*half:],np.full(2*half,s[-1])]; bend=abs((a-aa)-(bb-b))/2      # how much the road itself bends here
        bad|=(line-s>.45+bend*1.2)
    return bad
if __name__=='__main__':
    R=np.load('data/route0.npy'); P=[]
    Q=smooth(resample(R,DS),14)
    for hw,pen in((8,.10),(3,.06)): lc,r=flat(Q,hw); k=dp(-r*4-.012*abs(lc),pen); Q=Q+right(Q,6)*g1(lc[k],12)[:,None]
    np.save('data/flat0.npy',Q); m,cf,e=hp(Q); print('missing heights',np.isnan(m).sum()); km=np.arange(len(Q))*DS/1000; b=dips(m); i=np.where(b)[0]; g=np.split(i,np.where(np.diff(i)>16)[0]+1)
    print('dips',[(round(km[q[0]],3),len(q)//2,'%.1f'%(g1(m,3)[q].min()-min(m[q[0]],m[q[-1]]))) for q in g if len(q)]); st=g1(np.gradient(g1(m,10)),20)/DS; print('steepest',st.min().round(3),st.max().round(3),'height min/max',m.min(),m.max()); print('height every 5 km',m[::10000].round(0)); print('ends',m[0]-441.09,m[-1]-441.09)
    print('rough places >6 cm, km',sorted({round(float(k),1) for k in km[uf(e,21)>.06]}))

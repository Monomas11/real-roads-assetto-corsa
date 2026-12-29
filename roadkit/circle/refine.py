# refine.py : data/axis0.npz (axis.py) -> data/axis.npz.  1) heights and crossfall fitted anew to all height points of the asphalt; points off the common plane (banks, walls, old ground) lose their weight, bends in the profile are limited to what a car takes smoothly.  2) asphalt edges from circle/roads_NAME.py.  Only from FROM on: km 0-36.3 belongs to the other person
import sys,json; sys.path[:0]=['circle','scripts']; from base import *; import scipy.sparse as sp; from scipy.sparse.linalg import splu; from scipy.ndimage import maximum_filter1d as mx,median_filter as mf; import roads
FROM=0; z=dict(np.load('data/axis0.npz')); n=len(z['ry']); E=z['E'].astype(float); rE=right(E,2.5); a0=0; m=n-a0; i=np.arange(a0,n); l=np.arange(-2.6,2.61,.2)
# true middle of the asphalt beside the measuring line (it leaves the real middle by up to 3.8 m in places): heights are read there
mid=np.zeros(n)
for S,v in roads.ALL.items():
    if v['EDGE_L'] and v['EDGE_R']:
        qa,qb=[np.array(sorted(v[k]),float) for k in('EDGE_L','EDGE_R')]; s=np.arange(max(FROM,int(np.ceil(max(qa[0,0],qb[0,0])))),min(n,int(min(qa[-1,0],qb[-1,0]))+1)); mid[s]=(np.interp(s,qa[:,0],qa[:,1])+np.interp(s,qb[:,0],qb[:,1]))/2
off=g1(np.where(abs(mid)>.5,mid,0),4.); z['mid']=g1(mid,3.); OF=off[i][:,None]; o_=np.where(abs(mid)>.8)[0]; print('measuring line more than 0.8 m beside the middle:',[(int(q[0]),int(q[-1]),round(float(mid[q][abs(mid[q]).argmax()]),1)) for q in np.split(o_,np.where(np.diff(o_)>8)[0]+1) if len(q)>4])
H=dem(E[i][:,None]+rE[i][:,None]*(l[None,:]+OF)[:,:,None])-Y0; br=z['br'][i].astype(bool); W0=np.isfinite(H)*1.; W0[br]=0; H=np.nan_to_num(H); ry0,cf0=z['ry'][i].astype(float),z['cf'][i].astype(float)
D=sp.diags([1.,-2.,1.],[0,1,2],shape=(m-2,m)); lamM=np.full(m-2,350.); lamC=np.full(m-2,6000.)*4
big=np.zeros(m); big[:20]=1e5; big[-12:]=1e5      # the ends keep height and slope
y,c=ry0.copy(),cf0.copy(); sc=.5; ins=(abs(OF)>.5)|((l[None]>z['lo'][i][:,None]+.3)&(l[None]<z['hi'][i][:,None]-.3)); W0=W0*ins; cnt=max(1,ins.sum(1).mean())
from fixes import OLDGROUND      # rebuilt after the height flight: the scan shows the ground from before
k_=abs(l)<=2.01; q_=l[k_]; hm=H[:,k_].mean(1); hc=(H[:,k_]-hm[:,None])@q_/(q_@q_); rm=np.sqrt(((H[:,k_]-hm[:,None]-hc[:,None]*q_)**2).mean(1)); good=(rm<.045)&(abs(hc)<.115)&~br&(W0[:,k_].min(1)>0)
for a_,b_ in OLDGROUND: W0[a_-a0:b_-a0]*=.0; good[a_-a0:b_-a0]=False
from scipy.ndimage import minimum_filter1d as mn
tr_=g1(mn(good.astype(float),7),2.)      # 1 where the whole width lies on one plane: this is the road, crests and dips there are real
print('whole width agrees on %.1f %%'%(100*(tr_>.5).mean()))
_c=abs(l)<=1.21; med=np.median(H[:,_c],1); sprd=np.percentile(H[:,_c],85,axis=1)-np.percentile(H[:,_c],15,axis=1); med=mf(med,9,mode='nearest'); pr_=np.where(~br&(sprd<.30)&(W0[:,_c].min(1)>0),.5,0.); y=np.where(pr_>0,med,y); y=g1(y,3.,mode='nearest')
for it_ in range(26):
    LL=l[None]+OF; r=H-y[:,None]-c[:,None]*LL; w=W0*(tr_[:,None]+(1-tr_[:,None])/(1+(r/sc)**2)**2*np.where(it_>3,1,.3))/cnt; sw,sl,sll=w.sum(1),(w*LL).sum(1),(w*LL*LL).sum(1); by=(w*H).sum(1)+big*ry0+pr_*med; bc=(w*H*LL).sum(1)+big*cf0
    A=sp.bmat([[sp.diags(sw+big+pr_+1e-7)+D.T@sp.diags(lamM)@D,sp.diags(sl)],[sp.diags(sl),sp.diags(sll+big+1e-3)+D.T@sp.diags(lamC)@D]],format='csc'); x=splu(A).solve(np.r_[by,bc]); y,c=x[:m],np.clip(x[m:],-.12,.12); sc=max(.035,sc*.8)
    if it_>10:      # where the profile still bends too hard for 90 km/h: stiffer there
        acc=abs(np.diff(y,2)+0)*625; lamM=np.where((mx(acc,21)>1.3)&(tr_[1:-1]<.5),lamM*1.6,lamM); ac=abs(np.diff(c,2))*2.6*625; lamC=np.where((mx(ac,21)>.6)&(tr_[1:-1]<.5),lamC*1.6,lamC)
w=np.ones(m); w=w*w*(3-2*w); ry,cf=z['ry'].astype(float),z['cf'].astype(float); ry[i]=ry0*(1-w)+y*w; cf[i]=cf0*(1-w)+c*w
A=lambda v:abs(np.diff(v,2)); d=ry[i]-ry0; print('height changed: median %.3f, 99%% %.2f, most %.2f m at km'%(np.median(abs(d)),np.percentile(abs(d),99),abs(d).max()),i[abs(d).argmax()]/1000,'| profile at 90 km/h m/s2 before',np.percentile(A(ry0)*625,[50,90,99,100]).round(2),'after',np.percentile(A(ry[i])*625,[50,90,99,100]).round(2),'crossfall part',np.percentile(A(cf[i])*1625,[90,99,100]).round(2))
o=np.where(abs(d)>.25)[0]; print('over 25 cm at km',[(round(i[q[0]]/1000,2),round(float(d[q][abs(d[q]).argmax()]),2)) for q in np.split(o,np.where(np.diff(o)>20)[0]+1) if len(q)])
z['ry'],z['cf']=ry,cf
# asphalt edges; the painted edge line lies INS metres inside them: read from the aerial photo (brightest narrow stripe .1-1.2 m inside, mean along 12 m), else the sections' LINE_L/LINE_R, else the section's middle value; held within 15 m so the line stays calm
def inset(new,sg,key):
    d=np.arange(-.3,1.71,.1); v=np.full(n,np.nan); out=np.full(n,.35); k0=np.arange(FROM,n)
    for a in range(FROM,n,3000):
        s=np.arange(max(FROM,a-20),min(n,a+3020)); r_=right(E,2.5)[s]; S=photo(E[s][:,None]+r_[:,None]*(new[s][:,None]-sg*d[None,:])[:,:,None]).mean(2); S=g1(S,6.,axis=0); m_=S[:,4:16]; j=m_.argmax(1); q=np.arange(len(s)); base=np.minimum(S[q,j],S[q,np.minimum(j+8,len(d)-1)]); ok=(j>0)&(j<m_.shape[1]-1)&((m_.max(1)-base)/(base+12)>.06); v[s[ok]]=d[4:16][j[ok]]
    for S_,x in roads.ALL.items():
        for s_,l_ in x[key]:
            s_=int(s_); i_=abs(new[s_])-abs(l_)
            if .15<i_<1.25 and np.isnan(v[s_:s_+8]).all(): v[s_-3:s_+4]=i_
        if x['EDGE_L']:
            a,b=int(x['EDGE_L'][0][0]),int(max(q[0] for q in x['EDGE_L'])); w=v[a:b]; g_=np.isfinite(w); md=np.median(w[g_]) if g_.mean()>.12 else .35
            wt=g1(np.r_[g_*1.],15.,mode='nearest'); out[a:b]=(g1(np.where(g_,np.clip(w,md-.25,md+.25),0),15.,mode='nearest')+md*.05)/(wt+.05)
    return g1(np.clip(out,.2,1.1),4.)
ch=0
for nm,k,sg in(('EDGE_L','lo',-1),('EDGE_R','hi',1)):
    new=z[k].astype(float).copy()
    for S,v in roads.ALL.items():
        if not v[nm]: continue
        q=np.array(sorted(v[nm]),float); s=np.arange(int(np.ceil(q[0,0])),int(q[-1,0])+1); s=s[(s>=FROM)&(s<n)]; new[s]=np.interp(s,q[:,0],q[:,1]); ch+=len(s)
    if 1:
        t=new.copy(); t=g1(new,1.6); j=np.arange(n)>=FROM; new=np.where(j,t,new)
        if k=='lo': z['lL']=np.where(j,new+.35,z['lL'])
        else: z['lR']=np.where(j,new-.35,z['lR'])
    ins_=inset(new,sg,'LINE_'+nm[-1]); wj=1.
    if k=='lo': z['lL']=np.where(np.arange(n)>=FROM,new+ins_*wj+.35*(1-wj),z['lL'])
    else: z['lR']=np.where(np.arange(n)>=FROM,new-ins_*wj-.35*(1-wj),z['lR'])
    z[k]=new
print('metres of edge from the sections',ch); np.savez('data/axis.npz',**z)

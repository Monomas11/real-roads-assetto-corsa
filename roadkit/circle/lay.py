# lay.py : what stands beside the road, measured from the height scan and the map -> data/lay.npz + data/lay.json ; first guardrails, walls and pavements for the spec files (autospec.py)
import sys,json,os; sys.path.insert(0,'circle'); from world import *; from calm import ruler; from fixes import *; from matplotlib.path import Path; from scipy.ndimage import maximum_filter1d as mf
A0,A1=0,n; SS=np.arange(n)      # arrays run over the whole axis, one value per metre
# read from the strips: gravel or asphalt places beside the road, corners in s,l  (side roads themselves are already there)
# what the steep sides really are (looked at in Street View, survey notes): from, to, side, kind, height or None = measured knee.  Not listed: valley right side km 6.3-17.9 = old stone wall with the measured knee, everywhere else a grown-over bank
def feats():
    from tm3794 import tm; R=[]
    for e in json.load(open('data/osm.json',encoding='utf-8')):
        t=e.get('tags',{})
        if 'geometry' in e and ('barrier' in t or t.get('highway') in('footway','cycleway')): q=d2w(np.array([tm(p['lat'],p['lon']) for p in e['geometry']],float)); R.append((t,q))
    return R
def runs(m,gap=0,least=1):
    m=np.asarray(m,bool).copy()
    if gap: 
        z=np.flatnonzero(np.diff(np.r_[1,m.astype(int),1])).reshape(-1,2)
        for a,b in z:
            if b-a<=gap and a>0 and b<len(m): m[a:b]=1
    r=np.flatnonzero(np.diff(np.r_[0,m.astype(int),0])).reshape(-1,2); return [(int(a),int(b)) for a,b in r if b-a>=least]
def build():
    s=np.arange(A0,A1,1.); i=s.astype(int); out={}; F=feats(); J=dict(walk=[],wall=[],rock=[],rail=[],low=[],bank=[]); U=np.arange(0,12.01,.25)
    for nm,g,e in(('L',-1,-lo),('R',1,hi)):
        E0=it(e,s); KI,KO=np.full(len(s),np.nan),np.full(len(s),np.nan)      # distance outward from the axis
        for t,q in F:      # walkways of the map that run along the road
            if t.get('highway') not in('footway','cycleway'): continue
            d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.arange(0,d[-1],1.); p=np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]
            if len(p)<12: continue
            S,l,_=proj(p,4); ds=np.abs(np.gradient(S)); ok=(ds>.85)&(g*l>0)&(np.abs(np.gradient(l))<.35)&(S>A0)&(S<A1-2); o=g*l-it(e,S); ok&=(o<7.5)&(o>-1.8)
            for a,b in runs(ok,3,10):
                k=np.round(S[a:b]).astype(int)-A0; c=np.maximum(o[a:b],0)+E0[k]; c=np.where(o[a:b]<1.9,E0[k]+.95,c); KI[k]=c-.9; KO[k]=c+.9
        for a,b,h in WALKX:
            if h==g: k=np.arange(a,b)-A0; KI[k]=E0[k]+.05; KO[k]=E0[k]+1.75
        ok=np.isfinite(KI); 
        for a,b in runs(ok,4,1):      # small gaps closed, then smoothed
            k=np.arange(a,b); f=ok[k]; KI[k]=np.interp(k,k[f],KI[k][f]); KO[k]=np.interp(k,k[f],KO[k][f]); KI[k]=np.maximum(g1(KI[k],2.5,mode='nearest'),E0[k]+.03); KO[k]=KI[k]+1.75
        for a,b,h,w in WIDE:
            if h==g: k=np.arange(a,b)-A0; KO[k]=KI[k]+w
        for a,b,h,w in():      # the mapped path swings by metres where the real one runs along the road
            if h!=g: continue
            k=np.arange(a,b)-A0; f=np.isfinite(KI[k])
            if f.sum()>50: o_=np.interp(k,k[f],(KI-E0)[k][f]); o_=np.clip(g1(o_,70.,mode='nearest'),.03,1.4); KI[k]=np.where(f,E0[k]+o_,np.nan); KO[k]=KI[k]+w
        bay=np.zeros(len(s))
        for a,b,h,w in BAY:
            if h==g: bay=np.maximum(bay,w*step(np.minimum(s-a,b-s)/9))
        for h,q in KERB:
            if h==g: q=np.array(q,float); k=(s>=q[0,0])&(s<=q[-1,0]); bay[k]=np.maximum(bay[k],np.interp(s[k],q[:,0],q[:,1])-E0[k])
        m=(bay>.02)&np.isfinite(KI); wd=KO[m]-KI[m]; KI[m]=np.maximum(KI[m],E0[m]+bay[m]); KO[m]=KI[m]+wd
        pts=at(np.repeat(s,len(U)),(g*(E0[:,None]+U)).ravel()); ff=fields(pts,8); near=(np.minimum(np.minimum(ff[6][0],ff[6][2]),ff[6][4])).reshape(len(s),-1); mouth=(near[:,:21].min(1)<.8); mouth=mf(mouth.astype(int),3)>0; WM=U[None,:]<=np.where(np.isfinite(KO),KO-E0-.4,0)[:,None]; wmouth=mf(((near<.35)&WM).any(1).astype(int),3)>0      # wmouth: a road or drive crosses the walkway itself; one that only lies behind it does not cut it
        for a,b,h in NOMOUTH:
            if h==g: mouth[a-A0:b-A0]=False; wmouth[a-A0:b-A0]=False
        for a,b,h in[]:      # crossings lie there
            if h==g: wmouth[a-A0:b-A0]=True
        KI[wmouth]=np.nan; KO[wmouth]=np.nan; ok=np.isfinite(KI); lone=np.ones(len(s),bool)
        R_=runs(ok,0,9)
        for i_,(a,b) in enumerate(R_):      # a short piece all by itself makes no sense, only as part of a longer pavement
            nb=(i_>0 and a-R_[i_-1][1]<=10) or (i_+1<len(R_) and R_[i_+1][0]-b<=10)
            if b-a>=16 or nb: lone[a:b]=0
        KI[lone]=np.nan; KO[lone]=np.nan; walk=np.isfinite(KI)
        for a,b in runs(walk,0,9):      # calm edges: bent like a ruler in map coordinates (calm.py)
            k=np.arange(a,b); K0=KI[k].copy(); S_=s[k]; w_=KO[k]-KI[k]; q_=at(S_,g*KI[k]); c_=at(S_,0*S_); r_=at(S_,0*S_+1)-c_; f_=g*((ruler(q_,min(80.,max(12.,(b-a)*.8)))-c_)*r_).sum(1); KI[k]=np.maximum(f_,E0[k]+.03); KO[k]=KI[k]+g1(w_,6.,mode='nearest')
            ev=0*s[k]; w_=KO[k]-KI[k]; KI[k]=KI[k]*(1-ev)+K0*ev; KO[k]=KI[k]+w_      # there it already runs evenly beside the road
        br=it(BR.astype(float),s)>.02; far=(keep(at(s,g*(E0+6)),8)<4)
        H=(dem(w2d(pts))-Y0).reshape(len(s),-1)-roady(s,g*E0)[:,None]; H=g1(H,.8,axis=0)
        fl=np.where(walk,KO-E0+.1,np.maximum(bay,0)+.35)      # everything up to here is flat
        k5=np.minimum(len(U)-1,((fl+5)/.25).astype(int)); k2=np.minimum(len(U)-1,((fl+2.2)/.25).astype(int)); r=np.arange(len(s)); h5=H[r,k5]; h2=H[r,k2]; kf=np.minimum(len(U)-1,(fl/.25).astype(int)); rise=np.max(np.stack([H[r,np.minimum(kf+j+4,len(U)-1)]-H[r,np.minimum(kf+j,len(U)-1)] for j in range(0,11)],1),1)
        free=~mouth&~br&~far; steep=free&(h2>1.15)&(rise>1.05)
        # upper side: a step within a metre = wall (up to 3.4 m and level top, or known from the map), high and steep = rock
        mapw=np.zeros(len(s),bool)
        for t,q in F:
            if t.get('barrier') in('retaining_wall','wall'):
                d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))]; u=np.arange(0,d[-1],1.); S,l,_=proj(np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])],4); o=g*l-it(e,S); k=(o<7)&(o>-1.5)&(S>A0)&(S<A1-2); mapw[np.round(S[k]).astype(int)-A0]=1
        mapw=mf(mapw.astype(int),5)>0; top=np.minimum(len(U)-1,kf+10); hw=np.clip(H[r,top],0,9); slope_top=H[r,np.minimum(len(U)-1,kf+18)]-H[r,top]; isrock=(hw>3.0)&(slope_top>.9)|(h5>5.2); WH=np.zeros(len(s)); RK=np.zeros(len(s),bool); face=np.zeros(len(s))
        thr=np.argmax(H>np.maximum(.35,.22*hw)[:,None],1)*.25; thr=np.where(thr<=0,3.,thr)
        KN=np.zeros(len(s)); knd=np.zeros(len(s),'U8')
        for a,b in runs(steep,5,8):
            k=np.arange(a,b); f=np.maximum(np.median(thr[k]),0); fk=np.maximum(g1(np.clip(thr[k],f-.8,f+.8),6,mode='nearest'),fl[k]+.05); m_=a+A0+(b-a)//2
            ov=[q for q in KIND if q[2]==g and min(q[1],b+A0)-max(q[0],a+A0)>.5*min(b-a,q[1]-q[0])]; kd,h0=(ov[0][3],ov[0][4]) if ov else ('bank',0)
            if kd=='bank': J['bank'].append((nm,a+A0,b+A0-1,round(float(h5[k].mean()),1))); knd[k]='bank'; continue
            face[k]=fk
            if kd=='rock': RK[k]=1; J['rock'].append((nm,a+A0,b+A0-1,round(float(h5[k].mean()),1))); knd[k]='rock'; continue
            # knee of the profile: first place above the face where the ground rises less than 1.1 m per metre
            j0=(fk/.25).astype(int); kn=np.zeros(len(k))
            for x,(i_,j_) in enumerate(zip(k,j0)):
                P_=H[i_]; sl_=(P_[np.minimum(np.arange(j_,j_+14)+3,len(U)-1)]-P_[np.minimum(np.arange(j_,j_+14),len(U)-1)])/.75; c=np.flatnonzero((sl_<1.1)&(np.arange(14)>1)); kn[x]=P_[min(j_+(c[0] if len(c) else 13),len(U)-1)]
            h=np.full(len(k),float(h0)) if h0 else np.clip(g1(kn*.9,7,mode='nearest'),.8,3.2); h=h*(1+.05*np.sin((k+A0)/9.)); h=h*np.clip(np.minimum(k-a+2,b-k+1)/7,.35,1); WH[k]=h; knd[k]=kd; J['wall'].append((nm,a+A0,b+A0-1,round(float(h.mean()),1),kd))
        for a,b in runs(RK,24,1):
            k=np.arange(a,b); ok_=RK[k]&(face[k]>0)
            if ok_.all() or mouth[k].any(): continue
            face[k]=np.interp(k,k[ok_],face[k][ok_]); WH[k]=0; RK[k]=1
        J['rock']=[q for q in J['rock'] if q[0]!=nm]+[(nm,a+A0,b+A0-1,0) for a,b in runs(RK,0,1)]
        # lower side: barrier where the ground falls away
        out_=np.minimum(len(U)-1,kf+14); dr=H[r,out_]; dr2=H[r,np.minimum(len(U)-1,kf+26)]; danger=free&((dr<-1.5)|(dr2<-2.6)); dg=np.zeros(len(s),bool)
        for a,b in runs(danger,18,22): dg[max(0,a-6):b+6]=1
        
        for a_,b_,g_ in RAILON: dg|=(s>=a_)&(s<=b_)&(g==g_)
        dg&=free
        for a_,b_,g_ in NORAIL: dg&=~((s>=a_)&(s<=b_)&(g==g_))
        rl=[(a,b) for a,b in runs(dg,0,14)]; J['rail']+=[(nm,a+A0,b+A0-1,round(float(np.minimum(dr,dr2)[a:b].mean()),1)) for a,b in rl]
        J['walk']+=[(nm,a+A0,b+A0-1) for a,b in runs(walk)]; J['low']+=[(nm,a+A0,b+A0-1) for a,b in runs(mapw&(H[r,out_]<-.8)&free,6,10)]
        FO=E0+np.where(WH>0,face,np.where(RK,face,np.where(walk,KO-E0+.4,np.where(bay>0,bay+.5,0)))); full=lambda a,z:np.r_[np.full(A0,z),a,np.full(n-A1,z)]; act=(WH>0)|RK|walk|(bay>0)
        for q,z in(('KI',np.nan),('KO',np.nan),('FO',0.),('WH',0.),('BAY',0.)): out[q+nm]=full(dict(KI=KI,KO=KO,FO=FO,WH=WH,BAY=bay)[q],z)
        out['RK'+nm]=full(RK,False); out['ACT'+nm]=full(act,False); out['MO'+nm]=full(mouth,False); out['BRG'+nm]=full(br,False)
        print(nm,'walkways %d m'%walk.sum(),'walls %d m in %d'%((WH>0).sum(),sum(q[0]==nm for q in J['wall'])),'rock %d m in %d'%(RK.sum(),sum(q[0]==nm for q in J['rock'])),'barriers %d m in %d'%(sum(b-a for a,b in rl),len(rl)),'mouths %d m'%mouth.sum(),flush=True)
    np.savez_compressed('data/lay.npz',**out); json.dump(J,open('data/lay.json','w'))
    # which gravel places and yards are real ground beside the lane
if __name__=='__main__': build()
else:
    L_=np.load('data/lay.npz'); L={k:L_[k] for k in L_.files}; J=json.load(open('data/lay.json')); ai=lambda a,s:a[np.clip(np.round(s).astype(int),0,n-1)]
    def inside(s,l,P):
        q=np.c_[s,l]; m=np.zeros(len(q),bool)
        for p in P: a=np.array(p); k=(q[:,0]>=a[:,0].min())&(q[:,0]<=a[:,0].max()); m[k]|=Path(a).contains_points(q[k])
        return m
    # here lay.json only tells where barriers, walls and pavements belong; the ground stays as measured
    def extra(C): return np.zeros((0,2))
    def shape(q,y): return y
    def classes(c,cl): return cl

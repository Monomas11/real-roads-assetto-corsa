# clearlane.py : near plants of a section (SEC) lose the leaf faces that hang into the driving space (up to 3.4 m over the lane).  Runs after plants.py
import sys,os,struct; sys.path[:0]=['circle','scripts']; from sec import *; from v33part import ser; from knlib import st; from kn5full import read as _read
import drivemask as DM
for w in('trees','under','grass','slope','houses','near'):      # houses: only their hedges and bushes, only on drivable ground
    p=OUT+NAME+'_%s.kn5'%w
    if not os.path.exists(p): continue
    k=_read(p,True); cnt=0
    for o,M,_ in walk(k.root):
        if o.type!=2 or not len(o.i) or o.lod[0]>100: continue      # the simple far shapes are never seen from this near
        t=np.asarray(o.v)[o.i][:,:,:3].astype(float); a=t.min(1); b=t.max(1); m=trs.query((a+b)[:,[0,2]]/2)[0]<9; j=np.where(m)[0]
        c_=[t[:,k] for k in range(3)]+[t.mean(1)]; on=np.zeros(len(t),bool)      # low leaves and hedges over side roads, bus bays and forecourts
        for x in c_: g_,y_=DM.hit(x[:,[0,2]]); on|=g_&(x[:,1]>y_+.05)&(x[:,1]<y_+(1.9 if w=='houses' else 3.2))
        if w=='near':      # pavement ends that reach into a mouth: the asphalt below is drivable
            g_,y_=DM.hit(t.mean(1)[:,[0,2]]); on=g_&(t[:,:,1].max(1)>y_+.03)&(t[:,:,1].max(1)<y_+.22); j=j[:0]
            if 'KTPAVE' not in o.name or not on.any(): continue
            sv,lv,_=proj(t[:,:,[0,2]].reshape(-1,2),1); sv=sv.reshape(-1,3); c1=np.round(sv.min(1)*2).astype(int); sd=lv.reshape(-1,3).mean(1)>0; ar=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,[1]],axis=1)+1e-6; on_=on.copy(); on[:]=False
            for g_ in(False,True):
                z=np.flatnonzero(sd==g_)
                if not len(z): continue
                x=np.zeros(c1[z].max()+3); y=x.copy(); np.add.at(x,c1[z],ar[z]*on_[z]); np.add.at(y,c1[z],ar[z]); r=np.convolve(x,[1,1,1],'same')/np.maximum(np.convolve(y,[1,1,1],'same'),1e-9); full=r>.6
                e=np.flatnonzero(np.diff(np.r_[0,full.astype(int),0])).reshape(-1,2)
                for a_,b_ in e:
                    if b_-a_<6: full[a_:b_]=False      # under 3 m: leave it whole
                on[z]=full[c1[z]]
            if not on.any(): continue
        if w=='houses':
            if 'PLANTS' not in o.name or not on.any(): continue
            j=j[:0]
        if not len(j) and not on.any(): continue
        if not len(j): cnt+=int(on.sum()); i=np.asarray(o.i)[~on]; o.i=i if len(i) else np.zeros((1,3),int); continue
        u,v=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,9)); z=u+v<=1; u,v=u[z],v[z]; q=t[j][:,None,0]*(1-u-v)[None,:,None]+t[j][:,None,1]*u[None,:,None]+t[j][:,None,2]*v[None,:,None]; Q=q.reshape(-1,3); s,l,d=proj(Q[:,[0,2]],1); h=Q[:,1]-roady(s,l); bad=((l>it(lo,s)+.3)&(l<it(hi,s)-.3)&(h>.35)&(h<3.4)).reshape(len(j),-1).any(1)
        if not bad.any() and not on.any(): continue
        dr=on.copy(); dr[j[bad]]=1; cnt+=int(dr.sum()); i=np.asarray(o.i)[~dr]
        if not len(i): i=np.zeros((1,3),int)
        o.i=i
    if not cnt: print(w,'nothing in the lane'); continue
    raw=open(p,'rb').read(6+4+(4 if k.ver>5 else 0)); open(p,'wb').write(raw+struct.pack('<i',len(k.tex))+b''.join(struct.pack('<i',a)+st(q)+struct.pack('<i',len(b))+b for q,(a,b) in k.tex.items())+struct.pack('<i',len(k.mats))+b''.join(m.raw for m in k.mats)+ser(k.root)); _read(p,False); print(w,'faces taken out of the lane',cnt)

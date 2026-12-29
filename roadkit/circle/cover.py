# cover.py : land cover of a section, 1 m grid (row 0 = south): tree, yard, mown, build, rgb from the aerial photo, OpenStreetMap and the forest service's stands -> out/sec/NAME/cover.npz + cover.png ; stand species -> scratchpad/zgs.npz
import sys; sys.path.insert(0,'circle'); from sec import *; import json,urllib.request,urllib.parse; from PIL import ImageDraw; from tm3794 import tm; from scipy.ndimage import gaussian_filter as g2,uniform_filter as uf2,label,binary_opening,binary_closing,binary_dilation
E=w2d(XS); R=460; o=np.floor(E.min(0)-R).astype(int); m=np.ceil(E.max(0)+R).astype(int)-o; W,H=m; org=o.astype(float); print('area',W,H)
yy,xx=np.mgrid[0:H,0:W]; rgb=np.zeros((H,W,3),'f4'); tex=np.zeros((H,W),'f4')
for a in range(0,H,500):      # 0.25 m photo -> mean and roughness per metre
    h=min(500,H-a); Y,X=np.mgrid[0:h*4,0:W*4]; S=photo(np.stack([o[0]+(X+.5)/4,o[1]+a+(Y+.5)/4],-1)); g=S.mean(2); sd=np.sqrt(np.maximum(uf2(g*g,9)-uf2(g,9)**2,0))/(uf2(g,41)+12); f=lambda A:A.reshape((h,4,W,4)+A.shape[2:]).mean((1,3)); rgb[a:a+h]=f(S); tex[a:a+h]=f(sd)
osm=json.load(open('data/osm.json')); im={k:Image.new('L',(int(W),int(H))) for k in('build','wood','open','yard','water')}; dr={k:ImageDraw.Draw(v) for k,v in im.items()}
for w in osm:
    if w['type']!='way' or 'geometry' not in w: continue
    t=w.get('tags',{}); g=np.array([(p['lat'],p['lon']) for p in w['geometry']]); e=np.c_[tm(g[:,0],g[:,1])]-o
    if (e.max(0)<0).any() or (e.min(0)>m).any(): continue
    k='build' if 'building' in t else 'wood' if t.get('landuse')=='forest' or t.get('natural')=='wood' else 'open' if t.get('landuse') in('meadow','farmland','grass') else 'yard' if t.get('amenity')=='parking' or t.get('landuse')=='farmyard' and 0 else 'water' if t.get('natural')=='water' else None
    if k and len(e)>3: dr[k].polygon([tuple(v) for v in e.tolist()],fill=1,outline=1)
L={k:np.asarray(v)>0 for k,v in im.items()}; print({k:round(float(v.mean()),3) for k,v in L.items()})
# forest stands
F={}; U='https://prostor.zgs.gov.si/geoserver/pregledovalnik/wfs?'; c=OUT+'zgs.json'
if not os.path.exists(c):
    q=dict(service='WFS',version='1.1.0',request='GetFeature',typeName='pregledovalnik:sestoji',outputFormat='application/json',srsName='EPSG:3794',bbox='%f,%f,%f,%f,EPSG:3794'%(*o,*(o+m)),maxFeatures='6000'); d=urllib.request.urlopen(urllib.request.Request(U+urllib.parse.urlencode(q),headers={'User-Agent':'generic-map-reader/1.0'}),timeout=90).read(); json.dump(json.loads(d)['features'],open(c,'w'))
F=json.load(open(c)); K=['11','21','30','34','39','41','50','60','70','80']; I=Image.new('I',(int(W)//5+1,int(H)//5+1),0); d=ImageDraw.Draw(I); Z=Image.new('I',(int(W),int(H)),0); dz=ImageDraw.Draw(Z); RR=[np.zeros(12)]
for f in F:
    p=f['properties']; RR.append(np.r_[[float(p['lzskdv'+k] or 0) for k in K],int((p['rfaza'] or '0').strip() or 0),p['lzsku'] or 0]); g=f['geometry']
    for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): q=(np.array(poly[0])[:,:2]-o); d.polygon([tuple(v) for v in (q/5).tolist()],fill=len(RR)-1); dz.polygon([tuple(v) for v in q.tolist()],fill=1)
RR=np.array(RR); np.savez_compressed(OUT+'zgs.npz',id=np.asarray(I).astype('u2'),R=RR,org=[*org,5.]); tot=RR[:,:10].sum(0); print('stands',len(F),dict(zip('spruce fir pine larch otherconifer beech oak maple/ash hornbeam birch'.split(),(100*tot/tot.sum()).round(0).tolist())))
st=np.asarray(Z)>0
# trees: rough dark green, or inside a stand and not smooth meadow
lum=rgb.mean(2)+1; gr=(rgb[...,1]>=rgb[...,0]*.98)&(rgb[...,1]>=rgb[...,2]*.98); ex=(2*rgb[...,1]-rgb[...,0]-rgb[...,2])/lum; dark=lum<np.percentile(lum[st],80)
rough=g2(tex,1.5); a=g2(((rough>.10)&(lum<118)&(gr|(lum<62))).astype('f4'),1.6); sm=g2(tex,3); tree=(a>.45)|(st&((sm>.075)|dark)); tree&=~binary_dilation(L['build'],iterations=1)
A_=np.full((H,W),99.,'f4'); D_=np.full((H,W),999.,'f4'); S_=np.zeros((H,W),'f4'); q=d2w(np.stack([xx+.5,yy+.5],-1)+org).reshape(-1,2); dd=trs.query(q,workers=16)[0]; j=dd<R; f=fields(q[j],16); A_.reshape(-1)[j]=np.minimum(f[0],f[1]); D_.reshape(-1)[j]=dd[j]; S_.reshape(-1)[j]=f[2]
tree&=A_>.8; tree=binary_opening(tree,np.ones((2,2)))
# yards: bright or grey, colourless, smooth, near houses
sat=(rgb.max(2)-rgb.min(2))/(rgb.max(2)+1); hd=g2(binary_dilation(L['build'],iterations=14).astype('f4'),2); yd=(sat<.13)&(lum>78)&~L['build']&(A_>-.2)&((hd>.4)|(A_<5)); yd=binary_opening(yd,np.ones((3,3))); lb,nl=label(yd); ar=np.bincount(lb.ravel()); kp=ar>=22; kp[0]=0; yd=kp[lb]&~tree
mown=~tree&~yd&~L['build']&(A_>4.5)&(g2(tex,3)<.062); mown=binary_opening(mown,np.ones((5,5)))
# coarse forest map for the hills, 4 m grid, 1.7 km around: stands of the forest service, near the road the photo decides
q=dict(service='WFS',version='1.1.0',request='GetFeature',typeName='pregledovalnik:sestoji',outputFormat='application/json',srsName='EPSG:3794',maxFeatures='9000'); fo=np.floor(E.min(0)-1700); fm=(np.ceil(E.max(0)+1700)-fo); c=OUT+'zgsfar.json'
if not os.path.exists(c): q['bbox']='%f,%f,%f,%f,EPSG:3794'%(*fo,*(fo+fm)); d=urllib.request.urlopen(urllib.request.Request(U+urllib.parse.urlencode(q),headers={'User-Agent':'generic-map-reader/1.0'}),timeout=90).read(); json.dump(json.loads(d)['features'],open(c,'w'))
FF=json.load(open(c)); fi=Image.new('L',tuple((fm//4+1).astype(int).tolist())); fc=Image.new('L',fi.size); df,dc=ImageDraw.Draw(fi),ImageDraw.Draw(fc)
for f in FF:
    p=f['properties']; con=sum(float(p['lzskdv'+k] or 0) for k in K[:5]); g=f['geometry']
    for poly in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): q=[tuple(v) for v in ((np.array(poly[0])[:,:2]-fo)/4).tolist()]; df.polygon(q,fill=255); dc.polygon(q,fill=int(min(100,con)*2.55))
print('stands far',len(FF)); far=np.asarray(fi)/255.; fcon=np.asarray(fc)/255.
np.savez_compressed(OUT+'cover.npz',forg=fo,far=far.astype('f4'),fcon=fcon.astype('f4'),org=org,tree=g2(tree.astype('f4'),.7),yard=g2(yd.astype('f4'),.6),mown=g2(mown.astype('f4'),1.),build=L['build'].astype('f4'),soil=np.zeros((H,W),'f4'),lum=g2(lum,1.).astype('f4'),ex=g2(ex,1.5).astype('f4'),stand=st.astype('f4'))
v=np.clip(rgb*1.1,0,255); v2=v*.55; v2[tree]+=[0,60,0]; v2[yd]+=[110,0,0]; v2[mown]+=[70,70,0]; v2[L['build']]=[0,0,255]; v2[A_<0]=[255,255,255]; pic=np.hstack([v,v2])[::-1].astype('u1'); Image.fromarray(pic).save(OUT+'cover.png'); n_=D_<170; print('within 170 m: tree %.2f yard %.3f mown %.2f'%(tree[n_].mean(),yd[n_].mean(),mown[n_].mean()))

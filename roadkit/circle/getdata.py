# getdata.py dem|photo|far : height tiles (ARSO LiDAR, 1 m) and aerial photos (GURS, 0.25 m) for the route.  Safe to run again: finished tiles are kept.
import json,os,sys,io,urllib.request; import concurrent.futures as cf
UA={'User-Agent':'generic-map-reader/1.0'}
def dem(k):
    b,size=I[k]; p='dem/TM1_%s.txt'%k; err=''
    if os.path.exists(p) and os.path.getsize(p)==size: return k,'have'
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request('http://gis.arso.gov.si/lidar/dmr1/b_%02d/D96TM/TM1_%s.txt'%(b,k),headers=UA),timeout=90) as r,open(p+'.part','wb') as f:
                while (x:=r.read(1<<20)): f.write(x)
            if os.path.getsize(p+'.part')==size: os.replace(p+'.part',p); return k,'ok'
        except Exception as e: err=str(e)[:80]
    return k,'FAILED '+err
def quarter(e,n):      # 250 m, 1000 px: the server answers small requests in half a second, big ones often hang
    from PIL import Image
    u='https://ipi.eprostor.gov.si/wms-si-gurs-dts/wms?service=WMS&version=1.1.1&request=GetMap&layers=SI.GURS.ZPDZ:DOF025&styles=&srs=EPSG:3794&format=image/png&width=1000&height=1000&bbox=%d,%d,%d,%d'%(e,n,e+250,n+250); err=''
    for _ in range(80):
        try: im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=2.5).read())); im.load(); return im.convert('RGB')
        except Exception as x: err=str(x)[:80]
    raise RuntimeError(err)
def photo(t):
    from PIL import Image
    e,n=t[0]*500,t[1]*500; p='ortho/N_%d_%d.png'%(e,n)
    if os.path.exists(p): return (e,n),'have'
    try:
        I=Image.new('RGB',(2000,2000)); [I.paste(quarter(e+a*250,n+b*250),(a*1000,(1-b)*1000)) for a in(0,1) for b in(0,1)]; I.save(p+'.part','PNG',compress_level=1); os.replace(p+'.part',p); return (e,n),'ok'
    except Exception as x: return (e,n),'FAILED '+str(x)
def far():      # coarse public heights for the distant hills
    os.makedirs('dem/srtm',exist_ok=True)
    import math; a,b=json.load(open('road.json',encoding='utf-8'))['box']; 
    for t in sorted({'N%02d/N%02dE%03d'%(y,y,x) for y in range(math.floor(a[0]-.1),math.floor(b[0]+.1)+1) for x in range(math.floor(a[1]-.12),math.floor(b[1]+.12)+1)}):
        p='dem/srtm/%s.hgt.gz'%t[4:]
        if not os.path.exists(p): b=urllib.request.urlopen(urllib.request.Request('https://s3.amazonaws.com/elevation-tiles-prod/skadi/%s.hgt.gz'%t,headers=UA),timeout=90).read(); open(p,'wb').write(b)
        print(p,os.path.getsize(p))
if __name__=='__main__':
    if sys.argv[1]=='far': far(); sys.exit()
    T=json.load(open('data/tiles.json')); os.makedirs('dem',exist_ok=True); os.makedirs('ortho',exist_ok=True); w=sys.argv[1]; I=json.load(open('data/dem_index.json')) if w=='dem' else {}; L=sorted(I) if w=='dem' else T['photo']; n=0
    with cf.ThreadPoolExecutor(3) as ex:
        for k,r in ex.map(dem if w=='dem' else photo,L):
            n+=1
            if 'FAIL' in r or n%20==0 or n==len(L): print(n,'of',len(L),k,r,flush=True)
